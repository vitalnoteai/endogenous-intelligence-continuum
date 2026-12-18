"""Employee 7. Exercise scientific understanding and discovery.

Reads employee 6. Restates what the capability admits and what it refuses.
Names a recorded row the candidate did not name. Does not explain that row.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, write_json
from employees.e03_validity import load_release_bundle


def _rows(trials: list) -> list:
    found = []
    for index, row in enumerate(trials):
        if not isinstance(row, dict) or row.get("hidden") is not True or row.get("correct") is not False:
            continue
        receipt = row.get("receipt") if isinstance(row.get("receipt"), dict) else {}
        found.append(
            {
                "index": index,
                "seed": row.get("seed"),
                "hidden": True,
                "correct": False,
                "promoted": row.get("promoted"),
                "ground_truth_pair": row.get("ground_truth_pair"),
                "receipt_promoted": receipt.get("promoted"),
                "receipt_method": receipt.get("method"),
            }
        )
    return found


def run(prior: dict, root: Path) -> dict:
    require_prior(prior, 6)
    artifact = base_artifact(7, "exercise_understanding_and_discovery", "abstain", "e06.json")
    artifact.update(carry(prior))
    artifact["understanding"] = None
    artifact["discovery"] = None
    refused = [item.get("id") for item in (prior.get("clause_results") or []) if item.get("verdict") != "support"]
    if prior.get("status") != "realized":
        artifact["status"] = "exercised"
        artifact["reason"] = "This pass understands a refusal. No capability was realized to investigate."
        artifact["understanding"] = {
            "admitted": [],
            "refused": refused,
            "reading": "The candidate did not survive, so nothing further is inferred from it.",
        }
        artifact["next_unanswered_question"] = (
            "Which claim, if any, can the public structural-identification record support "
            "without adding a zero rate, a clinical result, or superintelligence?"
        )
        return artifact

    bundle, error = load_release_bundle(root, prior.get("evidence_paths"))
    if bundle is None:
        artifact["reason"] = error
        return artifact
    rows = _rows(bundle["trials"])
    summary_misses = bundle["summary"].get("missed_or_rejected")
    agrees = summary_misses == len(rows)
    wilson = prior.get("wilson") or {}
    interval = wilson.get("false_promotion_percent")
    interval_text = (
        f"{interval[0]} to {interval[1]} percent"
        if isinstance(interval, list) and len(interval) == 2
        else "not confirmed on this pass"
    )
    named = ", ".join(
        f"seed {row['seed']} hidden" for row in rows
    ) or "no hidden row marked correct false"
    question = (
        f"The admitted recount names a count, not a row. The ledger row or rows marked "
        f"hidden and not correct are: {named}. This pass does not explain them. "
        f"The count of those rows agrees with summary.missed_or_rejected: {agrees}. "
        f"The underlying false-promotion rate remains unidentified; the Wilson interval "
        f"carried from the archive is {interval_text}. Clinical validation and "
        f"superintelligence remain unestablished by the evidence this pass read."
    )
    artifact["status"] = "exercised"
    artifact["reason"] = "The capability's boundary was restated and one unnamed recorded row was listed."
    artifact["understanding"] = {
        "admitted": [clause.get("id") for clause in (prior.get("supported_clauses") or [])],
        "refused_on_the_candidate_that_produced_them": refused,
        "reading": (
            "Agreement of the four public count sources admits only that agreement. "
            "It does not admit a zero underlying rate, clinical validation, or superintelligence."
        ),
    }
    artifact["discovery"] = {
        "kind": "recorded_row_not_named_by_the_candidate",
        "explanation": None,
        "rows": rows,
        "count_agrees_with_summary": agrees,
        "summary_missed_or_rejected": summary_misses,
    }
    artifact["next_unanswered_question"] = question
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    from employees.common import read_json

    root = Path(args.repo) if args.repo else repo_root()
    write_json(Path(args.out), run(read_json(Path(args.prior)), root))


if __name__ == "__main__":
    main()
