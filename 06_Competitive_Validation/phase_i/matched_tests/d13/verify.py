"""Audit original binary-coefficient LPs and independently bound every feasible objective."""
import argparse
from fractions import Fraction as F
import gzip
import json
from pathlib import Path

from generate import HERE, P, sha


def row_items(matrix, row):
    start, end = matrix["ptr"][row:row+2]
    return ((matrix["col"][i], F(matrix["values"][i])) for i in range(start, end))


def binary_bound(c, ref):
    residual = list(map(F, c["c"]))
    lower = F(0)
    for key, dual in (("eq", ref["eq_dual"]), ("ub", ref["ub_dual"])):
        for i, (right, raw) in enumerate(zip(c["b"+key], dual, strict=True)):
            y = F(raw) if key == "eq" else min(F(raw), F(0))
            lower += F(right) * y
            for j, coeff in row_items(c[key], i):
                residual[j] -= coeff*y
    for value, (lo, hi) in zip(residual, c["bounds"], strict=True):
        lower += min(value*F(lo), value*F(hi))
    return lower


def audit(c, arm, lower):
    x = list(map(F, arm["primal"]))
    objective = sum(F(v)*p for v,p in zip(c["c"],x,strict=True))*1000
    box = max(max(F(0), F(lo)-v, v-F(hi)) for (lo,hi),v in zip(c["bounds"],x,strict=True))
    violations = {"bounds":box}
    for key in ("eq","ub"):
        residuals = [sum(coeff*x[j] for j,coeff in row_items(c[key],i))-F(rhs)
                     for i,rhs in enumerate(c["b"+key])]
        violations[key] = max(map(abs,residuals)) if key == "eq" else max(F(0),max(residuals))
    blocks = c["blocks"]
    n, a, b = blocks["n"], blocks["offset_shed"], blocks["offset_bat"]
    demand = sum(F(hi) for _,hi in c["bounds"][a:a+n])
    shed = sum(x[a:a+n])
    return {"objective_usd_per_h":float(objective), "objective_minus_lower_bound_usd_per_h":float(objective-lower),
            "audited_feasible_at_tolerance":max(violations.values()) <= F(1,10_000_000),
            "max_constraint_violations":{k:float(v) for k,v in violations.items()},
            "demand_gw":float(demand), "unserved_gw":float(shed), "served_gw":float(demand-shed),
            "storage_dispatch_gw":float(sum(x[b:b+n])), "generation_gw":float(sum(x[:n])),
            "wall_s":arm["wall_s"], "cpu_s":arm["cpu_s"], "job_peak_process_memory_bytes": arm["job_peak_process_memory_bytes"],
            "solver_iterations":arm["iterations"]}


def compute(measurements):
    instance_bytes = gzip.decompress((HERE/"instances.json.gz").read_bytes())
    r = json.loads(gzip.decompress(measurements.read_bytes()))
    c = json.loads(instance_bytes)
    if (sha(instance_bytes)!=r["input_sha256"] or sha((HERE/"protocol.json").read_bytes())!=c["protocol_sha256"]
            or sha((HERE/"generate.py").read_bytes())!=c["generator_sha256"]
            or sha((HERE/"solve.py").read_bytes())!=r["solver_script_sha256"]
            or sha((HERE/"builds.json").read_bytes())!=r["builds_sha256"]):
        raise ValueError("input, protocol or build identity differs")
    rows = {(x["case_id"],x["arm"]):x for x in r["rows"]}
    if len(rows)!=2*len(c["cases"]) or len(r["rows"])!=len(rows) or len({q["affinity_mask"] for q in rows.values()})!=1:
        raise ValueError("paired input or resource coverage differs")
    result=[]
    for case in c["cases"]:
        native, ref = (rows[case["id"],arm] for arm in ("native","reference"))
        if not native["success"] or not ref["success"]:
            result.append({"case":case["id"],"status":"solver_failure","native_status":native["status"],"reference_status":ref["status"]})
            continue
        lower = 1000*binary_bound(case,ref)
        n, g = audit(case,native,lower), audit(case,ref,lower)
        gap = g["objective_minus_lower_bound_usd_per_h"]
        advantage = g["objective_usd_per_h"]-n["objective_usd_per_h"]
        closed = g["audited_feasible_at_tolerance"] and abs(gap) <= .01
        result.append({"case":case["id"],"native":n,"reference":g,"lower_bound_usd_per_h":float(lower),
                       "exact_lower_bound_fraction_usd_per_h":str(lower),"reference_closure_to_cent":closed,
                       "native_cost_advantage_usd_per_h":advantage,"native_material_advantage":closed and
                       n["audited_feasible_at_tolerance"] and advantage>P["material_margin_usd_per_h"]})
    return {"status":"bounded_optimization_comparison","case_count":len(result),"cases":result,
            "measured_scope":"Six fixed synthetic first-dispatch LPs. Separate solver work and constraint evidence.",
            "whole_system_acceptance":False}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--measurements", type=Path, default=HERE/"measurements.json.gz")
    ap.add_argument("--certificate", type=Path, default=HERE/"certificate.json")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    result = compute(args.measurements)
    path = args.certificate
    if args.write and not path.exists():
        path.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8",newline="\n")
    elif args.write or json.loads(path.read_bytes())!=result:
        raise ValueError("stored certificate differs or invalid argument")
    print(json.dumps({"cases":result["case_count"],"reference_bounds_closed_to_one_cent":
        sum(x.get("reference_closure_to_cent",False) for x in result["cases"]),
        "native_material_advantages":sum(x.get("native_material_advantage",False) for x in result["cases"])}))
