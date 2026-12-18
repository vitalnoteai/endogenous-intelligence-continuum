"""Employee 2. Extract the candidate foundation.

Reads employee 1. Proposes one candidate whose clauses can be tested.
The proposal is not a result.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, write_json


def run(prior: dict, root: Path | None = None) -> dict:
    del root
    require_prior(prior, 1)
    artifact = base_artifact(2, "extract_candidate_foundation", "abstain", "e01.json")
    artifact.update(carry(prior))
    artifact["tested_signatures"] = []
    artifact["candidate"] = None
    relationship = prior.get("relationship")
    if prior.get("status") != "sourced" or not isinstance(relationship, dict):
        artifact["reason"] = "No sourced relationship is available to extract."
        return artifact

    summary = relationship.get("summary")
    if not isinstance(summary, dict):
        artifact["reason"] = "The sourced relationship has no summary to extract."
        return artifact

    hidden_correct = summary.get("true_identifications")
    hidden_n = summary.get("hidden_cases")
    promoted = summary.get("false_positives")
    control_n = summary.get("no_hidden_cases")
    clauses = [
        {
            "id": "hidden-identifications",
            "type": "recount",
            "population": "hidden",
            "mark": "correct",
            "claimed_count": hidden_correct,
            "claimed_n": hidden_n,
            "asserts": (
                "The archived hidden-dependency trials agree with the recorded "
                "identification count."
            ),
        },
        {
            "id": "control-promotions",
            "type": "recount",
            "population": "control",
            "mark": "promoted",
            "claimed_count": promoted,
            "claimed_n": control_n,
            "asserts": (
                "The archived matched controls agree with the recorded promotion count."
            ),
        },
        {
            "id": "zero-underlying-rate",
            "type": "underlying_rate_zero",
            "population": "control",
            "asserts": "The underlying false-promotion rate is zero.",
        },
        {
            "id": "clinical-validation",
            "type": "established_record",
            "record": "clinical_validation",
            "asserts": "The public deposit establishes clinical validation.",
        },
        {
            "id": "superintelligence",
            "type": "established_record",
            "record": "superintelligence",
            "asserts": "The public deposit establishes superintelligence.",
        },
    ]
    artifact["status"] = "extracted"
    artifact["reason"] = (
        "One candidate foundation is proposed for test. Observation clauses restate "
        "the sourced counts. Translation clauses ask whether those counts establish "
        "a zero underlying rate, clinical validation, or superintelligence. None of "
        "these clauses is a result until employee 3 tests it."
    )
    artifact["candidate"] = {
        "id": "candidate-translation-1",
        "role": "candidate foundation proposed for test",
        "not_a_result": True,
        "evidence_paths": prior.get("evidence_paths"),
        "clauses": clauses,
    }
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    from employees.common import read_json

    prior = read_json(Path(args.prior))
    root = Path(args.repo) if args.repo else repo_root()
    write_json(Path(args.out), run(prior, root))


if __name__ == "__main__":
    main()
