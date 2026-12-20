"""Rational bracket certificates for all 216 common architectures, including tied requirements."""
import argparse
from fractions import Fraction as F
import gzip
import hashlib
import itertools
import json
from search import P, HERE, cases, plant, evaluate, dominates


def need(ok):
    if not ok:
        raise ValueError("Capacity certificate failed")


def reconstruct(row, v, gain):
    # Independent exact material account. Charge accepted is expressed on the stock side.
    p = row["profile"]
    capacity = F(p["capacity"])
    K = store = F(p["reserve_cap"])
    wear = supplied = service = spilled = losses = 0
    eff = 1 if v[2] else F(p["charge_eff"])
    for t,(c,r,f) in enumerate(row["inputs"]*5):
        work = F(c)+F(r)
        available = max(0,capacity*gain*(1 if v[0] else F(f))-F(p["capacity_loss"])*wear)
        release = work-min(available,work)
        need(release<=min(store,F(p["mobilize_cap"])*F(v[3])))
        excess = available+release-work
        added = min(K-store,eff*min(excess,F(p["recharge_cap"])*F(v[4])))
        store += added-release
        wear = F(p["decay"])*wear + (0 if v[1] else F(p["burden_per_m"])*release)
        supplied += available
        service += work
        losses += added/eff-added
        spilled += excess-added/eff
        need(0<=store<=K and min(excess,added)>=0)
        if t%36>=32:
            need(store==K and wear*F(p["capacity_loss"])<=F(p["burden_threshold"])*capacity)
    need(supplied==service+spilled+losses)
    return [float(x) for x in (supplied,service,spilled,losses,wear)]


def verify():
    raw = gzip.decompress((HERE/"search.json.gz").read_bytes())
    sha = hashlib.sha256(raw).hexdigest()
    need(sha=="159bab5f0da112bcef36157cca3e4ba246b2b813d80d71630b776f0598592721")
    source = cases()
    results = {}
    for domain, panel in json.loads(raw).items():
        rows = [r for r in source if r["domain"]==domain]
        need(len(rows)==len(set(panel["seeds"]))==24 and [r["seed"] for r in rows]==panel["seeds"])
        designs = panel["designs"]
        need([tuple(a["vector"]) for a in designs]==list(itertools.product(*P["operators"].values())))
        need(panel["frontier"]==[j for j,b in enumerate(designs) if not any(dominates(a,b) for a in designs)])
        for a in designs:
            need(len(a["trials"])==24 and a["hi"]==max(t[1] for t in a["trials"])
                 and a["lo"]==max(t[0] for t in a["trials"]) and 0<a["hi"]-a["lo"]<=1e-7)
            need(all(evaluate(plant(row,a["vector"]),1)==t[2] and t[2] is not None
                     for row,t in zip(rows,a["trials"])))
        groups = []
        for access,wear,release in itertools.product([0,1],[0,1],[1,1.5,2]):
            # Charge efficiency and input rate are monotone improvements. Prove feasibility
            # at their weakest settings, impossibility at their best, at adjacent grid points.
            matches = [a for a in designs if a["vector"][:2]==[access,wear] and a["vector"][3]==release]
            first,last = matches[0],matches[-1]
            need(len(matches)==6 and len({(m["lo"],m["hi"]) for m in matches})==1)
            terminal = [reconstruct(row,first["vector"],F(first["hi"])) for row in rows]
            worst = max(range(24),key=lambda i:last["trials"][i][0])
            failure = evaluate(plant(rows[worst],last["vector"],True),F(last["lo"]))
            need(failure is not None)
            groups.append(dict(weakest=first["vector"],strongest=last["vector"],
                               lower=first["lo"],upper=first["hi"],failed_seed=rows[worst]["seed"],
                               lower_failure=failure,upper_flows=terminal))
        results[domain] = dict(volume_floor_range=[min(panel["volume_floor"]),max(panel["volume_floor"])],
                               grid_certificates=groups)
    return dict(raw_sha256=sha,domains=results,flow_order=["supply","service","idle","charge_loss","terminal_wear"])


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    output = HERE/"results.json"
    record = verify()
    if ap.parse_args().write:
        output.write_bytes((json.dumps(record,indent=2,allow_nan=False)+"\n").encode())
    need(json.loads(output.read_bytes())==record)
    for d,v in record["domains"].items():
        print(d,[round(x["upper"],5) for x in v["grid_certificates"]])
