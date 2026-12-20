"""Standalone service-1 regrader for offline five-step pilot records. Stdlib only."""
import argparse
import gzip
import hashlib
import itertools
import json
import statistics
import sys
from pathlib import Path

SERVICES = {
    "D21": ("track", "late min/train", "separation"),
    "D04": ("tank", "kWh/1000 m3", "initial"),
    "D17": ("machine", "late min/part", "setup"),
}
METHODS = ("default", "global", "learned")
PLANNED = ("base", "tighter", "measured")
VARIANTS = PLANNED + ("missing", "impossible")
LIMIT = 48


def require(value, reason):
    if not value:
        raise ValueError(reason)


def integer(x, low=0):
    return type(x) is int and x >= low


def exact_keys(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys), "unexpected or missing fields")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def identical(actual, expected, label):
    if canonical(actual) != canonical(expected):
        if type(expected) is dict and type(actual) is dict and actual.keys() == expected.keys():
            for key in expected:
                identical(actual[key], expected[key], label + "." + key)
        if type(expected) is list and type(actual) is list and len(expected) == len(actual):
            for i, (a, b) in enumerate(zip(actual, expected)):
                identical(a, b, f"{label}[{i}]")
        raise ValueError(f"{label} differs from independent reconstruction")


def validate_task(task, domain):
    kind, unit, missing = SERVICES[domain]
    require(task["kind"] == kind and task["unit"] == unit and task["version"] == "service-1",
            "wrong task, unit or version")
    fields = {"kind", "unit", "version"}
    if kind == "tank":
        exact_keys(task, fields | {"flows", "initial", "demand", "rates", "capacity", "minimum_head"})
        for field in ("demand", "rates", "flows"):
            values = task[field]
            require(type(values) is list and len(values) == 5 and all(integer(x) for x in values),
                    "expected five nonnegative integers in " + field)
        require(len(set(task["flows"])) == 5 and all(x % 100 == 0 for x in task["flows"]),
                "expected five distinct pump settings in 100 m3 increments")
        require(sum(task["demand"]) > 0 and all(x % 100 == 0 for x in task["demand"]),
                "bad demand")
        require(integer(task["capacity"], 1) and integer(task["minimum_head"]), "bad tank bounds")
        if task["initial"] is not None:
            require(integer(task["initial"]) and task["initial"] % 100 == 0 and
                    100 * task["minimum_head"] <= task["initial"] <= task["capacity"],
                    "bad initial tank level")
    else:
        limits = {"yard"} if kind == "track" else {"energy_cap", "scrap_cap"}
        exact_keys(task, fields | limits | {"horizon", "jobs", missing})
        require(all(integer(task[k]) for k in limits | {"horizon"}), "bad service limit")
        require(task[missing] is None or integer(task[missing]), "bad separation or setup")
        jobs = task["jobs"]
        require(type(jobs) is list and len(jobs) == 5, "expected five jobs")
        for job in jobs:
            attrs = {"release", "due", "duration"}
            if kind == "machine":
                attrs |= {"energy", "scrap", "batch"}
            exact_keys(job, attrs | {"id"})
            require(type(job["id"]) is str and job["id"], "bad job id")
            require(all(integer(job[k]) for k in attrs) and job["duration"] > 0, "bad job data")
        require(len({job["id"] for job in jobs}) == 5, "duplicate job id")
    return missing if task[missing] is None else None


def water(task, actions, trace=None):
    level = task["initial"]
    energy = 0
    for i, flow in enumerate(actions):
        demand = task["demand"][i]
        level += flow - demand
        if not 100 * task["minimum_head"] <= level <= task["capacity"]:
            return None
        energy += (flow // 100) * task["rates"][i]
        if trace is not None:
            trace.append(dict(period=i + 1, flow_m3=flow, served_m3=demand, tank_m3=level,
                              head=level // 100))
    return energy if level == task["initial"] else None


def jobs(task, order, trace=None):
    time = cost = energy = scrap = 0
    rail = task["kind"] == "track"
    for i, job in enumerate(order):
        if rail:
            gap = task["separation"] if i else 0
        else:
            gap = task["setup"] if i and job["batch"] != order[i - 1]["batch"] else 0
        start = max(job["release"], time + gap)
        time = start + job["duration"]
        if time > task["horizon"]:
            return None
        late = max(time - job["due"], 0)
        cost += late
        if rail:
            waiting = sum(other["release"] <= start for other in order[i + 1:])
            if waiting > task["yard"]:
                return None
        else:
            energy += job["energy"] + gap
            scrap += job["scrap"]
            if energy > task["energy_cap"] or scrap > task["scrap_cap"]:
                return None
        if trace is not None:
            row = dict(id=job["id"], start=start, finish=time, late=late)
            row.update(dict(waiting=waiting) if rail else dict(energy=energy, setup=gap, scrap=scrap))
            trace.append(row)
    return cost


def enumerate_all(task):
    """Always complete the full Cartesian product or permutation set, even on proofs."""
    if task["kind"] == "tank":
        orders = itertools.product(task["flows"], repeat=5)
        calculate = water
    else:
        orders = itertools.permutations(task["jobs"])
        calculate = jobs
    tested = feasible = 0
    optimum = None
    for order in orders:
        tested += 1
        value = calculate(task, order)
        if value is not None:
            feasible += 1
            if optimum is None or value < optimum:
                optimum = value
    return dict(tested=tested, feasible=feasible, optimum=optimum)


def native(task, cost):
    return cost * 1000 / sum(task["demand"]) if task["kind"] == "tank" else cost / 5


def reconstruct(task, answer, ref, missing):
    status, visits = answer["status"], answer["visits"]
    require(integer(visits) and visits <= LIMIT, "transition allowance exceeded or malformed")
    if missing:
        identical(answer, dict(status="request", visits=0, field=missing), "request")
        return dict(verdict="request", field=missing)
    if status == "infeasible":
        if task["kind"] == "tank":
            need, have = sum(task["demand"]), 5 * max(task["flows"])
        else:
            need, have = sum(j["duration"] for j in task["jobs"]), task["horizon"]
        require(ref["feasible"] == 0 and need > have, "unsupported impossibility")
        identical(answer, dict(status="infeasible", visits=0,
                               certificate=dict(required=need, available=have)), "proof")
        return dict(verdict="proved")
    if status == "unresolved":
        exact_keys(answer, ("status", "visits"))
        return dict(verdict="unresolved")
    exact_keys(answer, ("status", "visits", "plan", "cost"))
    require(status == "plan" and visits >= 5, "expected a five-step plan")
    seq, trace = answer["plan"], []
    require(type(seq) is list and len(seq) == 5, "expected five actions")
    if task["kind"] == "tank":
        require(all(integer(f) and f in task["flows"] for f in seq), "illegal pump setting")
        cost = water(task, seq, trace)
    else:
        lookup = {j["id"]: j for j in task["jobs"]}
        require(all(type(x) is str for x in seq) and set(seq) == set(lookup), "omitted or repeated job")
        cost = jobs(task, [lookup[x] for x in seq], trace)
    require(cost is not None, "constraint violation")
    require(integer(answer["cost"]) and cost == answer["cost"], "fabricated cost")
    return dict(verdict="valid", cost=cost, trace=trace, optimal=cost == ref["optimum"],
                value=round(native(task, cost), 6), best_value=round(native(task, ref["optimum"]), 6),
                unit=task["unit"])


def score_record(record):
    domain, task, variant = record["domain"], record["task"], record["variant"]
    missing = validate_task(task, domain)
    require((variant == "missing") == bool(missing), "missing observation assigned to wrong variant")
    ref = None if missing else enumerate_all(task)
    if ref is not None:
        require((variant == "impossible") == (ref["feasible"] == 0), "variant misstates feasibility")
    pair = record["pair"]
    require(type(pair) is list and len(pair) == 3, "expected three submissions")
    assessments = []
    for method, answer in zip(METHODS, pair):
        try:
            assessments.append(reconstruct(task, answer, ref, missing))
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{method} {exc}") from exc
    return dict(reference=ref, assessments=assessments)


def check_group(domain, group):
    require(set(group) == set(VARIANTS), "incomplete group")
    field = SERVICES[domain][2]
    follow = group["measured"].copy()
    require(follow[field] is not None, "measurement absent")
    follow[field] = None
    identical(group["missing"], follow, "measurement linkage")
    base, tight = group["base"], group["tighter"]
    changes = {"D21": {"separation": 1}, "D04": {"capacity": -1},
               "D17": {"setup": 1, "energy_cap": -1}}[domain]
    require(any(base[k] != tight[k] for k in changes), "unchanged tighter variant")
    for k in base:
        if k in changes:
            require((tight[k] - base[k]) * changes[k] >= 0, "relaxed constraint")
        else:
            identical(base[k], tight[k], "tighter variant " + k)


def workload(task):
    """Identify repeated observations across groups despite job renaming or row order."""
    stripped = task.copy()
    if "jobs" in task:
        stripped["jobs"] = sorted(canonical({k: v for k, v in job.items() if k != "id"})
                                  for job in task["jobs"])
    return canonical(stripped)


def summarize(rows, domain):
    local = [r for r in rows if r["domain"] == domain]
    grades = [r["score"]["assessments"] for r in local]
    out = {"unit": SERVICES[domain][1]}
    for i, method in enumerate(METHODS):
        a = [g[i] for g in grades]
        valid = [x for x in a if x["verdict"] == "valid"]
        out[method] = dict(plans=len(valid), optimal=sum(x["optimal"] for x in valid),
                           mean=round(statistics.mean(x["value"] for x in valid), 4) if valid else None,
                           proved=sum(x["verdict"] == "proved" for x in a),
                           requests=sum(x["verdict"] == "request" for x in a),
                           unresolved=sum(x["verdict"] == "unresolved" for x in a))
    for i in (0, 1):
        delta = [g[i]["cost"] - g[2]["cost"] for g in grades
                 if g[i]["verdict"] == g[2]["verdict"] == "valid"]
        wins, losses = sum(x > 0 for x in delta), sum(x < 0 for x in delta)
        if i:
            out.update(global_paired=len(delta), global_wins=wins, global_losses=losses)
        else:
            out.update(paired=len(delta), better=wins, tied=delta.count(0), worse=losses)
    return out


def regrade(data, expected_groups=None):
    """Reconstruct service-1 results independently. Raise on malformed or inconsistent evidence."""
    require(type(data) is dict, "expected a study object")
    data = data.get("evidence", data)
    require(type(data) is dict, "expected an evidence object")
    result = data.get("result", data)
    require(type(result) is dict, "expected a result object")
    n = result["cohorts"]
    require(integer(n, 1) and (expected_groups is None or n == expected_groups), "wrong group count")
    require(result["version"] == "service-1" and result["complete"] is True, "incomplete service-1 study")
    require(type(result["limit"]) is int and result["limit"] == LIMIT, "wrong transition limit")
    rows = result["records"]
    require(type(rows) is list and len(rows) == len(SERVICES) * n * len(VARIANTS), "wrong row count")
    groups = {(d, c): {} for d in SERVICES for c in range(n)}
    checked, references, seen = [], [], {}
    for r in rows:
        d, c, v = r["domain"], r["cohort"], r["variant"]
        require(integer(c) and (d, c) in groups and v in VARIANTS, "unknown workload")
        g = groups[d, c]
        require(v not in g, "duplicate group variant")
        g[v] = r["task"]
        try:
            independent = score_record(r)
            signature = workload(r["task"])
            require(seen.setdefault(signature, c) == c, "duplicate workload across groups")
            identical(r["score"], independent, "saved score")
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{d} group {c} {v} {exc}") from exc
        checked.append(dict(domain=d, cohort=c, variant=v, task=r["task"], score=independent))
        if independent["reference"] is not None:
            references.append(independent["reference"])
    for (d, c), group in groups.items():
        try:
            check_group(d, group)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{d} group {c} {exc}") from exc
    summary = {d: summarize(checked, d) for d in SERVICES}
    identical(result["summary"], summary, "service totals")
    totals = {}
    for i, method in enumerate(METHODS):
        count = {k: sum(summary[d][method][k] for d in SERVICES)
                 for k in ("plans", "optimal", "proved", "requests", "unresolved")}
        count["declared_visits"] = sum(r["pair"][i]["visits"] for r in rows)
        totals[method] = count
    full = all(t["plans"] == 9 * n and t["proved"] == t["requests"] == 3 * n
               and not t["unresolved"] for t in totals.values())
    return dict(agreement=True, full_service=full, groups_per_service=n, rows=len(rows),
                submissions=len(rows) * len(METHODS), complete_tasks=len(references),
                enumerated=sum(r["tested"] for r in references),
                feasible_orders=sum(r["feasible"] for r in references),
                impossible_tasks=sum(r["feasible"] == 0 for r in references),
                totals=totals, summary=summary,
                records_sha256=hashlib.sha256(canonical(rows).encode("ascii")).hexdigest())


def unique(items):
    out = dict(items)
    require(len(out) == len(items), "duplicate JSON field")
    return out


def read(path):
    blob = path.read_bytes()
    payload = gzip.decompress(blob) if blob.startswith(b"\x1f\x8b") else blob
    return json.loads(payload, object_pairs_hook=unique), hashlib.sha256(blob).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path, help="pilot-study.json.gz, JSON evidence or service-1 result")
    p.add_argument("--groups", type=int, help="registered number of groups per service")
    p.add_argument("--sha256", help="trusted digest of the input file before decompression")
    p.add_argument("--compare", type=Path, help="require identical records in a second run")
    p.add_argument("--out", type=Path, help="write JSON report, default stdout")
    args = p.parse_args()
    data, digest = read(args.file)
    require(args.sha256 is None or args.sha256 == digest, "wrong study digest")
    report = regrade(data, args.groups)
    if args.compare:
        other, second_digest = read(args.compare)
        identical(regrade(other, args.groups), report, "second run")
        report["second_file_sha256"] = second_digest
    report["file_sha256"] = digest
    text = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if args.out:
        args.out.write_bytes(text.encode("ascii"))
    else:
        print(text, end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, IndexError, OSError, EOFError) as exc:
        sys.exit(f"REJECTED {exc}")
