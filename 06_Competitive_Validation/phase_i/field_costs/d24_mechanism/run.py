"""Record outcomes of the four preregistered arms using the hash-verified original kernel."""
import argparse
from dataclasses import replace
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import platform
import struct
import sys
import types
from zipfile import ZipFile

import numpy as np
import pandas as pd
import scipy

HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "protocol.json").read_bytes())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def native(archive):
    ids = PROTOCOL["source"]
    with archive.open("rb") as stream:
        require(hashlib.file_digest(stream,"sha256").hexdigest()==ids["outer_sha256"],"Wrong outer bundle")
    registry = json.loads((HERE.parents[1] / "source_inventory/inventory.json").read_bytes())
    row = next(entry for entry in registry["domains"] if entry["domain_id"]=="D24")
    with ZipFile(archive) as bundle:
        inner = bundle.read(row["archive_member"])
    require(digest(inner)==ids["inner_sha256"],"Wrong D24 archive")
    with ZipFile(io.BytesIO(inner)) as z:
        raw = z.read(row["kernel_member"])
        specs = z.read(next(n for n in z.namelist() if n.endswith("/chosen_specifications.csv")))
    require(digest(raw)==ids["kernel_sha256"],"Wrong D24 simulator")
    factors = [float(r["oxygen_transfer_kg_kwh"]) for r in csv.DictReader(io.StringIO(specs.decode("utf-8-sig")))]
    require(factors == [2.0]*7,"Historic transfer coefficients changed")
    mod = types.ModuleType("historical_d24_diagnostic")
    mod.__file__ = row["kernel_member"]
    sys.modules[mod.__name__] = mod
    exec(compile(raw,mod.__file__,"exec"),mod.__dict__)
    return mod, digest(specs)


def instrument(mod, plant, scenario, seed):
    hashes = hashlib.sha256()
    count = 0
    source_code = mod.synthetic_influent.__code__

    def observe(frame,event,result):
        nonlocal count
        if event=="return" and frame.f_code is source_code:
            q, vector, temp, other, fail, delay = result
            hashes.update(struct.pack("<12d",q,*vector,temp,other,fail,delay))
            count+=1

    original_profile = sys.getprofile()
    try:
        sys.setprofile(observe)
        frame = mod.simulate(plant,scenario,seed,days=PROTOCOL["days"])
    finally:
        sys.setprofile(original_profile)
    require(len(frame)==count==PROTOCOL["days"]*24 and np.array_equal(frame.hour,np.arange(count)),
            "Incomplete forcing or time window")
    return frame, hashes.hexdigest()


def maximum(x):
    return float(np.max(np.abs(x)))


def summarize(mod, plant, frame, forcing):
    x = frame.select_dtypes(include="number")
    require(np.isfinite(x.to_numpy()).all() and not frame.isna().any().any(),"Missing or nonfinite native record")
    q = frame.treated_m3
    eta = plant.oxygen_transfer_kg_kwh
    native_duty = frame.oxygen_kg / eta
    components = native_duty + .135*q
    if plant.membrane:
        components += plant.membrane_specific_kwh_m3*q*(1+.24*frame.fouling)
    if plant.biofilm_m3:
        components += .023*q
    quality = {}
    for key in ("BOD5_mg_l","TSS_mg_l","NH4_N_mg_l","TN_mg_l","TP_mg_l","COD_mg_l"):
        quality[key] = {"weighted_mean":float(np.average(frame[key],weights=q)), "max":float(frame[key].max())}
    summary = {"input_sha256":forcing, "hours":len(frame),"nameplate_kW":plant.blower_kw,
               "transfer_kg_per_kWh":eta,"capital_multiplier":plant.capital_multiplier,
               "capital_surrogate_USD":mod.capex(plant),"component_energy_error_max_kWh":maximum(frame.energy_kwh-components),
               "net_energy_error_max_kWh":maximum(frame.net_energy_kwh-(frame.energy_kwh-frame.chp_kwh)),
               "minimum_margin_above_energy_floor_kWh":float((components-.09*q).min()),
               "joint_goal_missed_hours":int((~frame.design_goal_met).sum()),
               "equipment_loss_hours":int((frame.equipment_loss>0).sum()),"effluent":quality,
               "minimum_hydraulic_reserve_m3":float(frame.accessible_hydraulic_reserve_m3.min()),
               "minimum_transfer_reserve_kg_h":float(frame.accessible_oxygen_reserve_kg_h.min()),
               "minimum_nonnegative_oxygen_duty_kg":float(frame.oxygen_kg.min()),
               "max_hourly_energy_kWh":float(frame.energy_kwh.max()),"minimum_treated_m3":float(q.min()),
               "sums":{k:float(frame[k].sum()) for k in ("treated_m3","input_m3","overflow_m3",
                        "oxygen_kg","energy_kwh","net_energy_kwh","chp_kwh","operating_cost_usd")},
               "grid_purchases_kWh":float(frame.net_energy_kwh.clip(lower=0).sum())}
    return summary


def pair(mod, base, scenario, seed):
    summaries = {}
    deltas = {}
    hours = None
    for label,(rating,coeff) in PROTOCOL["arms"].items():
        p = replace(base,blower_kw=base.blower_kw*rating,
                    oxygen_transfer_kg_kwh=base.oxygen_transfer_kg_kwh*coeff)
        frame,forcing = instrument(mod,p,scenario,seed)
        summaries[label] = summarize(mod,p,frame,forcing)
        if label=="reference":
            ref = frame
            continue
        same = sorted(set(ref.select_dtypes(include="number").columns) -
                      {"energy_kwh","net_energy_kwh","operating_cost_usd"})
        full_delta = ref.energy_kwh - frame.energy_kwh
        purchase_delta = ref.net_energy_kwh.clip(lower=0) - frame.net_energy_kwh.clip(lower=0)
        bill = ref.operating_cost_usd - frame.operating_cost_usd
        deltas[label] = {"numeric_max_abs":{k:maximum(frame[k]-ref[k]) for k in same},
                         "boolean_mismatch_hours":int((frame.design_goal_met!=ref.design_goal_met).sum()),
                         "gross_saving_kWh":float(full_delta.sum()),
                         "purchase_saving_kWh":float(purchase_delta.sum()),
                         "operating_saving_USD":float(bill.sum()),
                         "max_hourly_non_grid_cost_delta_USD":maximum(bill-.13*purchase_delta),
                         "capacity_product_difference_kg_h":p.blower_kw*p.oxygen_transfer_kg_kwh-
                             base.blower_kw*base.oxygen_transfer_kg_kwh,
                         "capital_equation_error_USD":abs(mod.capex(base)-mod.capex(p)-
                             1750*(base.blower_kw-p.blower_kw)*base.capital_multiplier)}
        if label=="reciprocal":
            predicted = ref.oxygen_kg/base.oxygen_transfer_kg_kwh*(1-1/coeff)
            deltas[label]["max_hourly_reciprocal_error_kWh"]=maximum(full_delta-predicted)
            hours = np.column_stack((ref.treated_m3,ref.oxygen_kg,ref.energy_kwh,frame.energy_kwh,
                                     ref.net_energy_kwh,frame.net_energy_kwh,bill)).tolist()
    return {"plant":base.name,"scenario":scenario,"seed":seed,"arms":summaries,
            "relative_to_reference":deltas,"paired_hours":hours}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    mod,spec_sha=native(args.archive)
    designs=[*mod.BASELINES[:2],mod.generated_candidates(314159,n=3)[-1]]
    require(len(designs)==3 and len({p.name for p in designs})==3,"Unexpected architecture registry")
    results={"source":PROTOCOL["source"],"chosen_specs_sha256":spec_sha,
             "versions":{"python":platform.python_version(),"numpy":np.__version__,"pandas":pd.__version__,"scipy":scipy.__version__},
             "paired_hour_columns":["treated_m3","oxygen_kg","reference_kWh","reciprocal_kWh",
                                    "reference_net_kWh","reciprocal_net_kWh","operating_USD_difference"],
             "pairs":[]}
    for design in designs:
        for scenario in PROTOCOL["scenarios"]:
            for seed in PROTOCOL["seeds"]:
                results["pairs"].append(pair(mod,design,scenario,seed))
    out=HERE/"native.json.gz"
    payload=(json.dumps(results,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
    if args.write:
        out.write_bytes(gzip.compress(payload,mtime=0))
    require(gzip.decompress(out.read_bytes())==payload,"Original simulation outcomes or runtime changed")
    print(len(results["pairs"]),"contexts,",len(results["pairs"])*4,"simulations, uncompressed receipt",digest(payload))


if __name__=="__main__":
    main()
