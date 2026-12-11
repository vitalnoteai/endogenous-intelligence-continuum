"""Join live instruction coordinates to identical native AST source spans on both arms."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def analyze(kernel, row):
    def positions(arm):
        sites = row[arm]
        if not sites or sites != sorted(sites) or len(set(map(tuple, sites))) != len(sites):
            raise ValueError("Missing, duplicate or unordered instruction positions")
        if not all(len(site) == 5 and isinstance(site[4], str) and site[4]
                   and all(type(x) is int and x >= 0 for x in site[:4])
                   and site[:2] <= site[2:4] for site in sites):
            raise ValueError("Invalid instruction coordinates")
        return {tuple(site[:4]) for site in sites}

    left, right = positions("reference"), positions("probe")
    spans = {i: tuple(node[2]) for i, node in enumerate(kernel["nodes"]) if node[0] == "terminal"}
    meters = {}
    for name, meter in kernel["meters"].items():
        read_sites = {tuple(s) for s in meter["matching_native_read_spans"]}
        potential = {spans[i] for i in meter["closure"] if i in spans}
        meters[name] = {
            "indexed_read_spans": len(read_sites),
            "matching_read_spans_reference": len(read_sites & left),
            "matching_read_spans_probe": len(read_sites & right),
            "possible_slice_spans": len(potential),
            "slice_spans_with_positions_in_both": len(potential & left & right),
            "reference_only_spans": sorted(map(list, (potential & left) - right)),
            "probe_only_spans": sorted(map(list, (potential & right) - left)),
        }
    return {"domain": row["domain"], "reference_positions": len(left), "probe_positions": len(right),
            "reference_only_positions": len(left - right), "probe_only_positions": len(right - left),
            "meters": meters}


def build():
    data = gzip.decompress((HERE / "positions.json.gz").read_bytes())
    pos = json.loads(data)
    graph = gzip.decompress((HERE.parent / "dependencies.json.gz").read_bytes())
    source = json.loads(graph)
    kernels = {d: k for k in source["kernels"] for d in k["domains"]}
    if [r["domain"] for r in pos["domains"]] != sorted(source["domains"]):
        raise ValueError("Incomplete domain panel")
    results = []
    for row in pos["domains"]:
        d = row["domain"]
        if any(row[k] != source["domains"][d][k] for k in ("kernel_sha256", "reading_sha256")):
            raise ValueError(d + " native source or terminal readings differ")
        results.append(analyze(kernels[d], row))
    meters = [m for r in results for m in r["meters"].values()]
    return {"python": pos["python"], "instruction_payload_sha256": hashlib.sha256(data).hexdigest(),
            "dependency_payload_sha256": hashlib.sha256(graph).hexdigest(),
            "domain_meter_bindings": len(meters),
            "bindings_with_indexed_read_spans": sum(m["indexed_read_spans"] > 0 for m in meters),
            "bindings_with_read_span_positions_in_each_arm": sum(
                min(m["matching_read_spans_reference"], m["matching_read_spans_probe"]) > 0 for m in meters),
            "domains_with_distinct_position_sets": [r["domain"] for r in results
                                                   if r["reference_only_positions"] or r["probe_only_positions"]],
            "domains": results}


def controls():
    read = [10, 2, 10, 5]
    kernel = {"nodes": [["terminal", "read-name", read]], "meters":
              {"sample": {"closure": [0], "matching_native_read_spans": [read]}}}
    row = {"domain": "control", "reference": [[10, 2, 10, 6, "LOAD_FAST"]], "probe": [read + ["LOAD_FAST"]]}
    meter = analyze(kernel, row)["meters"]["sample"]
    if (meter["matching_read_spans_reference"], meter["matching_read_spans_probe"], meter["probe_only_spans"]) != (0, 1, [read]):
        raise ValueError("A partial overlap counted as a position match")
    for broken in ([], row["probe"] * 2, [[8, 2, 7, 5, "LOAD_FAST"]]):
        try:
            analyze(kernel, dict(row, probe=broken))
        except ValueError:
            continue
        raise ValueError("A malformed instruction set passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    controls()
    result = build()
    output = HERE / "summary.json"
    if args.write:
        output.write_bytes((json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
    if result != json.loads(output.read_bytes()):
        raise ValueError("Recorded instruction position analysis differs")
    print({k: v for k, v in result.items() if k != "domains"})
