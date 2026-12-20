"""Repeat complete autonomous cycles on the original archive in disposable project memory."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.continuum.journal import Journal
from bridge.continuum.native import cycle
from bridge.kit.engine import digest, need
from bridge.registry import execute


HERE = Path(__file__).resolve().parent
SAVED = HERE / "continuum/native-learning.json"


def audit(project, run):
    with closing(Journal(project)) as journal:
        record = journal.explain(run)
    data = record["result"]
    need(data["type"] == "native" and data["complete"] and record["metadata"]["valid"],
         "Expected a completed native cycle.")
    events = record["events"]
    plans = [e for e in events if e["kind"] == "experiment-plan"]
    sealed, = (e for e in events if e["kind"] == "sealed-native")
    checked, = (e for e in events if e["kind"] == "checked-native")
    need(plans[-2]["seq"] < sealed["seq"] < plans[-1]["seq"] < checked["seq"], "Wrong event order.")
    need(digest([sealed["code"], sealed["forecasts"]]) == sealed["seal"] == data["seal"]
         == digest([data["candidate"], data["forecasts"]]), "Changed forecast.")
    history = data["observations"]
    domains = sorted(history)
    need(domains == [f"D{i:02}" for i in range(1, 31)], "Wrong domain coverage.")
    inputs, pairs = [], []
    for i, e in enumerate(plans):
        inputs.append([e["plan"][d]["seed"] for d in domains])
        for d in domains:
            row = history[d][i]
            need(all(row[k] == v for k, v in e["plan"][d].items()), "Deviation from the recorded plan.")
            pairs.append([d, row["seed"], row["dose"], row["reason"],
                          *[[row[a]["setting"], row[a]["values"], row[a]["workload_hash"]]
                            for a in ("reference", "probe")]])
    need(len(pairs) == data["pairs"] and len(set(r[1] for r in pairs)) == len(pairs), "Incomplete or repeated trial.")
    for name, forecast in data["forecasts"].items():
        votes = [(guess, history[d][-1]["events"][k]["response"])
                 for d in domains for k, guess in forecast[d].items()]
        score = dict(n=len(votes), matches=sum(x == y for x, y in votes), abstained=sum(x is None for x, _ in votes))
        need(score == data["scores"][name] and len(votes) == 101, "Unexpected score.")
    return dict(bundle=data["bundle"], profiles=digest(data["catalog"]), rounds=data["development_rounds"],
                seeds=inputs, executions=data["executions"], measurements=digest(pairs), seal=data["seal"],
                previous=data["previous"] is not None, incumbent=data["incumbent"] is not None,
                candidate=data["candidate"], progress=data["progress"], scores=data["scores"],
                state=data["state"], domain_scores=data["domain_scores"])


def repeat(expected, *, series=False):
    """Only supply the sequence of seed draws. The controller must rediscover all decisions."""
    used = set()
    need(expected, "No cycles to repeat.")
    requests = [expected] if series else [[experiment] for experiment in expected]
    for index, group in enumerate(requests, 1):
        rounds, = {experiment["rounds"] for experiment in group}
        seeds = [s for experiment in group for row in experiment["seeds"] for s in row]
        need(not used.intersection(seeds) and len(set(seeds)) == len(seeds), "Reused seed.")
        used.update(seeds)
        draws = iter(seeds)

        def draw(upper):
            value = next(draws) - 1_000_000
            need(0 <= value < upper, "Invalid seed.")
            return value

        print("Repeating request", index, "with", len(seeds) * 2, "executions", flush=True)
        with patch.object(cycle, "secrets", SimpleNamespace(randbelow=draw)):
            result = execute("eic.native", dict(project="replication", rounds=rounds, cycles=len(group)))["result"]
        print(result["summary"], flush=True)
        records = result["data"]["cycles"] if len(group) > 1 else [result["data"]]
        need(next(draws, None) is None, "Fewer experiments than expected.")
        for record, experiment in zip(records, group, strict=True):
            actual = audit("replication", record["run"])
            errors = [k for k in actual if actual[k] != experiment.get(k)]
            need(not errors and actual == experiment, "Nonidentical replay. Check " + ", ".join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=SAVED)
    parser.add_argument("--export", nargs="+", metavar="RUN")
    parser.add_argument("--project", default="local")
    parser.add_argument("--series", action="store_true", help="Replay all cycles in one request.")
    args = parser.parse_args()
    if args.export:
        records = [audit(args.project, run) for run in args.export]
        with args.file.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(records, out, indent=2, sort_keys=True, allow_nan=False)
            out.write("\n")
    else:
        with TemporaryDirectory() as tmp, patch.dict(os.environ, EIC_STATE_DIR=tmp):
            repeat(json.loads(args.file.read_text(encoding="utf-8")), series=args.series)
        print("Reproduced measurements, methods, forecasts, scores and retention decisions.")
