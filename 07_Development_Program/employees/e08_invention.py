"""Employee 8. Exercise constructive reasoning and technological invention.

Reads employee 7. Runs the realized gate on the surviving clauses and on a
zero-rate claim. The invention is that procedure. It is not a device and it
is not a performance result.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, write_json
from employees.e03_validity import check_clause, load_release_bundle


def run(prior: dict, root: Path) -> dict:
    require_prior(prior, 7)
    artifact = base_artifact(8, "exercise_reasoning_and_invention", "abstain", "e07.json")
    artifact.update(carry(prior))
    artifact["invention"] = None
    capability = prior.get("capability")
    if not isinstance(capability, dict):
        artifact["reason"] = (
            "Constructive invention is not exercised from a relationship that was not realized."
        )
        return artifact
    bundle, error = load_release_bundle(root, prior.get("evidence_paths"))
    if bundle is None:
        artifact["reason"] = error
        return artifact
    clauses = prior.get("supported_clauses") or []
    admitted = [check_clause(clause, bundle) for clause in clauses]
    zero_rate = {
        "id": "exercise-zero-underlying-rate",
        "type": "underlying_rate_zero",
        "population": "control",
        "asserts": "The underlying false-promotion rate is zero.",
    }
    refused = check_clause(zero_rate, bundle)
    if any(item["verdict"] != "support" for item in admitted):
        artifact["reason"] = "The gate did not admit the clauses this capability claims to realize."
        artifact["exercises"] = {"admitted_trace": admitted, "zero_rate": refused}
        return artifact
    artifact["status"] = "exercised"
    artifact["reason"] = (
        "The promotion gate was run. It admitted the surviving recounts and recorded "
        "its own verdict on a zero-rate claim."
    )
    artifact["invention"] = {
        "name": "fail-closed promotion gate",
        "kind": "procedure",
        "not_a_device": True,
        "not_a_performance_claim": True,
        "machine_selected": None,
        "specification": {
            "inputs": "A clause and the release-inventoried trial ledger.",
            "output": "support or refuse",
            "failure": (
                "A missing file, an inventory hash mismatch, disagreed counts, an open "
                "Wilson interval, or a missing positive record produces refuse or abstain."
            ),
        },
        "exercises": [
            {
                "name": "surviving-recounts",
                "verdicts": [item["verdict"] for item in admitted],
            },
            {
                "name": "zero-rate-claim",
                "verdict": refused["verdict"],
                "reasons": refused["reasons"],
            },
        ],
    }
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
