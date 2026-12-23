"""Problems the system sets itself.

Inputs are replayed from real requests or drawn at random. A program is composed at random from the
shared language, preferring operations that have been useful, and run on the inputs. The result is a
goal whose answer is known by construction, so judgement can be trained without outside help.
"""
import string
from itertools import accumulate
from decimal import Decimal
from time import monotonic

from .language import FAULTS, FNS, OPS, attempt, bits, build, children, count_nodes, free, match, operations
from .search import Bank, Goal
from .solve import TACTICS, looks
from .values import coerce, fill, typeof, unify

A, B = "a", "b"
LA, LB = ("list", "a"), ("list", "b")
FORMS = {
    # name: [((argument kinds, with functions as ('fn', inputs, output)), result)]
    "map": [((("fn", (A, "int"), B), LA), LB)],
    "keep": [((("fn", (A, "int"), "bool"), LA), LA), ((("fn", ("str", "int"), "bool"), "str"), "str")],
    "count_if": [((("fn", (A, "int"), "bool"), LA), "int"), ((("fn", ("str", "int"), "bool"), "str"), "int")],
    "every": [((("fn", (A, "int"), "bool"), LA), "bool"), ((("fn", ("str", "int"), "bool"), "str"), "bool")],
    "any": [((("fn", (A, "int"), "bool"), LA), "bool"), ((("fn", ("str", "int"), "bool"), "str"), "bool")],
    "pick": [((("fn", (A, "int"), "bool"), LA), A)],
    "spot": [((("fn", (A, "int"), "bool"), LA), "int")],
    "most": [((("fn", (A, "int"), "num"), LA), A)],
    "least": [((("fn", (A, "int"), "num"), LA), A)],
    "order": [((("fn", (A, "int"), "num"), LA), LA)],
    "sum_of": [((("fn", (A, "int"), "int"), LA), "int")],
    "fold": [((("fn", (B, A), B), B, LA), B), ((("fn", ("str", "str"), "str"), "str", "str"), "str")],
    "times": [((("fn", (A,), A), A, "int"), A)],
    "settle": [((("fn", (A,), A), A), A)],
    "seek": [((("fn", ("int",), "bool"), "int"), "int")],
    "seek_down": [((("fn", ("int",), "bool"), "int"), "int")],
    "grow": [((("fn", (LB, "int"), B), ("fn", (LB, "int"), "bool")), LB)],
    "peel": [((("fn", (A,), LB), ("fn", (A,), A), A), LB)],
}
NAMES = {"seek": ("n",), "seek_down": ("n",), "fold": ("a", "x"), "grow": ("d", "i"), "times": ("s",), "settle": ("s",), "peel": ("s",)}
SCALARS = ("int", "str", "bool", "dec")


class Composer:
    """Random well-typed programs."""

    def __init__(self, rng, prices=None, library=None, signatures=None):
        self.rng, self.prices, self.bold = rng, prices or {}, 0.0        # bold: share of steps that walk through items or split into situations
        self.library, self.signatures, self.ways = library or {}, signatures or {}, {}
        self.forms = [(n, args, out, 2 ** (-0.55 * self.prices.get(n, OPS[n].bits))) for n in OPS for args, out in OPS[n].forms]
        self.forms += [(n, args, out, 2 ** (-0.55 * max(2.0, self.prices.get(n, FNS[n].bits) - 1.5))) for n in FORMS for args, out in FORMS[n]]
        self.forms += [(n, *self.signatures[n], 2 ** (-0.55 * self.prices.get(n, 5))) for n in self.signatures]

    def make(self, want, env, room):
        """An expression of the wanted kind, or None."""
        rng = self.rng
        leaves = [n for n, k in env.items() if k == want]
        if leaves and (room <= 0 or rng.random() < 0.34):
            return ("var", rng.choice(leaves))
        if room <= 0 or rng.random() < 0.1:
            if want == "int":
                return ("const", rng.choice((0, 1, 1, 2, 2, 3, 5, 10)))
            if want == "bool" and rng.random() < 0.1:
                return ("const", rng.random() < 0.5)
            if room <= 0:
                return None
        options, weights, built = self.options(want)
        for _ in range(4):
            if not options:
                break
            name, args, bound = rng.choice(built) if built and rng.random() < self.bold else rng.choices(options, cum_weights=weights)[0]
            made = self.fill(name, args, dict(bound), env, room - 1)
            if made:
                return made
        return ("var", rng.choice(leaves)) if leaves else None

    def options(self, want):
        """Forms able to give this kind, their running weights, and those that walk through items or split into situations."""
        if want not in self.ways:
            found = [(name, args, match(out, want, {}), weight) for name, args, out, weight in self.forms]
            found = [f for f in found if f[2] is not None]
            self.ways[want] = ([f[:3] for f in found], list(accumulate(f[3] for f in found)), [f[:3] for f in found if f[0] in FORMS or f[0] == "choose"])
        return self.ways[want]

    def fill(self, name, args, bound, env, room):
        rng, kinds = self.rng, sorted(set(env.values()), key=repr)
        sources = [i for i, a in enumerate(args) if not (isinstance(a, tuple) and a[0] == "fn")]
        out = [None] * len(args)
        for i in sources:
            kind = args[i]
            choices = [k for k in kinds if match(kind, k, bound) is not None]
            if choices and rng.random() < 0.9:
                bound = match(kind, rng.choice(choices), bound)
            wanted = self.close(build(kind, bound))
            if wanted is None:
                return None
            bound = match(kind, wanted, bound) or bound
            out[i] = self.make(wanted, env, room - 1 if rng.random() < 0.6 else 0)
            if out[i] is None:
                return None
        for i, a in enumerate(args):
            if i in sources:
                continue
            inputs = [self.close(build(k, bound)) for k in a[1]]
            result = self.close(build(a[2], bound))
            if None in inputs or result is None:
                return None
            bound = match(a[2], result, bound) or bound
            stems = NAMES.get(name, ("x", "i"))[:len(inputs)]
            level = 0
            while any(f"{s}{level or ''}" in env for s in stems):
                level += 1
            names = tuple(f"{s}{level or ''}" for s in stems)
            body = self.make(result, {**env, **dict(zip(names, inputs))}, room)
            if body is None or names[0] not in free(body) and rng.random() < 0.95:
                return None
            out[i] = ("fn", names, body)
        return (name, *out)

    def close(self, kind):
        """Fill open kinds with plausible ones."""
        if isinstance(kind, tuple):
            inner = [self.close(k) for k in kind[1:]]
            return None if None in inner else (kind[0], *inner)
        if kind == "num" or kind == "ord":
            return "int" if self.rng.random() < 0.85 else "dec" if kind == "num" else "str"
        if len(kind) == 1:
            return self.rng.choice(("int", "int", "str", "bool", ("list", "int")))
        return kind


def invent_column(kind, size, rng):
    """Random values of a kind, with the size and spread chosen once for the column."""
    if kind == "int":
        low, high = rng.choice(((0, 9), (1, 20), (0, 100), (-50, 50), (1, 400), (100, 9999)))
        return [rng.randint(low, high) for _ in range(size)]
    if kind == "dec":
        places, high = rng.choice((1, 2, 3)), rng.choice((10, 100))
        return [Decimal(rng.randint(-high * 10 ** places, high * 10 ** places)).scaleb(-places) for _ in range(size)]
    if kind == "bool":
        return [rng.random() < 0.5 for _ in range(size)]
    if kind == "str":
        style = rng.random()
        letters = "ab" if style < 0.1 else "abcde" if style < 0.3 else "01" if style < 0.4 else string.ascii_lowercase if style < 0.8 else string.ascii_letters
        low, high = rng.choice(((2, 6), (3, 9), (6, 16)))
        return ["".join(rng.choice(letters) for _ in range(rng.randint(low, high))) for _ in range(size)]
    if kind[0] == "tup":
        return list(zip(*(invent_column(k, size, rng) for k in kind[1:])))
    inner = kind[1]
    low, high = rng.choice(((2, 6), (3, 9), (1, 5)))
    if isinstance(inner, tuple) and inner[0] == "list":
        out, pool = [], invent_column(inner[1], 40, rng)
        few = [rng.choice(pool) for _ in range(rng.choice((2, 3, 10)))]
        for _ in range(size):
            h, w = rng.randint(2, 6), rng.randint(2, 6)
            out.append(tuple(tuple(rng.choice(few) for _ in range(w)) for _ in range(h)))
        return out
    lengths = [rng.randint(low, high) for _ in range(size)]
    pool = invent_column(inner, sum(lengths), rng)
    if rng.random() < 0.35:
        few = [rng.choice(pool) for _ in range(rng.randint(3, 8))]
        pool = [rng.choice(few) for _ in pool]
    out, at = [], 0
    for n in lengths:
        out.append(tuple(pool[at:at + n]))
        at += n
    return out


KINDS = ("int", "int", "str", ("list", "int"), ("list", "int"), ("list", "str"), "dec", ("list", ("list", "int")),
         ("list", ("tup", "int", "int")), ("list", ("tup", "int", "str")), "bool", ("list", "dec"))
WANTS = ("int", "int", "bool", "bool", "str", ("list", "int"), ("list", "int"), ("list", "str"), ("list", ("list", "int")), "dec")


def problem(rng, composer, memory=(), size=16):
    """(goal, program) for one self-set problem, or None if the attempt was dull.

    memory: [(kinds, columns)] remembered from real requests.
    """
    if memory and rng.random() < 0.6:
        kinds, columns = rng.choice(memory)
        rows = min(map(len, columns.values()))
        pick = [rng.randrange(rows) for _ in range(size)] if rows < size else rng.sample(range(rows), size)
        kinds, columns = dict(kinds), {n: [c[i] for i in pick] for n, c in columns.items()}
    else:
        names = [f"v{i + 1}" for i in range(rng.choice((1, 1, 2, 2, 3)))]
        kinds = {n: rng.choice(KINDS) for n in names}
        columns = {n: invent_column(k, size, rng) for n, k in kinds.items()}
    want = rng.choice(WANTS) if rng.random() < 0.7 else rng.choice(list(kinds.values()))
    expr = composer.make(want, kinds, rng.choice((2, 3, 3, 4, 5)))
    if expr is None or expr[0] in ("var", "const") or not free(expr):
        return None
    out = []
    for r in range(size):
        ok, value = attempt(expr, {n: columns[n][r] for n in kinds}, composer.library, 1500)
        if not ok or not fits(value, want):
            return None
        out.append(coerce(value, want))
        if r == 3 and len(set(map(repr, out))) == 1 and want != "bool":
            return None                 # dull from the start
    if len(set(map(repr, out))) < (2 if want == "bool" else 3) or any(out == list(c) for c in columns.values()):
        return None
    if want == "bool" and min(out.count(True), out.count(False)) < 3:
        return None
    used = free(expr)
    return Goal(list(kinds), kinds, columns, out, want, (("int", 0, 3), ("int", 1, 3), ("int", 2, 4))), expr


def word(rng):
    return "".join(rng.choice("bcdfglmnprst") + rng.choice("aeiou") for _ in range(rng.randint(2, 3)))


BASICS = (("int", 0, 3), ("int", 1, 3), ("int", 2, 4))


def table(columns, kinds, out, kind):
    """A goal from invented columns, unless its answers say nothing."""
    if any(v is None for v in out) or len(set(map(repr, out))) < (2 if kind in ("bool", "str") else 4) or not all(fits(v, kind) for v in out):
        return None
    names = [f"v{i + 1}" for i in range(len(columns))]
    return Goal(names, dict(zip(names, kinds)), dict(zip(names, columns)), [coerce(v, kind) for v in out], kind, BASICS)


def instructed(rng, composer):
    """The rule is a list of invented instructions, each with a meaning of its own."""
    kind, size = rng.choice(("int", "str", ("list", "int"), ("list", "int"), ("list", "str"), ("list", ("list", "int")))), 18
    states, meanings = invent_column(kind, size, rng), {}
    while len(meanings) < rng.randint(2, 5):
        expr = composer.make(kind, {"s": kind, "k0": "int"}, rng.choice((1, 2, 2, 3)))
        if expr is not None and "s" in free(expr):
            meanings[f"{word(rng)} by" if "k0" in free(expr) else f"{word(rng)} it"] = expr
    lines, out = [], []
    for state in states:
        chosen = [(name, rng.randint(1, 5)) for name in rng.choices(list(meanings), k=rng.randint(1, 4))]
        for name, number in chosen:
            ok, state = attempt(meanings[name], {"s": state, "k0": number}, composer.library, 20000)
            if not ok or not fits(state, kind):
                return None
        lines.append("\n".join(f"{name} {number}" if name.endswith("by") else name for name, number in chosen))
        out.append(state)
    return table([states, lines], [kind, "str"], out, kind)


def carried(rng, composer):
    """Things carry hidden amounts that add up."""
    worth = {word(rng): rng.randint(1, 12) for _ in range(rng.randint(3, 8))}
    pairs, rows = rng.random() < 0.6, []
    for _ in range(2 * len(worth) + 6):
        some = rng.sample(sorted(worth), rng.randint(1, min(5, len(worth))))
        rows.append(tuple((rng.randint(1, 9), n) for n in some) if pairs else tuple(some))
    total = [sum(c * worth[n] for c, n in r) if pairs else sum(worth[n] for n in r) for r in rows]
    return table([rows], [("list", ("tup", "int", "str") if pairs else "str")], total, "int")


def measured(rng, composer):
    """Measurements that follow a formula and were rounded."""
    from math import exp, sqrt
    size, places = 18, rng.choice((1, 2, 2, 3))
    first, second = invent_column(rng.choice(("dec", "int")), size, rng), invent_column("int", size, rng)
    a, b = rng.randint(1, 60) / 10, rng.randint(1, 60) / 10
    rule = rng.choice((lambda x, y: a * x + b, lambda x, y: a * x + b * y, lambda x, y: a * x * y, lambda x, y: min(20 * a, a * x + b), lambda x, y: a * abs(x) / (b + abs(x)),
                       lambda x, y: 20 * a * exp(-abs(x) / (4 * b)), lambda x, y: a * sqrt(abs(x)), lambda x, y: x / y if y else 0))
    first = [abs(v) for v in first]
    out = [Decimal(str(round(rule(float(x), y), places))) for x, y in zip(first, second)]
    return table([first, second], ["dec" if isinstance(first[0], Decimal) else "int", "int"], out, "dec")


def looked_up(rng, composer):
    """The answer stands somewhere in a table of facts, beside what was asked about."""
    known, asked, out, columns = [word(rng) for _ in range(30)], [], [], []
    other, shape = [f"{word(rng)}" for _ in range(30)], rng.choice(("pair", "row", "number"))
    for _ in range(16):
        n = rng.randint(3, 9)
        left, right = rng.sample(known, n), [rng.randint(1, 99) for _ in range(n)] if shape == "number" else rng.sample(other, n)
        at, flip = rng.randrange(n), shape == "row"
        columns.append(tuple(zip(left, right)) if shape != "row" else tuple((x, y, y[::-1]) for x, y in zip(left, right)))
        asked.append((right[at], right[at][::-1]) if flip else left[at])
        out.append(left[at] if flip else right[at])
    kinds = {"pair": ("list", ("tup", "str", "str")), "number": ("list", ("tup", "str", "int")), "row": ("list", ("list", "str"))}
    return table([columns, asked], [kinds[shape], ("list", "str") if shape == "row" else "str"], out, "int" if shape == "number" else "str")


def cellwise(rng, composer):
    """Every cell of a grid changes by the same rule, which may look at the cells around it."""
    near, grids = rng.random() < 0.6, invent_column(("list", ("list", "int")), 12, rng)
    rule = composer.make("int", {"x": "int", "n": "int"} if near else {"x": "int", "k": "int"}, rng.choice((1, 2, 3)))
    if rule is None or "x" not in free(rule) and "n" not in free(rule):
        return None
    mark, numbers, out = rng.choice(grids[0][0]), invent_column("int", 12, rng), []
    for g, k in zip(grids, numbers):
        made = []
        for r, row in enumerate(g):
            line = []
            for c, x in enumerate(row):
                ok, v = attempt(rule, {"x": x, "k": k, "n": OPS["around"].run(g, r, c).count(mark)}, composer.library, 5000)
                if not ok:
                    return None
                line.append(v)
            made.append(tuple(line))
        out.append(tuple(made))
    kind = ("list", ("list", "int"))
    return None if out == list(grids) else table([grids] if near else [grids, numbers], [kind] if near else [kind, "int"], out, kind)


def remembered(rng, composer):
    """A machine with a few situations reads a sequence."""
    states, letters = rng.randint(2, 4), "abcxyz"[:rng.randint(2, 3)]
    move = {(s, x): rng.randrange(states) for s in range(states) for x in letters}
    says, spoken = {(s, x): rng.choice("01") for s in range(states) for x in letters}, rng.random() < 0.6
    rows = ["".join(rng.choice(letters) for _ in range(rng.randint(3, 14))) for _ in range(26 if spoken else 70)]
    out = []
    for row in rows:
        s, line = 0, ""
        for x in row:
            line, s = line + says[s, x], move[s, x]
        out.append(line if spoken else s % 2 == 0)
    return table([rows], ["str"], out, "str" if spoken else "bool")


def linked(rng, composer):
    """Something follows from what is connected to what."""
    columns, starts, ends, out, form = [], [], [], [], rng.choice(("reach", "route", "ring", "joined"))
    for _ in range(40 if form in ("ring", "joined") else 14):
        nodes = list(range(1, rng.randint(5, 9)))
        links = tuple({(rng.choice(nodes), rng.choice(nodes)) for _ in range(rng.randint(4, 8))})
        links = tuple(p for p in links if p[0] != p[1]) or ((1, 2),)
        full, a = OPS["links"].run(links), rng.choice(links)[0]
        reach = sorted({y for x, y in full if x == a})
        b = rng.choice(reach) if form != "joined" else rng.choice(nodes)
        columns.append(links)
        starts.append(a)
        ends.append(b)
        out.append(tuple(reach) if form == "reach" else any(x == y for x, y in full) if form == "ring" else (a, b) in full if form == "joined" else
                   OPS["route"].run(links, a, b) if a != b else (a,))
    return table([columns, starts, ends], [("list", ("tup", "int", "int")), "int", "int"], out, "bool" if form in ("ring", "joined") else ("list", "int"))


def shown(rng, composer):
    """Each case brings its own examples of a rule that differs from case to case."""
    kind, pairs, asked, out = rng.choice(("int", ("list", "int"), "str")), [], [], []
    while len(pairs) < 8:
        rule = composer.make(kind, {"q": kind}, rng.choice((1, 2)))
        if rule is None or "q" not in free(rule):
            continue
        given = invent_column(kind, 6, rng)
        made = [attempt(rule, {"q": g}, composer.library, 5000) for g in given]
        if all(ok and fits(v, kind) for ok, v in made) and len({repr(v) for _, v in made}) > 2:
            pairs.append(tuple((g, coerce(v, kind)) for g, (_, v) in zip(given[:-1], made)))
            asked.append(given[-1])
            out.append(made[-1][1])
    return table([pairs, asked], [("list", ("tup", kind, kind)), kind], out, kind)


def cases(rng, composer):
    """Named situations, each with its own rule."""
    kind = rng.choice(("int", "int", ("list", "int"), "str"))
    named, rules, size = [word(rng) for _ in range(rng.randint(2, 4))], {}, 32
    column, number = invent_column(kind, size, rng), invent_column("int", size, rng)
    while len(rules) < len(named):
        rule = composer.make(kind, {"x": kind, "k": "int"}, rng.choice((1, 2, 2)))
        if rule is not None and "x" in free(rule):
            rules[named[len(rules)]] = rule
    which = [rng.choice(named) for _ in range(size)]
    made = [attempt(rules[w], {"x": x, "k": k}, composer.library, 5000) for w, x, k in zip(which, column, number)]
    return table([which, column, number], ["str", kind, "int"], [v for _, v in made], kind) if all(ok for ok, _ in made) else None


def excepted(rng, composer):
    """One rule for nearly everything, except that in a few situations one of its amounts is something else."""
    kind, size = rng.choice(("int", "str", "bool", ("list", "int"))), 32
    kinds = {"x": rng.choice(("int", "str", ("list", "int"))), "k": "int", "f": "int"}
    rule = next((r for r in (composer.make(kind, {"x": kinds["x"], "k": "int"}, rng.choice((2, 2, 3))) for _ in range(25))
                 if r is not None and set(free(r)) == {"x", "k"}), None)
    if rule is None:
        return None
    column, amounts = invent_column(kinds["x"], size, rng), [rng.randint(2, 12) for _ in range(size)]
    odd = {f: rng.randint(1, 20) for f in range(1, rng.randint(2, 4))}
    form = [rng.choice(list(odd)) if rng.random() < 0.3 else 0 for _ in range(size)]
    blank = rng.random() < 0.6                      # the odd amount may be left out, as when a word stands for it
    shown_ = [0 if f and blank else k for f, k in zip(form, amounts)]
    made = [attempt(rule, {"x": x, "k": odd.get(f, k)}, composer.library, 5000) for x, k, f in zip(column, amounts, form)]
    return table([column, shown_, form], [kinds["x"], "int", "int"], [v for _, v in made], kind) if all(ok for ok, _ in made) else None


SPECIAL = (instructed, carried, measured, looked_up, cellwise, remembered, linked, shown, cases, excepted)      # one for each way of knowing that random programs rarely need


BENCH = {excepted: {"compose", "calculate", "by_cases", "adapt", "repair", "recall_entry"}}        # fewer tools while a new one is being learned


def varied(rng, composer):
    """(goal, seconds worth spending, tactics allowed or None for all) from one of the forms above."""
    for _ in range(6):
        form = rng.choice(SPECIAL)
        goal = form(rng, composer)
        if goal:
            return goal, 2.0 if form in (instructed, shown, cellwise, cases, excepted) else 1.0, BENCH.get(form) if rng.random() < 0.5 else None
    return None


def shortest(goal, expr, seconds=0.012):
    """A shorter program with the same outcomes, if a brief search finds one."""
    bank = Bank(goal, cap=4000)
    bank.grow(monotonic() + seconds, 12)
    if bank.hits:
        price, found = min(bank.hits, key=lambda h: h[0])
        if bits(found) < bits(expr):
            return found
    return expr


def fits(value, kind):
    """Is the value of this kind, and of a manageable size?"""
    if isinstance(kind, tuple):
        if not isinstance(value, tuple) or len(value) > 400:
            return False
        if kind[0] == "tup":
            return len(value) == len(kind) - 1 and all(map(fits, value, kind[1:]))
        return all(fits(v, kind[1]) for v in value)
    if kind == "str":
        return isinstance(value, str) and len(value) <= 400
    if kind == "bool":
        return isinstance(value, bool)
    if kind == "int":
        return type(value) is int
    return type(value) in (int, Decimal)


def lessons(solver):
    """What one investigation taught: for every goal answered, how it looked and what answered it."""
    out = []
    for node in solver.nodes.values():
        best = node.best()
        if best and node.goal.known >= 3 and best.expr[0] not in ("var", "const"):
            quick = best.how and best.how[0] == "compose" and bits(best.expr) <= 15
            out.append((sorted(looks(node.goal)), sorted(set(operations(best.expr))), best.how[0] if best.how and not quick else None, 1.0))
    return out


ARITHMETIC = {"add", "sub", "mul", "quot", "rem", "same", "less", "both", "some", "no"}


def maker(goal, expr):
    """The tactic that builds programs of this form, or None when several could."""
    if bits(expr) <= 15:
        return None                 # every goal gets one quick look for programs this short
    used, inner = set(operations(expr)), [e for e in nodes(expr) if e[0] == "fn"]
    if not inner:
        return "calculate" if goal.kind in ("int", "bool") and used <= ARITHMETIC else "by_cases" if expr[0] == "choose" else "compose"
    if expr[0] in FNS and all(bits(f[2]) <= 11 for f in inner):
        return "lift"
    return next((n for n, t in TACTICS.items() if expr[0] in t.makes and n not in ("lift", "calculate")), None)


def nodes(expr):
    yield expr
    for k in children(expr):
        yield from nodes(k)


def parts(goal, expr, library, limit=120):
    """The smaller goals that the outermost step of a known program leaves open, each with the program that answers it."""
    head, rows = expr[0], range(goal.known)
    if head == "choose":
        test = [attempt(expr[1], goal.env(r), library)[1] for r in rows]
        yield goal.part(goal.columns, test, "bool"), expr[1]
        for side, branch in ((True, expr[2]), (False, expr[3])):
            pick = [r for r in rows if test[r] is side]
            if len(pick) > 2:
                yield goal.part({n: [goal.columns[n][r] for r in pick] for n in goal.names}, [goal.out[r] for r in pick], goal.kind), branch
        return
    if head not in ("map", "keep", "pick") or expr[1][0] != "fn":
        return
    names, body = expr[1][1], expr[1][2]
    items = [attempt(expr[2], goal.env(r), library) for r in rows]
    if not all(ok for ok, _ in items):
        return
    lines = [(r, i, x) for r, (_, xs) in zip(rows, items) for i, x in enumerate(xs)][:: max(1, sum(len(v) for _, v in items) // limit)]
    if len(lines) < 4:
        return
    held = {n: [goal.columns[n][r] for r, _, _ in lines] for n in goal.names if n not in names}
    held[names[0]] = [x for _, _, x in lines]
    if len(names) > 1:
        held[names[1]] = [i for _, i, _ in lines]
    kinds = {**goal.kinds, names[0]: kind_of(held[names[0]]), **({names[1]: "int"} if len(names) > 1 else {})}
    made = [attempt(body, {n: held[n][j] for n in held}, library) for j in range(len(lines))]
    if not all(ok for ok, _ in made):
        return
    kind = "bool" if head != "map" else goal.kind[1] if isinstance(goal.kind, tuple) else "str"
    if len(set(map(repr, (v for _, v in made)))) > 1:
        yield Goal(list(held), {n: kinds[n] for n in held}, held, [v for _, v in made], kind, goal.consts, goal.depth + 1), body


def kind_of(values):
    kind = None
    for v in values:
        kind = unify(kind, typeof(v))
    return fill(kind)


def debrief(goal, expr, library=None, depth=0):
    """What every level of a known program called for, whether or not a search would have found it."""
    out = [(sorted(looks(goal)), sorted(set(operations(expr))), maker(goal, expr), 1.0)]
    if depth < 3 and expr[0] not in ("var", "const"):
        for inner, answer in parts(goal, expr, library):
            out += debrief(inner, answer, library, depth + 1)
    return out


def examples(rng, composer, count, memory=(), seconds=None):
    """Recognition examples: what goals look like, and what was used to make them."""
    end = monotonic() + (seconds or 1e9)
    out, tries = [], 0
    while len(out) < count and monotonic() < end:
        tries += 1
        composer.bold = rng.choice((0.0, 0.4, 0.8))
        made = problem(rng, composer, memory)
        if made:
            goal, expr = made
            expr = shortest(goal, expr)
            if expr[0] == "var" or rng.random() < (0.9 if count_nodes(expr) < 3 else 0.6 if bits(expr) <= 15 else 0.0):
                continue                # short programs are found anyway, so they need fewer lessons
            try:
                out += debrief(goal, expr, composer.library)
            except FAULTS:              # an inner goal that cannot be written down teaches nothing
                continue
    composer.bold = 0.0
    return out
