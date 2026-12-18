#!/usr/bin/env python3
"""Score a replicator's Tier 2 output against the frozen expected values.

Run this only after the SHA-256 of tier2.json has been registered. The script holds
expected values and tolerances; it deliberately contains no code that derives them
from the archived data.

    python 08_External_Replication/check_tier2.py path/to/tier2.json [--registered-sha256 HEX]

tier2.json holds the keys of expected/tier2_expected.json "quantities", plus a
"rule_audit" object with the keys of its "rule_audit" section.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kitlib import KIT, sha256_file  # noqa: E402


def score(section_expected, section_observed, label):
    rows, ok = [], True
    for key, spec in section_expected.items():
        if not isinstance(spec, dict) or "expected" not in spec:
            continue
        if key not in section_observed:
            rows.append((label, key, spec["expected"], None, "MISSING"))
            ok = False
            continue
        obs = section_observed[key]
        try:
            good = abs(float(obs) - float(spec["expected"])) <= float(spec["tolerance"]) + 1e-12
        except (TypeError, ValueError):
            good = False
        ok &= good
        rows.append((label, key, spec["expected"], obs, "ok" if good else "DIFFERS"))
    return ok, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tier2_json")
    parser.add_argument("--registered-sha256", help="hash filed with the registration before this check")
    args = parser.parse_args()
    digest = sha256_file(args.tier2_json)
    if args.registered_sha256 and args.registered_sha256.lower() != digest:
        raise SystemExit(f"tier2.json hash {digest} does not match the registered hash; Tier 2 is a protocol deviation")
    expected = json.loads((KIT / "expected" / "tier2_expected.json").read_text(encoding="utf-8"))
    observed = json.loads(Path(args.tier2_json).read_text(encoding="utf-8"))
    ok_q, rows_q = score(expected["quantities"], observed, "quantity")
    ok_a, rows_a = score(expected["rule_audit"], observed.get("rule_audit", {}), "rule_audit")
    for label, key, exp, obs, verdict in rows_q + rows_a:
        print(f"{verdict:8s} {label:10s} {key:36s} expected={exp} observed={obs}")
    status = "PASS" if ok_q and ok_a else "FAIL"
    print(f"\ntier2.json sha256: {digest}")
    print(f"Tier 2: {status}")
    sys.exit(0 if status == "PASS" else 1)


if __name__ == "__main__":
    main()
