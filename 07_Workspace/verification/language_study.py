"""Replay the first prospective study in clean memory from raw pairs or the native ZIP."""
import argparse
from contextlib import closing
from copy import deepcopy
import csv
import gzip
import io
from itertools import groupby
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge import research
from bridge.continuum.journal import Journal
from bridge.continuum.language import assessment, challenge, experiment, runtime
from bridge.continuum.native.instruments import FACTORS, SWITCHES
from bridge.continuum.native.panel import BUNDLE, Panel
from bridge.continuum.reasoning.evidence import folds
from bridge.kit.engine import digest, need
from bridge.registry import execute


SAVED = Path(__file__).resolve().parent / "continuum" / "language-study.json.gz"
KINDS = {"language-plan", "language-measurement", "language-growth", "sealed-language", "checked-language"}


def snapshot(project, run):
    with closing(Journal(project)) as s:
        entry = s.explain(run)
    data = entry["result"]
    need(entry["metadata"]["valid"] and data["type"] == "evolution" and data["complete"]
         and not data["incumbent"] and not data["starting_library"], "Expected a complete first study.")
    for k in ("project", "run", "revision", "study", "operations"):
        data.pop(k, None)
    events = []
    for kind, group in groupby((e for e in entry["events"] if e["kind"] in KINDS), key=lambda e: e["kind"]):
        # Parallel workers can finish in any order within a stage.
        for e in sorted(group, key=lambda e: e.get("domain", "")):
            events.append({k: v for k, v in e.items() if k not in ("at", "seq")})
    return dict(result=data, events=events)


def check(saved):
    data = saved["result"]
    need(data["type"] == "evolution" and data["complete"] is True and data["incumbent"] is None
         and data["starting_library"] == [] and data["starting_program"] is None,
         "Expected a complete first study.")
    events = iter(saved["events"])
    catalog = data["catalog"]
    groups = json.loads(research._read(research.PHASE + "/checkpoint.json"))
    need(data["bundle"] == groups["bundle_sha256"] == BUNDLE and set(catalog) == set(FACTORS),
         "Wrong native sources.")
    for meta in groups["domains"]:
        d = meta["domain"]
        goals = meta["mechanism_diagnostic"]["directionally_interpreted_observations"]
        need(catalog[d] == dict(name=meta["name"], factor=FACTORS[d], kernel=meta["kernel_sha256"],
                                 archive=meta["archive_sha256"],
                                 goals={g["endpoint"]: g["direction"] for g in goals}), "Changed profile.")
    expected = folds(catalog)
    need(data["split"] == {d: expected[v["kernel"]] for d, v in catalog.items()}
         and all(type(fold) is int for fold in data["split"].values()), "Invalid kernel partition.")
    current = experiment.identity(SimpleNamespace(fingerprint=digest(catalog)))
    need(challenge.compatible(data["scope"], current), "Unrecognized study version.")
    plans, used = [], set()

    def take(kind):
        event = next(events, None)
        need(isinstance(event, dict) and event.get("kind") == kind, "Unsealed or misordered evidence.")
        return event

    def batch(rows, count, paired=None):
        event = take("language-plan")
        plan = event["plan"]
        need(set(plan) == set(rows) == set(catalog), "Missing a profile.")
        for d in sorted(plan):
            trials = rows[d]
            need([[p["seed"], p["dose"]] for p in trials] == plan[d], "Plan mismatch.")
            doses = [p["dose"] for p in trials]
            expected = [1] * count if d in SWITCHES else [.5, 1, 1.5] * (count // 3)
            need(sorted(doses) == sorted(expected), "Unbalanced experiment.")
            if paired is not None:
                need(doses == [p["dose"] for p in paired[d]], "Changed replication setting.")
            for p in trials:
                need(type(p["seed"]) is int and 1_000_000 <= p["seed"] < 90_000_000 and p["seed"] not in used,
                     "Invalid or repeated seed.")
                used.add(p["seed"])
                a, b = p["reference"], p["probe"]
                need(a["setting"] != b["setting"] and a["workload_hash"] == b["workload_hash"],
                     "Unmatched recorded inputs.")
            measured = take("language-measurement")
            need(measured["domain"] == d and event["stage"] == measured["stage"]
                 and measured["fingerprint"] == digest(trials), "Measurement mismatch.")
        plans.append((event, rows))

    batch(data["pilot"], assessment.PILOT)
    need(len(data["blocks"]) == assessment.BLOCKS, "Incomplete study.")
    records, selected = [], None
    for n, b in enumerate(data["blocks"], 1):
        growth = take("language-growth")
        need(n == b["number"] == growth["number"] and growth["fingerprint"] == digest(b["growth"]),
             "Changed growth record.")
        step = b["growth"]
        need(step["incumbent"] == selected and step["records"][:len(records)] == records
             and step["selected"] == growth["selected"] and step["tried"] == growth["tried"]
             and step["additions"] == growth["additions"] == [r["name"] for r in step["records"][len(records):]],
             "Inconsistent program lineage.")
        records, selected = step["records"], step["selected"]
        runtime.compile_steps(selected, runtime.definitions(records))
        batch(b["anchors"], assessment.PAIRS)
        sealed = take("sealed-language")
        need(sealed["number"] == n and sealed["forecasts"] == digest(b["forecasts"])
             and sealed["seal"] == b["seal"] == assessment.seal(n, b["growth"], b["forecasts"], b["anchors"]),
             "Changed prediction.")
        batch(b["replications"], assessment.PAIRS, b["anchors"])
        scored = take("checked-language")
        actual = assessment.observed(b["replications"])
        results, profiles = assessment.assess(b["forecasts"], actual, catalog)
        need(scored["number"] == n and results == b["scores"] == scored["scores"] and profiles == b["profiles"],
             "Score mismatch.")
    need(next(events, None) is None and len(used) * 2 == data["executions"] == 5400, "Unexpected exposure count.")
    decision = assessment.verdict(data["blocks"])
    need(decision == data["decision"], "Decision mismatch.")
    eligible = decision["sustained"] and decision["replaces"] and bool(records)
    need(data["library"] == records and data["selected"] == selected
         and data["state"] == ("trial" if eligible else "held"), "Qualification differs from the sealed study.")
    return plans


def replay(saved, native):
    plans = check(saved)
    print("Verified order, plans, seals and scores. Repeating with",
          "the source ZIP." if native else "recorded input pairs.", flush=True)
    panel = Panel() if native else None
    batches = iter(plans)
    settings = iter([{d: [p[1] for p in pairs] for d, pairs in e["plan"].items()}
                     for i, (e, _) in enumerate(plans) if i == 0 or i % 2])
    seeds = iter([p[0] for e, _ in plans for d in sorted(e["plan"]) for p in e["plan"][d]])

    class Source:
        entries = saved["result"]["catalog"]
        fingerprint = digest(entries)

        def run(self, requested, stage, *, workers, on_result):
            event, rows = next(batches)
            need(event["stage"] == stage and event["plan"] == requested, "Unexpected request.")
            print(stage, flush=True)
            if native:
                panel.run(requested, stage, workers=workers, on_result=on_result)
            else:
                for d in sorted(rows):
                    # Do not supply events, predictions, method definitions or scores.
                    raw = [{k: deepcopy(p[k]) for k in ("seed", "dose", "reference", "probe")} for p in rows[d]]
                    on_result(d, raw)

    with TemporaryDirectory() as tmp, patch.dict(os.environ, EIC_STATE_DIR=tmp), \
            patch.object(experiment, "Panel", Source), patch.object(experiment, "design", side_effect=settings), \
            patch.object(experiment, "secrets", SimpleNamespace(randbelow=lambda n: next(seeds) - 1_000_000)):
        report = execute("eic.evolve", dict(project="verification"))["result"]
        print(report["summary"])
        actual = snapshot("verification", report["data"]["run"])
        previous, current = saved["result"]["scope"], actual["result"]["scope"]
        need(challenge.compatible(previous, current), "Incompatible study implementation.")
        if previous != current:
            print("Replaying the original scope with stricter validation.", previous, current)
            actual["result"]["scope"] = previous
        differences = [k for k in actual["result"] if actual["result"][k] != saved["result"].get(k)]
        need(not differences and actual == saved, "Replay mismatch. Inspect " + ", ".join(differences))
        print("All operator definitions, measurements, forecasts and decisions reproduced.")


def reverse_sample(saved):
    """Re-execute the first pair per profile and stage, reversing stage and arm order."""
    plans = check(saved)
    panel = Panel()
    originals = {d: [rows[d][0] for _, rows in reversed(plans)] for d in sorted(panel.entries)}
    requests = {d: [[p["seed"], p["dose"]] for p in pairs] for d, pairs in originals.items()}
    observed = panel.run(requests, "Order control", reverse=True)
    comparisons = 0
    for d, pairs in originals.items():
        for expected, actual in zip(pairs, observed[d], strict=True):
            for arm in ("reference", "probe"):
                a, b = expected[arm], actual[arm]
                need(a["setting"] == b["setting"] and a["workload_hash"] == b["workload_hash"],
                     f"{d} changed inputs.")
                for key, value in a["values"].items():
                    need(math.isclose(value, b["values"][key], rel_tol=1e-9, abs_tol=1e-9),
                         f"{d} changed endpoint {key}.")
                    comparisons += 1
    print("Reversed stage and arm order.", comparisons, "endpoint values reproduced.")


def profile_table(saved):
    data = saved["result"]
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    methods = ["evolved", "previous_eic", "repeat_last", "pooled", "matched", "no_library", "frozen"]
    writer.writerow(["profile", "name", "predictions", *methods, "block_1", "block_2", "block_3"])
    for d, counts in sorted(data["decision"]["profiles"].items()):
        writer.writerow([d, data["catalog"][d]["name"], counts["n"], *(counts[k] for k in methods),
                         *(b["profiles"][d]["evolved"]["correct"] for b in data["blocks"])])
    return stream.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=SAVED)
    parser.add_argument("--project", default="local")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--export")
    mode.add_argument("--native", action="store_true")
    mode.add_argument("--reverse-sample", action="store_true")
    mode.add_argument("--csv", type=Path, help="Write correct counts for each profile.")
    args = parser.parse_args()
    if args.export:
        evidence = snapshot(args.project, args.export)
        check(evidence)
        payload = json.dumps(evidence, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()
        with args.file.open("xb") as stream:
            stream.write(gzip.compress(payload, mtime=0))
    else:
        saved = json.loads(gzip.decompress(args.file.read_bytes()))
        if args.csv:
            check(saved)
            with args.csv.open("x", encoding="utf-8", newline="") as out:
                out.write(profile_table(saved))
        elif args.reverse_sample:
            reverse_sample(saved)
        else:
            replay(saved, args.native)
