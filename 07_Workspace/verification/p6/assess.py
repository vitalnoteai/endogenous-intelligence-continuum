"""Natural error assessment. Preserve every held-out group, including retry successes."""
from pathlib import Path
import sys
from collections import Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import ARMS,read,require
from verification.paired import contrast


def assess(batch,keys,decisions):
    costs={k:[] for k in ARMS}
    wrong=Counter()
    units={}
    for g,k,d in zip(batch,keys,decisions,strict=True):
        require(all(g[x]==k[x]==d[x] for x in ("domain","group")) and set(d["arms"])==set(ARMS),
                "Inconsistent submission.")
        for arm,record in d["arms"].items():
            delta=[]
            for w,a in zip(k["worlds"],record["actions"],strict=True):
                require(type(a) is int and a in (0,1),"No service.")
                row=g["losses"][w]
                wrong[arm]+=int(row[a]>min(row))
                delta.append(row[a]-min(row))
            require(len(delta)==8,"Incomplete transfer.")
            costs[arm].append(sum(v>0 for v in delta)/8)
            local=units.setdefault(g["domain"],{k:[] for k in ARMS})
            local[arm].append(sum(delta)/8)
    def test(a,b,margin):
        return contrast([x-y for x,y in zip(costs[a],costs[b])],margin,128)
    stats={k:test(k,"repair",.10) for k in ARMS if k!="repair"}
    for k in ("sham","reversed"):
        stats[k+"_lower"]=test(k,"baseline",-.05)
        stats[k+"_upper"]=test("baseline",k,-.05)
    native={d:{a:sum(v)/len(v) for a,v in arms.items()} for d,arms in units.items()}
    return dict(mistakes=wrong,native_regret=native,contrasts=stats,
                passed=all(s["pass_test"] for s in stats.values()))
