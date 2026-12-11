"""Matched reserve-delivery and administrative-service controls."""

from dataclasses import replace
from itertools import product
from unittest.mock import patch

from common import cell, close, fingerprint, select


def reserves(m,seed,grid,domain):
    p=m.PROFILES[int(domain[1:])-2]
    demand=m.sample_demands(p,seed)
    workload=fingerprint(demand)
    initial=fingerprint([p.reserve_cap,0,0,0])
    if p.mode!="instantaneous":
        raise ValueError("Instantaneous service profile required")
    for rate,coefficient in product(*grid.values()):
        arm=replace(p,mobilize_cap=p.mobilize_cap*rate,burden_per_m=p.burden_per_m*coefficient)
        r=m.simulate(arm,demand,"ontology_mpc",record=True)
        last=p.reserve_cap
        previous_burden=0
        trace=[]
        for t, row in enumerate(r["trajectory"]):
            close(row["critical_demand"],demand[t].critical)
            close(row["routine_demand"],demand[t].routine)
            close(row["source_fraction"],demand[t].source_factor)
            close(row["critical_served"]+row["unserved_critical"],row["critical_demand"])
            close(row["routine_served"]+row["unserved_routine"],row["routine_demand"])
            close(row["reserve"],last-row["mobilized"]+row["recharged"])
            close(row["burden"],arm.decay*previous_burden+arm.burden_per_m*row["mobilized"])
            charge_input=row["recharged"]/arm.charge_eff
            idle=row["base_available"]+row["mobilized"]-row["critical_served"]-row["routine_served"]-charge_input
            if idle < -1e-7 or row["mobilized"]>min(last,arm.mobilize_cap)+1e-7:
                raise ValueError("Source allocation exceeded its limit")
            saturated=(row["unserved_critical"]>1e-7 and last>row["mobilized"]+1e-7
                       and abs(row["mobilized"]-arm.mobilize_cap)<=1e-7)
            trace.append(dict(index=t,opening_reserve=last,unallocated_source=idle,cap_strands_stock=int(saturated),
                              **select(row,"critical_demand routine_demand source_fraction critical_served routine_served unserved_critical unserved_routine q_critical q_routine base_available reserve burden mobilized recharged")))
            last=row["reserve"]
            previous_burden=row["burden"]
        metrics=select(r,"critical_missed routine_missed critical_served routine_served mobilized burden_area final_reserve final_burden reserve_below_20pct")
        metrics["saturated_with_stock_and_critical_miss_steps"]=sum(x["cap_strands_stock"] for x in trace)
        metrics["critical_missed_at_those_steps"]=sum(x["unserved_critical"] for x in trace if x["cap_strands_stock"])
        close(metrics["critical_missed"],sum(x["unserved_critical"] for x in trace))
        yield cell([rate,coefficient],workload,initial,metrics,trace)


def administrative(m,seed,grid,domain):
    environment=m.environmental_sequence(seed,30,"surge")
    workload=fingerprint(environment)
    opening=fingerprint(m.State())
    for enabled,effectiveness in product(*grid.values()):
        design=m.Design(frozenset(["clinical_documentation_integrity"]) if enabled else frozenset())
        shift=m.evaluate_shift
        gross=[]
        def observed_shift(*args,**kwargs):
            result=shift(*args,**kwargs)
            gross.append(result["true_supported_contract_value_usd"])
            return result
        with patch.object(m,"evaluate_shift",observed_shift):
            r,trace=m.simulate(design,environment,return_trace=True,params={"denial_effectiveness":effectiveness})
        metrics=select(r,"operating_expenses_usd irrecoverable_denial_usd billed_revenue_usd recognized_revenue_usd ed_wait_patient_shifts safety_exposure_index discharge_count admissions_count accounting_violations expected_valid_documented_increment_usd")
        if r["accounting_violations"]:
            raise ValueError("Native patient-flow identity failed")
        for trace_key,metric in (("expenses","operating_expenses_usd"),("denial_loss","irrecoverable_denial_usd"),
                                 ("revenue","recognized_revenue_usd")):
            close(sum(row[trace_key] for row in trace),r[metric],.005*(len(trace)+1)+1e-7)
        close(sum(gross),r["billed_revenue_usd"],.005001)
        for row,weather in zip(trace,environment,strict=True):
            close(row["arrivals"],weather.arrivals,.005001)
        yield cell([enabled,effectiveness],workload,opening,metrics,
                   [dict(index=t,billed_revenue_usd=billed,recognized_revenue_usd=x["revenue"],
                         **select(x,"arrivals ward icu ed_wait bed_wait lab_wait doc_wait auth_wait safety_exposure admissions discharges expenses supported_increment valid_documented_increment denial_loss"))
                    for t,(x,billed) in enumerate(zip(trace,gross,strict=True))])
