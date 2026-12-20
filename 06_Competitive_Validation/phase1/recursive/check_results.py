"""Reconcile the raw OCRIR search selections and paired scores without the owner ZIP."""

from hashlib import sha256
from itertools import product
import json
from math import isclose
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent


def check():
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    result = json.loads((HERE / "results.json").read_bytes())
    seal = json.loads((HERE / "seal.json").read_bytes())
    for name, expected in seal["sha256"].items():
        if sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Seal mismatch: {name}")
    grid = result["reference_grid"]
    coords = list(product(*protocol["grid"].values()))
    if [tuple(r["coordinates"]) for r in grid["rows"]] != coords:
        raise ValueError("Grid search coverage or order changed")
    scores = [
        min(r["train"]["score"], r["gate"]["score"]) if r["train"]["valid"] and r["gate"]["valid"] else -float("inf")
        for r in grid["rows"]
    ]
    winner = tuple(grid["selected_config"][k] for k in protocol["grid"])
    if max(scores) != grid["selection_score"] or winner != coords[scores.index(max(scores))]:
        raise ValueError("Exhaustive reference winner disagrees with the logged selection data")
    cases = list(product(protocol["evaluation"]["seeds"], protocol["evaluation"]["scenarios"]))
    lineages = result["incumbent_lineages"]
    if [r["seed"] for r in lineages] != protocol["incumbent_search_seeds"]:
        raise ValueError("Incumbent lineage coverage changed")
    for rows in [grid["additional_holdout"], *[r["additional_holdout"] for r in lineages]]:
        if [(r["seed"], r["scenario"]) for r in rows] != cases:
            raise ValueError("Incomplete or misaligned held-out cases")
    diffs = [obs["score"] - baseline["score"] for r in lineages
             for obs, baseline in zip(r["additional_holdout"], grid["additional_holdout"])]
    if not isclose(mean(diffs), result["summary"]["incumbent_minus_grid_mean_native_score"], abs_tol=1e-12):
        raise ValueError("Primary contrast disagrees with the recorded case scores")
    return {
        "mean_paired_native_score_difference": mean(diffs),
        "incumbent_proposals": sum(len(r["proposals"]) for r in lineages),
        "negative_crosslink_proposals": sum(p["design"]["crosslink_m3_d"] < 0 for r in lineages for p in r["proposals"]),
        "negative_crosslink_selected": [
            {"seed": r["seed"], "crosslink_m3_d": r["selected"]["winner"]["crosslink_m3_d"]}
            for r in lineages if r["selected"]["winner"] and r["selected"]["winner"]["crosslink_m3_d"] < 0
        ],
        "incumbent_mean_annual_cost_usd": mean(
            obs["simulation_outputs"]["lifecycle_annual_cost_usd"] for r in lineages for obs in r["additional_holdout"]),
        "grid_mean_annual_cost_usd": mean(
            obs["simulation_outputs"]["lifecycle_annual_cost_usd"] for obs in grid["additional_holdout"]),
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
