"""Exercise independent grading against the published service-1 rehearsal and local mutations."""
import argparse
from copy import deepcopy
import importlib.util
import json
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("regrade", here / "regrade.py")
grader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grader)

ORIGINAL = "1af65471b128bb4b49a6f888f44bb17868490f0e5850d7faff9165a669661744"


def row(result, domain="D21", variant="base", cohort=0):
    return next(r for r in result["records"] if (r["domain"], r["variant"], r["cohort"]) ==
                (domain, variant, cohort))


def duplicate(result):
    copied = deepcopy(row(result))
    copied["cohort"] = 1
    row(result, cohort=1).update(copied)


def false_win(result):
    r = row(result)
    r["pair"][2]["cost"] = 0
    r["score"]["assessments"][2].update(cost=0, value=0.0, optimal=True)


def unserved(result):
    r = row(result)
    r["pair"][0]["plan"][1] = r["pair"][0]["plan"][0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    args = parser.parse_args()
    data, digest = grader.read(args.study)
    if digest != ORIGINAL:
        raise ValueError("controls require the exact historical pilot-study.json.gz")
    result = data["evidence"]["result"]
    report = grader.regrade(result, 12)
    if not (report["full_service"] and report["submissions"] == 540 and report["enumerated"] == 161520):
        raise ValueError("clean control failed")
    tests = [
        ("false win", false_win, "fabricated cost"),
        ("omitted train", unserved, "omitted or repeated job"),
        ("impossible pumping", lambda x: row(x, "D04")["pair"][1].update(plan=[0]*5), "constraint"),
        ("illegal machine order", lambda x: row(x, "D17")["pair"][0]["plan"].pop(), "five actions"),
        ("overrun", lambda x: row(x)["pair"][2].update(visits=49), "allowance"),
        ("bool visits", lambda x: row(x)["pair"][1].update(visits=True), "allowance"),
        ("bad request", lambda x: row(x, "D04", "missing")["pair"][1].update(field="rates"), "request"),
        ("bad proof", lambda x: row(x, "D17", "impossible")["pair"][0]["certificate"].update(required=99),
         "proof"),
        ("fake optimum", lambda x: row(x)["score"]["reference"].update(optimum=0), "reference.optimum"),
        ("wrong feasible count", lambda x: row(x)["score"]["reference"].update(feasible=1), "reference.feasible"),
        ("changed trace", lambda x: row(x)["score"]["assessments"][2]["trace"][0].update(finish=0), "trace"),
        ("missing variant", lambda x: x["records"].pop(), "row count"),
        ("false total", lambda x: x["summary"]["D04"]["learned"].update(optimal=36), "service totals"),
        ("duplicate task", duplicate, "duplicate workload"),
        ("changed observation", lambda x: row(x, "D04", "missing")["task"]["rates"].__setitem__(0, 33),
         "measurement linkage"),
        ("leaked answer field", lambda x: row(x)["task"].update(answer=25), "unexpected or missing"),
    ]
    rejected = {}
    for name, change, expected in tests:
        scratch = deepcopy(result)
        change(scratch)
        try:
            grader.regrade(scratch, 12)
        except ValueError as exc:
            if expected not in str(exc):
                raise
            rejected[name] = str(exc)
        else:
            raise ValueError("accepted altered control " + name)
    print(json.dumps({"historical_agreement": True, "rejected": rejected}, indent=2))


if __name__ == "__main__":
    main()
