"""A second interpreter, written separately, used only to check the first.

It compiles a program to a flat instruction list and runs it on a stack. Its operations are
restated here on purpose: a fault in one interpreter then shows up as a disagreement.
"""
from decimal import Decimal, localcontext
from functools import cmp_to_key, reduce

LIMIT = 6_000_000
DIGITS = 4000


class Fault(Exception):
    pass


def _index(xs, i):
    if type(i) is not int or not 0 <= i < len(xs):
        raise Fault("position")
    return xs[i]


def _positions(rows, r, c, reach, joined):
    height = len(rows)
    if not 0 <= r < height:
        raise Fault("row")
    spots = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    if reach == 4:
        spots = [s for s in spots if 0 in s]
    for a, b in spots:
        y, x = r + a, c + b
        if joined:
            yield rows[y % height][x % len(rows[0])]
        elif y in range(height) and x in range(len(rows[y])):
            yield rows[y][x]


def _components(rows):
    parent = {(r, c): (r, c) for r in range(len(rows)) for c in range(len(rows[r]))}

    def root(p):
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for r, c in list(parent):
        for q in ((r, c + 1), (r + 1, c)):
            if q in parent and rows[q[0]][q[1]] == rows[r][c]:
                a, b = root((r, c)), root(q)
                parent[max(a, b)] = min(a, b)
    groups = {}
    for p in sorted(parent):
        groups.setdefault(root(p), []).append(p)
    return tuple(tuple(groups[k]) for k in sorted(groups))


def _reach(pairs):
    nodes = {x for p in pairs for x in p}
    after = {n: {b for a, b in pairs if a == n} for n in nodes}
    changed = True
    while changed:
        changed = False
        for n in nodes:
            more = set().union(*[after[m] for m in after[n]]) if after[n] else set()
            if not more <= after[n]:
                after[n] |= more
                changed = True
    starts = list(dict.fromkeys(a for a, _ in pairs))
    return tuple((a, b) for a in starts for b in sorted(after[a], key=repr))


def _decimal(f):
    def run(*args):
        with localcontext() as c:
            c.prec = 28
            return f(*[Decimal(a) for a in args])
    return run


def _modulo(a, b):
    if type(a) is int and type(b) is int:
        return a - b * (a // b)
    a, b = Decimal(a), Decimal(b)
    r = a % b
    return r + b if r and (r < 0) != (b < 0) else r


def _power(a, b):
    if abs(b) > 200 or type(a) is int and b < 0:
        raise Fault("power")
    if type(a) is int:
        return reduce(lambda x, _: _ranged(x * a), range(b), 1)
    return _ranged(_decimal(lambda x, y: x ** y)(a, b))


def _ranged(v):
    """Numbers past the size either interpreter handles have no value in both."""
    fits = v.is_finite() and -60 <= v.adjusted() <= 60 if isinstance(v, Decimal) else abs(v) <= 10 ** 30
    if not fits:
        raise Fault("range")
    return _settled(v) if isinstance(v, Decimal) else v


def _settled(v):
    """Cut off a tail of noughts or nines that reaches from the fifteenth digit to the twentieth. Only a long division leaves one."""
    sign, digits, power = v.as_tuple()
    tail, after = digits[14:20], digits[20:]
    if not after:
        return v
    beyond = Decimal((0, after, -len(after)))                       # what follows the twentieth digit, in units of that digit
    up = beyond > Decimal("0.5") or beyond == Decimal("0.5") and digits[19] % 2
    if set(tail) == {0} and not up:
        whole = int("".join(map(str, digits[:14])))
    elif set(tail) == {9} and up:
        whole = int("".join(map(str, digits[:14]))) + 1
    else:
        return v
    power += len(digits) - 14
    while power > 0:
        whole, power = whole * 10, power - 1
    while power < 0 and not whole % 10:
        whole, power = whole // 10, power + 1
    return Decimal((sign, tuple(int(d) for d in str(whole)), power))


def _sorted(xs):
    out = []
    for x in xs:
        i = len(out)
        while i and x < out[i - 1]:
            i -= 1
        out.insert(i, x)
    return tuple(out)


def _split(s, mark):
    if mark == "":
        raise Fault("empty mark")
    out, start = [], 0
    while True:
        i = s.find(mark, start)
        if i < 0:
            return tuple(out + [s[start:]])
        out.append(s[start:i])
        start = i + len(mark)


def _tally(xs, x):
    if isinstance(xs, str):
        if not x:
            raise Fault("empty text")
        return len(_split(xs, x)) - 1
    return sum(1 for y in xs if y == x)


def _where(xs, x):
    if isinstance(xs, str):
        i = xs.find(x)
        if i < 0:
            raise Fault("absent")
        return i
    for i, y in enumerate(xs):
        if y == x:
            return i
    raise Fault("absent")


def _guard(test, value):
    if not test:
        raise Fault("undefined")
    return value() if callable(value) else value


def _shortest(pairs, start, end):
    """Shortest route by growing every route one link at a time."""
    _guard(all(len(p) == 2 for p in pairs), None)
    routes, met = [(start,)], {start}
    while routes:
        for r in routes:
            if r[-1] == end:
                return r
        longer = []
        for r in routes:
            for a, b in pairs:
                if a == r[-1] and b not in met:
                    met.add(b)
                    longer.append(r + (b,))
        routes = longer
    raise Fault("no route")


def _blocks(rows, n):
    _guard(n > 0 and rows and rows[0] and all(len(r) == len(rows[0]) for r in rows), None)
    out = {}
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            out.setdefault(r // n, {}).setdefault(c // n, []).append(v)
    return tuple(tuple(tuple(out[a][b]) for b in sorted(out[a])) for a in sorted(out))


def _spell(s):
    """Text cut into (True, words) and (False, number) pieces, character by character."""
    out, i, start = [], 0, 0
    solid = lambda c: c.isalnum() or c in "_."
    three = lambda k: s[k:k + 1] == "," and len(s[k + 1:k + 4]) == 3 and all(c.isdecimal() for c in s[k + 1:k + 4])
    while i < len(s):
        j = i + (s[i] in "-\u2212")
        if j < len(s) and s[j].isdecimal() and not (i and solid(s[i - 1])):
            k = j
            while k < len(s) and s[k].isdecimal():
                k += 1
            wide = k
            while three(wide):                      # groups of three digits belong to one number
                wide += 4
            if wide > k and k - j <= 3 and s[j] != "0":
                while wide > k and s[wide:wide + 1].isdecimal():
                    wide -= 4                       # the last group has more than three digits, so it is no group
                k = wide
            if k + 1 < len(s) and s[k] == "." and s[k + 1].isdecimal():
                k += 1
                while k < len(s) and s[k].isdecimal():
                    k += 1
            rest = k
            while rest < len(s) and (s[rest].isdecimal() or s[rest] == "."):
                rest += 1
            if not any(c.isdecimal() for c in s[k:rest]):
                out += [(True, s[start:i]), (False, s[i:k])]
                i = start = k
                continue
        i += 1
    return out + [(True, s[start:])]


def _numeral(n, b):
    _guard(2 <= b <= 36, None)
    marks = [str(i) for i in range(10)] + [chr(97 + i) for i in range(26)]
    power, out, left = 1, "", abs(n)
    while power * b <= left:
        power *= b
    while power:
        d, left = divmod(left, power)
        out, power = out + marks[d], power // b
    return ("-" if n < 0 else "") + out


def _calculate(text):
    """Arithmetic notation by conversion to postfix order."""
    level = {"|": 1, "&": 2, "<<": 3, ">>": 3, "+": 4, "-": 4, "*": 5, "/": 5, "//": 5, "%": 5, "neg": 6, "**": 7, "^": 7}
    text = text.translate({0xd7: "*", 0xb7: "*", 0xf7: "/", 0x2212: "-"})
    out, held, value_next, i = [], [], True, 0

    def use(mark):
        if mark == "neg":
            out.append(-out.pop())
            return
        b, a = out.pop(), out.pop()
        if mark == "/":
            out.append(a // b if type(a) is int and type(b) is int and b and not a % b else _ranged(_decimal(lambda x, y: x / y)(a, b)))
        elif mark in ("**", "^") and b != int(b):
            if a < 0 or abs(b) > 200:
                raise Fault("power")
            out.append(_ranged(_decimal(lambda x, y: x ** y)(a, b)))
        elif mark in ("**", "^"):
            out.append(_power(a if type(b) is int and b >= 0 else Decimal(a), int(b)))
        else:
            out.append(_ranged({"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "//": lambda: a // b, "%": lambda: a % b,
                                "<<": lambda: a << b, ">>": lambda: a >> b, "&": lambda: a & b, "|": lambda: a | b}[mark]()))

    while i < len(text):
        c = text[i]
        if c.isspace():
            i += 1
            continue
        if value_next:
            if c in "+-":
                if c == "-":
                    held.append("neg")
                i += 1
            elif c == "(":
                held.append("(")
                i += 1
            else:
                j = i
                if text[i:i + 2].lower() in ("0x", "0b"):
                    j = i + 2
                    while j < len(text) and text[j].lower() in "0123456789abcdef":
                        j += 1
                    out.append(int(text[i:j], 0))
                else:
                    while j < len(text) and text[j] in "0123456789.":
                        j += 1
                    if j == i:
                        raise Fault("arithmetic")
                    out.append(int(text[i:j]) if "." not in text[i:j] else Decimal(text[i:j]))
                i, value_next = j, False
        elif c == ")":
            while held and held[-1] != "(":
                use(held.pop())
            if not held:
                raise Fault("arithmetic")
            held.pop()
            i += 1
        else:
            mark = text[i:i + 2] if text[i:i + 2] in ("**", "//", "<<", ">>") else c
            if mark not in level:
                raise Fault("arithmetic")
            while held and held[-1] != "(" and (level[held[-1]] > level[mark] or level[held[-1]] == level[mark] != 7):
                use(held.pop())
            held.append(mark)
            i, value_next = i + len(mark), True
    while held:
        use(held.pop())
    if len(out) != 1:
        raise Fault("arithmetic")
    return out[0]


def _nearest(a, n):
    """Rounded the way people round: what lies exactly half way goes away from nought."""
    size = abs(a) * 10 ** n
    whole = int(size) + (size - int(size) >= Decimal("0.5"))
    return Decimal((int(a < 0), tuple(int(d) for d in str(whole)), -n))


def _said(w):
    return Decimal("".join("-" if c == "\u2212" else c for c in w if c != ","))


def _integral(v):
    if isinstance(v, Decimal) and v.is_finite() and v.adjusted() >= DIGITS:
        raise Fault("range")
    if v != int(v):
        raise Fault("fraction")
    return int(v)


def _region_cells(rows, spots):
    return tuple(rows[r][c] for r, c in spots)


PLAIN = {
    "add": lambda a, b: _ranged(b + a), "sub": lambda a, b: _ranged(a + (-b)), "mul": lambda a, b: _ranged(b * a),
    "quot": lambda a, b: _guard(b, lambda: divmod(a, b)[0]), "rem": _modulo, "div": lambda a, b: _ranged(_decimal(lambda x, y: x / y)(a, b)), "pow": _power,
    "root": lambda a: _ranged(_decimal(lambda x: x.sqrt())(a)), "size_of": lambda a: -a if a < 0 else a,
    "exp": lambda a: _guard(-100 <= a <= 100, lambda: _ranged(_decimal(lambda x: x.exp())(a))), "log": lambda a: _guard(a > 0, lambda: _ranged(_decimal(lambda x: x.ln())(a))),
    "lesser": lambda a, b: b if b < a else a, "greater": lambda a, b: b if b > a else a,
    "round_to": lambda a, n: _guard(0 <= n <= 12, lambda: _nearest(a, n)),
    "floor": lambda a: int(a) - (1 if a < 0 and a != int(a) else 0),
    "both_bits": lambda a, b: a & b, "either_bits": lambda a, b: a + b - (a & b), "odd_bits": lambda a, b: a + b - 2 * (a & b),
    "same": lambda a, b: not a != b, "less": lambda a, b: b > a, "no": lambda a: a is False,
    "count": lambda xs: sum(1 for _ in xs), "at": _index, "first": lambda xs: _index(xs, 0), "last": lambda xs: _index(xs, len(xs) - 1),
    "take": lambda xs, n: _guard(n >= 0, lambda: xs[0:min(n, len(xs))]), "drop": lambda xs, n: _guard(n >= 0, lambda: xs[min(n, len(xs)):]),
    "between": lambda xs, a, b: _guard(1 <= a <= b, lambda: "".join(c for i, c in enumerate(xs, 1) if a <= i <= b) if isinstance(xs, str) else tuple(x for i, x in enumerate(xs, 1) if a <= i <= b)),
    "reverse": lambda xs: "".join(reversed(xs)) if isinstance(xs, str) else tuple(reversed(xs)),
    "join": lambda a, b: a + b, "alone": lambda a: (a,), "repeat": lambda xs, n: _guard(n >= 0 and len(xs) * n <= 20000, lambda: xs * n),
    "sort": _sorted, "total": lambda xs: reduce(lambda a, b: a + b, xs, 0), "product": lambda xs: reduce(lambda a, b: a * b, xs, 1),
    "largest": lambda xs: _index(_sorted(xs), len(xs) - 1), "smallest": lambda xs: _index(_sorted(xs), 0),
    "tally": _tally, "where": _where, "holds": lambda xs, x: x in xs if isinstance(xs, str) else any(y == x for y in xs),
    "distinct": lambda xs: tuple(x for i, x in enumerate(xs) if x not in xs[:i]), "upto": lambda n: _guard(0 <= n <= 2000, lambda: tuple(range(0, n))),
    "beside": lambda a, b: _guard(len(a) == len(b), lambda: tuple((a[i], b[i]) for i in range(len(a)))),
    "flat": lambda xs: tuple(reduce(lambda a, b: a + list(b), xs, [])),
    "changes": lambda xs: tuple(_ranged(xs[k] + (-xs[k - 1])) for k in range(1, len(xs))),
    "windows": lambda xs, n: _guard(n > 0, lambda: tuple(xs[i:i + n] for i in range(len(xs)) if i + n <= len(xs))),
    "chunks": lambda xs, n: _guard(n > 0, lambda: tuple(xs[k * n:(k + 1) * n] for k in range((len(xs) + n - 1) // n))),
    "chars": lambda s: tuple(c for c in s), "glue": lambda xs, m: m.join(xs), "cut": _split,
    "upper": lambda s: "".join(c.upper() for c in s), "lower": lambda s: "".join(c.lower() for c in s),
    "code": lambda s: _guard(len(s) == 1, lambda: ord(s)), "char": lambda n: _guard(0 <= n < 12288, lambda: chr(n)),
    "letter": lambda s: bool(s) and all(c.isalpha() for c in s), "digit": lambda s: bool(s) and all(c.isdigit() for c in s),
    "whole": lambda s: _guard(s.strip().lstrip("+-").isdigit() and len(s) <= DIGITS, lambda: int(s)), "written": lambda n: format(n) if type(n) is int else str(n),
    "worked_out": lambda s: _integral(_calculate(s)), "worked_out_exactly": lambda s: Decimal(_calculate(s)),
    "one": lambda t: t[0], "two": lambda t: t[1], "three": lambda t: t[2], "pair": lambda a, b: (a, b), "also": lambda t, x: t + (x,),
    "lookup": lambda pairs, k: next(b for a, b in pairs if a == k),
    "turn": lambda rows: _guard(len({len(r) for r in rows}) < 2, lambda: tuple(tuple(r[i] for r in rows) for i in range(len(rows[0]) if rows else 0))),
    "around": lambda g, r, c: tuple(_positions(g, r, c, 8, False)), "beside4": lambda g, r, c: tuple(_positions(g, r, c, 4, False)),
    "around_edge": lambda g, r, c: tuple(_positions(g, r, c, 8, True)), "regions": _components, "cells": _region_cells,
    "regions_of": lambda g, v: tuple(c for c in _components(g) if all(g[y][x] == v for y, x in c)), "links": _reach,
    "route": _shortest, "tiles": _blocks, "wording": lambda s: "".join(w if k else "#" for k, w in _spell(s)),
    "figures": lambda s: tuple(_integral(_said(w)) for k, w in _spell(s) if not k), "in_base": lambda n, b: _numeral(_ranged(n), b),
    "from_base": lambda s, b: _guard(2 <= b <= 36 and "_" not in s, lambda: int(s, b)),
    "steps": lambda xs: _guard(len(xs) <= 200, lambda: tuple((tuple(xs[:i]), xs[i]) for i in range(1, len(xs)))),
}

from . import constrain, reflect, steps  # noqa: E402


def _like_these(payload, args, library=None):
    """Confirm an in-request rule: under this interpreter too it must reproduce every given pair, and the answer."""
    pairs, query = args
    value = reflect.like_these(payload, args, library)
    if not reflect.confirm(pairs, query, value, lambda rule, env: run(rule, env, library)):
        raise Fault("rule not confirmed")
    return value


SPECIAL = {"complete": constrain.second, "like_these": _like_these, "carry_out": steps.second}


def compile_program(expr, library):
    """Flat postfix code. Function arguments become nested code blocks."""
    code = []

    def emit(e):
        head = e[0]
        if head in ("var", "const"):
            code.append((head, e[1]))
        elif head == "fn":
            code.append(("block", (e[1], compile_program(e[2], library))))
        elif head in ("choose", "both", "some"):
            code.append(("lazy", (head, [compile_program(a, library) for a in e[1:]])))
        elif head == "table":
            emit(e[2])
            code.append(("table", e[1]))
        elif head in SPECIAL:
            for a in e[2:]:
                emit(a)
            code.append(("special", (head, e[1], len(e) - 2)))
        else:
            for a in e[1:]:
                emit(a)
            code.append(("call", (head, len(e) - 1)))
    emit(expr)
    return code


def run(expr, env, library=None):
    library = library or {}
    compiled = {}
    fuel = [LIMIT]

    def execute(code, env):
        stack = []
        for kind, body in code:
            fuel[0] -= 1
            if fuel[0] < 0:
                raise Fault("limit")
            if kind == "const":
                stack.append(body)
            elif kind == "var":
                stack.append(env[body])
            elif kind == "block":
                names, inner = body
                stack.append(lambda *a, _n=names, _c=inner, _e=env: execute(_c, {**_e, **dict(zip(_n, a))}))
            elif kind == "lazy":
                name, parts = body
                test = execute(parts[0], env)
                if name == "choose":
                    stack.append(execute(parts[1] if test else parts[2], env))
                elif name == "both":
                    stack.append(execute(parts[1], env) if test else False)
                else:
                    stack.append(True if test else execute(parts[1], env))
            elif kind == "table":
                key = stack.pop()
                hits = [b for a, b in body if type(a) is type(key) and a == key]
                if not hits:
                    raise Fault("no entry")
                stack.append(hits[0])
            else:
                if kind == "special":
                    name, payload, size = body
                    args = stack[len(stack) - size:]
                    del stack[len(stack) - size:]
                    stack.append(SPECIAL[name](payload, args, library))
                    continue
                name, size = body
                args = stack[len(stack) - size:]
                del stack[len(stack) - size:]
                if name in PLAIN:
                    stack.append(PLAIN[name](*args))
                elif name in LOOPS:
                    stack.append(LOOPS[name](*args))
                elif name in library:
                    names, inner = library[name]
                    if name not in compiled:
                        compiled[name] = compile_program(inner, library)
                    stack.append(execute(compiled[name], dict(zip(names, args))))
                else:
                    raise Fault(f"unknown operation {name}")
        if len(stack) != 1:
            raise Fault("unbalanced program")
        return stack[0]

    return execute(compile_program(expr, library), dict(env))


def _by(f, xs):
    keys = [f(x, i) for i, x in enumerate(xs)]
    return sorted(range(len(xs)), key=cmp_to_key(lambda i, j: -1 if keys[i] < keys[j] else 1 if keys[j] < keys[i] else i - j)), keys


def _same_kind(xs, items):
    return "".join(items) if isinstance(xs, str) else tuple(items)


def _greatest(f, xs):
    order, keys = _by(f, xs)
    top = keys[order[-1]]
    return xs[next(i for i in range(len(xs)) if keys[i] == top)]


def _walk(f, n):
    while n >= 0:
        if f(n, 0):
            return n
        n -= 1
    raise Fault("none")


def _climb(f, n):
    for k in range(200000):
        if f(n + k, 0):
            return n + k
    raise Fault("none")


def _until_still(f, x):
    for _ in range(2000):
        y = f(x, 0)
        if y == x:
            return x
        x = y
    raise Fault("unsettled")


def _extend(f, stop):
    done = []
    while not stop(tuple(done), len(done)):
        done.append(f(tuple(done), len(done)))
        if len(done) > 2000:
            raise Fault("endless")
    return tuple(done)


def _unroll(head, rest, x):
    pieces = []
    while x not in ((), "", 0):
        pieces.append(head(x, 0))
        y = rest(x, 0)
        if y == x or len(pieces) > 3000:
            raise Fault("endless")
        x = y
    if not pieces:
        return ()
    return "".join(pieces) if isinstance(pieces[0], str) else tuple(v for p in pieces for v in p)


def _step(f, x, n):
    if not 0 <= n <= 5000:
        raise Fault("steps")
    while n:
        x, n = f(x, 0), n - 1
    return x


LOOPS = {
    "map": lambda f, xs: tuple([f(x, i) for i, x in enumerate(xs)]),
    "keep": lambda f, xs: _same_kind(xs, [x for i, x in enumerate(xs) if f(x, i) is True]),
    "count_if": lambda f, xs: [f(x, i) for i, x in enumerate(xs)].count(True),
    "every": lambda f, xs: False not in [f(x, i) for i, x in enumerate(xs)],
    "any": lambda f, xs: True in [f(x, i) for i, x in enumerate(xs)],
    "pick": lambda f, xs: next(x for i, x in enumerate(xs) if f(x, i)),
    "spot": lambda f, xs: next(i for i, x in enumerate(xs) if f(x, i)),
    "most": _greatest, "least": lambda f, xs: xs[_by(f, xs)[0][0]],
    "order": lambda f, xs: _same_kind(xs, [xs[i] for i in _by(f, xs)[0]]),
    "sum_of": lambda f, xs: reduce(lambda a, b: a + b, [f(x, i) for i, x in enumerate(xs)], 0),
    "fold": lambda f, a, xs: reduce(lambda acc, x: f(acc, x), xs, a),
    "times": _step, "settle": _until_still, "seek": _climb, "seek_down": _walk, "grow": _extend, "peel": _unroll,
}
