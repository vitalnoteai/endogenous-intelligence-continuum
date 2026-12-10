#!/usr/bin/env python3
"""Recalculate curated construction outputs without proprietary simulators.

This verifies recorded arithmetic and comparisons. It does not execute a
commercial product or independently validate an authored physical model.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CHECKS = []


def check(name, actual, expected, tolerance=1e-9):
    if isinstance(expected, (bool, int, str)):
        passed = actual == expected
    else:
        passed = bool(np.allclose(actual, expected, atol=tolerance, rtol=0))
    CHECKS.append({"name": name, "passed": bool(passed)})
    if not passed:
        raise AssertionError(f"{name}: actual={actual!r}, expected={expected!r}")


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def compiler():
    rows = read_csv(ROOT / "compiler/cases.csv")
    summary = json.loads((ROOT / "compiler/summary.json").read_text())
    index = {(int(r["seed"]), r["family"], r["arm"]): r for r in rows}
    seeds = sorted({int(r["seed"]) for r in rows})
    families = ("access", "burden", "recovery", "joint_shifted")
    arms = ("vectorized_exhaustive", "scalar_exhaustive", "engineering_with_compiler", "engineering_without_compiler_64")
    check("compiler complete unique records", len(index), 512)
    check("compiler independent seed clusters", len(seeds), 32)
    rng = np.random.default_rng(882099)
    resamples = rng.integers(0, len(seeds), size=(20000, len(seeds)))
    exact = 0
    for seed in seeds:
        for family in families:
            a, b = index[seed, family, arms[0]], index[seed, family, arms[1]]
            exact += a["selected"] == b["selected"]
            check(f"compiler {seed}/{family} common selection", a["selected"], b["selected"])
            check(f"compiler {seed}/{family} same held-out utility", float(a["utility"]), float(b["utility"]))
            check(f"compiler {seed}/{family} selected before common test", a["selection_receipt_sha256"], b["selection_receipt_sha256"])
    check("compiler all complete-catalog selections", exact, 128)
    for arm in arms:
        selected = [r for r in rows if r["arm"] == arm]
        for metric in ("utility", "service_fraction", "safe", "feasible", "sustained_recovery", "capital_cost"):
            check(f"compiler {arm} mean {metric}", float(np.mean([float(r[metric]) for r in selected])), summary["means"][arm][metric])
        check(f"compiler {arm} CPU total", sum(float(r["search_cpu_seconds"]) for r in selected), summary["means"][arm]["total_search_cpu_seconds"])
        check(f"compiler {arm} candidate count", sum(int(r["candidate_evaluations"]) for r in selected), summary["means"][arm]["candidate_evaluations"])
        check(f"compiler {arm} balance conservation", max(float(r["max_balance_error"]) for r in selected) < 1e-8, True)
    for comparator in arms[1:]:
        for metric in ("utility", "service_fraction", "feasible", "safe", "sustained_recovery"):
            effects = np.array([np.mean([float(index[s, f, arms[0]][metric]) - float(index[s, f, comparator][metric]) for f in families]) for s in seeds])
            claimed = summary["contrasts"][f"{arms[0]}_minus_{comparator}:{metric}"]
            check(f"compiler {comparator}/{metric} effect", float(effects.mean()), claimed["mean"])
            check(f"compiler {comparator}/{metric} CI", np.quantile(effects[resamples].mean(axis=1), [.025, .975]), claimed["ci95_seed_cluster"])
        treated = np.array([sum(float(index[s, f, arms[0]]["search_cpu_seconds"]) for f in families) for s in seeds])
        control = np.array([sum(float(index[s, f, comparator]["search_cpu_seconds"]) for f in families) for s in seeds])
        check(f"compiler CPU gain {comparator}", float(1-treated.sum()/control.sum()), summary["search_cpu_reduction"][comparator]["fraction_reduction"])
        check(f"compiler CPU gain CI {comparator}", np.quantile(1-treated[resamples].sum(axis=1)/control[resamples].sum(axis=1), [.025,.975]), summary["search_cpu_reduction"][comparator]["ci95_seed_cluster"])
    stress = read_csv(ROOT / "compiler/offered_load_stress.csv")
    check("compiler offered-load cases", len(stress), 2048)
    for factor in (1., 1.25, 1.5, 2.):
        for arm in arms:
            selected = [r for r in stress if r["arm"] == arm and float(r["load_factor"]) == factor]
            reported = summary["peak_sweep"][str(factor)][arm]
            check(f"compiler offered load {factor}/{arm} cases", len(selected), 128)
            check(f"compiler offered load {factor}/{arm} service", float(np.mean([float(r["service_fraction"]) for r in selected])), reported["mean_service_fraction"])
            check(f"compiler offered load {factor}/{arm} feasible", sum(r["feasible"] == "True" for r in selected), reported["feasible_cases"])


def weather_correction():
    folder = ROOT.parent / "results/crop"
    erratum = json.loads((folder / "PHASE2_WEATHER_COVERAGE_ERRATUM.json").read_text())
    years = erratum["complete_coverage_reanalysis_years"]
    rows = [r for r in read_csv(folder / "final_results.csv") if int(r["year"]) in years]
    check("crop complete-coverage record count", len(rows), 105)
    for arm, expected in erratum["complete_coverage_arms_mean_yield_t_ha"].items():
        check(f"crop complete-coverage mean {arm}", float(np.mean([float(r["yield_part_t_ha"]) for r in rows if r["arm"] == arm])), expected)
    for c in erratum["complete_coverage_contrasts"]:
        paired = []
        for year in years:
            a = np.mean([float(r["yield_part_t_ha"]) for r in rows if int(r["year"]) == year and r["arm"] == c["left"]])
            b = np.mean([float(r["yield_part_t_ha"]) for r in rows if int(r["year"]) == year and r["arm"] == c["right"]])
            paired.append(a-b)
        check(f"crop corrected contrast {c['right']}", float(np.mean(paired)), c["mean_yield_difference_t_ha"])
        meta = erratum["bootstrap"]
        draws = np.random.default_rng(meta["seed"]).integers(0, len(years), size=(meta["replicates"], len(years)))
        check(f"crop corrected CI {c['right']}", np.quantile(np.asarray(paired)[draws].mean(axis=1), [.025, .975]), c["ci95"])


def services():
    folder = ROOT / "service_systems/results"
    summary = json.loads((folder / "construction_summary.json").read_text())
    data = read_csv(folder / "datacenter_raw_runs.csv")
    resources = read_csv(folder / "resource_service_raw_runs.csv")
    check("D14 raw run count", len(data), 5760)
    check("D02/D03/D04 raw run count", len(resources), 1440)
    differences = []
    for row in data:
        computed = (float(row["immediate_unserved_node_h"]) < 1e-7
                    and float(row["peak_queue_node_h"]) < 1e-7
                    and float(row["final_ups_kwh"]) >= float(row["initial_ups_kwh"]) - 1e-6
                    and float(row["peak_return_c"]) <= 43. + 1e-7
                    and float(row["maximum_heat_balance_residual_kw"]) < 1e-7
                    and float(row["maximum_battery_balance_residual_kwh"]) < 1e-7
                    and float(row["maximum_electrical_shortfall_kw"]) < 1e-7)
        if computed != (row["full_service_every_interval"] == "True"):
            differences.append((row["seed"], row["design"], row["regime"], row["load_node_equiv"]))
    check("D14 recomputed full-service outcomes", len(differences), 0)
    for arm, expected in (("original_retained_lean", 0), ("constructed_reserve_dispatch", 192), ("constructed_hardware_strong_waterfill", 192)):
        group = [r for r in data if r["design"] == arm and float(r["load_node_equiv"]) == 64.]
        check(f"D14 64-node {arm} cases", len(group), 192)
        check(f"D14 64-node {arm} passes", sum(r["full_service_every_interval"] == "True" for r in group), expected)
    paired = read_csv(folder / "datacenter_same_hardware_paired.csv")
    index = {(r["seed"], r["regime"], r["design"]): r for r in data if float(r["load_node_equiv"]) == 64.}
    for r in paired:
        key = (r["seed"], r["regime"])
        check(f"D14 paired candidate {key}", float(r["constructed_input_kwh"]), float(index[*key, "constructed_reserve_dispatch"]["metered_grid_input_kwh"]))
        check(f"D14 paired reference {key}", float(r["matched_input_kwh"]), float(index[*key, "constructed_hardware_strong_waterfill"]["metered_grid_input_kwh"]))
    meta = summary["d14_64_same_hardware_energy_bootstrap"]
    seeds = sorted({int(r["seed"]) for r in paired})
    a = np.array([sum(float(r["constructed_input_kwh"]) for r in paired if int(r["seed"]) == s) for s in seeds])
    b = np.array([sum(float(r["matched_input_kwh"]) for r in paired if int(r["seed"]) == s) for s in seeds])
    draws = np.random.default_rng(meta["rng_seed"]).integers(0, len(seeds), size=(meta["replicates"], len(seeds)))
    check("D14 same-hardware energy reduction", float(100*(1-a.sum()/b.sum())), summary["d14_64_same_hardware_input_energy_reduction_pct"])
    check("D14 same-hardware energy CI", 100*np.quantile(1-a[draws].sum(axis=1)/b[draws].sum(axis=1), [.025, .975]), summary["d14_64_same_hardware_energy_reduction_seed_cluster_ci95_pct"])
    differences = []
    for row in resources:
        computed = (float(row["immediate_service_deficit"]) < 1e-7
                    and float(row["peak_queue"]) < 1e-7
                    and float(row["final_reserve"]) >= float(row["initial_reserve"]) - 1e-7
                    and float(row["maximum_conservation_residual"]) < 1e-7)
        if computed != (row["full_service_every_interval"] == "True"):
            differences.append((row["domain"], row["seed"], row["load_scale"], row["arm"]))
    check("D02/D03/D04 recomputed full-service outcomes", len(differences), 0)
    for domain in ("D02", "D03", "D04"):
        for scale in (1., 1.1):
            for arm, expected in (("constructed_resources", 40), ("original_resources", 0)):
                group = [r for r in resources if r["domain"] == domain and float(r["load_scale"]) == scale and r["arm"] == arm]
                check(f"{domain} {scale}/{arm} count", len(group), 40)
                check(f"{domain} {scale}/{arm} passes", sum(r["full_service_every_interval"] == "True" for r in group), expected)


def battery():
    folder = ROOT / "battery/results"
    rows = [json.loads(line) for line in (folder / "raw_runs.jsonl").read_text().splitlines()]
    summary = json.loads((folder / "summary.json").read_text())
    check("battery fresh service cases", len(rows), 384)
    check("battery all recorded guards pass", sum(all(r["guards"].values()) for r in rows), 384)
    check("battery service record uniqueness", len({(r["candidate"], r["seed"], r["scenario"], r["envelope"]) for r in rows}), 384)
    for i, r in enumerate(rows):
        check(f"battery {i} net RTE", r["net_output_kWh"] / r["grid_input_kWh"], r["net_meter_rte"])
        check(f"battery {i} DC RTE", r["pcs_dc_discharge_kWh"] / r["pcs_dc_charge_kWh"], r["battery_dc_rte_excluding_auxiliaries"])
        check(f"battery {i} useful load", r["unserved_kWh"] < 1e-7, True)
        check(f"battery {i} energy conservation", abs(r["whole_run_energy_residual_kWh"]) < 1e-7, True)
        check(f"battery {i} daily charge restoration", all(abs(d["end_energy_change_kWh"]) < 1e-6 for d in r["daily_cycles"]), True)
    for group in summary["groups"]:
        rr = [r for r in rows if r["candidate"] == group["candidate"] and r["envelope"] == group["envelope"]]
        label = group["candidate"] + "/" + group["envelope"]
        check(f"battery group {label} count", len(rr), group["n"])
        check(f"battery group {label} RTE range", [min(r["net_meter_rte"] for r in rr), max(r["net_meter_rte"] for r in rr)], group["net_RTE_range"])
    peaks = [json.loads(line) for line in (folder / "peak_runs.jsonl").read_text().splitlines()]
    check("battery peak brackets", len(peaks), 48)
    check("battery actual peak trials", sum(len(p["tested"]) for p in peaks), 480)
    for i, p in enumerate(peaks):
        check(f"battery peak {i} passing witness exists", any(t["passed"] and t["net_kW"] == p["passing_net_kW"] for t in p["tested"]), True)
        check(f"battery peak {i} failing witness exists", any(not t["passed"] and t["net_kW"] == p["failing_net_kW"] for t in p["tested"]), True)
        check(f"battery peak {i} bracket width", p["failing_net_kW"] - p["passing_net_kW"], p["bracket_width_kW"])
    assemblies = json.loads((folder / "assembly_runs.json").read_text())
    check("battery assembly cases", len(assemblies), 48)
    for i, a in enumerate(assemblies):
        rr = [r for r in rows if r["candidate"] == "Direct480" and r["scenario"] == a["scenario"] and r["envelope"] == a["envelope"] and r["seed"] in a["block_seeds"]]
        check(f"battery assembly {i} constituent count", len(rr), 4)
        out = sum(r["net_output_kWh"] for r in rr) * .9995 - .05 * 12
        incoming = (sum(r["grid_input_kWh"] for r in rr) + .05 * 60) / .9995
        check(f"battery assembly {i} counted site output", out, a["site_net_output_kWh"])
        check(f"battery assembly {i} counted site input", incoming, a["site_grid_input_kWh"])
        check(f"battery assembly {i} metered RTE", out / incoming, a["net_RTE"])
        check(f"battery assembly {i} daily duty", out / 3, 4000.)


def crop():
    folder = ROOT / "crop"
    rows = read_csv(folder / "final_case_results.csv")
    summary = json.loads((folder / "final_frozen/summary.json").read_text())
    protocol = json.loads((folder / "final_frozen/protocol.json").read_text())
    records = [json.loads(s) for s in (folder / "final_frozen/rows.jsonl").read_text().splitlines()]
    check("crop final case count", len(rows), 180)
    check("crop full final records", len(records), 180)
    check("crop physical guards", all(all(r["guardrails"].values()) for r in records), True)
    index = {(r["arm"], int(r["year"]), r["soil"]): r for r in rows}
    check("crop unique final cases", len(index), 180)
    for arm, means in summary["means"].items():
        selected = [r for r in rows if r["arm"] == arm]
        for metric in ("yield_part_t_ha", "gross_irrigation_mm", "planning_rollouts"):
            check(f"crop {arm} mean {metric}", float(np.mean([float(r[metric]) for r in selected])), means[metric])
    additional = json.loads((folder / "SECONDARY_PHASE2_COMPARISON.json").read_text())
    comparisons = summary["comparisons"] + [{"name": "secondary_phase2_reference", **additional}]
    for c in comparisons:
        for metric in ("yield_part_t_ha", "gross_irrigation_mm"):
            values = np.array([np.mean([float(index[c["left"], y, s][metric]) - float(index[c["right"], y, s][metric]) for s in protocol["soils"]]) for y in protocol["unused_final_years"]])
            draws = np.random.default_rng(protocol["statistics"]["seed"]).choice(values, size=(protocol["statistics"]["bootstrap_repetitions"], len(values)), replace=True).mean(axis=1)
            reported = c["contrasts"][metric]
            check(f"crop {c['name']}/{metric} effect", float(values.mean()), reported["mean"])
            check(f"crop {c['name']}/{metric} CI", np.quantile(draws, [.025,.975]), reported["ci95_two_sided"])
            check(f"crop {c['name']}/{metric} lower", float(np.quantile(draws, .05)), reported["lower_one_sided_95"])
            check(f"crop {c['name']}/{metric} upper", float(np.quantile(draws, .95)), reported["upper_one_sided_95"])
        expected = c["contrasts"]["yield_part_t_ha"]["lower_one_sided_95"] > .1 and c["contrasts"]["gross_irrigation_mm"]["upper_one_sided_95"] < 5
        actual = c.get("qualified_original_margin", c.get("meets_original_numerical_gate_as_secondary"))
        check(f"crop {c['name']} original practical margin", actual, expected)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    compiler(); weather_correction(); services(); battery(); crop()
    receipt = {"passed": True, "checks": len(CHECKS), "results": CHECKS,
               "scope": "Curated arithmetic reproduction only; no physical or commercial system reexecution"}
    if args.output:
        args.output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"passed": True, "checks": len(CHECKS)}))


if __name__ == "__main__":
    main()
