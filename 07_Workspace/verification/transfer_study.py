"""Rebuild both candidate forecasts, observation labels and all 30 profile scores from saved pairs."""
import argparse
from contextlib import closing
import csv
import gzip
import io
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.continuum.development import prepare_study
from bridge.continuum.invention import transfer, repair
from bridge.continuum.journal import Journal
from bridge.continuum.language import assessment
from bridge.continuum.native import methods
from bridge.continuum.native.instruments import SWITCHES
from bridge.kit.engine import digest, need
from verification.language_study import SAVED, check

TRIAL = SAVED.with_name("transfer-study.json.gz")
PROFILES = SAVED.with_name("transfer-profiles.csv")


def snapshot(project, run, repaired=False):
    with closing(Journal(project)) as journal:
        entry = journal.explain(run)
    data = entry["result"]
    need(entry["metadata"]["valid"] and data["type"] == "transfer" and data["complete"], "Invalid transfer.")
    parents = [data["method"]]
    if repaired:
        parents.append(data.pop("previous"))
    need(sorted(entry["dependencies"]) == sorted(parents), "Incorrect parent.")
    for key in ("method", "run", "revision", "project", "operations"):
        data.pop(key)
    events = [{k: v for k, v in e.items() if k not in ("at", "seq")} for e in entry["events"]
              if e["kind"] not in ("start", "operations", "delivered")]
    return dict(result=data, events=events)


def replay(saved, original, study, prior=None):
    used = {p["seed"] for _, batch in check(original) for rows in batch.values() for p in rows}
    parent = original["result"]
    catalog, result = parent["catalog"], saved["result"]
    events = iter(saved["events"])
    model, registered = transfer.prepare(parent)
    if prior:
        need(prior["registration"] == registered, "Changed original learner.")
        for key in ("anchors", "replications"):
            used.update(p["seed"] for rows in prior[key].values() for p in rows)
        learned = repair.fit(parent, prior, transfer.case)
        need(learned == result["repair"], "Repair changed.")
        registered["repair"] = digest(learned)
    need(result["complete"] is True and result["type"] == "transfer" and result["state"] == "measured"
         and result["learner"] == model and result["registration"] == registered
         and next(events, None) == dict(kind="transfer-registered", **registered), "Unverified model.")

    def batch(key):
        rows = result[key]
        plan = next(events, {})
        stage = "Transfer " + key
        need(rows.keys() == catalog.keys() == plan["plan"].keys() and plan["kind"] == "language-plan"
             and plan["stage"] == stage, "Incomplete transfer plan.")
        seen = set()
        for _ in rows:
            e = next(events, {})
            d = e.get("domain")
            need(d in rows and d not in seen and e["kind"] == "language-measurement"
                 and e["stage"] == stage and e["fingerprint"] == digest(rows[d]), "Changed evidence.")
            seen.add(d)
            pairs = rows[d]
            need([[p["seed"], p["dose"]] for p in pairs] == plan["plan"][d], "Plan mismatch.")
            doses = [p["dose"] for p in pairs]
            need(sorted(doses) == ([1]*6 if d in SWITCHES else [.5, .5, 1, 1, 1.5, 1.5]), "Unbalanced.")
            need(doses == [p["dose"] for p in result["anchors"][d]], "Unmatched setting.")
            for p in pairs:
                need(type(p["seed"]) is int and 1_000_000 <= p["seed"] < 90_000_000 and p["seed"] not in used
                     and p["reference"]["workload_hash"] == p["probe"]["workload_hash"]
                     and p["reference"]["setting"] != p["probe"]["setting"], "Invalid exposure.")
                used.add(p["seed"])
                need(p["events"] == methods.classify(study, catalog[d], p), "Changed outcome.")
        return rows

    anchors = batch("anchors")
    estimates, fallback = transfer.forecast(parent, model, anchors)
    if prior:
        choices = repair.apply(parent, learned, anchors, estimates, transfer.case)
        need(choices == result["choices"], "Choice counts changed.")
    seal = digest([registered, anchors, estimates, fallback])
    need(estimates == result["forecasts"] and fallback == result["fallback"] and seal == result["seal"]
         and next(events, None) == dict(kind="sealed-transfer", seal=seal), "Changed forecast.")
    outcome = assessment.observed(batch("replications"))
    decision = transfer.compare(estimates, outcome, catalog, repaired=bool(prior))
    need(result["executions"] == 720 and result["decision"] == decision
         and next(events, None) == dict(kind="checked-transfer", decision=digest(decision))
         and next(events, None) is None, "Unverified result.")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    arms = transfer.ARMS + (repair.EXTRA if prior else ())
    writer.writerow(["profile", "name", "n", *arms])
    for d, counts in decision["profiles"].items():
        writer.writerow([d, catalog[d]["name"], counts["n"], *(counts[a] for a in arms)])
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="local")
    parser.add_argument("--export")
    parser.add_argument("--repair", action="store_true", help="Replay both the initial and the repair trial.")
    args = parser.parse_args()
    original = json.loads(gzip.decompress(SAVED.read_bytes()))
    prior = None
    if args.repair:
        prior = json.loads(gzip.decompress(TRIAL.read_bytes()))
        TRIAL = TRIAL.with_name("repair-study.json.gz")
        PROFILES = PROFILES.with_name("repair-profiles.csv")
    evidence = (snapshot(args.project, args.export, args.repair) if args.export else
                json.loads(gzip.decompress(TRIAL.read_bytes())))
    with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
        study = prepare_study("check")
        with closing(Journal("check")) as journal:
            _, comparison = journal.record(study["run"])
        if prior:
            replay(prior, original, comparison)
        text = replay(evidence, original, comparison, prior["result"] if prior else None)
    if args.export:
        payload = json.dumps(evidence, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        with TRIAL.open("xb") as file:
            file.write(gzip.compress(payload, mtime=0))
        with PROFILES.open("x", encoding="utf-8", newline="") as file:
            file.write(text)
    need(PROFILES.read_text(encoding="utf-8") == text, "Changed profile table.")
    print("Verified the registered methods, seals, replication order and scores.", evidence["result"]["decision"]["totals"])
