"""Independent offline P5 regrade. No EIC code imports or authority over live decisions."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import encode, evaluate, library, read
from p4_interpreter import exact, interpret, number, require, validate_graph, validate_program, vector
from paired import ARMS, SUBMISSIONS, K, M, N, summarize

ROSTER = {
    "A": ("D05", "D14", "D22", "D29"),
    "B": ("D06", "D18", "D20", "D28"),
    "C": ("D09", "D13", "D23", "D25"),
}
DECISION = ("programs", "flip", "actions", "banks", "worlds")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bit(x):
    number(x, 0, 1)


def signature(g):
    validate_graph(g)
    return sha(encode([g["values"], sorted(g["links"])]))


def reading(program, flip, graph):
    label = interpret(program, graph)["label"]
    return None if label is None else label ^ flip


def calibration_score(body, polarity, rows):
    points = [reading(body, polarity, row["graph"]) == row["label"] for row in rows]
    return sum(points[:12]), sum(points[12:])


def check_calibration(rows, expected, flip, bodies, seen):
    vector(rows, 16)
    for row in rows:
        exact(row, ("graph", "label"))
        bit(row["label"])
        sig = signature(row["graph"])
        require(sig not in seen, "reused training or test graph")
        seen.add(sig)
    require([sum(r["label"] for r in block) for block in (rows[:12], rows[12:])] == [6, 2],
            "unbalanced fit or validation")
    options = set()
    for i, body in enumerate(bodies):
        possible = {0, 1}
        for r in rows:
            label = interpret(body, r["graph"])["label"]
            if label is None:
                possible.clear()
            else:
                possible &= {label ^ r["label"]}
            if not possible:
                break
        options.update((i, p) for p in possible)
    require(options == {(expected, flip)}, "unidentifiable source or inconsistent key")


def check_inputs(case, key, bodies, seen):
    exact(case, ("domain", "group", "losses", "calibration", "tests"))
    exact(key, ("domain", "group", "source", "flip", "worlds"))
    losses = case["losses"]
    vector(losses, 2)
    for row in losses:
        vector(row, 2)
        require(all(type(v) is int and v >= 0 for v in row), "nonintegral or negative loss")
    require((losses[0][0]-losses[0][1])*(losses[1][0]-losses[1][1]) < 0, "missing reversal")
    for v in (case["calibration"], key["source"], key["flip"]):
        vector(v, 2)
    require(key["source"][0] != key["source"][1], "composition uses the same procedure twice")
    for rows, idx, flip in zip(case["calibration"], key["source"], key["flip"], strict=True):
        number(idx, 0, len(bodies)-1)
        bit(flip)
        check_calibration(rows, idx, flip, bodies, seen)
    vector(case["tests"], 8)
    vector(key["worlds"], 8)
    a, b = [bodies[i] for i in key["source"]]
    x, y = key["flip"]
    contrasts = defaultdict(list)
    for item, truth in zip(case["tests"], key["worlds"], strict=True):
        bit(truth)
        exact(item, ("selector", "banks"))
        vector(item["banks"], 2)
        graphs = [item["selector"], *item["banks"]]
        sig = tuple(map(signature, graphs))
        sel = reading(a, x, item["selector"])
        banks = [reading(b, y, t) for t in item["banks"]]
        require(sel is not None and set(banks) == {0, 1} and truth == banks[sel],
                "invalid bank, tie or incorrect key")
        contrasts[sig].append((graphs, truth))
    require(sum(key["worlds"]) == 4 and len(contrasts) == 4, "missing independent contrasts")
    for sig, members in contrasts.items():
        require(len(members) == 2, "missing reversal partner")
        (left, u), (right, v) = members
        reverse = [g["links"] == h["links"][::-1] for g, h in zip(left, right, strict=True)]
        require(reverse in ([True, False, False], [False, True, True]) and u != v,
                "invalid contrast transformation")
        for s in sig:
            require(s not in seen, "evidence reused across independent contrasts")
            seen.add(s)
    return [a, b]


def replay(case, programs, flip):
    actions, worlds, banks = [], [], []
    selector, reader = programs
    prior = min((0, 1), key=lambda j: sum(row[j] for row in case["losses"]))
    for item in case["tests"]:
        bank, world = None, None
        if selector is not None and reader is not None:
            bank = reading(selector, flip[0], item["selector"])
            if bank is not None:
                world = reading(reader, flip[1], item["banks"][bank])
        banks.append(bank)
        worlds.append(world)
        actions.append(prior if world is None else min((0, 1), key=case["losses"][world].__getitem__))
    return dict(programs=programs, flip=flip, actions=actions, banks=banks, worlds=worlds)


def check_arm(name, arm, case, key, source, bodies):
    exact(arm, DECISION)
    programs, flips = arm["programs"], arm["flip"]
    vector(programs, 2)
    vector(flips, 2)
    present = sum(p is not None for p in programs)
    require(present < 2 or programs[0] != programs[1], "duplicate-stage assignment")
    counts = Counter(groups=1, complete=int(present == 2), partial=int(present == 1),
                     inactive=int(present == 0))
    for p, polarity, rows in zip(programs, flips, case["calibration"], strict=True):
        if p is None:
            require(polarity is None, "polarity without a body")
            continue
        validate_program(p)
        bit(polarity)
        fit, valid = calibration_score(p, polarity, rows)
        counts.update(fit_correct=fit, fit_rows=12, validation_correct=valid, validation_rows=4)
        require(name == "fresh" or (fit, valid) == (12, 4), "unvalidated transfer")
        if name == "direct":
            require(polarity == 0 and p in bodies, "direct arm adapted or used a foreign rule")
    if name in ("full", "restored", "conventional"):
        require(programs == source and flips == key["flip"], "unmatched source pair or polarity")
    if name == "prior":
        require(not present, "prior invoked a method")
    if name in ("no_reader", "no_selector"):
        missing = int(name == "no_reader")
        require(programs[missing] is None, "removal switch failed")
    for field in ("actions", "worlds", "banks"):
        vector(arm[field], 8)
        for value in arm[field]:
            if value is not None or field == "actions":
                bit(value)
    require(arm == replay(case, programs, flips), "counterfactual actions differ from method replay")
    total = 0
    for action, world in zip(arm["actions"], key["worlds"], strict=True):
        costs = case["losses"][world]
        total += costs[action]
        counts.update(decisions=1, errors=int(costs[action] > min(costs)), regret=costs[action]-min(costs))
    counts.update(selector_required=8*int(present == 2),
                  reader_required=sum(b is not None for b in arm["banks"]),
                  prior_fallback=sum(w is None for w in arm["worlds"]))
    return total, counts


def regrade(letter, inputs, keys, submissions, seen, size=N):
    bodies = library()
    # Only learner-visible inputs and frozen bodies enter the conventional inference engine.
    cases = read(inputs)
    expected = {(d, i) for d in ROSTER[letter] for i in range(size)}
    vector(cases, len(expected))
    baseline, meters = evaluate(cases, bodies)
    for meter in meters:
        require(meter["fit_calls"] + meter["validation_calls"] <= 384 and
                meter["test_calls"] == 16, "conventional resource cap")
    answers, receipts = read(keys), read(submissions)
    vector(answers, len(cases))
    vector(receipts, len(cases))
    blocks = {d: [None]*size for d in ROSTER[letter]}
    summary = {d: {name: Counter() for name in ARMS} for d in blocks}
    traces = []
    for case, key, receipt, rival in zip(cases, answers, receipts, baseline, strict=True):
        d, i = case["domain"], case["group"]
        for row in (case, key, receipt, rival):
            number(row["group"], 0, size-1)
            require((row["domain"], row["group"]) == (d, i), "receipt, key or case order mismatch")
        require((d, i) in expected, "duplicate or foreign group")
        expected.remove((d, i))
        exact(receipt, ("domain", "group", "arms"))
        exact(receipt["arms"], SUBMISSIONS)
        source = check_inputs(case, key, bodies, seen)
        conventional = {k: rival[k] for k in DECISION}
        arms = dict(receipt["arms"], conventional=conventional)
        totals = {}
        for name in ARMS:
            try:
                total, stats = check_arm(name, arms[name], case, key, source, bodies)
            except ValueError as e:
                raise ValueError(f"{letter}/{d}/{i}/{name} {e}") from e
            totals[name] = total
            summary[d][name].update(stats)
        require(arms["reset"] == arms["no_retrieval"] == arms["no_promotion"],
                "matched fresh search controls disagree")
        oracle = sum(min(case["losses"][world]) for world in key["worlds"])
        require(all(totals[name] == oracle for name in ("full", "restored", "conventional")),
                "required source composition diverges from best service")
        blocks[d][i] = totals
        traces.append(dict(domain=d, group=i, costs=totals, oracle=oracle))
    require(not expected, "incomplete roster")
    result = summarize(blocks)
    counts = {field: sum(m[field] for m in meters)
              for field in ("fit_calls", "fit_steps", "validation_calls", "validation_steps",
                            "test_calls", "test_steps", "fit_survivors")}
    counts["max_calibration"] = max(m["fit_calls"]+m["validation_calls"] for m in meters)
    files = dict(inputs=sha(inputs.read_bytes()), key=sha(keys.read_bytes()),
                 decisions=sha(submissions.read_bytes()), conventional=sha(encode(baseline)),
                 costs=sha(encode(traces)), counters=sha(encode(meters)))
    result.update(per_arm=summary, conventional=counts, files=files)
    return result, dict(conventional=baseline, counters=meters, costs=traces)


def run(datasets, out, pilot):
    size = 16 if pilot else N
    letters = [s[0] for s in datasets]
    require(len(set(letters)) == len(letters) and set(letters) <= set(ROSTER), "unknown or repeated set")
    require(pilot or set(letters) == set(ROSTER), "three complete sets required")
    seen = set()
    out.mkdir(exist_ok=True, parents=True)
    results = {}
    for letter, x, y, z in datasets:
        summary, artifacts = regrade(letter, Path(x), Path(y), Path(z), seen, size=size)
        results[letter] = summary
        for name, data in artifacts.items():
            (out/f"{letter}-{name}.json").write_bytes(encode(data))
    passed = all(r["passed"] for r in results.values())
    report = dict(M=M, alpha=0.05/M, rank=[K, N+1-K], groups_per_domain=size,
                  independent_graphs=len(seen), results=results,
                  comparisons=len(results)*4*13, mode="pilot" if pilot else "assessment",
                  verdict="DESCRIPTIVE" if pilot else ("PASS" if passed else "HOLD"))
    (out/"scores.json").write_bytes(encode(report))
    print(json.dumps(dict(verdict=report["verdict"], sha256=sha(encode(report)),
                          excluded={k: v["drop"] for k, v in results.items()},
                          failed={k: v["missed_thresholds"] for k, v in results.items()}), sort_keys=True))
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--set", dest="datasets", nargs=4, action="append", required=True,
                   metavar=("LETTER", "INPUT", "KEY", "DECISIONS"))
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    r = run(args.datasets, args.out, args.pilot)
    if r["verdict"] == "HOLD":
        raise SystemExit(1)
