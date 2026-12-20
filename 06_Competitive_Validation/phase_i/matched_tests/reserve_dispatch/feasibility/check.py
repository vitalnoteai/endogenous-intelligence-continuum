"""Recompute the action sets, both selectors, all state balances and the rational boundary."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace

from boundary import P, EPS, exact_envelope, priority

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from reference import options


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(a, b):
    require(math.isclose(a, b, rel_tol=0, abs_tol=EPS), f"Inconsistent observation {a} vs {b}")


def possible(p, s, d, augmented):
    actions = list(options(p, s, d))
    if not augmented:
        return actions
    qc, qr, stock, wear = s
    critical, routine, fraction = d
    c, r = critical+qc, routine+qr
    base = max(0., fraction*p.capacity - wear*p.capacity_loss)
    deficit = (c+r)-base
    give = min(stock, p.mobilize_cap, max(0., deficit))
    take = min(p.recharge_cap, (p.reserve_cap-stock)/p.charge_eff, max(0., -deficit))
    if any(a[0] == (give, take) for a in actions):
        return actions
    yc = min(c, base+give)
    yr = min(r, max(0., base+give-yc-take))
    dc, dr = max(0., c-yc), max(0., r-yr)
    q = (dc,dr) if p.mode == "queued" else (0.,0.)
    end = min(p.reserve_cap, max(0., stock-give+p.charge_eff*take))
    b = p.decay*wear + p.burden_per_m*give
    score = (30*dc/p.capacity + 2.*dr/p.capacity + 3.2*(p.capacity_loss*b)/p.capacity
             + 1.2*(1.-end/p.reserve_cap) + .12*give/p.mobilize_cap)
    actions.append(((give, take), (*q,end,b), score, (yc,yr,dc,dr,base)))
    return sorted(actions, key=lambda a: a[0])


def select(p, s, forecast, augmented, envelope):
    if envelope:
        return min(possible(p,s,forecast[0],augmented), key=lambda x:
                   priority(x[3][2], x[3][3], x[1][2], x[1][3], x[0]))
    beam = [(0., s, None)]
    for k,d in enumerate(forecast):
        layer = []
        for cost, current, first in beam:
            for option in possible(p,current,d,augmented):
                layer.append((cost+.94**k*option[2], option[1], first if k else option))
        beam = sorted(layer, key=lambda x:x[0])[:22]
    return beam[0][2]


def audit(p, inputs, scale, trace, name):
    demand = [(c*scale,r*scale,f) for c,r,f in inputs]
    nominal = [(p.base_critical*scale*(p.overload if 8 <= t < 11 or 26 <= t < 30 else 1.),
                p.base_routine*scale, p.source_loss if 18 <= t < 21 else 1.) for t in range(len(inputs)+4)]
    s = (0., 0., p.reserve_cap, 0.)
    totals = Counter()
    full = True
    for t,(d,record) in enumerate(zip(demand,trace,strict=True)):
        forecast = [d]+nominal[t+1:t+5]
        action,end,_,flow = select(p,s,forecast,name.startswith("augmented"),name.endswith("envelope"))
        yc,yr,dc,dr,base = flow
        give,take = action
        for observed, expected in zip(record, [give,take,base,yc,yr,dc,dr,end[2],end[3],0.], strict=True):
            same(observed,expected)
        idle = base+give-yc-yr-take
        require(idle >= -EPS and min(*flow,*end,*action) >= -EPS and give <= min(s[2],p.mobilize_cap)+EPS
                and take <= p.recharge_cap+EPS and min(give,take) <= EPS, "Resource bound failed")
        same(d[0]+s[0], yc+dc)
        same(d[1]+s[1], yr+dr)
        same(s[2]+base-end[2], yc+yr+idle+(1-p.charge_eff)*take)
        same(end[3], p.decay*s[3]+p.burden_per_m*give)
        totals.update(critical_exposure=dc, routine_exposure=dr, charged=take, mobilized=give, idle=idle,
                      available=base, charge_loss=(1-p.charge_eff)*take, wear_area=end[3],
                      critical_served=yc, routine_served=yr, source_loss_from_burden=p.capacity*d[2]-base)
        full &= dc <= EPS and dr <= EPS
        s = end
    late = trace[-P["persistence_steps"]:]
    minimum_stock = min(x[7] for x in late)
    max_loss = p.capacity_loss*max(x[8] for x in late)
    restored = minimum_stock >= p.reserve_cap-EPS and max_loss <= p.capacity*p.burden_threshold+EPS
    stock_used = p.reserve_cap-s[2]
    source = sum(p.capacity*d[2] for d in demand)
    same(source+stock_used, totals["critical_served"]+totals["routine_served"]+
         totals["charge_loss"]+totals["source_loss_from_burden"]+totals["idle"])
    return dict(totals, close_reserve=s[2], closing_queue=s[0]+s[1], maximum_final_loss=max_loss,
                minimum_final_reserve=minimum_stock, immediate_service=full, restored=restored,
                pass_all=full and restored)


def check_case(row):
    limit = row["limit"]
    test = exact_envelope(row["profile"], row["inputs"])
    lo, hi = limit["lower"],limit["upper"]
    require(0 < lo < hi and hi-lo <= P["bracket_width"] and test(Fraction(lo)) is None
            and test(Fraction(hi)) == limit["upper_failure"] and limit["upper_failure"] is not None
            and test(Fraction(1)) == limit["nominal_failure"], "Invalid rational feasibility bracket")
    require(row["scale"] == lo*P["diagnostic_fraction"] and len(row["inputs"]) == P["steps"], "Workload mismatch")
    p = SimpleNamespace(**row["profile"])
    names = [grid+"_"+selector for grid in ("original","augmented") for selector in ("beam","envelope")]
    require(set(row["trials"]) == set(names), "Missing factorial cell")
    cases = {k:audit(p,row["inputs"],row["scale"],row["trials"][k],k) for k in names}
    return {"seed":row["seed"], "limit":limit, "tested_load_factor":row["scale"], "cells":cases}


def build():
    raw = gzip.decompress((HERE/"traces.json.gz").read_bytes())
    data = json.loads(raw)
    require(data["protocol_sha256"] == hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest(), "Protocol changed")
    prior = json.loads(gzip.decompress((HERE.parent/"measurements.json.gz").read_bytes()))["cases"]
    prior_by_key = {(r["domain"],r["seed"]):r for r in prior}
    original = json.loads((HERE.parent/"protocol.json").read_bytes())["seeds"]
    groups = {"prior":original,"fresh":P["fresh_seeds"]}
    keys = list(itertools.product(P["domains"], original+P["fresh_seeds"]))
    require(len(set(keys)) == len(keys) and keys == [(r["domain"],r["seed"]) for r in data["cases"]], "Case set")
    for row in data["cases"]:
        d, seed = row["domain"], row["seed"]
        require(row["profile"] == prior_by_key[d,original[0]]["profile"], "Changed equipment")
        if seed in original:
            require(row["inputs"] == prior_by_key[d,seed]["demands"], "Historical demand differs")
    reports = []
    for d, (group,seeds) in itertools.product(P["domains"], groups.items()):
        cases = [check_case(r) for r in data["cases"] if r["domain"] == d and r["seed"] in seeds]
        passes = {arm:sum(c["cells"][arm]["pass_all"] for c in cases) for arm in cases[0]["cells"]}
        causes = Counter(c["limit"]["upper_failure"]["constraint"] for c in cases)
        reports.append({"domain":d,"panel":group,"passes":passes,"first_limiting_constraint":dict(causes),
                        "infeasible_nominal":sum(c["limit"]["nominal_failure"] is not None for c in cases),
                        "cases":cases})
    return {"trace_payload_sha256":hashlib.sha256(raw).hexdigest(), "panels":reports}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    record = build()
    file = HERE/"results.json"
    if args.write:
        file.write_bytes((json.dumps(record,indent=2,allow_nan=False)+"\n").encode())
    require(json.loads(file.read_bytes()) == record,"Stored feasibility outcomes differ")
    for r in record["panels"]:
        print(r["domain"],r["panel"],r["passes"],r["first_limiting_constraint"])
