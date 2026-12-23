"""Filling in what is missing under rules learned from finished examples.

When an answer keeps everything given and fills the blanks, the rules it obeys can be read off the
finished examples: which groups of places never repeat a symbol, or hold a fixed number of one.
Groups come from generic relations between places (same row, column, block, diagonal, neighbours).
What held every time and would be unlikely by accident is a law. What held every time but may have
been an accident is a habit: it never rules an answer out, and helps to choose where the laws leave
several. The blanks are filled by exact search, and a second separately written method must agree.
"""
import random
from collections import Counter
from functools import lru_cache
from math import log2
from time import monotonic

LIMIT = 4.0             # seconds for one completion
SURELY = 14             # bits against accident that make a regularity a law


class Late(ValueError):
    """There was no time to finish."""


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


def learn(given, finished, asked=(), seed=3):
    """What every finished table obeys: (blank, symbols, laws, habits), or None. The surest come first.

    asked: tables nobody has finished yet. A law that would leave one of them without any answer is no law.
    """
    blank = blank_of(given, finished)
    if blank is None:
        return None
    symbols = sorted({x for f in finished for row in f for x in row}, key=repr)
    if not 2 <= len(symbols) <= 40:
        return None
    rng, rules, habits = random.Random(seed), [], []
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
                bits = len(held) * -log2(max(luck, 1e-3))
                if bits > 1:
                    (rules if bits > SURELY else habits).append((bits, (name, *rule)))
    laws, habits = ([r for _, r in sorted(found, key=lambda t: -t[0])] for found in (rules, habits))
    for grid in asked:
        while laws and hopeless(blank, symbols, laws, grid):
            laws.pop()
    known = [{name: [frozenset(g) for g in groups] for name, groups in relations(*size).items()} for size in {shape(f) for f in finished}]
    settled = lambda rule, others: all(follows(g, rule, others, groups, symbols) for groups in known for g in groups[rule[0]])
    for law in laws[::-1]:                                          # say nothing twice
        if settled(law, [r for r in laws if r != law]):
            laws.remove(law)
    kept = []
    for habit in habits:                                            # a habit may only be left out for something at least as sure
        if len(kept) < 40 and not settled(habit, [*laws, *kept]):
            kept.append(habit)
    return (blank, tuple(symbols), tuple(laws), tuple(kept)) if laws else None


def hopeless(blank, symbols, laws, grid):
    if shape(grid) is None or any(x != blank and x not in symbols for row in grid for x in row):
        return False
    try:
        return not complete(symbols, laws, grid, [p for p in places(grid) if grid[p[0]][p[1]] == blank], monotonic() + LIMIT / 4)
    except Late:
        return False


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


def follows(group, rule, others, groups, symbols):
    """Is this rule about one group already settled by the others?"""
    kind, *rest = rule[1:]
    for name, what, *more in others:
        if kind == "differ" or kind == "at most":
            fits = what == "differ" and (kind == "differ" or rest[1] >= 1) or kind == "at most" and what != "differ" and more[0] == rest[0] and more[1] <= rest[1]
            if fits and any(group <= g for g in groups[name]):
                return True
        elif what == "exactly" and more[0] == rest[0]:              # made up of smaller groups that each hold a fixed number
            inside = [g for g in groups[name] if g <= group]
            if name != rule[0] and sum(map(len, inside)) == len(group) == len(frozenset().union(*inside)):
                return True
    if kind != "exactly":
        return False
    alike = [r for r in others if r[0] == rule[0]]                  # every other symbol has its number, or each occurs once for want of room
    return {r[2] for r in alike if r[1] == "exactly"} >= set(symbols) - {rest[0]} or len(group) == len(symbols) and any(r[1] == "differ" for r in alike)


def groups_for(rules, grid):
    size = shape(grid)
    if size is None:
        raise ValueError("uneven table")
    known = relations(*size)
    return [(known[name], rule) for name, *rule in rules if name in known]


def possible(rule, inside, open_):
    """Can a group holding `inside`, with `open_` places still free, end up following the rule?"""
    if rule[0] == "differ":
        return len(set(inside)) == len(inside)
    n = inside.count(rule[1])
    return n <= rule[2] and (rule[0] == "at most" or n + open_ >= rule[2])


def complete(symbols, rules, grid, empty, end, want=1):
    """Up to `want` ways to fill the empty places. Depth-first search on the most constrained place."""
    table = [list(row) for row in grid]
    around = {}
    for groups, rule in groups_for(rules, grid):
        for g in groups:
            for p in g:
                around.setdefault(p, []).append((g, rule))
    found, unset = [], object()
    for r, c in empty:
        table[r][c] = unset

    def fits(g, rule):
        inside = [v for v in (table[r][c] for r, c in g) if v is not unset]
        return possible(rule, inside, len(g) - len(inside))

    def options(p):
        out = []
        for s in symbols:
            table[p[0]][p[1]] = s
            if all(fits(g, rule) for g, rule in around.get(p, ())):
                out.append(s)
        table[p[0]][p[1]] = unset
        return out

    def step(left):
        if monotonic() > end:
            raise Late("completion took too long")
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

    if all(fits(g, rule) for groups, rule in groups_for(rules, grid) for g in groups):      # what was given may already break a rule
        step(empty)
    return found


def parts(payload, grid):
    blank, symbols, laws, *more = payload
    return symbols, laws, more[0] if more else (), [(r, c) for r, c in places(grid) if grid[r][c] == blank]


@lru_cache(4096)
def ways(payload, grid):
    """One or two completions that the laws allow. Two mean that the laws leave a choice."""
    symbols, laws, _, empty = parts(payload, grid)
    found = complete(symbols, laws, grid, empty, monotonic() + LIMIT, 2)
    if not found:
        raise ValueError("no completion obeys the rules")
    return found


def earliest(solve, symbols, grid, empty):
    """Of all completions, the one that comes first in reading order, so that separate methods mean the same one.

    solve(table, places still empty) gives some completion, or None.
    """
    best, table, left = solve(grid, empty), [list(row) for row in grid], list(empty)
    if best is None:
        return None
    for r, c in empty:
        left = left[1:]
        for s in symbols:
            if s == best[r][c]:
                break
            table[r][c] = s
            better = solve(table, left)
            if better is not None:
                best = better
                break
        table[r][c] = best[r][c]
    return best


def choose(payload, grid, solver):
    """Where the laws leave a choice, keep to every habit too, or to as many of the strongest as can be kept."""
    symbols, laws, habits, empty = parts(payload, grid)
    end, kept = monotonic() + LIMIT, len(habits)
    while True:
        try:
            made = earliest(solver(symbols, (*laws, *habits[:kept]), min(end, monotonic() + LIMIT / 2) if kept else end), symbols, grid, empty)
            if made is not None:
                return made
        except Late:
            if not kept:
                raise
        if not kept:
            raise ValueError("no completion obeys the rules")
        kept //= 2


def obeys(payload, grid, finished):
    """Is this a finished table that keeps what was given and follows every rule?"""
    blank, symbols, rules = payload[:3]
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
    found = ways(payload, args[0])
    if len(found) == 1:
        return found[0]
    return choose(payload, args[0], lambda symbols, rules, end: lambda table, left: next(iter(complete(symbols, rules, table, left, end)), None))


def core(program):
    """The part of a program that fills in a table, if that is what it does."""
    inner = program[2] if program[0] == "map" else program
    return inner if inner[0] == "complete" else None


def several(program, env, library=None):
    """Do the laws in this program leave more than one answer for this case?"""
    from .language import attempt
    part = core(program)
    if part is None:
        return False
    ok, grid = attempt(part[2], env, library)
    try:
        return ok and len(ways(part[1], grid)) > 1
    except ValueError:
        return False


def lawful(program, env, answer, library=None):
    """Would this answer have followed the same laws as the one the program gives?"""
    from .language import attempt
    part = core(program)
    if part is None:
        return False
    ok, grid = attempt(part[2], env, library)
    if part is not program and ok:
        answer = tuple(tuple(map(str, row)) for row in answer)
    return ok and obeys(part[1], grid, answer)


run.bits = lambda payload: 20 + 7 * len(payload[2])
run.describe = lambda payload, parts: (f"{parts[0]} with every {payload[0]!r} filled in so that " + "; ".join(tell(*r) for r in payload[2])
                                       + (". Where that leaves a choice, as in the examples: " + "; ".join(tell(*r) for r in payload[3][:4]) if payload[3:] and payload[3] else ""))


def tell(name, kind, *rest):
    if kind == "differ":
        return f"no symbol repeats in any {name}"
    return f"every {name} has {kind} {rest[1]} of {rest[0]!r}"


def second(payload, args, library=None):
    """The same task by another route: repeated elimination on candidate sets, then confirmation."""
    grid = args[0]
    symbols, laws, _, empty = parts(payload, grid)
    if len(ways(payload, grid)) > 1:
        return choose(payload, grid, eliminate)
    done = eliminate(symbols, laws, monotonic() + LIMIT)(grid, empty)
    if done is None:
        raise ValueError("no completion obeys the rules")
    return done


def eliminate(symbols, rules, end):
    """A solver that strikes out what the rules forbid until nothing changes, and only then tries."""
    def narrow(sets, groups):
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

    def go(sets, groups):
        if monotonic() > end:
            raise Late("completion took too long")
        sets = narrow(dict(sets), groups)
        if sets is None:
            return None
        open_ = [p for p in sets if len(sets[p]) > 1]
        if not open_:
            return sets
        p = min(open_, key=lambda q: (len(sets[q]), q))
        for s in sorted(sets[p], key=repr):
            done = go({**sets, p: frozenset([s])}, groups)
            if done:
                return done
        return None

    def solve(table, left):
        free, groups = set(left), groups_for(rules, table)
        done = go({p: frozenset(symbols) if p in free else frozenset([table[p[0]][p[1]]]) for p in places(table)}, groups)
        return None if done is None else tuple(tuple(next(iter(done[r, c])) for c in range(len(row))) for r, row in enumerate(table))
    return solve
