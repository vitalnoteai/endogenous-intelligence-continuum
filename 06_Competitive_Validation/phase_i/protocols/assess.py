"""Paired prospective numerical gate on a registered finite load envelope."""

import argparse
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics
import sys

from scipy.stats import t
from recovery import assess_followup, validate_policy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "peak_validation"))
from peak_assessor import trace_summary


CONDITIONS = {"normal", "peak", "saturation", "adverse", "adaptation", "recovery"}
REGIMES = {"own_peak", "equal_load"}
CATEGORIES = {"performance", "efficiency", "reliability", "resilience", "recovery", "economics"}
ALLOCATIONS = {"hardware", "energy_budget", "staff", "capital", "information", "control_rights",
               "tuning_budget", "price_schedule", "measurement"}
AUDITS = {"holdout", "independence", "strongest_comparator", "optimization_parity",
          "measurement_and_service_accounting", "resource_and_economic_accounting", "raw_manifest"}
RESERVED = {"qualified", "qualification", "qualified_fraction", "service_fraction"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    need(isinstance(value, (int, float, Decimal)) and not isinstance(value, bool), "expected number")
    result = Decimal(str(value))
    need(result.is_finite(), "nonfinite observation")
    return result


def identity(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def unique_object(pairs):
    out = dict(pairs)
    need(len(pairs) == len(out), "duplicate JSON key")
    return out


def read(path):
    return json.loads(path.read_bytes(), parse_float=Decimal, object_pairs_hook=unique_object)


def timestamp(value):
    result = datetime.fromisoformat(value)
    need(result.tzinfo is not None, "timestamp requires a time zone")
    return result


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_plan(p):
    need(p["status"] == "frozen" and p["claim_scope"] == "tested_finite_load_grid",
         "only frozen finite-grid plans supported")
    need(p["claim_basis"] in {"software_control", "computational", "real_operation"}, "unknown claim basis")
    validate_policy(p["recovery_policy"], number, need)
    for k in ("domain", "workload", "capacity_unit", "qualification_definition", "power_justification",
              "protected_requirements", "sustainability_justification", "independent_unit_definition"):
        need(isinstance(p[k], str) and p[k].strip(), "missing definition: " + k)
    need(identity(p["candidate_build"]) and p["comparators"] and
         all(identity(build) for build in p["comparators"].values()), "unbound builds")
    need(p["candidate_build"] not in p["comparators"].values(), "identical build in both arms")
    need(set(p["conditions"]) == CONDITIONS and len(p["conditions"]) == len(CONDITIONS),
         "incomplete operating conditions")
    need(set(p["resources"]) == ALLOCATIONS and all(identity(v) for v in p["resources"].values()),
         "unbound resource allocations")
    units = p["clusters"]
    need(len(units) >= 2 and len(set(units.values())) == len(units) and
         all(identity(v) for v in units.values()), "independent cluster identities missing or repeated")
    need(identity(p["holdout_sha256"]), "unbound independent holdout")
    grid = [number(x) for x in p["load_grid"]]
    need(grid == sorted(set(grid)) and len(grid) >= 3 and min(grid) > 0, "invalid load grid")
    tr = p["trace"]
    need(number(tr["minimum_qualified_service_fraction"]) == 1 and
         number(tr["full_load_min_fraction"]) == 1, "100 percent qualification required")
    need(number(tr["minimum_duration_seconds"]) > 0 and number(tr["capacity_period_seconds"]) > 0 and
         type(tr["minimum_intervals"]) is int and tr["minimum_intervals"] >= 2 and
         tr["capacity_unit"] == p["capacity_unit"], "invalid sustainability window")
    need(bool(tr["quality_constraints"]) and bool(p["reserve_floors"]), "unbound hard constraints")
    for val in p["reserve_floors"].values():
        need(number(val) >= 0, "negative reserve floor")
    limits = tr["quality_constraints"]
    need(len({v["metric_id"] for v in limits}) == len(limits), "duplicate quality rule")
    for rule in limits:
        need(rule["direction"] in {"lower", "upper"}, "bad hard-limit direction")
        number(rule["limit"])
    ends = p["endpoints"]
    need(isinstance(ends, dict) and "sustainable_capacity" in ends and not (set(ends) & RESERVED),
         "invalid endpoints or qualification reused as endpoint")
    for key, ep in ends.items():
        need(ep["direction"] in {"higher", "lower"} and ep["role"] in {"superiority", "protected"},
             "endpoint direction or role")
        need(set(ep["regimes"]) <= REGIMES and ep["regimes"] and
             len(set(ep["regimes"])) == len(ep["regimes"]), "endpoint regimes")
        need(ep["category"] in CATEGORIES and ep["unit"] and ep["margin_basis"] and ep["definition"],
             "unbound endpoint or margin")
        margin = number(ep["margin"])
        need(margin >= 0 and (ep["role"] == "protected" or margin > 0), "invalid endpoint margin")
        if key == "sustainable_capacity":
            need(ep["direction"] == "higher" and ep["role"] == "superiority" and
                 ep["regimes"] == ["own_peak"] and ep["unit"] == p["capacity_unit"], "capacity definition")
    for regime in REGIMES:
        applicable = [v for v in ends.values() if regime in v["regimes"]]
        need({v["category"] for v in applicable} == CATEGORIES and
             any(v["role"] == "superiority" for v in applicable), "incomplete endpoint coverage")


def sustainable(probe, rate, p):
    tr = probe["trace"]
    need(number(tr["target_offered_capacity"]) == rate, "wrong probe load")
    out = trace_summary(tr, p["trace"])
    need(out["valid_telemetry"], "invalid capacity telemetry: " + str(out["errors"]))
    duration = number(tr["intervals"][-1]["end_s"]) - number(tr["intervals"][0]["start_s"])
    need(duration >= number(p["trace"]["minimum_duration_seconds"]), "short observation window")
    need(set(tr["initial_reserves"]) == set(p["reserve_floors"]) and
         number(tr["initial_backlog"]) == 0, "unknown reserve or unclosed initial work")
    reserves = {k: number(v) for k, v in tr["initial_reserves"].items()}
    floors = {k: number(v) for k, v in p["reserve_floors"].items()}
    need(all(reserves[k] >= floors[k] for k in floors), "initial reserve below floor")
    exact = True
    previous_end = None
    queue = Decimal(0)
    for row in tr["intervals"]:
        start, end = number(row["start_s"]), number(row["end_s"])
        need(end > start and (previous_end is None or previous_end == start), "invalid trace clock")
        previous_end = end
        demand, served, qualified = (number(row[k]) for k in ("offered", "served", "qualified"))
        need(0 <= qualified <= served <= queue + demand and demand >= 0, "impossible service ledger")
        need(demand * number(p["trace"]["capacity_period_seconds"]) == rate * (end - start),
             "actual offered rate differs from frozen load")
        queue += demand - served
        need(queue == number(row["backlog"]), "backlog conservation failed")
        exact &= qualified == served
        for k, floor in floors.items():
            exact &= number(row["reserves"][k]) >= floor
        for rule in p["trace"]["quality_constraints"]:
            v, limit = number(row["quality"][rule["metric_id"]]), number(rule["limit"])
            exact &= (v <= limit if rule["direction"] == "upper" else v >= limit)
    exact &= queue == 0 and all(number(tr["intervals"][-1]["reserves"][k]) >= v
                                for k, v in reserves.items())
    recovered = assess_followup(probe, p["recovery_policy"], number(p["trace"]["capacity_period_seconds"]),
                                number, need)
    return bool(exact and out["sustained_pass"] and recovered)


def paired_interval(differences):
    """Two-sided paired Student t interval, one difference per independent unit."""
    values = [float(d) for d in differences]
    mean = statistics.mean(values)
    half = float(t.ppf(0.975, len(values) - 1)) * statistics.stdev(values) / math.sqrt(len(values))
    need(all(math.isfinite(x) for x in (mean, half, mean-half, mean+half)), "undefined interval")
    return mean, mean - half, mean + half


def followup_grid(probe):
    return [(r["start_s"], r["end_s"], r["offered"]) for r in probe["followup"]["intervals"]]


def compare_pair(row, p, workload_hashes):
    grid = [number(x) for x in p["load_grid"]]
    arms = [row["candidate"], row["reference"]]
    peaks, passing = [], []
    for arm, build in zip(arms, [p["candidate_build"], p["comparators"][row["comparator"]]]):
        need(arm["build"] == build and arm["resources"] == p["resources"], "unequal build or resources")
        probes = arm["probes"]
        need(len(probes) == len(grid), "incomplete load sweep")
        first = probes[0]["trace"]
        clock = [(r["start_s"], r["end_s"]) for r in first["intervals"]]
        for i, probe in enumerate(probes):
            trace = probe["trace"]
            need(probe["workload_sha256"] == workload_hashes[i], "input differs from holdout manifest")
            need(trace["initial_reserves"] == first["initial_reserves"] and
                 [(r["start_s"], r["end_s"]) for r in trace["intervals"]] == clock,
                 "load grid used different horizons or initial reserves")
        valid = [i for i, (q, rate) in enumerate(zip(probes, grid)) if sustainable(q, rate, p)]
        need(valid and max(valid) < len(grid) - 1, "no feasible peak or missing failed upper bracket")
        peaks.append(max(valid))
        passing.append(set(valid))
    for left, right in zip(arms[0]["probes"], arms[1]["probes"]):
        need(followup_grid(left) == followup_grid(right), "unmatched follow-up time or offered work")
        need(identity(left["workload_sha256"]) and left["workload_sha256"] == right["workload_sha256"],
             "unmatched operating inputs")
        a, b = left["trace"], right["trace"]
        need(a["initial_reserves"] == b["initial_reserves"] and
             [(r["start_s"], r["end_s"], r["offered"]) for r in a["intervals"]] ==
             [(r["start_s"], r["end_s"], r["offered"]) for r in b["intervals"]],
             "unmatched initial stocks, horizon or offered load")
    common = set.intersection(*passing)
    need(common, "no jointly qualified equal load")
    comparisons = []
    for regime, indices in (("own_peak", peaks), ("equal_load", [max(common)] * 2)):
        for key, ep in p["endpoints"].items():
            if regime not in ep["regimes"]:
                continue
            values = [grid[i] if key == "sustainable_capacity" else number(a["probes"][i]["metrics"][key])
                      for a, i in zip(arms, indices)]
            diff = values[0] - values[1] if ep["direction"] == "higher" else values[1] - values[0]
            comparisons.append((regime, key, diff))
    return comparisons


def assess(protocol_path, evidence_path):
    p, e = read(protocol_path), read(evidence_path)
    validate_plan(p)
    need(e["protocol_sha256"] == file_hash(protocol_path), "frozen plan digest mismatch")
    need(timestamp(e["evaluation_started_at"]) > timestamp(p["frozen_at"]), "evaluation predates freeze")
    need(e["kind"] in {"control_fixture", "independent_evaluation"}, "unknown evidence class")
    need((p["claim_basis"] == "software_control") == (e["kind"] == "control_fixture"),
         "software control used as operating evidence")
    need(set(e["audits"]) == AUDITS, "missing audit commitments")
    for kind, ref in e["audits"].items():
        need(identity(ref["sha256"]) and file_hash(evidence_path.parent / ref["path"]) == ref["sha256"],
             "missing or changed audit evidence: " + kind)
    need(e["audits"]["holdout"]["sha256"] == p["holdout_sha256"], "wrong held-out cases")
    def document(kind):
        return read(evidence_path.parent / e["audits"][kind]["path"])
    holdout = document("holdout")
    need(set(holdout) == set(p["clusters"]), "holdout missing independent units")
    seen_inputs = set()
    for cluster, conditions in holdout.items():
        need(set(conditions) == CONDITIONS, "holdout missing conditions")
        inputs = {digest for hashes in conditions.values() for digest in hashes}
        need(all(len(v) == len(p["load_grid"]) for v in conditions.values()) and
             all(identity(v) for v in inputs) and not (seen_inputs & inputs),
             "unbound inputs or repeated input across independent units")
        seen_inputs.update(inputs)
    independence = document("independence")
    need(independence["evaluator"] and independence["developers"] and
         independence["evaluator"] not in independence["developers"] and
         independence["unseen_during_development"] is True and
         independence["independent_clusters_reviewed"] is True, "independent evaluation unverified")
    choices, tuning = document("strongest_comparator"), document("optimization_parity")
    need(choices["comparators"] == p["comparators"] and choices["scope"] == p["workload"] and
         choices["contemporary_challengers_reviewed"] and choices["primary_evidence"] and
         choices["decision_basis"], "comparator selection unsupported")
    need(tuning["candidate_build"] == p["candidate_build"] and tuning["comparators"] == p["comparators"] and
         tuning["tuning_budget"] == p["resources"]["tuning_budget"] and tuning["both_optimized"] is True,
         "equally optimized comparators unverified")
    measure, resources = document("measurement_and_service_accounting"), document("resource_and_economic_accounting")
    bases = measure["endpoint_observation_basis_by_arm"]
    need(set(bases) == {"candidate", "reference"} and all(set(v) == set(p["endpoints"]) for v in bases.values()),
         "missing endpoint observation basis")
    for arm in bases.values():
        for basis in arm.values():
            need(basis in {"software_fixture", "simulated", "observed_operating_endpoint"}, "unsupported observation basis")
            if p["claim_basis"] == "real_operation":
                need(basis == "observed_operating_endpoint", "real operating claim with unobserved outcome")
            elif p["claim_basis"] == "software_control":
                need(basis == "software_fixture", "control observation basis differs")
            else:
                need(basis != "software_fixture", "test fixture used for scientific claim")
    need(measure["qualification_definition"] == p["qualification_definition"] and
         measure["endpoints"] == sorted(p["endpoints"]) and measure["trace_meter_validated"] is True
         and measure["duplicate_service_excluded"] is True, "measurement boundaries unverified")
    need(resources["resources"] == p["resources"] and resources["whole_lifecycle_accounting"] is True
         and resources["economic_boundary"] and resources["observed_allocations_verified"] is True,
         "economic normalization unverified")
    raw = document("raw_manifest")
    need(raw["protocol_sha256"] == e["protocol_sha256"] and raw["kind"] == e["kind"],
         "raw measurements bound to different plan or evidence class")
    keys = set(itertools.product(p["comparators"], p["conditions"], p["clusters"]))
    paired = defaultdict(list)
    for row in raw["blocks"]:
        group = row["comparator"], row["condition"], row["cluster"]
        need(group in keys, "duplicate or unexpected paired unit")
        keys.remove(group)
        need(p["clusters"][row["cluster"]] == row["independent_unit_sha256"], "cluster pairing mismatch")
        for regime, key, value in compare_pair(row, p, holdout[row["cluster"]][row["condition"]]):
            paired[group[:2] + (regime, key)].append(value)
    need(not keys, "missing paired unit or condition")
    receipts = []
    for (opponent, condition, regime, key), values in sorted(paired.items()):
        ep = p["endpoints"][key]
        mean, lo, hi = paired_interval(values)
        limit = float(number(ep["margin"]))
        passed = lo > limit if ep["role"] == "superiority" else lo >= -limit
        receipts.append({"comparator": opponent, "condition": condition, "regime": regime, "endpoint": key,
                         "clusters": len(values), "favorable_mean": mean, "lower_95": lo, "upper_95": hi,
                         "role": ep["role"], "margin": limit, "passes": passed})
    return {"status": "numerical_gate_passed" if all(r["passes"] for r in receipts) else "numerical_gate_failed",
            "evidence_class": e["kind"], "domain_superiority_established_by_this_checker": False,
            "tests": receipts}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("protocol", type=Path)
    ap.add_argument("evidence", type=Path)
    args = ap.parse_args()
    try:
        result = assess(args.protocol, args.evidence)
    except (KeyError, ValueError, TypeError, OSError, ArithmeticError) as exc:
        result = {"status": "inadmissible", "error": str(exc)}
    print(json.dumps(result, allow_nan=False, indent=2))
    return 0 if result["status"] == "numerical_gate_passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
