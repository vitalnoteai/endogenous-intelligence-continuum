"""Reconstruct the exact supply bound and audit all runs, with only the standard library."""

import argparse
from fractions import Fraction as F
import gzip
import json
import math
from pathlib import Path

from hydrology import (CAPACITY, CAPITAL, INITIAL, MASS_TOL, RETENTION, TOL, TRACE_TOL,
                       annual_energy, certify, full_service_draws, qualifies, reference_accounts)
from prepare import HERE, SPEC, quality, require, sha


SEALED = {
    "protocol.json": "64b07d1865cd71e76a0f1af10ebd3f6a9d679c3de88a23cfc5b505a0005c362d",
    "prepare.py": "5a0ccfdb6191c2cc6617260c90333c1f8d79aa5493f1b70a0c75ebacdde03f39",
    "inputs.json": "a8a15c82607a6bdb45cf49f54e7089e5844491748a3bd0f5ffeaff8cc35a9246",
}


def close(actual, expected, label, tolerance=TRACE_TOL):
    require(math.isfinite(actual) and abs(actual - expected) <= tolerance, f"{label} differs: {actual} vs {expected}")


def audit_trial(trial, inflows, q):
    rows, metrics = trial["rows"], trial["metrics"]
    require(len(rows) == 100, "A native annual observation is missing")
    storage, reuse, backlog = INITIAL, 0, 0
    for row, flow, draw in zip(rows, inflows, q, strict=True):
        h, e, f = (row[key + "_service"] for key in ("human", "ecological", "flexible"))
        require(-TOL <= h <= 700 + TOL and -TOL <= e <= 90 + TOL and reuse - TOL <= f <= 150 + backlog + TOL,
                "Service exceeds available obligations or prior credit")
        available = float(RETENTION) * storage + flow + trial["addition"]
        h_raw, f_raw = h / 0.96, (f - reuse) / 0.92
        fresh = h_raw + e + f_raw
        close(fresh, min(available, 700 / 0.96 + 90 + (150 + backlog - reuse) / 0.92), "Fresh allocation")
        next_reuse = min(25, 0.12 * 0.5 * h * 0.92) if draw < 0.96 else 0
        expected = {
            "inflow": flow + trial["addition"], "evaporation": storage * 0.0105,
            "human_deficit": 700 - h, "eco_deficit": 90 - e, "backlog": 150 + backlog - f,
            "flex_shortfall_this_year": 150 + backlog - f, "gross_fresh_draw": fresh,
            "distribution_loss": 0.04 * h_raw + 0.08 * f_raw, "qualified_reuse": next_reuse,
            "reclaimed_used": reuse, "energy_gwh": annual_energy(h_raw, f_raw, reuse, next_reuse),
            "reservoir": min(CAPACITY, max(0, available - fresh)), "spill": max(0, available - fresh - CAPACITY),
        }
        for key, value in expected.items():
            close(row[key], value, key)
        require(row["quality_violation"] == 0 and 0 <= row["mass_residual"] <= MASS_TOL, "Native quality or mass gate")
        close(available, fresh + row["reservoir"] + row["spill"], "Annual conservation", MASS_TOL)
        storage, reuse, backlog = row["reservoir"], row["qualified_reuse"], row["backlog"]
    for key in ("human_deficit", "eco_deficit", "gross_fresh_draw", "distribution_loss", "energy_gwh", "evaporation", "spill"):
        close(metrics[key], math.fsum(row[key] for row in rows), "Aggregate " + key)
    close(metrics["ending_storage"], storage, "Terminal inventory")
    close(metrics["ending_backlog"], backlog, "Terminal backlog")
    close(metrics["model_cost"], CAPITAL, "Capital")
    require(metrics["annual_shortage_years"] == sum(r["human_deficit"] + r["eco_deficit"] > TOL for r in rows),
            "Reported shortage count differs")
    require(trial["eligible"] is qualifies(rows, q), "Native eligibility differs from observations")


def audit_reference(ref, flows, q):
    proof = certify(flows, q)
    require(ref["certificate"] == proof, "Exact certificate or physical witness differs")
    require(ref["physical_totals"] == reference_accounts(q, proof), "Full-service reference totals differ")
    draws = full_service_draws(q)
    # Re-derive the active cut directly as a discounted sum, independently of the forward recurrence.
    if proof["limiting_interval"]:
        first, last = [year - 1871 for year in proof["limiting_interval"]]
        powers = [RETENTION ** (last - k) for k in range(first, last + 1)]
        witness = sum(weight * (draws[k] - flows[k]) for k, weight in enumerate(powers, first))
        witness += (INITIAL if last == 99 else 0) - (INITIAL if first == 0 else CAPACITY) * RETENTION ** len(powers)
        require(witness / sum(powers) == F(proof["continuous_optimum_fraction"]), "Active interval cut differs")
    zero, lp = ref["zero"], ref["continuous"]
    require(zero["status"] == (2 if proof["zero_addition_failure"] else 0), "Zero-addition LP status mismatch")
    require(lp["status"] == 0 and len(lp["primal"]) == 201, "Missing 100-year optimal LP solution")
    x, *rest = lp["primal"]
    tol = SPEC["criteria"]["lp_objective_and_primal_tolerance_volume"]
    close(x, lp["objective"], "Primal objective", tol)
    close(x, proof["continuous_optimum"], "Optimal value vs exact certificate", tol)
    previous = INITIAL
    residuals = []
    for s, spill, flow, demand in zip(rest[:100], rest[100:], flows, draws, strict=True):
        require(-tol <= s <= CAPACITY + tol and spill >= -tol, "LP primal bound")
        residuals.append(abs(float(RETENTION) * previous + flow + x - float(demand) - spill - s))
        previous = s
    require(previous >= INITIAL - tol and max(residuals) <= tol, "LP terminal or equality error")
    return proof, max(residuals)


def verify(receipt):
    data = json.loads((HERE / "inputs.json").read_bytes())
    for file, expected in SEALED.items():
        require(sha((HERE / file).read_bytes()) == expected, "Preregistered file changed: " + file)
    expected_sources = set(SEALED) | {"hydrology.py", "study.py"}
    require(receipt["files_sha256"] == {name: sha((HERE / name).read_bytes()) for name in expected_sources}, "Worker source changed")
    require(receipt["environment"] == SPEC["environment"] and receipt["id"] == SPEC["id"], "Protocol or build differs")
    runs = receipt["runs"]
    require(len(runs) == 6 and len({entry["affinity"] for entry in runs}) == 1, "Expected six matched runs")
    results = []
    for i, condition in enumerate(SPEC["conditions"]):
        q = quality(data, condition)
        native, ref = runs[2 * i:2 * i + 2]
        for record, expected in ((native, "native"), (ref, "reference")):
            require((record["arm"], record["condition"]) == (expected, condition["id"]), "Run order differs")
            require(record["applied_quality_sha256"] == sha(json.dumps(q).encode()), "Applied quality stream differs")
            require(record["affinity"].bit_count() == 1 and 0 < record["peak_process_bytes"] <= 2**31 and
                    0 <= record["wall_seconds"] <= 60 and record["cpu_seconds"] >= 0, "Budget exceeded")
        proof, residual = audit_reference(ref, data["inflow"], q)
        trials = {t["addition"]: t for t in native["trials"]}
        require(len(trials) == len(native["trials"]), "Repeated supply trial")
        for trial in trials.values():
            audit_trial(trial, data["inflow"], q)
        n = native["integer_minimum"]
        require(trials[n]["eligible"] and (n == 0 or not trials[n - 1]["eligible"]), "Missing native boundary")
        require(all(t["eligible"] == (x >= n) for x, t in trials.items()), "Non-monotone observed service gate")
        require(n >= proof["integer_optimum"], "Apparent violation of a proved lower bound")
        if n == proof["integer_optimum"]:
            for row, (stock, waste) in zip(trials[n]["rows"], proof["reference_storage_spill"], strict=True):
                close(row["reservoir"], stock, "Matched storage")
                close(row["spill"], waste, "Matched spill")
            for key, value in ref["physical_totals"].items():
                close(trials[n]["metrics"][key], value, "Economic or physical mismatch: " + key)
        zero = trials[0]["metrics"]
        results.append({
            "condition": condition["id"], "zero_addition_eligible": trials[0]["eligible"],
            "zero_lp_status": ref["zero"]["status"], "zero_shortage_years_human_or_ecological": zero["annual_shortage_years"],
            "zero_human_deficit": zero["human_deficit"], "zero_ecological_deficit": zero["eco_deficit"],
            "zero_ending_backlog": zero["ending_backlog"], "zero_ending_storage": zero["ending_storage"],
            "zero_annual_service_or_terminal_failure": proof["zero_addition_failure"],
            "minimum_continuous_addition": proof["continuous_optimum"], "highs_value": ref["continuous"]["objective"],
            "maximum_lp_balance_residual": residual, "binding_years": proof["limiting_interval"],
            "required_blocks_reference": proof["integer_optimum"], "required_blocks_native": n,
            "native_excess_blocks": n - proof["integer_optimum"], "predecessor_failure": proof["predecessor_failure"],
            "native_trials": len(trials), "minimum_integer_annual_supplement_m3": n * 100_000_000,
            "terminal_reclaimed": proof["reference_terminal_reclaimed"], "certified_boundary_accounts": ref["physical_totals"],
            "bounded_result": "tie" if n == proof["integer_optimum"] else "native_deficiency",
        })
    return {"id": SPEC["id"], "cases": results, "whole_system_accepted": False}


def audit_correction(receipt):
    raw = (HERE / "first_accounting_pass.json.gz").read_bytes()
    require(sha(raw) == "61915a7c1df251536b8fac1178565975944fc5cfee739eb05a0d800c7925858b", "First attempt changed")
    old_runs = json.loads(gzip.decompress(raw))["runs"]
    for old, new in zip(old_runs, receipt["runs"], strict=True):
        if new["arm"] == "native":
            require(old["trials"] == new["trials"], "Native observations changed across accounting correction")
        else:
            for key in ("certificate", "continuous", "zero"):
                require(old[key] == new[key], "Optimization changed across accounting correction")
            first = old["physical_totals"]
            first["energy_gwh"] += 1.8 * first["qualified_reuse_generated"]
            for key, value in first.items():
                close(new["physical_totals"][key], value, "Unexpected secondary accounting change")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=HERE / "runs.json.gz")
    parser.add_argument("--write-summary", type=Path)
    args = parser.parse_args()
    receipt = json.loads(gzip.decompress(args.runs.read_bytes()))
    output = verify(receipt)
    audit_correction(receipt)
    if args.write_summary:
        args.write_summary.write_bytes((json.dumps(output, indent=2, allow_nan=False) + "\n").encode())
    else:
        require(output == json.loads((HERE / "summary.json").read_bytes()), "Summary differs")
    print("Verified three exact supply bounds, native decisions and all recorded annual balances.")
