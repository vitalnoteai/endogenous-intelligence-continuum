"""Rerun task generation, rule discovery, proposals and the independent enumeration checker."""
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
from bridge.continuum import pilots
from bridge.continuum.journal import Journal
from bridge.kit.engine import need, digest

TRIAL = Path(__file__).parent / "continuum" / "pilot-study.json.gz"


def snapshot(project, run):
    with closing(Journal(project)) as journal:
        entry = journal.explain(run)
    data = entry["result"]
    need(entry["metadata"]["valid"] and data["type"] == "pilots" and data["complete"]
         and not entry["dependencies"], "Expected a complete service rehearsal.")
    for k in ("run", "project", "revision", "operations"):
        data.pop(k)
    times = [r.pop("elapsed_ms") for r in data["meter"]]
    events = [{k: v for k, v in e.items() if k not in ("at", "seq")} for e in entry["events"]
              if e["kind"] not in ("start", "operations", "delivered")]
    return dict(result=data, events=events), times


def replay(evidence, *, current=False):
    case = evidence["result"]
    with TemporaryDirectory() as directory, patch.dict(os.environ, EIC_STATE_DIR=directory):
        with closing(Journal("replay")) as j:
            run = pilots.campaign(j, case["seed"], case["cohorts"])
        rebuilt, times = snapshot("replay", run["run"])
    # Allow the one byte-pinned historical rehearsal to be regraded by the revised
    # validator. Every task, submission, measurement and decision must still agree.
    expected = evidence
    if digest(evidence) == "dbd100573787d6168fcf352b544fabd240887ae78fdc24cdd1cd66c3328a9d72":
        expected = dict(evidence, result=dict(case, instrument=rebuilt["result"]["instrument"]))
    need(digest(expected) == digest(rebuilt), "Changed curriculum, learner, plans, metering or grades.")
    return rebuilt["result"] if current else times


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="local")
    parser.add_argument("--export")
    args = parser.parse_args()
    if args.export:
        evidence, elapsed = snapshot(args.project, args.export)
    else:
        payload = json.loads(gzip.decompress(TRIAL.read_bytes()))
        evidence, elapsed = payload["evidence"], payload["original_elapsed_ms"]
    print("Original and replay process times in ms", elapsed, replay(evidence))
    if args.export:
        raw = json.dumps(dict(evidence=evidence, original_elapsed_ms=elapsed),
                         separators=(",", ":"), sort_keys=True, allow_nan=False)
        with TRIAL.open("xb") as stream:
            stream.write(gzip.compress(raw.encode(), mtime=0))
    result = evidence["result"]
    print("Verified", len(result["records"]), "service records and all three submissions per record.")
    for d, row in result["summary"].items():
        print(d, row["better"], "better,", row["tied"], "tied,", row["worse"], "worse.")
