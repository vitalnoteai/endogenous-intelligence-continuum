"""Assess every family before removing the largest contributor. Never hide failed variants."""
import sys
from pathlib import Path
from collections import defaultdict

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import ARMS,read,require
from verification.paired import contrast

M=512
GAIN=[a for a in ARMS if a not in ("full","restored","direct")]


def assess(batch, keys, decisions):
    totals=defaultdict(list)
    for g,k,d in zip(batch,keys,decisions,strict=True):
        require(all(g[x]==k[x]==d[x] for x in ("domain","group")) and g["domain"]!="D15" and
                set(d["arms"])==set(ARMS),"Group mismatch.")
        scores={}
        oracle = [min(g["losses"][v]) for v in k["worlds"]]
        for arm,s in d["arms"].items():
            actions=s["actions"]
            require(len(actions)==len(oracle)==8 and all(type(x) is int and x in (0,1) for x in actions),
                    "Invalid action.")
            values = [g["losses"][v][x] for v,x in zip(k["worlds"],actions)]
            scores[arm]=sum(v-u for v,u in zip(values,oracle))/8
        totals[g["domain"]].append(scores)
    stats={}
    for domain,results in sorted(totals.items()):
        def paired(first,second="full",margin=.1):
            return contrast([r[first]-r[second] for r in results],margin,M)
        comparisons={a:paired(a) for a in GAIN}
        for a in ("no_selector","no_reader"):
            comparisons[a+"_removed"]=paired(a,"reset",-.1)
        comparisons["restored_lower"]=paired("restored","full",-.05)
        comparisons["restored_upper"]=paired("full","restored",-.05)
        comparisons["competence"]=contrast([-r["full"] for r in results],-.05,M)
        stats[domain]=dict(comparisons=comparisons,regret={a:sum(r[a] for r in results)/len(results) for a in ARMS},
                           passed=all(c["pass_test"] for c in comparisons.values()))
    require(len(stats)==4,"Four unrelated families required.")
    drop=min(stats,key=lambda d:(-stats[d]["comparisons"]["reset"]["median"]/.1,d))
    return dict(families=stats,excluded=drop,passed=all(r["comparisons"]["competence"]["pass_test"]
                and (d==drop or r["passed"]) for d,r in stats.items()))
