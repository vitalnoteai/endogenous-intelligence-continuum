"""Recompute the local finite baseline. The test generator is separate from the runtime."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from translator.checks import (allocations, all_classes, circuits, connected, decisions,
                               declarations, perturbations)
from translator.finite import apply
from translator.campaigns import retrospective
from translator.model import example, translate, revision
from translator.operators import probes
from translator.proof import verify
from translator.records import HERE, registry, signature, require


def fresh(seed, count=32, *, routing=False):
    """New names, loads, readings, costs, routes, shared stocks and delays.

    Independent oracle for a single shared lot per action. No graph or compiler calls in scoring.
    """
    rng = Random(seed)
    counts, sizes, evidence = Counter(), Counter(), []
    replays, cells = 0, 0
    for _ in range(count):
        spec = example()
        spec["base"].update(service_capacity=10)
        spec["actions"], spec["worlds"] = [], []
        sensors = rng.sample(["left","right","total","parity","noisy"],rng.randint(1,5))
        spec["costs"] = {k:rng.randrange(7) for k in sensors}
        for i in range(rng.randint(2,5)):
            r = {j:rng.randrange(3) for j in ("reason","verify") if rng.randrange(4)}
            r["protected"] = 0
            lot = dict(id="pool", capacity=rng.randint(2,6),available=rng.randrange(2),routes=r)
            spec["actions"].append(dict(id=f"route {i} {rng.randrange(10000)}",lots=[lot],
                                   values=dict(requested=4,destination="local")))
        oracle = []
        for _ in range(rng.randint(2,6)):
            x, y = rng.randrange(3), rng.randrange(3)
            demand = {"reason":x,"verify":y,"protected":1}
            needs = [dict(id=k,units=n,deadline=4 if k=="protected" else 2) for k,n in demand.items()]
            readings = dict(total=x+y,left=x,right=y,parity=(x+y)%2,noisy=rng.randrange(3))
            spec["worlds"].append(dict(values=readings,needs=needs))
            allowed = set()
            for a in spec["actions"]:
                lot = a["lots"][0]
                if lot["capacity"] >= x+y+1 and all(
                        not n or lot["routes"].get(k,99)+lot["available"] <= (4 if k=="protected" else 2)
                        for k,n in demand.items()):
                    allowed.add(a["id"])
            oracle.append(allowed)
        if routing:
            # Each observation measures work in a subset of the queues. No queue identity
            # is an observation. Every pair of distinct queues can share a worker route,
            # but no route can serve all queues. The oracle tests membership directly.
            n = rng.randint(4,7)
            jobs = [f"job {i}" for i in range(n)]
            pairs = list(combinations(jobs,2))
            rng.shuffle(pairs)
            spec["actions"], spec["worlds"], oracle = [], [], []
            for i,pair in enumerate(pairs):
                lot = dict(id="shared",capacity=2,available=1,
                           routes={**{j:rng.randrange(2) for j in pair},"protected":0})
                spec["actions"].append(dict(id=f"choice {i}",lots=[lot],
                                       values=dict(requested=4,destination="local")))
            sensors = ["load_"+str(i) for i in range(rng.randint(2,7))]
            groups = {s:rng.sample(jobs,rng.randint(1,n-1)) for s in sensors}
            spec["costs"] = {s:rng.randrange(1,8) for s in sensors}
            for job in jobs:
                readings = {s:int(job in group) for s,group in groups.items()}
                needs = [dict(id=k,units=int(k==job),deadline=2) for k in jobs]
                needs.append(dict(id="protected",units=1,deadline=4))
                spec["worlds"].append(dict(values=dict(readings,total=1),needs=needs))
                oracle.append({a["id"] for pair,a in zip(pairs,spec["actions"]) if job in pair})
        scores = []
        for size in range(len(sensors)+1):
            for keys in combinations(sorted(sensors),size):
                groups = {}
                for w, choices in zip(spec["worlds"],oracle):
                    key = tuple(w["values"][k] for k in keys)
                    if key not in groups:
                        groups[key] = set(choices)
                    else:
                        groups[key] &= choices
                if all(groups.values()):
                    scores.append((sum(spec["costs"][k] for k in keys),size,list(keys)))
        expected = "realized" if scores else "indistinguishable" if all(oracle) else "infeasible"
        out = translate(spec)
        require(out["state"]==expected and list(map(set,out["alternatives"]))==oracle,"New case mismatch")
        require(len(out["modules"])==28,"Incomplete service test")
        if scores:
            selected = out["measurements"]
            sizes[str(len(selected))] += 1
            require((out["cost"],len(selected),selected)==min(scores),"Nonminimal observation set")
            for w, choices in zip(spec["worlds"],oracle):
                require(apply(out["policy"],{k:w["values"][k] for k in selected}) in choices,
                        "Invalid new-case decision")
                replays += 1
        cells += len(spec["actions"])*len(spec["worlds"])
        counts[expected] += 1
        evidence.append(dict(profile=signature(spec),outcome=signature(out)))
    return dict(seed=seed,profiles=count,states=dict(counts),selected_counts=dict(sizes),decisions_replayed=replays,
                world_action_pairs=cells,run_digest=signature(evidence))


def baseline():
    verify()
    d = registry()
    p = probes()
    sample = translate(example())
    altered = example()
    altered["costs"] = {"total":0}
    blind = translate(altered)
    require(blind["state"]=="indistinguishable","Hidden-state leak")
    for action in altered["actions"]:
        action["lots"][0]["capacity"] = 1
    short = translate(altered)
    require(short["state"]=="infeasible","Shared worker reused")
    return dict(
        scope="Offline finite software translation. No clinical, deployment, discovery or intelligence claim.",
        source=d["revision"], translator=revision(), modules=d["modules"],
        sections=sum(len(r["sections"]) for r in d["classes"].values()),
        constraints=dict(Counter(r["mode"] for r in d["axioms"].values())),
        predicates=len(d["predicates"]),
        declarations=declarations(), graph=connected(),
        relations_without_graph_examples=[k for k,r in d["relations"].items() if not r["links"]],
        class_questions=len(p), effective_inputs=sum(len(x["witnesses"]) for x in p.values()),
        operator_valuations=sum(x["valuations"] for x in p.values()), circuits=circuits(),
        global_single_class_reversals=all_classes(), resource_enumerations=allocations(),
        independent_subset_search=decisions(),
        service={k:sample[k] for k in ("profile","cost","measurements","alternatives","policy","replays")},
        service_blockers=dict(no_distinguishing_measurement=blind["state"],insufficient_capacity=short["state"]),
        service_changes=perturbations(),
        new_cases=[fresh(seed) for seed in (0x49495b,0x237a9c,0x462da7)],
        ambiguous_routes=[fresh(seed,routing=True) for seed in (0x7ac129,0xb57e60,0x810dad)],
        historical_budget=retrospective(),
        target_laws_newly_validated_against_external_evidence=0,
        autonomous_intelligence_gain_measured=False,phase_11_retested=False)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    report = baseline()
    body = (json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
    path = HERE/"BASELINE.json"
    if args.write:
        path.write_bytes(body)
    require(body==path.read_bytes(),"Baseline disagreement. Review the change before replacing the record.")
    print("Verified interpreter",report["translator"])
    print(report["global_single_class_reversals"],"class reversals and",len(report["service_changes"]),
          "service changes. Verified",sum(x["profiles"] for key in ("new_cases","ambiguous_routes")
                                          for x in report[key]),"new cases.")
