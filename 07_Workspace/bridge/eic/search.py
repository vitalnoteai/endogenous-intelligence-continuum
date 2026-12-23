"""Goals and the two exhaustive searches every other mechanism draws on.

A goal is a table: one row per example, one column per known quantity, and the wanted result for the
rows where it is known. `Bank` builds expressions from short to long and keeps one per distinct
behaviour. `Numeric` does the same for arithmetic and conditions with arrays, far faster.
"""
import hashlib
from collections import Counter
from decimal import Decimal
from math import log2
from time import monotonic

import numpy as np

from .language import FAULTS, FNS, OPS, Steps, Undefined, attempt, bits, build, evaluate, match
from .values import near, typeof, weight

LONG = 1500
MASS = 8_000_000        # stored items per bank; keeps one investigation within a few hundred megabytes


class Goal:
    """What is known, and what is wanted, for a set of comparable cases."""

    def __init__(self, names, kinds, columns, out, kind, consts=(), depth=0, view=None, costs=None):
        self.names, self.kinds, self.costs = tuple(names), dict(kinds), dict(costs or {})
        self.columns = {n: tuple(columns[n]) for n in self.names}
        self.out, self.kind = tuple(out), kind
        self.size = len(next(iter(self.columns.values()))) if self.names else len(self.out)
        self.known = len(self.out)
        self.consts, self.depth = tuple(consts), depth
        self._digest = self._evidence = None
        self.view = view if view is not None else self._view(self._room())

    def _room(self, room=60000):
        """How many rows to search on. Fewer when each one is large or says much, since every operation runs on every row."""
        if self.known <= 6:
            return 44
        telling = 44 if self.kind == "bool" or not self.out else max(16, min(44, 160 * self.known / max(1.0, self.evidence())))
        sample = range(0, self.known, max(1, self.known // 6))
        size = sum(_bulk(self.columns[n][r]) for n in self.names if self.costs.get(n, 2) < 7 for r in sample) / len(sample)
        return int(max(6, min(telling, room / max(1, size))))

    def _view(self, limit):
        """A small, varied set of rows to search on. Every candidate is still checked on all rows."""
        if self.known <= limit:
            chosen = list(range(self.known))
        else:
            piles = {}
            for i, y in enumerate(self.out):
                piles.setdefault(y, []).append(i)
            chosen, turn = [], 0
            piles = sorted(piles.values(), key=len)
            for p in piles:
                p.sort(key=lambda i: (i * 2654435761) % 4294967291)
            while len(chosen) < limit:
                took = False
                for p in piles:
                    if turn < len(p) and len(chosen) < limit:
                        chosen.append(p[turn])
                        took = True
                if not took:
                    break
                turn += 1
            chosen.sort()
        rest = list(range(self.known, self.size))
        step = max(1, len(rest) // 8)
        return chosen, rest[::step][:8]

    @property
    def digest(self):
        if self._digest is None:
            body = repr((self.names, sorted(self.kinds.items()), [self.columns[n] for n in self.names], self.out, self.kind))
            self._digest = hashlib.sha256(body.encode()).hexdigest()[:24]
        return self._digest

    def env(self, row):
        return {n: self.columns[n][row] for n in self.names}

    def evidence(self):
        """Bits needed to state the known results without any rule, given the inputs.

        Three ways of stating them compete: in full, by reference to a list of the different results,
        and as changes to an input. A rule is worth believing only if it is shorter than the cheapest.
        """
        if self._evidence is None:
            counts, n = Counter(self.out), len(self.out)
            plain = float(sum(weight(y) * c for y, c in counts.items()))
            listed = sum(map(weight, counts)) - sum(c * log2(c / n) for c in counts.values()) + 4
            changed = min((4 + sum(edits(x, y) for x, y in zip(self.columns[name], self.out)) for name in self.names if self.kinds[name] == self.kind
                           and self.kind not in ("int", "dec", "bool")), default=plain)
            self._evidence = min(plain, listed, changed) if len(counts) > 1 or n < 6 else max(listed, 5 + weight(self.out[0]))
        return self._evidence

    def holds(self, expr, library=None, steps=400000):
        """Does the program give the known result on every known row? Returns the first failing row."""
        for r in range(self.known):
            ok, value = attempt(expr, self.env(r), library, steps)
            if not ok or not agree(value, self.out[r]):
                return False, r
        return True, None

    def predict(self, expr, library=None, steps=400000):
        out = []
        for r in range(self.known, self.size):
            ok, value = attempt(expr, self.env(r), library, steps)
            out.append(value if ok else None)
        return tuple(out)

    def widened(self, row):
        """The same goal searched with one more row in view."""
        chosen, rest = self.view
        if row in chosen or len(chosen) > 120:
            return None
        return Goal(self.names, self.kinds, self.columns, self.out, self.kind, self.consts, self.depth, (sorted([*chosen, row]), rest), self.costs)

    def part(self, columns, out, kind=None, names=(), kinds=(), view=None):
        """A smaller goal that arises from this one, with extra quantities if named."""
        inside = tuple(n for n in self.names if n in columns)
        return Goal((*names, *inside), {**{n: self.kinds[n] for n in inside}, **dict(zip(names, kinds))}, columns, out, kind,
                    self.consts, self.depth + 1, view, self.costs)


def edits(x, y):
    """Bits needed to turn one value into another of the same kind."""
    if x == y:
        return 0.0
    if not isinstance(y, (tuple, str)) or not isinstance(x, (tuple, str)):
        return weight(y)
    if len(x) == len(y) and len(y) > 1:
        spot = log2(len(y))
        aligned = sum(spot + (edits(a, b) if isinstance(b, tuple) else weight(b)) for a, b in zip(x, y) if a != b)
    else:
        aligned = float("inf")
    start = 0
    while start < min(len(x), len(y)) and x[start] == y[start]:
        start += 1
    end = 0
    while end < min(len(x), len(y)) - start and x[-1 - end] == y[-1 - end]:
        end += 1
    middle = y[start:len(y) - end]
    return min(aligned, weight(y), 2 * log2(len(x) + 2) + (weight(middle) if middle else 1.0))


def agree(a, b):
    return a == b and type(a) is type(b) or near(a, b)


class Solution:
    __slots__ = ("expr", "bits", "how", "rate", "open")

    def __init__(self, expr, size, how=(), rate=1.0):
        self.expr, self.bits, self.how, self.rate, self.open = expr, size, tuple(how), rate, 0.0

    def __repr__(self):
        return f"<{self.bits:.0f} bits {self.expr}>"


# ---------------------------------------------------------------- expressions by increasing length

class Bank:
    """Distinct behaviours reachable from a goal's columns, cheapest expression first."""

    def __init__(self, goal, prices=None, library=None, leaves=(), cap=250000):
        self.goal, self.prices, self.library = goal, prices or {}, library or {}
        chosen, rest = goal.view
        self.rows = [*chosen, *rest]
        self.free = not goal.out                     # exploring without a wanted result
        self.m = 0 if self.free else len(chosen)
        self.target = () if self.free else tuple(goal.out[i] for i in chosen)
        self.approx = _has_decimal(goal.kind)
        self.levels, self.seen, self.level, self.total, self.cap = {}, {}, 0, 0, cap
        self.hits, self.tried, self.plan, self.mass = [], 0, None, 0
        for n in goal.names:
            self.add(goal.kinds[n], goal.costs.get(n, 2 if len(goal.names) < 6 else 3), tuple(goal.columns[n][i] for i in self.rows), ("var", n))
        for kind, value, price in goal.consts:
            self.add(kind, price, (value,) * len(self.rows), ("const", value))
        for kind, price, values, expr in leaves:
            self.add(kind, price, values, expr)

    def add(self, kind, price, values, expr):
        seen = self.seen.get(kind)
        if seen is None:
            seen = self.seen[kind] = {}
            self.levels[kind] = {}
            self.plan = None
        if values in seen:
            return False
        seen[values] = expr
        self.mass += len(values) if not isinstance(kind, tuple) else 2 * len(values) + _bulk(values[0]) * len(values)
        if self.mass > MASS:
            self.cap = 0
        self.levels[kind].setdefault(int(price), []).append((values, expr))
        self.total += 1
        if not self.free and (kind == self.goal.kind or self.approx):
            head = values[:self.m]
            if head == self.target or (self.approx and all(map(near, head, self.target))):
                self.hits.append((price, expr))
        return True

    def entries(self, kind=None, limit=None, top=None):
        """(price, values, expr) from cheap to dear."""
        out = []
        for k in ([kind] if kind is not None else list(self.levels)):
            for price, items in self.levels.get(k, {}).items():
                if top is None or price <= top:
                    out += [(price, v, e) for v, e in items]
        out.sort(key=lambda t: t[0])
        return out[:limit]

    def kinds_like(self, head):
        return [k for k in self.levels if isinstance(k, tuple) and k[0] == head]

    def _forms(self):
        """Operations applicable to the kinds present, with their argument kinds."""
        kinds, plan = list(self.levels), []
        names = [n for n in OPS if n != "choose"] + [n for n in self.library if n in self.signatures()]
        for name in names:
            price = max(1, round(self.prices.get(name, OPS[name].bits if name in OPS else 5)))
            if price >= 60:
                continue
            forms = OPS[name].forms if name in OPS else [self.signatures()[name]]
            for args, out in forms:
                partial = [((), {})]
                for p in args:
                    partial = [(ks + (k,), b2) for ks, b in partial for k in kinds if (b2 := match(p, k, b)) is not None]
                for ks, bound in partial:
                    result = build(out, bound)
                    if _depth(result) <= 3:
                        plan.append((name, price, ks, result))
        return plan

    def signatures(self):
        return getattr(self, "_signatures", {})

    def runner(self, name):
        if name in OPS:
            return OPS[name].run
        names, body = self.library[name]
        library = self.library
        return lambda *args: evaluate(body, dict(zip(names, args)), library, Steps(60000))

    @property
    def full(self):
        return self.total >= self.cap

    def grow(self, deadline, top=26):
        """Extend level by level. True once every expression up to that price has been considered."""
        while self.level < top:
            if self.full:
                return False
            self.level += 1
            if not self._fill(self.level, deadline):
                self.level -= 1
                return False
        return True

    def _fill(self, price, deadline):
        if self.plan is None:
            self.plan = self._forms()
        plan, levels, count = self.plan, self.levels, 0
        for name, own, kinds, result in list(plan):
            budget = price - own
            if budget < len(kinds):
                continue
            run = self.runner(name)
            seen = self.seen.get(result)
            if len(kinds) == 1:
                for values, expr in levels[kinds[0]].get(budget, ()):
                    self.tried += 1
                    try:
                        made = tuple(map(run, values))
                    except FAULTS:
                        continue
                    if (seen is None or made not in seen) and _fits(made):
                        self.add(result, price, made, (name, expr))
                        seen = self.seen.get(result)
                if monotonic() > deadline or self.total > self.cap:
                    return False
            elif len(kinds) == 2:
                swap = name in OPS and OPS[name].swap and kinds[0] == kinds[1]
                left, right = levels[kinds[0]], levels[kinds[1]]
                for a in sorted(left):
                    b = budget - a
                    if b not in right or (swap and a > b):
                        continue
                    for i, (va, ea) in enumerate(left[a]):
                        for vb, eb in (right[b][i:] if swap and a == b else right[b]):
                            count += 1
                            try:
                                made = tuple(map(run, va, vb))
                            except FAULTS:
                                continue
                            if (seen is None or made not in seen) and _fits(made):
                                self.add(result, price, made, (name, ea, eb))
                                seen = self.seen.get(result)
                        if monotonic() > deadline or self.total > self.cap:
                            self.tried += count
                            return False
            else:
                spans = [levels[k] for k in kinds]
                for a in sorted(spans[0]):
                    for b in sorted(spans[1]):
                        c = budget - a - b
                        if c not in spans[2]:
                            continue
                        for va, ea in spans[0][a]:
                            for vb, eb in spans[1][b]:
                                for vc, ec in spans[2][c]:
                                    count += 1
                                    try:
                                        made = tuple(map(run, va, vb, vc))
                                    except FAULTS:
                                        continue
                                    if (seen is None or made not in seen) and _fits(made):
                                        self.add(result, price, made, (name, ea, eb, ec))
                                        seen = self.seen.get(result)
                            if monotonic() > deadline or self.total > self.cap:
                                self.tried += count
                                return False
        self.tried += count
        return True


def _bulk(v):
    if isinstance(v, tuple):
        return 2 + (sum(map(_bulk, v)) if v and isinstance(v[0], tuple) else len(v))
    return 1


def _depth(kind):
    return 1 + max((_depth(k) for k in kind[1:]), default=0) if isinstance(kind, tuple) else 0


def _has_decimal(kind):
    return any(map(_has_decimal, kind[1:])) if isinstance(kind, tuple) else kind == "dec"


def _fits(values):
    v = values[0]
    if isinstance(v, (str, tuple)):
        return max(map(len, values)) <= LONG
    if type(v) is int:
        return all(-10 ** 15 < x < 10 ** 15 for x in values)
    return True


# ---------------------------------------------------------------- arithmetic and conditions with arrays

CODES = ("leaf", "add", "sub", "mul", "quot", "rem", "lesser", "greater", "gap", "same", "less", "both", "some", "no", "both_bits", "odd_bits")
CEILING = 2 ** 40


class Numeric:
    """Whole-number expressions and conditions over them, in order of length.

    Rows are examples. Each distinct behaviour is stored once as an array row with the operation and
    the two parents that made it, so programs are only written out when they succeed.
    """

    def __init__(self, leaves, target, known, wants, prices=None, seed=7):
        """leaves: [(expr, price, values)] whole numbers or booleans; target: known results."""
        prices = prices or {}
        self.n = len(leaves[0][2]) if leaves else known
        self.known, self.wants = known, wants
        rng = np.random.default_rng(seed)
        self.key = rng.integers(1, 2 ** 63 - 1, self.n, dtype=np.uint64) | np.uint64(1)
        self.target = np.array(target, dtype=np.int64)
        self.goal_hash = (self.target.astype(np.uint64) * self.key[:known]).sum(dtype=np.uint64)
        self.price = {k: max(1, round(prices.get(k, OPS[k].bits if k in OPS else 7))) for k in CODES[1:]}
        self.price["gap"] = self.price["sub"] + 4
        self.leaves = leaves
        self.pools = {"int": _Pool(self.n), "bool": _Pool(self.n)}
        self.level, self.found, self.tried = 0, [], 0
        for i, (expr, price, values) in enumerate(leaves):
            pool = "bool" if isinstance(values[0], bool) else "int"
            if max(map(abs, values)) > CEILING:         # too large for exact machine arithmetic; other tactics still see it
                continue
            row = np.array([values], dtype=np.int64)
            self._take(pool, int(price), row, 0, np.array([i]), np.array([i]))

    def _take(self, pool, price, rows, code, left, right):
        """Keep new behaviours; note any that meet the goal."""
        if not len(rows):
            return
        self.tried += len(rows)
        parts = rows.astype(np.uint64) * self.key
        hashes = parts.sum(axis=1, dtype=np.uint64)
        if pool == self.wants:
            head = parts[:, :self.known].sum(axis=1, dtype=np.uint64)
            for i in np.nonzero(head == self.goal_hash)[0][:20]:
                if (rows[i, :self.known] == self.target).all():
                    self.found.append((price, (pool, code, int(left[i]), int(right[i])), tuple(rows[i, self.known:].tolist())))
        self.pools[pool].add(price, rows, hashes, code, left, right)

    def run(self, deadline, top=24, cap=600000):
        while self.level < top:
            self.level += 1
            if not self._fill(self.level, deadline, cap):
                return False
            for p in self.pools.values():
                p.close()
        return True

    def _pairs(self, pool, first, second, budget, swap):
        p, q = self.pools[first], self.pools[second]
        for a in p.prices():
            b = budget - a
            if b in q.spans and (not swap or a <= b):
                yield p.level(a), q.level(b)

    def _fill(self, price, deadline, cap):
        ints, bools = self.pools["int"], self.pools["bool"]
        final = self.wants
        for code in range(1, len(CODES)):
            name = CODES[code]
            budget = price - self.price[name]
            if budget < 1:
                continue
            logic = name in ("both", "some", "no")
            source = "bool" if logic else "int"
            result = "bool" if logic or name in ("same", "less") else "int"
            if name == "no":
                if budget in bools.spans:
                    ids, rows = bools.level(budget)
                    self._take("bool", price, 1 - rows, code, ids, ids)
                continue
            swap = name not in ("sub", "quot", "rem", "less")
            for (ia, A), (ib, B) in self._pairs(result, source, source, budget, swap):
                block = max(1, 400000 // max(1, len(B) * self.n))
                for s in range(0, len(A), block):
                    if monotonic() > deadline or ints.size + bools.size > cap:
                        return False
                    a, b = A[s:s + block, None, :], B[None, :, :]
                    keep = None
                    if name == "add":
                        R = a + b
                    elif name == "sub":
                        R = a - b
                    elif name == "mul":
                        R = a * b
                        big = np.abs(a).max(axis=2).astype(float) * np.abs(b).max(axis=2) > CEILING
                        keep = ~big
                    elif name in ("quot", "rem"):
                        zero = (B == 0).any(axis=1)
                        safe = np.where(B == 0, 1, B)[None, :, :]
                        R = np.floor_divide(a, safe) if name == "quot" else np.mod(a, safe)
                        keep = np.broadcast_to(~zero[None, :], R.shape[:2])
                    elif name == "lesser":
                        R = np.minimum(a, b)
                    elif name == "greater":
                        R = np.maximum(a, b)
                    elif name == "gap":
                        R = np.abs(a - b)
                    elif name == "same":
                        R = (a == b).astype(np.int64)
                    elif name == "less":
                        R = (a < b).astype(np.int64)
                    elif name == "both":
                        R = a & b
                    elif name == "some":
                        R = a | b
                    elif name == "both_bits":
                        R = a & b
                    else:
                        R = a ^ b
                    shape = R.shape
                    left = np.repeat(ia[s:s + block], shape[1])
                    right = np.tile(ib, shape[0])
                    R = R.reshape(-1, self.n)
                    if keep is not None:
                        mask = keep.reshape(-1)
                        R, left, right = R[mask], left[mask], right[mask]
                    if result == "bool" and len(R):
                        total = R.sum(axis=1)
                        mask = (total > 0) & (total < self.n)
                        R, left, right = R[mask], left[mask], right[mask]
                    self._take(result, price, R, code, left, right)
        return True

    def write(self, ref):
        """Expression for a stored behaviour."""
        pool, code, left, right = ref
        name = CODES[code]
        if name == "leaf":
            return self.leaves[left][0]
        source = "bool" if name in ("both", "some", "no") else "int"
        a = self.write((source, *self.pools[source].origin(left)))
        if name == "no":
            return ("no", a)
        b = self.write((source, *self.pools[source].origin(right)))
        if name == "gap":
            return ("size_of", ("sub", a, b))
        return (name, a, b)

    def meet(self):
        """Join two stored halves by addition, subtraction or multiplication."""
        pool = self.pools["int"]
        if self.wants != "int" or not pool.size:
            return []
        rows, prices, ids = pool.everything()
        head = (rows[:, :self.known].astype(np.uint64) * self.key[:self.known]).sum(axis=1, dtype=np.uint64)
        order = np.argsort(head, kind="stable")
        ranked = head[order]
        out = []

        def look(wanted, code, flip=False, valid=None):
            at = np.searchsorted(ranked, wanted)
            at[at == len(ranked)] = 0
            hit = ranked[at] == wanted
            if valid is not None:
                hit &= valid
            for i in np.nonzero(hit)[0][:200]:
                j = order[at[i]]
                a, b = (int(ids[j]), int(ids[i])) if flip else (int(ids[i]), int(ids[j]))
                out.append((int(prices[i] + prices[j]) + self.price[CODES[code]], ("int", code, a, b), None))

        look(self.goal_hash - head, 1)
        look(head - self.goal_hash, 2)
        divides = rows[:, :self.known]
        safe = np.where(divides == 0, 1, divides)
        whole = ((divides != 0) & (self.target % safe == 0)).all(axis=1)
        parts = ((self.target // safe).astype(np.uint64) * self.key[:self.known]).sum(axis=1, dtype=np.uint64)
        look(parts, 3, valid=whole)
        out.sort(key=lambda t: t[0])
        return out[:20]

    def combine(self, limit=400):
        """Conditions that hold exactly on the target when joined by 'and' or 'or'."""
        pool = self.pools["bool"]
        if self.wants != "bool" or not pool.size:
            return []
        rows, prices, ids = pool.everything()
        known, truth = rows[:, :self.known].astype(bool), self.target.astype(bool)
        out = []
        for code, body, wanted in ((11, known, truth), (12, ~known, ~truth)):
            covers = (body | ~wanted).all(axis=1)          # never rules out a wanted case
            if not covers.any():
                continue
            some, cost, name = body[covers][:, ~wanted], prices[covers], ids[covers]
            wrong = some.sum(axis=1)
            order = np.lexsort((cost, wrong))[:limit]
            for i in order:
                together = (some & some[i]).any(axis=1)
                for j in np.nonzero(~together)[0][:3]:
                    out.append((int(cost[i] + cost[j]) + self.price[CODES[code]], ("bool", code, int(name[i]), int(name[j])), None))
                if len(out) > 40:
                    break
        out.sort(key=lambda t: t[0])
        return out[:20]


class _Pool:
    """Distinct rows by price, with their origins."""

    def __init__(self, n):
        self.n, self.spans, self.size = n, {}, 0
        self.fresh, self.known = [], np.empty(0, dtype=np.uint64)
        self.blocks, self.origins = {}, []

    def add(self, price, rows, hashes, code, left, right):
        _, first = np.unique(hashes, return_index=True)
        if len(self.known):
            at = np.searchsorted(self.known, hashes[first])
            at[at == len(self.known)] = 0
            first = first[self.known[at] != hashes[first]]
        if self.fresh:
            for h in self.fresh:
                if len(first):
                    first = first[~np.isin(hashes[first], h)]
        if not len(first):
            return
        ids = np.arange(self.size, self.size + len(first))
        self.blocks.setdefault(price, []).append((ids, rows[first]))
        self.origins.append((self.size, code, left[first], right[first]))
        self.fresh.append(hashes[first])
        self.size += len(first)
        self.spans[price] = True
        if len(self.fresh) > 12:
            self.close()

    def close(self):
        if self.fresh:
            self.known = np.sort(np.concatenate([self.known, *self.fresh]))
            self.fresh = []

    def prices(self):
        return sorted(self.spans)

    def level(self, price):
        parts = self.blocks[price]
        if len(parts) > 1:
            self.blocks[price] = parts = [(np.concatenate([i for i, _ in parts]), np.concatenate([r for _, r in parts]))]
        return parts[0]

    def everything(self):
        ids, rows, prices = [], [], []
        for p in self.prices():
            i, r = self.level(p)
            ids.append(i)
            rows.append(r)
            prices.append(np.full(len(i), p))
        return np.concatenate(rows), np.concatenate(prices), np.concatenate(ids)

    def origin(self, index):
        low, high = 0, len(self.origins) - 1
        while low < high:
            mid = (low + high + 1) // 2
            if self.origins[mid][0] <= index:
                low = mid
            else:
                high = mid - 1
        start, code, left, right = self.origins[low]
        return code, int(left[index - start]), int(right[index - start])


def arithmetic(leaves, target, known, wants, deadline, prices=None, top=22, cap=400000):
    """Search arithmetic for a target. Returns [(price, expr)] cheapest first, and the search itself."""
    if not leaves or any(abs(y) > CEILING for y in target):
        return [], None
    n = Numeric(leaves, target, known, wants, prices)
    out, step = list(n.found), 0
    for level in range(4, top + 1):
        done = n.run(deadline, level, cap)
        out = list(n.found)
        if len(out) >= 3 or (out and level >= min(p for p, *_ in out) + 3):
            break
        if level % 4 == 0 or not done:
            out += n.meet() + n.combine()
            if out:
                break
        if not done:
            break
    else:
        out += n.meet() + n.combine()
    made, seen = [], set()
    for price, ref, _ in sorted(out, key=lambda t: t[0])[:12]:
        expr = n.write(ref)
        if expr not in seen:
            seen.add(expr)
            made.append((price, expr))
    return made, n
