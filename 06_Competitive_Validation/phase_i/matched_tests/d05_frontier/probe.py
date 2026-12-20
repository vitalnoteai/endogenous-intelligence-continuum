"""Probe a fixed incremental-cost witness through the authenticated native interface."""

import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from frontier import CONDITIONS, DATA, FLOWS, HERE, PROBE_F, PROBE_H, SPEC, quality, require
from hydrology import qualifies
from prepare import prepare, sha
from study import configure, load_native


def worker(bundle, index):
    mask, peak = configure()
    require(prepare(bundle) == DATA, "Native inputs differ from frozen workload")
    module = load_native(bundle)
    design_args = {key: value for key, value in DATA["design"].items() if key != "cost"}
    design_args.update(intensity_h=float(PROBE_H), intensity_f=float(PROBE_F))
    design = module.Design(**design_args)
    require(design.feasible() and abs(design.cost - 8) < 1e-10, "Capital exceeded")
    condition = CONDITIONS[index]
    q = quality(DATA, condition)
    trials = []

    def evaluate(x):
        metrics, rows = module.simulate([flow + x for flow in FLOWS], design, reserve=0, quality=q, rows=True)
        eligible = qualifies(rows, q)
        trials.append({"x": x, "metrics": metrics, "rows": rows, "eligible": eligible})
        return eligible

    start, cpu = time.perf_counter(), time.process_time()
    if evaluate(0):
        high = 0
    else:
        low, high = 0, 2048
        require(evaluate(high), "Supply bracket did not close")
        while high - low > 1:
            middle = (high + low) // 2
            if evaluate(middle):
                high = middle
            else:
                low = middle
    return {"condition": condition["id"], "minimum_blocks": high, "design": design_args,
            "quality_sha256": sha(json.dumps(q).encode()), "trials": trials, "affinity": mask,
            "peak_process_bytes": peak(), "wall_seconds": time.perf_counter() - start,
            "cpu_seconds": time.process_time() - cpu}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--index", type=int)
    args = parser.parse_args()
    if args.index is not None:
        print(json.dumps(worker(args.archive, args.index), allow_nan=False, default=lambda value: value.item()))
    else:
        if not args.output:
            parser.error("Specify --output for the measurement archive")
        env = os.environ.copy()
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
            env[name] = "1"
        receipt = {"id": SPEC["id"], "files": {name: sha((HERE / name).read_bytes()) for name in
                   ("protocol.json", "frontier.py", "probe.py")}, "runs": []}
        for i in range(len(CONDITIONS)):
            command = [sys.executable, "-B", __file__, str(args.archive), "--index", str(i)]
            result = subprocess.run(command, env=env, timeout=60, check=True, stdout=subprocess.PIPE)
            receipt["runs"].append(json.loads(result.stdout))
        args.output.write_bytes(gzip.compress(json.dumps(receipt, separators=(",", ":")).encode(), mtime=0))
