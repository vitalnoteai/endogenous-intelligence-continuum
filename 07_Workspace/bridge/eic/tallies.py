"""Which, how many, and how much in all, of the items for which something holds.

A result such as "three of them have a fever" does not say which three. Nobody can learn from it item by item what
counts, and a search that puts a rule together piece by piece gets no sign that it is near. But for each simple
question that can be asked about an item, the items it picks are quickly found in every example. One that picks the
right ones, or the right number of them, each time is seldom there by chance. The limit in the question may be
mentioned in the request or never.
"""
from time import monotonic
from types import SimpleNamespace

import numpy as np

from .language import bits, substitute
from .scales import by_stretches, stretches
from .search import Solution
from .solve import fresh, resume, tactic

NUMBERS = ("int", "dec")
MOST = 240              # different amounts that are looked at as limits
QUESTIONS = ((lambda x, q: ("same", x, q), lambda x, q: x == q), (lambda x, q: ("no", ("same", x, q)), lambda x, q: x != q),
             (lambda x, q: ("less", x, q), lambda x, q: x < q), (lambda x, q: ("less", q, x), lambda x, q: x > q),
             (lambda x, q: ("no", ("less", x, q)), lambda x, q: x >= q), (lambda x, q: ("no", ("less", q, x)), lambda x, q: x <= q))
MEMBERS = ((lambda x, q: ("holds", q, x), lambda x, q: x in q), (lambda x, q: ("no", ("holds", q, x)), lambda x, q: x not in q))


def plain(kind):
    return isinstance(kind, tuple) and kind[0] == "list" and isinstance(kind[1], str)


@tactic("of_those", lambda g: (g.kind in NUMBERS or plain(g.kind)) and g.known >= 4 and len(set(g.out)) > 1, "which, how many, or how much in all, of the items for which something holds")
def of_those(solver, node, deadline):
    yield from resume(node, "of_those", lambda: _those(solver, node), deadline)


def _those(solver, node):
    goal, tried, tops, bank = node.goal, set(), iter(range(6, 24, 2)), None
    while bank is not None and node.bank is not bank or (top := next(tops, None)):     # once more at the same depth if another case has come into view
        bank = solver.bank(node, monotonic() + 0.05, top)
        y, m = bank.target, bank.m
        near = lambda kind, limit: [(p, e, v[:m]) for p, v, e in bank.entries(kind, limit, top)]
        lists = sorted(((p, e, v, kind[1]) for kind in list(bank.levels) if plain(kind) for p, e, v in near(kind, 24)), key=lambda t: t[0])
        for price, held, rows, kind in lists:
            for own, result in _results(goal, lists, held, rows, y):
                yield None
                size = price + own - sum(bits(e) for e in (held, result.beside) if e)
                ruled = lambda question, more=0.0: Solution(result.rule(question), size + more + bits(result.rule(question)))
                if (key := (rows, result.beside)) not in tried:
                    tried.add(key)
                    yield from _unmentioned(goal, result, rows, kind, size)
                    if kind in NUMBERS and any(x < 0 for xs in rows for x in xs) and not result.beside:
                        yield from _unmentioned(goal, result, [tuple(map(abs, xs)) for xs in rows], kind, size, lambda x: ("size_of", x))
                for (of, tests) in ((kind, QUESTIONS if kind in NUMBERS else QUESTIONS[:2]), (("list", kind), MEMBERS)):
                    for paid, known, told in near(of, 40 if of == kind else 12):
                        if told != rows and (key := (rows, result.beside, told)) not in tried:
                            tried.add(key)
                            for question, test in tests:
                                if result.fits(test, rows, told):
                                    yield ruled(question(result.item, known), paid - bits(known))
        if bank.full:
            return


class Result:
    """What is made of the items that pass a question: how many they are, what goes with each of them added up, or what goes with each of them."""

    def __init__(self, goal, way, held, y, beside=None, amounts=None):
        self.way, self.held, self.y, self.beside, self.amounts, self.names = way, held, y, beside, amounts, fresh(goal, "x", "i")
        self.item = ("var", self.names[0])

    def fits(self, test, rows, told):
        """Does this question pick the right items in every case?"""
        for r, (xs, q) in enumerate(zip(rows, told)):
            if self.way == "count":
                got = sum(test(x, q) for x in xs)
            else:
                got = [w for w, x in zip(self.amounts[r], xs) if test(x, q)]
                got = sum(got) if self.way == "total" else tuple(got)
            if got != self.y[r]:
                return False
        return True

    def rule(self, question):
        if self.beside is None:
            kept = ("keep", ("fn", self.names[:1], question), self.held)
            return kept if self.way == "those" else (self.way, kept)
        question = substitute(question, {self.names[0]: ("at", self.held, ("var", self.names[1]))})
        if self.way == "those":
            return ("keep", ("fn", self.names, question), self.beside)
        return ("total", ("map", ("fn", self.names, ("choose", question, self.item, ("const", 0))), self.beside))


def _results(goal, lists, held, rows, y):
    """What could be made of the items of this list, by itself or with others that run beside it."""
    long, own = [len(xs) for xs in rows], goal.kind if plain(goal.kind) else None
    if own is None and goal.kind == "int" and all(0 <= n <= k for n, k in zip(y, long)):
        yield 0, Result(goal, "count", held, y)
    way, beside = "those" if own else "total", 0
    for price, expr, amounts, kind in lists:
        if beside < 10 and (kind == own[1] if own else kind in NUMBERS) and [len(w) for w in amounts] == long:
            if own is None or all(len(n) <= len(w) and set(n) <= set(w) for n, w in zip(y, amounts)):
                beside += 1
                yield (0, Result(goal, way, held, y, None, amounts)) if expr == held else (price, Result(goal, way, held, y, expr, amounts))


def _unmentioned(goal, result, rows, kind, size, of=lambda x: x):
    """Questions with a word or a limit that no request mentions."""
    values, item = {x for xs in rows for x in xs}, of(result.item)
    if kind != "bool" and len(values) <= MOST:
        for c in sorted(values, key=str):
            for question, test in QUESTIONS[:2]:
                if result.fits(test, rows, (c,) * len(rows)):
                    rule = result.rule(question(item, ("const", c)))
                    yield Solution(rule, size + bits(rule))
    if kind in NUMBERS and 2 <= len(values) <= MOST:
        scene, shell = SimpleNamespace(kind="bool", consts=goal.consts, known=sum(map(len, rows)), out=(True, False)), bits(result.rule(result.item)) - bits(result.item)
        for runs in _known(result, rows) if result.way == "those" else _cuts(result, rows, sorted(values)):
            yield by_stretches(scene, item, runs, 0.0).within(result.rule, size + shell)


def _known(result, rows):
    """The limits between items that are in the result and those that are not."""
    said = []
    for xs, each, got in zip(rows, result.amounts, result.y):
        for x, w in zip(xs, each):
            if each.count(w) == 1 or w not in got or got.count(w) == each.count(w):         # with twins it is not known which of them is meant
                said.append((x, w in got))
    runs = stretches([x for x, _ in said], [inside for _, inside in said], 3)
    if runs and len(runs) > 1:
        yield runs


def _cuts(result, rows, every):
    """Limits beyond which, or between which, the items of every case add up to its result."""
    place, below = {x: k for k, x in enumerate(every)}, np.zeros((len(rows), len(every) + 1))       # below[r, k]: what the items of row r under every[k] add up to
    for r, xs in enumerate(rows):
        for x, w in zip(xs, result.amounts[r] if result.amounts else (1,) * len(xs)):
            below[r, place[x] + 1] += float(w)
    below, y = below.cumsum(axis=1), np.array([float(t) for t in result.y])[:, None, None]
    span, near = below[:, None, :] - below[:, :, None], lambda a: (np.abs(a - y) < 1e-6).all(axis=0)
    for within, fine in ((True, near(span)), (False, near(below[:, -1:, None] - span))):
        starts, ends = np.nonzero(np.triu(fine, 1))
        while len(starts):
            a, b = int(starts[0]), int(ends[0])                         # with whatever else would do for either end
            low, high = [int(k) for k in starts if fine[k, b]], [int(k) for k in ends if fine[a, k]]
            part = lambda i, j, says: [[every[i], every[j - 1], says]] if i < j else []
            runs = [*part(0, min(low), not within), *part(max(low), min(high), within), *part(max(high), len(every), not within)]
            if len(runs) > 1 and max(low) < min(high):
                yield runs
            other = np.array([k not in low or m not in high for k, m in zip(starts, ends)])
            starts, ends = starts[other], ends[other]
