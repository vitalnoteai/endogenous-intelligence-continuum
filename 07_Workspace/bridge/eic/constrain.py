"""Filling in what is missing under rules learned from finished examples.

When an answer keeps everything given and fills the blanks, the rules it obeys can be read off the
finished examples: which groups of places never repeat a symbol, or hold a fixed number of one.
Groups come from generic relations between places (same row, column, block, diagonal, neighbours).
A rule is kept only if it held every time and would be unlikely by accident. The blanks are then
filled by exact search, and a second separately written method must agree.
"""
import random
from collections import Counter
from math import log2
from time import monotonic

LIMIT = 4.0             # seconds for one completion


def places(grid):
    return [(r, c) for r, row in enumerate(grid) for c in range(len(row))]


def relations(height, width):
    """Named groupings of places in a table of this size."""
    spots = [(r, c) for r in range(height) for c in range(width)]
    keys = {"row": lambda r, c: r, "column": lambda r, c: c, "falling diagonal": lambda r, c: r - c, "rising diagonal": lambda r, c: r + c,
            "everything": lambda r, c: 0}
    for h in range(2, height):
        for w in range(2, width):
            if height % h == 0 and width % w == 0 and h * w in (height, width):
                keys[f"block {h} by {w}"] = lambda r, c, h=h, w=w: (r // h, c // w)
    if height == width:
        keys["main diagonal"] = lambda r, c: 0 if r == c else None
        keys["other diagonal"] = lambda r, c: 0 if r + c == height - 1 else None
    out = {}
    for name, key in keys.items():
        groups = {}
        for r, c in spots:
            k = key(r, c)
            if k is not None:
                groups.setdefault(k, []).append((r, c))
        out[name] = [tuple(g) for g in groups.values() if len(g) > 1]
    out["side by side"] = [((r, c), (r, c + 1)) for r in range(height) for c in range(width - 1)]
    out["one above another"] = [((r, c), (r + 1, c)) for r in range(height - 1) for c in range(width)]
    out["corner to corner"] = [((r, c), (r + 1, c + d)) for r in range(height - 1) for c in range(width) for d in (-1, 1) if 0 <= c + d < width]
    return out


def shape(grid):
    widths = {len(row) for row in grid}
    return (len(grid), widths.pop()) if len(widths) == 1 else None


def blank_of(given, finished):
    """The symbol that marks a missing entry, if the finished tables otherwise keep what was given."""
    changed = Counter()
    for g, f in zip(given, finished):
        if shape(g) is None or shape(g) != shape(f):
            return None
        for a, b in zip(g, f):
            for x, y in zip(a, b):
                if x != y:
                    changed[x] += 1
    if len(changed) != 1:
        return None
    return next(iter(changed))


def learn(given, finished, seed=3):
    """Rules obeyed by every finished table: (blank, symbols, rules), or None."""
    blank = blank_of(given, finished)
    if blank is None:
        return None
    symbols = sorted({x for f in finished for row in f for x in row}, key=repr)
    if not 2 <= len(symbols) <= 40:
        return None
    rng, rules = random.Random(seed), []
    names = set.intersection(*(set(relations(*shape(f))) for f in finished))
    for name in sorted(names):
        held = [[f[r][c] for r, c in g] for f in finished for g in relations(*shape(f))[name]]
        chance = []
        for f in finished:
            pool = [x for row in f for x in row]
            rng.shuffle(pool)
            width = len(f[0])
            chance += [[pool[r * width + c] for r, c in g] for g in relations(*shape(f))[name]]
        if len(held) < 6:
            continue
        for rule, test in candidates(held, symbols):
            if all(map(test, held)):
                luck = sum(map(test, chance)) / len(chance)
                if len(held) * -log2(max(luck, 1e-3)) > 14:
                    rules.append((name, *rule))
    return (blank, tuple(symbols), tuple(simplify(rules))) if rules else None


def candidates(held, symbols):
    yield ("differ",), lambda g: len(set(g)) == len(g)
    for s in symbols:
        counts = {g.count(s) for g in held}
        if len(counts) == 1:
            n = counts.pop()
            yield ("exactly", s, n), lambda g, s=s, n=n: g.count(s) == n
        elif max(counts) < max(map(len, held)):
            n = max(counts)
            yield ("at most", s, n), lambda g, s=s, n=n: g.count(s) <= n


def simplify(rules):
    differ = {r[0] for r in rules if r[1] == "differ"}
    return [r for r in rules if r[1] == "differ" or r[0] not in differ or r[1] == "exactly" and r[3] != 1]


def groups_for(payload, grid):
    size = shape(grid)
    if size is None:
        raise ValueError("uneven table")
    known = relations(*size)
    return [(known[name], rule) for name, *rule in payload[2] if name in known]


def allowed(rule, inside, open_, symbol):
    """Could this symbol still be placed in a group holding `inside` with `open_` further blanks?"""
    kind = rule[0]
    if kind == "differ":
        return symbol not in inside
    n = inside.count(rule[1]) + (symbol == rule[1])
    return n <= rule[2] and (kind == "at most" or n + open_ >= rule[2])


def complete(payload, grid, seconds=LIMIT, want=1):
    """Fill the blanks. Depth-first search on the most constrained place."""
    blank, symbols, _ = payload
    table = [list(row) for row in grid]
    around = {}
    for groups, rule in groups_for(payload, grid):
        for g in groups:
            for p in g:
                around.setdefault(p, []).append((g, rule))
    empty = [p for p in places(grid) if grid[p[0]][p[1]] == blank]
    end, found = monotonic() + seconds, []
    unset = object()
    for r, c in empty:
        table[r][c] = unset

    def options(p):
        out = []
        for s in symbols:
            for g, rule in around.get(p, ()):
                inside, open_ = [], 0
                for q in g:
                    if q != p:
                        v = table[q[0]][q[1]]
                        if v is unset:
                            open_ += 1
                        else:
                            inside.append(v)
                if not allowed(rule, inside, open_, s):
                    break
            else:
                out.append(s)
        return out

    def step(left):
        if monotonic() > end:
            raise ValueError("completion took too long")
        if not left:
            found.append(tuple(tuple(row) for row in table))
            return len(found) >= want
        best, choice = None, None
        for p in left:
            o = options(p)
            if best is None or len(o) < len(choice):
                best, choice = p, o
                if len(o) <= 1:
                    break
        rest = [p for p in left if p != best]
        for s in choice:
            table[best[0]][best[1]] = s
            if step(rest):
                return True
        table[best[0]][best[1]] = unset
        return False

    step(empty)
    if not found:
        raise ValueError("no completion obeys the rules")
    return found


def obeys(payload, grid, finished):
    """Is this a finished table that keeps what was given and follows every rule?"""
    blank, symbols, rules = payload
    if shape(finished) is None or shape(grid) != shape(finished):
        return False
    if any(g != blank and g != f for a, b in zip(grid, finished) for g, f in zip(a, b)):
        return False
    if any(x not in symbols for row in finished for x in row):
        return False
    known = relations(*shape(finished))
    for name, kind, *rest in rules:
        for g in known.get(name, ()):
            inside = [finished[r][c] for r, c in g]
            if kind == "differ" and len(set(inside)) < len(inside) or kind == "exactly" and inside.count(rest[0]) != rest[1] \
                    or kind == "at most" and inside.count(rest[0]) > rest[1]:
                return False
    return True


def run(payload, args, library=None):
    return complete(payload, args[0])[0]


run.bits = lambda payload: 20 + 7 * len(payload[2])
run.describe = lambda payload, parts: (f"{parts[0]} with every {payload[0]!r} filled in so that "
                                       + "; ".join(tell(*r) for r in payload[2]))


def tell(name, kind, *rest):
    if kind == "differ":
        return f"no symbol repeats in any {name}"
    return f"every {name} has {kind} {rest[1]} of {rest[0]!r}"


def second(payload, args, library=None):
    """The same task by another route: repeated elimination on candidate sets, then confirmation."""
    blank, symbols, _ = payload
    grid = args[0]
    height, width = shape(grid)
    groups = groups_for(payload, grid)
    start = {(r, c): (frozenset(symbols) if grid[r][c] == blank else frozenset([grid[r][c]])) for r in range(height) for c in range(width)}
    end = monotonic() + LIMIT

    def narrow(sets):
        busy = True
        while busy:
            busy = False
            for spots, rule in groups:
                for g in spots:
                    fixed = [next(iter(sets[p])) for p in g if len(sets[p]) == 1]
                    if rule[0] == "differ":
                        if len(set(fixed)) < len(fixed):
                            return None
                        gone, need = set(fixed), None
                    else:
                        n, top = fixed.count(rule[1]), rule[2]
                        may = [p for p in g if rule[1] in sets[p]]
                        if n > top or rule[0] == "exactly" and len(may) < top:
                            return None
                        gone, need = ({rule[1]} if n == top else set()), (rule[1] if rule[0] == "exactly" and len(may) == top else None)
                        if need is not None:
                            for p in may:
                                if len(sets[p]) > 1:
                                    sets[p], busy = frozenset([need]), True
                    for p in g:
                        if len(sets[p]) > 1 and sets[p] & gone:
                            sets[p], busy = sets[p] - gone, True
                            if not sets[p]:
                                return None
        return sets

    def go(sets):
        if monotonic() > end:
            raise ValueError("completion took too long")
        sets = narrow(dict(sets))
        if sets is None:
            return None
        open_ = [p for p in sets if len(sets[p]) > 1]
        if not open_:
            return sets
        p = min(open_, key=lambda q: (len(sets[q]), q))
        for s in sorted(sets[p], key=repr):
            done = go({**sets, p: frozenset([s])})
            if done:
                return done
        return None

    done = go(start)
    if done is None:
        raise ValueError("no completion obeys the rules")
    return tuple(tuple(next(iter(done[r, c])) for c in range(width)) for r in range(height))
