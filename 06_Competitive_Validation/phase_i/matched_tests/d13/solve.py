"""Independently solve the frozen original-dispatch LPs under a common process budget."""
import argparse
import gzip
import hashlib
from importlib.metadata import distribution, version
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from generate import HERE, P, sha


def builds():
    from scipy.optimize._highspy import _core
    import swiglpk
    import swiglpk._swiglpk as binding
    files = [Path(_core.__file__), Path(binding.__file__)]
    for distname in ("scipy", "swiglpk"):
        dist = distribution(distname)
        files.extend(Path(dist.locate_file(f)) for f in dist.files if str(f).endswith(".dll"))
    return {"versions": {k: platform.python_version() if k == "python" else version(k) for k in P["versions"]},
            "highs": ".".join(str(getattr(_core, "HIGHS_VERSION_"+n)) for n in ("MAJOR","MINOR","PATCH")),
            "glpk": swiglpk.glp_version(), "binary_sha256": {f.name: sha(f.read_bytes()) for f in files}}


def resources():
    # Reuse the already verified Windows affinity and job-memory meter.
    resource_dir = HERE.parents[1] / "protocols/reference_contract"
    meter = resource_dir / "worker.py"
    if sha(meter.read_bytes()) != "3d99ace1c7e486a614c5c6d8f5871456927a3298d5a871481084dfb7ff0e0909":
        raise ValueError("resource meter changed")
    sys.path.insert(0, str(resource_dir))
    from worker import configure_resources
    return configure_resources()


def csr(data):
    from scipy.sparse import csr_matrix
    return csr_matrix((data["values"], data["col"], data["ptr"]), shape=data["shape"])


def native(case):
    from scipy.optimize import linprog
    result = linprog(case["c"], A_eq=csr(case["eq"]), b_eq=case["beq"],
                     A_ub=csr(case["ub"]), b_ub=case["bub"], bounds=case["bounds"],
                     method=case["native_method"], options=case["native_options"])
    return {"status": int(result.status), "success": bool(result.success), "message": result.message,
            "iterations": result.nit, "primal": result.x.tolist() if result.x is not None else None}


def reference(case):
    import swiglpk as g
    prob = g.glp_create_prob()
    try:
        g.glp_set_obj_dir(prob, g.GLP_MIN)
        bounds = case["bounds"]
        g.glp_add_cols(prob, len(bounds))
        for j, ((lo, hi), cost) in enumerate(zip(bounds, case["c"], strict=True), 1):
            g.glp_set_col_bnds(prob, j, g.GLP_FX if lo == hi else g.GLP_DB, lo, hi)
            g.glp_set_obj_coef(prob, j, cost)
        eq_count, ub_count = len(case["beq"]), len(case["bub"])
        g.glp_add_rows(prob, eq_count + ub_count)
        for key, offset, direction in (("eq", 0, g.GLP_FX), ("ub", eq_count, g.GLP_UP)):
            a, rhs = case[key], case["b"+key]
            for row, value in enumerate(rhs):
                j = row + offset + 1
                g.glp_set_row_bnds(prob, j, direction, value if direction == g.GLP_FX else 0, value)
                lo, hi = a["ptr"][row:row+2]
                cols, vals = g.intArray(hi-lo+1), g.doubleArray(hi-lo+1)
                for k, idx in enumerate(range(lo, hi), 1):
                    cols[k], vals[k] = a["col"][idx]+1, a["values"][idx]
                g.glp_set_mat_row(prob, j, hi-lo, cols, vals)
        options = g.glp_smcp()
        g.glp_init_smcp(options)
        options.presolve, options.msg_lev, options.tm_lim = g.GLP_ON, g.GLP_MSG_OFF, 6000
        result = g.glp_simplex(prob, options)
        status = g.glp_get_status(prob)
        success = result == 0 and status == g.GLP_OPT
        return {"status": status, "return_code": result, "success": success, "iterations": g.glp_get_it_cnt(prob),
                "primal": [g.glp_get_col_prim(prob, j+1) for j in range(len(bounds))] if success else None,
                "eq_dual": [g.glp_get_row_dual(prob, j+1) for j in range(eq_count)] if success else None,
                "ub_dual": [g.glp_get_row_dual(prob, eq_count+j+1) for j in range(ub_count)] if success else None}
    finally:
        g.glp_delete_prob(prob)


def child(arm, path, index):
    affinity, peak = resources()
    current = builds()
    if current != json.loads((HERE/"builds.json").read_bytes()) or current["versions"] != P["versions"]:
        raise ValueError("unregistered solver environment")
    frozen = json.loads(gzip.decompress(path.read_bytes()))
    case = frozen["cases"][index]
    method = native if arm == "native" else reference
    begin, cpu = time.perf_counter(), time.process_time()
    res = method(case)
    res.update(case_id=case["id"], arm=arm, wall_s=time.perf_counter()-begin, cpu_s=time.process_time()-cpu,
               affinity_mask=affinity, job_peak_process_memory_bytes=peak())
    print(json.dumps(res, allow_nan=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path)
    ap.add_argument("--arm", choices=["native","reference"])
    ap.add_argument("--index", type=int)
    args = ap.parse_args()
    path = HERE / "instances.json.gz"
    raw = gzip.decompress(path.read_bytes())
    cases = json.loads(raw)
    if sha(raw) != "74ea53d0094103cda8ce678058838b609f5a92e02427bf3d828cae67331cdb66" or cases[
            "protocol_sha256"] != sha((HERE/"protocol.json").read_bytes()):
        raise ValueError("inputs differ from preregistration")
    if args.arm:
        child(args.arm, path, args.index)
        return
    if not args.output or args.output.exists():
        raise ValueError("supply a fresh --output")
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    rows = []
    for i in range(len(cases["cases"])):
        for arm in (("native","reference") if i % 2 == 0 else ("reference","native")):
            cp = subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),"--arm",arm,"--index",str(i)],
                                capture_output=True, timeout=60, env=env)
            if cp.returncode:
                raise ValueError(cp.stderr.decode(errors="replace")[-1800:])
            rows.append(json.loads(cp.stdout))
    if len({row["affinity_mask"] for row in rows}) != 1:
        raise ValueError("workers did not use the same processor")
    report = {"classification":"measured offline native LP solver component","input_sha256":sha(raw),
              "solver_script_sha256":sha(Path(__file__).read_bytes()),"builds_sha256":sha((HERE/"builds.json").read_bytes()),
              "process_memory_limit_per_arm_bytes":2147483648,"rows":rows}
    with args.output.open("xb") as f:
        f.write(gzip.compress(json.dumps(report, separators=(",",":"), allow_nan=False).encode(),mtime=0))
    print(json.dumps({"arm_runs":len(rows),"successful":sum(r["success"] for r in rows)}))


if __name__ == "__main__":
    main()
