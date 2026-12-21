"""Independent cross-check solver (copy of the 09_Independent_Digital_Checks clean-room rival).

Written from 07_Workspace/verification/p11/decisions/CONTRACT.md alone. It imports
nothing from this repository. Two standard, externally maintained tools do the work:

* feasible counts: exact tensor-network contraction (opt_einsum path search, int64 arithmetic)
* optimum and witness: Google OR-Tools CP-SAT with table constraints
* optimal counts: CP-SAT enumeration with the objective fixed at its optimum

Every sentence is tabulated exactly over the variables it mentions using Python
integer semantics (floor division, Python remainder, logical results 0/1), which the
contract bounds at 256,000 local assignments per sentence.
"""
import ast
import time

import numpy as np
import opt_einsum
from ortools.sat.python import cp_model

KINDS = ("Require", "Forbid", "Minimize", "Maximize")
ALLOWED_CALLS = {"abs", "min", "max"}
MAX_INTERMEDIATE = 50_000_000  # int64 entries (400 MB); above this, count by CP-SAT enumeration


class Sentence:
    def __init__(self, kind, text, names):
        self.kind = kind
        self.text = text
        self.tree = ast.parse(text, mode="eval").body
        self.scope = sorted({n.id for n in ast.walk(self.tree) if isinstance(n, ast.Name)
                             and n.id not in ALLOWED_CALLS}, key=names.index)


def sentences(goal, names):
    out = []
    for line in goal.splitlines():
        line = line.strip()
        if not line:
            continue
        kind, _, rest = line.partition(" ")
        if kind not in KINDS or not rest.endswith("."):
            raise ValueError(f"unrecognised sentence: {line!r}")
        out.append(Sentence(kind, rest[:-1], names))
    return out


def evaluate(node, env):
    """Evaluate an expression tree on numpy int64 arrays (or scalars) with Python integer semantics."""
    t = type(node)
    if t is ast.Constant:
        if type(node.value) is not int:
            raise ValueError("only integer literals are allowed")
        return np.int64(node.value)
    if t is ast.Name:
        return env[node.id]
    if t is ast.UnaryOp:
        v = evaluate(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
        if isinstance(node.op, ast.Not):
            return (v == 0).astype(np.int64) if isinstance(v, np.ndarray) else np.int64(v == 0)
    if t is ast.BinOp:
        a, b = evaluate(node.left, env), evaluate(node.right, env)
        op = type(node.op)
        if op is ast.Add: return a + b
        if op is ast.Sub: return a - b
        if op is ast.Mult: return a * b
        if op is ast.FloorDiv: return np.floor_divide(a, b)
        if op is ast.Mod: return np.mod(a, b)
    if t is ast.BoolOp:
        vals = [np.asarray(evaluate(v, env)) != 0 for v in node.values]  # all operands evaluated
        acc = vals[0]
        for v in vals[1:]:
            acc = (acc & v) if isinstance(node.op, ast.And) else (acc | v)
        return acc.astype(np.int64)
    if t is ast.Compare:
        if len(node.ops) != 1:
            raise ValueError("comparisons take exactly two arguments")
        a, b = evaluate(node.left, env), evaluate(node.comparators[0], env)
        op = type(node.ops[0])
        r = {ast.Eq: np.equal, ast.NotEq: np.not_equal, ast.Lt: np.less, ast.LtE: np.less_equal,
             ast.Gt: np.greater, ast.GtE: np.greater_equal}[op](a, b)
        return np.asarray(r).astype(np.int64)
    if t is ast.Call and isinstance(node.func, ast.Name) and node.func.id in ALLOWED_CALLS and not node.keywords:
        args = [evaluate(a, env) for a in node.args]
        if node.func.id == "abs" and len(args) == 1:
            return np.abs(args[0])
        if len(args) == 2:
            return (np.minimum if node.func.id == "min" else np.maximum)(*args)
    raise ValueError(f"unsupported syntax: {ast.dump(node)[:80]}")


def tabulate(sentence, domains):
    """Exact table of a sentence over its own scope, shape = domain sizes in scope order."""
    k = len(sentence.scope)
    env = {}
    for i, name in enumerate(sentence.scope):
        shape = [1] * k
        shape[i] = len(domains[name])
        env[name] = np.asarray(domains[name], dtype=np.int64).reshape(shape)
    shape = tuple(len(domains[n]) for n in sentence.scope)
    return np.broadcast_to(np.asarray(evaluate(sentence.tree, env), dtype=np.int64), shape).copy()


def parse(project, change=None):
    domains = {k: list(v) for k, v in project["domains"].items()}
    names = list(domains)
    goal = project["goal"] + ("\n" + change["goal"] if change else "")
    return names, domains, sentences(goal, names)


def count_feasible(names, domains, sents, tables):
    letters = {n: opt_einsum.get_symbol(i) for i, n in enumerate(names)}
    operands, terms, free = [], [], set(names)
    scalar = 1
    for s, tab in zip(sents, tables):
        if s.kind not in ("Require", "Forbid"):
            continue
        ind = (tab != 0) if s.kind == "Require" else (tab == 0)
        ind = ind.astype(np.int64)
        if not s.scope:
            scalar *= int(ind)
            continue
        operands.append(ind)
        terms.append("".join(letters[n] for n in s.scope))
        free -= set(s.scope)
    for n in free:  # unconstrained variables multiply the count by their domain size
        scalar *= len(domains[n])
    if scalar == 0:
        return 0, 0
    if not operands:
        return scalar, 0
    expr = ",".join(terms) + "->"
    path, info = opt_einsum.contract_path(expr, *operands, optimize="auto-hq" if len(operands) < 40 else "random-greedy-128")
    if info.largest_intermediate > MAX_INTERMEDIATE:
        return None, int(info.largest_intermediate)
    value = opt_einsum.contract(expr, *operands, optimize=path)
    return int(value) * scalar, int(info.largest_intermediate)


class _Collect(cp_model.CpSolverSolutionCallback):
    def __init__(self, xs, limit):
        super().__init__()
        self.xs, self.limit, self.n, self.first = xs, limit, 0, None

    def on_solution_callback(self):
        self.n += 1
        if self.first is None:
            self.first = {k: self.Value(v) for k, v in self.xs.items()}
        if self.n > self.limit:
            self.StopSearch()


def build(names, domains, sents, tables):
    m = cp_model.CpModel()
    xs = {n: m.NewIntVarFromDomain(cp_model.Domain.FromValues(domains[n]), n) for n in names}
    obj, constant, direction = [], 0, None
    for s, tab in zip(sents, tables):
        idx = np.indices(tab.shape).reshape(len(s.scope), -1).T if s.scope else None
        if s.kind in ("Require", "Forbid"):
            ok = (tab != 0) if s.kind == "Require" else (tab == 0)
            if not s.scope:
                if not bool(ok):
                    m.AddBoolOr([])  # unsatisfiable
                continue
            if ok.all():
                continue
            flat = ok.reshape(-1)
            tuples = [[domains[n][i] for n, i in zip(s.scope, row)] for row in idx[flat]]
            m.AddAllowedAssignments([xs[n] for n in s.scope], tuples)
        else:
            direction = direction or s.kind
            if direction != s.kind:
                raise ValueError("mixed objective directions")
            if not s.scope:
                constant += int(tab)
                continue
            flat = tab.reshape(-1)
            vals = sorted(set(flat.tolist()))
            if len(vals) == 1:
                constant += vals[0]
                continue
            t = m.NewIntVarFromDomain(cp_model.Domain.FromValues(vals), f"t{len(obj)}")
            tuples = [[domains[n][i] for n, i in zip(s.scope, row)] + [int(v)] for row, v in zip(idx, flat)]
            m.AddAllowedAssignments([xs[n] for n in s.scope] + [t], tuples)
            obj.append(t)
    return m, xs, obj, constant, direction


def solve(project, change=None, enum_limit=2_000_000, workers=8, time_limit=300.0):
    t0 = time.perf_counter()
    names, domains, sents = parse(project, change)
    tables = [tabulate(s, domains) for s in sents]
    feasible, largest = count_feasible(names, domains, sents, tables)
    receipt = dict(sentences=len(sents), largest_intermediate=largest, counted_by="contraction")
    if feasible is None:
        m, xs, _, _, _ = build(names, domains, sents, tables)
        m.ClearObjective()
        e = cp_model.CpSolver()
        e.parameters.enumerate_all_solutions = True
        e.parameters.num_search_workers = 1
        e.parameters.max_time_in_seconds = time_limit
        cb = _Collect(xs, enum_limit)
        st = e.Solve(m, cb)
        if cb.n > enum_limit or st not in (cp_model.OPTIMAL, cp_model.INFEASIBLE):
            raise RuntimeError(f"feasible count needs a {largest:,}-entry table and enumeration stopped at {cb.n:,}")
        feasible, receipt["counted_by"] = cb.n, "enumeration"
    if feasible == 0:
        receipt["seconds"] = round(time.perf_counter() - t0, 3)
        return dict(feasible=0, best=None, optimal=0, choice=None), receipt
    m, xs, obj, constant, direction = build(names, domains, sents, tables)
    total = sum(obj) + constant if obj else None
    if direction is None:
        raise ValueError("at least one objective is required")
    if obj:
        (m.Minimize if direction == "Minimize" else m.Maximize)(sum(obj))
    s = cp_model.CpSolver()
    s.parameters.num_search_workers = workers
    s.parameters.max_time_in_seconds = time_limit
    st = s.Solve(m)
    if st != cp_model.OPTIMAL:
        raise RuntimeError(f"CP-SAT did not prove optimality: {s.StatusName(st)}")
    best = int(round(s.ObjectiveValue())) + constant if obj else constant
    # count optimal assignments: fix objective, drop it, enumerate
    m.ClearObjective()
    if obj:
        m.Add(sum(obj) == best - constant)
    e = cp_model.CpSolver()
    e.parameters.enumerate_all_solutions = True
    e.parameters.num_search_workers = 1
    e.parameters.max_time_in_seconds = time_limit
    cb = _Collect(xs, enum_limit)
    st = e.Solve(m, cb)
    if st != cp_model.OPTIMAL or cb.n > enum_limit:
        raise RuntimeError(f"optimal enumeration incomplete ({e.StatusName(st)}, {cb.n} found)")
    choice = cb.first
    # independent witness check on the exact tables
    tot = 0
    for sn, tab in zip(sents, tables):
        v = int(tab[tuple(domains[n].index(choice[n]) for n in sn.scope)]) if sn.scope else int(tab)
        if sn.kind == "Require": assert v != 0
        elif sn.kind == "Forbid": assert v == 0
        else: tot += v
    assert tot == best, (tot, best)
    receipt["seconds"] = round(time.perf_counter() - t0, 3)
    return dict(feasible=feasible, best=best, optimal=cb.n, choice=choice), receipt
