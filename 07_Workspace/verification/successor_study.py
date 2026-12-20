"""Reconstruct the entire three-edit rehearsal, including unsuccessful candidates."""
import argparse
from contextlib import closing
import gzip
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.continuum.journal import Journal
from bridge.continuum.pilots import successors as s
from bridge.continuum.pilots import reassessment
from bridge.kit.engine import need, digest
from verification.pilot_study import TRIAL, replay as replay_source

SAVED = TRIAL.with_name("successor-study.json.gz")


def capture(project, run, review=False):
    with closing(Journal(project)) as j:
        entry = j.explain(run)
        data = entry["result"]
        kind = "reassessment" if review else "successors"
        need(entry["metadata"]["valid"] and data["type"] == kind and data["complete"]
             and entry["dependencies"] == [data["method"]], "Invalid experiment.")
        _, src = j.record(data["method"])
    need(src["seed" if review else "policy"] == data["source"] and src["complete"], "Changed predecessor.")
    for key in ("run", "project", "revision", "operations", "method"):
        data.pop(key)
    times = [m.pop("elapsed_ms") for m in data["meter"]]
    events = [{k: v for k, v in e.items() if k not in ("at", "seq")} for e in entry["events"]
              if e["kind"] not in ("start", "operations", "delivered")]
    return dict(result=data, events=events), times


def replay(saved, review=False):
    trial = json.loads(gzip.decompress(TRIAL.read_bytes()))["evidence"]
    replay_source(trial)
    source = trial["result"]
    with TemporaryDirectory() as directory, patch.dict(os.environ, EIC_STATE_DIR=directory):
        with closing(Journal("check")) as j:
            j.begin("pilots")
            with j.commit(source):
                pass
        first = json.loads(gzip.decompress(SAVED.read_bytes()))["evidence"] if review else saved
        with closing(Journal("check")) as j:
            run = s.experiment(j, source, first["result"]["seed"])
        rebuilt, _ = capture("check", run["run"])
        need(digest(first) == digest(rebuilt), "Changed three-round trial.")
        if review:
            with closing(Journal("check")) as j:
                review_run = reassessment.review(j, run, saved["result"]["seed"])
            rebuilt, _ = capture("check", review_run["run"], True)
    need(digest(saved) == digest(rebuilt), "Changed edits, plans, grades or evidence.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="local")
    parser.add_argument("--export")
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    path = SAVED.with_name("reassessment-study.json.gz") if args.review else SAVED
    if args.export:
        evidence, times = capture(args.project, args.export, args.review)
    else:
        evidence = json.loads(gzip.decompress(path.read_bytes()))["evidence"]
    replay(evidence, args.review)
    if args.export:
        raw = json.dumps(dict(evidence=evidence, original_elapsed_ms=times), sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode()
        with path.open("xb") as stream:
            stream.write(gzip.compress(raw, mtime=0))
    for n, row in enumerate(evidence["result"].get("rounds", []), 1):
        print("Verified round", n, row["proposal"]["child"], len(row["records"]), "paired workloads")
    for n, row in enumerate(evidence["result"].get("retests", []), 1):
        print("Verified retest", n, len(row["records"]), "paired workloads")
