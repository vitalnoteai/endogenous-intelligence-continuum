#!/usr/bin/env python3
"""Fail if any archived RC-2.2 file differs from the released bytes.

The hashes below were taken from the RC-2.2 files when they were vendored (they match the
release's own manifest-sha256.txt, see archive/RC-2.2/PROVENANCE.md). RC-2.2 was superseded by
RC-3.0 on 2026-12-18 and is kept here unchanged, so a claim made against it stays checkable.
"""
import hashlib
import sys
from pathlib import Path

FROZEN = Path(__file__).resolve().parents[1] / "archive" / "RC-2.2"
EXPECTED = {
    "A_constraints_v2.2.csv": "53fae4a81066479bcd17fe6589e1eb57a513d254b48e4be22a183a29c0a618ba",
    "BCSOR_relations_v2.2.csv": "f6b0f39505861517635bd05dcaa1879927827e24d35f2e2f46cdf69b856784ee",
    "BCSO_classes_v2.2.csv": "128d65635fc826a6a2eeb9de45e9c8b7c62ea685e334c555a5583df2d8379ec3",
    "CM_levels_v2.2.csv": "1f6e54c0da6746cce89993ede851e6a1563380a02b2cbd674e1244349ddc4e47",
    "Mapping_kinds_v2.2.csv": "d0241684e35642be70a0896592084f1b7fc781a9a22733368437cd32c83ea345",
    "TM_levels_v2.2.csv": "41bc8c446e4a3cb4ee20e21a607dac6420e560746fade2e06b4ed4e0ec199ef9",
    "UBSRL_predicates_v2.2.csv": "d76a4413c877b6d01660db46a4654c6a953327905be033d00d9bfeb4d635fc44",
}

failures = 0
for name, digest in EXPECTED.items():
    got = hashlib.sha256((FROZEN / name).read_bytes()).hexdigest()
    ok = got == digest
    failures += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}")
extra = sorted(p.name for p in FROZEN.glob("*.csv") if p.name not in EXPECTED)
for name in extra:
    failures += 1
    print(f"FAIL unexpected file {name}")
print(f"Result: {'PASS' if not failures else f'FAIL ({failures})'}")
sys.exit(1 if failures else 0)
