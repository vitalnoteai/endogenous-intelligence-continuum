#!/usr/bin/env python3
"""Score Tier 4 (new-seed regeneration) records against the pre-registered endpoints.

Inputs use the same schemas as the archived records:
  --structural  JSON with a "trials" list shaped like 03_Data/EIC/causal_discovery_validation.json
  --controller  JSON with a "rows" list shaped like 03_Data/EIC/unified_comparison.json
  --seeds       optional seeds.json from derive_seeds.py; every record must use those seeds

Primary endpoints (pass rules fixed in PROTOCOL.md before any Tier 4 run):
  S1 identification   Wilson 95% lower bound > 0.80        (absolute gate, as specified in section 3.6)
  S2 false promotion  Wilson 95% upper bound < 0.10
  C1 integrated vs reactive      lower deficit on >= 21 of 30 seeds and median paired reduction >= 50%
  C2 integrated vs current_only  same rule
Secondary / co-reported: S3, S4, G1-G3 (seed 303 relative-gate test), C3, C4.

Use --label to record how the generator was supplied (4A, 4B or 4C). Use
--exploratory for the strength 0.35/0.50 arms: endpoints are reported without verdicts.

    python 08_External_Replication/check_tier4.py --label 4C --structural s.json --controller c.json --seeds seeds.json --out tier4_report.json
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kitlib import hodges_lehmann, mcnemar_exact, median, sign_test_one_sided, wilcoxon_one_sided, wilson, write_json  # noqa: E402

ABS_TARGET = 0.006
TRAIN_TARGET = 0.006
GLOBAL_GAIN = 0.0003
REL_TARGET = 0.50
POLICIES = ["integrated", "recursive_global", "reactive", "current_only", "observation_only"]


def gate_conditions(receipt):
    tb, ta = receipt["heldout_target_error_before"], receipt["heldout_target_error_after"]
    gb, ga = receipt["heldout_global_error_before"], receipt["heldout_global_error_after"]
    held_red = tb - ta
    return {
        "train_target": receipt["train_target_error_reduction"] > TRAIN_TARGET,
        "heldout_target_abs": held_red > ABS_TARGET,
        "heldout_target_rel": tb > 0 and held_red / tb >= REL_TARGET,
        "global_gain": gb - ga > GLOBAL_GAIN,
        "global_lower": ga < gb,
    }


def decide(conds, gate):
    target = conds["heldout_target_abs"] if gate == "abs" else conds["heldout_target_rel"]
    return conds["train_target"] and target and conds["global_gain"] and conds["global_lower"]


def has_candidate(trial):
    return "train_target_error_reduction" in trial.get("receipt", {})


def matches_truth(trial):
    r = trial["receipt"]
    return trial.get("ground_truth_pair") == [r.get("source"), r.get("target")]


def mean_ci(values):
    n = len(values)
    if n == 0:
        return None
    m = sum(values) / n
    if n < 2:
        return {"mean": m, "n": n}
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    half = 1.959963984540054 * sd / math.sqrt(n)
    return {"mean": m, "ci95": [m - half, m + half], "n": n}


def structural(trials, exploratory):
    hidden = [t for t in trials if t["hidden"]]
    controls = [t for t in trials if not t["hidden"]]
    out = {"hidden_trials": len(hidden), "control_trials": len(controls)}

    k = sum(1 for t in hidden if t["correct"])
    lo, hi = wilson(k, len(hidden)) if hidden else (float("nan"),) * 2
    out["S1"] = {"correct": k, "n": len(hidden), "wilson95": [lo, hi], "rule": "lower > 0.80"}
    fp = sum(1 for t in controls if t["promoted"])
    flo, fhi = wilson(fp, len(controls)) if controls else (float("nan"),) * 2
    out["S2"] = {"false_promotions": fp, "n": len(controls), "wilson95": [flo, fhi], "rule": "upper < 0.10"}

    succ = [t for t in hidden if t["correct"]]
    diffs = [t["prediction_loss_before"] - t["prediction_loss_after"] for t in succ]
    out["S3"] = {
        "mean_before": mean_ci([t["prediction_loss_before"] for t in succ]),
        "mean_after": mean_ci([t["prediction_loss_after"] for t in succ]),
        "paired_reduction": mean_ci(diffs),
        "rule": "direction only: mean after < mean before",
    }

    violations, audited = [], 0
    grel_correct, abs_correct, grel_fp, near = {}, {}, 0, []
    for t in trials:
        if not has_candidate(t):
            if t["promoted"]:
                violations.append({"seed": t["seed"], "issue": "promoted without a candidate receipt"})
            if t["hidden"]:
                grel_correct[t["seed"]] = abs_correct[t["seed"]] = False
            continue
        audited += 1
        conds = gate_conditions(t["receipt"])
        abs_decision = decide(conds, "abs")
        rel_decision = decide(conds, "rel")
        if abs_decision != t["promoted"]:
            violations.append({"seed": t["seed"], "issue": "recorded promotion differs from section 3.6 rule", "conditions": conds})
        if t["correct"] != (t["promoted"] and matches_truth(t)):
            violations.append({"seed": t["seed"], "issue": "correct flag inconsistent with promotion and ground truth"})
        if t["hidden"]:
            abs_correct[t["seed"]] = abs_decision and matches_truth(t)
            grel_correct[t["seed"]] = rel_decision and matches_truth(t)
            if t["receipt"]["heldout_target_error_before"] < ABS_TARGET:
                failing = [name for name, v in conds.items() if not v and name != ("heldout_target_rel")]
                near.append({
                    "seed": t["seed"],
                    "heldout_target_error_before": t["receipt"]["heldout_target_error_before"],
                    "abs_gate_correct": abs_correct[t["seed"]],
                    "rel_gate_correct": grel_correct[t["seed"]],
                    "conditions_failed_under_abs_gate": failing,
                })
        elif rel_decision:
            grel_fp += 1
    out["S4"] = {"receipts_audited": audited, "no_candidate": len(trials) - audited, "violations": violations, "rule": "zero violations"}

    glo, ghi = wilson(grel_fp, len(controls)) if controls else (float("nan"),) * 2
    out["G1"] = {"false_promotions_rel_gate": grel_fp, "n": len(controls), "wilson95": [glo, ghi], "rule": "upper < 0.10"}
    b = sum(1 for s in grel_correct if grel_correct[s] and not abs_correct[s])
    c = sum(1 for s in grel_correct if abs_correct[s] and not grel_correct[s])
    out["G2"] = {
        "rel_gate_correct": sum(grel_correct.values()),
        "abs_gate_correct": sum(abs_correct.values()),
        "rel_only": b,
        "abs_only": c,
        "mcnemar_exact_p": mcnemar_exact(b, c),
        "rule": "favors relative gate only if p < 0.05 and rel_only > abs_only",
    }
    out["G3"] = {"near_misses": near}

    if not exploratory:
        out["S1"]["pass"] = lo > 0.80
        out["S2"]["pass"] = fhi < 0.10
        out["S3"]["pass"] = bool(succ) and out["S3"]["mean_after"]["mean"] < out["S3"]["mean_before"]["mean"]
        out["S4"]["pass"] = not violations
        out["G1"]["pass"] = ghi < 0.10
        out["G2"]["favors_relative_gate"] = out["G2"]["mcnemar_exact_p"] < 0.05 and b > c
        out["structural_replicates"] = out["S1"]["pass"] and out["S2"]["pass"]
    return out


def controller(rows, exploratory):
    by_seed = {}
    for r in rows:
        by_seed.setdefault(r["seed"], {})[r["mode"]] = r
    complete = {s: v for s, v in by_seed.items() if all(p in v for p in POLICIES)}
    out = {"seeds_with_all_policies": len(complete), "seeds_incomplete": sorted(set(by_seed) - set(complete))}

    def compare(other):
        wins = ties = losses = 0
        reductions = []
        for v in complete.values():
            i, o = v["integrated"]["integrated_deficit"], v[other]["integrated_deficit"]
            wins += i < o
            ties += i == o
            losses += i > o
            reductions.append(0.0 if o == 0 else 1 - i / o)
        return wins, ties, losses, reductions

    for tag, other in (("C1", "reactive"), ("C2", "current_only")):
        w, t, l, red = compare(other)
        entry = {"versus": other, "wins": w, "ties": t, "losses": l, "sign_test_one_sided_p": sign_test_one_sided(w, l),
                 "median_paired_reduction": median(red) if red else None,
                 "rule": "wins >= 21 of 30 seeds and median paired reduction >= 0.50"}
        if not exploratory:
            entry["pass"] = len(complete) == 30 and w >= 21 and red and median(red) >= 0.50
        out[tag] = entry

    w, t, l, _ = compare("recursive_global")
    diffs = [v["recursive_global"]["integrated_deficit"] - v["integrated"]["integrated_deficit"] for v in complete.values()]
    wplus, n_used, p, method = wilcoxon_one_sided(diffs)
    out["C3"] = {"versus": "recursive_global", "wins": w, "ties": t, "losses": l, "hodges_lehmann_difference": hodges_lehmann(diffs) if diffs else None,
                 "wilcoxon_w_plus": wplus, "wilcoxon_n": n_used, "wilcoxon_one_sided_p": p, "method": method,
                 "rule": "63.42% figure replicated only if one-sided p < 0.025"}
    if not exploratory:
        out["C3"]["replicated"] = p < 0.025

    ratios = [v["integrated"]["counterfactual_transitions"] / v["reactive"]["counterfactual_transitions"]
              for v in complete.values() if v["reactive"]["counterfactual_transitions"]]
    out["C4"] = {"planning_transition_ratio_integrated_to_reactive": {"median": median(ratios) if ratios else None,
                                                                      "min": min(ratios) if ratios else None,
                                                                      "max": max(ratios) if ratios else None},
                 "original_ratios": [2.23, 2.74, 2.48]}
    if not exploratory:
        out["controller_replicates"] = bool(out["C1"]["pass"] and out["C2"]["pass"])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--label", required=True, choices=["4A", "4B", "4C", "dry-run"], help="how the generator was supplied")
    parser.add_argument("--structural")
    parser.add_argument("--controller")
    parser.add_argument("--seeds")
    parser.add_argument("--exploratory", action="store_true")
    parser.add_argument("--out", default="tier4_report.json")
    args = parser.parse_args()
    report = {"label": args.label, "exploratory": args.exploratory}
    seeds = json.loads(Path(args.seeds).read_text(encoding="utf-8")) if args.seeds else None

    if args.structural:
        trials = json.loads(Path(args.structural).read_text(encoding="utf-8"))["trials"]
        if seeds is not None:
            want = set(seeds["structural"])
            for group in (True, False):
                got = {t["seed"] for t in trials if t["hidden"] == group}
                if got != want:
                    raise SystemExit(f"structural {'hidden' if group else 'control'} seeds differ from seeds.json")
        report["structural"] = structural(trials, args.exploratory)
    if args.controller:
        rows = json.loads(Path(args.controller).read_text(encoding="utf-8"))["rows"]
        if seeds is not None and {r["seed"] for r in rows} != set(seeds["controller"]):
            raise SystemExit("controller seeds differ from seeds.json")
        report["controller"] = controller(rows, args.exploratory)

    write_json(args.out, report)
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
