"""Verify the sealed comparison, test installation, predict, or score an escrowed prediction file."""
import argparse
from collections import defaultdict
import csv
import io
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory

from inputs import HERE, P, external_data, fingerprint, generate, need, sha, source_members

SEAL_FILES = ["inputs.py", "protocol.json", "worker.py", "evaluate.py"]


def verify_files():
    seal = json.loads((HERE / "seal.json").read_bytes())
    need(set(seal["files"]) == set(SEAL_FILES), "seal coverage differs")
    for name in SEAL_FILES:
        need(seal["files"][name] == sha((HERE / name).read_bytes()), f"frozen component changed: {name}")
    return seal


def run_arms(members, rows):
    env = dict(os.environ)
    env.update({k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS")})
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    results = {}
    with TemporaryDirectory(prefix="eic-d06-contract-") as tmp:
        base = Path(tmp)
        projected = base / "ingredients.json"
        projected.write_text(json.dumps({"rows": rows}, allow_nan=False), encoding="utf-8")
        for arm in ("native", "lightgbm"):
            stage = base / arm
            for name, blob in members.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(blob)
            cp = subprocess.run([sys.executable, "-B", str(HERE / "worker.py"), arm, str(stage), str(projected)],
                                cwd=stage, capture_output=True, env=env, timeout=P["worker_timeout_seconds"])
            if cp.returncode:
                raise RuntimeError(f"{arm} did not complete: " + cp.stderr.decode(errors="replace")[-1100:])
            result = json.loads(cp.stdout)
            need(result["arm"] == arm and len(result["predictions_mpa"]) == len(rows), "bad arm output")
            results[arm] = result
    need(results["native"]["affinity_mask"] == results["lightgbm"]["affinity_mask"], "CPU mismatch")
    return results


def score(data, raw, predictions):
    from scipy.stats import t

    labels = {int(r["No"]): float(r["Compressive Strength (28-day)(Mpa)"])
              for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))}
    ids = [row["id"] for row in data["rows"]]
    need(ids == predictions["ids"], "prediction identity or order mismatch")
    by_group = defaultdict(list)
    arm_reports = {}
    absolute = {}
    for name in ("native", "lightgbm"):
        a = predictions["arms"][name]
        values = a["predictions_mpa"]
        need(a["arm"] == name and len(values) == len(ids) and all(type(v) in (int, float)
             and math.isfinite(v) for v in values), "incomplete or nonfinite prediction")
        residual = [v - labels[i] for v, i in zip(values, ids, strict=True)]
        absolute[name] = [abs(e) for e in residual]
        accepted = [v >= 35 for v in values]
        meets = [labels[i] >= 35 for i in ids]
        missed = sum(ok and not choose for ok, choose in zip(meets, accepted))
        unsafe = sum(choose and not ok for choose, ok in zip(accepted, meets))
        shortfalls = [max(0.0, 35 - labels[i]) if choose else 0.0 for i, choose in zip(ids, accepted)]
        arm_reports[name] = {"recipe_rows": len(ids), "row_mae_mpa": statistics.mean(absolute[name]),
                             "signed_overprediction_mpa": statistics.mean(residual),
                             "mae_by_distance_from_target_mpa": {
                                 label: (statistics.mean(vals) if vals else None) for label, vals in (
                                     ("within_3.5_mpa", [e for i,e in zip(ids,absolute[name]) if abs(labels[i]-35)<=3.5]),
                                     ("beyond_3.5_mpa", [e for i,e in zip(ids,absolute[name]) if abs(labels[i]-35)>3.5]))},
                             "threshold_35_mpa": {"accepted": sum(accepted), "actually_meeting": sum(meets),
                                 "false_accepts": unsafe, "false_rejections": missed,
                                 "aggregate_strength_shortfall_per_offered_recipe_mpa": statistics.mean(shortfalls),
                                 "maximum_accepted_strength_shortfall_mpa": max(shortfalls)},
                             "computational_work": {k: a[k] for k in ("fits", "model_wall_s", "model_cpu_s",
                                 "peak_job_process_memory_bytes", "training_rows", "validation_rows")}}
    for row, le, ri in zip(data["rows"], absolute["native"], absolute["lightgbm"], strict=True):
        by_group[row["group"]].append(ri - le)
    means = [statistics.mean(deltas) for deltas in by_group.values()]
    center = statistics.mean(means)
    half = float(t.ppf(.975, len(means)-1)) * statistics.stdev(means) / math.sqrt(len(means))
    n, r = (arm_reports[key]["threshold_35_mpa"] for key in ("native", "lightgbm"))
    return {"primary_group_mae_advantage_mpa": center, "paired_95_mpa": [center-half, center+half],
            "primary_numeric_margin_exceeded": center-half > P["margin_mpa"],
            "observed_safeguards": {k: n[k] <= r[k] for k in ("false_accepts", "false_rejections",
                 "aggregate_strength_shortfall_per_offered_recipe_mpa", "maximum_accepted_strength_shortfall_mpa")},
            "arm_metrics": arm_reports, "groups": len(means),
            "unmeasured": ["electricity, joules", "embodied and operating emissions, kg CO2e",
                           "lifecycle and failed-batch costs, currency", "plant service, recovery and resilience"],
            "whole_system_acceptance": False}


def write_new(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["verify", "smoke", "predict", "score"])
    ap.add_argument("native_source", type=Path)
    ap.add_argument("--external-zip", type=Path)
    ap.add_argument("--output", type=Path)
    ap.add_argument("--predictions", type=Path)
    ap.add_argument("--predictions-sha256", help="Digest held by an independent custodian before scoring")
    args = ap.parse_args()
    seal = verify_files()
    members = source_members(args.native_source)
    if args.action == "smoke":
        # One explicitly invented ingredient vector, independent of the evaluation file.
        fake = [{"id": -1, "group": -1, "x": ["322.123456", "37", "41", "171", "9", "931", "774"]}]
        result = run_arms(members, fake)
        print(json.dumps({"smoke": "synthetic installation fixture", "completed_arms": sorted(result),
                          "finite_outputs": all(math.isfinite(v["predictions_mpa"][0]) for v in result.values()),
                          "evaluation_file_opened": False, "external_predictions_generated": 0}))
        return
    raw = external_data(args.external_zip)
    data = generate(members, raw)
    workload = fingerprint(data)
    need(workload == seal["workload_sha256"], "eligible cases differ from sealed manifest")
    if args.action == "verify":
        print(json.dumps({"status": "verified", "heldout_rows": len(data["rows"]), "groups": len(data["groups"]),
                          "excluded_ids": data["excluded_ids"], "workload_sha256": workload,
                          "external_outcomes_scored": 0, "models_run": 0}))
        return
    need(args.output and not args.output.exists(), "specify a fresh output path")
    if args.action == "predict":
        write_new(args.output, {"protocol_sha256": seal["files"]["protocol.json"], "workload_sha256": workload,
            "platform": platform.platform(), "ids": [r["id"] for r in data["rows"]],
            "arms": run_arms(members, data["rows"])})
        return
    need(args.predictions and args.predictions_sha256, "an escrowed prediction file and its digest are required")
    payload = args.predictions.read_bytes()
    need(sha(payload) == args.predictions_sha256, "escrowed predictions differ")
    predictions = json.loads(payload)
    need(predictions["protocol_sha256"] == seal["files"]["protocol.json"] and
         predictions["workload_sha256"] == workload, "predictions refer to another freeze")
    write_new(args.output, {"predictions_sha256": sha(payload), **score(data, raw, predictions)})


if __name__ == "__main__":
    main()
