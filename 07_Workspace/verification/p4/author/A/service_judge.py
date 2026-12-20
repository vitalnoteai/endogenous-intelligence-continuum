"""Separate public scorer. No code imports from the learner or the task compiler."""
from itertools import permutations, product
import json
import sys
from pathlib import Path

if not __package__ and "pilot_contract" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pilot_contract as contract


def require(ok, message):
    if not ok:
        raise ValueError(message)


def tank(t, plan):
    require(len(plan) == len(t["demand"]), "Incomplete pumping plan.")
    level = t["initial"]
    trace = []
    energy = 0
    for step, (flow, demand, rate) in enumerate(zip(plan, t["demand"], t["rates"], strict=True)):
        require(type(flow) is int and flow in t["flows"], "Invalid pump action.")
        level += flow - demand
        require(level <= t["capacity"] and level // 100 >= t["minimum_head"], "Tank or pressure limit.")
        energy += flow * rate // 100
        trace.append(dict(period=step+1, flow_m3=flow, served_m3=demand, tank_m3=level, head=level//100))
    require(level == t["initial"], "Final tank balance.")
    return energy, trace


def schedule(t, plan):
    by_id = {j["id"]: j for j in t["jobs"]}
    require(len(plan) == len(by_id) and all(type(j) is str for j in plan)
            and set(plan) == set(by_id), "Missing or repeated work.")
    finished = set()
    end = energy = scrap = late = 0
    trace = []
    for name in plan:
        job = by_id[name]
        gap = 0
        if t["kind"] == "track":
            if trace:
                gap = t["separation"]
        else:
            if trace and job["batch"] != by_id[trace[-1]["id"]]["batch"]:
                gap = t["setup"]
            energy += job["energy"] + gap
            scrap += job["scrap"]
        begin = max(job["release"], end + gap)
        end = begin + job["duration"]
        finished.add(name)
        line = dict(id=name, start=begin, finish=end, late=max(end-job["due"], 0))
        if t["kind"] == "track":
            line["waiting"] = sum(item["release"] <= begin for k, item in by_id.items() if k not in finished)
            require(line["waiting"] <= t["yard"], "Yard capacity.")
        else:
            line.update(energy=energy, scrap=scrap, setup=gap)
        late += line["late"]
        trace.append(line)
    require(end <= t["horizon"], "Overtime.")
    if t["kind"] == "machine":
        require(energy <= t["energy_cap"] and scrap <= t["scrap_cap"], "Energy or scrap limit.")
    return late, trace


def evaluate(t, plan):
    return (tank if t["kind"] == "tank" else schedule)(t, plan)


def reference(t):
    water = t["kind"] == "tank"
    candidates = (product(t["flows"], repeat=len(t["demand"])) if water else
                  permutations(j["id"] for j in t["jobs"]))
    best = None
    tested = valid = 0
    for plan in candidates:
        tested += 1
        try:
            cost, _ = evaluate(t, plan)
        except ValueError:
            continue
        valid += 1
        best = cost if best is None else min(cost, best)
    return dict(optimum=best, tested=tested, feasible=valid)


def grade(t, submission, budget, ref):
    contract.task(t)
    contract.integer(budget, 1)
    s = submission
    require(type(s) is dict and type(s.get("visits")) is int and 0 <= s["visits"] <= budget,
            "Invalid search account.")
    keys = {"status", "visits"}
    missing = [k for k, v in t.items() if v is None]
    if missing:
        require(len(missing) == 1 and set(s) == keys | {"field"} and s["status"] == "request"
                and s["field"] == missing[0] and s["visits"] == 0, "Unjustified measurement request.")
        return dict(verdict="request", field=s["field"])
    if s["status"] == "unresolved":
        require(set(s) == keys, "Unexpected claim.")
        return dict(verdict="unresolved")
    if s["status"] == "infeasible":
        require(set(s) == keys | {"certificate"} and ref["feasible"] == 0 and s["visits"] == 0, "False infeasibility.")
        c = s["certificate"]
        if t["kind"] == "tank":
            lower = sum(t["demand"])
            maximum = len(t["demand"]) * max(t["flows"])
        else:
            lower = sum(j["duration"] for j in t["jobs"])
            maximum = t["horizon"]
        require(type(c) is dict and all(type(v) is int for v in c.values()) and lower > maximum
                and c == dict(required=lower, available=maximum), "Invalid lower bound.")
        return dict(verdict="proved")
    require(s["status"] == "plan" and set(s) == keys | {"plan", "cost"}
            and type(s["plan"]) is list and type(s["cost"]) is int
            and s["visits"] >= (21 if t["kind"] == "tank" else 15),
            "Malformed plan.")
    total, trace = evaluate(t, s["plan"])
    require(s["cost"] == total and ref["optimum"] is not None and total >= ref["optimum"], "Fabricated cost.")
    factor = 1000/sum(t["demand"]) if t["kind"] == "tank" else 1/len(t["jobs"])
    return dict(verdict="valid", cost=total, value=round(total*factor, 6), unit=t["unit"],
                optimal=total == ref["optimum"], best_value=round(ref["optimum"]*factor, 6), trace=trace)


def check(batch):
    contract.batch(batch, ("tasks", "submissions", "budget"))
    require(type(batch["submissions"]) is list, "Expected a submission list.")
    results = []
    for task, pair in zip(batch["tasks"], batch["submissions"], strict=True):
        require(type(pair) is list and len(pair) == 3, "Missing control.")
        ref = None if any(v is None for v in task.values()) else reference(task)
        results.append(dict(reference=ref, assessments=[grade(task, s, batch["budget"], ref) for s in pair]))
    return results


if __name__ == "__main__":
    json.dump(check(contract.loads(sys.stdin.buffer.read())), sys.stdout, allow_nan=False)
