"""Constants that no request mentions, and how exactly the examples pin them down.

Examples never state the constant in a rule. They leave a range for it: between the largest amount that was
still mild and the smallest that was severe, or between the rates that all the rounded results allow. The
simplest number in that range is the likeliest one, because there are few simple numbers, so one of them seldom
fits by chance. If even the simplest needs more digits than the range is worth, the middle of the range is as
good a guess. The ends of the range come along as rivals. Wherever they would give another answer, EIC then
knows that its examples do not settle the matter.
"""
from decimal import Decimal
from itertools import chain, combinations, product
from math import log2
from time import monotonic

import numpy as np

from .inherited import places, quantities
from .language import constant_bits
from .search import Numeric, Solution
from .solve import resume, tactic
from .values import simplest, tidy, weight

HALF = ("const", Decimal("0.5"))
ODD = 3.0           # bits: of the constants in rules that people make, about one in eight is no simple number
SETTLED = 6.0       # bits: a number this much simpler than its range asks for is not there by chance, and leaves nothing open


def about(low, high):
    """The price of a number that is only known to lie in this range: as many digits as the range allows to tell, and that it is none of the simple ones."""
    low, high = float(low), float(high)
    return 5.0 + ODD + log2(max(2.0, max(abs(low), abs(high)) / max(high - low, 1e-15)))


def const(x):
    return ("const", x)


def between(low, high, start, end):
    """The simplest number in one stretch of a range: from 0, its lowest number, to 1, its highest."""
    low, high = float(low), float(high)
    return simplest(*sorted((low + start * (high - low), low + end * (high - low))))


def shape(column):
    """What stays of a column of amounts when it is measured from another point, in another unit, or the other way round."""
    start, unit = column[0], next((x for x in column - column[0] if x), 1.0)
    return tuple(np.round((column - start) / unit, 9))


def ranked(options):
    """The shortest of [(price, rule)], with the others beside it as far as they are in the running."""
    options = sorted(options, key=lambda t: t[0])
    price, rule = options[0]
    return Solution(rule, price, also=[Solution(r, p) for p, r in options[1:] if r != rule and p <= price + SETTLED])


# ---------------------------------------------------------------- results that depend on how large something is

@tactic("graded", lambda g: g.known >= 5 and 2 <= len(set(g.out)) <= 7 and 2 * len(set(g.out)) <= g.known, "the result depends on how large something is")
def graded(solver, node, deadline):
    yield from resume(node, "graded", lambda: _grades(solver, node), deadline)


def _grades(solver, node):
    """Look for an amount that puts the cases in an order in which every result has a stretch of its own."""
    goal, read, looked, orders = node.goal, {}, None, set()
    worth = sum(weight(y) for y in set(goal.out)) if goal.kind != "bool" else 1.0
    most = 3 if goal.kind == "bool" else len(set(goal.out)) + 1
    for top in range(8, 30):
        while True:
            bank = solver.bank(node, monotonic() + 0.03, top)
            if bank is not looked:
                read, looked = {}, bank
            for price in sorted({p for kind in ("int", "dec") for p in bank.levels.get(kind, ()) if p <= bank.level}):
                for kind in ("int", "dec"):
                    items = bank.levels.get(kind, {}).get(price, ())
                    for values, expr in items[read.get((kind, price), 0):]:
                        runs = stretches(values, bank.target, most)
                        if runs and len(runs) > 1:
                            order = tuple(sorted(range(len(values)), key=values.__getitem__))
                            if order not in orders:             # another amount with the same order says the same
                                orders |= {order, order[::-1]}
                                yield by_stretches(goal, expr, runs, price + 6 + worth)
                    read[kind, price] = len(items)
                yield None
            if bank.level >= top or bank.full:
                break
        if bank.full:
            return


def stretches(values, target, most):
    """[(lowest, highest, result)] in the order of this amount. None if equal amounts give different results, or the results change too often."""
    runs = []
    for i in sorted(range(len(target)), key=values.__getitem__):
        x, y = values[i], target[i]
        if runs and runs[-1][2] == y:
            runs[-1][1] = x
        elif len(runs) == most or runs and runs[-1][1] == x:
            return None
        else:
            runs.append([x, x, y])
    return runs


def by_stretches(goal, expr, runs, price):
    """The rule with the simplest limits between the stretches, and beside it the same rule with other limits that the examples allow."""
    gaps = [(a[1], b[0]) for a, b in zip(runs, runs[1:])]
    whole = all(type(x) is int for gap in gaps for x in gap)
    below = lambda cut: ("less", expr, const(cut[0])) if cut[1] else ("no", ("less", const(cut[0]), expr))     # up to a limit, without it or with it

    def made(cuts):
        if goal.kind == "bool":
            first = [below(c) for c in cuts]
            if len(runs) == 2:
                (cut, open_), = cuts
                return first[0] if runs[0][2] else ("less", const(cut), expr) if not open_ else ("no", first[0])
            inside = ("both", ("no", first[0]), first[1])
            return ("no", inside) if runs[0][2] else inside
        out = const(runs[-1][2])
        for cut, run in zip(reversed(cuts), reversed(runs[:-1])):
            out = ("choose", below(cut), const(run[2]), out)
        return out

    turned = goal.kind == "bool" and len(runs) == 2 and not runs[0][2]          # "more than" is shorter to say than "not less than"

    def middle(low, high):
        """(price, (a number, whether the stretch ends before it)). A number that the request mentions is likelier than one that it never does."""
        named = [(max(1.0, p - 2), (v, not turned)) for k, v, p in goal.consts if k in ("int", "dec") and low < v < high]
        a, b = simplest(low, high, above=True), simplest(low, high, below=True)
        free = (a, True) if constant_bits(a) <= constant_bits(b) - 4 * turned else (b, False)
        return min([(log2(goal.known + 1) + log2(len(set(goal.out))), free), *named], key=lambda t: t[0])

    def places(low, high):
        """[(price, limit)]: at its simplest, and as low and as high as the examples allow. Each limit is open by itself."""
        price, cut = middle(low, high)
        if whole and high - low == 1:
            return [(price, cut)]
        ends = ((low, False), (high, True)) if whole else ((between(low, high, 0, 0.05), False), (between(low, high, 0.95, 1), True))
        return [(price, cut), *((price + 1, end) for end in ends)]

    held = [places(*g) for g in gaps]
    if len(held) < 3:
        chosen = list(product(*held))
    else:                                       # one at a time, and all together
        chosen = [[h[0] for h in held], *([h[i] if k == j else h[0] for k, h in enumerate(held)] for j in range(len(held)) for i in range(1, len(held[j]))),
                  *([h[min(i, len(h) - 1)] for h in held] for i in (1, 2))]
    return ranked([(price + sum(p for p, _ in cuts), made([cut for _, cut in cuts])) for cuts in chosen])


# ---------------------------------------------------------------- amounts that multiply and divide

@tactic("in_proportion", lambda g: g.kind in ("int", "dec") and g.known >= 5 and len(set(g.out)) > 3, "known amounts multiplied and divided, with a constant that is not mentioned")
def in_proportion(solver, node, deadline):
    yield from resume(node, "in_proportion", lambda: _products(solver, node), deadline)


def readings(goal):
    """What an exact amount may have been, given that results are stated rounded: [(lowest, highest, how to round it, price)]."""
    ys = np.array([float(y) for y in goal.out])
    if goal.kind == "dec":
        slack = 0.5 * 10.0 ** -places(goal.out)
        return [(ys - slack, ys + slack, lambda e: e, 0)]
    slack = 1e-9 * np.maximum(1.0, np.abs(ys))
    zero = const(0)
    return [(ys - slack, ys + slack, lambda e: e, 0), (ys - 0.5, ys + 0.5 - slack, lambda e: ("floor", ("add", e, HALF)), 21),
            (ys, ys + 1 - slack, lambda e: ("floor", e), 8), (ys - 1 + slack, ys, lambda e: ("sub", zero, ("floor", ("sub", zero, e))), 22)]


def _chain(items):
    out = None
    for x in items:
        out = x if out is None else ("mul", out, x)
    return out


def _products(solver, node):
    goal, seen = node.goal, set()
    for top, count in ((6, 4), (9, 6), (12, 7)):
        known = quantities(solver, node, monotonic() + 0.1, top, count)
        yield None
        if not known:
            continue
        xs = np.array([[float(v) for v in column] for _, _, column in known]).T
        if not np.isfinite(xs).all():
            continue
        ways = [(lo, hi, wrap, price, False) for lo, hi, wrap, price in readings(goal)]
        if goal.kind == "dec" and (ways[0][0] >= 0).all():
            ways.append((ways[0][0] ** 2, ways[0][1] ** 2, lambda e: ("root", e), 9, True))
        for size in range(1, min(4, len(known)) + 1):
            powers = np.array(list(product((1, -1, 2, -2), repeat=size)))
            for chosen in combinations(range(len(known)), size):
                with np.errstate(all="ignore"):
                    table = np.prod(xs[:, None, list(chosen)] ** powers[None].astype(float), axis=2)
                    fine = np.isfinite(table).all(axis=0) & (table != 0).all(axis=0)
                    for lo, hi, wrap, extra, rooted in ways:
                        a, b = lo[:, None] / table, hi[:, None] / table
                        low, high = np.minimum(a, b).max(axis=0), np.maximum(a, b).min(axis=0)
                        for j in np.flatnonzero(fine & (low <= high) & (low * high > 0)):
                            law = 0 if rooted else extra, *np.round((table[:, j] / table[0, j]) ** (0.5 if rooted else 1), 9)
                            if law in seen:             # the same amounts in another unit
                                continue
                            seen.add(law)
                            yield _product([(known[c][0], known[c][1], int(k)) for c, k in zip(chosen, powers[j])], float(low[j]), float(high[j]), wrap, extra)
                yield None


def _product(factors, low, high, wrap, extra):
    """The product with the constant said in the simplest way: as a factor, as a divisor, or as both."""
    up, down = [e for e, _, k in factors for _ in range(k)], [e for e, _, k in factors for _ in range(-k)]
    base = extra + sum((p + 4) * abs(k) for _, p, k in factors)

    def made(top, bottom):
        above, below = _chain([*up, *top]) or const(1), _chain([*down, *bottom])
        return wrap(("div", above, below) if below else above)

    if low <= 1 <= high:
        ways = [(0.0, [], [])]
    else:
        m, d = simplest(low, high), simplest(*sorted((1 / high, 1 / low)))
        ways = [(4 + constant_bits(m), [const(m)], []), (6 + constant_bits(d), [], [const(d)])]
        for q in range(2, 13):
            p = simplest(low * q, high * q)
            if isinstance(p, int):
                ways.append((10 + constant_bits(p) + constant_bits(q), [const(p)], [const(q)]))
    price, top, bottom = min(ways, key=lambda t: t[0])
    options = [(base + price, made(top, bottom))]
    if high - low > 1e-9 * abs(high):
        options += [(base + 4 + about(low, high) + more, made([const(between(low, high, *part))], [])) for more, part in ((0, (0.25, 0.75)), (1, (0, 0.1)), (1, (0.9, 1)))]
    return ranked(options)


# ---------------------------------------------------------------- one amount that follows another in a straight line

@tactic("straight_line", lambda g: g.kind in ("int", "dec") and g.known >= 4 and len(set(g.out)) > 3, "so much for each, and so much in any case")
def straight_line(solver, node, deadline):
    yield from resume(node, "straight_line", lambda: chain(_mostly(solver, node), _lines(solver, node)), deadline)


def _mostly(solver, node, tries=300):
    """Whole amounts weighed and added up, if that is right in more cases than chance allows. What holds in the others can then be looked for by itself.

    The weights come from a few cases drawn at random, just enough to fix them. If other cases bear them out, those drawn were of the same sort.
    """
    goal, n, best = node.goal, node.goal.known, {}
    names = [x for x in goal.names if goal.kinds[x] == "int" and len(set(goal.columns[x][:n])) > 1][:6]
    enough = max(len(names) + 3, 0.35 * n)
    if goal.kind != "int" or not names or n < enough:
        return
    xs, y = np.array([[float(v) for v in goal.columns[x][:n]] for x in names] + [[1.0] * n]).T, np.array([float(v) for v in goal.out])
    if max(np.abs(xs).max(), np.abs(y).max()) > 1e9:
        return
    draw = np.random.default_rng(7)
    for _ in range(5):
        drawn = draw.permuted(np.tile(np.arange(n), (tries, 1)), axis=1)[:, :len(names) + 1]
        table = xs[drawn]
        fine = np.abs(np.linalg.det(table)) > 1e-6
        exact = np.linalg.solve(table[fine], y[drawn][fine][:, :, None])[:, :, 0]
        weights = np.round(exact)
        for w in np.unique(weights[(np.abs(exact - weights) < 1e-5).all(axis=1) & (np.abs(weights) < 1e7).all(axis=1)], axis=0):
            right = xs @ w == y
            if right.sum() >= enough:
                best[tuple(map(int, w))] = right
        yield None
    size = lambda w: sum(4 + (0 if abs(c) == 1 else 4 + constant_bits(abs(c))) + 2 * (k < len(names)) for k, c in enumerate(w) if c)
    for w in sorted(best, key=lambda w: (-best[w].sum(), size(w)))[:2]:
        rule = None
        for c, x in sorted(zip(w, (*(("var", x) for x in names), None)), key=lambda t: (t[0] < 0, t[1] is None)):
            part = const(abs(c)) if x is None else x if abs(c) == 1 else ("mul", x, const(abs(c)))
            rule = rule if not c else (("add" if c > 0 else "sub"), rule or const(0), part) if rule or c < 0 else part
        if rule is None:
            continue
        if best[w].all():
            yield Solution(rule, size(w))
            continue
        column = tuple(int(v) for v in xs @ np.array(w, dtype=float))
        for price, e, make, fits in Numeric([(rule, 8, column)], goal.out, n, "int").nearly():
            yield ranked([(price + size(w) - 8 + paid, make(e, const(c))) for paid, c in fits])
        share = float(best[w].mean())
        node.memory["nearly"] = [(share, rule), *node.memory.get("nearly", ())][:8]
        solver.lead(node, share)
        yield None


def _lines(solver, node):
    goal, seen = node.goal, set()
    for top, count in ((6, 12), (10, 60), (14, 200)):
        known = quantities(solver, node, monotonic() + 0.1, top, count)
        yield None
        for expr, price, column in known:
            t = np.array([float(v) for v in column])
            if not np.isfinite(t).all() or np.abs(t).max() > 1e12 or shape(t) in seen:
                continue
            seen.add(shape(t))
            for lo, hi, wrap, extra in readings(goal):
                apart = t[:, None] - t[None, :]
                right = apart > 0
                low = ((lo[:, None] - hi[None, :])[right] / apart[right]).max()
                high = ((hi[:, None] - lo[None, :])[right] / apart[right]).min()
                if low <= high and low * high > 0:
                    made = _line(expr, price + extra, t, lo, hi, float(low), float(high), wrap)
                    if made:
                        yield made
            yield None


def _several(low, high, most=12):
    """Numbers in a range, simple ones first."""
    first, out = simplest(low, high), []
    if first is None:
        return out
    out.append(first)
    place = Decimal(first).normalize().as_tuple().exponent if first else 0
    for finer in range(0, 3):
        step = Decimal(1).scaleb(place - finer)
        x, end = (Decimal(low) / step).to_integral_value(rounding="ROUND_CEILING") * step, Decimal(high)
        while x <= end and len(out) < most:
            if x and tidy(x) not in out:
                out.append(tidy(x))
            x += step
    return out


def _line(t, price, amounts, lo, hi, low, high, wrap):
    """How much for each and how much in any case, said in the simplest of several ways."""
    rest = lambda slope: (float((lo - slope * amounts).max()), float((hi - slope * amounts).min()))
    plus = lambda e, x: e if not x else ("add", e, const(x)) if x > 0 else ("sub", e, const(-x))
    cost = lambda x: 4 + constant_bits(abs(x)) if x else 0.0
    ways = []
    for m in _several(low, high):
        a, b = rest(float(m))
        if a <= b:
            x, y = simplest(a, b), simplest(*sorted((a / float(m), b / float(m))))
            each = (lambda e: e) if m == 1 else (lambda e, m=m: ("mul", e, const(m)))
            own = 0.0 if m == 1 else 4 + constant_bits(m)
            ways += [(own + cost(x), plus(each(t), x)), (own + cost(y), each(plus(t, y)))]
    for d in _several(*sorted((1 / high, 1 / low))):
        a, b = rest(1 / float(d))
        if a <= b and d != 1:
            x, y = simplest(a, b), simplest(*sorted((a * float(d), b * float(d))))
            ways += [(6 + constant_bits(d) + cost(x), plus(("div", t, const(d)), x)), (6 + constant_bits(d) + cost(y), ("div", plus(t, y), const(d)))]
    for q in range(3, 13):
        for p in _several(low * q, high * q, 3):
            if isinstance(p, int) and p % q:
                a, b = rest(p / q)
                if a <= b:
                    y = simplest(*sorted((a * q / p, b * q / p)))
                    ways.append((10 + constant_bits(p) + constant_bits(q) + cost(y), ("div", ("mul", plus(t, y), const(p)), const(q))))
    options = [(price + own, wrap(rule)) for own, rule in sorted(ways, key=lambda w: w[0])[:1]]
    if high - low > 1e-9 * abs(high):
        a, b = rest((low + high) / 2)
        size = price + 8 + about(low, high) + about(min(a, b), max(a, b))
        for more, part in (0, (0.3, 0.7)), (1, (0.02, 0.1)), (1, (0.9, 0.98)):
            m = between(low, high, *part)
            a, b = rest(float(m))
            if a <= b:
                options.append((size + more, wrap(plus(("mul", t, const(m)), simplest(a, b)))))
    return ranked(options) if options else None
