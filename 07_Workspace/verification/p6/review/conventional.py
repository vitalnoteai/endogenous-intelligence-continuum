"""Enumerate the source vocabulary by label consistency, with no key or candidate access."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p4_interpreter as spec

LIBRARY_SHA256 = "511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b"


def unique(items):
    result = dict(items)
    spec.require(len(result) == len(items), "duplicate JSON key")
    return result


def invalid_number(_):
    raise ValueError("nonfinite quantity")


def read(file):
    data = Path(file).read_bytes()
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    return json.loads(data, object_pairs_hook=unique, parse_constant=invalid_number)


def encode(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def library():
    file = HERE/"bodies.json"
    spec.require(hashlib.sha256(file.read_bytes()).hexdigest() == LIBRARY_SHA256, "source file changed")
    bodies = read(file)
    spec.vector(bodies, 12)
    for body in bodies:
        spec.validate_program(body)
    return bodies


# Reverse map composition provides a second implementation independent of the P4 loop.
def predict(program, graph, count, phase):
    values = graph["values"]
    n = len(values)
    left = [v[program["a"]] for v in values]
    right = [v[program["b"]] for v in values]
    score = []
    for destinations in graph["links"]:
        reached = right
        for _ in range(program["hop"]):
            reached = [reached[i] for i in destinations]
        operation = program["op"]
        if operation == "abs":
            terms = [abs(x-y) for x, y in zip(left, reached)]
        elif operation == "mul":
            terms = [x*y for x, y in zip(left, reached)]
        elif operation == "sub":
            terms = [x-y for x, y in zip(left, reached)]
        elif operation == "lt":
            terms = [int(x < y) for x, y in zip(left, reached)]
        else:
            terms = [int(x == y) for x, y in zip(left, reached)]
        score.append({"min": min, "max": max, "sum": sum}[program["reduce"]](terms))
    count[phase + "_calls"] += 1
    count[phase + "_steps"] += 2*n*(program["hop"]+4)+1
    return None if score[0] == score[1] else int(score[0] < score[1])


def fit(bodies, training, counts):
    candidates = []
    for body in bodies:
        # A polarity is a single unknown binary offset, common to all rows.
        remaining = {0, 1}
        for row in training:
            pred = predict(body, row["graph"], counts, "fit")
            if pred is None:
                remaining.clear()
            else:
                remaining.intersection_update([pred ^ row["label"]])
            if not remaining:
                break
        candidates.extend((body, polarity) for polarity in sorted(remaining))
    return candidates


def validate(candidates, holdback, counts):
    accepted = []
    for body, polarity in candidates:
        if all(predict(body, row["graph"], counts, "validation") == (row["label"] ^ polarity)
               for row in holdback):
            accepted.append((body, polarity))
    spec.require(len(accepted) == 1, "no unique validated source")
    return accepted[0]


def solve(calibration, observations, losses, bodies):
    counts = Counter(stages=2, hypotheses=4*len(bodies))
    fits = [fit(bodies, rows[:12], counts) for rows in calibration]
    counts["fit_survivors"] = sum(map(len, fits))
    matched = [validate(f, rows[12:], counts) for f, rows in zip(fits, calibration, strict=True)]
    (selector, x), (reader, y) = matched
    spec.require(selector != reader, "same learned rule in both stages")
    banks, worlds, actions = [], [], []
    for observed in observations:
        first = predict(selector, observed["selector"], counts, "test")
        spec.require(first is not None, "inconclusive selector")
        bank = first ^ x
        second = predict(reader, observed["banks"][bank], counts, "test")
        spec.require(second is not None, "inconclusive reader")
        world = second ^ y
        banks.append(bank)
        worlds.append(world)
        actions.append(int(losses[world][1] < losses[world][0]))
    return dict(programs=[selector, reader], flip=[x, y], actions=actions, banks=banks, worlds=worlds), counts


def evaluate(cases, bodies):
    rows, counters = [], []
    for case in cases:
        spec.exact(case, ["domain", "group", "calibration", "tests", "losses"])
        result, counts = solve(case["calibration"], case["tests"], case["losses"], bodies)
        header = dict(domain=case["domain"], group=case["group"])
        rows.append(dict(**header, **result))
        counters.append(dict(**header, **counts))
    return rows, counters


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("counts", type=Path)
    args = parser.parse_args()
    decisions, resource_counts = evaluate(read(args.input), library())
    args.output.write_bytes(encode(decisions))
    args.counts.write_bytes(encode(resource_counts))
    print(json.dumps({"groups": len(decisions), "sha256": hashlib.sha256(encode(decisions)).hexdigest()}))
