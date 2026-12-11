"""Measure the published dispatch adapter on PYPOWER's case30pwl DC-OPF."""
import argparse
import csv
import hashlib
import importlib
import importlib.metadata
import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import highspy
import numpy as np
import scipy
import swiglpk as glp
from pypower.case30pwl import case30pwl
from pypower.ext2int import ext2int
from pypower.idx_brch import ANGMAX, ANGMIN, RATE_A
from pypower.idx_bus import BUS_TYPE, GS, PD, REF, VA
from pypower.idx_gen import GEN_BUS, PMAX, PMIN
from pypower.makeBdc import makeBdc
from pypower.ppoption import ppoption
from pypower.rundcopf import rundcopf
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
ADAPTER_DIR = HERE.parents[2] / "peak_validation/native_evidence/grid_matrix_reuse"
sys.path.insert(0, str(ADAPTER_DIR))
from persistent_highs import DispatchHighs, normalized_problem, require_ok, validate


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def case_lp():
    case = ext2int(case30pwl())
    bus, branch, gen = case["bus"], case["branch"], case["gen"]
    nb, ng = len(bus), len(gen)
    # Angles in radians, production in MW, and one hourly cost epigraph per generator.
    n = nb + 2 * ng
    bbus, bf, nodal_shift, flow_shift = makeBdc(case["baseMVA"], bus, branch)
    if np.any(nodal_shift) or np.any(flow_shift) or np.any(bus[:, GS]):
        raise ValueError("Expected the pinned case to have zero active shunts and phase shifts")
    if np.any(branch[:, ANGMIN] > -360) or np.any(branch[:, ANGMAX] < 360):
        raise ValueError("The pinned case has no binding branch-angle constraints")
    eq = np.zeros((nb, n))
    eq[:, :nb] = -bbus.toarray() * case["baseMVA"]
    eq[gen[:, GEN_BUS].astype(int), nb + np.arange(ng)] = 1
    flows = np.zeros((len(branch), n))
    flows[:, :nb] = bf.toarray() * case["baseMVA"]
    if np.any(branch[:, RATE_A] <= 0):
        raise ValueError("Expected finite positive ratings")
    ub_rows = [*flows, *(-flows)]
    ub_values = [*branch[:, RATE_A], *branch[:, RATE_A]]
    for j, curve in enumerate(case["gencost"]):
        if curve[0] != 1:
            raise ValueError("Expected piecewise linear costs")
        points = curve[4:4 + 2 * int(curve[3])].reshape(-1, 2)
        slopes = np.diff(points[:, 1]) / np.diff(points[:, 0])
        if np.any(np.diff(slopes) < 0):
            raise ValueError("Cost must be convex")
        for (mw, cost), slope in zip(points[:-1], slopes):
            row = np.zeros(n)
            row[nb + j], row[nb + ng + j] = slope, -1
            ub_rows.append(row)
            ub_values.append(slope * mw - cost)
    bounds = [(None, None)] * nb + list(zip(gen[:, PMIN], gen[:, PMAX])) + [(None, None)] * ng
    slack, = np.flatnonzero(bus[:, BUS_TYPE] == REF)
    angle = np.deg2rad(bus[slack, VA])
    bounds[slack] = (angle, angle)
    c = np.r_[np.zeros(nb + ng), np.ones(ng)]
    kw = dict(A_eq=eq, b_eq=bus[:, PD].copy(), A_ub=np.array(ub_rows),
              b_ub=np.array(ub_values), bounds=bounds)
    return c, kw


class NativeHighs:
    """Use the same model builder and simplex settings; retain the native basis."""
    def __init__(self):
        self.adapter = DispatchHighs()

    def solve(self, c, kw):
        if self.adapter.solver is None:
            self.adapter._build(normalized_problem(c, kw))
        else:
            rhs = kw["b_eq"]
            require_ok(self.adapter.solver.changeRowsBounds(
                len(rhs), np.arange(len(rhs), dtype=np.int32), rhs, rhs), "update RHS")
        solver = self.adapter.solver
        api_status = solver.run()
        status = solver.getModelStatus()
        if api_status != highspy.HighsStatus.kOk:
            return f"{api_status}/{status}", None, solver.getInfo().simplex_iteration_count
        if status == highspy.HighsModelStatus.kOptimal:
            return "optimal", np.array(solver.getSolution().col_value), solver.getInfo().simplex_iteration_count
        return str(status), None, solver.getInfo().simplex_iteration_count


class NativeGlpk:
    """Load the same matrix once and retain GLPK's simplex basis across RHS changes."""
    def __init__(self):
        self.model = None
        self.options = glp.glp_smcp()
        glp.glp_init_smcp(self.options)
        self.options.msg_lev = glp.GLP_MSG_OFF
        self.options.meth = glp.GLP_DUAL
        self.options.tm_lim = 6000

    def build(self, c, kw):
        model = self.model = glp.glp_create_prob()
        matrix = np.vstack([kw["A_eq"], kw["A_ub"]])
        glp.glp_add_rows(model, len(matrix))
        glp.glp_add_cols(model, len(c))
        for i, val in enumerate(kw["b_ub"], len(kw["b_eq"]) + 1):
            glp.glp_set_row_bnds(model, i, glp.GLP_UP, 0, float(val))
        for j, ((lo, hi), cost) in enumerate(zip(kw["bounds"], c), 1):
            if lo is None:
                kind = glp.GLP_FR if hi is None else glp.GLP_UP
            elif hi is None:
                kind = glp.GLP_LO
            else:
                kind = glp.GLP_FX if lo == hi else glp.GLP_DB
            glp.glp_set_col_bnds(model, j, kind, float(lo or 0), float(hi or 0))
            glp.glp_set_obj_coef(model, j, float(cost))
        ri, ci = np.nonzero(matrix)
        ii, jj, vv = glp.intArray(len(ri) + 1), glp.intArray(len(ri) + 1), glp.doubleArray(len(ri) + 1)
        for k, (i, j) in enumerate(zip(ri, ci), 1):
            ii[k], jj[k], vv[k] = int(i + 1), int(j + 1), float(matrix[i, j])
        glp.glp_load_matrix(model, len(ri), ii, jj, vv)

    def solve(self, c, kw):
        if self.model is None:
            self.build(c, kw)
        for i, v in enumerate(kw["b_eq"], 1):
            glp.glp_set_row_bnds(self.model, i, glp.GLP_FX, float(v), float(v))
        before = glp.glp_get_it_cnt(self.model)
        rc = glp.glp_simplex(self.model, self.options)
        status = glp.glp_get_status(self.model)
        its = glp.glp_get_it_cnt(self.model) - before
        if rc == 0 and status == glp.GLP_OPT:
            return "optimal", np.array([glp.glp_get_col_prim(self.model, j + 1) for j in range(len(c))]), its
        if rc == 0 and status == glp.GLP_NOFEAS:
            return "infeasible", None, its
        return f"GLPK rc={rc} status={status}", None, its

    def close(self):
        if self.model is not None:
            glp.glp_delete_prob(self.model)
            self.model = None


def capacity(c, kw):
    demand = kw["b_eq"]
    cc = np.r_[np.zeros_like(c), -1.]
    ck = dict(A_eq=np.column_stack([kw["A_eq"], -demand]), b_eq=np.zeros_like(demand),
              A_ub=np.column_stack([kw["A_ub"], np.zeros(len(kw["b_ub"]))]),
              b_ub=kw["b_ub"], bounds=kw["bounds"] + [(0, None)])
    res = linprog(cc, **ck, method="highs-ds")
    if not res.success:
        raise RuntimeError(res.message)
    glpk = NativeGlpk()
    try:
        status, x, _ = glpk.solve(cc, ck)
    finally:
        glpk.close()
    if status != "optimal":
        raise RuntimeError(status)
    # Independently reconstruct the dual objective, sign constraints and stationarity
    # from SciPy's minimization marginals in the units used by this LP.
    eq, ub = res.eqlin.marginals, res.ineqlin.marginals
    low, high = res.lower.marginals, res.upper.marginals
    dual_bound = float(ck["b_eq"] @ eq + ck["b_ub"] @ ub)
    sign_residual = max(0., float(ub.max()))
    for (lo, hi), ld, hd in zip(ck["bounds"], low, high):
        dual_bound += (lo or 0) * ld + (hi or 0) * hd
        sign_residual = max(sign_residual, -ld if lo is not None else abs(ld),
                            hd if hi is not None else abs(hd))
    stationarity = cc - ck["A_eq"].T @ eq - ck["A_ub"].T @ ub - low - high
    problem = normalized_problem(cc, ck)
    return {"scipy_highs_factor": float(res.x[-1]), "glpk_factor": float(x[-1]),
            "nominal_mw": float(demand.sum()), "static_peak_mw": float(demand.sum() * res.x[-1]),
            "dual_upper_factor": float(-dual_bound), "dual_sign_violation": float(sign_residual),
            "stationarity_max_abs": float(np.max(np.abs(stationarity))),
            "scipy_primal": validate(problem, res.x), "glpk_primal": validate(problem, x)}


def run_profile(arm, c, kw, factors):
    if arm.startswith("d13"):
        solver = DispatchHighs(persistent=(arm == "d13_reset"))
    elif arm == "highs_native_reoptimization":
        solver = NativeHighs()
    else:
        solver = NativeGlpk()
    rows = []
    try:
        for step, factor in enumerate(factors):
            step_kw = dict(kw, b_eq=kw["b_eq"] * factor)
            start = time.perf_counter_ns()
            if isinstance(solver, DispatchHighs):
                result = solver(c, **step_kw)
                status = "optimal" if result.success else result.status
                x = result.x
                iterations = solver.records[-1]["iterations"]
            else:
                status, x, iterations = solver.solve(c, step_kw)
            elapsed = time.perf_counter_ns() - start
            if status == str(highspy.HighsModelStatus.kInfeasible):
                status = "infeasible"
            check = validate(normalized_problem(c, step_kw), x)
            rows.append(dict(arm=arm, step=step, load_factor=factor, status=status, wall_ns=elapsed,
                             simplex_iterations=iterations, objective=check.get("objective"),
                             max_eq=check.get("max_equality_residual"), max_ub=check.get("max_inequality_violation"),
                             max_bound=check.get("max_bound_violation")))
    finally:
        if isinstance(solver, NativeGlpk):
            solver.close()
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="a new directory for the run")
    args = parser.parse_args()
    dest = args.output
    protocol_path = HERE / "protocol.json"
    protocol = json.loads(protocol_path.read_text())
    if sha(ADAPTER_DIR / "persistent_highs.py") != protocol["adapter_sha256"]:
        raise ValueError("Adapter checksum differs from protocol")
    versions = {name: importlib.metadata.version(name) for name in protocol["versions"]}
    if versions != protocol["versions"]:
        raise ValueError(f"Dependency mismatch: {versions}")
    case_path = Path(importlib.import_module("pypower.case30pwl").__file__)
    if hashlib.sha256(case_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != protocol["pypower_case30pwl_sha256_lf"]:
        raise ValueError("Case source checksum differs from protocol")
    dest.mkdir(parents=True, exist_ok=False)
    write_json(dest / "receipt.json", dict(started_utc=datetime.now(timezone.utc).isoformat(),
               run_sha256=sha(Path(__file__)), protocol_sha256=sha(protocol_path),
               adapter_sha256=protocol["adapter_sha256"], versions=versions, glpk=glp.glp_version(),
               python=sys.version, numpy=np.__version__, scipy=scipy.__version__,
               os=platform.platform(), processor=platform.processor(), logical_cpus=os.cpu_count()))
    c, kw = case_lp()
    cap = capacity(c, kw)
    write_json(dest / "capacity.json", cap)
    alpha = cap["scipy_highs_factor"]
    gates = protocol["checks"]
    checks = {
        "two_solver_static_capacity": abs(alpha - cap["glpk_factor"]) <= gates["capacity_multiplier_absolute"],
        "static_capacity_primal_dual": (abs(alpha - cap["dual_upper_factor"]) <= gates["capacity_multiplier_absolute"]
            and max(cap["stationarity_max_abs"], cap["dual_sign_violation"]) <= gates["feasibility_absolute"]
            and cap["glpk_primal"]["valid"] and cap["scipy_primal"]["valid"])}
    arms = protocol["arms"]
    for arm in arms:
        run_profile(arm, c, kw, [1.])
    rows = []
    with (dest / "observations.csv").open("x", newline="", encoding="utf-8") as f:
        writer = None
        for rep in range(protocol["repeats"]):
            for profile in protocol["profiles"]:
                factors = np.array(profile["factors"]) * (alpha if profile["base"] == "peak" else 1)
                for order, arm in enumerate(arms[rep % len(arms):] + arms[:rep % len(arms)]):
                    for row in run_profile(arm, c, kw, factors):
                        row.update(repeat=rep, profile=profile["name"], arm_order=order)
                        if writer is None:
                            writer = csv.DictWriter(f, fieldnames=list(row))
                            writer.writeheader()
                        writer.writerow(row)
                        rows.append(row)
                    f.flush()
    pips = []
    for factor in (1., 0.95 * alpha):
        source_case = case30pwl()
        source_case["bus"][:, PD] *= factor
        result = rundcopf(source_case, ppoption(VERBOSE=0, OUT_ALL=0, OPF_ALG_DC=200))
        pips.append({"factor": float(factor), "success": bool(result["success"]), "objective": float(result["f"])})
    write_json(dest / "pypower_oracle.json", pips)
    optimal = [r for r in rows if r["status"] == "optimal"]
    checks["expected_status_every_step"] = all(r["status"] == ("infeasible" if r["profile"] == "overload_recovery"
        and r["step"] == 1 else "optimal") for r in rows)
    worst_primal = max(max(r["max_eq"], r["max_ub"], r["max_bound"]) for r in optimal)
    checks["feasibility_every_optimal_solution"] = worst_primal <= gates["feasibility_absolute"]
    differences = []
    for factor in {r["load_factor"] for r in optimal}:
        objectives = [r["objective"] for r in optimal if r["load_factor"] == factor]
        differences.append((max(objectives) - min(objectives)) / max(1, abs(min(objectives))))
    checks["paired_objective_agreement"] = max(differences) <= gates["objective_relative"]
    checks["independent_network_model"] = all(
        p["success"] and any(r["load_factor"] == p["factor"] for r in optimal) and
        all(abs(r["objective"] - p["objective"]) <= gates["objective_relative"] * max(1, abs(p["objective"]))
            for r in optimal if r["load_factor"] == p["factor"]) for p in pips)
    by_arm = {arm: {"calls": sum(r["arm"] == arm for r in rows),
              "wall_ms": sum(r["wall_ns"] for r in rows if r["arm"] == arm) / 1e6,
              "simplex_iterations": sum(r["simplex_iterations"] for r in rows if r["arm"] == arm)}
              for arm in arms}
    summary = dict(finished_utc=datetime.now(timezone.utc).isoformat(), rows=len(rows), checks=checks,
                   max_primal_residual=worst_primal, max_objective_relative_spread=max(differences),
                   by_arm=by_arm, evidence="Exploratory component baseline: static simulated dispatch; local measured execution.")
    write_json(dest / "summary.json", summary)
    print(json.dumps(summary, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
