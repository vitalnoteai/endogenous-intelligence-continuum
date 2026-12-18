"""Dispatch-scoped, content-checked HiGHS matrix reuse with full solver reset.

Public upstream highspy only. The LP matrix remains in the native model while
updated equality bounds are followed by clearSolver(). This deliberately removes
basis and solution state so each solve starts like a cold solve. All invariant
values are content checked; no original grid equation is changed.
"""
from pathlib import Path
import hashlib
import sys
import time
from types import SimpleNamespace

import numpy as np
from scipy.sparse import csr_matrix, vstack

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "commercial_solver" / "dependencies"))
import highspy

OPTIONS = {"output_flag": False, "threads": 1, "time_limit": 6.0,
           "solver": "simplex", "primal_feasibility_tolerance": 1e-7,
           "dual_feasibility_tolerance": 1e-7}


def normalized_problem(c, kw):
    p = {k: np.asarray(kw[k], dtype=np.float64) for k in ("A_eq", "b_eq", "A_ub", "b_ub")}
    p["c"] = np.asarray(c, dtype=np.float64)
    p["lower"] = np.asarray([-np.inf if a is None else a for a, b in kw["bounds"]], dtype=np.float64)
    p["upper"] = np.asarray([np.inf if b is None else b for a, b in kw["bounds"]], dtype=np.float64)
    n = len(p["c"])
    if p["c"].ndim != 1 or p["A_eq"].shape != (len(p["b_eq"]), n) or p["A_ub"].shape != (len(p["b_ub"]), n):
        raise ValueError("Incompatible LP dimensions")
    if p["lower"].shape != (n,) or p["upper"].shape != (n,):
        raise ValueError("Incompatible variable bounds")
    if any(np.isnan(v).any() for v in p.values()):
        raise ValueError("NaN in LP")
    return p


def signature(p):
    # Hash values, shape and names. Object identity alone cannot detect in-place
    # mutation. Equality RHS is deliberately the only mutable cached component.
    h = hashlib.sha256()
    for key in ("c", "A_eq", "A_ub", "b_ub", "lower", "upper"):
        value = np.ascontiguousarray(p[key], dtype=np.float64)
        h.update(key.encode())
        h.update(str(value.shape).encode())
        h.update(value.tobytes())
    return h.hexdigest()


def validate(p, x):
    if x is None:
        return {"valid": False}
    eq = float(np.max(np.abs(p["A_eq"] @ x - p["b_eq"]), initial=0))
    ub = float(np.max(p["A_ub"] @ x - p["b_ub"], initial=0))
    bound = float(max(np.max(p["lower"] - x, initial=0), np.max(x - p["upper"], initial=0)))
    return {"valid": max(eq, ub, bound) <= 1e-5,
            "max_equality_residual": eq, "max_inequality_violation": ub,
            "max_bound_violation": bound, "objective": float(p["c"] @ x)}


def require_ok(status, operation):
    if status != highspy.HighsStatus.kOk:
        raise RuntimeError(f"HiGHS {operation}: {status}")


class DispatchHighs:
    def __init__(self, persistent=True):
        self.persistent = persistent
        self.solver = None
        self.cached_signature = None
        self.calls = self.model_builds = self.row_updates = self.basis_reuses = 0
        self.simplex_iterations = 0
        self.solver_state_resets = 0
        self.records = []

    def _build(self, p):
        solver = highspy.Highs()
        for k, v in OPTIONS.items():
            require_ok(solver.setOptionValue(k, v), "setOptionValue:" + k)
        matrix = vstack([csr_matrix(p["A_eq"]), csr_matrix(p["A_ub"])], format="csr")
        neq, nub = len(p["b_eq"]), len(p["b_ub"])
        lp = highspy.HighsLp()
        lp.num_col_, lp.num_row_ = len(p["c"]), neq + nub
        lp.col_cost_, lp.col_lower_, lp.col_upper_ = p["c"], p["lower"], p["upper"]
        lp.row_lower_ = np.r_[p["b_eq"], np.full(nub, -np.inf)]
        lp.row_upper_ = np.r_[p["b_eq"], p["b_ub"]]
        lp.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
        lp.a_matrix_.start_, lp.a_matrix_.index_, lp.a_matrix_.value_ = matrix.indptr, matrix.indices, matrix.data
        require_ok(solver.passModel(lp), "passModel")
        self.solver = solver
        self.model_builds += 1

    def __call__(self, c, **kw):
        started = time.process_time()
        p = normalized_problem(c, kw)
        content = signature(p)
        rebuild = not self.persistent or self.solver is None or self.cached_signature != content
        if rebuild:
            self._build(p)
            self.cached_signature = content
        else:
            require_ok(self.solver.changeRowsBounds(len(p["b_eq"]), np.arange(len(p["b_eq"]), dtype=np.int32), p["b_eq"], p["b_eq"]), "changeRowsBounds")
            require_ok(self.solver.clearSolver(), "clearSolver")
            if self.solver.getBasis().valid:
                raise RuntimeError("Native basis unexpectedly valid after full solver reset")
            self.row_updates += 1
            self.solver_state_resets += 1
        require_ok(self.solver.run(), "run")
        state = self.solver.getModelStatus()
        x = np.asarray(self.solver.getSolution().col_value, dtype=float) if state == highspy.HighsModelStatus.kOptimal else None
        self.calls += 1
        iterations = self.solver.getInfo().simplex_iteration_count
        self.simplex_iterations += iterations
        check = validate(p, x)
        self.records.append({"problem": {k: v.copy() for k, v in p.items()},
                             "x": None if x is None else x.copy(), "validation": check,
                             "static_signature": content, "model_rebuilt": rebuild,
                             "iterations": iterations, "status": str(state),
                             "adapter_cpu_seconds": time.process_time() - started})
        return SimpleNamespace(success=x is not None, x=x, fun=check.get("objective"), message=str(state), status=str(state))

    def counts(self):
        return {"lp_calls": self.calls, "native_model_builds": self.model_builds,
                "row_bound_updates": self.row_updates, "native_basis_reuses": self.basis_reuses,
                "simplex_iterations": self.simplex_iterations,
                "solver_state_resets": self.solver_state_resets}
