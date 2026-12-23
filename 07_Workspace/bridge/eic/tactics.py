"""Ways of answering a goal or of restating it as smaller goals.

Every tactic states a general relation between a result and what is known: the result is some item,
a rearrangement, a selection, a repetition, the first number with some property, and so on. What the
item, order or property is remains a goal for the whole system to work out.
"""
from collections import Counter
from decimal import Decimal
from functools import reduce
from os.path import commonprefix
from time import monotonic

from . import constrain, steps
from .language import FAULTS, attempt, bits, substitute
from .search import CEILING, Goal, Solution, arithmetic, agree, past
from .solve import fresh, shares, tactic
from .values import weight

INTS = ((0, 3), (1, 3), (2, 4))


def is_list(kind):
    return isinstance(kind, tuple) and kind[0] == "list"


def is_seq(kind):
    return kind == "str" or is_list(kind)


def item_kind(kind):
    return "str" if kind == "str" else kind[1]


class Before:
    """What stood before each of the first `count` places of a sequence, written out only where it is looked at."""

    def __init__(self, items, count):
        self.items, self.count = items, count

    def __len__(self):
        return self.count

    def __getitem__(self, j):
        return self.items[:j], j


def spread(goal, bank, groups, names, kinds, outs, kind, limit=360):
    """A goal with one row per item of each case.

    groups[r] lists the new column values for row r of the bank; outs[r] the wanted result for each,
    or None where unknown. Rows from cases without a known result are carried along unlabelled.
    """
    known, unknown = [], []
    for r, items in enumerate(groups):
        for j in range(len(items)):
            y = outs[r][j] if r < bank.m and outs[r] is not None else None
            (known if y is not None else unknown).append((r, j, y))
    if not known:
        return None
    if len(known) > limit:
        rare = Counter(y for _, _, y in known)
        keep = [k for k in known if rare[k[2]] <= 12][:limit // 2]
        rest = [k for k in known if rare[k[2]] > 12]
        room = limit - len(keep)
        known = keep + [rest[int(i * len(rest) / room)] for i in range(min(room, len(rest)))]
    unknown = unknown[:: max(1, len(unknown) // 24)][:24]
    rows, seen = [], set()
    for r, j, y in known:
        key = (bank.rows[r], groups[r][j])
        if key not in seen:
            seen.add(key)
            rows.append((*key, y))
    rows += [(bank.rows[r], groups[r][j], y) for r, j, y in unknown]
    columns = {n: [values[i] for _, values, _ in rows] for i, n in enumerate(names)}
    for n in goal.names:
        columns[n] = [goal.columns[n][r] for r, _, _ in rows]
    out = [y for _, _, y in rows if y is not None]
    return goal.part(columns, out, kind, names, kinds)


def ints_of(bank, top=12, limit=56):
    leaves = [(e, p, v) for p, v, e in bank.entries("int", limit, top)]
    leaves += [(e, p, v) for p, v, e in bank.entries("bool", 24, top)]
    have = {v for _, _, v in leaves}
    width = len(bank.rows)
    for c, price in (*INTS, (3, 5), (10, 6)):
        if (c,) * width not in have:
            leaves.append((("const", c), price, (c,) * width))
    return leaves


def parts_of(goal):
    """What each part of the result is, if every result has the same few parts."""
    kinds = goal.kind[1:] if isinstance(goal.kind, tuple) else ()
    if is_list(goal.kind):
        sizes = {len(y) for y in goal.out}
        kinds *= sizes.pop() if len(sizes) == 1 else 0
    return kinds if 2 <= len(kinds) <= 6 else ()


def columns_of(goal):
    """What stands in each column of the result, if it is a list of records."""
    item = goal.kind[1] if is_list(goal.kind) else None
    return tuple(("list", k) for k in item[1:]) if isinstance(item, tuple) and item[0] == "tup" and len(item) > 2 else ()


def in_a_row(goal):
    """Is the result a row of items to be gone through? A few numbers made from a few numbers are parts that each have a rule of their own."""
    return is_seq(goal.kind) and any(len(y) > 1 for y in goal.out) and (any(is_seq(k) for k in goal.kinds.values()) or not parts_of(goal))


# ---------------------------------------------------------------- direct search

@tactic("compose", text="combine operations from short to long")
def compose(solver, node, deadline):
    bank = solver.bank(node, deadline, 8)
    seen = 0
    while True:
        for price, expr in bank.hits[seen:]:
            yield Solution(expr, price)
        seen = len(bank.hits)
        if bank.level >= 32 or bank.full:
            node.closed.add("compose")
            return
        if past(deadline):
            return
        if not bank.grow(deadline, bank.level + 1):
            for price, expr in bank.hits[seen:]:
                yield Solution(expr, price)
            return


@tactic("calculate", lambda g: g.kind in ("int", "bool") and len(g.view[0]) >= 2, "search arithmetic and conditions")
def calculate(solver, node, deadline):
    round_ = node.rounds.get("calculate", 0)
    bank = solver.bank(node, deadline, 11 + min(8, round_))
    leaves = ints_of(bank, 11 + min(8, round_))
    found, search = arithmetic(leaves, bank.target, bank.m, node.goal.kind, deadline, bank.prices, 16 + 2 * min(9, round_), min(450000, 60000 * (1 + round_)))
    for price, expr in found:
        yield Solution(expr, price)
    if search is not None:
        for price, expr, make, fits in search.nearly():             # the constant that is missing follows from the cases
            yield scales.ranked([(price + paid, make(expr, ("const", c))) for paid, c in fits])
    if node.goal.kind == "int":
        yield from scaled(leaves, bank)


def scaled(leaves, bank):
    """One unknown constant away from something already known."""
    target, m = bank.target, bank.m
    for expr, price, values in leaves:
        values = values[:m]
        if isinstance(values[0], bool) or max(map(abs, values)) <= CEILING or len(set(values)) == 1:       # smaller numbers have been looked at with arrays
            continue
        gap = {y - x for x, y in zip(values, target)}
        if len(gap) == 1:
            c = gap.pop()
            yield Solution(("add", expr, ("const", c)) if c >= 0 else ("sub", expr, ("const", -c)), price + 7 + abs(c).bit_length())
        if all(values) and all(y % x == 0 for x, y in zip(values, target)) and len({y // x for x, y in zip(values, target)}) == 1:
            yield Solution(("mul", expr, ("const", target[0] // values[0])), price + 7 + abs(target[0] // values[0]).bit_length())
        if all(target):
            ratio = {x // y for x, y in zip(values, target)}
            for c in sorted(ratio | {r + 1 for r in ratio})[:6]:
                if c > 1 and all(x // c == y for x, y in zip(values, target)):
                    yield Solution(("quot", expr, ("const", c)), price + 8 + c.bit_length())
        spare = [x - y for x, y in zip(values, target)]
        if all(s >= 0 for s in spare) and any(spare):
            from math import gcd
            g = 0
            for s in spare:
                g = gcd(g, s)
            for c in {g, *(g // k for k in range(2, 13) if g % k == 0)}:
                if c > 1 and all(x % c == y for x, y in zip(values, target)):
                    yield Solution(("rem", expr, ("const", c)), price + 8 + c.bit_length())


def pieces(solver, node, bank, deadline, kinds=None, limit=10):
    """List-like quantities worth walking through, cheapest first."""
    out = []
    for kind in list(bank.levels):
        if is_seq(kind) and (kinds is None or kind in kinds):
            out += [(p, v, e, kind) for p, v, e in bank.entries(kind, 80, 16)]
    out.sort(key=lambda t: t[0])
    return out


def inner_bank(solver, goal, bank, values, kind, deadline, top, room=600):
    """Functions of one item (and its position), explored without a target.

    When there are too many items the smallest cases stand in for the rest; whatever is found is
    still checked on every case. Returns the bank, the names it uses and the cases it covers.
    """
    name, index = fresh(goal, "x", "i")
    cases = list(range(len(values)))
    if sum(map(len, values)) > room:
        known = sorted(range(bank.m), key=lambda r: len(values[r]))
        apart = {}
        for r in known:
            apart.setdefault(goal.kind == "bool" and bank.target[r], []).append(r)
        cases, size, turn = [], 0, 0
        piles = list(apart.values())
        while any(turn < len(p) for p in piles) and (size < room or len(cases) < 4):
            for p in piles:
                if turn < len(p):
                    cases.append(p[turn])
                    size += len(values[p[turn]])
            turn += 1
        if size > 6 * room:
            return None, None, None
        cases.sort()                    # callers match results to cases by position
    rows = [(r, x, i) for r in cases for i, x in enumerate(values[r])]
    if not rows:
        return None, None, None
    columns = {name: [x for _, x, _ in rows], index: [i for _, _, i in rows]}
    for n in goal.names:
        columns[n] = [goal.columns[n][bank.rows[r]] for r, _, _ in rows]
    inner = goal.part(columns, (), None, (name, index), (item_kind(kind), "int"), (list(range(len(rows))), []))
    small = solver.explore(inner, goal, 20000)
    small.grow(deadline, top)
    return small, (name, index), cases


@tactic("lift", lambda g: any(is_seq(k) for k in g.kinds.values()), "apply small functions to every item and gather the results")
def lift(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 9)
    done = node.memory.setdefault("lifted", {})
    round_ = min(9, node.rounds.get("lift", 0))
    level = 8 + 2 * round_
    start = len(bank.hits)
    for price, values, expr, kind in pieces(solver, node, bank, deadline)[:6 + 2 * round_]:
        if past(deadline):
            break
        if done.get(expr, 0) >= level or price > 13:
            continue
        small, names, cases = inner_bank(solver, goal, bank, values, kind,
                                         min(deadline, monotonic() + 0.4 * max(0.0, deadline - monotonic()) + 0.02), level)
        if small is None:
            continue
        whole = len(cases) == len(values)
        cuts, at = [], 0
        for r in cases:
            cuts.append((at, at + len(values[r])))
            at += len(values[r])
        some = values if whole else tuple(values[r] for r in cases)
        wanted = None if whole else tuple(bank.target[r] for r in cases)
        for body_kind in list(small.levels):
            for p, flat, body in small.entries(body_kind, 1500):
                if past(deadline):
                    break
                if body[0] == "const" or body == ("var", names[0]) and body_kind != "bool":
                    continue
                rows = [flat[a:b] for a, b in cuts]
                fn = ("fn", names, body)
                for made_kind, extra, result, made in gathered(rows, some, expr, kind, body_kind, fn):
                    if whole:
                        bank.add(made_kind, price + p + extra, result, made)
                    elif made_kind == goal.kind and result == wanted:
                        yield Solution(made, price + p + extra)
                if len(bank.hits) > start + 4:
                    break
        if not past(deadline):
            done[expr] = level                      # looked through to this depth, not merely begun
        yield from (Solution(e, p) for p, e in bank.hits[start:])
        start = len(bank.hits)
    bank.grow(deadline, max(bank.level + 1, 14))
    yield from (Solution(e, p) for p, e in bank.hits[start:])


def gathered(rows, values, expr, kind, body_kind, fn):
    """Results that follow from one function applied to every item: (kind, price, values, expression)."""
    if body_kind == "bool":
        yield "int", 5, tuple(r.count(True) for r in rows), ("count_if", fn, expr)
        yield "bool", 5, tuple(all(r) for r in rows), ("every", fn, expr)
        yield "bool", 5, tuple(any(r) for r in rows), ("any", fn, expr)
        yield "bool", 9, tuple(not any(r) for r in rows), ("no", ("any", fn, expr))
        kept = [[x for x, keep in zip(xs, r) if keep] for xs, r in zip(values, rows)]
        yield kind, 4, tuple("".join(k) if kind == "str" else tuple(k) for k in kept), ("keep", fn, expr)
        if all(kept):
            yield item_kind(kind), 4, tuple(k[0] for k in kept), ("pick", fn, expr)
            yield "int", 6, tuple(r.index(True) for r in rows), ("spot", fn, expr)
        return
    yield ("list", body_kind), 4, tuple(rows), ("map", fn, expr)
    if body_kind in ("int", "dec"):
        try:
            yield body_kind, 5, tuple(sum(r) if r else 0 for r in rows), ("sum_of", fn, expr)
        except FAULTS:
            pass
    if body_kind in ("int", "dec", "str") and all(rows):
        best = [max(range(len(r)), key=lambda i: (r[i], -i)) for r in rows]
        yield item_kind(kind), 5, tuple(xs[i] for xs, i in zip(values, best)), ("most", fn, expr)
        best = [min(range(len(r)), key=lambda i: (r[i], i)) for r in rows]
        yield item_kind(kind), 5, tuple(xs[i] for xs, i in zip(values, best)), ("least", fn, expr)


# ---------------------------------------------------------------- results made of items

def ranges(solver, node, bank, deadline):
    """Counting lists 0..k-1 whose length matches the wanted result."""
    lengths = tuple(len(y) for y in bank.target)
    for p, values, expr in bank.entries("int", 400, 16):
        if values[:bank.m] == lengths and all(0 <= v <= 400 for v in values):
            yield p + 6, tuple(tuple(range(v)) for v in values), ("upto", expr), ("list", "int")


@tactic("each", in_a_row, "work out every item of the result separately")
def each(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 11)
    out_item = item_kind(goal.kind)
    known, level = node.memory.get("each", ((), 0))
    if not known or bank.level > level + 2:                 # more has been built since, so there may be better lists to walk through
        found = [c for c in pieces(solver, node, bank, deadline) if all(len(x) == len(y) for x, y in zip(c[1], bank.target))]
        found += list(ranges(solver, node, bank, deadline))
        if not found and not past(deadline):
            length = goal.part(goal.columns, [len(y) for y in goal.out], "int")
            for s in solver.solve(length, 0.4 * (deadline - monotonic())):
                values = [attempt(s.expr, goal.env(r), solver.library) for r in bank.rows]
                if all(ok and 0 <= v <= 1000 for ok, v in values):
                    found.append((int(s.bits) + 6, tuple(tuple(range(v)) for _, v in values), ("upto", s.expr), ("list", "int")))
        likely = lambda t: t[0] - 3 * _resemblance(t[1], bank.target)
        new = sorted((c for c in found if c[2] not in {k[2] for k in known}), key=likely)
        known = sorted([*known, *new[:3 if known else 7]], key=likely)
        node.memory["each"] = known, 0 if past(deadline) else bank.level        # a list that was cut short is completed next time
    name, index = fresh(goal, "x", "i")
    subs = []
    for price, values, expr, kind in known:
        sub = spread(goal, bank, [[(x, i) for i, x in enumerate(xs)] for xs in values], (name, index), (item_kind(kind), "int"),
                     [tuple(y) for y in bank.target], out_item)
        if sub is not None:
            subs.append((price, expr, sub))
    for (price, expr, sub), seconds in shares(solver, subs, deadline):
        for s in solver.solve(sub, seconds):
            made = ("map", ("fn", (name, index), s.expr), expr)
            if goal.kind == "str":
                made = ("glue", made, ("const", ""))
            yield Solution(made, price + 4 + s.bits, s.how)


def _resemblance(values, target):
    same = total = 0
    for xs, ys in zip(values, target):
        for x, y in zip(xs, ys):
            total += 1
            same += type(x) is type(y) and x == y
    return same / total if total else 0


@tactic("select", lambda g: is_seq(g.kind) and (in_a_row(g) or not parts_of(g)), "keep some of the items")
def select(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 10)
    name, index = fresh(goal, "x", "i")
    subs = []
    for price, values, expr, kind in pieces(solver, node, bank, deadline, {goal.kind}):
        if len(subs) >= 5:
            break
        labels = []
        for xs, ys in zip(values, bank.target):
            marks = []
            have, want = Counter(xs), Counter(ys)
            for x in xs:
                if want[x] == 0:
                    marks.append(False)
                elif want[x] == have[x]:
                    marks.append(True)
                else:
                    marks.append(None)
            it = iter(xs)
            if not all(any(x == y for x in it) for y in ys):
                break
            labels.append(tuple(marks))
        if len(labels) < bank.m or not any(False in marks for marks in labels):
            continue
        sub = spread(goal, bank, [[(x, i) for i, x in enumerate(xs)] for xs in values], (name, index), (item_kind(kind), "int"), labels, "bool")
        if sub is not None:
            subs.append((price, expr, sub))
    for (price, expr, sub), seconds in shares(solver, subs, deadline):
        for s in solver.solve(sub, seconds):
            yield Solution(("keep", ("fn", (name, index), s.expr), expr), price + 4 + s.bits, s.how)


@tactic("arrange", in_a_row, "put items in order of some property")
def arrange(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 10)
    level = 9 + 2 * min(9, node.rounds.get("arrange", 0))
    for price, values, expr, kind in pieces(solver, node, bank, deadline, {goal.kind})[:12]:
        if not all(len(x) == len(y) and Counter(x) == Counter(y) for x, y in zip(values, bank.target)):
            continue
        small, names, cases = inner_bank(solver, goal, bank, values, kind, monotonic() + 0.6 * max(0.0, deadline - monotonic()), level)
        if small is None:
            continue
        pairs, start = [], 0                                # items that follow each other in the result, as places among all items
        for r in cases:
            if r < bank.m:
                left, order = list(range(len(values[r]))), []
                for y in bank.target[r]:
                    order.append(left.pop(next(k for k, i in enumerate(left) if values[r][i] == y)))
                pairs += [(start + a, start + b) for a, b in zip(order, order[1:])]
            start += len(values[r])
        first = []                                          # what puts none in the wrong order, but leaves some open
        for body_kind in ("int", "dec", "str", "bool"):
            for p, flat, body in small.entries(body_kind, 4000):
                if body[0] == "const":
                    continue
                for down in (False, True):
                    open_ = _in_order(flat, pairs, down)
                    if open_ is None:
                        continue
                    if all(a > b if down else a < b for a, b in open_):          # equals stay as they came
                        made = ("order", ("fn", names, body), expr)
                        yield Solution(("reverse", made) if down else made, price + p + (9 if down else 5))
                    elif len(open_) < len(pairs) and len(first) < 40 and (not down or body_kind in ("int", "dec")):
                        first.append((p, body, down, open_))
                if past(deadline):
                    return
        turned = lambda body, down: ("sub", ("const", 0), body) if down else body
        for p, body, down, open_ in first:                  # among equals something else decides
            for body_kind in ("int", "dec", "str", "bool"):
                for q, flat, then in small.entries(body_kind, 400):
                    for back in (False, True) if body_kind in ("int", "dec") else (False,):
                        if then[0] != "const" and (rest := _in_order(flat, open_, back)) is not None and all(a < b for a, b in rest):
                            yield Solution(("order", ("fn", names, ("pair", turned(body, down), turned(then, back))), expr), price + p + q + 11 + 7 * (down + back))
            if past(deadline):
                return


def _in_order(keys, pairs, down):
    """The pairs that these keys leave open. None if they put any pair the wrong way round."""
    open_ = []
    for a, b in pairs:
        if keys[a] == keys[b]:
            open_.append((a, b))
        elif (keys[a] < keys[b]) == down:
            return None
    return open_


@tactic("choose_item", lambda g: any(is_seq(k) for k in g.kinds.values()), "the result is one of the items, or part of one")
def choose_item(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 9)
    name, index = fresh(goal, "x", "i")
    subs = []
    for price, values, expr, kind in pieces(solver, node, bank, deadline):
        if len(subs) >= 6:
            break
        inner = item_kind(kind)
        views = [(lambda x: x, lambda e: e, inner, 0)]
        if isinstance(inner, tuple) and inner[0] == "tup" and len(inner) in (3, 4):
            views += [(lambda x, j=j: x[j], lambda e, n=n: (n, e), inner[j + 1], 4) for j, n in enumerate(("one", "two", "three")[:len(inner) - 1])]
        elif is_list(inner) or inner == "str" and kind != "str":
            part = item_kind(inner)
            views += [(lambda x: x[0], lambda e: ("first", e), part, 4), (lambda x: x[-1], lambda e: ("last", e), part, 5)]
        for see, wrap, out_kind, extra in views:
            if out_kind != goal.kind:
                continue
            labels = []
            for xs, y in zip(values, bank.target):
                shown = [see(x) if len(x) or not isinstance(x, (str, tuple)) else None for x in xs] if extra else list(xs)
                hits = [i for i, x in enumerate(shown) if type(x) is type(y) and x == y]
                if not hits:
                    break
                labels.append(tuple(True if i == hits[0] else False if i < hits[0] or len(hits) == 1 else None for i in range(len(xs))))
            if len(labels) < bank.m or not any(False in marks for marks in labels):
                continue
            sub = spread(goal, bank, [[(x, i) for i, x in enumerate(xs)] for xs in values], (name, index), (inner, "int"), labels, "bool")
            if sub is not None:
                subs.append((price + extra, expr, wrap, sub))
    for (price, expr, wrap, sub), seconds in shares(solver, subs, deadline):
        for s in solver.solve(sub, seconds):
            yield Solution(wrap(("pick", ("fn", (name, index), s.expr), expr)), price + 4 + s.bits, s.how)


@tactic("look_up", lambda g: any(is_list(k) and not isinstance(k[1], str) or k == ("list", "str") for k in g.kinds.values()),
        "find the item of which something is known, and say something else about it")
def look_up(solver, node, deadline):
    """Two lists are joined: what can be said about an item by itself, and what is already known. No condition has to be guessed.

    What is said of the right item has to be what is known in every case, and must not be so for any item before it. Or
    it is the most or the least of all, or it contains, exceeds or stays below what is known.
    """
    goal, turn = node.goal, min(6, node.rounds.get("look_up", 0))
    bank = solver.bank(node, deadline, 7 + turn)
    name, index = names = fresh(goal, "x", "i")
    number = ("int", "dec")
    for price, values, expr, kind in pieces(solver, node, bank, deadline)[:6]:
        inner = item_kind(kind)
        if kind == "str" or not (is_seq(inner) or isinstance(inner, tuple)):
            continue
        cases, room = [], 400                               # the smallest cases stand in for the rest; what is found is checked on all
        for r in sorted(range(bank.m), key=lambda r: len(values[r])):
            if room > 0 or len(cases) < 4:
                cases.append(r)
                room -= len(values[r])
        if room < -1200 or not all(values[r] for r in cases):
            continue
        spans, items = [], []
        for r in cases:
            spans.append(range(len(items), len(items) + len(values[r])))
            items += values[r]
        about = solver.explore(Goal((name,), {name: inner}, {name: items}, (), None, goal.consts, view=(list(range(len(items))), [])), goal, 20000)
        about.grow(deadline, 11 + turn)
        gives = []                                          # ways to get the result from an item, and the items that give it
        for p, said, body in about.entries(goal.kind, 2000):
            right = [{j for j in span if type(said[j]) is type(bank.target[r]) and said[j] == bank.target[r]} for r, span in zip(cases, spans)]
            if all(right) and repr(body).count(repr(("var", name))) == 1:
                gives.append((p, body, right))
        first = lambda right, true: all(next((j for j in span if true(j, r)), -1) in fine for r, span, fine in zip(cases, spans, right))
        some = lambda right, true: [(j := next((j for j in span if true(j, r)), None)) is not None and (j in fine or -1) for r, span, fine in zip(cases, spans, right)]
        for own, result, right in gives[:4]:
            made = lambda found, paid: Solution(substitute(result, {name: found}), price + own + paid)
            for of in list(about.levels):
                told = [e for e in about.entries(of, 600) if e[2][0] != "const"]
                known = {}
                for p, held, q in bank.entries(of, 3000):
                    known.setdefault(held[cases[0]], []).append((p, held, q))
                for paid, held, q in bank.entries(of, 40)[:40]:       # it may stand in one of several places of the item
                    places = [(p, body, got) for p, said, body in told if p < 8 and -1 not in (got := some(right, lambda j, r: said[j] == held[r])) and any(got)]
                    if len(places) > 1 and all(map(any, zip(*(got for *_, got in places)))):
                        yield made(("pick", ("fn", names, reduce(lambda a, b: ("some", a, b), [("same", q, body) for _, body, _ in places])), expr), sum(p + paid + 8 for p, *_ in places))
                for p, said, body in told:
                    for paid, held, q in {id(k): k for j in right[0] for k in known.get(said[j], ())}.values():
                        if first(right, lambda j, r: said[j] == held[r]):
                            yield made(("pick", ("fn", names, ("same", q, body)), expr), p + paid + 8)
                    if of in number:
                        for best, op in ((max, "most"), (min, "least")):
                            if all(said.index(best(said[span.start:span.stop]), span.start) in fine for span, fine in zip(spans, right)):
                                yield made((op, ("fn", names, body), expr), p + 7)
                        for paid, held, q in bank.entries(of, 60)[:60] if p < 10 else ():
                            for true, test in ((lambda j, r: said[j] < held[r], ("less", body, q)), (lambda j, r: said[j] > held[r], ("less", q, body))):
                                if first(right, true):
                                    yield made(("pick", ("fn", names, test), expr), p + paid + 9)
                    elif is_seq(of) and p < 10:
                        for paid, held, q in bank.entries(item_kind(of) if of != "str" else "str", 60):
                            if first(right, lambda j, r: held[r] in said[j]):
                                yield made(("pick", ("fn", names, ("holds", body, q)), expr), p + paid + 9)
                    if past(deadline):
                        return


# ---------------------------------------------------------------- results found by trying numbers

@tactic("seek_number", lambda g: g.kind == "int" and len(set(g.out)) > 1 and all(0 <= y <= 200000 for y in g.out),
        "the first or last whole number with some property")
def seek_number(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 9)
    (name,) = fresh(goal, "n")
    plans = []
    low = min(bank.target)
    for start in (1, 2, 0):
        if low >= start:
            plans.append((9, ("const", start), (start,) * len(bank.rows), True))
    for p, values, expr in bank.entries("int", 60, 9):
        head = values[:bank.m]
        if expr[0] != "const" and all(0 <= y <= x <= 200000 for x, y in zip(head, bank.target)):
            plans.append((p + 7, expr, values, False))
        elif expr[0] != "const" and all(0 <= x <= y for x, y in zip(head, bank.target)) and any(head):
            plans.append((p + 6, expr, values, True))
    memory = node.memory.setdefault("seek", {})
    for (price, start, starts, up), seconds in shares(solver, plans[:7], deadline, 0.05, lambda item: None):
        wrong = memory.setdefault((start, up), {})
        end = monotonic() + seconds
        for _ in range(6):
            left = end - monotonic()
            if left <= 0:
                break
            groups, labels = [], []
            for r in range(bank.m):
                y, s = bank.target[r], starts[r]
                tries = _trials(y, s, up, [v for v in _numbers(goal, bank.rows[r])]) | wrong.get(r, set())
                items = [y, *sorted(tries - {y})]
                groups.append([(n,) for n in items])
                labels.append(tuple(n == y for n in items))
            sub = spread(goal, bank, groups, (name,), ("int",), labels, "bool", 420)
            if sub is None:
                break
            solutions = solver.solve(sub, left)
            if not solutions:
                break
            s = min(solutions, key=lambda t: t.bits)
            body = ("fn", (name,), s.expr)
            made = ("seek" if up else "seek_down", body, start)
            bad = False
            for r in range(bank.m):
                ok, value = attempt(made, goal.env(bank.rows[r]), solver.library, 300000)
                if not ok or value != bank.target[r]:
                    bad = True
                    if ok:
                        wrong.setdefault(r, set()).add(value)
            if not bad:
                yield Solution(made, price + s.bits, s.how)
                break
            if not wrong:
                break


def _numbers(goal, row):
    for n in goal.names:
        v = goal.columns[n][row]
        if type(v) is int:
            yield v
        elif isinstance(v, tuple) and len(v) < 12:
            yield from (x for x in v if type(x) is int)


def _trials(y, start, up, given):
    """Numbers the search would have to reject on its way to y."""
    low, high = (start, y) if up else (y + 1, start + 1)
    if high - low <= 40:
        return set(range(low, high))
    out = set(range(low, low + 8)) | set(range(high - 8, high))
    for g in given:
        if g:
            out |= {k * abs(g) for k in range(1, 9)} | {abs(g) // k for k in range(1, 9)} | {y - g, y + g}
    out |= {low + (high - low) * k // 13 for k in range(13)}
    out |= {y * k // d for d in (2, 3, 4, 5, 6) for k in range(1, d)}
    return {n for n in out if low <= n < high}


# ---------------------------------------------------------------- repetition

def in_turn(node, name, items, first, deadline):
    """The likeliest starting point first and most often, the others in between, each looked into more deeply every time."""
    visits = node.memory.setdefault(name, Counter())
    while items and not past(deadline - 0.01):           # a visit needs time to be one
        _, item = min(enumerate(items), key=lambda t: t[0] + visits[t[1][2]])
        if visits[item[2]] > 12:
            return
        visits[item[2]] += 1
        yield item, first + 2 * min(9, visits[item[2]] - 1)


@tactic("grow_list", lambda g: is_list(g.kind) and in_a_row(g), "each item follows from the items before it")
def grow_list(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 6)
    done, index = fresh(goal, "d", "i")
    item = spread(goal, bank, [Before(ys, len(ys)) for ys in bank.target], (done, index), (goal.kind, "int"), [tuple(ys) for ys in bank.target], goal.kind[1])
    halt = spread(goal, bank, [Before(ys, len(ys) + 1) for ys in bank.target], (done, index), (goal.kind, "int"),
                  [tuple(j == len(ys) for j in range(len(ys) + 1)) for ys in bank.target], "bool")
    if item is None or halt is None:
        return
    for _, seconds in shares(solver, [(halt,)], deadline):
        first = solver.solve(halt, 0.5 * seconds)
        if not first:
            continue
        second = solver.solve(item, deadline - monotonic())
        for a in second:
            for b in first:
                yield Solution(("grow", ("fn", (done, index), a.expr), ("fn", (done, index), b.expr)), 8 + a.bits + b.bits, (*a.how, *b.how))


@tactic("peel_off", in_a_row, "take a piece, shrink the problem, repeat")
def peel_off(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 5)
    (state,) = fresh(goal, "s")
    starts = [(p, v, e, k) for k in list(bank.levels) if is_seq(k) or k == "int" for p, v, e in bank.entries(k, 12, 5) if e[0] != "const"]
    for (price, values, expr, kind), level in in_turn(node, "peeled", sorted(starts, key=lambda t: t[0])[:6], 12, deadline):
        columns = {state: values}
        inner = goal.part(columns, (), None, (state,), (kind,), (list(range(len(values))), []))
        small = solver.explore(inner, goal, 30000)
        small.grow(monotonic() + 0.5 * max(0.0, deadline - monotonic()), level)
        heads = [(p, v, e) for p, v, e in small.entries(goal.kind, 3000)
                 if all(len(h) and len(h) <= len(y) and y[:len(h)] == h for h, y in zip(v, bank.target)) and any(len(h) < len(y) for h, y in zip(v, bank.target))]
        rests = [(p, v, e) for p, v, e in small.entries(kind, 3000)
                 if all(_smaller(a, b) for a, b in zip(v, values))]
        if kind == "int":
            if goal.kind[1:] == ("int",) and not heads:       # the first item may itself take a search to find
                first = goal.part({state: values}, [y[0] for y in bank.target], "int", (state,), (kind,)) if all(bank.target) else None
                found = solver.solve(first, 0.5 * max(0.0, deadline - monotonic())) if first else ()
                heads = [(s.bits + 3, None, ("alone", s.expr)) for s in found]
            shrink = [(p + 6, None, (name, ("var", state), h[1])) for p, _, h in heads[:6] if h[0] == "alone" for name in ("quot", "sub")]
            rests = shrink + rests
            rests += [(p + 12, None, ("choose", ("same", r, ("const", 1)), ("const", 0), r)) for p, _, r in shrink[:6:2]]      # one is what is left when dividing
        pairs = sorted(((ph + pr, h, r) for ph, _, h in heads[:40] for pr, _, r in rests[:400]), key=lambda t: t[0])
        for p, h, r in pairs:
            if past(deadline):
                return
            fh, fr = ("fn", (state,), h), ("fn", (state,), r)
            if all(_peels(h, r, state, values[j], bank.target[j], solver.library) for j in range(min(bank.m, 3))):
                yield Solution(("peel", fh, fr, expr), price + 8 + p)


def _smaller(a, b):
    if isinstance(a, int):
        return abs(a) < abs(b) or b == 0
    return _bulk(a) < _bulk(b) or not b


def _bulk(v):
    if isinstance(v, tuple):
        return sum(map(_bulk, v)) if v and isinstance(v[0], tuple) else len(v)
    return len(v) if isinstance(v, str) else 1


def _peels(head, rest, state, value, wanted, library):
    """Follow the pieces only as long as they agree with the wanted result."""
    at = 0
    for _ in range(len(wanted) + 2):
        if value in ((), "", 0):
            return at == len(wanted)
        ok, piece = attempt(head, {state: value}, library, 20000)
        if not ok or not len(piece) or wanted[at:at + len(piece)] != piece:
            return False
        at += len(piece)
        ok, after = attempt(rest, {state: value}, library, 20000)
        if not ok or after == value:
            return False
        value = after
    return False


@tactic("accumulate", lambda g: any(is_seq(k) for k in g.kinds.values()), "carry a running result through the items")
def accumulate(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 7)
    held, name = fresh(goal, "a", "x")
    blanks = {"int": (0, 1), "dec": (Decimal(0),), "str": ("",), "bool": (True, False)}
    starts = [("const", c) for c in blanks.get(goal.kind, ((),) if is_list(goal.kind) else ())]
    for (price, values, expr, kind), level in in_turn(node, "carried", pieces(solver, node, bank, deadline)[:4], 11, deadline):
        inner = item_kind(kind)
        items = [x for xs in values for x in xs]
        if not items:
            continue
        # A spread of plausible running values lets distinct functions be told apart.
        running = [c for _, c in starts] + [y for y in bank.target] + ([x for x in items if type(x) is type(bank.target[0])] if inner == goal.kind else [])
        rows = [(running[(7 * j) % len(running)], items[(5 * j) % len(items)], j) for j in range(max(12, min(28, len(items))))]
        extra = [n for n in goal.names if goal.kinds[n] in ("int", "dec", "str", "bool")][:3]
        columns = {held: [a for a, _, _ in rows], name: [x for _, x, _ in rows]}
        for n in extra:
            columns[n] = [goal.columns[n][bank.rows[j % len(bank.rows)]] for _, _, j in rows]
        probe = goal.part(columns, (), None, (held, name), (goal.kind, inner), (list(range(len(rows))), []))
        small = solver.explore(probe, goal, 12000)
        small.grow(monotonic() + 0.4 * max(0.0, deadline - monotonic()), level)
        for p, _, body in small.entries(goal.kind, 6000):
            if past(deadline):
                return
            if not {held, name} <= set(_names(body)):
                continue
            for start in starts:
                made = ("fold", ("fn", (held, name), body), start, expr)
                if all(_gives(made, goal.env(bank.rows[r]), bank.target[r], solver.library) for r in range(bank.m)):
                    yield Solution(made, price + 9 + p)


def _names(expr):
    from .language import free
    return free(expr)


def _gives(expr, env, wanted, library, steps=20000):
    ok, value = attempt(expr, env, library, steps)
    return ok and agree(value, wanted)


@tactic("repeat_step", lambda g: g.kind in g.kinds.values(), "apply one change again and again")
def repeat_step(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 9)
    (state,) = fresh(goal, "s")
    tried = node.memory.setdefault("stepped", set())
    for (price, values, expr), level in in_turn(node, "repeated", [t for t in bank.entries(goal.kind, 6, 6) if t[2][0] != "const"], 13, deadline):
        inner = goal.part({state: values}, (), None, (state,), (goal.kind,), (list(range(len(values))), []))
        small = solver.explore(inner, goal, 20000)
        small.grow(monotonic() + 0.5 * max(0.0, deadline - monotonic()), level)
        for p, _, body in small.entries(goal.kind, 3000):
            if past(deadline):
                return
            if (expr, body) in tried or body == ("var", state) or body[0] == "const":
                continue
            until, allowed = min(deadline, monotonic() + 1.0), []           # a change whose results swell must not use up the time of all others
            for r in range(bank.m):
                steps, still = _arrivals(body, state, values[r], bank.target[r], solver.library, until)
                if not steps and not still:
                    break
                allowed.append((steps, still))
            if past(deadline):
                return                              # it may have been cut off, so nothing is known about this change yet
            tried.add((expr, body))
            if len(allowed) == bank.m:
                fn = ("fn", (state,), body)
                if all(still for _, still in allowed) and any(0 not in steps for steps, _ in allowed):
                    yield Solution(("settle", fn, expr), price + 7 + p)
                for q, count in _counts(bank, [s for s, _ in allowed]):
                    yield Solution(("times", fn, expr, count), price + 7 + p + q)


def _arrivals(body, state, value, wanted, library, deadline, limit=48):
    """Step numbers at which the wanted result appears, and whether it is where things settle."""
    steps, trail = set(), {}
    for k in range(limit):
        if past(deadline):
            return set(), False
        if agree(value, wanted):
            steps.add(k)
        try:
            key = trail.get(value)
        except TypeError:
            return steps, False
        if key is not None:
            period = k - key
            steps = {s + j * period for s in steps for j in range(0, 60) if s >= key} | {s for s in steps if s < key}
            return steps, period == 1 and agree(value, wanted)
        trail[value] = k
        ok, after = attempt(body, {state: value}, library, 20000)
        if not ok or isinstance(after, (tuple, str)) and _bulk(after) > 6000:
            return steps, False
        value = after
        if k == 3 and not steps and not _related(value, wanted):
            return set(), False
    return steps, False


def _related(a, b):
    return not isinstance(a, (tuple, str)) or _bulk(a) >= _bulk(b)


def _counts(bank, allowed):
    """Known quantities, or a known quantity divided by a constant, that name an allowed step in every case."""
    for p, values, expr in bank.entries("int", 300, 14):
        if all(v in s for v, s in zip(values, allowed)):
            yield p, expr
            return
    for p, values, expr in bank.entries("int", 12, 8):
        if expr[0] == "const" or not values[0]:
            continue
        for c in sorted({abs(values[0]) // t for t in allowed[0] if t and values[0] % t == 0}):
            if c > 1 and all(v % c == 0 and v // c in s for v, s in zip(values, allowed)):
                yield p + 5 + c.bit_length() * 1.5 + 3, ("quot", expr, ("const", c))
                return


# ---------------------------------------------------------------- results in parts, and by cases

@tactic("join_parts", in_a_row, "one known piece followed or preceded by the rest")
def join_parts(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 11)
    options = []
    for p, values, expr in bank.entries(goal.kind, 3000, 18):
        head = values[:bank.m]
        if not all(len(h) <= len(y) for h, y in zip(head, bank.target)) or sum(map(len, head)) < bank.m:
            continue
        size = sum(map(len, head))
        if all(y[:len(h)] == h for h, y in zip(head, bank.target)):
            options.append((p - 2 * size / bank.m, p, expr, True))
        if all(y[len(y) - len(h):] == h for h, y in zip(head, bank.target)):
            options.append((p - 2 * size / bank.m, p, expr, False))
    options.sort(key=lambda t: t[0])
    subs, words = [], [y if isinstance(y, str) else [repr(x) for x in y] for y in goal.out]
    for front, shared in ((True, len(commonprefix(words))), (False, len(commonprefix([y[::-1] for y in words])))):
        if 0 < shared < max(map(len, goal.out)):                    # what every result begins or ends with is a known piece as well
            piece = ("const", goal.out[0][:shared] if front else goal.out[0][-shared:])
            options.insert(0, (0, bits(piece), piece, front))
    for _, p, expr, front in options[:6]:
        lens = []
        for r in range(goal.known):
            ok, v = attempt(expr, goal.env(r), solver.library)
            if not ok:
                break
            lens.append(len(v))
        if len(lens) < goal.known:
            continue
        rest = [y[n:] if front else y[:len(y) - n] for y, n in zip(goal.out, lens)]
        subs.append((p, expr, front, goal.part(goal.columns, rest, goal.kind)))
    for (p, expr, front, sub), seconds in shares(solver, subs, deadline):
        for s in solver.solve(sub, seconds):
            yield Solution(("join", expr, s.expr) if front else ("join", s.expr, expr), p + 6 + s.bits, s.how)


@tactic("restate", lambda g: is_seq(g.kind) and (in_a_row(g) or not parts_of(g)), "find the same result in another form")
def restate(solver, node, deadline):
    goal = node.goal
    options = []
    if goal.kind == "str":
        if all(len(y) == 1 for y in goal.out):
            options.append(("int", [ord(y) for y in goal.out], lambda e: ("char", e), 7))
        elif any(len(y) > 1 for y in goal.out):
            options.append((("list", "str"), [tuple(y) for y in goal.out], lambda e: ("glue", e, ("const", "")), 9))
        if all(y.isdigit() and (y == "0" or y[0] != "0") for y in goal.out):
            options.append(("int", [int(y) for y in goal.out], lambda e: ("written", e), 6))
    if is_seq(goal.kind) and any(y != y[::-1] for y in goal.out) and "restate" not in node.memory:
        options.append((goal.kind, [y[::-1] for y in goal.out], lambda e: ("reverse", e), 4))
    subs = [(price, wrap, goal.part(goal.columns, out, kind)) for kind, out, wrap, price in options]
    for _, _, sub in subs:
        solver.node(sub).memory["restate"] = True
    for (price, wrap, sub), seconds in shares(solver, subs, deadline):
        for s in solver.solve(sub, seconds):
            yield Solution(wrap(s.expr), price + s.bits, s.how)


@tactic("part_by_part", lambda g: g.known >= 4 and (columns_of(g) or parts_of(g)),
        "work out the parts or the columns of the result one after the other, the later ones with the help of the earlier")
def part_by_part(solver, node, deadline):
    goal, rules = node.goal, node.memory.setdefault("parts", {})          # part -> its rule in the quantities of the goal
    count = len(columns_of(goal) or parts_of(goal))
    while len(rules) < count:
        for (part, names, sub), seconds in shares(solver, _parts(node, rules, solver.library), deadline):
            found = solver.solve(sub, seconds)
            if found:
                best = min(found, key=lambda s: s.bits)
                rules[part] = best.within(lambda e: substitute(e, {n: rules[k].expr for n, k in names.items()}))
                break
        else:
            return

    def whole(chosen):
        if columns_of(goal):
            if count == 2:
                return ("beside", chosen[0], chosen[1])
            names, out = fresh(goal, "x", "i"), None
            for part in range(count):
                cell = ("at", chosen[part], ("var", names[1])) if part else ("var", names[0])
                out = cell if not part else ("pair" if part == 1 else "also", out, cell)
            return ("map", ("fn", names, out), chosen[0])
        out, start = (("alone", chosen[0]), 1) if is_list(goal.kind) else (("pair", chosen[0], chosen[1]), 2)
        for part in range(start, count):
            out = ("also", out, chosen[part])
        return out

    exact, price = {k: s.expr for k, s in rules.items()}, sum(s.bits for s in rules.values()) + 8 + 6 * (count - (1 if is_list(goal.kind) else 2))
    yield Solution(whole(exact), price, also=[Solution(whole({**exact, k: o.expr}), price + o.bits - s.bits) for k, s in rules.items() for o in s.also])


def _constants(expr):
    return {expr[1]} if expr[0] == "const" else set().union(*(_constants(e) for e in expr[1:] if isinstance(e, tuple) and e and isinstance(e[0], str) and expr[0] != "var"))


def _parts(node, rules, library):
    """The goals for the parts without a rule: from what the request says and, once some parts are known, from those as well."""
    goal, held, out, kinds = node.goal, node.memory.setdefault("goals of parts", {}), [], columns_of(node.goal) or parts_of(node.goal)
    of = (lambda y, k: tuple(t[k] for t in y)) if columns_of(goal) else (lambda y, k: y[k])
    for solved in ({}, rules) if rules else ({},):
        names = dict(zip(fresh(goal, *(f"part {k + 1} " for k in solved)), solved))
        used = {c for k in solved for c in _constants(solved[k].expr) if type(c) is int and c > 2}
        for part in range(len(kinds)):
            key = part, tuple(solved)
            if part in rules:
                continue
            if key not in held:
                columns = dict(goal.columns)
                for name, k in names.items():       # requests without an answer have these parts too, as far as their rules go
                    rest = [attempt(solved[k].expr, goal.env(r), library) for r in range(goal.known, goal.size)]
                    columns[name] = [of(y, k) for y in goal.out] + [v if ok else of(goal.out[0], k) for ok, v in rest]
                held[key] = goal.part(columns, [of(y, part) for y in goal.out], kinds[part], tuple(names), [kinds[k] for k in names.values()])
                held[key].consts += tuple(("int", c, 5) for c in sorted(used))      # a number that one part needed is soon thought of for the next
            out.append((part, names, held[key]))
    return sorted(out, key=lambda t: -len(t[1]))


@tactic("undo", lambda g: g.kind in ("int", "dec"), "one simple operation away from something reachable")
def undo(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 14)
    table = {}
    for kind in ("int", "dec"):
        for p, values, expr in bank.entries(kind, 20000):
            table.setdefault(tuple(_plain(v) for v in values[:bank.m]), (p, expr, kind))
    target = [_plain(y) for y in bank.target]
    for key, (p, expr, kind) in list(table.items()):
        if past(deadline):
            return
        for name, inverse, flip in (("add", lambda t, a: t - a, False), ("sub", lambda t, a: t + a, True),
                                    ("mul", lambda t, a: t / a if a else None, False), ("div", lambda t, a: t * a, True)):
            if goal.kind == "int" and name == "div":
                continue
            need = tuple(_plain(v) if v is not None else None for v in (inverse(Decimal(t), Decimal(a)) for t, a in zip(target, key)))
            hit = table.get(need)
            if hit:
                a, b = (hit[1], expr) if flip else (expr, hit[1])
                yield Solution((name, a, b), p + hit[0] + 4)


def _plain(v):
    v = Decimal(v)
    return v.normalize() if v else Decimal(0)


@tactic("by_cases", lambda g: g.known >= 4 and len(set(g.out)) > 1, "different rules for different situations")
def by_cases(solver, node, deadline):
    goal, turn = node.goal, node.rounds.get("by_cases", 0)
    bank = solver.bank(node, monotonic() + 0.4 * max(0.0, deadline - monotonic()), min(40, 12 + 2 * turn))
    plans = []
    # Situations named outright by some known quantity.
    for kind in ("str", "bool", "int"):
        for p, values, expr in bank.entries(kind, 60, 9):
            groups = Counter(values[:bank.m])
            if 2 <= len(groups) <= 5 and min(groups.values()) >= 1 and expr[0] != "const" and set(values) <= set(groups):
                plans.append((p + 6 * len(groups), "named", expr, tuple(groups)))
    # Some list is empty in part of the cases, so rules about its items say nothing there.
    bare = {}
    for p, values, expr, kind in pieces(solver, node, bank, deadline)[:60]:
        marks = tuple(not len(v) for v in values)
        if any(marks[:bank.m]) and not all(marks[:bank.m]) and marks not in bare:
            bare[marks] = (p + 9, "named", ("same", ("count", expr), ("const", 0)), (True, False))
    plans += sorted(bare.values(), key=lambda t: t[0])[:3]
    # The usual situation first; what remains can often be met by changing one part of its rule.
    common = usual(goal)
    if common:
        plans.append((12, "usual", None, common))
    # Rules that already work in some situations. Each depth of the bank is looked through once.
    tally, looked = node.memory.setdefault("tally", []), node.memory.setdefault("looked", set())
    if node.memory.get("tally of") is not bank:
        tally.clear(), looked.clear()
        node.memory["tally of"] = bank
    for price in sorted(p for p in bank.levels.get(goal.kind, ()) if p not in looked and p <= bank.level):
        if past(deadline):
            break
        looked.add(price)
        for values, expr in bank.levels[goal.kind][price]:
            hits = tuple(agree(v, y) for v, y in zip(values, bank.target))
            if 0.25 * bank.m <= sum(hits) < bank.m:
                tally.append((price - 24 * sum(hits) / bank.m, hits, expr, price))
    tally.sort(key=lambda t: t[0])
    del tally[400:]
    if tally:
        node.memory["nearly"] = [n for n in node.memory.get("nearly", ()) if n[0] > 0.5][:3] + [(sum(t[1]) / bank.m, t[2]) for t in tally[:8]]
        solver.lead(node, max(share for share, _ in node.memory["nearly"]))
    node.partial = max([node.partial, *(sum(t[1]) / bank.m for t in tally[:1])])
    seen = set()
    for _, hits, expr, p in tally:
        if hits not in seen:
            seen.add(hits)
            plans.append((p + 14, "partly", expr, hits))
        if len(seen) >= 4:
            break
    plans.sort(key=lambda t: t[0])
    for (price, form, expr, extra), seconds in shares(solver, plans[:7], deadline, 0.05, lambda item: None):
        if form == "named":
            yield from _named(solver, node, expr, extra, seconds)
        elif form == "usual":
            for s in solver.solve(_restricted(goal, extra), 0.7 * seconds)[:1]:
                yield s
                if "usual" not in node.memory:              # a rule that explains most cases is the best lead there is
                    node.memory["usual"] = True
                    share = sum(r < goal.known for r in extra) / goal.known
                    node.memory["nearly"] = [(share, s.expr), *node.memory.get("nearly", ())]
                    solver.lead(node, share)
                    return
                yield from _partly(solver, node, s.expr, 0.6 * seconds)
        else:
            yield from _partly(solver, node, expr, seconds)


def usual(goal):
    """The cases that look most alike: each quantity with few values has its commonest one."""
    rows, n = range(goal.size), goal.known
    for name in goal.names:
        if goal.kinds[name] in ("int", "bool", "str"):
            column = goal.columns[name]
            counts = Counter(column[:n])
            top, size = counts.most_common(1)[0]
            if 2 <= len(counts) <= 6 and size >= 0.5 * n:
                rows = [r for r in rows if column[r] == top]
    return rows if max(3, 0.3 * n) <= sum(r < n for r in rows) < n else None


def _restricted(goal, rows):
    """The goal on some of its cases. New cases come along only if they are named, since what is
    undefined for a case from another situation says nothing about this one."""
    known, rest = [r for r in rows if r < goal.known], [r for r in rows if r >= goal.known]
    order = known + rest
    return goal.part({n: [goal.columns[n][r] for r in order] for n in goal.names}, [goal.out[r] for r in known], goal.kind)


def _named(solver, node, expr, values, seconds):
    goal = node.goal
    column = []
    for r in range(goal.size):
        ok, v = attempt(expr, goal.env(r), solver.library)
        column.append(v if ok else None)
    parts, price, how = [], 0.0, ()
    if len({v for v in column}) > 6:
        return
    for value in dict.fromkeys(column[:goal.known]):
        rows = [r for r in range(goal.size) if column[r] == value and type(column[r]) is type(value)]
        sub = _restricted(goal, rows)
        found = solver.solve(sub, seconds / max(2, len(values)))
        if not found:
            return
        best = min(found, key=lambda s: s.bits)
        parts.append((value, best))
        price += best.bits
        how += best.how
    made = parts[-1][1].expr
    if all(p.expr == made for _, p in parts):
        yield Solution(made, parts[0][1].bits, how)
        return
    for value, part in reversed(parts[:-1]):
        test = expr if value is True else ("no", expr) if value is False else ("same", expr, ("const", value))
        made = ("choose", test, part.expr, made)
        price += 10
    yield Solution(made, price, how)


def _partly(solver, node, expr, seconds):
    goal = node.goal
    right = []
    for r in range(goal.known):
        ok, v = attempt(expr, goal.env(r), solver.library)
        right.append(ok and agree(v, goal.out[r]))
    if all(right) or not any(right):
        return
    other = _restricted(goal, [r for r in range(goal.known) if not right[r]])
    rest = solver.solve(other, 0.55 * seconds)
    if not rest:
        return
    best = min(rest, key=lambda s: s.bits)
    # Cases where both rules agree say nothing about which situation applies.
    labels = []
    for r in range(goal.known):
        ok, v = attempt(best.expr, goal.env(r), solver.library)
        both = right[r] and ok and agree(v, goal.out[r])
        labels.append(None if both else right[r])
    rows = [r for r in range(goal.known) if labels[r] is not None]
    if not any(labels[r] for r in rows):
        yield Solution(best.expr, best.bits, best.how)
        return
    order = rows + list(range(goal.known, goal.size))
    when = goal.part({n: [goal.columns[n][r] for r in order] for n in goal.names}, [labels[r] for r in rows], "bool")
    for s in solver.solve(when, 0.45 * seconds):
        made = s.within(lambda e: ("choose", e, expr, best.expr), bits(expr) + best.bits + 6)
        yield Solution(made.expr, made.bits, (*best.how, *s.how), also=[*made.also, *best.within(lambda e: ("choose", s.expr, expr, e), bits(expr) + s.bits + 6).also])


# ---------------------------------------------------------------- knowledge held as entries

@tactic("recall_entry", lambda g: g.known >= 4, "learn what each thing stands for")
def recall_entry(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 9)
    for kind in ("str", "int", "bool", *[k for k in bank.levels if isinstance(k, tuple) and k[0] == "tup"]):
        for p, values, expr in bank.entries(kind, 200, 12):
            if past(deadline):
                return
            if expr[0] == "const":
                continue
            entries, uses, ok = {}, Counter(), True
            for r in range(goal.known):
                fine, key = attempt(expr, goal.env(r), solver.library)
                if not fine or (key in entries and entries[key] != goal.out[r]):
                    ok = False
                    break
                entries[key] = goal.out[r]
                uses[key] += 1
            if not ok or len(set(entries.values())) < 2 or len(entries) > 200:
                continue
            repeats = sum(c - 1 for c in uses.values())
            if repeats < max(2, 0.6 * len(entries)):
                continue
            table = tuple(sorted(entries.items(), key=repr))
            size = p + 6 + sum(weight(a) + weight(b) for a, b in table)
            if size <= goal.evidence() + 14 + 3 * repeats:
                yield Solution(("table", table, expr), size)


@tactic("hidden_values", lambda g: g.kind in ("int", "dec") and g.known >= 3, "each thing carries an unknown amount that adds up")
def hidden_values(solver, node, deadline):
    """Solve for unknown per-item amounts from their totals, exactly."""
    from .latent import amounts
    goal = node.goal
    bank = solver.bank(node, deadline, 9)
    for kind in list(bank.levels):
        if not is_list(kind) or not isinstance(kind[1], (tuple, str)):
            continue
        for p, _, expr in bank.entries(kind, 12, 9):
            if past(deadline):
                return
            for made, size in amounts(goal, expr, kind[1], solver.library):
                yield Solution(made, p + size)


# ---------------------------------------------------------------- completion under learned rules

def tables(kind):
    return is_list(kind) and is_seq(kind[1]) and not isinstance(item_kind(kind[1]), tuple)


@tactic("fill_blanks", lambda g: tables(g.kind) and g.known >= 3, "keep what is given and fill in the rest by rules seen in finished examples")
def fill_blanks(solver, node, deadline):
    goal = node.goal
    bank = solver.bank(node, deadline, 6)
    if node.rounds.get("fill_blanks", 0) > 2:
        node.closed.add("fill_blanks")
        return
    rows = sorted(range(goal.known), key=lambda r: r % 7)[:40]
    for kind in list(bank.levels):
        if not tables(kind):
            continue
        for p, _, expr in bank.entries(kind, 6, 8):
            given = []
            for r in rows:
                ok, v = attempt(expr, goal.env(r), solver.library)
                if not ok:
                    break
                given.append(v)
            if len(given) < len(rows):
                continue
            finished, wrap = [goal.out[r] for r in rows], None
            if kind != goal.kind:
                if item_kind(kind[1]) != "str" or item_kind(goal.kind[1]) != "int":
                    continue
                finished = [tuple(tuple(map(str, row)) for row in f) for f in finished]
                wrap = lambda e: ("map", ("fn", ("q", "j"), ("map", ("fn", ("c", "k"), ("whole", ("var", "c"))), ("var", "q"))), e)
            asked = [v for ok, v in (attempt(expr, goal.env(r), solver.library) for r in range(goal.known, goal.size)) if ok]
            payload = constrain.learn(given, finished, asked)
            if payload is None:
                continue
            made = ("complete", payload, expr)
            yield Solution(wrap(made) if wrap else made, constrain.run.bits(payload) + p + (12 if wrap else 0))


# ---------------------------------------------------------------- requests that carry their own examples

@tactic("own_examples", lambda g: any(is_list(k) and isinstance(k[1], tuple) and k[1][0] == "tup" and len(k[1]) == 3 and k[1][2] == g.kind
                                      for k in g.kinds.values()) or any(k == ("list", g.kind) for k in g.kinds.values()),
        "learn the rule from the examples inside the request itself")
def own_examples(solver, node, deadline):
    if solver.depth > 1:
        node.closed.add("own_examples")
        return
    yield from pairings(node.goal)          # proposed anew each time, because judging them may take more than one turn


def pairings(goal):
    plans = []
    for n in goal.names:
        k = goal.kinds[n]
        if is_list(k) and isinstance(k[1], tuple) and k[1][0] == "tup" and len(k[1]) == 3 and k[1][2] == goal.kind:
            plans += [(("var", n), ("var", m)) for m in goal.names if goal.kinds[m] == k[1][1]]
        if k == ("list", goal.kind):
            plans.append((("steps", ("var", n)), ("var", n)))
    for pairs, query in plans[:3]:
        yield Solution(("like_these", (), pairs, query), 24)


@tactic("follow_steps", lambda g: g.known >= 5 and len(g.names) > 1 and any(k == "str" or isinstance(k, tuple) and k[0] == "list" and (k[1] == "str" or isinstance(k[1], tuple) and k[1][0] == "tup")
                                                                              for k in g.kinds.values()), "learn what each kind of step does, then carry the steps out in order")
def follow_steps(solver, node, deadline):
    yield from steps.study(solver, node, deadline)


from . import inherited, precedent, scales, tallies  # noqa: E402,F401  (the learning mechanisms EIC already had, and rules that worked elsewhere)
