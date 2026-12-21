"""Fresh P5 draw from a public randomness beacon, on the frozen repaired build.

Steps: fetch the committed drand round, derive one seed per set, run the unchanged
author generators and validators, commit the input hashes, run the unchanged P5
trial once per set in Docker workers, then score with the unchanged assessor.
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
import os
ROOT = Path(os.environ.get("EIC_ROOT", HERE.parents[1]))
P5 = ROOT / "07_Workspace" / "verification" / "p5"
sys.path.insert(0, str(ROOT / "07_Workspace"))
sys.path.insert(0, str(P5))

COMMIT = json.loads((HERE / "COMMITMENT.json").read_text())
CHAIN = "52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971"
WORK = HERE / "work"


def beacon():
    path = HERE / "beacon.json"
    if not path.exists():
        url = f"https://api.drand.sh/{CHAIN}/public/{COMMIT['drand_round']}"
        with urllib.request.urlopen(url, timeout=30) as r:
            path.write_bytes(r.read())
    data = json.loads(path.read_text())
    assert data["round"] == COMMIT["drand_round"], "wrong round"
    return data["randomness"]


def main():
    randomness = beacon()
    WORK.mkdir(exist_ok=True)
    fresh = {}
    for s in "ABC":
        seed = hashlib.sha256(bytes.fromhex(randomness) + b"EIC-P5-fresh/" + s.encode()).hexdigest()
        ent = WORK / f"entropy-{s}.hex"
        ent.write_text(seed + "\n", encoding="ascii")
        out = WORK / s
        if not (out / "input.json").exists():
            subprocess.run([sys.executable, "-IB", str(P5 / "author" / s / "author.py"), "--entropy", str(ent),
                            "--groups", "96", "--out", str(out)], check=True)
        subprocess.run([sys.executable, "-IB", str(P5 / "author" / s / "validate.py"), str(out), "--groups", "96"],
                       check=True)
        fresh[s] = hashlib.sha256((out / "input.json").read_bytes()).hexdigest()
    (HERE / "fresh_commitments.json").write_text(json.dumps(fresh, indent=2) + "\n")

    import trial
    from assess import assess
    original_read = trial.read

    def gated_read(path):
        if Path(path) == P5 / "commitments.json":
            return fresh
        return original_read(path)

    trial.read = gated_read
    summary = {}
    for s in "ABC":
        out = WORK / f"result-{s}"
        if not (out / "ledger.json").exists():
            trial.run(WORK / s / "input.json", out, False)
        batch = original_read(WORK / s / "input.json")
        keys = original_read(WORK / s / "key.json")
        decisions = original_read(out / "decisions.json")
        report = assess(batch, keys, decisions)
        ledger = original_read(out / "ledger.json")
        summary[s] = dict(input=fresh[s], decisions=ledger["decisions"], excluded=report["excluded"],
                          passed=report["passed"],
                          families={d: dict(passed=r["passed"],
                                            failed=[k for k, c in r["comparisons"].items() if not c["pass_test"]],
                                            regret=r["regret"])
                                    for d, r in report["families"].items()})
        print(s, "passed" if report["passed"] else "FAILED", "excluded", report["excluded"], flush=True)
    summary["all_sets_passed"] = all(summary[s]["passed"] for s in "ABC")
    (HERE / "results.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
