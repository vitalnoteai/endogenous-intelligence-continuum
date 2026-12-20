"""Test constant-power headroom as a discharge weight, followed by paced recharge."""

import argparse
from dataclasses import replace
import gzip
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from probe import HERE, SPEC, load, need, sha


P2 = json.loads((HERE / "redistribution.json").read_bytes())
ETA = 0.971 * 0.986 * 0.995
DT = 0.25


def horizon_power(voltage, resistance, slope, budget_ah, slots):
    """A constant AC commitment feasible at every slot for a series string."""
    low, high = 0.0, 31.25
    for _ in range(50):
        p = (low + high) / 2
        dc = p * 1000 / ETA
        used = 0.0
        for _ in range(slots):
            v = voltage - slope * used
            discriminant = v * v - 4 * resistance * dc
            if not 390 < v < 620 or discriminant <= 0:
                break
            current = 2 * dc / (v + math.sqrt(discriminant))
            used += current * DT
            if current > 140 or used > budget_ah:
                break
        else:
            low = p
            continue
        high = p
    return low


def dispatch(v, floor, slots):
    caps = []
    for j, mask in enumerate(v["available"]):
        active = v["cap"][j, mask]
        margin = float(((v["soc"][j, mask] - floor) * active).min())
        response = float((4 / active).sum())
        max_kw = horizon_power(float(v["vstrings"][j]), len(active) * 20 * 0.00045, response, margin, slots)
        caps.append(min(max_kw, float(v["power_limits"][j])))
    total = math.fsum(caps)
    scale = min(1.0, 200 / total) if total > 0 else 0.0
    v["allocation"][:] = [p * scale for p in caps]


def measure(m, design, case, seed):
    import numpy as np
    opening, terminal, steps = {}, {}, []
    debts, offer = np.zeros(8), np.zeros(8)

    def monitor(frame, event, arg):
        if frame.f_code is not m.simulate.__code__:
            return None
        if event != "line" or frame.f_lineno not in (156, 207, 223, 259):
            return monitor
        v = frame.f_locals
        i = int(v["step"])
        if frame.f_lineno == 156:
            offer.fill(0)
            if i == 0:
                opening.update({k: v[k].tolist() for k in ("soc", "cap", "temp")})
        elif frame.f_lineno == 207:
            dispatch(v, 0.1 + design.reserve_frac, 16 - i)
        elif frame.f_lineno == 223:
            offer[:] = v["charge_kw"]
            current = np.maximum(0, debts) / ((44 - i) * DT)
            resistance = v["available"].sum(axis=1) * 20 * 0.00045
            v["charge_kw"][:] = np.minimum(offer, current * (v["vstrings"] + current * resistance) / (1000 * ETA))
        else:
            debts[:] += v["amps"] * DT
            steps.append({
                "index": i, "available_modules": v["available"].sum(axis=1).tolist(),
                "volts": v["vstrings"].tolist(), "amps": v["amps"].tolist(),
                "delivered_kw": v["allocation"].tolist(), "charge_offer_kw": offer.tolist(),
                "charge_kw": v["charge_kw"].tolist(), "cooling_kw": v["cool_kw"],
                "electronics_kw": v["electronics_kw"], "max_temp_C": float(v["temp"].max()),
                "min_soc": float(v["soc"].min()), "max_soc": float(v["soc"].max()),
            })
            if i == 95:
                terminal.update({k: v[k].tolist() for k in ("soc", "temp")})
        return monitor

    before = sys.gettrace()
    try:
        sys.settrace(monitor)
        result = m.simulate(design, scenario=case["scenario"], seed=seed, duration_h=24, dt_h=DT, event_module=(0, 0))
    finally:
        sys.settrace(before)
    need(len(steps) == 96 and opening and terminal, "Incomplete replay")
    return {"arm": "redistributed", "terminal": terminal, "steps": steps,
            "native_metrics": {k: v for k, v in result.items() if k != "trace"}}, opening


def worker(args):
    sys.path.insert(0, str(HERE.parents[1] / "protocols/reference_contract"))
    from worker import configure_resources
    mask, peak = configure_resources()
    case = SPEC["cases"][args.index]
    with TemporaryDirectory() as tmp:
        module, design = load(args.archive, Path(tmp))
        start = time.perf_counter()
        run, opening = measure(module, replace(design, reserve_frac=case["reserve"]), case, args.seed)
    return {"case": case["id"], "seed": args.seed, "opening": opening, "arms": [run],
            "affinity": mask, "peak_process_bytes": peak(), "wall_seconds": time.perf_counter() - start}


def run(args):
    import platform
    import numpy as np
    need((platform.python_version(), np.__version__) == ("3.14.3", "2.5.4"), "Unexpected runtime")
    for filename, key in (("probe.py", "original_runner_sha256"), ("protocol.json", "original_protocol_sha256"),
                          ("runs.json.gz", "original_receipt_sha256")):
        need(sha((HERE / filename).read_bytes()) == P2[key], "Earlier source or evidence differs")
    env = os.environ.copy()
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[var] = "1"
    receipt = {"id": P2["id"], "probe_sha256": sha(Path(__file__).read_bytes()),
               "protocol_sha256": sha((HERE / "redistribution.json").read_bytes()), "records": []}
    for index, _ in enumerate(SPEC["cases"]):
        for seed in SPEC["seeds"]:
            cmd = [sys.executable, "-B", __file__, str(args.archive), "--index", str(index), "--seed", str(seed)]
            child = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, check=True, timeout=60)
            receipt["records"].append(json.loads(child.stdout))
    args.output.write_bytes(gzip.compress(json.dumps(receipt, separators=(",", ":")).encode(), mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--index", type=int)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.index is not None:
        print(json.dumps(worker(args), allow_nan=False, default=lambda value: value.item()))
    elif args.output is not None:
        run(args)
    else:
        parser.error("--output is required")
