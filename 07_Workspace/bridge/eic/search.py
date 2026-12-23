"""Goals and the two exhaustive searches every other mechanism draws on.

A goal is a table: one row per example, one column per known quantity, and the wanted result for the
rows where it is known. `Space` builds expressions from short to long and keeps one per distinct
behaviour; `Bank` finds the ones that meet a goal. `Numeric` does the same for arithmetic and conditions with arrays, far faster.
"""
import hashlib
from collections import Counter
from functools import lru_cache
from heapq import heappop, heappush
from itertools import count, islice
from math import inf, log2
from time import monotonic
from weakref import WeakSet

import numpy as np

from .language import FAULTS, OPS, Steps, attempt, bits, build, children, constant_bits, evaluate, free, match, put, spots
from .values import near, simplest, typeof, weight

ENOUGH = [False]            # set while a search is under way, when whoever asked for it wants what there is so far


def past(deadline):
    """Is it time to stop? At the deadline, or as soon as someone has had enough. Whatever is unfinished can be taken up again."""
    return ENOUGH[0] or monotonic() > deadline


LONG = 1500
MASS = 8_000_000        # stored items in one space
ROOM = 80_000_000       # stored items in one process, at about ITEM bytes each
ITEM = 12


LEAST = 10              # rows a search always looks at, however much each one says


class Goal:
    """What is known, and what is wanted, for a set of comparable cases."""

    def __init__(self, names, kinds, columns, out, kind, consts=(), depth=0, view=None, costs=None, must=None):
        """must: {row without a known answer: answers known to be wrong there}, for rows that need some other answer."""
        self.names, self.kinds, self.costs, self.must = tuple(names), dict(kinds), dict(costs or {}), dict(must or {})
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
        telling = 44 if self.kind == "bool" or not self.out else max(LEAST, min(44, 160 * self.known / max(1.0, self.evidence())))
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
            body = repr((self.names, sorted(self.kinds.items()), [self.columns[n] for n in self.names], self.out, self.kind, *([self.must] if self.must else ())))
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

    def answers(self, expr, library=None, steps=400000):
        """Does the program have an answer that is not known to be wrong wherever one must be found?"""
        for r, wrong in self.must.items():
            ok, value = attempt(expr, self.env(r), library, steps)
            if not ok or any(agree(value, w) for w in wrong):
                return False
        return True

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
        return Goal(self.names, self.kinds, self.columns, self.out, self.kind, self.consts, self.depth, (sorted([*chosen, row]), rest), self.costs, self.must)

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
    __slots__ = ("expr", "bits", "how", "rate", "also")

    def __init__(self, expr, size, how=(), rate=1.0, also=()):
        """also: the same rule with other constants, where the examples leave a range for them."""
        self.expr, self.bits, self.how, self.rate, self.also = expr, size, tuple(how), rate, tuple(also)

    def within(self, make, price=0.0):
        """A larger rule that has this one as a part, with whatever this one leaves open."""
        return Solution(make(self.expr), price + self.bits, self.how, self.rate, [Solution(make(s.expr), price + s.bits, self.how) for s in self.also])

    def __repr__(self):
        return f"<{self.bits:.0f} bits {self.expr}>"


AMOUNTS = (*range(-1, 37), 50, 60, 90, 100, 180, 360, 1000)


def kind_of(value):
    try:
        return typeof(value)
    except TypeError:                       # items that have no common kind
        return None


def leaves(goal, kind):
    """Quantities and amounts of one kind, likelier ones first."""
    out = [("var", n) for n in goal.names if goal.kinds[n] == kind]
    stated = [c[1] for c in goal.consts if c[0] == kind]
    if kind == "int":
        stated += [a for a in AMOUNTS if a not in stated]
    elif kind == "bool":
        stated = [True, False]
    return out + [("const", v) for v in stated]


def stands_for(e):
    """The parts of an operation that are of the same kind as its result, so that one of them can take its place."""
    kids = children(e)
    forms = OPS[e[0]].forms if e[0] in OPS else ()
    return [k for i, k in enumerate(kids) if k[0] != "fn" and (any(len(a) == len(kids) and a[i] == r for a, r in forms) or e[0] in ("keep", "order"))]


def trimmed(goal, expr, library=None, seconds=0.3, steps=20000):
    """The same rule without what makes no difference to any known case. Of two rules that explain as much, the shorter is likelier."""
    end = monotonic() + seconds
    told = lambda e: sum(v is not None for v in goal.predict(e, library, steps))
    asked, again = told(expr), True

    def shorter(e, bound):
        yield from stands_for(e)
        if not set(free(e)) & bound:
            values = (attempt(e, goal.env(r), library, steps) for r in range(min(4, goal.known)))
            kind = next((kind_of(v) for ok, v in values if ok), None)
            yield from (new for new in leaves(goal, kind) if kind and bits(new) < bits(e))

    while again:
        again = False
        for path, e, bound in sorted(spots(expr), key=lambda t: -bits(t[1])):       # the largest parts first
            for new in shorter(e, bound) if e[0] not in ("var", "const", "fn") else ():
                if past(end):
                    return expr
                made = put(expr, path, new)
                if goal.holds(made, library, steps)[0] and goal.answers(made, library) and told(made) >= asked:
                    expr, again = made, True
                    break
            if again:
                break
    return expr


# ---------------------------------------------------------------- expressions by increasing length

@lru_cache(20000)
def uses(forms, kinds):
    """Every way an operation can be applied to quantities of these kinds: (argument kinds, result kind)."""
    out = []
    for args, result in forms:
        partial = [((), {})]
        for n, p in enumerate(args):
            if n and any(b for _, b in partial):
                partial = [(ks + (k,), b2) for ks, b in partial for k in kinds if (b2 := match(p, k, b)) is not None]
            else:                               # nothing settled yet, so what fits this place does not depend on the others
                partial = [(ks + (k,), b2) for ks, _ in partial for k, b2 in fitting(p, kinds)]
        for ks, bound in partial:
            made = build(result, bound)
            if _depth(made) <= 3:
                out.append((ks, made))
    return out


@lru_cache(20000)
def fitting(pattern, kinds):
    return [(k, bound) for k in kinds if (bound := match(pattern, k, {})) is not None]


class Space:
    """Distinct behaviours reachable from a set of quantities, cheapest expression first.

    It knows nothing of any goal, so every goal asked about the same quantities can draw on it.
    """

    def __init__(self, names, kinds, columns, consts, costs, prices, library, signatures, cap=250000):
        self.prices, self.library, self.signatures = prices, library, signatures
        self.levels, self.seen, self.level, self.total, self.cap = {}, {}, 0, 0, cap
        self.tried, self.plan, self.mass, self.users, self.used = 0, None, 0, [], 0
        self.work, self.late, self.filling = None, [], False        # what a time limit interrupted, and entries found by other means
        width = len(columns[0]) if columns else 1
        for n, column in zip(names, columns):
            self.add(kinds[n], costs.get(n, 2 if len(names) < 6 else 3), column, ("var", n))
        for kind, value, price in consts:
            self.add(kind, price, (value,) * width, ("const", value))

    def release(self):
        """Take this space away from everyone who draws on it. They explore again if they still need to."""
        for bank in self.users:
            bank.space = None
        self.users, self.work = [], None        # paused work points back here, and would keep all of this alive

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
        return True

    def _forms(self):
        """Operations applicable to the kinds present, with their argument kinds."""
        kinds, plan = tuple(sorted(self.levels, key=repr)), []
        for name in OPS:
            if name != "choose":
                price = max(1, round(self.prices.get(name, OPS[name].bits)))
                if price < 60:
                    plan += [(name, price, ks, result) for ks, result in uses(tuple(OPS[name].forms), kinds)]
        for name in self.library:
            if name in self.signatures:
                price = max(1, round(self.prices.get(name, 5)))
                plan += [(name, price, ks, result) for ks, result in uses((self.signatures[name],), kinds)]
        return plan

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
        """Extend level by level, carrying on wherever time last ran out. True once every expression up to that price has been considered."""
        while self.level < top or self.late or self.work is not None:
            if self.full:
                return False
            if self.work is None:
                self.filling = not self.late
                self.work = self._fill(self.level + 1) if self.filling else self._with(*heappop(self.late))
            for _ in self.work:
                if past(deadline) or self.full:
                    return False
            self.work = None
            self.level += self.filling
        return True

    def enter(self, kind, price, values, expr):
        """Add something found by other means. It still has to meet everything this space has already passed."""
        if not self.add(kind, price, values, expr):
            return False
        if price < self.level + (self.work is not None):
            heappush(self.late, (price, self.total, kind, values, expr))
        return True

    def _with(self, price, _, kind, values, expr):
        """What one late entry makes with all the others, up to the level already reached."""
        if self.plan is None:
            self.plan = self._forms()
        count = 0
        for name, own, kinds, result in list(self.plan):
            room = self.level - own - price
            if kind not in kinds or room < len(kinds) - 1:
                continue
            run, same = self.runner(name), name in OPS and OPS[name].swap and len(set(kinds)) == 1
            for slot in range(1 if same else len(kinds)):
                if kinds[slot] != kind:
                    continue
                for cost, others in self._choices(kinds[:slot] + kinds[slot + 1:], room):
                    count += 1
                    if count % 64 == 0:
                        yield
                    args = (*others[:slot], (values, expr), *others[slot:])
                    try:
                        made = tuple(map(run, *(v for v, _ in args)))
                    except FAULTS:
                        continue
                    if _fits(made):
                        self.enter(result, cost + own + price, made, (name, *(e for _, e in args)))
        self.tried += count

    def _choices(self, kinds, room):
        """Every choice of entries of these kinds whose prices add up to no more than there is room for."""
        if not kinds:
            yield 0, ()
            return
        for price in sorted(p for p in self.levels[kinds[0]] if p <= room - len(kinds) + 1):
            for entry in tuple(self.levels[kinds[0]][price]):
                for cost, others in self._choices(kinds[1:], room - price):
                    yield price + cost, (entry, *others)

    def _fill(self, price):
        """Everything of exactly this price. Pauses often, so that a time limit can take hold."""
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
                for i, (values, expr) in enumerate(levels[kinds[0]].get(budget, ())):
                    count += 1
                    if i % 64 == 63:
                        yield
                    try:
                        made = tuple(map(run, values))
                    except FAULTS:
                        continue
                    if (seen is None or made not in seen) and _fits(made):
                        self.add(result, price, made, (name, expr))
                        seen = self.seen.get(result)
                yield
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
                        yield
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
                            yield
        self.tried += count


class Shelf:
    """Explored spaces kept for reuse within one investigation.

    All investigations in a process share one allowance. What has gone unused longest is dropped first,
    whichever investigation it belongs to, and is explored again if anyone still needs it. The allowance
    rests on an estimate, so it follows the room there really is: down at once whenever that has shrunk,
    and slowly back up. What has shrunk counts, not what is left, because memory once given up stays with
    the process and is used again.
    """
    every, clock = WeakSet(), count()
    full = room = ROOM
    spare = short = 0   # bytes that should stay free in this process, 0 where nothing limits it; and how far below that it is

    def __init__(self):
        self.held = {}
        Shelf.every.add(self)

    def take(self, key, make):
        space = self.held.get(key)
        if space is None:
            space = self.held[key] = make()
        space.used = next(Shelf.clock)
        self.trim()
        return space

    @classmethod
    def pressure(cls):
        """0 when the spare memory can be had, 1 when only half of it can, and so on to 5. It is asked for and given straight back."""
        for level in range(5):
            try:
                bytes(cls.spare >> level)       # unlike bytearray, this does not touch what it asks for
                return level
            except MemoryError:
                pass
        return 5

    @classmethod
    def trim(cls, most=400):
        spaces = [(s.used, s.mass, shelf, key) for shelf in list(cls.every) for key, s in shelf.held.items()]
        mass, number = sum(s[1] for s in spaces), len(spaces)
        before, cls.short = cls.short, cls.pressure()
        cls.room = max(0.05 * cls.full, 0.7 * min(mass, cls.room)) if cls.short > before or cls.short == 5 else min(cls.full, 1.01 * cls.room)
        if mass <= cls.room and number <= most:
            return
        for _, size, shelf, key in sorted(spaces, key=lambda s: s[0])[:-4]:
            shelf.held.pop(key).release()
            mass, number = mass - size, number - 1
            if mass <= 0.9 * cls.room and number <= 0.9 * most:
                return

    def clear(self):
        while self.held:
            self.held.popitem()[1].release()


class Bank:
    """What one goal can draw on: a space of behaviours, and those in it that give the wanted result."""

    def __init__(self, goal, prices=None, library=None, cap=250000, signatures=None, shelf=None):
        self.goal, self.shelf = goal, shelf
        chosen, rest = goal.view
        self.rows = [*chosen, *rest]
        self.free = not goal.out                     # exploring without a wanted result
        self.m = 0 if self.free else len(chosen)
        self.target = () if self.free else tuple(goal.out[i] for i in chosen)
        self.approx = _has_decimal(goal.kind)
        self.hits, self.read = [], {}
        self.made = (prices or {}, library or {}, cap, signatures or {})
        self.space = None
        self.open()

    def open(self):
        """Find or start the space for these quantities."""
        if self.space is None:
            goal, (prices, library, cap, signatures) = self.goal, self.made
            columns = tuple(tuple(goal.columns[n][i] for i in self.rows) for n in goal.names)
            make = lambda: Space(goal.names, goal.kinds, columns, goal.consts, goal.costs, prices, library, signatures, cap)
            if self.shelf is None:
                self.space = make()
            else:
                key = (goal.names, tuple(goal.kinds[n] for n in goal.names), columns, goal.consts, tuple(sorted(goal.costs.items())), goal.kind, cap)
                self.space = self.shelf.take(key, make)
                self.space.users.append(self)
            self.read = {}
            self.compare()
        return self.space

    prices = property(lambda self: self.open().prices)
    levels = property(lambda self: self.open().levels)
    level = property(lambda self: self.open().level)
    total = property(lambda self: self.open().total)
    tried = property(lambda self: self.open().tried)
    full = property(lambda self: self.open().full)

    def grow(self, deadline, top=26):
        space = self.open()
        before, space.used = space.mass, next(Shelf.clock)
        done = space.grow(deadline, top)
        self.compare()
        if self.shelf is not None and space.mass > before + 20000:
            self.shelf.trim()
        return done

    def add(self, kind, price, values, expr):
        """Enter something found by other means, for this goal and every other that shares its quantities."""
        added = self.open().enter(kind, int(price), values, expr)
        if added and not self.free and (kind == self.goal.kind or self.approx):
            self.compare()
        return added

    def compare(self):
        """Look through whatever has been added to the space since the last look."""
        if self.free:
            return
        m, target, first, new = self.m, self.target, self.target[0], []
        for kind in (list(self.space.levels) if self.approx else [self.goal.kind]):
            for price, items in self.space.levels.get(kind, {}).items():
                done = self.read.get((kind, price), 0)
                if done == len(items):
                    continue
                self.read[kind, price] = len(items)
                for values, expr in islice(items, done, None):
                    if values[0] == first and values[:m] == target or self.approx and all(map(near, values[:m], target)):
                        new.append((price, expr))
        self.hits += sorted((h for h in new if h not in self.hits), key=lambda h: h[0])

    def entries(self, kind=None, limit=None, top=None):
        """(price, values, expr) from cheap to dear."""
        out, levels = [], self.levels
        for k in ([kind] if kind is not None else list(levels)):
            for price, items in levels.get(k, {}).items():
                if top is None or price <= top:
                    out += [(price, v, e) for v, e in items]
        out.sort(key=lambda t: t[0])
        return out[:limit]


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
                    if past(deadline) or ints.size + bools.size > cap:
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

    def nearly(self, most=4):
        """Expressions that one unknown constant turns into the target: [(price, expression, what to make of it, [(price, constant that would do)])].

        The constant is worked out from the cases, so it can be any number and none has to be tried. A limit costs what it
        takes to say between which two cases it lies.
        """
        pool, y = self.pools["int"], self.target
        if not pool.size or self.known < 3 or (y == y[0]).all():
            return []
        rows, prices, ids = pool.everything()
        held, round_ = {}, []

        def note(way, name, make, fine, low, high=None):
            """fine: the rows of this block it works for; low to high: the constants that would do."""
            found = held.setdefault(way, [])
            for i in np.nonzero(fine)[0][:most - len(found)]:
                a, b = int(low[i]), int(low[i] if high is None else high[i])
                found.append((int(price[i]) + self.price.get(name, OPS[name].bits), int(which[i]), make, a, b))

        for s in range(0, len(rows), 40000):
            X = rows[s:s + 40000, :self.known]
            varied = (X != X[:, :1]).any(axis=1)
            X, price, which = X[varied], prices[s:s + 40000][varied], ids[s:s + 40000][varied]
            if not len(X):
                continue
            if self.wants == "bool":
                yes, no = X[:, y == 1], X[:, y == 0]
                top, bottom = yes.max(axis=1), yes.min(axis=1)
                note("below", "less", lambda e, c: ("less", e, c), top < no.min(axis=1), top + 1, no.min(axis=1))
                note("above", "less", lambda e, c: ("less", c, e), no.max(axis=1) < bottom, no.max(axis=1), bottom - 1)
                note("equal", "same", lambda e, c: ("same", e, c), (top == bottom) & (no != top[:, None]).all(axis=1), top)
                continue
            gap, both = X - y, X + y
            note("plus", "add", lambda e, c: ("add", e, c) if c[1] > 0 else ("sub", e, ("const", -c[1])), (gap == gap[:, :1]).all(axis=1) & (gap[:, 0] != 0), -gap[:, 0])
            note("from", "sub", lambda e, c: ("sub", c, e), (both == both[:, :1]).all(axis=1), both[:, 0])
            safe = np.where(X == 0, 1, X)
            times = y // safe
            note("times", "mul", lambda e, c: ("mul", e, c), ((X != 0) & (times * X == y)).all(axis=1) & (times == times[:, :1]).all(axis=1) & (abs(times[:, 0]) > 1), times[:, 0])
            most_, least = int(y.max()), int(y.min())
            note("at most", "lesser", lambda e, c: ("lesser", e, c), (np.minimum(X, most_) == y).all(axis=1) & (X > most_).any(axis=1), np.full(len(X), most_))
            note("at least", "greater", lambda e, c: ("greater", e, c), (np.maximum(X, least) == y).all(axis=1) & (X < least).any(axis=1), np.full(len(X), least))
            turn = np.gcd.reduce(gap - gap[:, :1], axis=1)              # what goes round comes back to the same place after so many
            for i in np.nonzero(turn > most_ - least)[0][:most]:
                every, start = int(turn[i]), 0 if most_ < turn[i] and least >= 0 else least
                shift = int(-gap[i, 0] - start) % every
                shift -= every if shift > every // 2 else 0
                round_.append((int(price[i]) + self.price["rem"], int(which[i]), every, shift, start))
            if least >= 0:
                low, high = (X // (y + 1) + 1).max(axis=1), np.where(y > 0, X // np.where(y > 0, y, 1), CEILING).min(axis=1)
                note("share", "quot", lambda e, c: ("quot", e, c), (X >= 0).all(axis=1) & (low <= high) & (high > 1), np.maximum(low, 2), high)
        out = []
        plus = lambda e, c: e if not c else ("add", e, ("const", c)) if c > 0 else ("sub", e, ("const", -c))
        paid = lambda c: 4 + constant_bits(abs(c)) if c else 0
        for price, i, every, shift, start in sorted(round_)[:most]:
            e = self.write(("int", *pool.origin(i)))
            turns = [every // k for k in range(1, 13) if every % k == 0 and every // k > int(y.max()) - int(y.min())]
            out.append((price, e, lambda e, c, shift=shift, start=start: plus(("rem", plus(e, shift % c[1] if abs(shift) >= c[1] else shift), c), start), [(constant_bits(c) + paid(shift) + paid(start), c) for c in turns]))
        for way, found in held.items():
            for price, i, make, low, high in found:
                fits = dict.fromkeys((simplest(low, high), low, high))
                most_bits = log2(self.known + 1) + 1 if way in ("below", "above") else inf
                out.append((price, self.write(("int", *pool.origin(i))), make, [(min(most_bits, constant_bits(c)), c) for c in fits if c is not None]))
        return sorted(out, key=lambda t: t[0])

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
    out = list(n.found)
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
