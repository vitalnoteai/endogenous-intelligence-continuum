"""Score one next-symbol prediction per case. Candidate JSON contains only outputs."""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DIGEST = {
    "private": "083691dbcc58ca8265e4418acfa2794dcf0cd2a598d8a787c0b0232691b3c404",
    "development": "0429fc6c1efb95b16dccbbec4143e7b5c213ec442a0e12032beb3ccfd195f307",
}
FROZEN = "d70e8e14ab050c483cdae46daaf9c58056285e39"
REFERENCES = ("pooled", "matched", "last", "eic")
CONTROL = "depot"


def read_split(split):
    blob = (HERE / (split + ".json")).read_bytes()
    assert hashlib.sha256(blob).hexdigest() == DIGEST[split]
    rows = json.loads(blob)
    count = Counter(row["family"] for row in rows)
    assert len(count) == 5 and len(set(count.values())) == 1
    return rows


def vote(labels):
    counts = Counter(labels)
    return max(reversed(labels), key=counts.get)


def simple(case):
    history = case["events"]
    labels = [y for y, _, _ in history]
    same = [y for y, x, _ in history if x == case["query"]]
    return vote(labels), vote(same or labels), labels[-1]


def frozen_reference(rows):
    import gzip
    import copy
    base = HERE / "baseline" / "07_Workspace"
    sys.path.insert(0, str(base))
    from bridge.continuum.language.application import apply_case
    assert Path(apply_case.__code__.co_filename).resolve().is_relative_to(base.resolve())
    model_file = base / "verification" / "continuum" / "language-study.json.gz"
    model = json.loads(gzip.decompress(model_file.read_bytes()))["result"]
    outputs = {name: [] for name in REFERENCES}
    for row in rows:
        case = row["case"]
        answer = apply_case(model, copy.deepcopy(case))["output"]
        for name, val in zip(REFERENCES, (*simple(case), answer), strict=True):
            outputs[name].append(val)
    return outputs


def exact_one_sided(won, lost):
    n = won + lost
    return sum(math.comb(n, j) for j in range(won, n + 1)) / (1 << n)


def hits(outputs, rows):
    assert type(outputs) is list and len(outputs) == len(rows)
    invalid = [i for i, (x, row) in enumerate(zip(outputs, rows))
               if type(x) is not str or x not in {e[0] for e in row["case"]["events"]}]
    return [int(x == row["target"]) for x, row in zip(outputs, rows)], invalid


def assess(rows, outputs):
    families = sorted({row["family"] for row in rows})
    indices = {key: [i for i, row in enumerate(rows) if row["family"] == key] for key in families}
    indices["all"] = list(range(len(rows)))
    scores = {name: hits(pred, rows) for name, pred in outputs.items()}
    table = {}
    for key, sub in indices.items():
        counts = {name: sum(result[i] for i in sub) for name, (result, _) in scores.items()}
        table[key] = {"n": len(sub), "correct": counts,
                      "accuracy": {name: n / len(sub) for name, n in counts.items()}}
    report = {"counts": table, "invalid": {name: bad for name, (_, bad) in scores.items()}}
    if "candidate" not in scores:
        return report
    proposed, invalid = scores["candidate"]
    frozen = scores["eic"][0]
    won = sum(x > y for x, y in zip(proposed, frozen))
    lost = sum(x < y for x, y in zip(proposed, frozen))
    p = exact_one_sided(won, lost)
    report["paired_against_eic"] = {"gains": won, "losses": lost, "one_sided_p": p}

    def delta(key):
        c = table[key]["correct"]
        return c["candidate"] - max(c[name] for name in REFERENCES)

    def at_least(key, pct):
        return 100 * table[key]["correct"]["candidate"] >= pct * table[key]["n"]

    def improves(key, points):
        return 100 * delta(key) >= points * table[key]["n"]

    checks = {
        "all_outputs_in_vocabulary": not invalid,
        "macro_at_least_74_pct": at_least("all", 74),
        "gain_at_least_7_pp_over_best_fixed_reference": improves("all", 7),
        "no_family_over_4_pp_below_its_strongest_reference": all(improves(f, -4) for f in families),
        "stationary_control_at_least_90_pct": at_least(CONTROL, 90),
        "gain_at_least_10_pp_in_two_changing_families":
            sum(improves(f, 10) for f in families if f != CONTROL) >= 2,
        "exact_paired_one_sided_p_at_most_0.01_vs_frozen": p <= 0.01,
    }
    report.update({"checks": checks, "pass": all(checks.values())})
    return report


def save(path, obj):
    data = (json.dumps(obj, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    if path.exists() and path.read_bytes() != data:
        raise ValueError("immutable evidence differs: " + str(path))
    path.write_bytes(data)


def main(split, candidate_path=None):
    rows = read_split(split)
    out = frozen_reference(rows)
    save(HERE / (split + "-references.json"), out)
    mode = "baseline"
    if candidate_path:
        out["candidate"] = json.loads(Path(candidate_path).read_bytes())
        mode = "assessment"
    result = assess(rows, out)
    result.update({"split": split, "case_sha256": DIGEST[split], "baseline": FROZEN,
                   "scorer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    save(HERE / (split + "-" + mode + ".json"), result)
    for family, table in result["counts"].items():
        print(family, table["n"], table["correct"])
    print("invalid", {k: len(v) for k, v in result["invalid"].items()})
    if candidate_path:
        print(result["paired_against_eic"])
        print(result["checks"])
        print("pass", result["pass"])


if __name__ == "__main__":
    main(*sys.argv[1:])
