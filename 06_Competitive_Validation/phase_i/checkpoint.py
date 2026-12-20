"""Join independent Phase I evidence and derive unweighted domain diagnostics."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

import archive_census
import exit_review
from diagnostic_questions import DEFINITIONS

HERE = Path(__file__).resolve().parent
FOLLOWUPS = {
    "D05": ("diagnostics/reservoir", "results.json"),
    "D06": ("diagnostics/materials", "results.json"),
    "D17": ("diagnostics/manufacturing", "results/report.json"),
}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence_file(path):
    return {"path": path.relative_to(HERE).as_posix(), "sha256": digest(path)}


def followup_receipt(domain):
    if domain not in FOLLOWUPS:
        return None
    directory, filename = FOLLOWUPS[domain]
    protocol = HERE / directory / "protocol.json"
    result = HERE / directory / filename
    require(read(result)["protocol_sha256"] == digest(protocol), domain + " follow-up protocol mismatch")
    return {"protocol": evidence_file(protocol), "result": evidence_file(result)}


def verify_instruments():
    """Run the public, offline instrument checks without accessing any original source ZIP."""
    commands = [
        ("source_inventory/extract.py", "--check-public"),
        ("source_inventory/kernel_index/check.py",),
        ("ontology/test_predicates.py",), ("ontology/assess.py",), ("ontology/lineage.py",),
        ("native_models/test_models.py",), ("native_models/central/test_contrasts.py",),
        ("native_models/meter/check.py",),
        ("diagnostics/manufacturing/check.py",), ("diagnostics/materials/check.py",),
        ("protocols/reference_contract/check_contract.py",), ("protocols/transfer/check.py",),
        ("protocols/access/pysam_battery/check.py",), ("protocols/check_controls.py",),
        ("causal_bindings/evaluate.py",), ("causal_bindings/check.py",),
        ("causal_experiments/check.py",), ("causal_experiments/test_check.py",),
        ("resource_accounting/check.py",), ("resource_accounting/price_controls/run.py",),
        ("resource_dependencies/check.py",), ("resource_dependencies/test_model.py",),
        ("resource_dependencies/runtime/check.py",),
        ("input_matches/check.py",), ("input_matches/remaining/check.py",),
        ("input_matches/remaining/d23/check.py",),
        ("field_anchors/assess.py",), ("native_limits/check.py",),
        ("matched_tests/d05_ressim/check.py",), ("matched_tests/d13/verify.py",),
        ("resource_dependencies/observed/check.py",), ("causal_bindings/paired_scope.py",),
        ("matched_tests/reserve_dispatch/check.py",), ("matched_tests/reserve_dispatch/feasibility/check.py",),
        ("matched_tests/d05_nile/check.py",), ("matched_tests/d05_frontier/check.py",),
        ("matched_tests/d06_predictions/check.py",), ("matched_tests/d15_transfer/check.py",),
        ("field_costs/check.py",), ("field_costs/d24_mechanism/check.py",),
        ("cooling/check.py",), ("fab_balance/check.py",), ("freight/check.py",),
        ("obligation_clearance/account.py",), ("obligation_clearance/test_account.py",),
        ("causal_followup/check.py",), ("causal_followup/d30_timing/check.py",),
        ("water_timing/check.py",), ("water_timing/transfer/check.py",),
        ("water_timing/stage/check.py",),
        ("mechanisms/reachability/section.py",),
        ("mechanisms/lineage.py",),
        ("mechanisms/check.py",), ("mechanisms/reuse/study.py",), ("mechanisms/registry.py",),
    ]
    for name, *args in commands:
        script = HERE / name
        result = subprocess.run([sys.executable, "-B", str(script), *args], cwd=script.parent,
                                capture_output=True, text=True)
        if result.returncode:
            raise ValueError(f"{name} failed\n{result.stdout}\n{result.stderr}")
        if name == "protocols/check_controls.py":
            require(json.loads(result.stdout) == read(HERE / "protocols/controls.json"),
                    "Stored competitive checker controls differ")
        print(f"Verified {name}")


def require(test, description):
    if not test:
        raise ValueError(description)


def by_id(rows, key):
    result = {row[key]: row for row in rows}
    require(len(rows) == len(result), "Duplicate domain")
    return result


def flow_record(domain):
    path = HERE / "models/observations" / (domain + ".json")
    if path.exists():
        obs = read(path)
        require(not obs["failures"] and [a["arm"] for a in obs["arms"]] == ["reference", "probe"], domain)
        metered = read(HERE / "models/metered" / path.name)
        require(len(metered["arms"]) == 2 and not metered["failures"], domain + " meter")
        require(obs["domain"] == domain and obs["protocol_sha256"] == digest(HERE / "models/probes.json")
                and all(obs[key] == metered[key] for key in ("domain", "protocol_sha256", "kernel_sha256",
                                                            "inner_archive_sha256", "seed", "definition")),
                domain + " instrument or source mismatch")
        for a, b in zip(obs["arms"], metered["arms"]):
            require(a["arm"] == b["arm"] and a["metrics"] == b["metrics"]
                    and a["common_workload_sha256"] == b["common_workload_sha256"],
                    domain + " independent replay differs")
            require(b["host"]["peak_child_working_set_bytes_at_return"] > 0, domain + " missing host meter")
            c = a["primary_kernel_scope"]
            require(0 < c["observed_line_sites"] <= c["primary_line_sites"], domain + " incomplete instrumentation")
        first, second = [a["metrics"] for a in obs["arms"]]
        return path, first, second, obs["probe_minus_reference"], obs["kernel_sha256"], obs["inner_archive_sha256"]
    base = "normal" if domain in ("D28", "D30") else "central/records"
    path = HERE / "native_models" / base / (domain + ".json")
    obs = read(path)
    return path, obs["reference"], obs["contrast"], obs["delta"], obs["source_kernel_sha256"], obs["source_archive_sha256"]


def local_diagnostic(domain, before, after):
    directions, explanation, question = DEFINITIONS[domain]
    signed = []
    for item in directions:
        key = item[1:]
        a, b = before[key], after[key]
        require(type(a) in (bool, float, int) and type(b) in (bool, float, int), domain + " nonnumeric " + key)
        diff = b - a
        # A negligible floating point change carries no evidence of a direction.
        tie = math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
        benefit = diff > 0 if item[0] == "+" else diff < 0
        sign = "unchanged" if tie else ("favorable" if benefit else "adverse")
        signed.append({"endpoint": key, "direction": "higher" if item[0] == "+" else "lower",
                       "reference": a, "probe": b, "change": diff, "observed_direction": sign})
    signs = {v["observed_direction"] for v in signed}
    return {"directionally_interpreted_observations": signed,
            "opposing_directions_in_this_pair": {"favorable", "adverse"} <= signs,
            "possible_explanation_to_test": explanation, "discriminating_measurement_or_intervention": question}


def build():
    inventory = read(HERE / "source_inventory/inventory.json")
    sources = by_id(inventory["domains"], "domain_id")
    contracts = by_id(read(HERE / "protocols/domains.json")["domains"], "id")
    obligations = by_id(read(HERE / "ontology/domain_obligations.json")["rows"], "domain_id")
    ancestry = by_id(read(HERE / "ontology/native_lineage.json")["domains"], "domain")
    domains = [f"D{i:02}" for i in range(1,31)]
    require(all(set(d) == set(domains) for d in [DEFINITIONS, sources, contracts, obligations, ancestry]),
            "Unreconciled source, domain, protocol or ontology")
    compressed = gzip.decompress((HERE / "package_inventory/catalog.json.gz").read_bytes())
    census = json.loads(compressed)
    reported = read(HERE / "package_inventory/summary.json")
    require(hashlib.sha256(compressed).hexdigest() == reported["uncompressed_catalog_sha256"]
            and all(reported[k] == v for k,v in archive_census.summarize(census).items()), "Package census differs")
    structure = read(HERE / "source_inventory/kernel_index/receipt/summary.json")
    require(structure["bundle_sha256"] == census["bundle_sha256"]
            and structure["unique_kernels"] == inventory["counts"]["distinct_kernels"]
            and structure["domain_bindings"] == len(domains), "Primary kernel index differs")
    records = []
    launches = read(HERE / "native_models/meter/receipt.json")["launches"]
    access = read(HERE / "protocols/access/access_matrix.json")["rows"]
    require(len({row["target_id"] for row in access}) == len(access), "duplicate named comparator")
    for domain in domains:
        path, first, second, deltas, kernel, archive = flow_record(domain)
        src, contract = sources[domain], contracts[domain]
        require(src["archive_sha256"] == ancestry[domain]["registered_archive_sha256"] == archive
                == census["domain_roots"][domain] and src["kernel_sha256"] == kernel
                == obligations[domain]["kernel_sha256"], domain + " source identity mismatch")
        require(set(deltas) <= first.keys() & second.keys(), domain + " delta for unknown endpoint")
        for k, v in deltas.items():
            require(math.isclose(second[k] - first[k], v, rel_tol=1e-10, abs_tol=1e-9), domain + " delta " + k)
        if path.parent.name == "observations":
            meter_path = HERE / "models/metered" / path.name
        else:
            meter_path = HERE / "native_models/meter/receipt.json"
            pairs = [run for run in launches if run["domain"] == domain]
            require(len(pairs) == 2 and {run["repetition"] for run in pairs} == {1, 2}
                    and all(run["native_output_sha256"] == digest(path) for run in pairs),
                    domain + " full-process replays differ")
        reviewed = [row for row in access if row["domain_id"] == domain]
        require({r["target"] for r in reviewed} == set(contract["registered_targets"]),
                domain + " comparator access records differ")
        records.append({
            "domain": domain, "name": src["domain"], "kernel_sha256": kernel, "archive_sha256": archive,
            "native_case_receipt": path.relative_to(HERE).as_posix(), "native_case_receipt_sha256": digest(path),
            "native_replay_host_meter": evidence_file(meter_path),
            "source_inventory_scope": src["scope"], "source_inventory_gap": src["evidence_gap"],
            "whole_system_protocol_frozen": contract["whole_domain_frozen"],
            "competitor_candidates": contract["registered_targets"],
            "competitor_access_record_ids": [r["target_id"] for r in reviewed],
            "competitive_definition_still_needed": contract["source_scope_and_margin_gap"],
            "canonical_payload_present": ancestry[domain]["exact_payload_present"],
            "native_predicate_execution": ancestry[domain]["native_predicate_execution"],
            "mechanism_diagnostic": local_diagnostic(domain, first, second),
            "registered_followup_diagnostic": followup_receipt(domain)
        })
    frozen = sum(r["whole_system_protocol_frozen"] for r in records)
    ontology = read(HERE / "ontology/canonical_coverage.json")
    return {"phase": "I", "bundle_sha256": census["bundle_sha256"], "authenticated_systems": len(records),
            "distinct_registered_archives": len(set(census["domain_roots"].values())),
            "source_inventory_counts": inventory["counts"],
            "registered_kernel_index": {k: structure[k] for k in (
                "unique_kernels", "domain_bindings", "ast_nodes", "scoped_symbols", "indexed_occurrences",
                "independent_span_multisets_matched", "uncompressed_index_sha256")},
            "catalog_files_hashed": reported["hashed_files"], "catalog_containers": reported["unique_containers"],
            "ontology_coverage": {k: {"total": len(ontology[k]),
                                      "with_bounded_evidence": sum(row["status"] != "unassessed" for row in ontology[k])}
                                  for k in ("relations", "constraints", "predicates")},
            "named_comparators_reviewed": len(access),
            "component_evidence": {name: evidence_file(HERE / path) for name, path in {
                "D01_transfer_design": "protocols/transfer/protocol.json",
                "D01_development_transfer": "mechanisms/reuse/results.json",
                "D06_fixed_prediction_ceiling": "matched_tests/d06_predictions/certificate.json",
                "D06_unscored_external_prediction": "protocols/reference_contract/protocol.json",
                "D11_clinical_margin": "protocols/d11_hba1c_margin.json",
                "D15_upstream_battery_dispatch": "protocols/access/pysam_battery/measured/result.json",
                "D15_upstream_corrected_dispatch": "protocols/access/pysam_battery/input_power_measured/result.json",
            }.items()},
            "phase_i_exit_review": exit_review.review(records),
            "bounded_native_pairs": len(records), "frozen_whole_system_protocols": frozen,
            "named_whole_system_comparator_passes": 0,
            "decision": "Phase I open. Completeness of material mechanisms, resources and deficiencies is unproven and whole-system protocols are unresolved.",
            "diagnostic_use": "Interpret observed directions jointly as hypotheses about dependencies. Keep endpoints, protected constraints and missing observations separate. The domain-level native pairs support local directions. The D06 follow-up separately tests finite-bank dominance in a specified two-proxy projection.",
            "evidence_scope": "Source-authenticated native diagnostics and reproducible arithmetic. Physical observations used as inputs are identified separately. Controlled simulation outputs are model-scoped.",
            "domains": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify-instruments", action="store_true")
    args = parser.parse_args()
    record = build()
    path = HERE / "checkpoint.json"
    if args.write:
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes((json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())
        require(read(tmp) == record, "Checkpoint staging failed")
        tmp.replace(path)
    else:
        require(read(path) == record, "Stored checkpoint differs")
    if args.verify_instruments:
        verify_instruments()
    print(f"Verified {len(record['domains'])} source-matched domains and bounded native pairs.")
