"""A retrospective shared-resource calculation using pinned EIC trial receipts."""
from collections import defaultdict
from fractions import Fraction
import gzip
import json

from .model import translate
from .records import HERE, digest, require

ARCHIVE = HERE.parent/"verification"/"p8"
PINS = (
    "bb6cb0d87b2bc8721624464417962c2bb9f03d082d5f0663f7ed9984d696fda7",
    "5c4aa99bc0ab13e11681e7afed89a96e01942a4ee46fa50d7dd12a9306874935",
    "b0b25572b9940eeab35b01ae400441fd86c91796c9252e42345b982f9d58a212",
)
LEDGER = "9763b91fb2c86d8d3383e2353aab39e504f52ff4ef5d30ced17b8339c3ef9999"
ARMS = ("original","parent","child")


def threshold(groups):
    totals = [sum(g.values()) for g in groups]
    top = max(totals)
    routes = {k:0 for k in groups[0]}
    actions = [dict(id="stock "+str(b),values={},lots=[dict(id="pool",capacity=b,available=0,routes=routes)])
               for b in (top-1,top)]
    spec = dict(context="Historical EIC service costs with one shared pool",horizon=1,
                costs={},actions=actions,base=dict(offline=True,prohibited=False),
                worlds=[dict(values={},needs=[dict(id=k,units=v,deadline=1) for k,v in g.items()]) for g in groups],
                laws=[["supply_match","BCSO:0722",{"supply":"delivered","demand":"required"}],
                      ["within_stock","BCSO:0321","delivered <= stock"],
                      ["sufficient","BCSO:0283",{"routable_capacity":"delivered","demand":"required"}]],
                facts=dict(safety="within_stock",authority="offline",preconditions="offline",
                           hard_contraindication="prohibited"),
                goals=["supply_match","sufficient","P005","P007"])
    out = translate(spec)
    require(out.get("policy")=={"choose":actions[1]["id"]} and out["measurements"]==[],
            "Unexpected pooled budget")
    for i,trials in enumerate(out["trials"]):
        less,full = trials
        require(full["feasible"] and len(full["reserve"]["flows"])==30 and
                less["feasible"]==(totals[i]<top) and less["reserve"]["cut"]["capacity"]==min(totals[i],top-1),
                "Invalid budget witness")
    return dict(required_ticks=top,credits=str(Fraction(top,128)),short_by_one_fails=totals.count(top),
                first_tight_group=totals.index(top),replays=out["replays"],profile=out["profile"])


def retrospective():
    import csv
    import io
    raw = (ARCHIVE/"decisions.csv").read_bytes()
    require(digest(raw)==LEDGER,"Changed cost ledger")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    refs = {(r["domain"],int(r["campaign"])):r for r in rows}
    domains = [f"D{i:02}" for i in range(1,31)]
    require(len(rows)==len(refs)==90 and set(refs)=={(d,i) for d in domains for i in range(1,4)},
            "Incomplete ledger")
    result = []
    jobs = 0
    for g,pin in enumerate(PINS,1):
        raw = (ARCHIVE/"results"/str(g)/"records.json.gz").read_bytes()
        require(digest(raw)==pin, "Changed P8 receipts")
        receipts = json.loads(gzip.decompress(raw))
        groups = {a:[defaultdict(int) for _ in range(128)] for a in ARMS}
        seen = set()
        for row in receipts:
            d,i,s = row["family"],int(row["group"]),int(row["site"])
            require(d in domains and i in range(128) and s in range(3) and (d,i,s) not in seen,"Bad site key")
            seen.add((d,i,s))
            before = row["arms"]["original"]
            require(before["native"]["unit"]==refs[d,g]["unit"] and before["native"]["violations"]==0,
                    "Domain unit or service violation")
            for a in ARMS:
                actual = row["arms"][a]
                require(all(before[k]==actual[k] for k in ("native","artifact","setting","forecast")),
                        "Services differ between methods")
                q = actual["queries"]
                require(type(q) is int and q>=0,"Bad query count")
                groups[a][i][d] += 128*(q+1)
        require(len(seen)==30*128*3,"Missing receipt")
        jobs += len(seen)
        for d in domains:
            fees = dict(original=33,parent=int(refs[d,g-1]["preparation"]) if g>1 else 33,
                        child=int(refs[d,g]["preparation"]))
            for a in ARMS:
                for group in groups[a]:
                    group[d] += fees[a]
                observed = sum(group[d] for group in groups[a])
                require(observed==Fraction(refs[d,g][a+"_credits"])*128*128,"Changed domain total")
        result.append(dict(campaign=g,methods={a:threshold(groups[a]) for a in ARMS}))
    return dict(domains=len(domains),matched_jobs=jobs,groups=len(result)*128,campaigns=result,
                receipts=list(PINS),ledger=LEDGER)
