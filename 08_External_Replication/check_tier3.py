#!/usr/bin/env python3
"""Score a replicator's Tier 3 enumeration against manuscript Equation 7.

tier3.csv has columns n,r,counted,policy where policy is "first_example" (each
incorrect candidate rejected on its first example) or "all_examples" (each
incorrect candidate evaluated on all five examples). Every (n, r) cell for
n in {1,2,4,8,16,32,64} and r in {1,2,3} must be present for both policies.

    first_example:  C_n(r) = (2n + 4) r + 10n
    all_examples:   C_n(r) = 5 (2n + 4) r + 10n

    python 08_External_Replication/check_tier3.py path/to/tier3.csv [--spec-insufficient "rule that had to be guessed"]
"""
import argparse
import csv
import sys

NS = [1, 2, 4, 8, 16, 32, 64]
RS = [1, 2, 3]
FORMULA = {
    "first_example": lambda n, r: (2 * n + 4) * r + 10 * n,
    "all_examples": lambda n, r: 5 * (2 * n + 4) * r + 10 * n,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tier3_csv")
    parser.add_argument("--spec-insufficient", action="append", default=[], help="a rule the replicator had to invent; repeatable")
    args = parser.parse_args()
    seen = {}
    with open(args.tier3_csv, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = (row["policy"].strip(), int(row["n"]), int(row["r"]))
            seen[key] = int(row["counted"])
    ok = True
    for policy, formula in FORMULA.items():
        for n in NS:
            for r in RS:
                want = formula(n, r)
                got = seen.get((policy, n, r))
                verdict = "ok" if got == want else ("MISSING" if got is None else "DIFFERS")
                ok &= verdict == "ok"
                print(f"{verdict:8s} {policy:14s} n={n:<3d} r={r} counted={got} formula={want}")
    if args.spec_insufficient:
        print("\nTier 3: SPEC INSUFFICIENT")
        for rule in args.spec_insufficient:
            print(f"  invented rule: {rule}")
        sys.exit(2)
    print(f"\nTier 3: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
