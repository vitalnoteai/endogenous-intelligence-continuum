"""Audit all daily supply caps, per-season transfers and a dispatch-independent demand floor."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
P = json.loads((HERE/"protocol.json").read_bytes())
UP = ("final_soil_m3", "pond_remaining_m3", "well_remaining_m3", "seasonal_margin_usd")
DOWN = ("water_m3", "energy_kwh", "labour_hours", "lifecycle_annual_cost_usd",
        "nitrogen_leached_kg", "unfilled_m3", "inaccessible_service_days")
OTHER = ("yield_t_ha", "irrigation_request_m3", "delivered_m3", "unmet_days", "unmet_days_at_empty_well",
         "midseason_well_m3", "harvest_t", "infrastructure_capex_usd")


def need(test, message):
    if not test:
        raise ValueError(message)


def close(left, right, tolerance=1e-6):
    need(abs(left-right) <= tolerance, f"Account mismatch {left} {right}")


def audit(arm, result, floor, ceiling, weather, equipment):
    data = dict(result["summary"])
    daily = result["daily"]
    stock = P["initial_water_m3"]
    capacity = P["capacity_m3_d"]
    need(len(daily)==150 and data["seed"]==weather["seed"] and data["architecture"]==P["architecture"],
         "Workload mismatch")
    close(sum(weather["rain_mm"]),data["rain_mm"])
    close(data["infrastructure_capex_usd"],100*equipment["capex_ha"])
    close(data["water_balance_residual_m3"],0.)
    unmet = 0
    inaccessible = 0
    for i,(day, opening, cap, drawn, pond, served, requested, end) in enumerate(daily):
        need(day==i and min(opening,cap,drawn,pond,served,requested,end) >= -1e-6,"Invalid daily quantity")
        close(opening,stock,.0011)
        close(opening-drawn,end,.0011)
        close(drawn+pond,served,.0011)
        need(requested+.0011>=floor[i] and served<=ceiling+.0011 and drawn<=cap+.0011, "Flow bound")
        if arm in ("calendar","reversed","uniform"):
            first,last = (32,94) if arm=="reversed" else (55,117)
            high = max(0,last-max(day,first)+1)
            weight = 1.6 if first<=day<=last else .52
            share = weight/(1.6*high+.52*(150-day-high))
            if arm=="uniform":
                share = 1/(150-day)
            expected = min(capacity,opening*share)
        else:
            expected = min(opening,capacity*(.75 if arm=="fixed_75" else 1.))
        close(cap,expected)
        unmet += requested-served>1
        inaccessible += requested-served>1 and end>1
        stock = end
    close(inaccessible,data["inaccessible_service_days"])
    close(stock,data["well_remaining_m3"],.0011)
    close(data["well_remaining_m3"]+data["water_m3"],P["initial_water_m3"])
    close(sum(x[3] for x in daily),data["water_m3"],.2)
    close(sum(x[6] for x in daily),data["irrigation_request_m3"],.2)
    delivered = data["irrigation_request_m3"]*data["irrigation_fulfillment_frac"]
    close(sum(x[5] for x in daily),delivered,.2)
    close(delivered,data["water_m3"]+data["runoff_captured_m3"]-data["pond_remaining_m3"])
    close(data["energy_kwh"],delivered*1000*9.81*equipment["pipe_head_m"]/(3.6e6*.65))
    data.update(unfilled_m3=data["irrigation_request_m3"]-delivered,delivered_m3=delivered,
                unmet_days=unmet,unmet_days_at_empty_well=unmet-inaccessible,
                midseason_well_m3=sum(x[3] for x in daily[55:118]))
    return {k:data[k] for k in UP+DOWN+OTHER}


def paired(values):
    mean = statistics.mean(values)
    radius = 2.093024054408263*statistics.stdev(values)/math.sqrt(len(values))
    return {"mean":mean,"paired_95_interval":[mean-radius,mean+radius]}


def build():
    raw = gzip.decompress((HERE/"observations.json.gz").read_bytes())
    water = json.loads(raw)
    weather = json.loads(gzip.decompress((HERE/"weather.json.gz").read_bytes()))
    need(hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest()==water["protocol_sha256"],"Protocol")
    orig = json.loads((HERE.parent/"models/observations/D25.json").read_bytes())
    need(water["kernel_sha256"]==orig["kernel_sha256"],"Original source")
    need([r["seed"] for r in water["cases"]]==P["seeds"],"Seed panel")
    equipment = water["equipment"]
    cap = 4*equipment["feeder_m3_d"]
    rows = []
    for r,w in zip(water["cases"],weather["weather"],strict=True):
        need(w["seed"]==r["seed"] and w["weather_sha256"]==r["weather_sha256"] and set(r["arms"])==set(P["arms"]),
             "Weather or arm differs")
        floor = [1000*min(17,max(0,2*et*kc/equipment["water_eff"])) for et,kc in
                 zip(w["et0_mm"],weather["crop_coefficients"],strict=True)]
        need(len(floor)==150 and len(w["rain_mm"])==150,"Season length")
        arms = {a:audit(a,r["arms"][a],floor,cap,w,equipment) for a in P["arms"]}
        # Upper bound permits even physically unrealistic capture of the full eligible rain share.
        max_water = P["initial_water_m3"]+sum(w["rain_mm"])*1000*equipment["storm_capture"]
        min_gap = max(0.,sum(floor)-max_water,sum(max(0.,f-cap) for f in floor))
        for x in arms.values():
            need(x["unfilled_m3"]+1e-6>=min_gap,"Demand floor invalid")
        rows.append({"seed":r["seed"],"arms":arms,"minimum_unfillable_request_m3":min_gap,
                     "days_request_floor_exceeds_distribution":sum(v>cap for v in floor)})
    comparisons = {}
    for arm in P["arms"]:
        if arm=="calendar":
            continue
        worse = Counter()
        protected = 0
        contrasts = []
        for row in rows:
            tested,control = row["arms"]["calendar"],row["arms"][arm]
            delta = {k:tested[k]-control[k] for k in tested}
            adverse = [k for k in UP if delta[k]<-1e-6] + [k for k in DOWN if delta[k]>1e-6]
            if abs(delta["infrastructure_capex_usd"])>1e-6:
                adverse.append("infrastructure_capex_usd")
            worse.update(adverse)
            protected += not adverse
            contrasts.append({"seed":row["seed"],"delta":delta,"adverse":adverse})
        diff = paired([x["delta"]["yield_t_ha"] for x in contrasts])
        comparisons[arm] = {"yield_t_ha":diff,"material_yield":diff["paired_95_interval"][0]>.10,
                            "all_protections_held_seeds":protected,"adverse_seed_counts":dict(worse),"pairs":contrasts}
    return {"observations_payload_sha256":hashlib.sha256(raw).hexdigest(),"cases":rows,"calendar_versus":comparisons}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = build()
    path = HERE/"results.json"
    if args.write:
        path.write_bytes((json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    need(json.loads(path.read_bytes())==result,"Stored account differs")
    for k,v in result["calendar_versus"].items():
        print(k,v["yield_t_ha"],v["all_protections_held_seeds"],v["adverse_seed_counts"])
    gaps = [c["minimum_unfillable_request_m3"] for c in result["cases"]]
    print("minimum unfillable water requests by season, m3",min(gaps),max(gaps))
