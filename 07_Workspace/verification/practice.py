"""Replay the integrated three-profile run using only the recorded sample seeds."""
from contextlib import closing
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.continuum import sources
from bridge.continuum.journal import Journal
from bridge.kit.engine import digest, need
from bridge.registry import execute


RECORDED = Path(__file__).parent / "continuum" / "practice.json"
PROFILES = ("D02", "D03", "D04")


def summarize(project):
    with closing(Journal(project)) as s:
        rows = [s.record(key)[1] for key, in s.db.db.execute(
            "SELECT run FROM episodes WHERE valid=1 ORDER BY seq")]
        studies = [r for r in rows if r.get("type") == "reasoning"]
        need(len(studies) == 1 and s.active(studies[0]["scope"]) == studies[0], "Missing active study.")
        study = studies[0]
        pilots = {r["run"]: r for r in rows if r["state"] == "pilot"}
        summary = dict(study=digest([f["code"] for f in study["folds"]]), profiles={})
        for domain in PROFILES:
            trials = [r for r in rows if r.get("schema", {}).get("profile", {}).get("domain") == domain]
            need(trials, "Missing simulator trials.")
            pilot = pilots[trials[0]["selection"]["pilot"]]
            checks, attempts = [], []
            for r in trials:
                need(r["review"]["method"] == study["run"] and r["selection"]["pilot"] == pilot["run"],
                     "Disconnected trial.")
                confirmation = r["route"] == "reuse" and r["state"] == "trial"
                if confirmation:
                    need(s.active(r["scope"]) == r and r["observed_span"] > r["limits"]["tolerance"],
                         "Stale or uninformative confirmation.")
                    checks.append(r["schema"]["target"])
                attempts.append(dict(seed=r["source"]["seed"], target=r["schema"]["target"], route=r["route"],
                                     state=r["state"], program_hash=r["program_sha256"], span=r["observed_span"],
                                     observations=r["observations"], n=r["score"]["n"], matches=r["score"]["matches"],
                                     tolerance=r["limits"]["tolerance"], prediction_review=r["review"]["prediction"]))
            need(len(set(checks)) == len(checks) == len(pilot["choices"]), "Missing a distinct confirmation.")
            summary["profiles"][domain] = dict(probes=pilot["probes"], grids=pilot["grids"],
                                               pilot_hash=pilot["measurements_hash"],
                                               settings={k: v["settings"] for k, v in pilot["choices"].items()},
                                               trials=attempts)
    return summary


def replay():
    reference = json.loads(RECORDED.read_bytes())
    seeds = iter(row["seed"] for d in PROFILES for row in reference["profiles"][d]["trials"])
    generator = SimpleNamespace(randbits=lambda bits: next(seeds))
    with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, EIC_STATE_DIR=tmp), \
            patch.object(sources, "secrets", generator):
        for domain in PROFILES:
            args = dict(domain=domain, project="reproduction")
            receipt = execute("eic.develop", args)["result"]
            print(domain, receipt["summary"], flush=True)
            check = execute("eic.develop", args)["result"]["data"]
            need(check["reused_pilot"] and check["study"]["recalled"] and not check["rows"],
                 "An unchanged request should reuse its evidence.")
        need(next(seeds, None) is None, "Unused seeds.")
        need(summarize("reproduction") == reference, "Practice evidence differs from the recorded run.")
    print("Reproduced all profiles, pilot hashes, programs, reviews and rechecks.")


if __name__ == "__main__":
    replay()
