"""Offline replay of D24 capacity symmetry and binding hourly overhead limits."""
from collections import defaultdict
from dataclasses import asdict, dataclass
import argparse
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE_HASH="cd12251b79666247bace8d6ce4af9b28a13c839ee6f7cdbf1c4f0785f50aa630"
PROTOCOL_HASH="00a208c517b737f3f30a5fce3258d7c57356b9d456717310e869378d9e825ff3"
EPS=1e-7


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


@dataclass(frozen=True)
class Hour:
    point: str
    hour: int
    volume_m3: float
    predicted_saving_kWh: float

    def room(self,flow_coefficient):
        return self.predicted_saving_kWh - self.volume_m3*flow_coefficient


def frontier(points):
    """Build the lower envelope of all affine bounds a <= D_i - V_i b."""
    require(all(p.volume_m3>0 and p.predicted_saving_kWh>=0 for p in points),"Invalid trajectory for envelope")
    best = {}
    for p in points:
        if p.volume_m3 not in best or p.predicted_saving_kWh<best[p.volume_m3].predicted_saving_kWh:
            best[p.volume_m3]=p
    hull=[]
    for p in sorted(best.values(),key=lambda r:r.volume_m3):
        while hull:
            start,old=hull[-1]
            cross=(p.predicted_saving_kWh-old.predicted_saving_kWh)/(p.volume_m3-old.volume_m3)
            if cross>start:
                break
            hull.pop()
        hull.append((cross if hull else -math.inf,p))
    min_fixed=min(points,key=lambda p:p.predicted_saving_kWh)
    min_flow=min(points,key=lambda p:p.predicted_saving_kWh/p.volume_m3)
    maximum_b=min_flow.predicted_saving_kWh/min_flow.volume_m3
    maximum_a=min_fixed.predicted_saving_kWh
    parts=[]
    for j,(start,active) in enumerate(hull):
        left=max(0.0,start)
        right=min(maximum_b,hull[j+1][0] if j+1<len(hull) else maximum_b)
        if left>=right:
            continue
        for b in (left,(left+right)*.5,right):
            require(abs(min(p.room(b) for p in points)-active.room(b))<=1e-8,"Incorrect binding line")
        parts.append({"b_from":left,"b_through":right,"a_at_start":active.room(left),
                      "a_at_end":active.room(right),"binding":asdict(active)})
    if maximum_b>0:
        require(parts[0]["b_from"]==0 and parts[-1]["b_through"]==maximum_b,"Missing frontier endpoint")
        for a,b in zip(parts,parts[1:]):
            require(a["b_through"]==b["b_from"] and abs(a["a_at_end"]-b["a_at_start"])<=1e-8,
                    "Gap between active constraints")
    return {"constant_only_kWh_per_hour":maximum_a,"constant_witness":asdict(min_fixed),
            "flow_only_kWh_per_m3":maximum_b,"flow_witness":asdict(min_flow),"segments":parts}


def overhead(points,a,b):
    margins=[p.room(b)-a for p in points]
    return {"a_kWh_per_hour":a,"b_kWh_per_m3":b,"net_saving_kWh":math.fsum(margins),
            "hours_with_increased_use":sum(m < -EPS for m in margins),
            "worst_excess_kWh":max(0.,-min(margins))}


def check_frontier(points):
    result=frontier(points)
    a=result["constant_only_kWh_per_hour"]
    b=result["flow_only_kWh_per_m3"]
    average=math.fsum(p.predicted_saving_kWh for p in points)/len(points)
    inside=overhead(points,.25*a,.25*b)
    outside=overhead(points,(a+average)/2,0)
    require(inside["hours_with_increased_use"]==0,"Feasible test violated")
    require(outside["net_saving_kWh"]>0 and outside["hours_with_increased_use"]>0,
            "Expected average-only control was inconclusive")
    result.update({"total_only_constant_allowance_kWh_per_hour":average,
                   "feasible_joint_control":inside,"average_only_falsifier":outside,
                   "independent_intercepts_combined":overhead(points,a,b)})
    return result


def checks(case,expected_hours):
    arms=case["arms"]
    ref=arms["reference"]
    paired=case["paired_hours"]
    deltas=case["relative_to_reference"]["reciprocal"]
    x=arms["reciprocal"]
    name="/".join(map(str,(case["plant"],case["scenario"],case["seed"])))
    flags=[]
    if len({v["input_sha256"] for v in arms.values()})!=1:
        flags.append("forcing")
    if len(paired)!=expected_hours or any(s["hours"]!=expected_hours for s in arms.values()):
        flags.append("timeline")
    for key,arm in arms.items():
        if max(arm["component_energy_error_max_kWh"],arm["net_energy_error_max_kWh"])>EPS:
            flags.append(key+"_energy_components")
        if min(arm["minimum_nonnegative_oxygen_duty_kg"],arm["minimum_treated_m3"],
               arm["minimum_margin_above_energy_floor_kWh"])<0:
            flags.append(key+"_negative_duty_flow_or_floor_gap")
    if abs(deltas["capacity_product_difference_kg_h"])>1e-8:
        flags.append("capacity")
    if max(deltas["numeric_max_abs"].values())>EPS or deltas["boolean_mismatch_hours"]:
        flags.append("protected_trajectory")
    if max(v["capital_equation_error_USD"] for v in case["relative_to_reference"].values())>1e-5:
        flags.append("capital")
    eta=ref["transfer_kg_per_kWh"]
    coefficient=1/eta-1/x["transfer_kg_per_kWh"]
    points=[]
    energy_errors=[]
    bill_errors=[]
    for i,(q,duty,old,new,old_net,new_net,expense) in enumerate(paired):
        saving=duty*coefficient
        points.append(Hour(name,i,q,saving))
        energy_errors.append(max(abs(old-new-saving),abs(old_net-new_net-saving)))
        bill_errors.append(abs(expense-.13*(max(old_net,0)-max(new_net,0))))
    if max(energy_errors)>EPS or deltas["max_hourly_reciprocal_error_kWh"]>EPS:
        flags.append("reciprocal_energy")
    if max(bill_errors)>EPS or deltas["max_hourly_non_grid_cost_delta_USD"]>EPS:
        flags.append("reciprocal_opex")
    record={"point":name,"flags":flags,"input_sha256":ref["input_sha256"],
            "maximum_protected_mismatch":max(deltas["numeric_max_abs"].values()),
            "maximum_reciprocal_energy_residual_kWh":max(energy_errors),
            "maximum_grid_cost_residual_USD":max(bill_errors),
            "joint_goal_misses":{key:v["joint_goal_missed_hours"] for key,v in arms.items()},
            "gross_savings_kWh":{k:v["gross_saving_kWh"] for k,v in case["relative_to_reference"].items()},
            "reciprocal_OPEX_saving_USD":deltas["operating_saving_USD"],
            "separate_capital_surrogate_difference_USD":ref["capital_surrogate_USD"]-x["capital_surrogate_USD"]}
    if not flags:
        record["conditional_bounds"]=frontier(points)
    return record,points


def group_stats(cases,arm):
    refs=[c["arms"]["reference"] for c in cases]
    target=[c["arms"][arm] for c in cases]
    changes=[c["relative_to_reference"][arm] for c in cases]
    delta=math.fsum(v["gross_saving_kWh"] for v in changes)
    ref_gross=math.fsum(v["sums"]["energy_kwh"] for v in refs)
    moved=sum(v["boolean_mismatch_hours"] for v in changes)
    old=sum(v["joint_goal_missed_hours"] for v in refs)
    new=sum(v["joint_goal_missed_hours"] for v in target)
    require((moved+new-old)%2==0 and moved>=abs(new-old),"Invalid goal transition counts")
    return {"contexts":len(cases),"paired_hours":sum(v["hours"] for v in refs),
            "reference_goal_misses":old,"arm_goal_misses":new,
            "new_misses":(moved+new-old)//2,"removed_misses":(moved+old-new)//2,
            "reference_gross_kWh":ref_gross,"gross_saving_kWh":delta,
            "gross_saving_percent_of_pooled_reference":100*delta/ref_gross,
            "grid_purchase_saving_kWh":math.fsum(v["purchase_saving_kWh"] for v in changes),
            "operating_saving_USD":math.fsum(v["operating_saving_USD"] for v in changes),
            "larger_gross_energy_contexts":sum(v["gross_saving_kWh"]<-EPS for v in changes),
            "zero_gross_change_contexts":sum(abs(v["gross_saving_kWh"])<=EPS for v in changes),
            "max_difference_by_protected_field":{k:max(v["numeric_max_abs"][k] for v in changes)
                                           for k in changes[0]["numeric_max_abs"]}}


def replay():
    protocol=(HERE/"protocol.json").read_bytes().replace(b"\r\n",b"\n")
    raw=gzip.decompress((HERE/"native.json.gz").read_bytes())
    require(hashlib.sha256(raw).hexdigest()==SOURCE_HASH and hashlib.sha256(protocol).hexdigest()==PROTOCOL_HASH,
            "Registered inputs have changed")
    data=json.loads(raw)
    spec=json.loads(protocol)
    cases=data["pairs"]
    plants=sorted({c["plant"] for c in cases})
    require(len(plants)==3 and data["source"]==spec["source"],"Unexpected designs or code")
    required=set(itertools.product(plants,spec["scenarios"],spec["seeds"]))
    require(len(cases)==len(required) and {(c["plant"],c["scenario"],c["seed"]) for c in cases}==required,
            "Incomplete or duplicate fixture")
    observed=[]
    points=[]
    grouped=defaultdict(list)
    for case in cases:
        ref=case["arms"]["reference"]
        require(set(case["arms"])==set(spec["arms"]),"Missing arm")
        for key,(rating,transfer) in spec["arms"].items():
            require(case["arms"][key]["nameplate_kW"]==rating*ref["nameplate_kW"] and
                    case["arms"][key]["transfer_kg_per_kWh"]==transfer*ref["transfer_kg_per_kWh"],"Parameters changed")
        detail,local=checks(case,24*spec["days"])
        observed.append(detail)
        points.extend(local)
        grouped[case["scenario"]].append(case)
        grouped["all_contexts"].append(case)
    ok=all(not r["flags"] for r in observed)
    trial=frontier([Hour("synthetic",0,1,1),Hour("synthetic",1,3,2),Hour("synthetic",2,3,3)])
    require(len(trial["segments"])==2 and trial["segments"][0]["b_through"]==.5,
            "Analytic two-constraint control failed")
    return {"protocol_sha256_LF":PROTOCOL_HASH,"native_uncompressed_sha256":SOURCE_HASH,
            "contexts":len(cases),"paired_hours":len(points),"arm_simulations":len(cases)*4,
            "all_reciprocal_checks_pass":ok,"failed_contexts":[r["point"] for r in observed if r["flags"]],
            "global_conditional_bounds":check_frontier(points) if ok else None,
            "summaries":{k:{arm:group_stats(g,arm) for arm in spec["arms"] if arm!="reference"}
                         for k,g in sorted(grouped.items())},
            "context_details":observed,"hardware_efficiency_feasible":"UNKNOWN","competitive_margin":None,
            "scope":"Unpriced model coefficient symmetry and conditional overhead bounds under matched forcing."}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    result=replay()
    out=HERE/"results.json"
    payload=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    if args.write:
        out.write_bytes(payload)
    require(out.read_bytes().replace(b"\r\n",b"\n")==payload,"Stored result differs")
    print(result["contexts"],"contexts,",result["paired_hours"],"hours,",len(result["failed_contexts"]),
          "failed contexts, result SHA-256 (LF)",hashlib.sha256(payload).hexdigest())
