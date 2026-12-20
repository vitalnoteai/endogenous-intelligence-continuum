"""Extract the highest public Server throughput per task in a pinned MLPerf slice."""

import csv
import hashlib
import io
import json
from collections import defaultdict
import sys
from urllib.parse import quote
from urllib.request import urlopen


REV = "6623c6c8bac460c46a8768ac261bc0889c9c7f13"
BASE = f"https://raw.githubusercontent.com/mlcommons/inference_results_v6.1/{REV}/"
SUMMARY_SHA = "87980a2dfba85139ca806b63634305bcbc4ad6803bf2d520351e022ba905065a"
FILTER = {
    "Division": "closed", "SystemType": "datacenter", "Availability": "available",
    "Scenario": "server", "number_of_nodes": "1", "errors": "0", "inferred": "0",
}


def read_url(url):
    with urlopen(url, timeout=40) as response:
        return response.read()


def main():
    raw = read_url(BASE + "summary.csv")
    if hashlib.sha256(raw).hexdigest() != SUMMARY_SHA:
        raise ValueError("Unexpected summary.csv content")
    groups = defaultdict(list)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        if all(row[key].casefold() == value for key, value in FILTER.items()):
            groups[row["MlperfModel"], row["Units"]].append(row)
    frontiers = []
    for (model, unit), rows in sorted(groups.items()):
        highest = max(float(row["Result"]) for row in rows)
        for row in rows:
            if float(row["Result"]) != highest:
                continue
            log_url = BASE + quote(row["Location"].removeprefix("./") + "/mlperf_log_summary.txt")
            log = read_url(log_url)
            lines = [line.partition(":") for line in log.decode().splitlines()]
            fields = {name.strip(): value.strip() for name, separator, value in lines if separator}
            if fields.get("Result is") != "VALID":
                raise ValueError(f"LoadGen did not mark {log_url} valid")
            frontiers.append({
                "model": model, "units": unit, "eligible_rows_in_group": len(rows),
                "result": highest, "organization": row["Organization"], "system": row["SystemName"],
                "accelerators": row["total_accelerators"], "framework": row["framework"],
                "accuracy_as_reported": row["Accuracy"], "power_measurement": row["has_power"],
                "log_summary_url": log_url, "log_sha256": hashlib.sha256(log).hexdigest(),
                "completed_samples_per_second": fields.get("Completed samples per second"),
                "completed_tokens_per_second": fields.get("Completed tokens per second"),
                "p99_latency_ns": fields.get("99.00 percentile latency (ns)"),
            })
    return {
        "domain_id": "D02", "evidence_type": "published_third_party_benchmark_measurements",
        "summary_url": BASE + "summary.csv", "summary_sha256": SUMMARY_SHA,
        "filters_case_insensitive_exact": FILTER, "group_by": ["MlperfModel", "Units"],
        "selection": "All ties for the highest published Result in each eligible group.",
        "matched_to_native_system": False,
        "limitations": "Native D02 has no model, token-level latency, inference hardware or LoadGen dataset. These are external single-node reference configurations. Model-specific units, accelerators and prices differ; the rows provide no economic ranking or autoscaler comparison.",
        "eligible_rows": sum(map(len, groups.values())), "frontiers": frontiers,
    }


if __name__ == "__main__":
    json.dump(main(), sys.stdout, indent=2, allow_nan=False)
    print()
