"""Execute a paired information crossover in the hash-pinned D30 simulator."""
import argparse
import concurrent.futures
import hashlib
import itertools
import json
import math
import os
import platform
import statistics
import sys
import tempfile
from dataclasses import astuple
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from zipfile import ZipFile

import numpy
from scipy import __version__ as scipy_version
from scipy.stats import t

HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "protocol.json").read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    encoded = json.dumps(value, indent=2, allow_nan=False) + "\n"
    temp = path.with_suffix(".tmp")
    temp.write_bytes(encoded.encode("utf-8"))
    os.replace(temp, path)


def execute_seed(args):
    archive_path, seed, output = args
    with ZipFile(archive_path) as archive:
        code = archive.read(PROTOCOL["member"])
    if digest(code) != PROTOCOL["kernel_sha256"]:
        raise ValueError("D30 source hash differs")
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "financial_engine.py"
        path.write_bytes(code)
        spec = spec_from_file_location("financial_engine", path)
        model = module_from_spec(spec)
        sys.modules[spec.name] = model
        spec.loader.exec_module(model)
        generate = model.make_workload
        rows = []
        for scenario in PROTOCOL["scenarios"]:
            events = generate(seed, scenario)
            # Frozen transaction dataclasses. Return fresh containers to every arm.
            def workload(run_seed, run_scenario):
                if (run_seed, run_scenario) != (seed, scenario):
                    raise ValueError("Workload identity differs")
                return [list(interval) for interval in events]

            model.make_workload = workload
            arrivals = [tx for interval in events for tx in interval]
            workload_hash = hashlib.sha256()
            for tx in arrivals:
                workload_hash.update((json.dumps(astuple(tx), separators=(",", ":")) + "\n").encode())
            for design, signal in itertools.product(PROTOCOL["architectures"], PROTOCOL["signals"]):
                model.DESIGNS[design]["contagion_gate"] = signal == "consortium"
                result = model.simulate(design, scenario, seed, retain_events=True)
                states = result.pop("final_states")
                audit = result.pop("balance_audit")
                result.pop("entries")
                finalized = result.pop("events")
                legitimate = sum(not tx.fraud and not tx.sanctioned and states[tx.id] == "settled_final"
                                 for tx in arrivals)
                if (not result["total_money_conserved"] or result["negative_balances"] or result["duplicate_finality"]
                        or result["created"] != len(arrivals) or len(states) != len(arrivals)
                        or result["settled"] != len(finalized) or legitimate != len(finalized) - result["fraud_settled"]
                        or result["terminal_backlog"] != sum(s == "queued" for s in states.values())
                        or len(audit) != model.TICKS):
                    raise ValueError(f"Settlement integrity failed at {seed}/{scenario}/{design}/{signal}")
                rows.append(dict(result, signal=signal, workload_sha256=workload_hash.hexdigest(),
                                 legitimate_finalized=legitimate, terminal_reserve_usd=audit[-1]["total_reserve_usd"]))
        write_json(output / f"seed_{seed}.json", rows)


def summarize(output):
    rows = [row for seed in PROTOCOL["seeds"]
            for row in json.loads((output / f"seed_{seed}.json").read_bytes())]
    indexed = {(r["seed"], r["scenario"], r["architecture"], r["signal"]): r for r in rows}
    expected = set(itertools.product(PROTOCOL["seeds"], PROTOCOL["scenarios"],
                                     PROTOCOL["architectures"], PROTOCOL["signals"]))
    if len(rows) != len(expected) or indexed.keys() != expected:
        raise ValueError("Missing, duplicate or unexpected case")
    reference, candidate = PROTOCOL["architectures"]
    contrasts = {"native_pair": ("base", "consortium"), "equal_base": ("base", "base"),
                 "equal_consortium": ("consortium", "consortium")}
    n = len(PROTOCOL["seeds"])
    critical = t.ppf(.975, n - 1)
    summary = {}
    for scenario in PROTOCOL["scenarios"]:
        summary[scenario] = {}
        for contrast, (ref_signal, cand_signal) in contrasts.items():
            paired = [(indexed[seed, scenario, reference, ref_signal], indexed[seed, scenario, candidate, cand_signal])
                      for seed in PROTOCOL["seeds"]]
            if any(a["workload_sha256"] != b["workload_sha256"] for a, b in paired):
                raise ValueError("Mismatched paired workloads")
            differences = {}
            for metric in PROTOCOL["endpoints"]:
                deltas = [float(b[metric]) - float(a[metric]) for a, b in paired]
                mean = statistics.mean(deltas)
                width = critical * statistics.stdev(deltas) / math.sqrt(n)
                differences[metric] = {"mean_delta": mean, "ci95": [mean - width, mean + width]}
            summary[scenario][contrast] = differences
    return {"evidence": "simulated_native_settlement", "n_arm_runs": len(rows),
            "independent_seeds": n, "differences": "G3 minus RTGS", "scenarios": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path, help="Owner archive, required for fresh execution")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--verify", action="store_true", help="Recompute the summary from preserved arm rows")
    args = parser.parse_args()
    if args.verify:
        if summarize(args.output) != json.loads((args.output / "summary.json").read_bytes()):
            raise SystemExit("D30 summary differs")
        print("D30 paired arithmetic verified")
        return
    if not args.archive or digest(args.archive.read_bytes()) != PROTOCOL["archive_sha256"]:
        parser.error("Provide the matching owner archive")
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "environment.json", {
        "python": platform.python_version(), "platform": platform.platform(), "numpy": numpy.__version__,
        "scipy": scipy_version, "protocol_sha256": digest((HERE / "protocol.json").read_bytes()),
        "runner_sha256": digest(Path(__file__).read_bytes()), "workers": args.workers,
    })
    jobs = [(args.archive, seed, args.output) for seed in PROTOCOL["seeds"]]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(execute_seed, jobs))
    summary = summarize(args.output)
    write_json(args.output / "summary.json", summary)
    print(f"D30 arm runs: {summary['n_arm_runs']}")


if __name__ == "__main__":
    main()
