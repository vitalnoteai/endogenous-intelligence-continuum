"""Verify the upgrade bound and every annual probe observation offline."""

import argparse
import gzip
import json
import math
from pathlib import Path

from frontier import (BASE_RUNS, CAPACITY, CONDITIONS, DATA, FLOWS, HERE, INITIAL, PROBE_F,
                      PROBE_H, RETENTION, SPEC, certificate, quality, require, upper_rates)
from hydrology import MASS_TOL, TOL, TRACE_TOL, annual_energy, qualifies
from prepare import sha


def near(actual, expected, label, tolerance=TRACE_TOL):
    require(math.isfinite(actual) and abs(actual - expected) <= tolerance, "Inconsistent " + label)


def audit_trial(trial, q):
    stock, previous_reuse, backlog = INITIAL, 0, 0
    rows = trial["rows"]
    require(len(rows) == len(FLOWS) and trial["eligible"] is qualifies(rows, q), "Qualification mismatch")
    for row, flow, sample in zip(rows, FLOWS, q, strict=True):
        h, e, f = [row[key + "_service"] for key in ("human", "ecological", "flexible")]
        require(-TOL <= h <= 700 + TOL and -TOL <= e <= 90 + TOL and
                previous_reuse / 0.5 - TOL <= f <= 150 + backlog + TOL, "Demand bound")
        available = float(RETENTION) * stock + flow + trial["x"]
        raw_h, raw_f = h * 0.98 / 0.96, (f * 0.5 - previous_reuse) / 0.92
        full = 700 * 0.98 / 0.96 + 90 + ((150 + backlog) * 0.5 - previous_reuse) / 0.92
        raw = raw_h + e + raw_f
        near(raw, min(available, full), "fresh allocation")
        recovered = min(25, 0.12 * 0.5 * 0.98 * h * 0.92) if sample < 0.96 else 0
        expected = {
            "inflow": flow + trial["x"], "evaporation": 0.0105 * stock, "gross_fresh_draw": raw,
            "reservoir": min(CAPACITY, max(0, available - raw)), "spill": max(0, available - raw - CAPACITY),
            "human_deficit": 700 - h, "eco_deficit": 90 - e, "backlog": 150 + backlog - f,
            "flex_shortfall_this_year": 150 + backlog - f,
            "qualified_reuse": recovered, "reclaimed_used": previous_reuse, "quality_rejected_reuse": 0,
            "distribution_loss": raw_h * 0.04 + raw_f * 0.08,
            "energy_gwh": annual_energy(raw_h, raw_f, previous_reuse, recovered),
        }
        for key, value in expected.items():
            near(row[key], value, key)
        require(0 <= row["mass_residual"] <= MASS_TOL and row["quality_violation"] == 0, "Mass or quality gate")
        near(available, raw + row["reservoir"] + row["spill"], "water balance", MASS_TOL)
        stock, previous_reuse, backlog = row["reservoir"], recovered, row["backlog"]
    m = trial["metrics"]
    near(m["model_cost"], 8, "capital")
    near(m["ending_storage"], stock, "ending inventory")
    near(m["ending_backlog"], backlog, "ending backlog")
    for key in ("human_deficit", "eco_deficit", "evaporation", "spill", "distribution_loss", "gross_fresh_draw", "energy_gwh"):
        near(m[key], math.fsum(r[key] for r in rows), "aggregate " + key)
    for key, field in (("qualified_reuse_generated", "qualified_reuse"), ("reuse_delivered", "reclaimed_used"),
                       ("quality_violations", "quality_violation")):
        near(m[key], math.fsum(r[field] for r in rows), "aggregate " + key)
    require(m["annual_shortage_years"] == sum(r["human_deficit"] + r["eco_deficit"] > TOL for r in rows),
            "Shortage year count")


def metrics(trial):
    keys = ("model_cost", "annual_shortage_years", "human_deficit", "eco_deficit", "ending_backlog",
            "ending_storage", "qualified_reuse_generated", "reuse_delivered", "gross_fresh_draw",
            "distribution_loss", "evaporation", "spill", "energy_gwh", "quality_violations")
    return {**{key: trial["metrics"][key] for key in keys}, "terminal_reclaimed": trial["rows"][-1]["qualified_reuse"]}


def verify(receipt):
    names = ("protocol.json", "probe.py", "frontier.py")
    require(receipt["id"] == SPEC["id"] and receipt["files"] == {n: sha((HERE / n).read_bytes()) for n in names},
            "Probe or protocol hash differs")
    design = {k: v for k, v in DATA["design"].items() if k != "cost"}
    design.update(intensity_h=float(PROBE_H), intensity_f=float(PROBE_F))
    cases = []
    for i, (condition, record) in enumerate(zip(CONDITIONS, receipt["runs"], strict=True)):
        proof, states = certificate(i)
        q = quality(DATA, condition)
        require(record["condition"] == condition["id"] and record["design"] == design, "Intervention changed")
        require(record["quality_sha256"] == sha(json.dumps(q).encode()), "Quality schedule changed")
        require(record["affinity"].bit_count() == 1 and 0 < record["peak_process_bytes"] <= 2**31 and
                0 <= record["wall_seconds"] <= 60 and record["cpu_seconds"] >= 0, "Execution budget")
        n = proof["minimum_integer_blocks"]
        require(n == record["minimum_blocks"], "Native boundary differs from certificate")
        trials = {trial["x"]: trial for trial in record["trials"]}
        expected = [0, 2048]
        lo, hi = 0, 2048
        while hi - lo > 1:
            x = (lo + hi) // 2
            expected.append(x)
            if x >= n:
                hi = x
            else:
                lo = x
        require([t["x"] for t in record["trials"]] == expected, "Bracketing trials differ")
        for x, trial in trials.items():
            audit_trial(trial, q)
            require(trial["eligible"] is (x >= n), "Eligibility differs from certified threshold")
        for row, (storage, spill) in zip(trials[n]["rows"], states, strict=True):
            near(row["reservoir"], float(storage), "boundary storage")
            near(row["spill"], float(spill), "boundary spill")
        proof.update(original_zero_supply=metrics(BASE_RUNS[2 * i]["trials"][0]),
                     probe_zero_supply=metrics(trials[0]), probe_integer_boundary=metrics(trials[n]),
                     probe_predecessor_ending_stock=trials[n - 1]["metrics"]["ending_storage"])
        cases.append(proof)
    return {"id": SPEC["id"], "upper_rate_volume_per_cost": {k: float(v) for k, v in upper_rates().items()},
            "conditions": cases, "whole_system_accepted": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=HERE / "runs.json.gz")
    parser.add_argument("--write-summary", type=Path)
    args = parser.parse_args()
    summary = verify(json.loads(gzip.decompress(args.runs.read_bytes())))
    if args.write_summary:
        args.write_summary.write_bytes((json.dumps(summary, indent=2, allow_nan=False) + "\n").encode())
    else:
        require(summary == json.loads((HERE / "summary.json").read_bytes()), "Summary changed")
    print("Verified the incremental-capital bound, all timing controls and 3,900 annual native observations.")
