"""Run original source pairs on fresh inputs and repeat them in reverse order."""
import argparse
import json
import math
from pathlib import Path
import random
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.continuum.native.panel import BUNDLE, Panel
from bridge.continuum.native.instruments import SWITCHES
from bridge.kit.engine import digest, need


def check(seed):
    panel = Panel()
    rng = random.Random(seed)
    cases = {d: [[rng.randrange(1_000_000, 90_000_000), 1 if d in SWITCHES else rng.choice([.5, 1.5])]]
             for d in sorted(panel.entries)}
    print("Executing", len(cases), "registered pairs with seed", seed, flush=True)
    normal = panel.run(cases, "Primary")
    print("Repeating with arm order reversed", flush=True)
    reverse = panel.run(cases, "Reversed", reverse=True)
    records = []
    for d in cases:
        a, b = normal[d][0], reverse[d][0]
        for arm in ("reference", "probe"):
            left, right = a[arm], b[arm]
            need(left["setting"] == right["setting"] and left["workload_hash"] == right["workload_hash"],
                 f"{d} fixture mismatch")
            for key, value in left["values"].items():
                need(math.isclose(value, right["values"][key], rel_tol=1e-9, abs_tol=1e-9),
                     f"{d} {arm} order-dependent endpoint {key}.")
        records.append(dict(domain=d, seed=a["seed"], dose=a["dose"], reference=a["reference"], probe=a["probe"],
                            kernel=panel.entries[d]["kernel"], factor=panel.entries[d]["factor"],
                            reverse_hash=digest([b["reference"], b["probe"]])))
    return dict(seed=seed, source=BUNDLE, registry=panel.fingerprint, cases=records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    report = check(secrets.randbits(48) if args.seed is None else args.seed)
    if args.save:
        with args.save.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(report, stream, allow_nan=False, sort_keys=True, indent=2)
            stream.write("\n")
    print("Verified both arm orders for", len(report["cases"]), "domains.")
