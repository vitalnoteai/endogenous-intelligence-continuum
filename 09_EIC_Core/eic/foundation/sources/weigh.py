"""What is believed about a fact, and what that is worth to a choice.

A choice is a few options, each with a worth worked out from facts by a formula the owner gave. A fact matters if the
best option changes with it. Reports about a fact are put together by what they mean for the choice, so two values that
lead to the same option agree, however different they look.
"""
from dataclasses import dataclass, field
import ast
import operator
import random

import numpy as np

from .ports import akin

DRAWS = 1000                          # situations looked at to see how often a choice would be wrong
AROUND = 48                           # situations looked at to see whether a fact matters, and whether two values mean the same
ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.Name, ast.Load, ast.Constant,
           ast.Call, ast.IfExp, ast.Compare, ast.Lt, ast.LtE, ast.Gt, ast.GtE)
WIDE = tuple(s * m * 10.0 ** e for e in range(-9, 13) for m in (1, 2, 5) for s in (1, -1)) + (0.0,)       # where to look when nothing is known


class Choice:
    """options: {name: formula over facts}. The best is the one worth most, or least if `least`."""

    def __init__(self, options, least=False):
        if len(options) < 2:
            raise ValueError("a choice needs at least two options")
        self.options, self.sign, self.trees = dict(options), -1 if least else 1, {}
        for name, text in self.options.items():
            tree = ast.parse(str(text), mode="eval")
            for n in ast.walk(tree):
                if not isinstance(n, ALLOWED) or isinstance(n, ast.Constant) and type(n.value) not in (int, float) \
                        or isinstance(n, ast.Call) and (n.keywords or not isinstance(n.func, ast.Name) or n.func.id not in ("min", "max")
                                                        or len(n.args) < 2) or isinstance(n, ast.Compare) and len(n.ops) > 1:
                    raise ValueError(f"not something a worth can be made of: {ast.unparse(n)}")
            self.trees[name] = tree.body
        self.facts = sorted({n.id for t in self.trees.values() for n in ast.walk(t) if isinstance(n, ast.Name)} - {"min", "max"})
        self.code = {k: compile(ast.Expression(t), "worth", "eval") for k, t in self.trees.items()}

    def worth(self, facts):
        """{option: worth}, or None where it cannot be worked out, as when something is divided by nothing."""
        try:
            out = {k: self.sign * eval(c, {"__builtins__": {}, "min": min, "max": max}, facts) for k, c in self.code.items()}
        except (ZeroDivisionError, OverflowError):
            return None
        return out if all(v == v and abs(v) != float("inf") for v in out.values()) else None

    def best(self, facts):
        w = self.worth(facts)
        return w and max(w, key=w.get)

    def worths(self, facts, n):
        """The worth of every option in n situations at once, one row each. facts: {name: one value or n of them}."""
        with np.errstate(all="ignore"):
            return np.array([np.broadcast_to(self.sign * _many(t, facts), n) for t in self.trees.values()], float)

    def bests(self, facts, n):
        """The number of the best option in each situation, -1 where it cannot be worked out."""
        w = self.worths(facts, n)
        return np.where(np.isfinite(w).all(0), w.argmax(0), -1)

    def settled(self, ranges):
        """The option that is best whatever the facts are within these ranges, shown by bounds; or None if that is not shown."""
        for a in self.trees:
            if all(self._least(a, b, ranges) >= 0 for b in self.trees if b != a):
                return a
        return None

    def _least(self, a, b, ranges):
        lo, hi = bounds(self.trees[a], ranges), bounds(self.trees[b], ranges)
        if lo is None or hi is None:
            return -1
        gap = lo[0] - hi[1] if self.sign > 0 else hi[0] - lo[1]
        return gap if gap == gap else -1                       # "nan" is what endless minus endless gives


def _many(node, facts):
    if isinstance(node, ast.Constant):
        return np.float64(node.value)
    if isinstance(node, ast.Name):
        return facts[node.id]
    if isinstance(node, ast.UnaryOp):
        return -_many(node.operand, facts)
    if isinstance(node, ast.IfExp):
        return np.where(_many(node.test, facts), _many(node.body, facts), _many(node.orelse, facts))
    if isinstance(node, ast.Compare):
        return MANY[type(node.ops[0])](_many(node.left, facts), _many(node.comparators[0], facts))
    if isinstance(node, ast.Call):
        out = _many(node.args[0], facts)
        for x in node.args[1:]:
            out = (np.minimum if node.func.id == "min" else np.maximum)(out, _many(x, facts))
        return out
    return MANY[type(node.op)](_many(node.left, facts), _many(node.right, facts))


MANY = {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply, ast.Div: np.divide, ast.Lt: np.less, ast.LtE: np.less_equal,
        ast.Gt: np.greater, ast.GtE: np.greater_equal}


def bounds(node, ranges):
    """(least, most) a formula can come to, or None if that cannot be said."""
    if isinstance(node, ast.Constant):
        return float(node.value), float(node.value)
    if isinstance(node, ast.Name):
        return ranges[node.id]
    if isinstance(node, ast.UnaryOp):
        x = bounds(node.operand, ranges)
        return x and (-x[1], -x[0])
    if isinstance(node, ast.Call):
        parts, f = [bounds(x, ranges) for x in node.args], min if node.func.id == "min" else max
        return None if None in parts else (f(p[0] for p in parts), f(p[1] for p in parts))
    if isinstance(node, ast.IfExp):
        x, y = bounds(node.body, ranges), bounds(node.orelse, ranges)
        return x and y and (min(x[0], y[0]), max(x[1], y[1]))
    if not isinstance(node, ast.BinOp):
        return None
    x, y = bounds(node.left, ranges), bounds(node.right, ranges)
    if x is None or y is None or isinstance(node.op, ast.Div) and y[0] <= 0 <= y[1]:
        return None
    if isinstance(node.op, ast.Add):
        return x[0] + y[0], x[1] + y[1]
    if isinstance(node.op, ast.Sub):
        return x[0] - y[1], x[1] - y[0]
    do = operator.mul if isinstance(node.op, ast.Mult) else operator.truediv
    corners = [do(p, q) for p in x for q in y]
    return None if any(c != c for c in corners) else (min(corners), max(corners))


@dataclass
class Report:
    """What one source said about one fact, turned into the unit asked for."""
    source: str
    values: tuple
    right: float                      # how often this source is right, as far as is known
    origins: tuple = ()               # who it has it from; empty when it does not say
    rounding: tuple = ()              # half a unit in the last place printed, for each value


@dataclass
class Belief:
    """groups: [(values, share)]. What is left over is "none of these", and `usual` holds values that are then possible."""
    groups: list = field(default_factory=list)
    other: float = 1.0
    usual: tuple = ()                 # values seen on similar things, or an even spread over the owner's limits
    within: tuple = (float("-inf"), float("inf"))

    def draw(self, rng):
        """One possible value, or None where nothing says what it could be."""
        x, y = rng.random(), rng.random()
        for values, share in self.groups:
            if x < share:
                return values[int(y * len(values))]
            x -= share
        return self.usual[int(y * len(self.usual))] if self.usual else None

    def range(self):
        if self.other > 0:
            return self.within
        every = [v for values, _ in self.groups for v in values]
        return min(every), max(every)

    def places(self):
        """Values worth trying to see whether the fact matters. Where nothing is known this looks everywhere and believes nothing."""
        lo, hi = self.within
        return [v for values, _ in self.groups for v in values] + ([*self.usual] or [v for v in WIDE if lo <= v <= hi] if self.other > 0 else [])

    top = property(lambda self: max(self.groups, key=lambda g: g[1], default=None))


def known(value):
    return Belief([((value,), 1.0)], 0.0)


def believe(reports, same, usual=(), within=(float("-inf"), float("inf")), options=2):
    """Put reports together. same(a, b): whether two values mean the same for the purpose at hand.

    A source is right as often as its record says and otherwise says anything at all, which may land on the right value by
    luck. How likely a value is to be landed on, and to be true before anyone was asked, is the share of usual values that
    mean the same; where nothing is known of those, one in as many as there are options or groups. Sources that have it
    from the same place, or that may be copies of each other, count once.
    """
    groups = grouped([v for r in reports for v in r.values], same)
    weights, left = [], 1.0
    for g in groups:
        c = chance(g, same, usual, max(options, len(groups) + 1))
        weight = c
        for r, part in _apart([(r, sum(v in g for v in r.values) / len(r.values)) for r in reports if any(v in g for v in r.values)]):
            by_luck = (1 - r.right) * c
            weight *= (r.right * part + by_luck) / by_luck if by_luck else 1e12
        weights.append(weight)
        left -= c
    left = max(left, 1e-6)
    whole = sum(weights) + left
    return Belief([(tuple(g), w / whole) for g, w in zip(groups, weights)], left / whole, tuple(usual), within)


def grouped(values, same):
    groups = []
    for v in sorted(set(values)):
        if groups and same(groups[-1][-1], v):
            groups[-1].append(v)
        else:
            groups.append([v])
    return groups


def chance(group, same, usual, ways):
    return (sum(any(same(u, v) for v in group) for u in usual) + 1) / (len(usual) + 2) if usual else 1 / ways


def _apart(supports):
    """One report for every origin: the best of those that may be copies of each other."""
    kept = []
    for r, part in sorted(supports, key=lambda x: -x[0].right):
        if not any(copies(r, q) for q, _ in kept):
            kept.append((r, part))
    return kept


def copies(a, b):
    """Whether two reports may be one and the same. Where both name their origin that decides, otherwise the printed digits do."""
    if a.source == b.source or akin(a.origins, b.origins):
        return True
    return not (a.origins and b.origins) and any(abs(v - w) <= (p + q) * (1 + 1e-9)
                                                 for v, p in zip(a.values, a.rounding) for w, q in zip(b.values, b.rounding))


@dataclass(frozen=True)
class Doubt:
    """How things stand with a choice."""
    choice: object                    # the option to take now, or None when nothing speaks for any
    wrong: float                      # chance that another would turn out better
    loss: object                      # what that is worth on average, in the owner's measure; None where a fact could be anything
    sure: float = 0.0                 # 1 when one option is best wherever one looks, less the more evenly it is spread

    def __bool__(self):
        return self.wrong > 0


class View:
    """A choice seen with what is believed about its facts."""

    def __init__(self, choice, beliefs, control=None, seed=0):
        self.choice, self.beliefs, self.control = choice, beliefs, control
        self.dice = np.random.default_rng(seed)
        self.stand = {f: np.array(b.places(), float) for f, b in beliefs.items()}
        self.chances = {f: self.dice.random((3, DRAWS)) for f in choice.facts}      # the same ones throughout, so that views can be compared
        self.around = {f: self._drawn(f, beliefs[f], AROUND)[0] for f in choice.facts}
        self.signs = {f: {} for f in choice.facts}
        self.matters = {f: self._matters(f) for f in choice.facts}
        for f, two in self.matters.items():          # where to look for a fact nothing is known of: the telling values as often as the rest
            if two:
                self.stand[f] = np.concatenate([self.stand[f], np.tile(two, max(1, len(self.stand[f]) // 2))])

    def _spend(self, n):
        if self.control:
            self.control.spend(n)

    def _drawn(self, f, belief, n):
        """n possible values, and which of them only stand in for a value nothing is known of."""
        x, y, z = (row[:n] for row in self.chances[f])
        out = self.stand[f][(z * len(self.stand[f])).astype(int)]
        missing, low = np.ones(n, bool), 0.0
        for values, share in belief.groups:
            here = (x >= low) & (x < low + share)
            out = np.where(here, np.array(values, float)[(y * len(values)).astype(int)], out)
            missing &= ~here
            low += share
        if len(belief.usual):
            out = np.where(missing, np.array(belief.usual, float)[(y * len(belief.usual)).astype(int)], out)
            missing[:] = False
        elif belief.other == 0:
            missing[:] = False
        return out, missing

    def _sign(self, f, v):
        """The best option for this value of the fact, in each of the situations looked at."""
        if v not in self.signs[f]:
            self.signs[f][v] = self.choice.bests({**self.around, f: v}, AROUND).tobytes()
        return self.signs[f][v]

    def _matters(self, f):
        """A pair of its possible values with which different options are best, the rest being equal; or None."""
        b = self.beliefs[f]
        if b.other == 0 and len({v for g, _ in b.groups for v in g}) < 2:
            return None
        self._spend(1)
        if self.choice.settled({g: self.beliefs[g].range() for g in self.choice.facts}):
            return None
        places = b.places()
        seen = np.array([self.choice.bests({**self.around, f: v}, AROUND) for v in places])
        for column in seen.T:
            kinds = [k for k in dict.fromkeys(column.tolist()) if k >= 0]
            if len(kinds) > 1:
                return tuple(places[int(np.argmax(column == k))] for k in kinds[:2])
        return None

    def same(self, f):
        """Whether two values of a fact mean the same: no other fact, as far as is known, makes them lead to different options."""
        return lambda a, b: a == b or self._sign(f, a) == self._sign(f, b)

    def doubt(self, change=None, draws=DRAWS, quick=False):
        """How things stand, or would stand if some beliefs were others. quick: without asking whether what is missing matters each time."""
        now, facts, missing = {**self.beliefs, **(change or {})}, {}, {}
        self._spend(1)
        for f in self.choice.facts:
            facts[f], gone = self._drawn(f, now[f], draws)
            if gone.any() and self.matters[f]:
                missing[f] = gone
        w = self.choice.worths(facts, draws)
        good = np.isfinite(w).all(0)
        best = np.where(good, w.argmax(0), -1)
        sure = sum((np.count_nonzero(best == i) / draws) ** 2 for i in range(len(w)))      # orders the looks, and is never believed
        if missing and not quick:
            good &= ~self._open(facts, missing, best, draws)
        elif missing:
            good &= ~np.any(list(missing.values()), axis=0)
        if not good.any():
            return Doubt(None, 1.0, None, sure)
        w, blind = w[:, good], draws - int(good.sum())
        take = int(w.mean(1).argmax())
        short = w.max(0) - w[take]
        return Doubt(list(self.choice.options)[take], (np.count_nonzero(short > 0) + blind) / draws, None if blind else float(short.mean()), sure)

    def _open(self, facts, missing, best, draws):
        """In which situations the missing facts could still change the best option, with the rest as it is there."""
        out = np.zeros(draws, bool)
        for _ in range(60):
            other = {f: np.where(gone, self.dice.choice(self.stand[f], draws), facts[f]) for f, gone in missing.items()}
            out |= self.choice.bests({**facts, **other}, draws) != best
        return out


class Alone(View):
    """One fact wanted for itself: its possible values are the options."""

    def __init__(self, name, belief, same):
        self.name, self.beliefs, self._same = name, {name: belief}, same
        self.matters = {name: belief.other > 0 or len(belief.groups) > 1}

    def same(self, f):
        return self._same

    def doubt(self, change=None, draws=0, quick=False):
        b = {**self.beliefs, **(change or {})}[self.name]
        shares = [share for _, share in b.groups]
        best = max(shares, default=0.0)
        return Doubt(b.top[0][0] if shares else None, 1 - best, None, sum(x * x for x in shares) if shares else 0.0)
