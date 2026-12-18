"""Employee 9. Advance the architecture's own capability.

Reads employee 8. Returns a new candidate only when validity abstained and a
strictly narrower set of supported clauses has not already been tested.
A supported pass adds no further foundation. The workflow sends a returned
candidate back to employee 3.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import (
    base_artifact,
    carry,
    clause_signature,
    repo_root,
    require_prior,
    write_json,
)


def run(prior: dict, root: Path | None = None) -> dict:
    del root
    require_prior(prior, 8)
    artifact = base_artifact(9, "advance_capability", "no_new_candidate", "e08.json")
    artifact.update(carry(prior))
    artifact["new_candidate"] = None
    artifact["new_claims_added"] = 0
    artifact["loop_target"] = None
    tested = list(prior.get("tested_signatures") or [])
    validity = prior.get("validity_status")
    supported = list(prior.get("supported_clauses") or [])
    if validity == "support":
        artifact["reason"] = (
            "The tested capability remains available to a later candidate. "
            "This pass does not mint a further foundation."
        )
        artifact["advancement"] = "capability_retained"
        return artifact
    if not supported:
        artifact["reason"] = "The refusal left no supported clause to try on its own."
        artifact["advancement"] = "no_supported_residual"
        return artifact
    signature = clause_signature(supported)
    if signature in tested:
        artifact["reason"] = "The supported residual was already tested."
        artifact["advancement"] = "residual_already_tested"
        return artifact
    original = prior.get("clause_results") or []
    if len(supported) >= len(original) and original:
        artifact["reason"] = "The residual is not narrower than the candidate just tested."
        artifact["advancement"] = "residual_not_narrower"
        return artifact
    artifact["status"] = "advanced"
    artifact["reason"] = (
        "The refusal leaves a narrower candidate made only of clauses that were "
        "supported. No new empirical claim is added."
    )
    artifact["advancement"] = "narrowed_to_supported_clauses"
    artifact["loop_target"] = "employee_3"
    artifact["new_claims_added"] = 0
    artifact["new_candidate"] = {
        "id": "narrowed-" + signature[:12],
        "role": "candidate foundation returned by the innovation loop",
        "not_a_result": True,
        "evidence_paths": prior.get("evidence_paths"),
        "clauses": supported,
        "dropped_clause_ids": [
            item.get("id") for item in original if item.get("verdict") != "support"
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
