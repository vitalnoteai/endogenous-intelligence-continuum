"""Run the unchanged D05 model and an independent HiGHS firm-service optimization."""

import argparse
import gzip
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from hydrology import CAPACITY, INITIAL, RETENTION, certify, full_service_draws, qualifies, reference_accounts
from prepare import HERE, SPEC, prepare, quality, require, sha, sources


def configure():
    meter = HERE.parents[1] / "protocols/reference_contract/worker.py"
    expected = SPEC["environment"]
    require(sha(meter.read_bytes()) == expected["sha256"]["worker.py"], "Resource meter changed")
    sys.path.insert(0, str(meter.parent))
    from worker import configure_resources
    affinity, peak = configure_resources()

    import numpy as np
    import scipy
    from scipy.optimize._highspy import _core
    files = [Path(sys.executable), Path(np._core._multiarray_umath.__file__), Path(_core.__file__), meter]
    actual = {
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
        "highs": ".".join(str(getattr(_core, "HIGHS_VERSION_" + part)) for part in ("MAJOR", "MINOR", "PATCH")),
        "sha256": {p.name: sha(p.read_bytes()) for p in files},
    }
    require(actual == expected, "Executable build differs from the frozen environment")
    return affinity, peak


def load_native(bundle):
    raw, _, _ = sources(bundle)
    with TemporaryDirectory() as staging:
        module_path = Path(staging) / "aquatic_engine.py"
        module_path.write_bytes(raw)
        spec = importlib.util.spec_from_file_location("aquatic_engine", module_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
    return module


def native(data, q, module):
    design = module.Design(**{k: v for k, v in data["design"].items() if k != "cost"})
    require(design.feasible() and abs(design.cost - 6.4) < 1e-10, "Unexpected design")
    trials = {}

    def evaluate(x):
        if x not in trials:
            inflow = [f + x for f in data["inflow"]]
            metrics, rows = module.simulate(inflow, design, reserve=0, quality=q, rows=True)
            trials[x] = {"addition": x, "eligible": qualifies(rows, q), "metrics": metrics, "rows": rows}
        return trials[x]["eligible"]

    if evaluate(0):
        high = 0
    else:
        low, high = 0, 2048
        require(evaluate(high), "Native upper bracket failed")
        while high - low > 1:
            middle = (low + high) // 2
            if evaluate(middle):
                high = middle
            else:
                low = middle
    return {"integer_minimum": high, "trials": list(trials.values())}


def reference(data, q):
    import numpy as np
    from scipy.optimize import linprog

    inflows = data["inflow"]
    size = len(inflows)
    # Column zero is the annual supplement. Remaining columns are storage followed by spill.
    objective = np.zeros(1 + 2 * size)
    objective[0] = 1
    constraints = np.zeros((size, len(objective)))
    rhs = np.empty(size)
    for i, (flow, demand) in enumerate(zip(inflows, full_service_draws(q), strict=True)):
        constraints[i, 0] = -1
        constraints[i, 1 + i] = 1
        constraints[i, 1 + size + i] = 1
        rhs[i] = flow - float(demand)
        if i:
            constraints[i, i] = -float(RETENTION)
        else:
            rhs[i] += float(RETENTION) * INITIAL
    bounds = [(0, CAPACITY)] * (size - 1) + [(INITIAL, CAPACITY)] + [(0, None)] * size

    def solve(upper):
        result = linprog(objective, A_eq=constraints, b_eq=rhs, bounds=[(0, upper), *bounds],
                         method="highs-ds", options={"presolve": True, "time_limit": 15.0})
        return {"status": result.status, "message": result.message, "iterations": result.nit,
                "objective": result.fun, "primal": result.x.tolist() if result.x is not None else None}

    zero = solve(0)
    free = solve(None)
    proof = certify(inflows, q)
    return {"zero": zero, "continuous": free, "certificate": proof, "physical_totals": reference_accounts(q, proof)}


def worker(args):
    affinity, peak = configure()
    frozen = json.loads((HERE / "inputs.json").read_bytes())
    require(prepare(args.archive) == frozen, "Frozen inputs differ from source")
    condition = SPEC["conditions"][args.index]
    q = quality(frozen, condition)
    module = load_native(args.archive) if args.arm == "native" else None
    if module:
        require(module.quality_series(len(q)).tolist() == frozen["quality"], "Default native quality stream changed")
    start, cpu = time.perf_counter(), time.process_time()
    result = native(frozen, q, module) if module else reference(frozen, q)
    result.update(arm=args.arm, condition=condition["id"], affinity=affinity,
                  wall_seconds=time.perf_counter() - start, cpu_seconds=time.process_time() - cpu,
                  peak_process_bytes=peak(), applied_quality_sha256=sha(json.dumps(q).encode()))
    print(json.dumps(result, allow_nan=False, default=lambda value: value.item()))


def run(args):
    env = os.environ.copy()
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[name] = "1"
    path = Path(__file__).resolve()
    files = ("protocol.json", "prepare.py", "inputs.json", "hydrology.py", "study.py")
    receipt = {"id": SPEC["id"], "files_sha256": {name: sha((HERE / name).read_bytes()) for name in files},
               "environment": SPEC["environment"], "runs": []}
    for i, _ in enumerate(SPEC["conditions"]):
        for arm in ("native", "reference"):
            command = [sys.executable, "-B", str(path), str(args.archive), "--arm", arm, "--index", str(i)]
            child = subprocess.run(command, env=env, check=True, stdout=subprocess.PIPE,
                                   timeout=SPEC["budget_per_arm_per_condition"]["process_wall_timeout_s"])
            receipt["runs"].append(json.loads(child.stdout))
    payload = json.dumps(receipt, allow_nan=False, separators=(",", ":")).encode()
    args.output.write_bytes(gzip.compress(payload, mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--arm", choices=("native", "reference"))
    parser.add_argument("--index", type=int)
    args = parser.parse_args()
    if args.arm is not None:
        worker(args)
    elif args.output:
        run(args)
    else:
        parser.error("An output path is required")
