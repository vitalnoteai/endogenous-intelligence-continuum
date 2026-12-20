"""Reconcile the published D06 comparison without the original recipe data."""

import copy
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROTOCOL_SHA = "1883c15834e628d1cbe6647866c10c83979a68963f8d4de19c61410256ac1812"
RESULT_SHA = "feee23e92fcd9274a88194c2a69fb0a685aaff146e51a9fe4722992940533026"
CLASSES = ("candidate_dominates", "incumbent_dominates", "equal_cost_and_gwp",
           "lower_cost_higher_gwp", "higher_cost_lower_gwp")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def flag(row, field):
    value = row[field]
    require(value in ("True", "False"), f"Invalid public flag {field}")
    return value == "True"


def category(cost, gwp):
    require(cost in (-1, 0, 1) and gwp in (-1, 0, 1), "Invalid resource sign")
    if cost == gwp == 0:
        return "equal_cost_and_gwp"
    if max(cost, gwp) <= 0:
        return "candidate_dominates"
    if min(cost, gwp) >= 0:
        return "incumbent_dominates"
    return "lower_cost_higher_gwp" if cost < 0 else "higher_cost_lower_gwp"


def check(rows, report, protocol):
    scopes = protocol["comparison"]["scopes"]
    policies = protocol["comparison"]["policies"]
    require(len(scopes) == len(policies) == 2, "Unexpected comparison design")
    require((report["native_default_rows"], report["native_complete_rows"]) == (253, 425), "Bank counts")
    groups = {(int(r["target_mpa"]), int(r["row"])): r for r in rows}
    targets = {t["target_mpa"]: t for t in report["targets"]}
    require(set(targets) == {35, 40} and len(report["targets"]) == 2, "Target coverage")
    require(len(rows) == 850 and set(groups) == {(t,i) for t in targets for i in range(425)}, "Row coverage")
    gate_names = set(report["native_physical_gate_limits"])
    for target, other_target, selected in ((35,40,104),(40,35,91)):
        t = targets[target]
        require(t["incumbent"]["source_28day_row"] == selected and t["minimum_historical_strength_mpa"] == target+3,
                "Incumbent or strength floor differs")
        records = [groups[target,i] for i in range(425)]
        bank = [r for r in records if flag(r,"in_default_bank")]
        require(len(bank) == 253 and flag(records[selected],"in_default_bank"), "Default index coverage")
        require([i for i,r in enumerate(records) if flag(r,"identical_native_recipe")] == [selected],
                "Incumbent recipe identity differs")
        for i,r in enumerate(records):
            other = groups[other_target,i]
            require(all(r[k] == other[k] for k in ("in_default_bank","failed_gate_bounds","physical_gate_passed")),
                    "Target-independent row properties differ")
            failed = r["failed_gate_bounds"].split("|") if r["failed_gate_bounds"] else []
            physical = not failed
            require(set(failed) <= gate_names and flag(r,"physical_gate_passed") == physical, "Physical gate")
            strength, water = int(r["strength_change_sign"]), int(r["water_change_sign"])
            require(strength in (-1,0,1) and water in (-1,0,1), "Invalid strength or water sign")
            require(r["resource_class"] == category(int(r["cost_change_sign"]),int(r["gwp_change_sign"])),
                    "Resource class differs from the cost and GWP signs")
            retained = strength >= 0
            meets = flag(r,"native_target_margin_met")
            eligible = physical and meets and i != selected
            require(flag(r,"measured_strength_retained") == retained and (not retained or meets)
                    and flag(r,"target_policy_eligible") == eligible
                    and flag(r,"retained_strength_policy_eligible") == (eligible and retained), "Eligibility")
            if i == selected:
                require(physical and meets and strength == water == 0 and r["resource_class"] == "equal_cost_and_gwp",
                        "Incumbent self-comparison differs")
        cases = {(c["scope"],c["policy"]):c for c in t["cases"]}
        require(len(t["cases"]) == 4 and set(cases) == {(s,p) for s in scopes for p in policies}, "Case coverage")
        for (scope,policy), c in cases.items():
            population = bank if scope == scopes[0] else records
            valid = [r for r in population if flag(r,policy+"_eligible")]
            ids = {name:[int(r["row"]) for r in valid if r["resource_class"]==name] for name in CLASSES}
            winners = ids["candidate_dominates"]
            no_water = [i for i in winners if int(records[i]["water_change_sign"]) <= 0]
            expected = dict(source_rows=len(population), eligible_different_rows=len(valid),
                            same_recipe_rows_in_scope=sum(flag(r,"identical_native_recipe") for r in population),
                            failed_any_physical_limit=sum(not flag(r,"physical_gate_passed") for r in population),
                            below_target_plus_margin=sum(not flag(r,"native_target_margin_met") for r in population),
                            below_incumbent_measured_strength=sum(not flag(r,"measured_strength_retained") for r in population),
                            row_counts={k:len(v) for k,v in ids.items()}, all_simultaneous_improvement_ids=winners,
                            no_more_water_improvement_ids=no_water, simultaneous_proxy_improvement_exists=bool(winners))
            require(all(c[k] == v for k,v in expected.items()), f"Scope/policy counts differ at {target}/{scope}/{policy}")
            witnesses = c["smallest_source_id_witness_by_class"]
            for k,v in ids.items():
                witness = witnesses[k]
                require((witness["source_28day_row"] if witness else None) == min(v,default=None), "Witness index")
            water_witness = c["no_more_water_improvement_witness"]
            require((water_witness["source_28day_row"] if water_witness else None) == min(no_water,default=None),
                    "Water witness index")


def main():
    sha = lambda b: hashlib.sha256(b).hexdigest()
    policy = (HERE/"protocol.json").read_bytes()
    result = (HERE/"results.json").read_bytes()
    raw = gzip.decompress((HERE/"row_classification.csv.gz").read_bytes())
    report = json.loads(result)
    require(sha(result) == RESULT_SHA and sha(policy) == report["protocol_sha256"] == PROTOCOL_SHA
            and sha(raw) == report["row_classifications_sha256_uncompressed"], "Public artifact digest mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    protocol = json.loads(policy)
    check(rows,report,protocol)
    for name in ("duplicate index","reversed sign","eligibility","case count"):
        damaged, comparison = [r.copy() for r in rows], copy.deepcopy(report)
        if name == "duplicate index":
            damaged[1]["row"] = damaged[0]["row"]
        elif name == "reversed sign":
            damaged[0]["cost_change_sign"] = "-1"
        elif name == "eligibility":
            damaged[0]["target_policy_eligible"] = "False"
        else:
            comparison["targets"][0]["cases"][0]["eligible_different_rows"] += 1
        try:
            check(damaged,comparison,protocol)
        except ValueError:
            continue
        raise ValueError(f"Negative control accepted: {name}")
    print("850 row classifications, 8 scope-policy comparisons, 3 digests and 4 negative controls verified")


if __name__ == "__main__":
    main()
