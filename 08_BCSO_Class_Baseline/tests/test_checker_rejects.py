#!/usr/bin/env python3
"""The checker must reject the failure modes it exists to catch. Each case mutates a real
record in memory and asserts at least one specific problem is reported."""
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "tools"))
from bcso_records import load_classes, load_constraints, load_predicates, load_relations, parse_record  # noqa: E402
from check_module import check_record  # noqa: E402

SRC = BASE / "records" / "M01" / "BCSO_0004_System_boundary.md"
NOT_WARRANTED_DRUGS = ("Not warranted: System boundary is a declared analytic criterion, so no drug acts on it; "
                       "drugs act on the entities and flows the boundary encloses or separates.")
CASES = {
    "invented drug evidence with no evidence tag or citation": (
        NOT_WARRANTED_DRUGS, "Noradrenaline strengthens the system boundary and reduces leak across it.", "Evidence"),
    "lazy not warranted": (NOT_WARRANTED_DRUGS, "Not warranted: none.", "under 8 words"),
    "core field marked not warranted": (
        "## 20. Falsifier\n", "## 20. Falsifier\nNot warranted: boundaries are declarations and cannot be falsified by any test.\n", "required core"),
    "redefined class": ("A declared criterion separating", "A physical membrane separating", "verbatim"),
    "relation not in the release": ("BCSOR:066 BCSO:0005", "BCSOR:199 BCSO:0005", "not a BCSOR relation in this release"),
    "link to a class that does not exist": ("BCSOR:066 BCSO:0005", "BCSOR:066 BCSO:0999", "not a real BCSO class"),
    "uncited claim in a fact field": (
        "is a crossing [S1, high]. The choice is functional; the endothelium is the criterion because it is where "
        "the Starling forces act [S2, high].",
        "is a crossing. The choice is functional; the endothelium is the criterion because it is where "
        "the Starling forces act.", "no [S#, grade] citation"),
    "citation without grade": ("[S2, high]", "[S2]", "confidence grade"),
    "invented axiom": ("constraints: A01, A31", "constraints: A01, A31, A99", "not an A-axiom in this release"),
    "ambiguous two-way relation": ("BCSOR:001 BCSO:0011 | part of:", "BCSOR:001 BCSO:0011 |", "two-way relation"),
}


def main():
    classes, relations = load_classes(), load_relations()
    constraints, predicates = load_constraints(), load_predicates()
    text = SRC.read_text(encoding="utf-8")
    baseline = check_record(parse_record(SRC), classes, relations, constraints, predicates)
    assert not baseline, f"baseline record should pass: {baseline}"
    failed = 0
    for name, (old, new, expect) in CASES.items():
        assert old in text, f"fixture text missing for case {name!r}"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / SRC.name
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            problems = check_record(parse_record(path), classes, relations, constraints, predicates)
        hit = any(expect.lower() in p.lower() for p in problems)
        failed += not hit
        print(f"{'PASS' if hit else 'FAIL'} rejects {name}" + ("" if hit else f" (got {problems})"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
