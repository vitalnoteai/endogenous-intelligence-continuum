"""Enumerate and certify source, transformation, rate and burden requirements at full demand."""
from fractions import Fraction
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = json.loads((HERE/"protocol.json").read_bytes())


def cases():
    raw = gzip.decompress((HERE/P["input"]).read_bytes())
    if hashlib.sha256(raw).hexdigest()!=P["payload_sha256"]:
        raise ValueError("Panel identity")
    return json.loads(raw)["cases"]


def plant(case, vector, exact=False):
    cast = Fraction if exact else float
    p = {k:cast(v) for k,v in case["profile"].items() if isinstance(v,(int,float))}
    access, wear, loss, release, charge = vector
    inputs = [(cast(c)+cast(r),p["capacity"]*(1 if access else cast(f))) for c,r,f in case["inputs"]]
    return (inputs, p["reserve_cap"], p["mobilize_cap"]*cast(release), p["recharge_cap"]*cast(charge),
            1 if loss else p["charge_eff"], p["decay"], 0 if wear else p["burden_per_m"],
            p["capacity_loss"], p["capacity"]*p["burden_threshold"])


def evaluate(plant, gain):
    inputs, K, M, G, eta, decay, beta, coefficient, limit = plant
    stock, wear = K, 0
    for cycle in range(5):
        for t,(work, supply) in enumerate(inputs):
            gap = work-max(0, gain*supply-coefficient*wear)
            if gap > M:
                return [cycle,t,"release"]
            if gap > stock:
                return [cycle,t,"stock"]
            stock = min(K, stock-max(0,gap)+eta*min(G,max(0,-gap)))
            wear = decay*wear + beta*max(0,gap)
            if t >= 32:
                if stock < K:
                    return [cycle,t,"restoration"]
                if coefficient*wear > limit:
                    return [cycle,t,"burden"]
    return None


def minimum(case, vector):
    system = plant(case,vector)
    fail = evaluate(system,1)
    if not fail:
        return [1,1,None]
    lo,hi = 1,4
    if evaluate(system,hi):
        raise ValueError("Insufficient upper bound")
    while hi-lo>1e-7:
        mid = (lo+hi)/2
        if evaluate(system,mid):
            lo=mid
        else:
            hi=mid
    return [lo,hi,fail]


def dominates(a,b):
    # Discard only if interval order is proved, preserving possible numerical ties.
    return (a["hi"]<=b["lo"] and all(x<=y for x,y in zip(a["vector"],b["vector"])) and
            (a["hi"]<b["lo"] or a["vector"]!=b["vector"]))


def panel(rows):
    designs = []
    for v in itertools.product(*P["operators"].values()):
        trials = [minimum(r,v) for r in rows]
        designs.append(dict(vector=list(v),lo=max(t[0] for t in trials),hi=max(t[1] for t in trials),
                            unity_pass=sum(t[2] is None for t in trials),trials=trials))
    frontier = [i for i,b in enumerate(designs) if not any(dominates(a,b) for a in designs)]
    return dict(seeds=[r["seed"] for r in rows],designs=designs,frontier=frontier,
                volume_floor=[sum(c+r for c,r,_ in x["inputs"])/sum(x["profile"]["capacity"]*f
                              for _,_,f in x["inputs"]) for x in rows])


if __name__=="__main__":
    data = cases()
    results = {d:panel([r for r in data if r["domain"]==d]) for d in ("D02","D03","D04")}
    raw = json.dumps(results,separators=(",",":"),allow_nan=False).encode()
    with (HERE/"search.json.gz").open("xb") as f:
        f.write(gzip.compress(raw,mtime=0))
    print(hashlib.sha256(raw).hexdigest())
