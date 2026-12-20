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
from bridge.kit.engine import need, digest
from verification.pilot_study import TRIAL, replay as replay_source

SAVED = TRIAL.with_name("successor-study.json.gz")


def capture(project, run):
    with closing(Journal(project)) as j:
        entry = j.explain(run)
        data = entry["result"]
        need(entry["metadata"]["valid"] and data["type"] == "successors" and data["complete"]
             and entry["dependencies"] == [data["method"]], "Invalid experiment.")
        _, src = j.record(data["method"])
    need(src["policy"] == data["source"] and src["complete"], "Changed predecessor.")
    for key in ("run", "project", "revision", "operations", "method"):
        data.pop(key)
    times = [m.pop("elapsed_ms") for m in data["meter"]]
    events = [{k: v for k, v in e.items() if k not in ("at", "seq")} for e in entry["events"]
              if e["kind"] not in ("start", "operations", "delivered")]
    return dict(result=data, events=events), times


def replay(saved):
    trial = json.loads(gzip.decompress(TRIAL.read_bytes()))["evidence"]
    replay_source(trial)
    source = trial["result"]
    with TemporaryDirectory() as directory, patch.dict(os.environ, EIC_STATE_DIR=directory):
        with closing(Journal("check")) as j:
            j.begin("pilots")
            with j.commit(source):
                pass
        with closing(Journal("check")) as j:
            run = s.experiment(j, source, saved["result"]["seed"])
        rebuilt, _ = capture("check", run["run"])
    need(digest(saved) == digest(rebuilt), "Changed edits, plans, grades or evidence.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="local")
    parser.add_argument("--export")
    args = parser.parse_args()
    if args.export:
        evidence, times = capture(args.project, args.export)
    else:
        evidence = json.loads(gzip.decompress(SAVED.read_bytes()))["evidence"]
    replay(evidence)
    if args.export:
        raw = json.dumps(dict(evidence=evidence, original_elapsed_ms=times), sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode()
        with SAVED.open("xb") as stream:
            stream.write(gzip.compress(raw, mtime=0))
    for n, row in enumerate(evidence["result"]["rounds"], 1):
        print("Verified round", n, row["proposal"]["child"], len(row["records"]), "paired workloads")
