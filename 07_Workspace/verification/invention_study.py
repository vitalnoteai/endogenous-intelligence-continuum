"""Rebuild every proposal, probe, model and prediction of the development study."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.continuum.journal import Journal
from bridge.kit.engine import need
from bridge.registry import execute

TRIAL = Path(__file__).parent / "continuum" / "invention-study.json"


def snapshot(project, run):
    with closing(Journal(project)) as journal:
        entry = journal.explain(run)
    data = entry["result"]
    need(entry["metadata"]["valid"] and data["type"] == "invention"
         and data["examples"] is None and not entry["dependencies"], "Expected the public development task.")
    for key in ("run", "revision", "project", "operations"):
        data.pop(key)
    events = [{k: v for k, v in e.items() if k not in ("at", "seq")} for e in entry["events"]
              if e["kind"] not in ("start", "operations", "delivered")]
    return dict(result=data, events=events)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="local")
    parser.add_argument("--export")
    args = parser.parse_args()
    saved = snapshot(args.project, args.export) if args.export else json.loads(TRIAL.read_text(encoding="utf-8"))
    with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
        result = execute("eic.invent", {})["result"]["data"]
        rebuilt = snapshot(result["project"], result["run"])
    need(saved == rebuilt, "Development replay mismatch.")
    if args.export:
        with TRIAL.open("x", encoding="utf-8", newline="\n") as file:
            json.dump(saved, file, sort_keys=True, allow_nan=False, separators=(",", ":"))
            file.write("\n")
    print("Verified the research log, proposals, forecasts and audit.", result["results"])
