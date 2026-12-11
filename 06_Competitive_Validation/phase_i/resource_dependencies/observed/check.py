"""Join the observed resource paths to the original meter values and static call sites."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
RAW = "7c60a8c9ac4345c0fd802670b9ee987ccada441a5c789b38d3f7d588c23cbc66"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def target_map(events):
    result = defaultdict(set)
    unique = set()
    for ip, span, name, count in events:
        need(type(ip) is int and ip>=0 and type(count) is int and count>0 and name
             and (ip,name) not in unique and len(span)==4 and span[:2]<=span[2:],"Invalid event")
        result[tuple(span)].add(name)
        unique.add((ip,name))
    return result


def path_check(token, meter, result, amount):
    prefix,sep,expression = token.partition(":")
    root,*parts = (expression if sep else token).split(".")
    if root=="out":
        why = "return[0]" if result=="builtins.tuple" else "return"
    elif root=="global":
        why = "module"
    else:
        why = "module_name" if meter["basis"]=="module_name" else "frame"
    need(meter["basis"]==why and meter["path"][0],"Unexpected projection root")
    for name,(access,field,kind) in zip(parts,meter["path"][1:],strict=True):
        need(field==name and access in ("key","attribute") and kind,"Invalid projection")
    if sep:
        n = meter["cardinality"]
        need(type(n) is int and n>=0,"Reducer missing extent")
        if prefix=="len":
            need(n==amount,"Extent differs from native count")
        else:
            need(prefix=="sum" and len(meter["summands"])==n
                 and abs(sum(meter["summands"])-amount)<1e-7,"Reducer arithmetic differs")


def analyze():
    payload = gzip.decompress((HERE/"observations.json.gz").read_bytes())
    need(hashlib.sha256(payload).hexdigest()==RAW,"Observed payload differs from the repeated measurement")
    graph = json.loads(gzip.decompress((HERE.parent/"dependencies.json.gz").read_bytes()))
    kernels = {d:k for k in graph["kernels"] for d in k["domains"]}
    rows = json.loads(payload)["domains"]
    need([r["domain"] for r in rows]==sorted(kernels),"Missing domain")
    totals = Counter()
    result = []
    for r in rows:
        d = r["domain"]
        k = kernels[d]
        reading = (PHASE/"resource_accounting/readings"/(d+".json")).read_bytes()
        need(r["kernel_sha256"]==k["kernel_sha256"] and
             r["reading_sha256"]==hashlib.sha256(reading).hexdigest()==graph["domains"][d]["reading_sha256"],
             "Identity mismatch")
        calls = []
        amounts = json.loads(reading)
        for arm in ("reference","probe"):
            observed = r[arm]
            need(set(observed["meters"])==set(k["meters"])==set(amounts[arm]),"Meter coverage")
            for name,meter in observed["meters"].items():
                path_check(name,meter,observed["return_type"],amounts[arm][name])
            calls.append(target_map(observed["calls"]))
            totals["observed_call_events"] += sum(entry[3] for entry in observed["calls"])
        matched = {}
        for name, spec in k["meters"].items():
            positions = {tuple(k["nodes"][i][2]) for i in spec["closure"]
                         if k["nodes"][i][:2]==["terminal","opaque.cross-call"]}
            common = positions & calls[0].keys() & calls[1].keys()
            entry = {"indexed_call_sites":len(positions),"observed_in_both":len(common),
                     "different_target_sets":sum(calls[0][s]!=calls[1][s] for s in common),
                     "unseen_in_both":len(positions-calls[0].keys()-calls[1].keys())}
            matched[name]=entry
            totals["bindings"]+=1
            totals["with_function_call_sites"]+=bool(positions)
            totals["with_paired_target_witness"]+=bool(common)
            totals["all_indexed_call_sites_observed_in_each_arm"]+=bool(positions and positions==common)
            totals["with_resolved_return_shape"]+="return-container-or-tuple-shape-unresolved" in spec["flags"]
            totals["with_reducer_check"]+=spec["reducer"] is not None
        result.append({"domain":d,"meters":matched,
                       "call_sites_by_arm":[len(c) for c in calls],
                       "opaque_call_sites_in_meter_function":sum(1 for scope,role,*_ in k["nodes"]
                                                                   if scope=="terminal" and role=="opaque.cross-call")})
    return {"raw_sha256":RAW,"counts":dict(totals),"domains":result}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result = analyze()
    dest = HERE/"findings.json"
    if args.write:
        dest.write_bytes((json.dumps(result,indent=2)+"\n").encode())
    need(json.loads(dest.read_bytes())==result,"Stored dependency join differs")
    print(result["counts"])
