"""Finite aircraft shop accounting and agricultural water allocation controls."""

from dataclasses import replace
import hashlib
from itertools import product
from unittest.mock import patch

from common import cell,close,fingerprint,select


def array_id(x):
    if isinstance(x,dict):
        return {k:array_id(v) for k,v in x.items()}
    if hasattr(x,"dtype"):
        return [str(x.dtype),list(x.shape),hashlib.sha256(x.tobytes()).hexdigest()]
    return x


def overhaul(m,seed,grid,domain):
    design=m.generate_designs()[-1]
    draws=m.random_inputs(seed,"normal")
    workload=fingerprint(array_id(draws))
    for duration in grid["overhaul_shifts"]:
        def common_input(request_seed,scenario):
            if request_seed!=seed or scenario!="normal":
                raise ValueError("Unexpected exogenous input request")
            return draws
        with patch.object(m,"random_inputs",common_input):
            r=m.simulate(design,"normal",seed,overhaul_shifts=duration)
        if workload!=fingerprint(array_id(draws)):
            raise ValueError("Native simulator mutated shared exogenous inputs")
        trace=r["trace"]
        metrics=select(r,"scheduled_flights completed_flights missed_flights fleet_availability_pct non_delay_operating_cost_usd total_operating_and_delay_cost_usd technician_hours_used maintenance_delay_hours")
        metrics.update({k:v for k,v in r.items() if k.endswith("_cost_usd") and isinstance(v,(int,float))})
        n=r["scheduled_flights"]
        close(r["completed_flights"]+r["missed_flights"],n)
        close(r["non_delay_operating_cost_usd"]+6800*r["missed_flights"],r["total_operating_and_delay_cost_usd"],.02)
        steps=[]
        for t,(ready,grounded) in enumerate(zip(trace["ready_aircraft_per_shift"],trace["grounded_aircraft_per_shift"],strict=True)):
            if ready+grounded!=m.N:
                raise ValueError("Ready and grounded stock do not partition the fleet")
            steps.append(dict(index=t,ready_aircraft=int(ready),grounded_aircraft=int(grounded)))
        for k in ("overhaul_queue_count","in_transit_count"):
            metrics["terminal_"+k]=trace[k]
        metrics["terminal_grounded"]=steps[-1]["grounded_aircraft"]
        metrics["terminal_pending_jobs"]=sum(trace["pending_jobs_by_kind"].values())
        for price in grid["delay_price_usd_per_missed_flight_accounting_only"]:
            metrics[f"repriced_total_at_{price}_usd"]=r["non_delay_operating_cost_usd"]+price*r["missed_flights"]
        yield cell([duration],workload,fingerprint(r["resource_identity"]),metrics,steps)


def farm(m,seed,grid,domain):
    weather=m.weather(seed,"normal")
    workload=fingerprint(weather)
    for stock,pump in product(*grid.values()):
        opening=stock*m.SEASON_WELL_CAP_M3
        base=m.ARCH[-1]
        arm=replace(base,pump_m3_d=base.pump_m3_d*pump)
        r=m.run(arm,weather,history="clean",log=True,initial_well=opening)
        rows=r["trajectory"]
        metrics=select(r,"yield_t_ha harvest_t water_m3 well_remaining_m3 pond_remaining_m3 nitrogen_leached_kg energy_kwh lifecycle_annual_cost_usd water_balance_residual_m3 final_soil_m3 initial_soil_m3 irrigation_request_m3 inaccessible_service_days")
        trace=[]
        prev=opening
        for x in rows:
            day=x["day"]
            close(prev-x["source_withdrawal_m3"],x["well_remaining_m3"],.0011)
            close(x["source_withdrawal_m3"]+x["pond_used_m3"],x["water_delivered_m3"],.001)
            if x["source_withdrawal_m3"]>arm.pump_m3_d+.0001:
                raise ValueError("Native well exceeded daily pump limit")
            gap=max(0,x["water_request_m3"]-x["water_delivered_m3"])
            trace.append(dict(index=day,opening_well_m3=prev,unfilled_request_m3=gap,
                              **select(x,"rain_mm et0_mm et_c_mm source_withdrawal_m3 pond_used_m3 pond_inventory_m3 water_request_m3 water_delivered_m3 well_remaining_m3 mean_water_uptake_frac")))
            prev=x["well_remaining_m3"]
        close(opening-r["well_remaining_m3"],r["water_m3"])
        close(sum(x["source_withdrawal_m3"] for x in trace),r["water_m3"],.001*len(rows))
        delivered=sum(x["water_delivered_m3"] for x in trace)
        metrics.update(opening_well_m3=opening,daily_pump_capacity_m3=arm.pump_m3_d,
                       first_depleted_day=next((x["index"] for x in trace if x["well_remaining_m3"]<=.001),None),
                       days_unfilled_with_stock=sum(x["unfilled_request_m3"]>1 and x["well_remaining_m3"]>1 for x in trace),
                       energy_kwh_per_delivered_m3=r["energy_kwh"]/delivered,delivered_m3=delivered,
                       high_weight_unfilled_m3=sum(x["unfilled_request_m3"] for x in trace if 55<=x["index"]<=117),
                       other_unfilled_m3=sum(x["unfilled_request_m3"] for x in trace if not 55<=x["index"]<=117))
        yield cell([stock,pump],workload,fingerprint([r["initial_soil_m3"],opening,"clean",m.N_CAP_KG]),metrics,trace)
