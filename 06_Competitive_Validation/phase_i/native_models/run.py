"""Rebuild records for the two historical resource-accounting experiments."""

import argparse
import gzip
import json
from pathlib import Path

import settlement
import telecom


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("telecom_archive", type=Path)
    parser.add_argument("settlement_archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    summary = {}
    result = {}
    for domain, run, source in [("D28",telecom.run,args.telecom_archive),
                                ("D30",settlement.run,args.settlement_archive)]:
        rows, findings = run(source)
        raw = (json.dumps(rows, sort_keys=True, separators=(",",":"),allow_nan=False)+"\n").encode()
        result[f"{domain}_cases.json.gz"] = gzip.compress(raw,mtime=0)
        summary[domain] = dict(findings, case_data_sha256=telecom.sha(raw))
    result["findings.json"] = (json.dumps(summary, indent=2, sort_keys=True,allow_nan=False)+"\n").encode()
    if not args.verify:
        args.destination.mkdir(parents=True,exist_ok=False)
    for name,data in result.items():
        path = args.destination/name
        if args.verify:
            stored = path.read_bytes()
            if name.endswith(".gz"):
                stored,data = gzip.decompress(stored),gzip.decompress(data)
            if stored != data:
                raise ValueError(f"{name} reproducibility mismatch")
        else:
            path.write_bytes(data)
    print(f"D28 {summary['D28']['cases']} snapshots. D30 {summary['D30']['cases']} arms.")


if __name__ == "__main__":
    main()
