"""Validate saved process counters and existing native probe identities."""

import argparse
import json
from pathlib import Path

from measure import BUNDLE, DOMAINS, HERE, THREAD_BUDGET, TIMEOUT, checksum, paths


def check(receipt):
    rows = receipt["launches"]
    sequence = [(d, 1) for d in DOMAINS] + [(d, 2) for d in reversed(DOMAINS)]
    if [(r["domain"],r["repetition"]) for r in rows] != sequence:
        raise ValueError("The two complete passes must have opposite execution order")
    if (receipt["bundle_sha256"] != BUNDLE or receipt["tool_sha256"] != checksum(HERE/"measure.py")
            or receipt["launch_thread_limits"] != THREAD_BUDGET or receipt["per_child_wall_timeout_s"] != TIMEOUT
            or receipt["concurrency_within_meter"] != 1 or receipt["measured_electrical_energy_kwh"] is not None):
        raise ValueError("Measurement policy or instrument identity differs")
    slots = receipt["host"]["inherited_logical_processors"]
    if slots != int(receipt["host"]["inherited_affinity_mask"],16).bit_count() or slots < 1:
        raise ValueError("Invalid processor budget")
    for index, row in enumerate(rows, 1):
        runner, frozen = paths(row["domain"])
        if (row["native_output_sha256"] != checksum(frozen)
                or receipt["supervised_runners_sha256"][runner.name] != checksum(runner)):
            raise ValueError("Numerical output or supervised runner identity differs")
        if (row["job_process_count"] != 1 or row["execution_order"] != index
                or row["peak_working_set_bytes"] <= 0 or row["kernel_cpu_100ns"]<0 or row["user_cpu_100ns"]<=0):
            raise ValueError("Missing or incomplete native counters")
        if (row["cpu_seconds"] != (row["kernel_cpu_100ns"]+row["user_cpu_100ns"])/1e7
                or row["wall_seconds"] != row["wall_ns"]/1e9 or not 0<row["wall_seconds"]<=TIMEOUT
                or row["cpu_seconds"]>slots*row["wall_seconds"]+.032):
            raise ValueError("Counter conversion or interval consistency failure")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, nargs="?", default=HERE/"receipt.json")
    args = parser.parse_args()
    rows = check(json.loads(args.receipt.read_bytes()))
    print("domain wall_s_range CPU_s_range peak_working_set_MiB_range")
    for domain in DOMAINS:
        group = [r for r in rows if r["domain"] == domain]
        ranges = []
        for metric, divisor in (("wall_seconds",1),("cpu_seconds",1),("peak_working_set_bytes",2**20)):
            values=[r[metric]/divisor for r in group]
            ranges.append(f"{min(values):.3f}..{max(values):.3f}")
        print(domain, *ranges)
