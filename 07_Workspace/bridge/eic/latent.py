"""Unknown amounts carried by things, recovered exactly from the totals they add up to.

Each case lists things and gives a total. If every thing contributes a fixed unknown amount, the
cases are linear equations. They are solved with exact fractions, and anything the cases do not
determine is reported as missing knowledge rather than guessed.
"""
from decimal import Decimal
from fractions import Fraction

from .language import attempt
from .values import weight


def reduce_rows(rows, width):
    """Exact row reduction. Returns pivots {column: row}, or None when the equations contradict."""
    pivots = {}
    for row in rows:
        row = list(row)
        for c, p in pivots.items():
            if row[c]:
                f = row[c]
                row = [a - f * b for a, b in zip(row, p)]
        lead = next((c for c in range(width) if row[c]), None)
        if lead is None:
            if row[width]:
                return None
            continue
        f = row[lead]
        row = [a / f for a in row]
        for c, p in pivots.items():
            if p[lead]:
                f = p[lead]
                pivots[c] = [a - f * b for a, b in zip(p, row)]
        pivots[lead] = row
    return pivots


def views(kind):
    """How an item may name a thing and how many of it there are."""
    if kind == "str":
        yield (lambda x: (x, 1)), (lambda table: ("table", table, ("var", "x"))), 0
    elif isinstance(kind, tuple) and kind[0] == "tup" and len(kind) == 3:
        if kind[1] in ("int", "dec") and kind[2] == "str":
            yield (lambda x: (x[1], x[0])), (lambda table: ("mul", ("one", ("var", "x")), ("table", table, ("two", ("var", "x"))))), 12
        if kind[2] in ("int", "dec") and kind[1] == "str":
            yield (lambda x: (x[0], x[1])), (lambda table: ("mul", ("two", ("var", "x")), ("table", table, ("one", ("var", "x"))))), 12


def amounts(goal, expr, kind, library=None):
    """Programs of the form 'add up what each item stands for'."""
    known, asked = [], []
    for r in range(goal.size):
        ok, items = attempt(expr, goal.env(r), library)
        if not ok:
            return
        (known if r < goal.known else asked).append(items)
    for see, write, price in views(kind):
        things = {}
        for items in known:
            for x in items:
                things.setdefault(see(x)[0], len(things))
        if not 1 < len(things) <= 150:
            continue
        width = len(things)
        rows = []
        for items, total in zip(known, goal.out):
            row = [Fraction(0)] * width + [Fraction(total)]
            for x in items:
                thing, count = see(x)
                row[things[thing]] += Fraction(count)
            rows.append(row)
        pivots = reduce_rows(rows, width)
        if pivots is None or len(pivots) >= len(rows) and len(rows) < width + 1 and len(pivots) == len(rows):
            continue
        settled = {}
        for name, c in things.items():
            row = pivots.get(c)
            if row and not any(row[d] for d in range(width) if d != c):
                settled[name] = row[width]
        if len(settled) < 2:
            continue
        entries, whole = [], True
        for name, v in settled.items():
            if v.denominator == 1:
                entries.append((name, int(v)))
            else:
                whole = False
                entries.append((name, Decimal(v.numerator) / Decimal(v.denominator)))
        if not whole and goal.kind == "int":
            continue
        # Equations beyond what was needed to fix the amounts are the evidence for the rule.
        spare = len(rows) - len(pivots)
        if spare < 1 and not all(abs(v) < 100 for _, v in entries):
            continue
        table = tuple(sorted(entries, key=repr))
        size = 11 + price + sum(weight(a) * 0.35 + weight(b) for a, b in table)
        yield ("sum_of", ("fn", ("x", "i"), write(table)), expr), size


def unsettled(goal, expr, kind, library=None):
    """Things in the unanswered cases whose amounts the known cases do not determine."""
    out, solved = set(), {}
    for made, _ in amounts(goal, expr, kind, library):
        for name, value in _table(made):
            solved[name] = value
    if not solved:
        return []                               # nothing here adds up, so there is no rule that lacks a fact
    for r in range(goal.known, goal.size):
        ok, items = attempt(expr, goal.env(r), library)
        if ok:
            for see, _, _ in views(kind):
                out |= {see(x)[0] for x in items} - set(solved)
    return sorted(out, key=repr)


def _table(expr):
    if expr[0] == "table":
        return expr[1]
    for a in expr[1:]:
        if isinstance(a, tuple) and a and isinstance(a[0], str):
            found = _table(a) if a[0] not in ("var", "const") else None
            if found:
                return found
    return ()
