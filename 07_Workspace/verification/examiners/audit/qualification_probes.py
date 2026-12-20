"""Supplemental checks of the static study audit, independent of the frozen suite.

Run from 07_Workspace with python -B path/to/qualification_probes.py.
The archive is read-only. Every probe starts from a private in-memory copy.
"""
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from verification.language_study import SAVED, check


def probe(evidence, name):
    altered = deepcopy(evidence)
    data = altered["result"]
    events = altered["events"]
    if name == "empty_split":
        data["split"] = {}
    elif name == "alias_in_separate_fold":
        data["split"]["D02"] = (data["split"]["D03"] + 1) % 4
    elif name == "unrecognized_implementation":
        data["scope"] = "unknown"
    elif name == "truncated_log":
        events.pop()
    elif name == "wrong_study_type":
        data["type"] = "challenge"
    elif name == "incomplete_study":
        data["complete"] = False
    elif name == "changed_decision":
        data["decision"]["passed"][0] = False
    elif name == "changed_growth_event":
        event = next(e for e in events if e["kind"] == "language-growth")
        event["selected"] = "hit"
    elif name == "changed_final_program":
        data["selected"] = "hit"
    elif name == "changed_final_library":
        data["library"] = []
    elif name == "wrong_initial_program":
        data["starting_program"] = "hit"
    elif name == "wrong_starting_library":
        data["starting_library"] = data["library"][:1]
    elif name == "wrong_incumbent":
        data["incumbent"] = "other"
    elif name != "unaltered":
        raise ValueError(name)
    try:
        return dict(accepted=True, stages=len(check(altered)))
    except (ValueError, StopIteration, KeyError, TypeError) as exc:
        return dict(accepted=False, exception=type(exc).__name__, message=str(exc))


def main():
    evidence = json.loads(gzip.decompress(SAVED.read_bytes()))
    cases = ("unaltered", "empty_split", "alias_in_separate_fold", "unrecognized_implementation",
             "truncated_log", "wrong_study_type", "incomplete_study", "changed_decision",
             "changed_growth_event", "changed_final_program", "changed_final_library",
             "wrong_initial_program", "wrong_starting_library", "wrong_incumbent")
    checks = {name: probe(evidence, name) for name in cases}
    paths = [SAVED, Path("verification/language_study.py"), Path(__file__)]
    print(json.dumps(dict(
        target="verification.language_study.check",
        note="Lightweight audit of a recorded first study. A complete replay additionally regenerates the study.",
        expected="Only the unchanged record passes. Invalid data should raise ValueError.",
        sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        checks=checks,
        unexpected_acceptances=[k for k, v in checks.items() if v["accepted"] and k != "unaltered"],
        other_exceptions=[k for k, v in checks.items() if v.get("exception") not in (None, "ValueError")],
    ), indent=2))


if __name__ == "__main__":
    main()
