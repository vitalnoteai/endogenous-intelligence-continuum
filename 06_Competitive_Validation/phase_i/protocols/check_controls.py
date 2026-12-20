"""Numerical and evidentiary controls. Every measurement generated here is fictitious."""

from copy import deepcopy
import hashlib
import itertools
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from assess import ALLOCATIONS, AUDITS, CATEGORIES, CONDITIONS, assess, file_hash, paired_interval


def digest(label):
    return hashlib.sha256(label.encode()).hexdigest()


def endpoint(category, regimes, margin=1, role="superiority", direction="higher"):
    return {"role": role, "unit": "units", "direction": direction, "regimes": regimes,
            "category": category, "margin": margin, "margin_basis": "software control only",
            "definition": "fictitious independent meter"}


def fixture():
    clusters = {f"unit{i}": digest(f"cluster{i}") for i in range(4)}
    ends = {cat: endpoint(cat, ["own_peak", "equal_load"]) for cat in CATEGORIES}
    ends["reliability"].update(role="protected", margin=0)
    ends["economics"].update(direction="lower")
    ends["sustainable_capacity"] = endpoint("performance", ["own_peak"], 0.5)
    p = {"status": "frozen", "domain": "software control", "claim_scope": "tested_finite_load_grid",
         "claim_basis": "software_control",
         "frozen_at": "2026-01-01T00:00:00Z", "workload": "fixture", "capacity_unit": "units",
         "qualification_definition": "fixture ledger", "power_justification": "four fictitious units",
         "protected_requirements": "fixture availability", "sustainability_justification": "two fixture ticks",
         "independent_unit_definition": "fictional unit", "candidate_build": digest("left"),
         "comparators": {"reference": digest("right")}, "conditions": sorted(CONDITIONS),
         "clusters": clusters, "resources": {k: digest(k) for k in ALLOCATIONS},
         "load_grid": [1, 2, 3], "reserve_floors": {"stock": 1}, "endpoints": ends,
         "recovery_policy": {"restore_within_seconds": 1, "persistence_seconds": 2,
                             "followup_seconds": 3, "minimum_qualified_rate": 1,
                             "ordinary_backlog_ceiling": 1, "backlog_ceiling_basis": "one fictitious in-process job",
                             "downstream_burden_limits": {"external_queue": {"unit": "items", "upper": 0}}},
         "trace": {"minimum_qualified_service_fraction": 1, "full_load_min_fraction": 1,
                   "minimum_duration_seconds": 2, "minimum_intervals": 2, "capacity_unit": "units",
                   "capacity_period_seconds": 1, "reserve_policy": "no_depletion",
                   "quality_constraints": [{"metric_id": "waste", "direction": "upper", "limit": 0}]}}
    docs = {k: {"control": k} for k in AUDITS}
    docs["independence"] = {"evaluator": "independent fixture author", "developers": ["test arm"],
                            "unseen_during_development": True, "independent_clusters_reviewed": True}
    docs["strongest_comparator"] = {"scope": p["workload"], "comparators": p["comparators"],
                                    "contemporary_challengers_reviewed": ["fictional alternative"],
                                    "primary_evidence": ["fictional comparison"], "decision_basis": "fixture"}
    docs["optimization_parity"] = {"comparators": p["comparators"], "candidate_build": p["candidate_build"],
                                   "both_optimized": True, "tuning_budget": p["resources"]["tuning_budget"]}
    docs["measurement_and_service_accounting"] = {"qualification_definition": p["qualification_definition"],
                                                 "endpoints": sorted(ends), "trace_meter_validated": True,
                                                 "duplicate_service_excluded": True,
                                                 "endpoint_observation_basis_by_arm": {
                                                     arm: dict.fromkeys(ends, "software_fixture")
                                                     for arm in ("candidate", "reference")}}
    docs["resource_and_economic_accounting"] = {"resources": p["resources"].copy(), "economic_boundary": "fixture",
                                               "whole_lifecycle_accounting": True, "observed_allocations_verified": True}
    docs["holdout"] = {c: {s: [digest(f"{c}/{s}/{i}") for i in p["load_grid"]] for s in CONDITIONS}
                       for c in clusters}
    blocks = []
    for c, s in itertools.product(clusters, p["conditions"]):
        row = {"condition": s, "cluster": c, "independent_unit_sha256": clusters[c], "comparator": "reference"}
        for arm, passing_load, build in [("candidate", 2, digest("left")), ("reference", 1, digest("right"))]:
            probes = []
            for i in p["load_grid"]:
                met = {k: 10 for k in ends if k != "sustainable_capacity"}
                if arm == "candidate":
                    met.update({k: 8 if k == "economics" else 12 for k in met if k != "reliability"})
                rows = [{"start_s": j, "end_s": j+1, "offered": i, "served": i,
                         "qualified": i if i <= passing_load else 0, "backlog": 0,
                         "reserves": {"stock": 1}, "quality": {"waste": 0}} for j in range(2)]
                followup = [{"start_s": j, "end_s": j+1, "offered": 1, "served": 1, "qualified": 1,
                             "maximum_backlog": 0, "ending_backlog": 0, "minimum_qualified_rate": 1,
                             "minimum_reserves": {"stock": 1}, "maximum_open_restoration_obligations": 0,
                             "maximum_downstream_burdens": {"external_queue": 0}} for j in range(3)]
                probes.append({"metrics": met, "workload_sha256": docs["holdout"][c][s][i-1],
                               "followup": {"origin_s": 2, "intervals": followup},
                               "trace": {"initial_backlog": 0, "initial_reserves": {"stock": 1},
                                         "target_offered_capacity": i, "intervals": rows}})
            row[arm] = {"build": build, "resources": p["resources"].copy(), "probes": probes}
        blocks.append(row)
    docs["raw_manifest"] = {"kind": "control_fixture", "blocks": blocks}
    return p, docs


def run(control):
    p, docs = fixture()
    blocks = docs["raw_manifest"]["blocks"]
    first = blocks[0]["candidate"]
    if control in ("missing_recovery", "missing_saturation", "missing_adaptation"):
        blocks[:] = [b for b in blocks if b["condition"] != control.removeprefix("missing_")]
    bases = docs["measurement_and_service_accounting"]["endpoint_observation_basis_by_arm"]
    if control == "omitted_meter_basis":
        del bases["reference"]["economics"]
    tail = first["probes"][0]["followup"]["intervals"]
    if control == "truncated_followup":
        tail.pop()
    if control == "unmatched_followup":
        tail[0].update(offered=2, served=2, qualified=2)
    if control == "missing_burden_meter":
        tail[1]["maximum_downstream_burdens"].clear()
    if control == "bounded_transient_queue":
        for block in blocks:
            for arm in ("candidate", "reference"):
                for probe in block[arm]["probes"]:
                    tail = probe["followup"]["intervals"]
                    tail[0].update(offered=2, ending_backlog=1, maximum_backlog=1)
                    tail[1].update(offered=0, maximum_backlog=1)
    if control in ("apparent_recovery", "unpaid_restoration", "transferred_burden", "interrupted_persistence"):
        for block in blocks:
            tail = block["candidate"]["probes"][1]["followup"]["intervals"]
            if control == "apparent_recovery":
                tail[1]["minimum_reserves"]["stock"] = 0
            if control == "unpaid_restoration":
                tail[-1]["maximum_open_restoration_obligations"] = 1
            if control == "transferred_burden":
                tail[1]["maximum_downstream_burdens"]["external_queue"] = 1
            if control == "interrupted_persistence":
                tail[1]["minimum_qualified_rate"] = 0
    if control == "control_as_scientific":
        p["claim_basis"] = "computational"
    if control == "real_claim_from_simulation":
        p["claim_basis"] = "real_operation"
        docs["raw_manifest"]["kind"] = "independent_evaluation"
        for arm in bases:
            bases[arm] = dict.fromkeys(bases[arm], "simulated")
    if control == "resource_mismatch": first["resources"]["capital"] = digest("extra capital")
    if control == "subunit_disqualification":
        for block in blocks:
            for rate in [0, 1]:
                amount = block["candidate"]["probes"][rate]["trace"]["intervals"][0]
                amount["qualified"] = amount["qualified"] - 1e-12
    if control == "missing_endpoint": del first["probes"][1]["metrics"]["economics"]
    if control == "missing_high_load": first["probes"].pop()
    if control == "unbounded_upper":
        for r in first["probes"][-1]["trace"]["intervals"]: r["qualified"] = r["served"]
    if control == "duplicate_unit": blocks.append(deepcopy(blocks[0]))
    if control == "wrong_cluster_pair": blocks[0]["independent_unit_sha256"] = digest("different event")
    if control == "wrong_heldout_workload": first["probes"][0]["workload_sha256"] = digest("wrong")
    if control == "training_overlap": docs["independence"]["unseen_during_development"] = False
    if control == "self_evaluation": docs["independence"]["evaluator"] = "test arm"
    if control == "unclosed_backlog": first["probes"][0]["trace"]["intervals"][0]["backlog"] = 1
    if control == "missing_budget": del p["resources"]["energy_budget"]
    if control == "missing_audit": del docs["optimization_parity"]
    if control == "unoptimized": docs["optimization_parity"]["both_optimized"] = False
    if control == "unsupported_comparator": docs["strongest_comparator"]["primary_evidence"] = []
    if control == "unfrozen_plan": p["status"] = "draft"
    if control == "omitted_dimension": del p["endpoints"]["resilience"]
    if control == "leaked_holdout":
        docs["holdout"]["unit1"] = deepcopy(docs["holdout"]["unit0"])
    if control == "economic_boundary": docs["resource_and_economic_accounting"]["whole_lifecycle_accounting"] = False
    if control == "capacity_tie":
        for block in blocks:
            for r in block["candidate"]["probes"][1]["trace"]["intervals"]: r["qualified"] = 0
    if control == "endpoint_margin_boundary": p["endpoints"]["efficiency"]["margin"] = 2
    if control == "protected_regression":
        for block in blocks:
            for q in block["candidate"]["probes"]: q["metrics"]["reliability"] = 9.5
    if control == "wide_paired_interval":
        for block in blocks:
            effect = 1 if block["cluster"] != "unit3" else 6
            for q in block["candidate"]["probes"]: q["metrics"]["efficiency"] = 10 + effect
    if control == "paired_offsets":
        for block in blocks:
            offset = int(block["cluster"][-1]) * 100
            for arm in ["candidate","reference"]:
                for q in block[arm]["probes"]: q["metrics"]["efficiency"] += offset
    with TemporaryDirectory() as tmp:
        local = Path(tmp)
        def save(name, obj):
            path = local / (name + ".json")
            path.write_text(json.dumps(obj, sort_keys=True), encoding="utf-8")
            return path
        p["holdout_sha256"] = file_hash(save("holdout", docs["holdout"]))
        plan = save("plan", p)
        docs["raw_manifest"]["protocol_sha256"] = file_hash(plan)
        audits = {}
        for key, data in docs.items():
            path = save(key, data)
            audits[key] = {"path": path.name, "sha256": file_hash(path)}
        if control == "tampered_measurements":
            save("raw_manifest", {})
        evidence = save("evidence", {"kind": docs["raw_manifest"]["kind"], "protocol_sha256": file_hash(plan),
                                    "evaluation_started_at": "2026-02-01T00:00:00Z", "audits": audits})
        try:
            return assess(plan, evidence)["status"]
        except (KeyError, ValueError, TypeError, OSError, ArithmeticError):
            return "inadmissible"


if __name__ == "__main__":
    groups = {"numerical_gate_passed": ["positive", "paired_offsets", "bounded_transient_queue"],
              "numerical_gate_failed": ["capacity_tie", "endpoint_margin_boundary", "apparent_recovery",
                                        "unpaid_restoration", "transferred_burden", "interrupted_persistence",
                                        "protected_regression", "wide_paired_interval"],
              "inadmissible": ["missing_recovery", "missing_saturation", "missing_adaptation",
                               "truncated_followup", "unmatched_followup", "missing_burden_meter",
                               "omitted_meter_basis", "control_as_scientific", "real_claim_from_simulation",
                               "resource_mismatch", "subunit_disqualification",
                               "missing_endpoint", "missing_high_load", "unbounded_upper", "duplicate_unit",
                               "wrong_cluster_pair", "wrong_heldout_workload", "training_overlap",
                               "self_evaluation", "unclosed_backlog", "missing_budget",
                               "missing_audit", "tampered_measurements", "unoptimized", "unsupported_comparator",
                               "unfrozen_plan", "omitted_dimension", "leaked_holdout", "economic_boundary"]}
    outcomes = {name: run(name) for expected, names in groups.items() for name in names}
    for expected, names in groups.items():
        for name in names:
            if outcomes[name] != expected:
                raise ValueError((name, expected, outcomes[name]))
    mean, lower, upper = paired_interval([2, 4, 6, 8])
    if not (mean == 5 and abs(lower - 0.891479486478) < 1e-8 and abs(upper - 9.108520513522) < 1e-8):
        raise ValueError("paired interval reference failed")
    print(json.dumps({"classification": "synthetic software controls", "controls": outcomes,
                      "paired_interval_reference": [mean, lower, upper]}, indent=2))
