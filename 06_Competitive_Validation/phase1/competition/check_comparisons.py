"""Check the historical comparator contracts and reference-only evidence offline."""

import hashlib
import json
import math
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PEAK = HERE.parents[1] / "peak_validation"
sys.path.insert(0, str(PEAK))
from peak_assessor import strict_vector


def load(path):
    return json.loads(path.read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_epanet():
    receipt = load(HERE / "d04_epanet_net3.json")
    metrics = receipt["results"]
    rows = metrics["intervals_including_terminal_snapshot"]
    require(receipt["matched_bcso_execution"] is False, "Reference scope changed")
    require(rows[0]["start_second"] == 0 and rows[-1]["duration_seconds"] == 0, "Missing boundary")
    for row, nxt in zip(rows, rows[1:]):
        require(row["duration_seconds"] > 0, "Non-positive interval")
        require(row["start_second"] + row["duration_seconds"] == nxt["start_second"], "Trace gap")
    expected = {
        "simulated_hours": rows[-1]["start_second"] / 3600,
        "requested_m3": sum(row["requested_gpm"] * row["duration_seconds"] for row in rows) * 0.003785411784 / 60,
        "delivered_m3": sum(row["delivered_gpm"] * row["duration_seconds"] for row in rows) * 0.003785411784 / 60,
        "pump_kwh": sum(row["pump_kw"] * row["duration_seconds"] for row in rows) / 3600,
        "terminal_tank_change_m3": (rows[-1]["total_tank_ft3"] - rows[0]["total_tank_ft3"]) * 0.028316846592,
        "minimum_customer_pressure_psi": min(row["minimum_customer_pressure_psi"] for row in rows),
    }
    for name, measured in expected.items():
        require(math.isclose(measured, metrics[name], rel_tol=1e-10, abs_tol=1e-10), name)
    return expected


def main():
    path = PEAK / "domain_contracts.json"
    register = load(path)
    old_assessment = load(PEAK / "all_domain_assessment.json")
    review = load(HERE / "match_review.json")
    domains = register["domains"]
    expected_ids = {f"D{i:02d}" for i in range(1, 31)}
    require({d["domain_id"] for d in domains} == set(review["domain_reviews"]) == expected_ids, "Domain coverage changed")
    comparators = sum(len(d["comparators"]) for d in domains)
    family_cells = sum(len(d["comparators"]) * len(d["strict_performance_vector"]) for d in domains)
    ceilings = []
    for d in domains:
        vector = d["strict_performance_vector"]
        quality = next(metric for metric in vector if metric["metric_id"] == "quality_fraction")
        if (d["minimum_qualified_service_fraction"], quality["direction"], quality["upper_bound"]) != (1, "higher", 1):
            continue
        # A mathematical fixture where both arms qualified all offered work.
        # Feed the unmodified historic assessor its own number of clusters.
        n = d["minimum_independent_clusters"]
        witness = [{"cluster_id": str(i), "outcome_comparator": 1, "outcome_user": 1} for i in range(n)]
        result = strict_vector({"quality_fraction": witness}, [quality], register["statistics"], n, family_cells)
        ceiling = "STRICT_SUPERIORITY_IMPOSSIBLE_AT_COMPARATOR_CEILING:quality_fraction"
        require(ceiling in result["errors"] and not result["passed"], "Ceiling witness unexpectedly passed")
        ceilings.append(d["domain_id"])
    mlperf = load(HERE / "d02_mlperf_frontier.json")
    require(mlperf["matched_to_native_system"] is False, "MLPerf arm scope changed")
    require(len({row["model"] for row in mlperf["frontiers"]}) == 5, "MLPerf model coverage changed")
    for specs in review["additional_primary_evidence"].values():
        for spec in specs:
            if "artifact" in spec:
                require((HERE / spec["artifact"]).is_file(), "Missing primary evidence artifact")
    return {
        "historic_contract_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "domains_reviewed": len(domains),
        "registered_comparators": comparators,
        "historic_public_context_rows": register["public_reference_row_count"],
        "historic_named_comparators_passing": old_assessment["passed_named_comparators"],
        "historically_frozen_contracts": sum(d["contract_status"] == "FROZEN_FOR_EXECUTION" for d in domains),
        "contracts_with_all_numeric_quality_limits": sum(
            bool(d["quality_constraints"]) and all(q["limit"] is not None for q in d["quality_constraints"])
            for d in domains
        ),
        "quality_ceiling_mathematical_fixture": {
            "affected_domains": ceilings, "experimental_observations": 0,
            "conditions": "Positive offered load, zero initial backlog, exact conservation, full service required.",
            "derivation": "Q <= S <= O for qualified, served and offered totals. Passing requires Q >= O. Thus Q=S=O and Q/S=1 for both passing systems. Strict quality-fraction improvement over that comparator is impossible.",
            "historical_disposition": "Retain the criterion and ceiling result. No changed threshold is applied.",
        },
        "mlperf_eligible_published_rows": mlperf["eligible_rows"],
        "epanet_trace_recalculated": check_epanet(),
    }


if __name__ == "__main__":
    json.dump(main(), sys.stdout, indent=2, allow_nan=False)
    print()
