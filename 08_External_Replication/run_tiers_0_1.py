#!/usr/bin/env python3
"""Run Tier 0 (integrity) and Tier 1 (computational reproduction) of the replication kit.

Python 3.9+ standard library only. Writes raw outputs and tier01_report.json to --out,
which must lie outside the repository so that a rerun of Tier 0 still sees the
released bytes only.

    python 08_External_Replication/run_tiers_0_1.py --out ../eic_replication_output
"""
import argparse
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kitlib import ROOT, check_inputs, sha256_file, tolerant_text_match, write_json  # noqa: E402

TIER1 = [
    ("tier1_main.txt", "04_Reproduction/reproduce_reported_eic_results.py", "04_Reproduction/RECALCULATION_OUTPUT.txt"),
    ("tier1_stats.txt", "04_Reproduction/calculate_statistics.py", "04_Reproduction/ORIGINAL_STATS_OUTPUT.txt"),
]


def run(script):
    proc = subprocess.run([sys.executable, str(ROOT / script)], capture_output=True, text=True, cwd=str(ROOT))
    return proc.returncode, proc.stdout, proc.stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=str(ROOT.parent / "eic_replication_output"), help="output directory outside the repository")
    args = parser.parse_args()
    out = Path(args.out).resolve()
    if out == ROOT or ROOT in out.parents:
        raise SystemExit("--out must be outside the repository; files written inside it would change the Tier 0 inventory")
    out.mkdir(parents=True, exist_ok=True)

    report = {
        "kit": "EIC external replication kit, protocol v1.0",
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "tiers": {},
    }

    bad = check_inputs()
    report["inputs"] = {"status": "PASS" if not bad else "FAIL", "mismatches": bad}

    code, stdout, stderr = run("04_Reproduction/verify_release.py")
    (out / "tier0.txt").write_text(stdout + stderr, encoding="utf-8")
    manifest_count = json.loads((ROOT / "FILE_MANIFEST.json").read_text(encoding="utf-8"))["file_count"]
    expected_tier0 = f"Release integrity: PASS ({manifest_count} files)"
    tier0_ok = code == 0 and stdout.strip() == expected_tier0 and not bad
    report["tiers"]["0"] = {"status": "PASS" if tier0_ok else "FAIL", "exit_code": code, "stdout": stdout.strip()}

    if not tier0_ok:
        report["tiers"]["1"] = {"status": "NOT ATTEMPTED", "reason": "Tier 0 failed; later tiers would test different bytes"}
    else:
        results = []
        all_ok = True
        for name, script, expected_file in TIER1:
            code, stdout, stderr = run(script)
            (out / name).write_text(stdout, encoding="utf-8")
            expected = (ROOT / expected_file).read_text(encoding="utf-8")
            if stdout == expected:
                verdict, how = True, "byte-identical"
            else:
                verdict, how = tolerant_text_match(stdout, expected)
            if script.endswith("reproduce_reported_eic_results.py") and not stdout.rstrip().endswith("Data-level checks: PASS"):
                verdict, how = False, "missing 'Data-level checks: PASS'"
            if code != 0:
                verdict, how = False, f"exit code {code}: {stderr.strip()[-300:]}"
            all_ok &= verdict
            results.append({"script": script, "output": name, "sha256": sha256_file(out / name), "match": how, "pass": verdict})
        report["tiers"]["1"] = {"status": "PASS" if all_ok else "FAIL", "checks": results}

    write_json(out / "tier01_report.json", report)
    for tier, entry in report["tiers"].items():
        print(f"Tier {tier}: {entry['status']}")
    print(f"Report: {out / 'tier01_report.json'}")
    sys.exit(0 if all(e["status"] == "PASS" for e in report["tiers"].values()) else 1)


if __name__ == "__main__":
    main()
