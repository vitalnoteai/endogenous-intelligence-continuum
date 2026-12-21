"""Exact counting for problems whose choices must all differ.

Why the earlier methods decline: a group of n choices that must be pairwise different
links every pair, so variable elimination (dense or sparse) has to build a joint table
over n-1 choices at once. For twelve seats with twelve values that is 12^11 entries,
far beyond the 3.2-million-row workspace, so the solver refuses rather than guess.

What this method changes: it assigns choices one at a time and remembers, for each
partial assignment class, only two things: which values the all-different group has
already used (a bitmask), and the values of choices that some still-unfinished sentence
needs. Partial assignments that agree on both are merged, carrying their count, best
total, number of tied optima and a back-pointer for the witness. Twelve seats then need
at most C(12,6) = 924 used-value sets instead of 12^11 rows.

The same workspace limits apply. If the remembered states or the candidates in one step
exceed them, it raises CapacityError and no answer is released. Every answer's witness is
re-checked against the original sentences before release.
"""
from itertools import combinations

import numpy as np

from .language import parse, verify_choice
from .planning import MAX_STORED, MAX_TOTAL
from .solver import CapacityError, column
from .sparse import Adaptive


def capacity(ok, what):
    if not ok:
        raise CapacityError("All-different search exceeded its workspace limits: " + what)


def _differs(valid, da, db):
    return valid.shape == (len(da), len(db)) and np.array_equal(
        valid, np.asarray(da)[:, None] != np.asarray(db)[None, :])


def all_different_groups(problem, tables):
    """Find groups of choices that are pairwise required to differ (size 3 or more)."""
    edges = {}
    for k, clause in enumerate(problem.clauses):
        if clause.role in ("require", "forbid") and len(clause.scope) == 2:
            a, b = clause.scope
            valid = (tables[k] != 0) if clause.role == "require" else (tables[k] == 0)
            if _differs(valid, problem.domains[a], problem.domains[b]):
                edges.setdefault((a, b), []).append(k)
    adjacent = {}
    for a, b in edges:
        adjacent.setdefault(a, set()).add(b)
        adjacent.setdefault(b, set()).add(a)
    uncovered, groups = set(edges), []
    while uncovered:
        a, b = min(uncovered)
        group = [a, b]
        candidates = sorted(adjacent[a] & adjacent[b], key=lambda v: -len(adjacent[v]))
        for v in candidates:
            if all(v in adjacent[g] for g in group):
                group.append(v)
        pairs = {tuple(sorted(p)) for p in combinations(group, 2)}
        uncovered -= pairs
        if len(group) >= 3:
            values = sorted({x for g in group for x in problem.domains[g]})
            if len(values) <= 62:
                groups.append((tuple(sorted(group)), values, pairs))
    covered = set().union(*(g[2] for g in groups)) if groups else set()
    absorbed = {k for pair in covered for k in edges.get(pair, ())}
    return [(g, v) for g, v, _ in groups], absorbed


def frontier_solve(problem):
    sizes = [len(d) for d in problem.domains]
    n = len(sizes)
    tables = [column(c, problem.domains) for c in problem.clauses]
    groups, absorbed = all_different_groups(problem, tables)
    clauses = [(c.role, c.scope, t) for k, (c, t) in enumerate(zip(problem.clauses, tables)) if k not in absorbed]
    sign = problem.direction
    constant = 0
    for role, scope, table in [c for c in clauses if not c[1]]:  # sentences that mention no choice
        if (role == "require" and not table) or (role == "forbid" and table):
            return dict(feasible=0, best=None, optimal=0, choice=None), dict(strategy="all-different", groups=len(groups))
        if role not in ("require", "forbid"):
            constant += sign * int(table)
    clauses = [c for c in clauses if c[1]]
    # value -> bit position for each group, per member variable and domain index
    bits = []
    for members, values in groups:
        pos = {x: i for i, x in enumerate(values)}
        bits.append((set(members), {m: np.array([1 << pos[x] for x in problem.domains[m]], dtype=np.int64) for m in members}))

    # Greedy order: assign next the choice that keeps the remembered frontier smallest.
    order, assigned = [], set()
    for _ in range(n):
        best = None
        for v in range(n):
            if v in assigned:
                continue
            done = assigned | {v}
            need = {u for role, scope, _ in clauses if not set(scope) <= done for u in scope if u in done}
            masks = sum(1 for members, _ in bits if (members & done) and not members <= done)
            key = (len(need) + masks, -sum(1 for _, scope, _ in clauses if v in scope))
            if best is None or key < best[0]:
                best = (key, v)
        order.append(best[1])
        assigned.add(best[1])

    pending = [set(scope) for _, scope, _ in clauses]
    frontier = []            # variables currently remembered, in column order
    vals = np.zeros((1, 0), dtype=np.int16)
    masks = np.zeros((1, len(groups)), dtype=np.int64)
    count = np.ones(1, dtype=np.int64)
    score = np.full(1, constant, dtype=np.int64)
    ties = np.ones(1, dtype=np.int64)
    trail = []                # per step: (variable, parent index, domain index) of each state's best representative
    assigned = set()
    for v in order:
        S, K = len(count), sizes[v]
        capacity(S * K <= MAX_TOTAL, f"{S * K:,} candidate rows")
        parent = np.repeat(np.arange(S), K)
        choice = np.tile(np.arange(K), S)
        ok = np.ones(S * K, dtype=bool)
        new_masks = masks[parent].copy()
        for gi, (members, bit) in enumerate(bits):
            if v in members:
                b = bit[v][choice]
                ok &= (new_masks[:, gi] & b) == 0
                new_masks[:, gi] |= b
        assigned.add(v)
        col = {u: vals[parent, i] for i, u in enumerate(frontier)}
        col[v] = choice
        add = np.zeros(S * K, dtype=np.int64)
        for k, (role, scope, table) in enumerate(clauses):
            if v in scope and set(scope) <= assigned:
                entry = table[tuple(col[u] for u in scope)] if scope else table
                if role == "require":
                    ok &= entry != 0
                elif role == "forbid":
                    ok &= entry == 0
                else:
                    add += sign * entry
                pending[k] = set()
        if not ok.any():
            return dict(feasible=0, best=None, optimal=0, choice=None), dict(strategy="all-different", groups=len(groups))
        keep = np.flatnonzero(ok)
        need = sorted({u for p in pending for u in p if u in assigned}, key=lambda u: order.index(u))
        for gi, (members, _) in enumerate(bits):  # forget a group's used values once it is complete
            if members <= assigned:
                new_masks[:, gi] = 0
        key = np.column_stack([new_masks[keep]] + [col[u][keep].astype(np.int64)[:, None] for u in need]) \
            if (len(groups) or need) else np.zeros((len(keep), 1), dtype=np.int64)
        uniq, inverse = np.unique(key, axis=0, return_inverse=True)
        inverse = inverse.ravel()
        G = len(uniq)
        capacity(G <= MAX_STORED, f"{G:,} remembered states")
        c_par, c_sc, c_ti = count[parent[keep]], score[parent[keep]] + add[keep], ties[parent[keep]]
        g_count = np.zeros(G, dtype=np.int64)
        np.add.at(g_count, inverse, c_par)
        g_score = np.full(G, np.iinfo(np.int64).min, dtype=np.int64)
        np.maximum.at(g_score, inverse, c_sc)
        top = c_sc == g_score[inverse]
        g_ties = np.zeros(G, dtype=np.int64)
        np.add.at(g_ties, inverse, np.where(top, c_ti, 0))
        rep = np.full(G, -1, dtype=np.int64)
        idx = np.flatnonzero(top)[::-1]
        rep[inverse[idx]] = idx                  # first top candidate per state
        trail.append((v, parent[keep][rep], choice[keep][rep]))
        frontier = need
        vals = uniq[:, len(groups):].astype(np.int16) if need else np.zeros((G, 0), dtype=np.int16)
        masks = uniq[:, :len(groups)] if len(groups) else np.zeros((G, 0), dtype=np.int64)
        count, score, ties = g_count, g_score, g_ties
    total = int(count.sum())
    best = int(score.max())
    optimal = int(ties[score == best].sum())
    state = int(np.argmax(score == best))
    pick = {}
    for v, par, ch in reversed(trail):
        pick[v] = int(ch[state])
        state = int(par[state])
    witness = {name: problem.domains[i][pick[i]] for i, name in enumerate(problem.names)}
    value = verify_choice(problem, witness)
    if value != sign * best:
        raise ValueError("Invalid all-different reconstruction.")
    return dict(feasible=total, best=sign * best, optimal=optimal, choice=witness), \
        dict(strategy="all-different", groups=len(groups), absorbed=len(absorbed), order=order)


class Structured:
    """Dense, then sparse recovery, then the all-different frontier. Earlier answers stand unchanged."""
    def __init__(self, rules):
        self.adaptive = Adaptive(rules)

    def solve(self, initial, change=None):
        try:
            return self.adaptive.solve(initial, change)
        except CapacityError:
            return frontier_solve(parse(initial, change))
