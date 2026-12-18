"""Employee 6. Realize the surviving relationship as an architecture capability.

Reads employee 5. Runs the validity gate again on the surviving clauses.
The capability is a construct of this program. It is not a public-deposit
identifier and it is not loaded from a private runtime.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, write_json
from employees.e03_validity import check_clause, load_release_bundle


def run(prior: dict, root: Path) -> dict:
    require_prior(prior, 5)
    artifact = base_artifact(6, "realize_architecture_capability", "abstain", "e05.json")
    artifact.update(carry(prior))
    artifact["capability"] = None
    if prior.get("validity_status") != "support":
        artifact["reason"] = "No surviving relationship is available to realize."
        return artifact
    clauses = prior.get("supported_clauses") or []
    if not clauses:
        artifact["reason"] = "Validity reported support without any supported clause."
        return artifact
    bundle, error = load_release_bundle(root, prior.get("evidence_paths"))
    if bundle is None:
        artifact["reason"] = error
        return artifact
    trace = [check_clause(clause, bundle) for clause in clauses]
    if any(item["verdict"] != "support" for item in trace):
        artifact["reason"] = "Re-running the gate did not admit the clauses validity had supported."
        artifact["trace"] = trace
        return artifact
    artifact["status"] = "realized"
    artifact["reason"] = "The recount-agreement gate admitted the surviving clauses when run again."
    artifact["capability"] = {
        "id": "recount-agreement-gate",
        "declaration": (
            "Construct of this development program. Not an identifier in the public "
            "deposit. Not loaded from a private ontology or runtime."
        ),
        "behavior": (
            "Admit a recount claim only when the trial ledger, the JSON summary, "
            "the README count, and the archived recalculation agree. Refuse every "
            "other clause type unless its own recorded-evidence check passes."
        ),
        "trace": trace,
        "machine_selected": None,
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
