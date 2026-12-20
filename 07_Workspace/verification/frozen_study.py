"""Check the frozen follow-up against the separate prospective study and event order."""
import argparse
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.continuum.journal import Journal
from bridge.continuum.language import assessment, challenge
from bridge.continuum.native import methods
from bridge.continuum.native.instruments import SWITCHES
from bridge.kit.engine import digest, need
from verification.language_study import SAVED, check


FOLLOW = SAVED.with_name("frozen-study.json.gz")
PROFILES = FOLLOW.with_name("frozen-profiles.csv")


def snapshot(project, run):
    with closing(Journal(project)) as journal:
        record = journal.explain(run)
        data = record["result"]
        need(record["metadata"]["valid"] and data["type"] == "challenge" and data["complete"],
             "Expected a completed follow-up.")
        _, parent = journal.record(data["method"])
        _, study = journal.record(parent["study"])
    for key in ("project", "method", "operations", "run", "revision"):
        data.pop(key)
    kinds = {"language-plan", "language-measurement", "sealed-follow-up", "checked-follow-up"}
    events = [{k: v for k, v in event.items() if k not in ("at", "seq")}
              for event in record["events"] if event["kind"] in kinds]
    return dict(result=data, events=events, comparator=digest([f["code"] for f in study["folds"]]))


def verify(saved, original, study):
    used = {p["seed"] for _, profiles in check(original) for rows in profiles.values() for p in rows}
    parent = original["result"]
    history, programs = challenge.freeze(parent)
    data = saved["result"]
    events = iter(saved["events"])
    need(data["programs"] == programs and digest([f["code"] for f in study["folds"]]) == saved["comparator"], "Changed program.")
    need(digest([history, parent["library"]]) == data["context"], "Changed reference context.")

    def validate(stage, rows):
        event = next(events, {})
        need(event.get("kind") == "language-plan" and event["stage"] == stage
             and event["plan"].keys() == rows.keys() == history.keys(), "Unexpected event or coverage.")
        seen = set()
        for _ in history:
            stamp = next(events, {})
            need(stamp.get("kind") == "language-measurement" and stamp["stage"] == stage, "Wrong event order.")
            d = stamp["domain"]
            pairs = rows[d]
            need(d not in seen and len(pairs) == challenge.N and digest(pairs) == stamp["fingerprint"],
                 "Repeated or altered measurement.")
            seen.add(d)
            need(event["plan"][d] == [[p["seed"], p["dose"]] for p in pairs], "Plan mismatch.")
            for i in range(0, challenge.N, challenge.WIDTH):
                settings = sorted(p["dose"] for p in pairs[i:i + challenge.WIDTH])
                need(settings == ([1] * 6 if d in SWITCHES else [.5, .5, 1, 1, 1.5, 1.5]), "Unbalanced setting.")
            for p in pairs:
                need(type(p["seed"]) is int and 1_000_000 <= p["seed"] < 90_000_000
                     and p["seed"] not in used and p["reference"]["workload_hash"] == p["probe"]["workload_hash"]
                     and p["reference"]["setting"] != p["probe"]["setting"], "Invalid pair.")
                used.add(p["seed"])
                need(methods.classify(study, parent["catalog"][d], p) == p["events"], "Changed label.")

    validate("New anchors", data["anchors"])
    predictions = challenge.forecasts(history, programs, parent["library"], data["anchors"])
    seal = digest([data["context"], programs, data["anchors"], predictions])
    need(next(events, None) == dict(kind="sealed-follow-up", seal=seal) and seal == data["seal"]
         and predictions == data["forecasts"], "Invalid prediction or seal.")
    validate("New replications", data["replications"])
    for d in history:
        need([p["dose"] for p in data["anchors"][d]] == [p["dose"] for p in data["replications"][d]],
             "Unmatched settings.")
    decision = challenge.score_all(predictions, assessment.observed(data["replications"]))
    need(next(events, None) == dict(kind="checked-follow-up", decision=digest(decision)) and next(events, None) is None,
         "Incorrect scoring order.")
    need(data["type"] == "challenge" and data["complete"] is True
         and data["decision"] == decision and data["executions"] == 2160 and len(used) == 3780
         and data["state"] == ("passed" if decision["sustained"] else "missed"), "Changed result.")
    return decision


def table(decision, catalog):
    # Follow-up controls use the same program history. No prior EIC refit occurs.
    import csv
    import io
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    keys = ["n", "evolved", "frozen", "no_library", "repeat_last", "pooled", "matched"]
    writer.writerow(["profile", "name", *keys])
    for d, counts in sorted(decision["profiles"].items()):
        writer.writerow([d, catalog[d]["name"], *(counts[k] for k in keys)])
    return stream.getvalue()


if __name__ == "__main__":
    import os
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    from bridge.continuum.development import prepare_study

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export")
    parser.add_argument("--project", default="local")
    args = parser.parse_args()
    original = json.loads(gzip.decompress(SAVED.read_bytes()))
    evidence = snapshot(args.project, args.export) if args.export else json.loads(gzip.decompress(FOLLOW.read_bytes()))
    with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
        study = prepare_study("check")
        with closing(Journal("check")) as journal:
            _, result = journal.record(study["run"])
        verified = verify(evidence, original, result)
    text = table(verified, original["result"]["catalog"])
    if args.export:
        with FOLLOW.open("xb") as file:
            file.write(gzip.compress(json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode(), mtime=0))
        with PROFILES.open("x", encoding="utf-8", newline="") as file:
            file.write(text)
    need(PROFILES.read_text(encoding="utf-8") == text, "Mismatched profile report.")
    print("Verified both sets of observations, programs, forecasts and scores.", verified["passed"])
