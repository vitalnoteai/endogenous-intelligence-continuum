"""Audit local and routed consumption of each D28 installation's shared cache."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SOURCE_MEMBER = "BCSO_UBSRL_Telecom_Science_v2/code/multilayer_engine.py"
SOURCE_HASH = "9b387e0adb9bd0547d7523963883b9885c0af54ee16d1158f32c5d9d6ca41dc6"
CRITICAL_SHARE = Fraction(18, 100)
CACHE_SHARE = Fraction(18, 100)
OTHER_SHARE = Fraction(64, 100)
SITE_GBPS = Fraction(12, 10)
SRC, SNK = "_source", "_sink"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity(row):
    return row["design"], row["event"], int(row["seed"]), int(row["hour"])


def source_capacities(arcs):
    return {v: capacity for u, v, capacity, _, _ in arcs if u == SRC}


def audit(directory):
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    quantum = Fraction(str(protocol["flow_unit_gbps"]))
    site_units = SITE_GBPS / quantum
    problems = json.loads(gzip.decompress((directory / "problems.json.gz").read_bytes()))
    with (directory / "stages.csv").open(newline="", encoding="utf-8") as fp:
        stages = list(csv.DictReader(fp))
    expected = set(itertools.product(protocol["selection"], protocol["events"],
                                     protocol["seeds"], protocol["hours_since_event"]))
    counts = Counter(map(identity, stages))
    if set(counts) != expected or set(counts.values()) != {4}:
        raise ValueError("Expected four native flow calls per protocol snapshot")
    overages, unresolved = [], []
    site_checks = 0
    checked_snapshots = set()
    for index in range(0, len(stages), 4):
        group = stages[index:index + 4]
        key = identity(group[0])
        if any(identity(s) != key for s in group) or key in checked_snapshots:
            raise ValueError("Snapshot stage rows must be contiguous and unique")
        checked_snapshots.add(key)
        critical, cache, _, other = [problems[s["problem"]]["arcs"] for s in group]
        critical_load = source_capacities(critical)
        cache_load = source_capacities(cache)
        other_load = source_capacities(other)
        if critical_load.keys() != other_load.keys():
            raise ValueError("Critical and other loads refer to different admitted towers")
        # Rounding in the first and fourth stages must be compatible with one admitted load.
        ratio = OTHER_SHARE / CRITICAL_SHARE
        for tower, units in critical_load.items():
            if abs(other_load[tower] - ratio * units) > (1 + ratio) / 2:
                raise ValueError("Source offers contradict the archived class shares or stage order")
        for node, sink, cap, _, remote in cache:
            if sink != SNK:
                continue
            if cap != site_units or not 0 <= remote <= cap:
                raise ValueError("Unexpected site capacity or invalid routed consumption")
            site_checks += 1
            # Only admitted towers can consume cache locally. The other cache targets
            # are aggregation sites. The two traffic classes have equal source shares.
            if node in critical_load:
                offered = Fraction(critical_load[node]) * CACHE_SHARE / CRITICAL_SHARE
                half = Fraction(1, 2) * CACHE_SHARE / CRITICAL_SHARE
                local_lo = min(site_units, max(0, offered - half))
                local_hi = min(site_units, offered + half)
                remaining = max(0, offered - site_units)
                if abs(cache_load.get(node, 0) - remaining) > 1:
                    raise ValueError("Second-stage source load does not deduct the local allocation")
            else:
                if not node.startswith("A"):
                    raise ValueError(f"Unclassified non-tower cache target {node}")
                local_lo = local_hi = 0
            lower = (remote + local_lo - site_units) * quantum
            upper = (remote + local_hi - site_units) * quantum
            if upper <= 0:
                continue
            record = dict(design=key[0], event=key[1], seed=key[2], hour=key[3], site=node,
                          routed_gbps=float(remote * quantum), capacity_gbps=float(SITE_GBPS),
                          local_lower_gbps=float(local_lo * quantum), local_upper_gbps=float(local_hi * quantum),
                          excess_lower_gbps=float(lower), excess_upper_gbps=float(upper))
            (overages if lower > 0 else unresolved).append(record)

    return {
        "scope": "Within-workflow cross-stage feasibility review of archived synthetic D28 snapshots.",
        "source": {"archive_sha256": protocol["archive_sha256"], "member": SOURCE_MEMBER,
                   "member_sha256": SOURCE_HASH, "capacity_gbps_per_install": float(SITE_GBPS),
                   "class_shares": {"critical": float(CRITICAL_SHARE), "cacheable": float(CACHE_SHARE),
                                    "other": float(OTHER_SHARE)},
                   "basis": "multilayer_engine.py lines 22 and 26 declare the installation limit and class shares. Lines 232, 238 and 240 serve the tower locally, subtract that demand from the remote queue and offer its full installation limit again as a sink. Four captured calls per snapshot are ordered critical, cache-site, cache-gateway and other."},
        "inputs_sha256": {name: digest(directory / name) for name in ("stages.csv", "problems.json.gz")},
        "audit_sha256": digest(Path(__file__)),
        "native_unit_gbps": float(quantum),
        "rounding": "Local cache consumption at a tower is min(1.2 Gb/s, admitted tower load times 0.18). The captured critical source capacity is this offered class load rounded to the nearest 0.0001 Gb/s before the cap. The audit propagates both half-unit bounds using rational arithmetic. Routed sink consumption is already integral in the native network model.",
        "assumption": "The documented per-install 1.2 Gb/s cache limit is shared by local and remote traffic through that installation. All captured cache-sink capacities equal this limit.",
        "snapshots": len(checked_snapshots), "site_snapshot_checks": site_checks,
        "confirmed_overages": overages, "uncertain_overages_from_rounding": unresolved,
        "consequence": "Each stage can be independently optimal while their combined cache use exceeds the installation rating. Re-optimization with explicit shared residual capacity is needed to quantify the change in end-to-end service."
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=HERE / "results")
    parser.add_argument("--archive", type=Path, help="also verify the identity of the owner source used in the audit")
    parser.add_argument("--write-new", type=Path, help="save a new result file")
    args = parser.parse_args()
    result = audit(args.results)
    if args.archive:
        if digest(args.archive) != result["source"]["archive_sha256"]:
            parser.error("Archive SHA-256 differs")
        with ZipFile(args.archive) as archive:
            if hashlib.sha256(archive.read(SOURCE_MEMBER)).hexdigest() != SOURCE_HASH:
                parser.error("Source member SHA-256 differs")
    if args.write_new:
        with args.write_new.open("x", encoding="utf-8", newline="\n") as fp:
            json.dump(result, fp, indent=2, allow_nan=False)
            fp.write("\n")
    elif result != json.loads((args.results / "site_capacity.json").read_bytes()):
        raise SystemExit("Site capacity audit differs from the saved finding")
    print(f"{result['site_snapshot_checks']} installation checks, {len(result['confirmed_overages'])} confirmed overages")
