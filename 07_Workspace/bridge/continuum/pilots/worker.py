"""Trusted finite worker. The only process input is public observations and a search allowance."""
from itertools import combinations
import json
import sys


def options(t, path):
    if t["kind"] == "tank":
        return t["flows"]
    return [j["id"] for j in t["jobs"] if j["id"] not in path]


def advance(t, state, action):
    """Compile public transition laws into a common interface with integer relative features."""
    path, clock, cost, energy, scrap, previous = state
    i = len(path)
    if t["kind"] == "tank":
        level = clock + action - t["demand"][i]
        minimum = t["minimum_head"] * 100
        remaining = t["demand"][i+1:]
        required = t["initial"] - level + sum(remaining)
        if (not minimum <= level <= t["capacity"]
                or not len(remaining)*min(t["flows"]) <= required <= len(remaining)*max(t["flows"])):
            return None
        charge = (action // 100) * t["rates"][i]
        cap = t["capacity"]
        return ((path+[action], level, cost+charge, 0, 0, None),
                [charge*100//(max(t["rates"])*4), action*100//max(t["flows"]),
                 (level-minimum)*100//cap, level*100//cap, t["rates"][i]*100//max(t["rates"])])
    job = next(j for j in t["jobs"] if j["id"] == action)
    if t["kind"] == "track":
        delay = t["separation"] if i else 0
    else:
        delay = t["setup"] if i and job["batch"] != previous else 0
        energy += job["energy"] + delay
        scrap += job["scrap"]
        if energy > t["energy_cap"] or scrap > t["scrap_cap"]:
            return None
    start = max(clock+delay, job["release"])
    if t["kind"] == "track":
        waiting = sum(j["release"] <= start and j["id"] not in path and j["id"] != action for j in t["jobs"])
        if waiting > t["yard"]:
            return None
    end = start + job["duration"]
    if end > t["horizon"]:
        return None
    charge = max(0, end-job["due"])
    return ((path+[action], end, cost+charge, energy, scrap, job.get("batch")),
            [v*100//t["horizon"] for v in (charge, job["duration"], job["due"]-end, end, start-clock)])


def obstruction(t):
    if t["kind"] == "tank":
        required = sum(t["demand"])
        available = max(t["flows"]) * len(t["demand"])
    else:
        required = sum(j["duration"] for j in t["jobs"])
        available = t["horizon"]
    if required > available:
        return dict(required=required, available=available)


FIELDS = ("charge", "amount", "margin", "level", "overhead")


def grammar():
    yield []
    for i in range(len(FIELDS)):
        yield [i+1]
        yield [-i-1]
    for a, b in combinations(range(1, len(FIELDS)+1), 2):
        for x in (a, -a):
            for y in (b, -b):
                yield [x, y]


def priority(expression, fields):
    return sum(fields[k-1] if k > 0 else -fields[-k-1] for k in expression)


def describe(children):
    """Only quantities already charged to the first expansion. No service name or task key."""
    features = [v for v, _ in children]
    values = dict(count=len(features))
    for name, column in zip(FIELDS, zip(*features)):
        values[name+"_spread"] = max(column)-min(column)
    return values


def solve(t, expression, budget, record=None):
    missing = [k for k, v in t.items() if v is None]
    if missing:
        return dict(status="request", field=missing[0], visits=0)
    proof = obstruction(t)
    if proof:
        return dict(status="infeasible", certificate=proof, visits=0)
    best, visits = None, 0
    def search(state):
        nonlocal best, visits, expression
        if len(state[0]) == 5:
            if best is None or state[2] < best["cost"]:
                best = dict(status="plan", plan=state[0], cost=state[2])
            return
        children = []
        for move in options(t, state[0]):
            if visits == budget:
                break
            visits += 1
            transition = advance(t, state, move)
            if transition:
                child, features = transition
                children.append((features, child))
        if not state[0] and children:
            first = describe(children)
            if record is not None:
                record.update(first)
            if isinstance(expression, dict):
                expression = expression["left" if first[expression["field"]] <= expression["cut"] else "right"]
        for _, child in sorted(children, key=lambda pair: priority(expression, pair[0])):
            search(child)
    search(([], t.get("initial", 0), 0, 0, 0, None))
    return dict(best or dict(status="unresolved"), visits=visits)


def specialize(descriptions, rules, losses, best):
    """Offer one observable split. Require at least four examples per branch and charge for the edit."""
    def branch(rows):
        scores = [sum(losses[i][j] for i in rows) for j in range(len(rules))]
        j = min(range(len(rules)), key=lambda k: (scores[k], len(rules[k])))
        return scores[j], rules[j]
    chosen = best["rule"]
    threshold = best["rank_loss"] - len(rules)
    for field in sorted(set.intersection(*(set(d) for d in descriptions))):
        for cut in sorted({d[field] for d in descriptions}):
            left = [i for i, d in enumerate(descriptions) if d[field] <= cut]
            right = [i for i, d in enumerate(descriptions) if d[field] > cut]
            if min(len(left), len(right)) < 4:
                continue
            a, first = branch(left)
            b, second = branch(right)
            if a+b < threshold:
                threshold = a+b
                chosen = dict(field=field, cut=cut, left=first, right=second)
    return chosen


def train(tasks, budget):
    # Compare ranks within each task. Physical cost units never mix across services.
    rules = list(grammar())
    trials = [dict(rule=rule, rank_loss=0, failed=0, visits=0, costs=[]) for rule in rules]
    descriptions, losses = [], []
    for t in tasks:
        description = {}
        attempts = [solve(t, rule, budget, description if not i else None) for i, rule in enumerate(rules)]
        descriptions.append(description)
        costs = [s.get("cost") for s in attempts]
        ranks = [sum(v is not None and (value is None or v < value) for v in costs)
                 + (len(tasks)*len(rules) if value is None else 0) for value in costs]
        losses.append(ranks)
        for info, result, value, rank in zip(trials, attempts, costs, ranks, strict=True):
            info["rank_loss"] += rank
            info["failed"] += int(value is None)
            info["costs"].append(value)
            info["visits"] += result["visits"]
    best = min(trials, key=lambda r: (r["failed"], r["rank_loss"], len(r["rule"])))
    return dict(rule=best["rule"], conditional=specialize(descriptions, rules, losses, best),
                trials=trials, features=list(FIELDS), descriptions=descriptions)


def public_only(request):
    fields = {"tasks", "budget", "mode"}
    if request.get("mode") == "apply":
        fields.update(("rule", "conditional"))
    if set(request) != fields or request["mode"] not in ("train", "apply"):
        raise ValueError("Unexpected worker input.")
    for t in request["tasks"]:
        kind = t["kind"]
        base = {"version", "kind", "unit"}
        if kind == "tank":
            base.update(("initial", "minimum_head", "demand", "rates", "flows", "capacity"))
        else:
            base.update(("jobs", "horizon"))
            item = {"id", "release", "duration", "due"}
            if kind == "track":
                base.update(("separation", "yard"))
            elif kind == "machine":
                base.update(("setup", "energy_cap", "scrap_cap"))
                item.update(("batch", "energy", "scrap"))
            else:
                raise ValueError("Unregistered pilot.")
            if any(set(j) != item for j in t["jobs"]):
                raise ValueError("Unexpected order field.")
        if set(t) != base:
            raise ValueError("Unexpected task field.")


def main(request):
    public_only(request)
    if request["mode"] == "train":
        return train(request["tasks"], request["budget"])
    arms = ([], request["rule"], request["conditional"])
    return [[solve(t, rule, request["budget"]) for rule in arms] for t in request["tasks"]]


if __name__ == "__main__":
    json.dump(main(json.load(sys.stdin)), sys.stdout, allow_nan=False)
