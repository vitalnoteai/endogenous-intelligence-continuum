"""Build or verify the Phase 1 evidence index and its public arithmetic checks."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parent
ROOT = VALIDATION.parent
IDS = [f"D{i:02}" for i in range(1, 31)]
EVIDENCE = {
    "D02": [("competition/d02_mlperf_frontier.json", "published hardware measurements, primary logs checked")],
    "D04": [("competition/d04_epanet_net3.json", "external hydraulic simulation")],
    "D05": [("reservoir/published_runs.json", "publisher's archived reservoir simulations"),
            ("reservoir/dss_review.json", "recalculated from archived DSS time series"),
            ("reservoir/execution_attempt.json", "two local engine attempts without a fresh hydrograph")],
    "D06": [("source/runs/D06.json", "native decisions, historical laboratory strengths, estimated costs"),
            ("materials/results.json", "executed predictive models on historical laboratory measurements")],
    "D07": [("source/runs/D07.json", "native hospital simulation and estimated financial outcomes")],
    "D13": [("experiments/d13/run-02/summary.json", "measured solver calls, static simulated dispatch"),
            ("experiments/d13/retry-01/summary.json", "exploratory measured solver calls")],
    "D17": [("manufacturing/reference.json", "verified published schedules, analytical bounds and local FT06 solve")],
    "D20": [("traffic/stock/summary.json", "external simulations through the stock RESCO environment"),
            ("traffic/prefix/summary.json", "additional replay of intersection signal states and vehicle trajectories"),
            ("traffic/results/summary.json", "diagnostic replay of distributed route XML before stock preprocessing")],
    "D21": [("rail/reference.json", "recomputed objective and feasibility of published schedules")],
    "D24": [("source/runs/D24.json", "native wastewater simulation and estimated costs"),
            ("source/runs/D24_bsm1.json", "external wastewater simulation under package initializer"),
            ("source/runs/D24_bsm1_stabilized.json", "stabilized external reference, default feedback and open loop"),
            ("source/runs/D24_bsm1_stabilized_iwa_aeration.json", "stabilized external reference, IWA aeration setting")],
    "D25": [("experiments/d25/run-01/summary.json", "native crop simulation and estimated costs"),
            ("experiments/d25/fao-02/summary.json", "external crop simulation, reconstructed control rule")],
    "D28": [("telecom/results/summary.json", "two solver implementations on simulated resource graphs"),
            ("telecom/results/site_capacity.json", "analytical capacity violation in simulated traffic flows")],
    "D29": [("service_availability/results/runs.csv", "native service simulation and estimated operating expense")],
    "D30": [("settlement/results/summary.json", "native settlement simulation and estimated monetary losses"),
            ("settlement/outage.json", "native fault-injection trace with synthetic payments")],
}


def read_json(path):
    return json.loads(path.read_bytes())


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_research(ontology_root):
    basis = read_json(HERE / "research_basis.json")
    originals = read_json(VALIDATION / "provenance/repository_baseline.json")["baseline_source_sha256"]
    for rel, expected in originals.items():
        require(hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected, f"Original source differs: {rel}")
    if ontology_root is None:
        return
    record = basis["canonical_ontology"]
    semantic = ontology_root / record["payload"]
    rendered = ontology_root / record["readable_rendering"]
    for path, field in ((semantic, "sha256"), (rendered, "readable_rendering_sha256")):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == record[field], f"Ontology bytes differ: {path.name}")
    doc = read_json(semantic)
    require(doc == read_json(rendered) and doc["object_id"] == record["object_id"], "Semantic rendering differs")
    require(all(len(doc[key]) == n for key, n in record["counts"].items()), "Ontology count differs")
    predicates = {r["id"]: r["name"] for r in doc["predicates"]}
    require(all(predicates[k] == v for k, v in record["relevant_predicates"].items()), "Ontology predicate differs")


def audit_service():
    folder = HERE / "service_availability"
    protocol = read_json(folder / "protocol.json")
    required = set(itertools.product(protocol["seeds"], protocol["loads"], protocol["profiles"], protocol["designs"]))

    def key(row):
        return int(row["seed"]), float(row["load"]), row["profile"], row["design"]

    hours = defaultdict(list)
    with gzip.open(folder / "results/hours.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            hours[key(r)].append((int(r["hour"]), float(r["availability"]), float(r["queue"])))
    rows = read_csv(folder / "results/runs.csv")
    require(len(rows) == len(required) and {key(r) for r in rows} == required == hours.keys(), "D29 case coverage")
    for r in rows:
        trace = hours[key(r)]
        require([v[0] for v in trace] == list(range(protocol["hours"])), "D29 incomplete timeline")
        require(all(0 <= availability <= 1 and queue >= 0 for _, availability, queue in trace), "D29 trace range")
        availability = statistics.mean(v[1] for v in trace)
        backlog = trace[-1][2]
        restore = None
        if r["profile"] == "hardware_outage":
            restore = next((i+6 for i in range(19) if all(v[1] >= .99 for v in trace[143+i:149+i])), None)
        passed = availability >= .99 and backlog <= 1 and (r["profile"] == "normal" or restore is not None)
        require(math.isclose(availability, float(r["availability"]), abs_tol=1e-12)
                and backlog == float(r["terminal_queue"]) and r["all_gates"] == str(passed)
                and r["restore_evidence_h"] == ("" if restore is None else str(restore)), "D29 outcome mismatch")
    return len(rows)


def audit_materials():
    data = read_json(HERE / "materials/results.json")
    lab = {r["source_row"]: r for r in data["test_predictions"]}
    require(len(lab) == len(data["test_predictions"]) == data["train_validation_test_rows"][2], "D06 test identities")
    original = {int(r["episode"]): r for r in read_csv(HERE / "source/runs/D06.csv") if r["policy"] == "bcso_recovery"}
    for name, rows in data["recipe_decisions"].items():
        require(len(rows) == len(original) == 120 and {r["episode"] for r in rows} == original.keys(), "D06 pools")
        selected = [r for r in rows if r["selected"]]
        for r in selected:
            strength = lab[r["source_row"]]["lab_mpa"]
            require(strength == r["observed_strength_mpa"] and (strength >= r["target_mpa"]) == r["meets_target"],
                    "D06 wrong held-out label")
            if name == "native":
                require(int(original[r["episode"]]["source_row"]) == r["source_row"], "D06 native selection differs")
        summary = data["summary"][name]
        mae = statistics.mean(abs(r[name + "_mpa"] - r["lab_mpa"]) for r in lab.values())
        require(math.isclose(mae, summary["mae_mpa"]) and len(selected) == summary["recipes_selected"]
                and sum(r["meets_target"] for r in selected) == summary["target_met"], "D06 estimator summary")


def audit_settlement_rows(rows):
    panels = defaultdict(list)
    for row in rows:
        require(row["total_money_conserved"] and not row["negative_balances"] and not row["duplicate_finality"],
                "D30 ledger integrity failed")
        require(row["legitimate_finalized"] == row["settled"] - row["fraud_settled"]
                and row["terminal_backlog"] == row["unsettled"], "D30 transaction counts differ")
        cost = row["model_fixed_cost_usd"] + row["settlement_cost_usd"] + row["fraud_loss_usd"]
        require(math.isclose(cost, row["estimated_total_cost_usd"], rel_tol=0, abs_tol=1e-6), "D30 money units")
        panels[row["seed"], row["scenario"]].append(row)
    for panel in panels.values():
        require(len(panel) == 4 and len({(r["architecture"], r["signal"]) for r in panel}) == 4, "D30 missing arm")
        require(len({(r["workload_sha256"], r["created"], r["fraud_total"], r["gross_usd"]) for r in panel}) == 1,
                "D30 unmatched input")


def audit_reservoir():
    published = read_json(HERE / "reservoir/published_runs.json")
    dss = read_json(HERE / "reservoir/dss_review.json")
    require(published["dss_sha256"] == dss["input_dss_sha256"], "D05 DSS source differs")
    parts = defaultdict(list)
    for row in dss["rows"]:
        alternative = row["path"].strip("/").split("/")[-1]
        parts[alternative].append(row)
    require(set(parts) == {row["alternative"] for row in published["rows"]}, "D05 alternatives differ")
    for row in published["rows"]:
        series = parts[row["alternative"]]
        samples = sum(r["samples"] for r in series)
        require(samples == row["hourly_observations_including_lookback"], "D05 sample count differs")
        estimates = {"mean_cfs": sum(r["sum_cfs_samples"] for r in series) / samples,
                     "min_cfs": min(r["min_cfs"] for r in series), "max_cfs": max(r["max_cfs"] for r in series)}
        require(all(math.isclose(v, row[k], rel_tol=1e-11) for k, v in estimates.items()), "D05 flow differs")


def audit_physenic():
    folder = HERE / "physenic"
    record = read_json(folder / "causal/results.json")
    historical = read_json(ROOT / "03_Data/EIC/causal_discovery_validation.json")
    canonical = json.dumps(historical, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    require(record["complete_structured_result_equal"] and record["summary"] == historical["summary"]
            and record["measured_object_sha256"] == hashlib.sha256(canonical).hexdigest(), "Causal replay differs")
    require(len(record["trials"]) == 40 and all(all(t[k] == old[k] for k in t)
            for t, old in zip(record["trials"], historical["trials"], strict=True)), "Causal trial differs")
    control_path = HERE / "physenic_control/result/native.json"
    control_public = ROOT / "03_Data/EIC/unified_comparison.json"
    require(read_json(control_path) == read_json(control_public), "Native controller outputs differ")
    require(control_path.read_bytes() == (HERE / "physenic_control/source_only/native.json").read_bytes(),
            "Independent source-only controller replay differs")
    ground = read_json(folder / "grounding.json")
    require(ground["complete_equality_excluding_timestamp"] and ground["actual_canonical_sha256"]
            == ground["archived_canonical_sha256"] and len(ground["results"]) == ground["case_count"]
            and sum(bool(r["pass"]) for r in ground["results"]) == ground["native_passed"], "Grounding replay differs")
    comparison = folder / "comparison"
    panel = read_json(comparison / "results.json")
    costs = read_json(comparison / "prediction_counts.json")
    require(costs["panel_sha256"] == hashlib.sha256((comparison / "results.json").read_bytes()).hexdigest(),
            "Predictor counts reference a different panel")
    labels = {r["case_id"]: r["ground_truth_pair"] for r in panel["scoring_labels"]}
    decisions = {r["case_id"]: r for r in panel["decisions"]}
    calls = {r["case_id"]: r for r in costs["cases"]}
    require(len(labels) == 64 and labels.keys() == decisions.keys() == calls.keys(), "Unmatched causal cases")
    for arm in ("native", "reference"):
        correct = sum(row[arm]["pair"] == labels[case] for case, row in decisions.items())
        require(correct == panel["summary"]["metrics"][arm]["correct"], "Causal comparison total differs")
        require(sum(r[arm + "_calls"] for r in calls.values()) == costs[arm + "_total"], "Work count differs")
    require(all(row["reference"]["released_prediction_calls"] == calls[case]["reference_calls"]
                for case, row in decisions.items()), "Reference work differs")


def verify_additional_panels():
    for script, args in [
        ("competition/check_comparisons.py", []),
        ("recursive/check_results.py", []),
        ("source/summarize_runs.py", ["--check"]),
        ("source/summarize_runs.py", ["--check-bsm1"]),
        ("settlement/run.py", [str(HERE / "settlement/results"), "--verify"]),
        ("telecom/compare.py", [str(HERE / "telecom/results")]),
        ("telecom/check_site_capacity.py", []),
        ("traffic/run.py", [str(HERE / "traffic/stock")]),
    ]:
        p = subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True)
        require(p.returncode == 0, f"{script}\n{p.stdout}\n{p.stderr}")
    audit_service()
    audit_reservoir()
    audit_physenic()
    audit_materials()
    audit_settlement_rows([r for path in sorted((HERE / "settlement/results").glob("seed_*.json")) for r in read_json(path)])
    stages = read_csv(HERE / "telecom/results/stages.csv")
    counts = Counter((r["design"], r["event"], r["seed"], r["hour"]) for r in stages)
    require(len(counts) == 432 and set(counts.values()) == {4}, "D28 class-stage coverage")
    d24 = HERE / "source/runs"
    require(hashlib.sha256((d24 / "D24_bsm1_daily.csv").read_bytes()).hexdigest()
            == read_json(d24 / "D24_bsm1.json")["csv_sha256"], "D24 external trace differs")
    crop = read_json(HERE / "experiments/d25/run-01/summary.json")
    require(crop["rows"] == 336 and crop["fields_compared"] == 16128 and not crop["field_mismatches"],
            "D25 archived agreement differs")


def build():
    atlas = {r["domain_id"]: r for r in read_csv(ROOT / "03_Data/Thirty_Domain_Atlas.csv")}
    sources = read_json(HERE / "source/source_map.json")["rows"]
    contracts = read_json(VALIDATION / "peak_validation/domain_contracts.json")["domains"]
    review = read_json(HERE / "competition/match_review.json")
    source = {r["domain_id"]: r for r in sources}
    contract = {r["domain_id"]: r for r in contracts}
    require(len(sources) == len(contracts) == len(IDS) and set(IDS) == source.keys() == contract.keys()
            == atlas.keys() == review["domain_reviews"].keys(), "Atlas join incomplete")
    domains = []
    for did in IDS:
        evidence = EVIDENCE.get(did, [])
        require(all((HERE / p).is_file() for p, _ in evidence), f"{did} missing linked evidence")
        s, c = source[did], contract[did]
        domains.append({
            "id": did, "system": s["domain"], "registered_archive": s["registered_archive"],
            "kernel_sha256": s["registered_kernel_sha256"],
            "native_kernel_verified_locally": bool(s["verified_source_locations"]),
            "historical_primary": atlas[did]["primary_modeled_result_from_table_5"],
            "historical_secondary": atlas[did]["secondary_result_or_comparator_from_table_5"],
            "historical_evidence_type": atlas[did]["data_type"],
            "named_candidates": [v["product_name"] for v in c["comparators"]],
            "proposed_capacity_unit": c["capacity_unit"], "proposed_duration_s": c["minimum_duration_seconds"],
            "whole_system_contract": c["contract_status"],
            "matching_work_remaining": review["domain_reviews"][did],
            "new_evidence": [{"path": path, "kind": kind} for path, kind in evidence],
        })
    frozen = sum(c["contract_status"] == "FROZEN_FOR_EXECUTION" for c in contracts)
    require(frozen == 0, "Review later sealed contracts before using this historical checkpoint")
    return {
        "checkpoint_date": "2026-12-10", "phase": 1, "phase1_exit_satisfied": False,
        "registered_systems": len(domains), "registered_comparator_candidates": sum(len(d["named_candidates"]) for d in domains),
        "frozen_whole_system_contracts": frozen, "demonstrated_whole_system_wins": 0,
        "source_identity_count": len(source), "verified_local_kernel_count": sum(bool(r["verified_source_locations"]) for r in sources),
        "missing_local_kernel_ids": [d["id"] for d in domains if not d["native_kernel_verified_locally"]],
        "source_locator": "source/source_map.json", "contract_definitions": "../peak_validation/domain_contracts.json",
        "reference_context": "../public_comparison_register.json", "new_external_evidence": "competition/match_review.json",
        "research_basis": "research_basis.json", "separate_recursive_inventor": "recursive/results.json",
        "original_physenic": {
            "source_identity": "source/related_search.json", "causal_archival_replay": "physenic/causal/results.json",
            "controller_archival_replay": "physenic_control/result/receipt.json",
            "controller_source_only_replay": "physenic_control/source_only/receipt.json",
            "literal_seed_audit": "physenic/causal/seed_audit.json", "grounding_replay": "physenic/grounding.json",
            "additional_causal_comparison": "physenic/comparison/results.json",
            "predictor_work": "physenic/comparison/prediction_counts.json"
        },
        "local_protocol_commits_before_execution": {
            "materials/protocol.json": "e85b846f62be12a5456143da53f459d6a5a9c7c1",
            "physenic/comparison/protocol.json": "cf7b568e94b47ebb7347f5032633edb6b62ca053",
            "physenic/causal/protocol.json": "adb9e672e157e299cf3e1ee95b8144476178a22a",
            "recursive/protocol.json": "bb56795eef752c936aaf0e8d46fb40a69e611ccc",
            "telecom/protocol.json": "74abeef41b092a2b01db809ddd5088de5b8b2bd1",
            "service_availability/protocol.json": "ac76cb64f9f3c7736ed9c1a90f76c9106b0a2e5d",
            "settlement/protocol.json": "ff44a209bc7ae08c7421cabcbbb2e8f5c871886a",
        },
        "resumption": [
            "Resolve the missing native kernel IDs using the archive and member hashes in the source map.",
            "For each whole-system claim, obtain evidence of task leadership, matched versions, replayable workloads, physical and economic constraints, and comparator access or an independently witnessed run.",
            "Resolve the full-service quality ceiling under the original mandate before sealing any product-level claim. All development and product-qualification outcomes remain separate."
        ], "domains": domains,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the derived checkpoint")
    parser.add_argument("--ontology-root", type=Path, help="Also verify the two separately held canonical ontology files")
    args = parser.parse_args()
    checkpoint = build()
    verify_research(args.ontology_root)
    verify_additional_panels()
    path = HERE / "checkpoint.json"
    if args.write:
        path.write_bytes((json.dumps(checkpoint, indent=2, ensure_ascii=False) + "\n").encode())
    else:
        require(read_json(path) == checkpoint, "Checkpoint differs from source records")
    print(f"Phase 1 checkpoint verified for {len(IDS)} systems. Whole-system qualification remains open.")
