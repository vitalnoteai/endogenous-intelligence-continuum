"""Outside evaluator. Generate fresh labels only here. No challenge is registered as a skill."""
import argparse
import json
import math
import os
from pathlib import Path
import random
import secrets
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bridge.registry import execute
from bridge.continuum.learning import audit


def trial(seed, family):
    rng = random.Random(seed)
    slope = rng.choice((-1, 1)) * rng.uniform(.2, 5)
    bias = rng.uniform(11, 113)
    i, j, k = rng.sample(range(3), 3)
    tolerance = .01 if family == "noise" else 1e-6
    # Supplied worlds and expected answers exist in this process only.
    def outcome(x):
        a, b, c = x[i], x[j], x[k]
        if family == "offset":
            return a + b + 1
        if family == "interaction":
            return slope * a * max(b, c) - bias
        if family == "noise":
            return slope * min(a, b) + bias + rng.uniform(-.002, .002)
        if family == "lag":
            return slope * x[3 + i] + bias
        if family == "unrepresented":
            return math.sin(a)
        if family == "shuffled":
            return rng.random()
        if family == "null":
            return x[0]
        raise ValueError("Unknown challenge")

    features = [f"n{v}" for v in rng.sample(range(1000), 3)]
    raw = [[rng.uniform(-4, 4) for _ in range(3)] for _ in range(72)]
    rows = [",".join(features + ["reading"])]
    for t, x in enumerate(raw):
        y = outcome(x + (raw[t-1] if t else [0]*3))
        rows.append(",".join(map(str, [*x, y])))
    result = execute("eic.learn", dict(project=str(seed), csv_text="\n".join(rows), lags=int(family == "lag"),
                                       probes=2, tolerance=tolerance))["result"]["data"]
    # Post-commit independent challenge beyond the ordinary sampling range.
    hits = removed = 0
    for _ in range(32):
        point = [rng.uniform(-9, 9) for _ in range(result["program"]["width"])]
        y = outcome(point)
        hits += abs(audit(result["program"], point) - y) <= tolerance
        removed += abs(point[0] - y) <= tolerance
    return dict(seed=seed, family=family, status=result["state"], outside_hits=hits, identity_hits=removed,
                program=result["program"], visits=sum(a["visits"] for a in result["attempts"]),
                observations=result["observations"], withheld=result["score"], tolerance=tolerance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    seed = args.seed if args.seed is not None else secrets.randbits(40)
    families = dict(offset=20, interaction=8, lag=8, noise=8, null=8, shuffled=8, unrepresented=8)
    protocol = dict(seed=seed, families=families, external_per_task=32,
                    primary="all 32 external predictions within tolerance on a qualified method",
                    controls="identity on identical inputs, shuffled labels, outside-language sine")
    print(protocol, flush=True)
    trials, summary = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["EIC_STATE_DIR"] = tmp
        for name, count in families.items():
            batch = [trial(seed + len(trials) + i, name) for i in range(count)]
            trials.extend(batch)
            summary[name] = dict(count=count, held=sum(t["status"] == "held" for t in batch),
                                 passed=sum(t["status"] == "trial" and t["outside_hits"] == 32 for t in batch),
                                 identity_passed=sum(t["identity_hits"] == 32 for t in batch))
            print(name, summary[name], flush=True)
    with args.out.open("x", encoding="utf-8") as dst:
        json.dump(dict(protocol=protocol, summary=summary, trials=trials), dst, indent=2, allow_nan=False)
        dst.write("\n")


if __name__ == "__main__":
    main()
