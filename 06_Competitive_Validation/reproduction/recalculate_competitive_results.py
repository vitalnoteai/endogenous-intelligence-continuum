#!/usr/bin/env python3
"""Recalculate public competitive-evaluation arithmetic, without a simulator.

Requires Python >=3.10 and NumPy. No network, proprietary code, solvers, or product
access is used. This checks published numbers and provenance; it does not repeat
physical/model execution, verify vendor claims, or establish market superiority.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import re
import statistics
import sys

try:
    import numpy as np
except ImportError:
    np = None


class Audit:
    def __init__(self, data: Path, repository: Path):
        self.data = data.resolve()
        self.repository = repository.resolve()
        self.checks = []
        self.sections = {}
        self.files = {}

    def check(self, label, passed, detail=None):
        record = {"check": label, "passed": bool(passed)}
        if detail is not None:
            record["detail"] = detail
        self.checks.append(record)

    def equal(self, label, observed, expected):
        self.check(label, observed == expected,
                   {"recalculated": observed, "published": expected})

    def close(self, label, observed, expected, *, atol=1e-10, rtol=1e-9):
        if isinstance(observed, (list, tuple)):
            good = len(observed) == len(expected) and all(
                math.isfinite(float(a)) and math.isfinite(float(b))
                and math.isclose(float(a), float(b), abs_tol=atol, rel_tol=rtol)
                for a, b in zip(observed, expected))
        else:
            good = (math.isfinite(float(observed)) and math.isfinite(float(expected))
                    and math.isclose(float(observed), float(expected), abs_tol=atol, rel_tol=rtol))
        self.check(label, good, {"recalculated": observed, "published": expected})

    def digest(self, path):
        value = hashlib.sha256(path.read_bytes()).hexdigest()
        try:
            label = path.relative_to(self.repository).as_posix()
        except ValueError:
            label = path.relative_to(self.data).as_posix()
        self.files[label] = value
        return value

    def js(self, relative):
        path = self.data / relative
        self.digest(path)
        return json.loads(path.read_text())

    def csv(self, relative):
        path = self.data / relative
        self.digest(path)
        with path.open(newline="", encoding="utf-8-sig") as handle:
            return list(csv.DictReader(handle))

    def run(self, name, function):
        try:
            self.sections[name] = function(self)
        except Exception as exc:
            self.check(name + ": completed", False, {"error": str(exc), "type": type(exc).__name__})
            self.sections[name] = {"status": "ERROR", "error": str(exc)}


def number(row, key):
    result = float(row[key])
    if not math.isfinite(result):
        raise ValueError(f"Nonfinite value for {key}")
    return result


def boolean(value):
    if value in (True, "True", "true", "1"):
        return True
    if value in (False, "False", "false", "0"):
        return False
    raise ValueError(f"Invalid boolean: {value!r}")


def integrity(a):
    manifest = a.js("reproduction/INPUTS.sha256.json")
    for relative, expected in manifest["files"].items():
        a.equal("input SHA256: " + relative, a.digest(a.data / relative), expected)
    baseline = a.js("provenance/repository_baseline.json")
    for relative, expected in baseline["baseline_source_sha256"].items():
        a.equal("repository baseline SHA256: " + relative,
                a.digest(a.repository / relative), expected)
    for domain in ("grid", "microgrid", "crop"):
        seal_name = "protocol_seal.json" if domain == "crop" else "seal.json"
        seal = a.js(f"results/{domain}/{seal_name}")
        # Private source hashes in a seal remain references; only public inputs are checked.
        key = "protocol_sha256" if "protocol_sha256" in seal else "sha256"
        expected = seal[key]
        if isinstance(expected, dict):
            expected = expected["protocol.json"]
        a.equal(domain + " protocol seal", a.digest(a.data / f"results/{domain}/protocol.json"), expected)
    return {"status": "checked", "immutable_arithmetic_files": len(manifest["files"]),
            "baseline_commit": baseline["baseline_commit"],
            "scope": "Public input/protocol integrity; private simulator files are not required or verified."}


def register(a):
    reg = a.js("public_comparison_register.json")
    baseline = a.js("provenance/repository_baseline.json")
    path = a.repository / "03_Data/Thirty_Domain_Atlas.csv"
    with path.open(newline="", encoding="utf-8-sig") as handle:
        atlas = {row["domain_id"]: row for row in csv.DictReader(handle)}
    rows = reg["domains"]
    a.equal("atlas domain count", len(atlas), 30)
    a.equal("register domain count", len(rows), 30)
    a.equal("register unique identifiers", sorted(row["domain_id"] for row in rows), sorted(atlas))
    a.equal("register pinned commit", reg["repository_commit"], baseline["baseline_commit"])
    a.equal("register atlas SHA256", a.digest(path), reg["source_atlas_sha256"])
    refs = []
    for row in rows:
        domain = row["domain_id"]
        for target, source in (("repository_result", "primary_modeled_result_from_table_5"),
                               ("repository_tradeoff_or_comparator", "secondary_result_or_comparator_from_table_5"),
                               ("repository_evidence_type", "data_type")):
            a.equal(domain + " " + target, row[target], atlas[domain][source])
        a.equal(domain + " source commit", row["repository_commit"], reg["repository_commit"])
        a.equal(domain + " comparison classification", row["comparison_status"], "PUBLIC_REFERENCE_CONTEXT_ONLY")
        a.equal(domain + " peak classification", row["peak_commercial_superiority"], "NOT_ESTABLISHED")
        a.equal(domain + " reference count", row["public_reference_count"], len(row["public_references"]))
        for i, ref in enumerate(row["public_references"]):
            label = f"{domain} reference {i + 1}"
            a.equal(label + " matched-input status", ref["same_input_head_to_head_with_user_system"], False)
            a.equal(label + " peak status", ref["public_claim_is_peak_sustained_capacity"], False)
            a.check(label + " source URL", ref["normalized_primary_url"].startswith("https://"))
            for metric in ref.get("metrics", []):
                qualifier = metric.get("qualifier")
                if qualifier and qualifier != "reported":
                    a.check(label + " qualifier retained: " + metric["metric"],
                            qualifier in ref["normalized_display_measurement"])
            refs.append(ref)
    a.equal("public reference count", len(refs), 38)
    return {"domain_count": len(rows), "reference_count": len(refs),
            "matched_external_product_tests_in_register": 0,
            "peak_commercial_superiority_established": False,
            "scope": "Checks transcription and classifications, not external-source accuracy or market leadership."}


def grid(a):
    p = a.js("results/grid/protocol.json")
    published = a.js("results/grid/matrix_reuse_summary.json")
    rows = a.csv("results/grid/paired_dispatches.csv")
    grouped = defaultdict(lambda: [0.0, 0.0])
    for row in rows:
        grouped[int(row["seed"])][0] += number(row, "cold_cpu_seconds")
        grouped[int(row["seed"])][1] += number(row, "persistent_cpu_seconds")
    seeds = sorted(grouped)
    a.equal("grid seed identities", seeds, p["seeds"])
    a.equal("grid unique paired rows", len({(r["case_id"], r["repeat"]) for r in rows}), len(rows))
    unique = {r["case_id"] for r in rows}
    expected_cases = len(p["seeds"]) * len(p["architectures"]) * p["scenarios_per_seed_per_architecture"]
    a.equal("grid distinct cases", len(unique), expected_cases)
    a.equal("grid repeats per case", sorted(set(Counter(r["case_id"] for r in rows).values())), [p["paired_repeats"]])
    a.equal("grid published pair count", len(rows), published["paired_dispatches"])
    a.equal("grid published cases", len(unique), published["cases"])
    pairs = np.asarray([grouped[s] for s in seeds], dtype=float)
    sums = pairs.sum(axis=0)
    rng = np.random.default_rng(p["bootstrap_seed"])
    indices = rng.integers(0, len(pairs), size=(p["bootstrap_draws"], len(pairs)))
    samples = pairs[indices].sum(axis=1)
    interval = np.quantile(100 * (1 - samples[:, 1] / samples[:, 0]), [.025, .975]).tolist()
    effect = float(100 * (1 - sums[1] / sums[0]))
    for key, value in (("cold_total_cpu_seconds", float(sums[0])), ("persistent_total_cpu_seconds", float(sums[1])),
                       ("paired_cpu_reduction_percent", effect), ("seed_cluster_bootstrap_95ci_cpu_reduction_percent", interval)):
        a.close("grid " + key, value, published[key])
    for source, target in (("cold_native_model_builds", "cold_native_model_builds"),
                           ("persistent_native_model_builds", "persistent_native_model_builds"),
                           ("cold_lp_calls", "cold_lp_calls"), ("persistent_lp_calls", "persistent_lp_calls"),
                           ("persistent_solver_state_resets", "persistent_solver_state_resets"),
                           ("cold_simplex_iterations", "cold_simplex_iterations"),
                           ("persistent_simplex_iterations", "persistent_simplex_iterations")):
        a.equal("grid " + target, sum(int(r[source]) for r in rows), published[target])
    for column, key in (("agreement_passed", "agreement_passes"), ("physical_output_agreement", "physical_agreement_passes")):
        a.equal("grid " + key, sum(boolean(r[column]) for r in rows), published[key])
    for key in ("maximum_objective_relative_difference", "maximum_primal_residual", "maximum_solution_absolute_difference"):
        a.close("grid " + key, max(number(r, key) for r in rows), published[key])
    peak = a.csv("results/grid/peak_capacity.csv")
    a.equal("grid peak count", len(peak), p["peak_load_panel"]["cases"])
    a.equal("grid peak agreement count", sum(boolean(r["agreement_passed"]) for r in peak), published["peak_load_agreement_passes"])
    peak_output = {}
    for design in p["architectures"]:
        block = [r for r in peak if r["architecture"] == design]
        a.close("grid peak load factors " + design, sorted(number(r, "load_factor") for r in block), p["peak_load_panel"]["load_factors"])
        served_max = max(number(r, "cold_served_GW") for r in block)
        a.close("grid maximum served including overload " + design, served_max, published["highest_served_load_in_frozen_sweep_GW"][design])
        for row in block:
            for key in row:
                if key.startswith("cold_"):
                    a.close("grid peak pair " + row["case_id"] + " " + key,
                            number(row, key), number(row, "matrix_reset_" + key[5:]))
        peak_output[design] = {
            "maximum_tested_fully_served_GW": max(number(r, "cold_served_GW") for r in block if number(r, "cold_unserved_GW") <= p["feasibility_tolerance"]),
            "maximum_served_including_partially_shed_overload_GW": served_max,
            "maximum_post_loss_source_balance_error_GW": max(abs(number(r, "cold_energy_balance_error_GW")) for r in block),
            "maximum_peak_LP_primal_residual": max(number(r, "maximum_primal_residual") for r in block)}
    return {"distinct_cases": len(unique), "timing_pairs": len(rows), "seed_clusters": len(seeds),
            "cold_cpu_seconds": float(sums[0]), "revision_cpu_seconds": float(sums[1]),
            "cpu_reduction_percent": effect, "cpu_reduction_95ci_percent": interval,
            "peak_cases": len(peak), "static_peak_results": peak_output,
            "peak_classification": "Static sweep with original storage-duration bound; not chronological field operation or a certified global maximum."}


def crop(a):
    p = a.js("results/crop/protocol.json")
    s = a.js("results/crop/summary.json")
    rows = a.csv("results/crop/final_results.csv")
    years, soils, arms = p["final_evaluation_years"], p["soils"], p["final_arms"]
    lookup = {(r["arm"], int(r["year"]), r["soil"]): r for r in rows}
    expected = {(arm, year, soil) for arm in arms for year in years for soil in soils}
    a.equal("crop complete unique factorial", sorted(lookup), sorted(expected))
    a.equal("crop no duplicate rows", len(lookup), len(rows))
    a.equal("crop final arm-run count", len(rows), s["final_cases"])
    a.equal("crop failure count", s["failed_cases"], 0)
    a.equal("crop development/final years disjoint", bool(set(years) & set(p["development_years"])), False)
    # The published frozen protocol states RNG settings in its interval description.
    draws = int(re.search(r"(\d+)\s+paired weather-year bootstrap", p["interval"]).group(1))
    seed = int(re.search(r"random seed\s+(\d+)", p["interval"]).group(1))
    for arm in arms:
        block = [r for r in rows if r["arm"] == arm]
        a.close("crop mean yield " + arm, statistics.fmean(number(r, "yield_part_t_ha") for r in block), s["arms"][arm]["mean_yield_t_ha"])
        a.close("crop mean gross water " + arm, statistics.fmean(number(r, "gross_irrigation_mm") for r in block), s["arms"][arm]["mean_gross_water_mm"])
        a.equal("crop case count " + arm, len(block), s["arms"][arm]["cases"])
    contrasts = []
    for c in s["comparisons"]:
        left, right = c["left"], c["right"]
        yd, wd, individual = [], [], []
        for year in years:
            dy = [number(lookup[left, year, soil], "yield_part_t_ha") - number(lookup[right, year, soil], "yield_part_t_ha") for soil in soils]
            dw = [number(lookup[left, year, soil], "gross_irrigation_mm") - number(lookup[right, year, soil], "gross_irrigation_mm") for soil in soils]
            yd.append(float(np.mean(dy))); wd.append(float(np.mean(dw))); individual.extend(dy)
        y, w = np.asarray(yd), np.asarray(wd)
        ids = np.random.default_rng(seed).integers(0, len(y), size=(draws, len(y)))
        by, bw = y[ids].mean(axis=1), w[ids].mean(axis=1)
        result = {"left": left, "right": right, "mean_yield_difference_t_ha": float(y.mean()),
                  "yield_difference_95pct_ci": np.quantile(by, [.025, .975]).tolist(),
                  "mean_gross_water_difference_mm": float(w.mean()),
                  "water_difference_95pct_ci": np.quantile(bw, [.025, .975]).tolist(),
                  "yield_lower_one_sided_95pct": float(np.quantile(by, .05)),
                  "water_upper_one_sided_95pct": float(np.quantile(bw, .95))}
        result["joint_success"] = (result["yield_lower_one_sided_95pct"] > p["minimum_useful_yield_margin_t_ha"]
                                   and result["water_upper_one_sided_95pct"] < p["water_noninferiority_margin_mm"])
        result.update(case_wins=sum(d > 1e-8 for d in individual), case_ties=sum(abs(d) <= 1e-8 for d in individual), case_losses=sum(d < -1e-8 for d in individual))
        for key, value in result.items():
            if key in ("left", "right"):
                continue
            a.close(f"crop {left} minus {right} {key}", value, c[key])
        a.equal("crop contrast year units", c["weather_years"], len(years))
        a.equal("crop contrast environment count", c["soil_cases"], len(years) * len(soils))
        contrasts.append(result)
    return {"arm_runs": len(rows), "paired_environments": len(years) * len(soils), "weather_year_clusters": len(years),
            "bootstrap_seed": seed, "bootstrap_draws": draws, "contrasts": contrasts,
            "scope": "Dry crop yield and gross irrigation; component transfer, not whole-system or commercial-product peak capacity."}


def micro_interval(values, seed, draws):
    rng = random.Random(seed)
    distribution = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(draws))
    return {"mean": statistics.fmean(values), "ci95": [distribution[int(.025 * draws)], distribution[int(.975 * draws)]],
            "seed_count": len(values), "positive_seeds": sum(x > 1e-8 for x in values), "negative_seeds": sum(x < -1e-8 for x in values)}


def microgrid(a):
    p = a.js("results/microgrid/protocol.json")
    s = a.js("results/microgrid/summary.json")
    normal = a.csv("results/microgrid/stochastic_cases.csv")
    peak = a.csv("results/microgrid/sustained_cases.csv")
    lookup = {(int(r["seed"]), r["method"]): r for r in normal}
    expected = {(seed, method) for seed in p["random_seeds"] for method in p["methods"]}
    a.equal("microgrid stochastic matrix", sorted(lookup), sorted(expected))
    a.equal("microgrid stochastic duplicates", len(normal), len(lookup))
    a.equal("microgrid stochastic seeds", len(p["random_seeds"]), s["completed_stochastic_seeds"])
    metrics = ["score", "critical_missed", "routine_missed", "final_reserve", "final_burden", "cpu_seconds", "wall_seconds"]
    means = {}
    for method in p["methods"]:
        means[method] = {k: statistics.fmean(number(lookup[seed, method], k) for seed in p["random_seeds"]) for k in metrics + ["certificate_count"]}
        for key, value in means[method].items():
            a.close("microgrid mean " + method + " " + key, value, s["methods"][method][key])
    differences = {}
    # Metric-specific seed offsets are the original published analysis convention.
    for j, baseline in enumerate(["native_beam", "direct_original"]):
        name = baseline + "_minus_revision"
        differences[name] = {}
        for i, metric in enumerate(metrics):
            values = [number(lookup[seed, baseline], metric) - number(lookup[seed, "exact_revision"], metric) for seed in p["random_seeds"]]
            result = micro_interval(values, p["bootstrap_seed"] + 20 * j + i, p["bootstrap_draws"])
            differences[name][metric] = result
            for key, value in result.items():
                a.close("microgrid paired " + name + " " + metric + " " + key, value, s["paired_differences"][name][metric][key])
    peak_lookup = {(r["case_id"], r["method"]): r for r in peak}
    a.equal("microgrid peak complete matrix", sorted(peak_lookup), sorted((c["id"], m) for c in p["capacity_cases"] for m in p["methods"]))
    a.equal("microgrid peak duplicate rows", len(peak), len(peak_lookup))
    a.equal("microgrid sustained case count", len(p["capacity_cases"]), s["completed_sustained_cases"])
    saved_peak = {(r["case"]["id"], m): z for r in s["peak_results"] for m, z in r["methods"].items()}
    capacity = {}; guard = p["capacity_guardrails"]; reserve = p["common_profile"]["reserve_cap"]
    for method in p["methods"]:
        qualified = []
        for case in p["capacity_cases"]:
            row = peak_lookup[case["id"], method]
            for key, value in saved_peak[case["id"], method].items():
                if key == "sustainable_guard_pass":
                    a.equal("microgrid peak guard saved " + case["id"] + method, boolean(row[key]), value)
                else:
                    a.close("microgrid peak data " + case["id"] + method + key, number(row, key), value)
            feasible = (number(row, "critical_missed") <= guard["max_total_critical_shortfall"]
                        and number(row, "routine_missed") <= guard["max_total_routine_shortfall"]
                        and reserve - number(row, "final_reserve") <= guard["max_terminal_reserve_depletion"]
                        and number(row, "max_conservation_residual") <= guard["max_physical_conservation_residual"])
            a.equal("microgrid recalculated sustained guard " + case["id"] + method, feasible, boolean(row["sustainable_guard_pass"]))
            if feasible:
                qualified.append(number(row, "total_offered_mwh") / p["capacity_steps"])
        capacity[method] = max(qualified) if qualified else None
        a.close("microgrid sustainable capacity " + method, capacity[method], s["maximum_tested_sustainable_mw"][method])
    replay = [r for r in normal + peak if r["method"] == "exact_revision"]
    a.close("microgrid replay maximum", max(number(r, "replay_error") for r in replay), s["max_pypsa_replay_error"])
    a.close("microgrid optimum spot maximum", max(number(r, "spot_objective_error") for r in replay), s["max_spot_objective_error"])
    a.equal("microgrid recorded failed cases", s["failures"], [])
    return {"means": means, "paired_differences": differences, "maximum_tested_sustainable_mw": capacity,
            "stochastic_seed_clusters": len(p["random_seeds"]), "deterministic_capacity_cases": len(p["capacity_cases"]),
            "scope": "Arithmetic self-review of D03 author's adapter results; not a new independent simulation or physical replication.",
            "overload_losses_preserved": True}


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Write a complete JSON verification receipt here")
    parser.add_argument("--data-root", type=Path, default=here.parent, help="06_Competitive_Validation directory")
    parser.add_argument("--repository-root", type=Path, help="Repository root containing 03_Data and provenance baseline files")
    args = parser.parse_args()
    a = Audit(args.data_root, args.repository_root or args.data_root.resolve().parent)
    a.digest(Path(__file__).resolve())
    if np is None:
        a.check("NumPy available", False, "Install requirements.txt from this reproduction directory")
    else:
        for name, task in [("integrity", integrity), ("register", register), ("grid", grid), ("crop", crop), ("microgrid", microgrid)]:
            a.run(name, task)
    failed = [r for r in a.checks if not r["passed"]]
    result = {"status": "PASS" if not failed else "FAIL", "created_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "scope": "Public-data arithmetic/provenance reproduction only; preserves reported negative and tied outcomes.",
              "runtime": {"python": platform.python_version(), "numpy": np.__version__ if np is not None else None},
              "checks_total": len(a.checks), "checks_failed": len(failed), "failures": failed,
              "recalculated": a.sections, "input_sha256": a.files, "checks": a.checks}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"status": result["status"], "checks": len(a.checks), "failed": len(failed), "output": str(args.output)}))
    for item in failed[:8]:
        print(json.dumps(item), file=sys.stderr)
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
