"""Employee 10. Record completion and the next unanswered question.

Reads employee 9. Stops the workflow when this pass produced no new candidate.
Completion means the pass finished and the innovation loop is runnable. It does
not mean every future discovery is done.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, write_json


def run(prior: dict, root: Path | None = None, pass_index: int = 1) -> dict:
    del root
    require_prior(prior, 9)
    new_candidate = prior.get("new_candidate")
    stop = new_candidate is None
    artifact = base_artifact(
        10,
        "record_completion",
        "complete" if stop else "continue",
        "e09.json",
    )
    artifact.update(carry(prior))
    artifact["pass_index"] = pass_index
    artifact["stop"] = stop
    artifact["new_candidate_produced"] = new_candidate is not None
    artifact["pass_validity"] = prior.get("validity_status")
    artifact["continuous_advancement_capacity"] = "present"
    artifact["capacity_meaning"] = (
        "Employee 9 can return a new candidate to employee 3. "
        "This record stops the run only when the pass produced no new candidate."
    )
    artifact["completion_meaning"] = (
        "The workflow finished this pass. Continuous advancement is the runnable "
        "loop from employee 9 to employee 3. Completion does not mean every future "
        "discovery is done."
    )
    artifact["next_unanswered_question"] = prior.get("next_unanswered_question")
    if stop:
        artifact["reason"] = "This pass produced no new candidate. The run stops."
    else:
        artifact["reason"] = "A new candidate was returned. Validity runs again."
        artifact["new_candidate"] = new_candidate
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--repo", default=None)
    parser.add_argument("--pass-index", type=int, default=1)
    args = parser.parse_args()
    from employees.common import read_json

    root = Path(args.repo) if args.repo else repo_root()
    write_json(Path(args.out), run(read_json(Path(args.prior)), root, args.pass_index))


if __name__ == "__main__":
    main()
