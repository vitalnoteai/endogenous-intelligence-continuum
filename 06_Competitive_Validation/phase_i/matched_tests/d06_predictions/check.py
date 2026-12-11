"""Bound the primary advantage of the pinned predictor vectors without loading outcomes."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTRACT = HERE.parents[1] / "protocols/reference_contract"
FIRST_DIGEST = "8150fa3d2d0582b6b6d42c0267bb97b3ad9819515e34a748d430a696f5107955"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def check(data, seal, protocol):
    need(data["protocol_sha256"] == seal["files"]["protocol.json"]
         and data["workload_sha256"] == seal["workload_sha256"], "Freeze differs")
    count = seal["retained_rows"]
    need(count == seal["retained_groups"] == 102, "Unequal group weights require a new bound")
    need(data["ids"] == [i for i in range(1, 104) if i not in seal["excluded_external_ids"]], "Recipe order")
    arms = data["arms"]
    need(set(arms) == {"native", "lightgbm"}, "Wrong competitors")
    for name, arm in arms.items():
        need(arm["arm"] == name and arm["affinity_mask"] == arms["native"]["affinity_mask"]
             and arm["affinity_mask"].bit_count() == 1 and arm["fits"] == 4
             and arm["training_rows"] == 253 and arm["validation_rows"] == 88
             and 0 < arm["model_wall_s"] <= protocol["worker_timeout_seconds"]
             and 0 < arm["peak_job_process_memory_bytes"] <= protocol["worker_memory_limit_bytes"]
             and len(arm["predictions_mpa"]) == count, "Mismatched computation budget")
    pairs = list(zip(arms["native"]["predictions_mpa"], arms["lightgbm"]["predictions_mpa"], strict=True))
    bound = sum(abs(Fraction(n)-Fraction(r)) for n, r in pairs) / count
    threshold = Fraction(protocol["margin_mpa"])
    return {"recipes": count, "equal_weight_groups": count,
            "upper_bound_mean_absolute_error_advantage_mpa": float(bound),
            "upper_bound_exact_fraction_mpa": str(bound), "margin_mpa": float(threshold),
            "required_lower_endpoint_provably_unattainable": bound <= threshold,
            "acceptance_rule_disagreement_ids": [i for i, (n, r) in zip(data["ids"], pairs)
                                                  if (n >= 35) != (r >= 35)],
            "external_strengths_scored": 0, "independent_custody": False,
            "whole_system_qualification": False}


def analyze():
    seal = json.loads((CONTRACT / "seal.json").read_bytes())
    protocol = json.loads((CONTRACT / "protocol.json").read_bytes())
    for filename, expected in seal["files"].items():
        need(hashlib.sha256((CONTRACT / filename).read_bytes()).hexdigest() == expected, "Changed freeze")
    raw = (HERE / "predictions.json").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == FIRST_DIGEST, "First prediction receipt differs")
    first = json.loads(raw)
    second = json.loads((HERE / "repeat.json").read_bytes())
    result = check(first, seal, protocol)
    need(check(second, seal, protocol) == result, "Different replay bound")
    for arm in ("native", "lightgbm"):
        for key in ("selected", "predictions_mpa", "affinity_mask"):
            need(first["arms"][arm][key] == second["arms"][arm][key], "Prediction mismatch")
    altered = dict(first, ids=first["ids"][::-1])
    for data, design in [(altered, seal), (first, dict(seal, retained_groups=101))]:
        try:
            check(data, design, protocol)
        except ValueError:
            continue
        raise ValueError("A nonmatching comparison passed")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = analyze()
    path = HERE / "certificate.json"
    if args.write:
        path.write_bytes((json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
    need(json.loads(path.read_bytes()) == result, "Certificate differs")
    print(result)
