"""Prove the integer pass-load ceiling and separate pipeline inventory from queue excess."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics

from sizing import rates, resources

HERE = Path(__file__).resolve().parent
P = json.loads((HERE/"protocol.json").read_bytes())
EPS = P["tolerance"]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def close(a,b):
    need(abs(a-b)<=EPS, f"Inconsistent quantity {a}, {b}")


def certify(data, name, budget):
    proof = data["proof"][name]
    tools = data["tools"]
    per = rates(tools,data["visits"],uniform=name=="uniform")
    target = Fraction(proof["optimum"]["rate_fraction"])
    counts = {k:math.ceil(target/v) for k,v in per.items()}
    need(counts==proof["optimum"]["tools"]==data["allocations"][name],"Wrong minimum counts")
    actual = resources(tools,counts)
    need(all(actual[k]<=budget[k] for k in budget) and actual==proof["optimum"]["resources"],"Infeasible plan")
    need(min(per[k]*v for k,v in counts.items())==target,"Claimed ceiling is loose")
    # Any strictly higher rate requires at least floor(q/r)+1 in *every* class.
    strict = {k:math.floor(target/v)+1 for k,v in per.items()}
    cost = resources(tools,strict)
    impossible = sorted(k for k in budget if cost[k]>budget[k])
    need(impossible and impossible==sorted(proof["binding_budgets"]),"Strict improvement is feasible")
    need(strict==proof["first_infeasible"]["tools"] and cost==proof["first_infeasible"]["resources"]
         and min(per[k]*v for k,v in strict.items())==Fraction(proof["first_infeasible"]["rate_fraction"]),
         "Upper certificate mismatch")


def inventory(cell,score_start):
    initial, result = cell["from_opening"],cell["output"]
    starts = cell["starts"]
    horizon = len(starts)
    duration = horizon-score_start
    close(sum(starts),initial["starts_wpd"]*horizon)
    close(sum(starts[score_start:]),result["starts_wpd"]*duration)
    close(sum(starts)-initial["out_wpd"]*horizon,result["backlog_wafers"])
    close(initial["backlog_wafers"],result["backlog_wafers"])
    close(result["cost_usd_per_good_wafer"]*result["good_wpd"],result["operational_cost_musd_day"]*1e6)
    close(result["good_wpd"],
          result["yield_pct"]*result["out_wpd"]/100)
    close(result["kwh_per_good_wafer"]*result["good_wpd"],result["energy_mwh_day"]*1000)
    lag_floor = sum(starts[-71:])
    excess = result["backlog_wafers"]-lag_floor
    need(excess>=-EPS and result["cycle_time_days"]>=72-EPS,"Output preceded the serial stage bound")
    return {"minimum_pipeline_inventory":lag_floor,"above_pipeline_floor":excess}


def build():
    raw = gzip.decompress((HERE/"observations.json.gz").read_bytes())
    data = json.loads(raw)
    anchor = json.loads((HERE.parent/"native_models/central/records/D16.json").read_bytes())
    need(data["protocol_sha256"]==hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest()
         and data["kernel_sha256"]==anchor["source_kernel_sha256"],"Source or design changed")
    tools = data["tools"]
    original = {k:v[0] for k,v in tools.items()}
    need(data["allocations"]["original"]==original and sum(data["visits"].values())==210,"Original design")
    budget = resources(tools,original)
    for name in ("balanced","uniform"):
        certify(data,name,budget)
    ceilings = {k:min(rates(tools,data["visits"])[sector]*count for sector,count in vec.items())
                for k,vec in data["allocations"].items()}
    anchors = []
    for arm,cell in zip(("reference","contrast"),data["anchors"],strict=True):
        need(all(cell["output"][k]==v for k,v in anchor[arm].items()),"Historical arm mismatch")
        anchors.append(inventory(cell,45))
    need([(r["condition"],r["seed"]) for r in data["pairs"]]==list(itertools.product(P["conditions"],P["seeds"])),
         "Incomplete paired cases")
    protected = ["energy_mwh_day","kwh_per_good_wafer","cost_usd_per_good_wafer","operational_cost_musd_day",
                 "wip_avg","wip_max","backlog_wafers","cycle_time_days","material_loss_t_day","yield_pct"]
    panels = {}
    for condition in P["conditions"]:
        pairs = []
        for trial in data["pairs"]:
            if trial["condition"]!=condition:
                continue
            cells = trial["cells"]
            need(set(cells)==set(data["allocations"]) and len({c["workload_sha256"] for c in cells.values()})==1,
                 "Mismatched arms")
            items = {}
            for name,cell in cells.items():
                need(cell["starts"]==cells["original"]["starts"] and len(cell["starts"])==P["days"]
                     and cell["output"]["seed"]==trial["seed"],"Start stream changed")
                items[name]=inventory(cell,P["score_start"])
            diffs = {}
            for name in ("balanced","uniform"):
                delta = {k:cells[name]["output"][k]-cells["original"]["output"][k] for k in protected+["good_wpd"]}
                regressions = [k for k in protected if (-delta[k] if k=="yield_pct" else delta[k])>EPS]
                diffs[name] = {"changes":delta,"regressions":regressions}
            pairs.append({"seed":trial["seed"],"inventory":items,"versus_original":diffs})
        summary = {}
        for name in ("balanced","uniform"):
            effects = [r["versus_original"][name] for r in pairs]
            means = {k:statistics.mean(e["changes"][k] for e in effects) for k in protected+["good_wpd"]}
            half = 2.200985160082949*statistics.stdev(e["changes"]["good_wpd"] for e in effects)/math.sqrt(len(effects))
            lower,upper = means["good_wpd"]-half,means["good_wpd"]+half
            counts = Counter(k for e in effects for k in e["regressions"])
            summary[name] = {"mean_changes":means,"paired_95_good_wpd":[lower,upper],"primary_pass":lower>13,
                             "regressions":dict(counts),"all_protected":not counts}
        panels[condition]={"summary":summary,"cases":pairs}
    return {"payload_sha256":hashlib.sha256(raw).hexdigest(),"budget":budget,
            "nominal_rate_bounds_wafers_day":{k:float(v) for k,v in ceilings.items()},
            "historical_inventory":anchors,"panels":panels}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    result=build()
    path=HERE/"results.json"
    if ap.parse_args().write:
        path.write_bytes((json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    need(json.loads(path.read_bytes())==result,"Stored fab results differ")
    print(result["budget"],result["nominal_rate_bounds_wafers_day"],result["historical_inventory"])
    for k,v in result["panels"].items():
        print(k,v["summary"]["balanced"])
