"""Independent paired price and complete-service check for a single P8 campaign."""
import argparse
import gzip
import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import history
import independent
import laws
import alternatives

FAMILIES = laws.FAMILIES
ARMS = ("original","parent","child")
PRICES = ("original","parent","child","external")
M = 512
N = 128
MARGIN = {"original":Fraction(1,10), "parent":Fraction(1,10), "external":Fraction(-1,20)}
check = laws.check


def load(path):
    path = Path(path)
    buf = path.read_bytes()
    if path.suffix == ".gz":
        buf = gzip.decompress(buf)
    def unique(pairs):
        obj = dict(pairs)
        check(len(obj) == len(pairs), "duplicate key")
        return obj
    return json.loads(buf,object_pairs_hook=unique)


def write(path, obj):
    dest = Path(path)
    data = laws.canonical(obj) + b"\n"
    dest.write_bytes(gzip.compress(data, mtime=0) if dest.suffix == ".gz" else data)


def lower_rank(n):
    # Choose largest k with P(Binomial(n,.5) < k) <= .05/(2*M).
    mass = 0
    for k in range(n+1):
        mass += math.comb(n,k)
        if 40*M*mass > 1 << n:
            return k
    raise ValueError("rank")


def contrast(pairs, ref, pilot):
    margin = MARGIN[ref]
    oriented = sorted(Fraction(p[ref]-p["child"],p[ref]) for p in pairs)
    n = len(oriented)
    check(n == (16 if pilot else N))
    k = lower_rank(n)
    wins = sum(x > margin for x in oriented)
    tail = Fraction(sum(math.comb(n,j) for j in range(wins,n+1)), 1 << n)
    lo, hi = oriented[k-1], oriented[n-k]
    return dict(margin=float(margin), median=float((oriented[n//2]+oriented[(n-1)//2])/2),
                interval=[float(lo),float(hi)], ranks=[k,n+1-k], n=n,
                wins=wins, equality=oriented.count(margin), p=float(tail),
                upper_adjusted_p=min(1,float(tail*M)), unique_ratios=len(set(oriented)),
                passed=(lo > margin and 20*M*tail <= 1) if not pilot else None)


def summary(f, raw, design, pilot):
    pairs = [r["ticks"] for r in raw]
    stats = {ref:contrast(pairs,ref,pilot) for ref in MARGIN}
    ok = all(t["passed"] for t in stats.values()) if not pilot else None
    return dict(family=f, unit=laws.UNITS[f], eligible_lineages=len(raw),
                episodes=len(raw)*3, complete_at_exact_optimum=len(raw)*3, design=design,
                prices_in_128ths={k:sum(p[k] for p in pairs) for k in PRICES},
                tests=stats, raw=raw, passed=ok)


def _route(rule, site):
    return rule.get(str(site), history.universal()["program"])


def rates(domain):
    return dict(original=33,parent=domain["prior"],child=domain["cumulative"],external=0)


def pricing(domain):
    out = rates(domain)
    plans = []
    for site in range(3):
        probes = {name:_route(domain.get(name,{}),site)["probes"] for name in ARMS}
        probes["external"] = independent.schedule()
        for name,shots in probes.items():
            check(1 <= len(shots) <= 64 and len(set(shots)) == len(shots), "credit cap")
            out[name] += N*(len(shots)+1)
        plans.append(probes)
    check(max(out.values()) <= 3*80*N, "aggregate credit cap")
    return out, plans


def deployment(task, data, best):
    hidden = laws.verify_exam(task,data,best)
    native = laws.native(task,hidden)
    check(native["violations"] == 0, "service failures")
    return dict(artifact=laws.sha(laws.artifact(task,best)),native=native)


def external(data, best, forecast, sensitivity):
    probes = independent.schedule()
    paid = [data[p] for p in probes]
    reply = independent.solve(paid)
    check(reply["setting"] == best and reply["forecast"] == data, "comparator error")
    record = dict(setting=best, queries=len(paid), forecast=forecast, observed=laws.sha(paid))
    adaptive = None
    if sensitivity:
        trial = independent.adaptive(data.__getitem__)
        check(trial["setting"] == best and trial["forecast"] == data,"adaptive error")
        adaptive = trial["probes"]
    return record, adaptive


def setup(service, domain):
    plans = {}
    for site in range(3):
        plans[site] = {arm:_route(domain.get(arm,{}), site) for arm in ARMS}
    fees,shots = pricing(domain)
    return plans, fees, dict(fees=rates(domain), probes=shots, calibrated=domain["site"])


def episode(task, record, policies, shots, wire, sensitivity):
    family, group, site = history.address(task)
    check(type(record) is dict and set(record) == {"family","group","site","arms"}
          and set(record["arms"]) == set(ARMS), "submission coverage")
    history.same(history.address(record), (family,group,site), "mismatched episode")
    data = laws.table(task)
    best, forecast = laws.optimum(data), laws.sha(data)
    # The independent solver has only its 21 paid answers. Hidden responses
    # are checked after it has supplied its complete prediction.
    solver, adaptive = external(data,best,forecast,sensitivity)
    verification = deployment(task,data,best)
    for name in ARMS:
        arm = record["arms"][name]
        policy = policies[name]
        history.verify_rule(policy,data)
        public = history.response(policy,data,best,forecast)
        check(public["queries"]+1 <= 80, "credit limit")
        history.same(arm, dict(public,**verification), f"{family}/{group}/{site}/{name}")
        if wire is not None:
            wire.submit(name,dict(program=policy, answers=[data[x] for x in shots[name]]),public)
    return dict(external=solver, **verification, adaptive=adaptive)


def grade(tasks, seal, records, *, pilot=False, wire=None, prior=None, sensitivity=True):
    n = 16 if pilot else N
    independent.verify_design()
    history.programs(seal,prior)
    check(type(tasks) is list and type(records) is list and len(tasks) == len(records) == 30*n*3,
          "incomplete or surplus task lineage")
    tasks = sorted(tasks,key=history.address)
    families = {}
    index = 0
    layouts = {}
    names = set()
    for f in FAMILIES:
        domain = seal["domains"][f]
        policies, fees, design = setup(f,domain)
        raw = []
        for g in range(n):
            episodes = []
            for site in range(3):
                t,record = tasks[index],records[index]
                history.same(history.address(t),(f,g,site),"author lineage roster")
                settings = [sum(1 << p for p in b["pins"]) for b in t["blocks"]]
                check(layouts.setdefault((f,site),settings) == settings,"installation changed")
                for block in t["blocks"]:
                    check(block["name"] not in names,"duplicate component identifier")
                    names.add(block["name"])
                episodes.append(episode(t,record,policies[site],design["probes"][site],wire,sensitivity))
                index += 1
            raw.append(dict(group=g,ticks=fees,sites=episodes))
        check(len({tuple(layouts[f,i]) for i in range(3)}) == 3,"duplicate site")
        families[f] = summary(f,raw,design,pilot)
        if sensitivity:
            families[f]["diagnostics"] = alternatives.evaluate(families[f],[layouts[f,i] for i in range(3)])
    if wire is not None:
        wire.finish()
    return dict(generation=seal["generation"], planning=pilot, n=n, M=M, arm_names=list(PRICES),
                unit="1/128 simulator credit", families=families,
                grouped_profiles=[["D02","D03","D04"]], eligible_mechanisms=28,
                passed=(all(s["passed"] for s in families.values()) if not pilot else None))


def brief(score):
    families = score["families"]
    print("Generation",score["generation"],"groups",score["n"],"passed",score["passed"])
    for ref in MARGIN:
        tests = [s["tests"][ref] for s in families.values()]
        print(ref, "lowest median",min(t["median"] for t in tests),
              "lowest strict wins",min(t["wins"] for t in tests))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks")
    parser.add_argument("results")
    parser.add_argument("output")
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--previous")
    args = parser.parse_args()
    root = Path(args.results)
    seal = load(root/"seal.json")
    prior = load(args.previous) if args.previous else None
    result = grade(load(args.tasks),seal,load(root/"records.json.gz"),pilot=args.pilot,prior=prior)
    brief(result)
    write(args.output,result)

