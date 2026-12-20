"""Freeze predicted interventions before a separate service oracle checks them."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.continuum.problem import World, contract, problems
from verification.p1 import regrade
from bridge.kit.engine import need, digest

RAW = "6bb2ee0582e259eb8b14fd1194414add93409c964f77044d8ab11f567811b2ed"


def exercise(blob):
    need(hashlib.sha256(blob).hexdigest() == RAW, "Wrong intervention batch.")
    rows = contract.loads(blob)
    indexed = {(r["domain"], r["group"], r["variant"]): r for r in rows}
    need(len(rows) == len(indexed) == 144, "Wrong batch size.")
    world, records, pending = World(), [], []
    for d in problems.PROFILES:
        for n in range(12):
            def case(v):
                return indexed[(d,n,v)]
            scope = d+"-"+str(n)
            base, changed = case("base")["task"], case("tighter")["task"]
            initial = world.put(scope, base)
            plan = initial["plan"]
            idle = world.predict(scope, [])
            before = world.predict(scope, plan)
            need(not idle["valid"] and before["valid"], "Invalid control.")
            background = world.put(scope+"/control", case("impossible")["task"])
            request = world.put(scope+"/reading", case("missing")["task"])
            m = case("missing")["measurement"]
            need(request["field"] == m["field"], "Wrong sensor.")
            measured = dict(case("missing")["task"], **{m["field"]:m["value"]})
            completed = world.put(scope+"/reading", measured)
            correction = world.put(scope, changed)
            predicted = world.predict(scope, plan)
            need(background["status"] == "infeasible" and completed["status"] == "plan"
                 and not world.live(request["id"]) and world.live(completed["id"]) and world.live(background["id"])
                 and not any(world.live(v["id"]) for v in [initial, idle, before])
                 and world.live(correction["id"]), "Faulty revision or service evidence.")
            record = dict(domain=d, group=n, before=plan, expected=predicted, previous=before,
                          after=correction["plan"], initial_cost=initial["cost"], new_cost=correction["cost"],
                          withheld=idle, proof=background["certificate"], requested=request["field"],
                          resolved=completed["plan"], rollback=correction["invalidated"])
            records.append(record)
            pending.append((base, changed, measured, case("impossible")["task"]))
    seal = digest(records)
    return records, seal, pending


def check(records, seal, pending):
    need(seal == digest(records), "Changed predictions.")
    totals = {d: dict(n=0, exact=0, unchanged=0) for d in problems.PROFILES}
    outcomes = []
    for r, (base, changed, measured, impossible) in zip(records, pending, strict=True):
        def cost(t, actions):
            if t["kind"] == "tank":
                return regrade.water(t, actions)
            jobs = {j["id"]:j for j in t["jobs"]}
            need(len(actions) == len(jobs) and set(actions) == set(jobs), "Invalid service.")
            return regrade.jobs(t, [jobs[a] for a in actions])
        for t, p, value in [(base,r["before"],r["initial_cost"]), (changed,r["after"],r["new_cost"]),
                            (measured,r["resolved"],cost(measured,r["resolved"]))]:
            need(value is not None and cost(t,p) == value == regrade.enumerate_all(t)["optimum"], "Invalid plan.")
        need(regrade.enumerate_all(impossible)["feasible"] == 0, "False obstruction.")
        actual = cost(changed, r["before"])
        totals[r["domain"]]["n"] += 1
        for key, pred in (("exact", r["expected"]), ("unchanged", r["previous"])):
            totals[r["domain"]][key] += int((actual is not None, actual) == (pred["valid"], pred["cost"]))
        outcomes.append(dict(valid=actual is not None, cost=actual))
    need(all(t["exact"] == t["n"] == 12 and t["exact"] > t["unchanged"] for t in totals.values()),
         "Intervention test failed.")
    return dict(input=RAW, forecasts=records, seal=seal, observed=outcomes, totals=totals)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, default=HERE/"author"/"input.json")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    records, seal, pending = exercise(args.input.read_bytes())
    if args.out:
        with args.out.with_suffix(".seal").open("x") as f:
            f.write(seal)
    evidence = check(records, seal, pending)
    if args.out:
        with args.out.open("xb") as f:
            f.write(json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode()+b"\n")
    else:
        need(digest(evidence) == digest(contract.loads((HERE/"evidence.json").read_bytes())), "P2 replay failed.")
    print(evidence["totals"])
