"""Run the architecture development program.

Employees 1 through 10 run in that order. When employee 9 returns a new
candidate, employee 10 records continuation and employee 3 tests that
candidate. The run stops when employee 10 records that the pass produced no
new candidate.

This program is not a new scientific result and it is not a claim of
superintelligence.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from employees.common import repo_root, write_json
from employees.e01_source import run as source_relationship
from employees.e02_extract import run as extract_foundation
from employees.e03_validity import run as test_validity
from employees.e04_mathematics import run as develop_mathematics
from employees.e05_operation import run as determine_operation
from employees.e06_realize import run as realize_capability
from employees.e07_understanding import run as exercise_understanding
from employees.e08_invention import run as exercise_invention
from employees.e09_advance import run as advance_capability
from employees.e10_completion import run as record_completion

SAFETY_CAP = 8


def run_program(root: Path, out: Path, paths: dict | None = None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    first = source_relationship(root, paths)
    write_json(out / "e01.json", first)
    second = extract_foundation(first, root)
    write_json(out / "e02.json", second)
    carrier = second
    passes = []
    for index in range(1, SAFETY_CAP + 1):
        pass_dir = out / f"pass-{index:02d}"
        third = test_validity(carrier, root)
        write_json(pass_dir / "e03.json", third)
        fourth = develop_mathematics(third, root)
        write_json(pass_dir / "e04.json", fourth)
        fifth = determine_operation(fourth, root)
        write_json(pass_dir / "e05.json", fifth)
        sixth = realize_capability(fifth, root)
        write_json(pass_dir / "e06.json", sixth)
        seventh = exercise_understanding(sixth, root)
        write_json(pass_dir / "e07.json", seventh)
        eighth = exercise_invention(seventh, root)
        write_json(pass_dir / "e08.json", eighth)
        exercises = (eighth.get("invention") or {}).get("exercises") or []
        zero_rate = next(
            (item.get("verdict") for item in exercises if item.get("name") == "zero-rate-claim"),
            None,
        )
        ninth = advance_capability(eighth, root)
        ninth["artifact_name"] = f"pass-{index:02d}/e09.json"
        write_json(pass_dir / "e09.json", ninth)
        tenth = record_completion(ninth, root, index)
        write_json(pass_dir / "e10.json", tenth)
        passes.append(
            {
                "pass": index,
                "validity": third.get("status"),
                "refused": third.get("refused_ids"),
                "supported": [clause.get("id") for clause in third.get("supported_clauses") or []],
                "mathematics": fourth.get("status"),
                "operation": fifth.get("status"),
                "capability": sixth.get("status"),
                "understanding": seventh.get("status"),
                "invention": eighth.get("status"),
                "zero_rate_exercise": zero_rate,
                "advancement": ninth.get("status"),
                "completion": tenth.get("status"),
                "new_candidate": ninth.get("new_candidate", {}).get("id")
                if isinstance(ninth.get("new_candidate"), dict)
                else None,
            }
        )
        if tenth.get("stop") is True and tenth.get("status") == "complete":
            break
        if not isinstance(ninth.get("new_candidate"), dict):
            raise RuntimeError("Employee 10 continued without a new candidate.")
        carrier = ninth
    else:
        raise RuntimeError("The innovation loop exceeded its safety cap before employee 10 stopped it.")

    final = tenth
    transcript = {
        "program": "architecture-development-program",
        "scientific_result": False,
        "claim_of_superintelligence": False,
        "program_statement": final.get("program_statement"),
        "passes": passes,
        "final_validity": final.get("pass_validity"),
        "final_completion": final.get("status"),
        "new_candidate_at_stop": False,
        "continuous_advancement_capacity": final.get("continuous_advancement_capacity"),
        "next_unanswered_question": final.get("next_unanswered_question"),
        "artifact_directory": str(out),
    }
    write_json(out / "transcript.json", transcript)
    return transcript


def render(transcript: dict) -> str:
    lines = [
        "development program",
        "scientific result: no",
        "superintelligence claim: no",
    ]
    for item in transcript["passes"]:
        supported = ", ".join(item["supported"]) or "none"
        refused = ", ".join(item["refused"] or []) or "none"
        lines.append(
            f"pass {item['pass']}: {item['validity']}; "
            f"refused: {refused}; supported: {supported}; "
            f"mathematics: {item['mathematics']}; capability: {item['capability']}; "
            f"invention: {item['invention']}; completion: {item['completion']}"
        )
        if item.get("zero_rate_exercise"):
            lines.append(f"pass {item['pass']} zero-rate exercise: {item['zero_rate_exercise']}")
        if item["new_candidate"]:
            lines.append(f"pass {item['pass']} new candidate: {item['new_candidate']}")
    lines.append(f"final validity: {transcript['final_validity']}")
    lines.append(f"final completion: {transcript['final_completion']}")
    lines.append("new candidate at stop: no")
    lines.append(f"continuous advancement: {transcript['continuous_advancement_capacity']}")
    lines.append(f"next unanswered question: {transcript['next_unanswered_question']}")
    lines.append(f"artifacts: {transcript['artifact_directory']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument(
        "--demo",
        choices=("empty",),
        default=None,
        help="Run a pass against missing evidence. The public-record run is the default.",
    )
    args = parser.parse_args(argv)
    root = Path(args.repo) if args.repo else repo_root()
    out = Path(args.out) if args.out else Path(tempfile.gettempdir()) / "eic-development-program"
    if root.resolve() == out.resolve() or root.resolve() in out.resolve().parents:
        raise SystemExit("Write artifacts outside the repository. The release inventory does not include run output.")
    if out.exists():
        for child in sorted(out.rglob("*"), reverse=True):
            if child.is_file():
                child.unlink()
            elif child.is_dir():
                child.rmdir()
    transcript = _execute(root, out, args.demo)
    print(render(transcript))
    return 0


def _execute(root: Path, out: Path, demo: str | None) -> dict:
    paths = None
    if demo == "empty":
        paths = {
            "validation": "07_Development_Program/does-not-exist.json",
            "recalculation": "07_Development_Program/does-not-exist.txt",
            "readme": "07_Development_Program/does-not-exist.md",
            "data_dictionary": "07_Development_Program/does-not-exist-dictionary.md",
        }
    return run_program(root, out, paths)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as error:
        print(f"development program error: {error}", file=sys.stderr)
        sys.exit(1)
