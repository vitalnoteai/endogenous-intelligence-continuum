"""Reconcile the public factorial panels and evaluate the preregistered within-seed contrasts."""

import argparse
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol.json"
RESULTS = HERE / "results"
DOMAINS = ("D03", "D04", "D07", "D13", "D15", "D19", "D25")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def close(a, b, tolerance=1e-7):
    if not math.isclose(a, b, rel_tol=0, abs_tol=tolerance):
        raise ValueError(f"Values differ: {a}, {b}, tolerance {tolerance}")


def delta(start, end, names):
    return {name: end[name] - start[name] for name in names.split()}


def by_id(rows):
    return {(r["observed"].get("unit", "step"), r["observed"]["index"]): r for r in rows}


def validate_trace(base, rows):
    refs = by_id(base)
    tested = by_id(rows)
    if len(tested) != len(rows) or tested.keys() != refs.keys():
        raise ValueError("Trace units or indices differ")
    for key, entry in tested.items():
        x, y = entry["observed"], refs[key]["observed"]
        expected = {k: v - y[k] for k, v in x.items() if k not in ("index", "unit")
                    and type(v) in (float, int) and type(y[k]) in (float, int)}
        if expected != entry["delta_from_reference"]:
            raise ValueError("Incorrect stepwise reference contrast")


def reconcile(domain, metrics, rows):
    obs = [x["observed"] for x in rows]
    def total(field):
        return sum(x[field] for x in obs)
    m = metrics
    if domain in ("D03", "D04"):
        previous = obs[0]["opening_reserve"]
        for x in obs:
            close(x["opening_reserve"], previous)
            close(x["reserve"], previous - x["mobilized"] + x["recharged"])
            for cls in ("critical", "routine"):
                close(x[cls+"_demand"], x[cls+"_served"] + x["unserved_"+cls])
            previous = x["reserve"]
        close(total("unserved_critical"), m["critical_missed"])
        close(total("burden"), m["burden_area"])
        close(total("cap_strands_stock"), m["saturated_with_stock_and_critical_miss_steps"])
    elif domain == "D07":
        for field, aggregate in [("expenses", "operating_expenses_usd"),
                                 ("denial_loss", "irrecoverable_denial_usd"),
                                 ("recognized_revenue_usd", "recognized_revenue_usd"),
                                 ("billed_revenue_usd", "billed_revenue_usd")]:
            close(total(field), m[aggregate], .005 * (1 + len(obs)) + 1e-7)
        close(m["accounting_violations"], 0)
    elif domain == "D13":
        for f, agg in [("load_gw", "demand_GW"), ("shed_gw", "unserved_GW"),
                       ("generation_gw", "generation_GW"), ("storage_gw", "battery_GW"),
                       ("allocated_ac_loss_gw", "AC_resistive_loss_GW"), ("final_loss_gw", "final_flow_ac_loss_GW")]:
            close(sum(x[f] for x in obs if f in x), m[agg])
        close(m["total_loss_GW"], m["AC_resistive_loss_GW"] + m["HVDC_converter_loss_GW"])
        close(m["final_flow_total_loss_GW"], m["final_flow_ac_loss_GW"] + m["hvdc_loss_GW"])
        close(abs(m["final_flow_ac_loss_GW"] - m["AC_resistive_loss_GW"]), m["energy_balance_error_GW"])
    elif domain == "D15":
        close(m["delivered_kwh"] + m["unserved_kwh"], m["demand_kwh"])
        last = obs[-1]
        for f, agg in [("delivered_kwh", "delivered_kwh"), ("unmet_kwh", "unserved_kwh"),
                       ("charge_kwh", "charge_ac_kwh"), ("soc_mean", "terminal_mean_soc")]:
            close(last[f], m[agg])
        close(last["electronics_kwh"] + last["cooling_kwh"], m["aux_kwh"])
        close(m["aux_kwh"] / m["delivered_kwh"], m["aux_kwh_per_delivered_kwh"])
    elif domain == "D19":
        close(m["scheduled_flights"], m["completed_flights"] + m["missed_flights"])
        sizes = {x["grounded_aircraft"] + x["ready_aircraft"] for x in obs}
        if len(sizes) != 1:
            raise ValueError("Fleet stock changes")
        close(obs[-1]["grounded_aircraft"], m["terminal_grounded"])
        for price in (0, 3400, 6800, 13600):
            close(m["non_delay_operating_cost_usd"] + price * m["missed_flights"],
                  m[f"repriced_total_at_{price}_usd"], .02)
        close(m["repriced_total_at_6800_usd"], m["total_operating_and_delay_cost_usd"], .02)
    elif domain == "D25":
        previous = m["opening_well_m3"]
        for x in obs:
            close(x["opening_well_m3"], previous)
            close(previous - x["source_withdrawal_m3"], x["well_remaining_m3"], .0011)
            close(x["source_withdrawal_m3"] + x["pond_used_m3"], x["water_delivered_m3"], .001)
            previous = x["well_remaining_m3"]
        close(total("water_delivered_m3"), m["delivered_m3"])
        close(m["energy_kwh"] / m["delivered_m3"], m["energy_kwh_per_delivered_m3"])
        close(sum(x["unfilled_request_m3"] for x in obs if 55 <= x["index"] <= 117),
              m["high_weight_unfilled_m3"])


def contrasts(domain, m, trace):
    if domain in ("D03", "D04"):
        return [dict(burden_fraction=c, half_minus_full=delta(m[1,c], m[.5,c],
                     "critical_missed critical_served burden_area mobilized"),
                     half_cap_stranded_miss_steps=m[.5,c]["saturated_with_stock_and_critical_miss_steps"],
                     half_cap_miss_at_stranded_steps=m[.5,c]["critical_missed_at_those_steps"])
                for c in (0, 1)]
    if domain == "D07":
        out = []
        for e in (0, .5, 1):
            patient_fields = "arrivals ward icu ed_wait bed_wait lab_wait doc_wait auth_wait admissions discharges safety_exposure".split()
            a, b = trace[False,e], trace[True,e]
            changed = {f: sum(x["observed"][f] != y["observed"][f] for x, y in zip(a, b, strict=True))
                       for f in patient_fields}
            out.append(dict(effectiveness=e, enabled_minus_disabled=delta(m[False,e], m[True,e],
                       "operating_expenses_usd irrecoverable_denial_usd expected_valid_documented_increment_usd billed_revenue_usd recognized_revenue_usd"),
                       changed_patient_or_queue_steps=changed))
        return out
    if domain == "D13":
        out=[]
        for e in (.9, 1):
            a, b = m[1,e], m[1.05,e]
            pairs = [(x["observed"],y["observed"]) for x,y in zip(trace[1,e],trace[1.05,e],strict=True)
                     if x["observed"]["unit"] == "AC"]
            changed = delta(a,b,"served_GW operating_cost_MUSD_h AC_resistive_loss_GW HVDC_converter_loss_GW total_loss_GW final_flow_total_loss_GW")
            out.append(dict(renewable_fraction=e, high_minus_low_load=changed, ac_corridors=len(pairs),
                       ac_abs_flow_decreases=sum(y["abs_flow_gw"] < x["abs_flow_gw"]-1e-7 for x,y in pairs),
                       ac_flow_not_proportional=sum(abs(y["flow_gw"]-1.05*x["flow_gw"])>1e-7 for x,y in pairs),
                       sum_endpoint_residual_gw=a["energy_balance_error_GW"]+b["energy_balance_error_GW"],
                       mid_minus_low_total_loss_gw=m[1.025,e]["total_loss_GW"]-a["total_loss_GW"]))
        return out
    if domain == "D15":
        return [dict(schedule_fraction=s, high_floor_minus_zero=delta(m[0,s],m[.1,s],
                     "delivered_kwh unserved_kwh aux_kwh aux_kwh_per_delivered_kwh charge_ac_kwh terminal_mean_soc"),
                     intermediate_floor_delivered_kwh=m[.05,s]["delivered_kwh"])
                for s in (.75, 1)]
    if domain == "D19":
        a,b=m[3,],m[4,]
        change=delta(a,b,"scheduled_flights missed_flights non_delay_operating_cost_usd technician_hours_used terminal_grounded terminal_pending_jobs terminal_overhaul_queue_count terminal_in_transit_count")
        extra=change["missed_flights"]
        return dict(four_minus_three_shifts=change,
                    break_even_usd_per_marginal_miss=(-change["non_delay_operating_cost_usd"]/extra if extra else None),
                    net_cost_change_by_penalty_usd={str(price): b[f"repriced_total_at_{price}_usd"]-a[f"repriced_total_at_{price}_usd"]
                                                  for price in (0,3400,6800,13600)})
    fields = ("yield_t_ha first_depleted_day days_unfilled_with_stock high_weight_unfilled_m3 "
              "energy_kwh energy_kwh_per_delivered_m3 delivered_m3 nitrogen_leached_kg lifecycle_annual_cost_usd")
    return dict(derated_minus_full_pump=[dict(opening_stock_fraction=q,change=delta(m[q,1],m[q,.75],fields))
                                        for q in (.75,.875,1)],
                reduced_minus_full_stock=[dict(pump_fraction=p,change=delta(m[1,p],m[.75,p],fields)) for p in (.75,1)])


def evaluate():
    protocol = json.loads(PROTOCOL.read_bytes())
    registry = json.loads((HERE.parent.parent / "phase1/source/source_map.json").read_bytes())["rows"]
    out = {}
    for domain in DOMAINS:
        cfg = protocol["D03_D04" if domain in ("D03", "D04") else domain]
        axes = list(cfg["grid"].values())
        expected = set(product(*(axes[:1] if domain == "D19" else axes)))
        raw = (RESULTS / (domain+".json")).read_bytes()
        result = json.loads(raw)
        payload = gzip.decompress((RESULTS / (domain+"_traces.json.gz")).read_bytes())
        if sha(payload) != result["trace_payload_sha256"] or sha(PROTOCOL.read_bytes()) != result["protocol_sha256"]:
            raise ValueError("Protocol or trace payload digest differs")
        cases, traces = result["cases"], json.loads(payload)
        reference = tuple(result["reference_factors"])
        ref_cfg=cfg["reference"]
        if reference!=tuple(ref_cfg if isinstance(ref_cfg,list) else [ref_cfg]):
            raise ValueError("Reference differs from protocol")
        ident=next(r for r in registry if r["domain_id"]==domain)
        if any(result["source_"+k+"_sha256"]!=ident["registered_"+k+"_sha256"] for k in ("archive","kernel")):
            raise ValueError("Registered native source identity differs")
        central=domain in ("D13","D15")
        anchor_path=HERE.parent/("native_models/central/records" if central else "models/observations")/(domain+".json")
        anchor=anchor_path.read_bytes()
        if sha(anchor)!=result["historical_anchor_sha256"]:
            raise ValueError("Historic anchor digest differs")
        historical=json.loads(anchor)
        originals=[historical["reference"],historical["contrast"]] if central else [r["metrics"] for r in historical["arms"]]
        seeds = protocol["seeds"]
        expected_cells = {(s, coord) for s in seeds for coord in expected}
        for collection in (cases, traces):
            if len(collection)!=len(expected_cells) or {(c["seed"],tuple(c["factors"])) for c in collection}!=expected_cells:
                raise ValueError("Factorial support differs")
        details=[]
        for seed in seeds:
            group = [c for c in cases if c["seed"] == seed]
            metrics = {tuple(c["factors"]): c["metrics"] for c in group}
            trace = {tuple(c["factors"]): c["rows"] for c in traces if c["seed"] == seed}
            if seed==seeds[0]:
                for receipt,old in zip(result["anchor_checks"],originals,strict=True):
                    measured=metrics[tuple(receipt["factors"])]
                    shared=set(old)&set(measured)
                    if not shared or shared!=set(receipt["exact_numeric_fields"]) or any(old[k]!=measured[k] for k in shared):
                        raise ValueError("Historic reference or probe no longer matches")
            for c in group:
                f=tuple(c["factors"])
                for other in group:
                    other_f=other["factors"]
                    if (domain!="D15" or f[1]==other_f[1]) and c["workload_sha256"]!=other["workload_sha256"]:
                        raise ValueError("Matched workload digest differs")
                    if (domain!="D25" or f[0]==other_f[0]) and c["initial_state_or_fixture_sha256"]!=other["initial_state_or_fixture_sha256"]:
                        raise ValueError("Matched initial state or fixture differs")
                if len(trace[f])!=c["trace_rows"]:
                    raise ValueError("Trace length differs")
                validate_trace(trace[reference],trace[f])
                reconcile(domain,metrics[f],trace[f])
            details.append(dict(seed=seed,contrasts=contrasts(domain,metrics,trace)))
        n_distinct=len({json.dumps(c["metrics"],sort_keys=True) for c in cases if tuple(c["factors"])==reference})
        out[domain]=dict(cases_sha256=sha(raw),trace_payload_sha256=sha(payload),native_cells=len(cases),
                         trace_rows=sum(c["trace_rows"] for c in cases),distinct_reference_metric_vectors=n_distinct,
                         by_seed=details)
    return dict(protocol_sha256=sha(PROTOCOL.read_bytes()),domains=out)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    data=evaluate()
    path=HERE/"findings.json"
    rendered=(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    if args.write_new:
        with path.open("xb") as handle:
            handle.write(rendered)
    elif path.read_bytes()!=rendered:
        raise ValueError("Checked contrasts differ from the recorded findings")
    print("Validated",sum(v["native_cells"] for v in data["domains"].values()),"native cells and",
          sum(v["trace_rows"] for v in data["domains"].values()),"trace rows across seven domains")
