"""Check the public incumbent panels and recalculate descriptive comparisons from raw rows."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent


def load(folder, domain):
    path = folder / (domain + ".csv")
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    receipt = json.loads((folder / (domain + ".json")).read_bytes())
    if hashlib.sha256(path.read_bytes()).hexdigest() != receipt["csv_sha256"] or len(rows) != receipt["row_count"]:
        raise ValueError(f"{domain}: row count or SHA-256 mismatch")
    return rows


def check_panel(rows, **dimensions):
    actual = Counter(tuple(row[field] for field in dimensions) for row in rows)
    expected = Counter(itertools.product(*dimensions.values()))
    if actual != expected:
        raise ValueError("Missing, extra or duplicate panel observations")


def averages(rows, metrics):
    return {key: statistics.mean(float(row[key]) for row in rows) for key in metrics}


def count_identical(rows, left, right):
    def by_case(policy):
        result = {}
        for r in rows:
            if r["policy"] == policy:
                key = (r.get("episode"), r.get("seed"), r.get("scenario"))
                result[key] = {k: v for k, v in r.items() if k != "policy"}
        return result
    a, b = by_case(left), by_case(right)
    return sum(a[k] == b[k] for k in a)


def summarize(folder):
    d6 = load(folder, "D06")
    policies = ["cement_heavy", "conventional_carbon", "bcso_recovery", "matched_conventional_robust"]
    check_panel(d6, episode=map(str, range(120)), policy=policies)
    materials = {}
    for policy in policies:
        selected = [r for r in d6 if r["policy"] == policy and r["selected"] == "True"]
        materials[policy] = {
            "selected": len(selected), "met_strength_target": sum(r["meets_target"] == "True" for r in selected),
            "means_if_selected": averages(selected, ["gwp_proxy", "cost_proxy", "water_kg_m3"]) if selected else {},
        }
    seeds = ["20261210", "20261211", "20261212"]
    d7 = load(folder, "D07")
    hospitals = ["silo_decentralized", "standard_integrated", "bcso_structural", "matched_conventional_optimizer"]
    check_panel(d7, seed=seeds, scenario=["typical", "surge", "staffing", "compound"], policy=hospitals)
    hospital_metrics = ["lab_wait_test_shifts", "safety_exposure_index", "overtime_hours", "net_contribution_usd"]
    d24 = load(folder, "D24")
    plants = ["Contemporary_BNR", "Contemporary_BNR_MBR", "G0_vascular_018", "G1_vascular_025",
              "G2_vascular_057", "G3_feedback_021", "G4_feedback_000"]
    scenarios = ["nominal", "compound", "second_hit", "load_ramp"]
    check_panel(d24, seed=seeds, scenario=scenarios, architecture=plants)
    water_metrics = ["compliant_hours_pct", "throughput_m3_d", "net_energy_kwh_m3",
                     "annualized_full_cost_usd_m3", "capex_million_usd"]
    water = {}
    for scenario in scenarios:
        water[scenario] = {
            plant: averages([r for r in d24 if r["scenario"] == scenario and r["architecture"] == plant],
                            water_metrics) for plant in plants
        }
    return {
        "D06": {"paired_equal_rows_excluding_policy_label": count_identical(d6, policies[2], policies[3]),
                "episode_count": 120, "policy_results": materials},
        "D07": {"paired_equal_rows_excluding_policy_label": count_identical(d7, hospitals[2], hospitals[3]),
                "scenario_seed_pairs": 12, "policy_means": {
                    p: averages([r for r in d7 if r["policy"] == p], hospital_metrics) for p in hospitals}},
        "D24": {"seeds_per_scenario": 3, "scenario_means": water},
    }


def check_reference(folder, stem, stabilized):
    path = folder / (stem + "_daily.csv")
    receipt = json.loads((folder / (stem + ".json")).read_bytes())
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if hashlib.sha256(path.read_bytes()).hexdigest() != receipt["csv_sha256"]:
        raise ValueError("BSM1 daily values SHA-256 mismatch")
    arms = ["feedback_iwa_aeration"] if stem.endswith("iwa_aeration") else ["feedback", "open_loop"]
    days = 128 if stabilized else 14
    check_panel(rows, policy=arms, day_start=map(str, range(days)))
    by_day = {}
    for row in rows:
        day = int(row["day_start"])
        influent = float(row["influent_m3"])
        if influent != by_day.setdefault(day, influent) or int(row["n_minutes"]) != 1440:
            raise ValueError("BSM1 workload mismatch")
    for policy in arms:
        tail = [r for r in rows if r["policy"] == policy and int(r["day_start"]) >= days - 7]
        summary = receipt["test_days_7_to_14" if stabilized else "day_7_to_14"][policy]
        derived = {
            "mean_eqi_kg_pollution_units_per_day": statistics.mean(
                float(r["effluent_quality_index_kg_pollution_units_per_day"]) for r in tail),
            "total_ammonia_violation_minutes": sum(int(r["ammonia_n_above_4_g_m3_minutes"]) for r in tail),
            "pumping_aeration_mixing_kwh_per_m3_effluent": sum(
                float(r[k]) for r in tail for k in ["pumping_kwh", "aeration_kwh", "mixing_kwh"])
                / sum(float(r["effluent_m3"]) for r in tail),
        }
        if any(not math.isclose(summary[key], v, rel_tol=1e-12, abs_tol=1e-12) for key, v in derived.items()):
            raise ValueError(f"{stem}: summary mismatch for {policy}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=HERE / "runs")
    parser.add_argument("--check", action="store_true", help="Compare with the stored public summary")
    parser.add_argument("--check-bsm1", action="store_true", help="Verify all external BSM1 panels")
    args = parser.parse_args()
    if args.check_bsm1:
        check_reference(args.runs, "D24_bsm1", False)
        check_reference(args.runs, "D24_bsm1_stabilized", True)
        check_reference(args.runs, "D24_bsm1_stabilized_iwa_aeration", True)
        print("All three BSM1 workload shapes, hashes and seven-day summaries verified.")
        raise SystemExit(0)
    summary = summarize(args.runs)
    if args.check:
        if summary != json.loads((args.runs / "summary.json").read_bytes()):
            raise SystemExit("Summary mismatch")
        print("All three panel shapes, receipts and summaries verified.")
    else:
        print(json.dumps(summary, indent=2, allow_nan=False))
