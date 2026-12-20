"""Exhaustive internal AI review of service-1 feasibility at 8ea8243.

From the frozen 07_Workspace run
    python -I -S -B path/to/p1_filter_review.py --out p1_filter_review.json

Only public data and the retired first draw are read. No second draw,
Docker launch, scoring service or network access is needed. The direct
enumerator below does not call the worker, planner, scorer or regrader.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys

REVISION = "8ea824340ad26cb218ca88fdcdf3cee9f4931d8c"
FREEZE = "d0805c48e235d3af2e867c2646910bf9ebdfa05b7807e6dbe564e3970b9bdf44"
REPLAY = "4eb9bac32991043d9905e8984d8592f3ea982ca7fec7f217bb679535558af289"
RETIRED = "9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190"
SERVICES = {"track": "D21", "machine": "D17", "tank": "D04"}


def require(test, message):
    if not test:
        raise ValueError(message)


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def load_record(path):
    return json.loads(gzip.decompress(path.read_bytes()))["evidence"]["result"]["records"]


def enumerate_feasible(t):
    """Compute the entire set of admissible complete plans and their native costs."""
    feasible = {}
    if t["kind"] == "tank":
        tested = 0
        for schedule in product(t["flows"], repeat=5):
            tested += 1
            if sum(schedule) != sum(t["demand"]):
                continue
            stocks = [t["initial"] + sum(schedule[:i]) - sum(t["demand"][:i]) for i in range(1, 6)]
            if min(stocks) >= 100 * t["minimum_head"] and max(stocks) <= t["capacity"]:
                feasible[schedule] = sum(x * y for x, y in zip(schedule, t["rates"], strict=True)) // 100
        return tested, feasible

    rail = t["kind"] == "track"
    tested = 0
    for order in permutations(t["jobs"]):
        tested += 1
        if rail:
            gaps = [0] + [t["separation"]] * 4
        else:
            gaps = [0] + [t["setup"] * (a["batch"] != b["batch"]) for a, b in zip(order, order[1:])]
            if sum(gaps) + sum(j["energy"] for j in order) > t["energy_cap"]:
                continue
            if sum(j["scrap"] for j in order) > t["scrap_cap"]:
                continue
        ends = [0]
        for job, gap in zip(order, gaps, strict=True):
            dispatch = max(job["release"], ends[-1] + gap)
            ends.append(dispatch + job["duration"])
        if ends[-1] > t["horizon"]:
            continue
        if rail:
            starts = [ends[i + 1] - j["duration"] for i, j in enumerate(order)]
            waiting = [sum(j["release"] <= time for j in order[i+1:]) for i, time in enumerate(starts)]
            if max(waiting) > t["yard"]:
                continue
        feasible[tuple(j["id"] for j in order)] = sum(
            max(0, ends[i + 1] - job["due"]) for i, job in enumerate(order))
    return tested, feasible


def filter_tree(task, unbounded, bundled, replay):
    """Traverse every reachable move with no search budget or ordering heuristic."""
    stack = [([], task.get("initial", 0), 0, 0, 0, None)]
    accepted = {}
    checked = removed = 0
    while stack:
        state = stack.pop()
        prior = state[0]
        if len(prior) == 5:
            accepted[tuple(prior)] = state[2]
            continue
        moves = task.get("flows") or [j["id"] for j in task["jobs"] if j["id"] not in prior]
        for move in moves:
            checked += 1
            original = unbounded(task, state, move)
            outcome = bundled(task, state, move)
            require(outcome == replay(task, state, move), "Bundled and replay transitions disagree")
            if outcome is None:
                removed += original is not None
            else:
                require(outcome == original, "Filter altered a retained transition")
                stack.append(outcome[0])
    return accepted, checked, removed


def rows_by_key(rows):
    data = {(r["domain"], r["cohort"], r["variant"]): r for r in rows}
    require(len(rows) == len(data) == 180, "Missing or duplicate record")
    return data


def check_rows(rows, first):
    """Require every request to lead to its own measured task with just one value filled."""
    lookup = rows_by_key(rows)
    require(len(first) == 144, "Unexpected first-stage size")
    seen = set()
    for r in first:
        d, i, v = key = r["domain"], r["group"], r["variant"]
        require(key not in seen and lookup[key]["task"] == r["task"], "Changed workload")
        seen.add(key)
        if v == "missing":
            obs = r["measurement"]
            name = {"D04": "initial", "D17": "setup", "D21": "separation"}[d]
            require(obs["field"] == name and r["task"][name] is None, "Incorrect measurement")
            full = dict(r["task"], **{name: obs["value"]})
            require(lookup[(d, i, "measured")]["task"] == full, "Incorrect measured follow-up")
    complete = [r for r in rows if r["variant"] != "missing"]
    require(len(complete) == 144, "Expected 144 complete tasks")
    return complete


def examine(rows, original, bundle, replay):
    by_service = {name: Counter() for name in SERVICES.values()}
    for record in rows:
        t = record["task"]
        kind = SERVICES[t["kind"]]
        require(kind == record["domain"], "Wrong service")
        tested, reference = enumerate_feasible(t)
        require(tested == (3125 if kind == "D04" else 120), "Incomplete enumeration")
        if "score" in record:
            expected = dict(tested=tested, feasible=len(reference), optimum=min(reference.values(), default=None))
            require(record["score"]["reference"] == expected, "Archived reference disagrees")
            require((record["variant"] == "impossible") == (not reference), "Unexpected feasibility")
        # The runner sends positional job names. Test those exact names too.
        hidden = t
        if "jobs" in t:
            lookup = {j["id"]: f"slot{i}" for i, j in enumerate(t["jobs"])}
            hidden = dict(t, jobs=[dict(j, id=lookup[j["id"]]) for j in t["jobs"]])
            reference = {tuple(lookup[k] for k in p): cost for p, cost in reference.items()}
        found, checked, removed = filter_tree(hidden, original.advance, bundle.advance, replay.advance)
        if found != reference:
            raise ValueError(f"{kind} returned different complete plans or costs at {record.get('cohort')}, "
                             f"{record.get('variant')}. Missing {len(reference.keys()-found.keys())}, "
                             f"extra {len(found.keys()-reference.keys())}")
        require(kind != "D04" or removed == 0, "Filter affected water")
        by_service[kind].update(tasks=1, impossible=int(not reference), schedules=tested,
                                feasible=len(reference), retained=len(found), prefixes_checked=checked,
                                additional_prefixes_pruned=removed, lost=0, extra=0, cost_mismatches=0)
    total = {k: sum(r[k] for r in by_service.values()) for k in next(iter(by_service.values()))}
    return dict(services=by_service, total=total)


def check_accounting(p1, source, worker, rows):
    """Check the child meter on the retired first draw's six previously unresolved cases."""
    cases = [r["task"] for r in rows if r["pair"][0]["status"] == "unresolved"]
    require(len(cases) == 6, "Retired failure control changed")
    tasks = [dict(t, jobs=[dict(j, id=f"slot{i}") for i, j in enumerate(t["jobs"])]) for t in cases]
    body = dict(action="apply", request=dict(tasks=tasks, policy=[], budget=48), worker=source,
                contract=(p1.parents[1] / "pilot_contract.py").read_text(encoding="utf-8"))
    cmd = [sys.executable, "-I", "-S", "-B", str(p1 / "child.py")]
    result = subprocess.run(cmd, input=json.dumps(body).encode(), capture_output=True, check=True, timeout=20)
    output = json.loads(result.stdout)
    counts = []
    rejected = []

    def monitor(frame, event, arg):
        if event == "return" and frame.f_code is worker.advance.__code__:
            counts[-1] += 1
            if arg is None and frame.f_locals.get("transition") is not None:
                rejected[-1] += 1

    answers = []
    prior = sys.getprofile()
    sys.setprofile(monitor)
    try:
        for task in tasks:
            counts.append(0)
            rejected.append(0)
            answers.append(worker.solve(task, [], 48))
    finally:
        sys.setprofile(prior)
    require(output == dict(visits=counts, value=answers), "Observed transition count differs from child")
    require(sum(rejected) > 0 and all(c <= 48 for c in counts), "Missing rejection or budget overrun")
    return dict(retired_controls=len(tasks), charged_attempts=counts, included_filter_rejections=rejected,
                plans=sum(a["status"] == "plan" for a in answers), mode="Local child only, no Docker run")


def review(root):
    p1 = root / "verification" / "p1"
    receipts = p1 / "receipts"
    require(fingerprint(p1 / "second-freeze.json") == FREEZE, "Unexpected second freeze")
    require(fingerprint(p1 / "verify.py") == REPLAY, "Replay implementation changed")
    require(fingerprint(receipts / "retired.json") == RETIRED, "Expected the retired first draw")
    freeze = json.loads((p1 / "second-freeze.json").read_bytes())
    first = json.loads((p1 / "freeze.json").read_bytes())
    require(all(fingerprint(root / k) == v for k, v in freeze["files"].items()), "Unpinned source")
    require(first["files"].items() <= freeze["files"].items(), "A prior execution file changed")
    commitment = json.loads((p1 / "second-commitment.json").read_bytes())
    require(commitment["prior_input_sha256"] == RETIRED and freeze["inputs"] == commitment["files"]["input.json"],
            "Unexpected commitment")
    sys.path.insert(0, str(p1))
    import repeat
    import child
    repeat.configure()
    pin = repeat.trial.pin()
    original = repeat.trial.load(repeat.FIRST)
    source = repeat.Program.read_text(encoding="utf-8")
    module = child.module("submitter", source)
    require(module.advance.__name__ == "feasible", "Filter inactive in child bundle")
    training, public = repeat.trial.public_inputs()
    historic = load_record(root / "verification" / "continuum" / "pilot-study.json.gz")
    control = check_rows(historic, public)
    for file in ("public1.json.gz", "public2.json.gz"):
        other = check_rows(load_record(receipts / file), public)
        require([r["task"] for r in other] == [r["task"] for r in control], "Public repeat changed tasks")
    retired = check_rows(load_record(receipts / "exam.json.gz"), json.loads((receipts / "retired.json").read_bytes()))
    development = [dict(task=t, domain=SERVICES[t["kind"]]) for t in training]
    require(len(development) == 24, "Missing training task")
    checks = {name: examine(dataset, original, module, repeat.verify.worker)
              for name, dataset in (("public", control), ("retired", retired), ("development", development))}
    accounting = check_accounting(p1, source, module, retired)
    return dict(scope="Internal P1 AI review on a shared machine", revision=REVISION,
                freeze_file_sha256=FREEZE, frozen_entries=len(freeze["files"]), canonical_pin=pin,
                additional_replay_sha256=REPLAY, bundled_source_sha256=sha256(source.encode()).hexdigest(),
                examination="Exhaustive schedule and cost equality. Public repeats counted once.",
                checks=checks, accounting=accounting, result="No feasible schedule excluded",
                limits=["Retired first draw, public tasks and training only. Second draw remained closed.",
                        "Local execution verifies prediction semantics and counts, not live container enforcement.",
                        "verify.py checked separately because it is absent from second-freeze.json."])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path)
    options = parser.parse_args()
    report = review(options.workspace.resolve())
    report["script_sha256"] = fingerprint(Path(__file__))
    text = json.dumps(report, indent=2) + "\n"
    if options.out:
        options.out.write_bytes(text.encode())
    print(text, end="")
