"""Employee 5. Determine how the surviving relationship can exist and operate.

Reads employee 4. Names the state and the operations. Selects no machine.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, write_json


def run(prior: dict, root: Path | None = None) -> dict:
    del root
    require_prior(prior, 4)
    artifact = base_artifact(5, "determine_existence_and_operation", "abstain", "e04.json")
    artifact.update(carry(prior))
    artifact["machine_selected"] = None
    artifact["operation"] = None
    if prior.get("validity_status") != "support":
        artifact["reason"] = (
            "No surviving relationship is available, so no mode of existence is stated."
        )
        return artifact
    interval_ready = prior.get("mathematics_status") == "developed"
    operations = [
        "Store a ledger of records, each carrying a hidden mark, a correct mark, and a promoted mark.",
        "Count a named population.",
        "Admit a recount claim only when the ledger, the summary, the README, and the archived recalculation agree.",
        "Abstain when any of those sources is missing or they disagree.",
    ]
    if interval_ready:
        operations.append(
            "Attach the archived Wilson interval to a count. An interval whose upper end is above zero does not establish a zero rate."
        )
    else:
        operations.append(
            "The interval operation is not established on this pass because the mathematics did not agree with the archive."
        )
    artifact["status"] = "described"
    artifact["reason"] = (
        "The relationship exists as a ledger plus comparisons. No processor, instruction set, or runtime is selected."
    )
    artifact["operation"] = {
        "state": "The archived trial ledger and the public text that restates its counts.",
        "operations": operations,
        "carrier": (
            "Any medium that can store the ledger and apply these comparisons. "
            "The CPython process running this program is the public reproduction stack, "
            "not a selected architecture for the invention."
        ),
        "machine_selected": None,
        "interval_operation_established": interval_ready,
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
