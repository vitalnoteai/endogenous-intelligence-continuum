#!/usr/bin/env python3
"""Offline, auditable paired-benchmark importer and evidence gate.

This program checks declared evidence; it cannot authenticate vendors, prove
human independence, or turn simulation results into commercial product runs.
See README.md for the evidence contract and statistical interpretation.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import statistics
import sys
from datetime import datetime, timezone

SCHEMA = "competitive-evidence/1.0"
EXPORT_FIELDS = [
    "case_id", "cluster_id", "metric_id", "metric_unit", "task_id", "workload_id",
    "input_sha256", "system_version", "configuration_sha256", "outcome",
    "allocated_budget", "budget_unit", "guardrails_passed",
    "guardrail_results_json", "execution_origin", "run_id",
    "run_started_at", "run_finished_at", "protocol_sha256",
]
PAIR_FIELDS = [
    "domain_id", "comparator_id", "case_id", "cluster_id", "metric_id", "metric_unit",
    "task_id", "workload_id", "input_sha256", "direction", "user_version",
    "comparator_version", "user_configuration_sha256",
    "comparator_configuration_sha256", "outcome_user", "outcome_comparator",
    "allocated_budget_user", "allocated_budget_comparator", "budget_unit",
    "guardrails_passed", "guardrail_results_json", "execution_origin",
    "comparator_kind", "run_id", "run_started_at", "run_finished_at",
    "protocol_sha256",
]
STATES = {"NOT_RUN", "BLOCKED_ACCESS", "INCONCLUSIVE",
          "SUPERIOR_ON_REGISTERED_METRIC", "NOT_SUPERIOR"}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def evidence_path(path, base_dir=None):
    p = Path(path)
    return p if p.is_absolute() else Path(base_dir or Path.cwd()) / p


def portable_path(path, base_dir=None):
    return os.path.relpath(Path(path).resolve(), Path(base_dir or Path.cwd()).resolve())


def protocol_hash(protocol):
    return hashlib.sha256(canonical({k: v for k, v in protocol.items()
                                     if k != "seal"})).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def instant(value):
    dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timestamps must include a UTC offset")
    return dt.astimezone(timezone.utc)


def finite(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("outcomes and budgets must be finite")
    return number


def truth(value):
    if isinstance(value, bool):
        return value
    if str(value).lower() in {"true", "1"}:
        return True
    if str(value).lower() in {"false", "0"}:
        return False
    raise ValueError("boolean must be true/false or 1/0")


def valid_hash(value):
    return isinstance(value, str) and len(value) == 64 and all(
        c in "0123456789abcdef" for c in value.lower())


def load_json(path):
    with Path(path).open(encoding="utf-8") as stream:
        return json.load(stream)


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False,
                               allow_nan=False) + "\n", encoding="utf-8")


def read_csv(path, required):
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = set(required) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing CSV columns: {sorted(missing)}")
        return list(reader)


def write_csv(path, fields, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def seal_protocol(protocol, artifact_paths=(), base_dir=None):
    if protocol.get("seal"):
        raise ValueError("already sealed; create an explicitly versioned new protocol")
    result = dict(protocol)
    result["seal"] = {
        "sealed_at": utc_now(),
        "protocol_sha256": protocol_hash(protocol),
        "artifacts": [{"path": portable_path(p, base_dir), "sha256": sha_file(p)}
                      for p in artifact_paths],
        "registration_type": "LOCAL_HASH_FREEZE_NOT_EXTERNAL_PREREGISTRATION",
    }
    return result


def check_protocol(protocol, base_dir=None):
    errors = []
    if protocol.get("schema_version") != SCHEMA:
        errors.append("unsupported_schema_version")
    if protocol.get("claim_scope") not in {"commercial_product_superiority", "computational_reference_superiority"}:
        errors.append("unsupported_claim_scope")
    seal = protocol.get("seal", {})
    if seal.get("protocol_sha256") != protocol_hash(protocol):
        errors.append("protocol_missing_or_changed_after_seal")
    try:
        instant(seal["sealed_at"])
    except (ValueError, TypeError, KeyError):
        errors.append("invalid_seal_timestamp")
    for item in seal.get("artifacts", []):
        try:
            if sha_file(evidence_path(item["path"], base_dir)) != item["sha256"]:
                errors.append("sealed_artifact_changed:" + item["path"])
        except (OSError, KeyError, TypeError):
            errors.append("sealed_artifact_unavailable:" + str(item.get("path")))
    expected = protocol.get("expected_domains", [])
    if not expected or len(expected) != len(set(expected)):
        errors.append("expected_domains_missing_or_duplicate")
    domains = protocol.get("domains", [])
    ids = [d.get("domain_id") for d in domains]
    if len(ids) != len(set(ids)):
        errors.append("duplicate_domain_registration")
    if set(ids) != set(expected):
        errors.append("domain_register_does_not_match_expected_domains")
    for domain in domains:
        comp_ids = [c.get("comparator_id") for c in domain.get("comparators", [])]
        if len(comp_ids) != len(set(comp_ids)):
            errors.append("duplicate_comparator_registration:" + str(domain.get("domain_id")))
    if protocol.get("estimand") != "equal_weight_cluster_mean":
        errors.append("unsupported_or_unspecified_estimand")
    try:
        cl = finite(protocol["confidence_level"])
        if not 0.5 < cl < 1:
            raise ValueError()
        if int(protocol["bootstrap_replicates"]) < 1000:
            raise ValueError()
        int(protocol["bootstrap_seed"])
    except (ValueError, KeyError, TypeError):
        errors.append("invalid_bootstrap_plan")
    return errors


def percentile(ordered, probability):
    if not ordered:
        raise ValueError("empty sample")
    pos = (len(ordered) - 1) * probability
    lo, hi = math.floor(pos), math.ceil(pos)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def cluster_summary(rows, direction, confidence_level, replicates, seed):
    """Equal weight per independent cluster, not per correlated case.

    Each cluster's full vector of paired case differences is represented by its
    mean. Resampling those cluster means exactly preserves the declared
    equal-cluster-mean estimand without pretending cases are independent.
    """
    if direction not in {"higher", "lower"}:
        raise ValueError("direction must be higher or lower")
    sign = 1 if direction == "higher" else -1
    groups = {}
    for row in rows:
        delta = sign * (finite(row["outcome_user"]) -
                        finite(row["outcome_comparator"]))
        groups.setdefault(row["cluster_id"], []).append(delta)
    values = [statistics.mean(v) for _, v in sorted(groups.items())]
    if len(values) < 2:
        raise ValueError("at least two independent clusters are needed")
    rng = random.Random(seed)
    sampled = sorted(statistics.mean(rng.choices(values, k=len(values)))
                     for _ in range(replicates))
    alpha = 1 - confidence_level
    return {
        "estimand": "equal_weight_cluster_mean",
        "independent_clusters": len(values), "paired_cases": len(rows),
        "cluster_sizes": {k: len(v) for k, v in sorted(groups.items())},
        "mean_signed_advantage": statistics.mean(values),
        "lower_one_sided_bound": percentile(sampled, alpha),
        "upper_one_sided_bound": percentile(sampled, confidence_level),
        "one_sided_confidence_level": confidence_level,
        "bootstrap_replicates": replicates, "bootstrap_seed": seed,
        "method": "percentile_cluster_bootstrap",
        "interpretation": "Positive advantage favors the user's system;"
                          " bounds are pointwise, not simultaneous intervals.",
    }


def domain_and_comparator(protocol, domain_id, comparator_id):
    domains = [d for d in protocol["domains"] if d["domain_id"] == domain_id]
    if len(domains) != 1:
        raise ValueError("domain must be registered exactly once")
    comparators = [c for c in domains[0].get("comparators", [])
                   if c.get("comparator_id") == comparator_id]
    if len(comparators) != 1:
        raise ValueError("comparator must be registered exactly once")
    return domains[0], comparators[0]


def import_exports(protocol, user_path, comparator_path, domain_id, comparator_id,
                   output_path, receipt_path, verify_only=False, base_dir=None):
    errors = check_protocol(protocol, base_dir)
    if errors:
        raise ValueError("invalid frozen protocol: " + ", ".join(errors))
    domain, comparator = domain_and_comparator(protocol, domain_id, comparator_id)
    user_rows = read_csv(user_path, EXPORT_FIELDS)
    rival_rows = read_csv(comparator_path, EXPORT_FIELDS)

    def index(rows):
        result = {}
        for row in rows:
            key = (row["metric_id"], row["case_id"])
            if key in result:
                raise ValueError(f"duplicate export case: {key}")
            result[key] = row
        return result

    left, right = index(user_rows), index(rival_rows)
    if set(left) != set(right):
        raise ValueError("exports have different case sets; missing cases cannot be dropped")
    if not left:
        raise ValueError("empty exports are not executed evidence")
    paired = []
    for key in sorted(left):
        a, b = left[key], right[key]
        for field in ("cluster_id", "metric_id", "metric_unit", "task_id", "workload_id",
                      "input_sha256", "budget_unit", "protocol_sha256"):
            if a[field] != b[field]:
                raise ValueError(f"mismatched {field} for case {key}")
        if not valid_hash(a["input_sha256"]):
            raise ValueError("input_sha256 must identify the actual supplied input bytes")
        if a["execution_origin"] != b["execution_origin"]:
            raise ValueError("cannot pair different evidence origins")
        if a["system_version"] != domain["user_system"].get("version"):
            raise ValueError("unregistered user system version")
        if b["system_version"] != comparator.get("version"):
            raise ValueError("unregistered comparator version")
        if a["configuration_sha256"] != domain["user_system"].get("configuration_sha256"):
            raise ValueError("unregistered user configuration")
        if b["configuration_sha256"] != comparator.get("configuration_sha256"):
            raise ValueError("unregistered comparator configuration")
        # User constraints determine whether the user's proposed system qualifies.
        # Comparator failures remain explicit in the receipt and are not dropped.
        flags_a = json.loads(a["guardrail_results_json"])
        flags_b = json.loads(b["guardrail_results_json"])
        paired.append({
            "domain_id": domain_id, "comparator_id": comparator_id,
            **{f: a[f] for f in ("case_id", "cluster_id", "metric_id", "metric_unit", "task_id",
                                "workload_id", "input_sha256", "budget_unit",
                                "execution_origin", "protocol_sha256")},
            "direction": domain["direction"],
            "user_version": a["system_version"], "comparator_version": b["system_version"],
            "user_configuration_sha256": a["configuration_sha256"],
            "comparator_configuration_sha256": b["configuration_sha256"],
            "outcome_user": a["outcome"], "outcome_comparator": b["outcome"],
            "allocated_budget_user": a["allocated_budget"],
            "allocated_budget_comparator": b["allocated_budget"],
            "guardrails_passed": str(truth(a["guardrails_passed"])).lower(),
            "guardrail_results_json": json.dumps(flags_a, sort_keys=True),
            "comparator_kind": comparator["kind"],
            "run_id": a["run_id"] + "::" + b["run_id"],
            "run_started_at": min(instant(a["run_started_at"]), instant(b["run_started_at"])).isoformat(),
            "run_finished_at": max(instant(a["run_finished_at"]), instant(b["run_finished_at"])).isoformat(),
        })
    if verify_only:
        return [{key: str(value) for key, value in row.items()} for row in paired]
    write_csv(output_path, PAIR_FIELDS, paired)
    receipt = {
        "schema_version": SCHEMA, "created_at": utc_now(),
        "receipt_kind": "offline_pairing_of_exports_not_vendor_authentication",
        "protocol_sha256": protocol_hash(protocol),
        "domain_id": domain_id, "comparator_id": comparator_id,
        "paired_csv": portable_path(output_path, base_dir),
        "paired_csv_sha256": sha_file(output_path),
        "exports": [{"role": role, "path": portable_path(path, base_dir),
                     "sha256": sha_file(path)} for role, path in
                    (("user", user_path), ("comparator", comparator_path))],
        "paired_cases": len(paired),
        "comparator_guardrail_failures": sum(not truth(r["guardrails_passed"])
                                              for r in rival_rows),
        "source_execution_origin": sorted({r["execution_origin"] for r in paired}),
    }
    write_json(receipt_path, receipt)
    return receipt


def check_receipts(receipts, raw_paths, protocol, base_dir=None):
    errors = []
    valid = set()
    supplied = {str(Path(path).resolve()): sha_file(path) for path in raw_paths}
    for receipt in receipts:
        try:
            if receipt["protocol_sha256"] != protocol_hash(protocol):
                raise ValueError("receipt_protocol_mismatch")
            named = str(evidence_path(receipt["paired_csv"], base_dir).resolve())
            if named not in supplied or receipt["paired_csv_sha256"] != supplied[named]:
                raise ValueError("receipt_does_not_match_paired_csv")
            contents = read_csv(named, PAIR_FIELDS)
            receipt_key = (receipt["domain_id"], receipt["comparator_id"])
            if not contents or any((row["domain_id"], row["comparator_id"]) != receipt_key
                                   for row in contents):
                raise ValueError("receipt_group_does_not_match_csv")
            for item in receipt["exports"]:
                if sha_file(evidence_path(item["path"], base_dir)) != item["sha256"]:
                    raise ValueError("source_export_changed")
            by_role = {item["role"]: evidence_path(item["path"], base_dir) for item in receipt["exports"]}
            if len(receipt["exports"]) != 2 or set(by_role) != {"user", "comparator"}:
                raise ValueError("invalid_export_roles")
            replay = import_exports(protocol, by_role["user"], by_role["comparator"],
                                    receipt["domain_id"], receipt["comparator_id"],
                                    None, None, verify_only=True, base_dir=base_dir)
            if replay != contents:
                raise ValueError("paired_values_do_not_replay_from_source_exports")
            valid.add((receipt["domain_id"], receipt["comparator_id"]))
        except (OSError, KeyError, ValueError) as exc:
            errors.append("invalid_import_receipt:" + str(exc))
    return valid, errors


def evaluate_group(protocol, domain, comparator, rows, valid_import=False, base_dir=None):
    key = {"domain_id": domain["domain_id"],
           "domain_name": domain.get("name", ""),
           "comparator_id": comparator.get("comparator_id", ""),
           "comparator_name": comparator.get("product_name", ""),
           "comparator_version": comparator.get("version", ""),
           "metric_id": domain.get("metric_id"), "metric_unit": domain.get("metric_unit"),
           "claim_scope": protocol.get("claim_scope"), "market_proof_eligible": False}
    if not rows:
        state = "BLOCKED_ACCESS" if comparator.get("access_state") == "blocked_access" else "NOT_RUN"
        return {**key, "state": state, "reasons": [comparator.get("access_note") or "no_paired_outcomes"],
                "engineering_status": "ADAPTER_READY_EXTERNAL_ACCESS_NEEDED" if state == "BLOCKED_ACCESS"
                                      else "ADAPTER_READY_AWAITING_EXECUTION"}
    reasons = check_protocol(protocol, base_dir)
    for label, value in [("comparator_product", comparator.get("product_name")),
                         ("comparator_version", comparator.get("version")),
                         ("user_version", domain.get("user_system", {}).get("version")),
                         ("sample_size_plan", domain.get("sample_size_plan")),
                         ("metric_unit", domain.get("metric_unit"))]:
        if not value:
            reasons.append("missing_" + label)
    if not valid_import:
        reasons.append("missing_verified_export_import_receipt")
    if domain.get("final_test_unseen") is not True:
        reasons.append("final_test_independence_not_declared")
    for obj, label in [(domain.get("user_system", {}), "user"), (comparator, "comparator")]:
        if not valid_hash(obj.get("configuration_sha256")):
            reasons.append(label + "_configuration_hash_missing")
    try:
        margin = finite(domain["minimum_meaningful_advantage"])
        minimum_clusters = int(domain["minimum_independent_clusters"])
        tolerance = finite(domain["budget_relative_tolerance"])
        if margin < 0 or minimum_clusters < 2 or tolerance < 0:
            raise ValueError()
    except (ValueError, KeyError, TypeError):
        margin, minimum_clusters, tolerance = None, 2, 0
        reasons.append("missing_or_invalid_predeclared_margin_sample_or_budget_rule")
    if domain.get("budget_rule") != "matched_allocated_budget":
        reasons.append("unsupported_budget_rule_requires_registered_adapter")
    if domain.get("direction") not in {"higher", "lower"}:
        reasons.append("invalid_metric_direction")
    commercial = protocol.get("claim_scope") == "commercial_product_superiority"
    if commercial:
        if comparator.get("kind") != "commercial_product":
            reasons.append("comparator_is_not_executed_commercial_product")
        if not comparator.get("leader_selection_evidence_url"):
            reasons.append("market_leader_selection_evidence_missing")
        declaration = domain.get("independent_evaluator", {})
        if not declaration.get("name") or not declaration.get("organization"):
            reasons.append("independent_evaluator_not_identified")
        try:
            if sha_file(evidence_path(declaration["declaration_path"], base_dir)) != declaration["declaration_sha256"]:
                raise ValueError()
        except (OSError, ValueError, KeyError, TypeError):
            reasons.append("independent_evaluation_attestation_missing_or_changed")
    failures = 0
    identities = set()
    for row_number, row in enumerate(rows, 1):
        prefix = f"row_{row_number}:"
        try:
            for field, expected in [
                ("metric_id", domain.get("metric_id")), ("metric_unit", domain.get("metric_unit")),
                ("task_id", domain.get("task_id")),
                ("workload_id", domain.get("workload_id")), ("direction", domain.get("direction")),
                ("user_version", domain.get("user_system", {}).get("version")),
                ("comparator_version", comparator.get("version")),
                ("user_configuration_sha256", domain.get("user_system", {}).get("configuration_sha256")),
                ("comparator_configuration_sha256", comparator.get("configuration_sha256")),
                ("budget_unit", domain.get("budget_unit")),
                ("comparator_kind", comparator.get("kind")),
                ("protocol_sha256", protocol_hash(protocol)),
            ]:
                if expected is None or row.get(field) != str(expected):
                    reasons.append(prefix + "mismatched_" + field)
            if not row.get("case_id") or not row.get("cluster_id"):
                reasons.append(prefix + "missing_case_or_cluster")
            if row.get("case_id") in identities:
                reasons.append(prefix + "duplicate_case")
            identities.add(row.get("case_id"))
            if not valid_hash(row.get("input_sha256")):
                reasons.append(prefix + "input_hash_missing")
            if row.get("execution_origin") != "actual":
                reasons.append(prefix + "nonprospective_or_hypothetical_origin")
            finite(row["outcome_user"]); finite(row["outcome_comparator"])
            a, b = finite(row["allocated_budget_user"]), finite(row["allocated_budget_comparator"])
            if min(a, b) <= 0 or abs(a - b) > tolerance * max(a, b):
                reasons.append(prefix + "mismatched_allocated_budgets")
            start, end = instant(row["run_started_at"]), instant(row["run_finished_at"])
            if end < start or start < instant(protocol["seal"]["sealed_at"]):
                reasons.append(prefix + "execution_not_after_protocol_freeze")
            flags = json.loads(row["guardrail_results_json"])
            if not isinstance(flags, dict):
                raise ValueError("guardrail_results_json must be an object")
            required = domain.get("critical_guardrails", [])
            if not required:
                reasons.append(prefix + "guardrail_plan_missing")
            if any(name not in flags for name in required):
                reasons.append(prefix + "guardrail_measurement_missing")
            passed = truth(row["guardrails_passed"])
            if not passed or any(name in flags and not truth(flags[name]) for name in required):
                failures += 1
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            reasons.append(prefix + "invalid_value:" + str(exc))
    summary = None
    try:
        summary = cluster_summary(rows, domain["direction"], protocol["confidence_level"],
                                  protocol["bootstrap_replicates"], protocol["bootstrap_seed"])
        if summary["independent_clusters"] < minimum_clusters:
            reasons.append("fewer_independent_clusters_than_registered")
    except (ValueError, TypeError, KeyError) as exc:
        reasons.append("statistics_unavailable:" + str(exc))
    reasons = sorted(set(reasons))
    if failures:
        state = "NOT_SUPERIOR"
        reasons.append("registered_guardrail_breached")
    elif reasons or summary is None:
        state = "INCONCLUSIVE"
    elif summary["lower_one_sided_bound"] > margin:
        state = "SUPERIOR_ON_REGISTERED_METRIC"
    elif summary["upper_one_sided_bound"] <= margin:
        state = "NOT_SUPERIOR"
        reasons.append("upper_bound_does_not_exceed_required_advantage")
    else:
        state = "INCONCLUSIVE"
        reasons.append("confidence_interval_does_not_resolve_required_advantage")
    return {**key, "state": state, "reasons": reasons, "statistics": summary,
            "minimum_meaningful_advantage": margin, "observed_guardrail_failures": failures,
            "market_proof_eligible": commercial and state == "SUPERIOR_ON_REGISTERED_METRIC",
            "engineering_status": "ADAPTER_EXECUTED_EVIDENCE_REVIEW_REQUIRED",
            "reliability_note": "Zero observed breaches is not proof of zero failure probability."}


def assess(protocol, rows, valid_import_groups=(), receipt_errors=(), base_dir=None):
    groups = {}
    for row in rows:
        groups.setdefault((row.get("domain_id"), row.get("comparator_id")), []).append(row)
    results = []
    registered = set()
    for domain in protocol.get("domains", []):
        comparators = domain.get("comparators", [])
        if not comparators:
            results.append({"domain_id": domain["domain_id"], "domain_name": domain.get("name"),
                            "comparator_id": None, "state": "NOT_RUN",
                            "reasons": ["no_frozen_comparator_registered"],
                            "market_proof_eligible": False})
        for comparator in comparators:
            key = (domain["domain_id"], comparator.get("comparator_id"))
            registered.add(key)
            results.append(evaluate_group(protocol, domain, comparator, groups.get(key, []),
                                          key in set(valid_import_groups), base_dir))
    errors = check_protocol(protocol, base_dir) + list(receipt_errors)
    for key in set(groups) - registered:
        errors.append(f"unregistered_result_group:{key}")
    expected = set(protocol.get("expected_domains", []))
    passed = {d for d in expected if any(r["domain_id"] == d for r in results)
              and all(r["state"] == "SUPERIOR_ON_REGISTERED_METRIC"
                      for r in results if r["domain_id"] == d)}
    joint = bool(expected) and passed == expected and not errors
    return {
        "schema_version": SCHEMA, "generated_at": utc_now(),
        "protocol_sha256": protocol_hash(protocol), "protocol_errors": errors,
        "harness_status": "ENGINE_COMPLETE_OFFLINE_IMPORT_AND_ANALYSIS",
        "registered_domain_count": len(expected), "passed_domain_count": len(passed),
        "all_registered_comparisons_passed": joint,
        "all_thirty_categories_passed": joint and len(expected) == 30,
        "all_thirty_commercial_categories_passed": joint and len(expected) == 30
            and all(r.get("market_proof_eligible") for r in results),
        "scope": "Only the frozen named comparators, metrics and operating conditions."
                 " Metadata declarations and independence require human audit.",
        "statistics_note": "All-components conjunction is intersection-union; per-comparison"
                           " intervals are not simultaneous confidence intervals."
                           " Selecting claims after inspection requires a separate multiplicity plan.",
        "results": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    seal = commands.add_parser("seal", help="Freeze protocol and optional executable/config artifacts")
    seal.add_argument("protocol"); seal.add_argument("--out", required=True)
    seal.add_argument("--artifact", action="append", default=[])
    verify = commands.add_parser("verify", help="Verify frozen protocol and artifact checksums")
    verify.add_argument("protocol")
    imp = commands.add_parser("import-results", help="Pair auditable external result exports")
    imp.add_argument("protocol"); imp.add_argument("--user-export", required=True)
    imp.add_argument("--competitor-export", required=True)
    imp.add_argument("--domain-id", required=True); imp.add_argument("--comparator-id", required=True)
    imp.add_argument("--out", required=True); imp.add_argument("--receipt", required=True)
    analyze = commands.add_parser("assess", help="Create evidence-gated scorecard")
    analyze.add_argument("protocol"); analyze.add_argument("--pairs", action="append", required=True)
    analyze.add_argument("--receipt", action="append", default=[])
    analyze.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        protocol = load_json(args.protocol)
        base_dir = Path(args.protocol).resolve().parent
        if args.command == "seal":
            if Path(args.out).exists():
                raise ValueError("refusing to overwrite an existing protocol freeze")
            result = seal_protocol(protocol, args.artifact, Path(args.out).resolve().parent)
            write_json(args.out, result)
            print(json.dumps(result["seal"], indent=2))
        elif args.command == "verify":
            errors = check_protocol(protocol, base_dir)
            print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
            return 2 if errors else 0
        elif args.command == "import-results":
            result = import_exports(protocol, args.user_export, args.competitor_export,
                                    args.domain_id, args.comparator_id, args.out, args.receipt, base_dir=base_dir)
            print(json.dumps(result, indent=2))
        else:
            rows = [row for path in args.pairs for row in read_csv(path, PAIR_FIELDS)]
            receipts = [load_json(path) for path in args.receipt]
            valid, errors = check_receipts(receipts, args.pairs, protocol, base_dir)
            report = assess(protocol, rows, valid, errors, base_dir)
            write_json(args.out, report)
            print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"evidence_error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
