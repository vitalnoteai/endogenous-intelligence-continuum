"""Preserve the independent lineage as the only sampling unit. Positive differences favor EIC."""
from math import comb
import json
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trial import ARMS, costs, require

M = 128
SERVICES = ("D21","D04","D17")
WINS = [k for k in ARMS if k not in {"full","conventional","restored"}]


def tail(n,w,p=.5):
    return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(w,n+1))


def sign(d, margin):
    d = sorted(d)
    n = len(d)
    wins = sum(x>margin for x in d)
    k = max([i for i in range(1,n//2+1) if tail(n,n-i+1) <= .025/M] or [0])
    low,high = (d[k-1],d[n-k]) if k else (None,None)
    p = tail(n,wins)
    return dict(wins=wins, n=n, margin=margin, mean=sum(d)/n, interval=[low,high], tail=p,
                accepted=bool(k and low>margin and p<=.05/M))


def assess(groups, keys, decisions):
    totals = {d:[] for d in SERVICES}
    for g,key,sub in zip(groups,keys,decisions,strict=True):
        require(all(g[k] == key[k] == sub[k] for k in ("domain","group")),"Group mismatch.")
        require(set(sub["arms"]) == set(ARMS),"Missing study arm.")
        losses = costs(g["worlds"],g["plans"])
        case = {}
        for arm,record in sub["arms"].items():
            value = errors = 0
            for reading, actions in zip((0,1),record["actions"],strict=True):
                require(type(record["calls"][reading]) is int and 0 <= record["calls"][reading] <= 1
                        and len(actions) == 12, "Budget or scope breach.")
                for i,plan in enumerate(actions):
                    require(type(plan) is int and plan in (0,1),"Incomplete decision.")
                    actual = key["tests"][i//2] ^ (i%2) ^ key["probe"] ^ reading
                    value += losses[actual][plan]
                    errors += int(plan != actual)
            case[arm] = dict(total=value, mistakes=errors)
        totals[g["domain"]].append(case)
    report = {}
    for domain, rows in totals.items():
        def delta(a,b="full"):
            return [(r[a]["total"]-r[b]["total"])/24 for r in rows]
        diffs = {arm:sign(delta(arm),.04) for arm in WINS}
        diffs.update(competence=sign(delta("conventional"),-.02),
                     removal=sign(delta("disabled","raw"),-.04),
                     restored_low=sign(delta("restored"),-.02),restored_high=sign(delta("full","restored"),-.02))
        report[domain] = dict(comparisons=diffs, cases=len(rows)*24,
                              mistakes={a:sum(r[a]["mistakes"] for r in rows) for a in ARMS},
                              cost={a:sum(r[a]["total"] for r in rows) for a in ARMS})
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ["input","keys","decisions","out"]:
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    report = assess(*[json.loads(f.read_bytes()) for f in (args.input,args.keys,args.decisions)])
    args.out.write_bytes((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
    for d,r in report.items():
        print(d,{k:v["wins"] for k,v in r["comparisons"].items()},r["mistakes"])
    print("Power at q=.80",tail(64,47,.80))
