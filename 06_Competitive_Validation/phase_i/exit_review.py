"""Join authentication, causal evidence, resource accounts and comparator requirements by system."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_bytes())


def by_domain(rows, key="domain"):
    indexed = {row[key]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError("Repeated domain in joined evidence")
    return indexed


def review(records):
    historical = by_domain(records)
    ledger = read("resource_accounting/ledger.json")
    accounts = by_domain(ledger["domains"])
    bindings = by_domain(read("causal_bindings/results.json")["domains"])
    contracts = by_domain(read("matched_tests/whole_system_gaps.json")["rows"], "domain_id")
    designs = by_domain(read("protocols/domains.json")["domains"], "id")
    limits = by_domain(read("native_limits/results.json")["domains"], "domain_id")
    cases = read("causal_experiments/findings.json")["domains"]
    dependencies = read("resource_dependencies/summary.json")
    runtime = read("resource_dependencies/runtime/summary.json")
    if runtime["dependency_payload_sha256"] != dependencies["payload_sha256"]:
        raise ValueError("Runtime observation uses another dependency index")
    executed = by_domain(runtime["domains"])
    calls = read("resource_dependencies/observed/findings.json")
    witnesses = by_domain(calls["domains"])
    scope = read("causal_bindings/paired_scope.json")
    lineage = read("mechanisms/lineage.json")
    equations = [s["id"] for doc in lineage["documents"].values() for s in doc["sections"]]
    paired = by_domain(scope["domains"])
    transplant = read("matched_tests/d12_transport/scope.json")
    domains = set(historical)
    if len(domains) != 30 or any(set(source) != domains for source in
                                 (accounts, bindings, contracts, designs, limits, executed, witnesses, paired)):
        raise ValueError("Per-domain exit evidence is missing")
    opposing = {d for d, r in historical.items() if r["mechanism_diagnostic"]["opposing_directions_in_this_pair"]}
    followups = {d for d, r in historical.items() if r["registered_followup_diagnostic"]}
    if opposing != set(cases) | followups or set(cases) & followups:
        raise ValueError("Opposing endpoints and targeted diagnostic coverage differ")

    artifacts = ["resource_accounting/ledger.json", "resource_dependencies/summary.json",
                 "causal_bindings/results.json", "causal_experiments/findings.json",
                 "matched_tests/whole_system_gaps.json", "native_limits/results.json",
                 "resource_dependencies/runtime/summary.json", "protocols/domains.json"]
    specific = {
        "D01": ["protocols/transfer/protocol.json"],
        "D05": ["matched_tests/d05_ressim/fresh.json", "field_anchors/observations.json.gz"],
        "D06": ["protocols/reference_contract/protocol.json"],
        "D11": ["protocols/d11_hba1c_margin.json"],
        "D12": ["matched_tests/d12_transport/scope.json", "resource_accounting/price_controls/results.json"],
        "D13": ["matched_tests/d13/protocol.json", "matched_tests/d13/certificate.json"],
        "D15": ["protocols/access/pysam_battery/input_power_measured/result.json"],
        "D22": ["resource_accounting/price_controls/results.json"],
        "D23": ["input_matches/remaining/d23/protocol.json", "input_matches/remaining/d23/findings.json"],
        "D24": ["field_anchors/observations.json.gz"],
    }
    artifacts.extend(["resource_dependencies/observed/findings.json", "causal_bindings/paired_scope.json",
                      "mechanisms/registry.json", "mechanisms/lineage.json"])
    for ids, path in [
        ("D01 D03 D04", "mechanisms/reuse/results.json"),
        ("D02 D03 D04", "mechanisms/results.json"),
        ("D02 D03 D04", "mechanisms/reachability/results.json"),
        ("D02 D03 D04", "matched_tests/reserve_dispatch/findings.json"),
        ("D02 D03 D04", "matched_tests/reserve_dispatch/feasibility/results.json"),
        ("D05", "matched_tests/d05_nile/summary.json"),
        ("D05", "matched_tests/d05_frontier/summary.json"),
        ("D05 D24", "field_costs/results.json"),
        ("D06", "matched_tests/d06_predictions/certificate.json"),
        ("D14", "cooling/results.json"),
        ("D15", "matched_tests/d15_transfer/summary.json"),
        ("D16", "fab_balance/results.json"),
        ("D17 D23", "obligation_clearance/findings.json"),
        ("D21", "freight/findings.json"),
        ("D24", "field_costs/d24_mechanism/results.json"),
        ("D25", "water_timing/results.json"),
        ("D25", "water_timing/transfer/results.json"),
        ("D25", "water_timing/stage/results.json"),
        ("D28 D30", "causal_followup/findings.json"),
        ("D30", "causal_followup/d30_timing/findings.json"),
    ]:
        for domain in ids.split():
            specific.setdefault(domain, []).append(path)
    rows = []
    distinct_streams = 0
    changed_streams = 0
    observed_domains = 0
    shared_workloads = 0
    for d, record in historical.items():
        acc, binding, contract, limit = accounts[d], bindings[d], contracts[d], limits[d]
        if (paired[d]["BCSOR:024_original"] != binding["profile"]["BCSOR:024"]
                or len(witnesses[d]["meters"]) != acc["meter_count"]):
            raise ValueError(d + " conditional evidence differs from the source panel")
        if (binding["kernel_sha256"] != record["kernel_sha256"]
                or limit["registered_kernel_sha256"] != record["kernel_sha256"]
                or limit["source_archive_sha256"] != record["archive_sha256"]
                or acc["native_case"] != record["native_case_receipt"]
                or contract["registered_targets"] != record["competitor_candidates"]
                or contract["whole_system_frozen"] != record["whole_system_protocol_frozen"]):
            raise ValueError(d + " source, fixture or historical protocol differs")
        links = [record["native_case_receipt"], "resource_accounting/" + acc["reading"], *specific.get(d, [])]
        projections = [f"input_matches/{base}records/{d}.json" for base in ("", "remaining/")]
        present = [name for name in projections if (HERE / name).is_file()]
        common = binding["common_exogenous_input_sha256"]
        if len(present) + bool(common) != 1:
            raise ValueError(d + " expected one primary input evidence record")
        if common:
            inputs = {"original_common_exogenous_input_sha256": common}
            shared_workloads += 1
        else:
            observation, = present
            observed = read(observation)
            if (observed["kernel_sha256"] != record["kernel_sha256"]
                    or observed["source_fixture"] != record["native_case_receipt"]):
                raise ValueError(d + " native input observer source mismatch")
            streams = observed["streams"]
            difference_key = "changed_positions" if "remaining/" in observation else "positions_differing"
            changed = [name for name, stream in streams.items() if stream[difference_key]]
            inputs = {"observed_streams": list(streams), "streams_changed_between_arms": changed}
            distinct_streams += len(streams)
            changed_streams += len(changed)
            observed_domains += 1
            links.append(observation)
        diagnostic = None
        if d in cases:
            diagnostic = {"result": "causal_experiments/findings.json", "native_runs": cases[d]["native_cells"],
                          "trace_rows": cases[d]["trace_rows"]}
        elif d in followups:
            diagnostic = {"result": record["registered_followup_diagnostic"]["result"]["path"]}
        if diagnostic:
            links.append(diagnostic["result"])
        artifacts.extend(links)
        rows.append({
            "domain": d, "system": record["name"], "causal_intervention": binding["intervention"],
            "directional_proposition_falsifier": binding["falsifier"],
            "causal_relation_on_original_input_evidence": binding["profile"]["BCSOR:024"],
            "conditional_model_contrast": paired[d],
            "observed_resource_dependencies": witnesses[d],
            "mediation_on_original_input_evidence": binding["BCSOR:026_mediation"],
            "targeted_opposing_endpoint_diagnostic": diagnostic, "native_input_observations": inputs,
            "resource_boundary": acc["operating_boundary"], "native_resource_accounts": acc["native_accounts"],
            "meters": acc["meter_count"], "reading": "resource_accounting/" + acc["reading"],
            "meter_function_executed_positions": {key: executed[d][key] for key in
                                                  ("reference_only_positions", "probe_only_positions")},
            "required_field_resource_evidence": acc["needs_field_evidence"],
            "reserve_evidence_needed": binding["missing_reserve_evidence"],
            "outstanding_obligations_to_measure": binding["missing_obligation_evidence"],
            "protected_condition_to_measure": binding["missing_safety_evidence"],
            "tested_source_rule": {key: limit[key] for key in
                                   ("quantity", "value", "unit", "classification", "applicability",
                                    "outstanding_field_evidence")},
            "historical_comparator_candidates": contract["registered_targets"],
            "current_comparator_candidates": ([c["candidate"] for c in transplant["applicable_comparators"]]
                                               if d == "D12" else contract["registered_targets"]),
            "build_or_configuration_needed": contract["required_build_and_access"],
            "matched_workload_needed": contract["matched_independent_inputs_needed"],
            "economic_boundary_needed": contract["required_economic_boundary"],
            "strongest_reference_evidence_needed": contract["reference_strength_evidence_needed"],
            "historical_endpoint_design": {key: designs[d][key] for key in ("capacity_definition_candidate",
                                           "competitive_endpoint_candidate", "protected_endpoint_candidates")},
            "practical_margin_gap": contract["margin_gap"], "supporting_receipts": links,
            "whole_system_protocol_frozen": contract["whole_system_frozen"],
            "whole_system_independently_qualified": contract["whole_system_accepted"],
        })
    if (sum(row["meters"] for row in rows) != ledger["domain_meter_bindings"]
            or ledger["domain_meter_bindings"] != dependencies["domain_meter_bindings"]):
        raise ValueError("Domain resource readings differ from the dependency inventory")
    return {
        "phase_I_exit": "open", "systems": len(rows), "opposing_endpoint_systems_tested": len(opposing),
        "original_paired_workload_digests": shared_workloads,
        "additional_input_observer_domains": observed_domains, "additional_input_streams": distinct_streams,
        "additional_input_streams_differing": changed_streams, "native_resource_bindings": ledger["domain_meter_bindings"],
        "native_accounting_checks": ledger["native_accounting_checks"],
        "conditional_model_contrasts": scope["conditional_counts"],
        "mathematical_sources": {
            "explicit_E_definitions": sum(k.startswith("E") for k in equations),
            "explicit_HNS_definitions": sum(k.startswith("HNS-") for k in equations),
            "unrecovered_definitions": lineage["missing_explicit_definitions"],
            "frozen_C10_sha256": lineage["frozen_C10_sha256"],
            "recursive_runtime_sha256": lineage["runtime_sha256"],
        },
        "instrumented_call_counts": calls["counts"],
        "failed_native_accounting_checks": ledger["failed_native_accounting_checks"],
        "resource_bindings_with_runtime_or_opaque_dependencies": dependencies["meters_with_opaque_or_runtime_flags"],
        "whole_system_protocols_frozen": sum(row["whole_system_protocol_frozen"] for row in rows),
        "phase_I_criteria": {
            "historical_source_identities": "30 registered systems reconciled with the supplied archive",
            "material_variable_and_resource_inventory": "Open. Source definitions and native readings have explicit boundaries. Field resource costs, post-window obligations and runtime dependencies remain unresolved.",
            "executable_causal_models": "30 bounded native interventions and ontology tests are executable. The full operating-scope causal models remain unvalidated.",
            "competitive_definitions": "Open. Frozen components and local incumbent measurements exist. Whole-system builds, matched inputs, economic boundaries and practical margins are unresolved by domain.",
        },
        "artifacts_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                             for name in sorted(set(artifacts))}, "domains": rows,
    }
