"""Problems the system sets itself.

Inputs are replayed from real requests or drawn at random. A program is composed at random from the
shared language, preferring operations that have been useful, and run on the inputs. The result is a
goal whose answer is known by construction, so judgement can be trained without outside help.
"""
import string
from decimal import Decimal
from time import monotonic

from .language import FNS, OPS, attempt, bits, build, count_nodes, free, match, operations
from .search import Bank, Goal
from .solve import features
from .values import coerce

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
        self.rng, self.prices = rng, prices or {}
        self.library, self.signatures = library or {}, signatures or {}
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
        options = []
        for name, args, out, weight in self.forms:
            bound = match(out, want, {})
            if bound is not None:
                options.append((name, args, bound, weight))
        for _ in range(4):
            if not options:
                break
            name, args, bound, _ = rng.choices(options, [o[3] for o in options])[0]
            made = self.fill(name, args, dict(bound), env, room - 1)
            if made:
                return made
        return ("var", rng.choice(leaves)) if leaves else None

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
        ok, value = attempt(expr, {n: columns[n][r] for n in kinds}, composer.library, 20000)
        if not ok or not fits(value, want):
            return None
        out.append(coerce(value, want))
    if len(set(map(repr, out))) < (2 if want == "bool" else 3) or any(out == list(c) for c in columns.values()):
        return None
    if want == "bool" and min(out.count(True), out.count(False)) < 3:
        return None
    used = free(expr)
    return Goal(list(kinds), kinds, columns, out, want, (("int", 0, 3), ("int", 1, 3), ("int", 2, 4))), expr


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
            out.append((sorted(features(node.goal)), sorted(set(operations(best.expr))), best.how[0] if best.how else None, 1.0))
    return out


def examples(rng, composer, count, memory=(), seconds=None):
    """Recognition examples: what goals look like, and what was used to make them."""
    end = monotonic() + (seconds or 1e9)
    out, tries = [], 0
    while len(out) < count and monotonic() < end:
        tries += 1
        made = problem(rng, composer, memory)
        if made:
            goal, expr = made
            expr = shortest(goal, expr)
            if expr[0] == "var" or count_nodes(expr) < 3 and rng.random() < 0.7:
                continue
            out.append((sorted(features(goal)), sorted(set(operations(expr))), None, 1.0))
    return out
