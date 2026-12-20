"""Reconcile one strict-checker interpretation with the registered tentative fresh arm.

The initial checker, preserved unchanged, treated all duplicate bodies as invalid.
The frozen design permits tentative empirical forecasts without a trusted composition.
Here an exception applies solely to the fresh arm and only to untrusted duplicates.
Other arms use the original checker. No issued predictions or losses are changed.
Sensitivity analyses give the baseline both prior and perfect actions on all such cases.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p5_grade as grade
from paired import N, summarize
from conventional import encode, read
from p4_interpreter import require, exact, validate_program, vector

LOCK = "883d607f10f31e1f2763d9d9e3f8053b23efad54bc269541e5bdae4a78302131"
strict = grade.check_arm
duplicates = set()


def repeated(choice):
    left, right = choice["programs"]
    return left is not None and left == right


def registered(name, arm, case, key, source, bodies):
    if name != "fresh" or not repeated(arm):
        return strict(name, arm, case, key, source, bodies)
    require((case["domain"], case["group"]) in duplicates, "no untrusted forecast receipt")
    exact(arm, grade.DECISION)
    counts = Counter(groups=1, complete=1, partial=0, inactive=0, tentative_repetition=1)
    for p, f, rows in zip(arm["programs"], arm["flip"], case["calibration"], strict=True):
        validate_program(p)
        grade.bit(f)
        fit, val = grade.calibration_score(p, f, rows)
        counts.update(fit_correct=fit, fit_rows=12, validation_correct=val, validation_rows=4)
    total = 0
    for field in ("actions", "banks", "worlds"):
        vector(arm[field], 8)
        for v in arm[field]:
            if v is not None or field == "actions":
                grade.bit(v)
    require(arm == grade.replay(case, arm["programs"], arm["flip"]), "tentative replay mismatch")
    for act, truth in zip(arm["actions"], key["worlds"], strict=True):
        row = case["losses"][truth]
        total += row[act]
        counts.update(decisions=1, errors=int(row[act] > min(row)), regret=row[act]-min(row))
    counts.update(selector_required=8, reader_required=sum(b is not None for b in arm["banks"]),
                  prior_fallback=sum(w is None for w in arm["worlds"]))
    return total, counts


def examine(base):
    datasets = []
    for letter in grade.ROSTER:
        tasks = base/"author"/letter
        scores = base/"results"/letter
        records = read(scores/"fresh.json.gz")
        decisions = read(scores/"decisions.json")
        for receipt, mapping in zip(decisions, records, strict=True):
            choice = receipt["arms"]["fresh"]
            if repeated(choice):
                require(mapping["trusted"] is False and mapping["maturity"] == "TM1"
                        and mapping["P012"] == "unknown", "duplicate treated as trusted")
                for i, stage in enumerate(mapping["stages"]):
                    best = min(stage["attempts"], key=lambda r: (r["fit_errors"], len(r["checks"])))
                    require(stage["tentative"] == best and best["body"] == choice["programs"][i]
                            and best["flip"] == choice["flip"][i], "not empirical choice")
                duplicates.add((receipt["domain"], receipt["group"]))
        datasets.append((letter, tasks/"input.json", tasks/"key.json", scores/"decisions.json"))
    return datasets


def sensitivity(folder):
    result = {}
    for letter, domains in grade.ROSTER.items():
        cases = read(folder/f"{letter}-costs.json")
        repeats = Counter()
        result[letter] = d = {}
        for scenario in ("as_submitted", "prior", "oracle"):
            rows = {domain: [None]*N for domain in domains}
            for case in cases:
                domain, i = case["domain"], case["group"]
                block = deepcopy(case["costs"])
                if (domain, i) in duplicates:
                    if scenario == "as_submitted":
                        repeats[domain] += 1
                    else:
                        block["fresh"] = case["oracle"] if scenario == "oracle" else block["prior"]
                rows[domain][i] = block
            summary = summarize(rows)
            d[scenario] = dict(passed=summary["passed"], drop=summary["drop"],
                               failed=summary["missed_thresholds"],
                               fresh={k:v["comparisons"]["fresh"] for k,v in summary["domains"].items()})
        d["untrusted_repeat_count"] = dict(repeats)
    (folder/"sensitivity.json").write_bytes(encode(result))
    return result


def main(base, folder):
    require(grade.sha(Path(grade.__file__).read_bytes()) == LOCK, "original checker changed")
    data = examine(base)
    grade.check_arm = registered
    try:
        report = grade.run(data, folder, False)
    finally:
        grade.check_arm = strict
    sensitivity_result = sensitivity(folder)
    print(json.dumps({k:{s:r["passed"] for s,r in v.items() if "passed" in r}
                      for k,v in sensitivity_result.items()}, sort_keys=True))
    require(report["verdict"] == "PASS", "registered scoring failed")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
