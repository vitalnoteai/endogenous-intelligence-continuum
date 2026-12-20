"""Reconstruct stock, work and price panels from the public operating records."""

import argparse
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path


HERE=Path(__file__).resolve().parent
PRIOR_23=HERE.parent/"input_matches/remaining/d23/native.json.gz"
PRIOR_17=HERE.parent/"diagnostics/manufacturing/results/report.json"
PROTOCOL=HERE/"protocol.json"
P=json.loads(PROTOCOL.read_bytes())
EPS=1e-7


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok,message):
    if not ok:
        raise ValueError(message)


def close(x,y):
    require(math.isclose(x,y,abs_tol=EPS,rel_tol=1e-10),f"Accounting difference: {x} versus {y}")


def flat(matrix):
    return [value for row in matrix for value in row]


def total(matrix):
    return math.fsum(flat(matrix))


def shortfall(opening,row):
    return math.fsum(max(0,a-b) for a,b in zip(flat(opening),flat(row),strict=True))


def native(domain):
    data=json.loads(gzip.decompress((HERE/(domain+".json.gz")).read_bytes()))
    require(data["domain"]==domain and data["protocol_sha256"]==sha(PROTOCOL.read_bytes()),"Protocol changed")
    for key in ("kernel_sha256","archive_sha256"):
        require(data[key]==P[domain][key],"Source identity differs")
    return data


def supply_days(arm,supplement,prior):
    spec=P["D23"]
    opening=arm["opening"]
    previous=total(opening["raw"])+total(opening["finished"])+opening["pipeline"]
    backlog=opening["backlog"]
    close(backlog,0)
    cumulative_remainders=cumulative_unforwarded=0
    days=[]
    require(len(arm["days"])==len(supplement)==spec["horizon_days"],"Incomplete supply trajectory")
    for i,(x,extra) in enumerate(zip(arm["days"],supplement,strict=True)):
        require(i==x["day"]==extra["day"],"Supply day omitted or reordered")
        close(total(x["demand_matrix"]),x["demand"])
        if i<spec["first_zero_arrival_day"]:
            old=prior["observed"][i]
            require(old["matrix"]==x["demand_matrix"] and old["served"]==x["served"]
                    and old["closing_backlog"]==x["backlog"],"Original work prefix differs")
            if "native" in x:
                old_daily=prior["daily"][i-spec["warmup_days"]]
                require(all(x["native"][k]==v for k,v in old_daily.items()),"Published prefix ledger changed")
        else:
            require(all(v==0 for v in flat(x["demand_matrix"])),"New orders during drain")
        close(backlog+x["demand"]-x["served"],x["backlog"])
        close(x["damage"]+x["raw_spill"]+x["finished_spill"],x["waste"])
        raw,finished=total(x["raw"]),total(x["finished"])
        pipeline=x["waiting"]+x["moving"]
        stock=raw+finished+pipeline
        additions=x["raw_after_extraction"]-x["raw_before_extraction"]
        require(0<=x["omitted_remainders"]<=.2*x["omitted_packets"]+EPS,"Invalid packet remainder total")
        require(0<=extra["deducted_below_minimum"]<=.2*extra["attempts_below_minimum"]+EPS,
                "Invalid fractional attempted quantity")
        provisional=previous+additions-x["served"]-x["waste"]-x["omitted_remainders"]-stock
        corrected=provisional-extra["deducted_below_minimum"]
        cumulative_remainders+=x["omitted_remainders"]
        cumulative_unforwarded+=extra["deducted_below_minimum"]
        gap=x["inbound"]-pipeline
        omitted=cumulative_remainders+cumulative_unforwarded
        close(corrected,0)
        close(gap,omitted)
        if i>=spec["warmup_days"]:
            n=x["native"]
            for key in ("day","demand","served","backlog","waste","inbound"):
                close(x[key],n[key])
            close(n["transit_teu"],pipeline)
            close(n["raw_stock"],raw)
            close(n["finished_stock"],finished)
            close(n["shortage_cost"],n["backlog"]*58)
            close(n["generalized_cost"],n["cash_cost"]+n["waste"]*520+n["shortage_cost"])
        raw_deficit=shortfall(opening["raw"],x["raw"])
        finished_deficit=shortfall(opening["finished"],x["finished"])
        clear=x["backlog"]<=EPS
        ready=clear and raw_deficit+finished_deficit<=EPS and x["repairs_due"]==0
        empty=ready and pipeline<=EPS
        days.append(dict(day=i,opening_backlog=backlog,closing_backlog=x["backlog"],raw_shortfall=raw_deficit,
                         finished_shortfall=finished_deficit,repairs_due=x["repairs_due"],actual_pipeline=pipeline,
                         inbound_gap=gap,cumulative_remainders=cumulative_remainders,
                         cumulative_unforwarded_attempts=cumulative_unforwarded,
                         external_additions=additions,remainder_only_stock_residual=provisional,
                         remainder_only_inbound_residual=gap-cumulative_remainders,
                         supplemental_stock_residual=corrected,supplemental_inbound_residual=gap-omitted,
                         orders_clear=clear,stocks_and_repairs_restored=ready,also_empty_pipeline=empty,
                         full_restoration=empty and abs(gap)<=EPS and omitted<=EPS))
        previous=stock
        backlog=x["backlog"]
    return days


def milestones(days):
    stop=P["D23"]["first_zero_arrival_day"]-1
    keys=("orders_clear","stocks_and_repairs_restored","also_empty_pipeline","full_restoration")
    first={k:next((r["day"]-stop for r in days[stop:] if r[k]),None) for k in keys}
    checks={}
    for name in ("remainder_only_stock_residual","remainder_only_inbound_residual",
                 "supplemental_stock_residual","supplemental_inbound_residual"):
        vals=[abs(r[name]) for r in days]
        checks[name]=dict(max_abs=max(vals),days_above_tolerance=sum(v>EPS for v in vals))
    return dict(first_followup_days=first,
                order_cutoff=days[stop],
                first_clearance=None if first["orders_clear"] is None else days[stop+first["orders_clear"]],
                end=days[-1],checks=checks)


def window(rows,days,left,right):
    selected=rows[left:right]
    def summed(key):
        return math.fsum(x[key] for x in selected)
    def native_sum(key):
        return math.fsum(x["native"][key] for x in selected)
    served=summed("served")
    x=dict(start_day=left,end_exclusive=right,offered=summed("demand"),served=served,
           opening_backlog=days[left]["opening_backlog"],closing_backlog=days[right-1]["closing_backlog"],
           unit_days_waiting=summed("backlog"),waste=summed("waste"),damage=summed("damage"),
           overflow=summed("raw_spill")+summed("finished_spill"),cash=native_sum("cash_cost"),
           native_generalized=native_sum("generalized_cost"),native_shortage=native_sum("shortage_cost"),
           native_waste_cost=520*summed("waste"),energy_kwh=native_sum("energy_kwh"),
           raw_shortfall=days[right-1]["raw_shortfall"],finished_shortfall=days[right-1]["finished_shortfall"],
           waiting_or_moving=days[right-1]["actual_pipeline"],
           omitted_unit_loss=days[right-1]["inbound_gap"]-days[left-1]["inbound_gap"])
    close(x["opening_backlog"]+x["offered"],x["served"]+x["closing_backlog"])
    close(x["cash"]+x["native_shortage"]+x["native_waste_cost"],x["native_generalized"])
    x["native_cost_per_served"]=x["native_generalized"]/served if served else None
    x["cash_per_served"]=x["cash"]/served if served else None
    return x


def d23_price(x,delay,waste,omission):
    return x["cash"]+x["unit_days_waiting"]*delay+x["waste"]*waste+x["omitted_unit_loss"]*omission


def supply():
    spec=P["D23"]
    require(sha(PRIOR_23.read_bytes())==spec["prior_native_gzip_sha256"],"Original D23 evidence changed")
    prior=json.loads(gzip.decompress(PRIOR_23.read_bytes()))["arms"]
    arms=native("D23")["arms"]
    more=json.loads(gzip.decompress((HERE/"D23_fractional.json.gz").read_bytes()))
    require(arms["reference"]["opening"]==arms["probe"]["opening"],"Unmatched starting inventories")
    days={k:supply_days(v,more[k],prior[k]) for k,v in arms.items()}
    endpoints={k:milestones(v) for k,v in days.items()}
    ends={}
    for k,info in endpoints.items():
        event=info["first_followup_days"]["orders_clear"]
        ends[k]=spec["horizon_days"] if event is None else spec["first_zero_arrival_day"]+event
    pair_end=max(ends.values())
    prices=[]
    windows={}
    for label,start,end in (("exposure",50,60),("common_drain",60,pair_end),
                            ("through_common_clearance",50,pair_end),("fixed_horizon",50,180),
                            ("through_individual_clearance",50,None)):
        pairs={k:window(v["days"],days[k],start,ends[k] if end is None else end) for k,v in arms.items()}
        a,b=pairs["reference"],pairs["probe"]
        diff={k:b[k]-v for k,v in a.items() if v is not None and b[k] is not None}
        delta=diff["unit_days_waiting"]
        threshold=-(diff["cash"]+520*diff["waste"])/delta if delta else None
        windows[label]=dict(**pairs,probe_minus_reference=diff,break_even_delay_per_unit_day=threshold)
        for delay,loss,omitted in product(spec["shortage_per_unit_day"],spec["waste_per_unit"],spec["unrecorded_loss_per_unit"]):
            u,v=(d23_price(x,delay,loss,omitted) for x in (a,b))
            prices.append(dict(window=label,delay=delay,waste=loss,omitted=omitted,reference=u,probe=v,
                               probe_minus_reference=v-u,reference_per_served=u/a["served"] if a["served"] else None,
                               probe_per_served=v/b["served"] if b["served"] else None))
    return dict(milestones=endpoints,windows=windows),dict(days=days,prices=prices)


def plant_state(x,old):
    shift=P["D17"]["shift_minutes"]
    extra=old["minutes_from_close_to_clearance"]
    require(x["event_queue_remaining"]==0 and old["total_good"]+old["total_scrap"]==old["orders"],"Order accounting")
    free=max(x["latest_station_free_min"],x["latest_carrier_free_min"])<=old["clearance_min"]+EPS
    require(len(x["return_distance_m"])==x["carriers"] and all(v>=0 for v in x["return_distance_m"]),"Invalid return paths")
    drive=[d/x["carrier_speed_m_min"] for d in x["return_distance_m"]]
    process=idle=idle_kw=0
    for stage in x["stages"]:
        active=stage["busy_minutes"]-stage["shift_busy_minutes"]
        available=stage["stations"]*extra
        require(-EPS<=active<=available+EPS,"Inconsistent post-close station minutes")
        process+=active*(stage["machine_kw"]+stage["robot_kw"])/60
        idle+=(available-active)*.16*stage["machine_kw"]/60
        idle_kw+=.16*stage["machine_kw"]*stage["stations"]
    close(process,old["active_process_and_robot_after_shift_kwh"])
    close(old["shift_total_modeled_cost_usd"],old["shift_material_usd"]+old["shift_labor_usd"]+
          old["shift_allocated_capital_usd"]+old["shift_kwh"]*x["electricity_usd_kwh"])
    close(old["carrier_busy_after_shift_min"]*x["carrier_active_kw"]/60,old["active_carrier_after_shift_kwh"])
    return dict(seed=x["seed"],carriers=x["carriers"],orders=old["orders"],good=old["total_good"],
                scrap=old["total_scrap"],equipment_free_at_clearance=free,
                carriers_at_ingress=x["carriers_at_ingress"],additional_minutes=extra,
                wip_order_minutes=old["post_close_wip_minutes"],shift_total=old["shift_total_modeled_cost_usd"],
                overtime_labor_base_usd_min=old["shift_labor_usd"]/shift,capital_base_usd_min=old["shift_allocated_capital_usd"]/shift,
                electricity_usd_kwh=x["electricity_usd_kwh"],active_process_robot_kwh=process,
                active_carrier_kwh=old["active_carrier_after_shift_kwh"],station_idle_kwh=idle,
                modeled_reset_distance_m=math.fsum(x["return_distance_m"]),modeled_reset_minutes=max(drive),
                modeled_reset_carrier_kwh=math.fsum(drive)*x["carrier_active_kw"]/60,
                modeled_reset_station_idle_kwh=idle_kw*max(drive)/60)


def d17_price(case,reset,labor,capital,wip):
    kwh=case["active_process_robot_kwh"]+case["active_carrier_kwh"]+case["station_idle_kwh"]
    minutes=case["additional_minutes"]
    if reset:
        kwh+=case["modeled_reset_carrier_kwh"]+case["modeled_reset_station_idle_kwh"]
        minutes+=case["modeled_reset_minutes"]
    return (case["shift_total"]+kwh*case["electricity_usd_kwh"]+minutes*(labor*case["overtime_labor_base_usd_min"]
            +int(capital)*case["capital_base_usd_min"])+case["wip_order_minutes"]*wip)


def manufacturing():
    spec=P["D17"]
    current=native("D17")
    prior=json.loads(PRIOR_17.read_bytes())
    require(sha(PRIOR_17.read_bytes())==current["matched_report_sha256"]==spec["prior_report_sha256"],"Earlier D17 report differs")
    require(current["matched_order_payload_sha256"]==prior["order_csv_sha256"]==
            sha(gzip.decompress((PRIOR_17.parent/"orders.csv.gz").read_bytes())),"Earlier D17 order ledger differs")
    previous={(a["seed"],a["carriers"]):a for a in prior["cases"]}
    paired={(a["seed"],a["carriers"]):a for a in current["cases"]}
    require(len(paired)==len(current["cases"]) and set(paired)==set(previous)==set(product(spec["seeds"],spec["carriers"])),
            "Incomplete manufacturing cases")
    states={k:plant_state(v,previous[k]) for k,v in paired.items()}
    prices=[]
    thresholds=[]
    for seed in spec["seeds"]:
        a,b=states[seed,3],states[seed,2]
        require(previous[seed,3]["workload_sha256"]==previous[seed,2]["workload_sha256"],"Unmatched orders")
        for reset,labor,capital,wip in product((False,True),spec["overtime_labor_multiplier"],
                spec["postclose_capital_prorated"],spec["added_wip_usd_per_order_minute"]):
            u,v=(d17_price(x,reset,labor,capital,wip) for x in (a,b))
            prices.append(dict(seed=seed,modeled_reset=reset,labor_multiplier=labor,capital_prorated=capital,wip_rate=wip,
                               three=u,two=v,two_minus_three=v-u,three_per_good=u/a["good"],two_per_good=v/b["good"]))
            if labor==1.5 and capital and wip==0:
                exposure=b["wip_order_minutes"]-a["wip_order_minutes"]
                thresholds.append(dict(seed=seed,modeled_reset=reset,three=u,two=v,two_minus_three=v-u,
                                       three_per_good=u/a["good"],two_per_good=v/b["good"],
                                       break_even_wip_rate=(u-v)/exposure if exposure else None))
    return dict(cases=list(states.values()),pricing_at_1_5x_with_prorated_capital=thresholds),dict(prices=prices)


def reconstruct():
    supply_info,supply_details=supply()
    plant_info,plant_details=manufacturing()
    details=json.dumps({"D17":plant_details,"D23":supply_details},sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    inputs={p.name:sha(p.read_bytes()) for p in [PROTOCOL,HERE/"D17.json.gz",HERE/"D23.json.gz",HERE/"D23_fractional.json.gz"]}
    report=dict(record_sha256=inputs,uncompressed_ledger_sha256=sha(details),D17=plant_info,D23=supply_info)
    return (json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode(),details


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    out,raw=reconstruct()
    findings=HERE/"findings.json"
    ledger=HERE/"ledger.json.gz"
    if args.write_new:
        require(not findings.exists() and not ledger.exists(),"Existing analysis output")
        ledger.write_bytes(gzip.compress(raw,mtime=0))
        findings.write_bytes(out)
    else:
        require(findings.read_bytes()==out and gzip.decompress(ledger.read_bytes())==raw,"Published result changed")
    print("Checked D23 360 daily states and 160 paired prices, D17 16 runs and 384 paired prices")
