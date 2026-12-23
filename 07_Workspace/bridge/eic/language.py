"""The one program language in which every mechanism states what it found.

Operations are elementary: arithmetic, comparison, sequences, text, tables, relations and a few
forms of repetition. Procedures for particular tasks are never listed here. They are discovered as
compositions, and a discovery that qualifies is added to the library as a new named operation.

An expression is ('var', name), ('const', value), ('fn', (names...), body) or (operation, *args).
"""
import re
from decimal import Decimal, DivisionByZero, InvalidOperation
from functools import lru_cache

from .values import MATH, cleaned

BIG = 10 ** 30
WIDEST = 4000               # digits of a number read from a text. Written down and read again in turn, it must not grow without end
WIDE = 20000


class Undefined(ValueError):
    """The operation has no value for these inputs."""


class Lacking(Undefined):
    """The rule applies, but rests on a fact nobody has given: `about` names it."""

    def __init__(self, text, about=None):
        super().__init__(text)
        self.about = about


class Op:
    __slots__ = ("name", "forms", "run", "phrase", "bits", "swap", "source")

    def __init__(self, name, forms, run, phrase, bits, swap=False, source="built in"):
        self.name, self.forms, self.run, self.phrase = name, forms, run, phrase
        self.bits, self.swap, self.source = bits, swap, source


OPS = {}
NUMBERS = re.compile(r"(?<![\w.])[-\u2212]?(?:[1-9]\d{0,2}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?(?![\d.]*\d)")


def op(name, forms, phrase, bits=5, swap=False):
    def add(run):
        OPS[name] = Op(name, forms, run, phrase, bits, swap)
        return run
    return add


L, S, I, B, D = "list", "str", "int", "bool", "dec"
LA = (L, "a")


def number(value):
    if isinstance(value, Decimal):
        if not value.is_finite() or abs(value.adjusted()) > 60:
            raise Undefined("number out of range")
        return cleaned(value)
    elif abs(value) > BIG:
        raise Undefined("number out of range")
    return value


# ---------------------------------------------------------------- numbers

@op("add", [(("num", "num"), "num")], "{0} + {1}", 4, swap=True)
def _add(a, b):
    return number(a + b)


@op("sub", [(("num", "num"), "num")], "{0} - {1}", 4)
def _sub(a, b):
    return number(a - b)


@op("mul", [(("num", "num"), "num")], "{0} * {1}", 4, swap=True)
def _mul(a, b):
    return number(a * b)


@op("quot", [((I, I), I)], "whole part of {0} / {1}", 5)
def _quot(a, b):
    return a // b


@op("rem", [(("num", "num"), "num")], "remainder of {0} / {1}", 5)
def _rem(a, b):
    if isinstance(a, int) and isinstance(b, int):
        return a % b
    a, b = Decimal(a), Decimal(b)
    return a - b * (a / b).to_integral_value(rounding="ROUND_FLOOR")


@op("div", [(("num", "num"), D)], "{0} / {1}", 6)
def _div(a, b):
    return number(MATH.divide(Decimal(a), Decimal(b)))


@op("pow", [(("num", I), "num")], "{0} to the power {1}", 7)
def _pow(a, b):
    if abs(b) > 200:
        raise Undefined("power out of range")
    if isinstance(a, int):
        if b < 0:
            raise Undefined("fractional result")
        return number(a ** b)
    return number(MATH.power(a, b))


@op("root", [((D,), D), ((I,), D)], "square root of {0}", 9)
def _root(a):
    return number(MATH.sqrt(Decimal(a)))


@op("exp", [((D,), D), ((I,), D)], "e to the power {0}", 12)
def _exp(a):
    if abs(a) > 100:
        raise Undefined("power out of range")
    return number(MATH.exp(Decimal(a)))


@op("log", [((D,), D), ((I,), D)], "the natural logarithm of {0}", 12)
def _log(a):
    if a <= 0:
        raise Undefined("logarithm of a number that is not positive")
    return number(MATH.ln(Decimal(a)))


@op("size_of", [((I,), I), ((D,), D)], "size of {0} without its sign", 7)
def _abs(a):
    return abs(a)


@op("lesser", [(("num", "num"), "num")], "the smaller of {0} and {1}", 6, swap=True)
def _lesser(a, b):
    return min(a, b)


@op("greater", [(("num", "num"), "num")], "the larger of {0} and {1}", 6, swap=True)
def _greater(a, b):
    return max(a, b)


@op("round_to", [((D, I), D)], "{0} rounded to {1} places", 8)
def _round(a, b):
    if not 0 <= b <= 12:
        raise Undefined("places out of range")
    return a.quantize(Decimal(1).scaleb(-b), rounding="ROUND_HALF_UP")


@op("floor", [((D,), I)], "{0} rounded down", 8)
def _floor(a):
    return int(a.to_integral_value(rounding="ROUND_FLOOR"))


@op("both_bits", [((I, I), I)], "bits set in both {0} and {1}", 10, swap=True)
def _band(a, b):
    return a & b


@op("either_bits", [((I, I), I)], "bits set in {0} or {1}", 10, swap=True)
def _bor(a, b):
    return a | b


@op("odd_bits", [((I, I), I)], "bits set in just one of {0} and {1}", 10, swap=True)
def _bxor(a, b):
    return a ^ b


# ---------------------------------------------------------------- comparison and choice

@op("same", [(("a", "a"), B)], "{0} equals {1}", 4, swap=True)
def _same(a, b):
    return a == b


@op("less", [(("num", "num"), B), ((S, S), B)], "{0} is less than {1}", 5)
def _less(a, b):
    return a < b


@op("both", [((B, B), B)], "{0} and {1}", 4, swap=True)
def _both(a, b):
    return a and b


@op("some", [((B, B), B)], "{0} or {1}", 5, swap=True)
def _some(a, b):
    return a or b


@op("no", [((B,), B)], "not ({0})", 4)
def _no(a):
    return not a


@op("choose", [((B, "a", "a"), "a")], "{1} if {0}, otherwise {2}", 6)
def _choose(p, a, b):
    return a if p else b


# ---------------------------------------------------------------- sequences

@op("count", [((LA,), I), ((S,), I)], "the number of items in {0}", 4)
def _count(xs):
    return len(xs)


@op("at", [((LA, I), "a"), ((S, I), S)], "item {1} of {0}, counting from 0", 5)
def _at(xs, i):
    if i < 0:
        raise Undefined("negative position")
    return xs[i]


@op("first", [((LA,), "a"), ((S,), S)], "the first of {0}", 4)
def _first(xs):
    return xs[0]


@op("last", [((LA,), "a"), ((S,), S)], "the last of {0}", 5)
def _last(xs):
    return xs[-1]


@op("take", [((LA, I), LA), ((S, I), S)], "the first {1} of {0}", 6)
def _take(xs, n):
    if n < 0:
        raise Undefined("negative count")
    return xs[:n]


@op("drop", [((LA, I), LA), ((S, I), S)], "{0} without its first {1}", 5)
def _drop(xs, n):
    if n < 0:
        raise Undefined("negative count")
    return xs[n:]


@op("between", [((LA, I, I), LA), ((S, I, I), S)], "items {1} to {2} of {0}, counting from 1", 7)
def _between(xs, a, b):
    if a < 1 or b < a:
        raise Undefined("position out of range")
    return xs[a - 1:b]


@op("reverse", [((LA,), LA), ((S,), S)], "{0} in reverse", 4)
def _reverse(xs):
    return xs[::-1]


@op("join", [((LA, LA), LA), ((S, S), S)], "{0} followed by {1}", 6)
def _join(a, b):
    if len(a) + len(b) > WIDE:
        raise Undefined("too long")
    return a + b


@op("alone", [(("a",), LA)], "a list holding only {0}", 8)
def _alone(a):
    return (a,)


@op("repeat", [((LA, I), LA), ((S, I), S)], "{0} repeated {1} times", 8)
def _repeat(xs, n):
    if n < 0 or len(xs) * n > WIDE:
        raise Undefined("too long")
    return xs * n


@op("sort", [(((L, "ord"),), (L, "ord"))], "{0} in ascending order", 5)
def _sort(xs):
    return tuple(sorted(xs))


@op("total", [(((L, "num"),), "num")], "the sum of {0}", 5)
def _total(xs):
    return number(sum(xs))


@op("product", [(((L, "num"),), "num")], "the product of {0}", 7)
def _product(xs):
    out = 1
    for x in xs:
        out = number(out * x)
    return out


@op("largest", [(((L, "ord"),), "ord")], "the largest of {0}", 5)
def _largest(xs):
    return max(xs)


@op("smallest", [(((L, "ord"),), "ord")], "the smallest of {0}", 5)
def _smallest(xs):
    return min(xs)


@op("tally", [((LA, "a"), I), ((S, S), I)], "how often {1} occurs in {0}", 6)
def _tally(xs, x):
    if isinstance(xs, str) and x == "":
        raise Undefined("empty text")
    return xs.count(x)


@op("where", [((LA, "a"), I), ((S, S), I)], "the position of {1} in {0}, counting from 0", 6)
def _where(xs, x):
    return xs.index(x)


@op("holds", [((LA, "a"), B), ((S, S), B)], "{0} contains {1}", 5)
def _holds(xs, x):
    return x in xs


@op("distinct", [((LA,), LA)], "{0} without repeats", 6)
def _distinct(xs):
    return tuple(dict.fromkeys(xs))


@op("upto", [((I,), (L, I))], "the whole numbers from 0 up to but not including {0}", 6)
def _upto(n):
    if n < 0 or n > 2000:
        raise Undefined("range out of bounds")
    return tuple(range(n))


@op("beside", [((LA, (L, "b")), (L, ("tup", "a", "b")))], "{0} paired with {1}", 7)
def _beside(a, b):
    if len(a) != len(b):
        raise Undefined("different lengths")
    return tuple(zip(a, b))


@op("flat", [(((L, LA),), LA)], "{0} joined into one list", 6)
def _flat(xs):
    if sum(map(len, xs)) > WIDE:
        raise Undefined("too long")
    return tuple(x for row in xs for x in row)


@op("changes", [(((L, "num"),), (L, "num"))], "the change from each item of {0} to the next", 6)
def _changes(xs):
    return tuple(number(b - a) for a, b in zip(xs, xs[1:]))


@op("windows", [((LA, I), (L, LA))], "every run of {1} neighbours in {0}", 8)
def _windows(xs, n):
    if n < 1 or len(xs) * min(n, len(xs)) > 4 * WIDE:
        raise Undefined("window out of range")
    return tuple(xs[i:i + n] for i in range(len(xs) - n + 1))


@op("chunks", [((LA, I), (L, LA)), ((S, I), (L, S))], "{0} cut into groups of {1}", 8)
def _chunks(xs, n):
    if n < 1:
        raise Undefined("empty group")
    return tuple(xs[i:i + n] for i in range(0, len(xs), n))


# ---------------------------------------------------------------- text

@op("chars", [((S,), (L, S))], "the characters of {0}", 5)
def _chars(s):
    return tuple(s)


@op("glue", [(((L, S), S), S)], "{0} written together with {1} between", 6)
def _glue(xs, sep):
    if sum(map(len, xs)) + len(sep) * len(xs) > WIDE:
        raise Undefined("too long")
    return sep.join(xs)


@op("cut", [((S, S), (L, S))], "{0} split at every {1}", 6)
def _cut(s, sep):
    return tuple(s.split(sep))


@op("upper", [((S,), S)], "{0} in capitals", 8)
def _upper(s):
    return s.upper()


@op("lower", [((S,), S)], "{0} in small letters", 7)
def _lower(s):
    return s.lower()


@op("code", [((S,), I)], "the character number of {0}", 7)
def _code(s):
    if len(s) != 1:
        raise Undefined("not one character")
    return ord(s)


@op("char", [((I,), S)], "the character numbered {0}", 7)
def _char(n):
    if not 0 <= n < 0x3000:
        raise Undefined("no such character")
    return chr(n)


@op("letter", [((S,), B)], "{0} is made of letters", 7)
def _letter(s):
    return s.isalpha()


@op("digit", [((S,), B)], "{0} is made of digits", 7)
def _digit(s):
    return s.isdigit()


@op("whole", [((S,), I)], "{0} read as a whole number", 6)
def _whole(s):
    if not s.strip().lstrip("+-").isdigit() or len(s) > WIDEST:
        raise Undefined("not a whole number")
    return int(s)


@op("written", [((I,), S), ((D,), S)], "{0} written out", 6)
def _written(n):
    return str(n)


@op("worked_out", [((S,), I)], "the value of the expression {0}", 6)
def _worked_out(s):
    value = arithmetic(s)
    if value != int(value):
        raise Undefined("not a whole number")
    return int(value)


@op("worked_out_exactly", [((S,), D)], "the decimal value of the expression {0}", 7)
def _worked_out_exactly(s):
    return Decimal(arithmetic(s))


def arithmetic(text):
    """Ordinary arithmetic notation, by precedence climbing. No names, calls or other syntax."""
    if len(text) > 4000:
        raise Undefined("expression too long")
    marks, i = [], 0
    while i < len(text):
        c = text[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or c == "." and text[i + 1:i + 2].isdigit():
            j = i
            if text[i:i + 2] in ("0x", "0b", "0X", "0B"):
                j += 2
                while j < len(text) and text[j] in "0123456789abcdefABCDEF":
                    j += 1
                marks.append(int(text[i:j], 0))
            else:
                while j < len(text) and (text[j].isdigit() or text[j] == "."):
                    j += 1
                body = text[i:j]
                marks.append(int(body) if body.isdigit() else Decimal(body))
            i = j
        elif text[i:i + 2] in ("**", "//", "<<", ">>"):
            marks.append(text[i:i + 2])
            i += 2
        elif c in "+-*/%^()&|" or c in "×·÷−":
            marks.append({"×": "*", "·": "*", "÷": "/", "−": "-"}.get(c, c))
            i += 1
        else:
            raise Undefined("not arithmetic")
    marks.reverse()
    value = _term(marks, 0)
    if marks:
        raise Undefined("extra marks")
    return value


RANK = {"|": 1, "&": 2, "<<": 3, ">>": 3, "+": 4, "-": 4, "*": 5, "/": 5, "//": 5, "%": 5, "**": 7, "^": 7}


def _term(marks, level):
    """Take marks off the end of a reversed list for as long as they bind at least as tightly as the level."""
    if not marks:
        raise Undefined("incomplete expression")
    m = marks.pop()
    if m == "(":
        left = _term(marks, 0)
        if not marks or marks.pop() != ")":
            raise Undefined("open parenthesis")
    elif m in ("-", "+") and isinstance(m, str):
        left = _term(marks, 6)
        left = -left if m == "-" else left
    elif isinstance(m, str):
        raise Undefined("not arithmetic")
    else:
        left = m
    while marks and isinstance(marks[-1], str) and RANK.get(marks[-1], -1) >= max(level, 1):
        sign = marks.pop()
        left = _signed(sign, left, _term(marks, RANK[sign] if RANK[sign] == 7 else RANK[sign] + 1))
    return left


def _signed(sign, a, b):
    if sign == "+":
        return number(a + b)
    if sign == "-":
        return number(a - b)
    if sign == "*":
        return number(a * b)
    if sign == "/":
        if isinstance(a, int) and isinstance(b, int) and b and a % b == 0:
            return a // b
        return number(MATH.divide(Decimal(a), Decimal(b)))
    if sign == "//":
        return a // b
    if sign == "%":
        return a % b
    if sign in ("**", "^"):
        if b == int(b):
            return _pow(a if isinstance(b, int) and b >= 0 else Decimal(a), int(b))
        if a < 0 or abs(b) > 200:
            raise Undefined("no such power")
        return number(MATH.power(Decimal(a), b))
    if sign == "<<":
        if b > 200:
            raise Undefined("shift out of range")
        return a << b
    if sign == ">>":
        return a >> b
    return a & b if sign == "&" else a | b


# ---------------------------------------------------------------- records, tables, relations

@op("one", [((("tup", "a", "b"),), "a"), ((("tup", "a", "b", "c"),), "a")], "the first part of {0}", 4)
def _one(t):
    return t[0]


@op("two", [((("tup", "a", "b"),), "b"), ((("tup", "a", "b", "c"),), "b")], "the second part of {0}", 4)
def _two(t):
    return t[1]


@op("three", [((("tup", "a", "b", "c"),), "c")], "the third part of {0}", 4)
def _three(t):
    return t[2]


@op("pair", [(("a", "b"), ("tup", "a", "b"))], "the pair ({0}, {1})", 8)
def _pair(a, b):
    return (a, b)


@op("also", [], "{0} followed by {1}", 6)       # answers with more than two parts. Only the search that takes an answer apart puts one together
def _also(t, x):
    return (*t, x)


@op("lookup", [(((L, ("tup", "a", "b")), "a"), "b")], "what {0} gives for {1}", 6)
def _lookup(pairs, key):
    for a, b in pairs:
        if a == key:
            return b
    raise Undefined("no such entry")


@op("turn", [(((L, LA),), (L, LA))], "{0} with rows and columns exchanged", 6)
def _turn(rows):
    if len({len(r) for r in rows}) > 1:
        raise Undefined("uneven rows")
    if rows and len(rows) * len(rows[0]) > 4 * WIDE:
        raise Undefined("too large")
    return tuple(zip(*rows))


@op("around", [(((L, LA), I, I), LA)], "the up to eight neighbours of row {1}, column {2} in {0}", 7)
def _around(g, r, c):
    return _near(g, r, c, 8, False)


@op("beside4", [(((L, LA), I, I), LA)], "the up to four side neighbours of row {1}, column {2} in {0}", 8)
def _beside4(g, r, c):
    return _near(g, r, c, 4, False)


@op("around_edge", [(((L, LA), I, I), LA)], "the eight neighbours of row {1}, column {2} in {0} with edges joined", 8)
def _around_edge(g, r, c):
    return _near(g, r, c, 8, True)


def _near(g, r, c, size, wrap):
    if not 0 <= r < len(g):
        raise Undefined("outside the table")
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dr or dc) and (size == 8 or not (dr and dc)):
                y, x = r + dr, c + dc
                if wrap:
                    out.append(g[y % len(g)][x % len(g[0])])
                elif 0 <= y < len(g) and 0 <= x < len(g[y]):
                    out.append(g[y][x])
    return tuple(out)


@op("regions", [(((L, LA),), (L, (L, ("tup", I, I))))], "the connected regions of equal cells in {0}", 8)
@lru_cache(4096)
def _regions(g):
    seen, out = set(), []
    for r, row in enumerate(g):
        for c, value in enumerate(row):
            if (r, c) in seen:
                continue
            stack, found = [(r, c)], []
            seen.add((r, c))
            while stack:
                y, x = stack.pop()
                found.append((y, x))
                for b, a in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= b < len(g) and 0 <= a < len(g[b]) and (b, a) not in seen and g[b][a] == value:
                        seen.add((b, a))
                        stack.append((b, a))
            out.append(tuple(sorted(found)))
    return tuple(out)


@op("regions_of", [(((L, LA), "a"), (L, (L, ("tup", I, I))))], "the connected regions of {1} in {0}", 8)
def _regions_of(g, v):
    return tuple(spots for spots in _regions(g) if g[spots[0][0]][spots[0][1]] == v)


@op("cells", [(((L, LA), (L, ("tup", I, I))), LA)], "the contents of {0} at {1}", 7)
def _cells(g, spots):
    return tuple(g[r][c] for r, c in spots)


@op("links", [(((L, ("tup", "a", "a")),), (L, ("tup", "a", "a")))], "every pair connected through {0}", 7)
@lru_cache(4096)
def _links(pairs):
    out = {}
    for a, b in pairs:
        out.setdefault(a, set()).add(b)
    if len(out) > 300:
        raise Undefined("relation too large")
    full = []
    for a in out:
        seen, stack = set(), [a]
        while stack:
            for y in out.get(stack.pop(), ()):
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        full += [(a, y) for y in sorted(seen, key=repr)]
    return tuple(full)


@op("route", [(((L, ("tup", "a", "a")), "a", "a"), LA), (((L, LA), "a", "a"), LA)], "the shortest route through {0} from {1} to {2}", 8)
def _route(pairs, start, end):
    if any(len(p) != 2 for p in pairs):
        raise Undefined("not pairs")
    after = {}
    for a, b in pairs:
        after.setdefault(a, []).append(b)
    came, wave = {start: None}, [start]
    while wave and end not in came:
        ahead = []
        for x in wave:
            for y in after.get(x, ()):
                if y not in came:
                    came[y] = x
                    ahead.append(y)
        wave = ahead
    if end not in came:
        raise Undefined("no route")
    out = [end]
    while came[out[-1]] is not None:
        out.append(came[out[-1]])
    return tuple(reversed(out))


@op("tiles", [(((L, LA), I), (L, (L, LA)))], "{0} divided into blocks {1} by {1}, each as one list", 8)
def _tiles(g, n):
    if n < 1 or not g or len(set(map(len, g))) != 1 or not g[0]:
        raise Undefined("not a table of blocks")
    return tuple(tuple(tuple(v for row in g[r:r + n] for v in row[c:c + n]) for c in range(0, len(g[0]), n)) for r in range(0, len(g), n))


@op("wording", [((S,), S)], "the wording of {0} without its numbers", 8)
def _wording(s):
    return NUMBERS.sub("#", s)


@op("figures", [((S,), (L, I))], "the whole numbers in {0}", 7)
def _figures(s):
    found = [Decimal(x.replace(",", "").replace("\u2212", "-")) for x in NUMBERS.findall(s)]
    if any(len(x.as_tuple().digits) > WIDEST for x in found):
        raise Undefined("number out of range")
    if any(x != int(x) for x in found):
        raise Undefined("not all numbers in the text are whole")        # passing over one in silence would be worse than having no answer
    return tuple(map(int, found))


@op("in_base", [((I, I), S)], "{0} written in base {1}", 11)
def _in_base(n, b):
    if not 2 <= b <= 36:
        raise Undefined("base out of range")
    digits, left = "", abs(number(n))
    while left or not digits:
        digits, left = "0123456789abcdefghijklmnopqrstuvwxyz"[left % b] + digits, left // b
    return "-" * (n < 0) + digits


@op("from_base", [((S, I), I)], "{0} read as a number in base {1}", 11)
def _from_base(s, b):
    if not 2 <= b <= 36 or "_" in s:
        raise Undefined("base out of range")
    return number(int(s, b))


@op("steps", [((LA,), (L, ("tup", LA, "a")))], "each item of {0} together with the items before it", 7)
def _steps(xs):
    if len(xs) > 200:
        raise Undefined("too long")
    return tuple((xs[:i], xs[i]) for i in range(1, len(xs)))


# ---------------------------------------------------------------- repetition over functions

def bounded(value):
    """Refuse running values that keep growing."""
    if isinstance(value, (tuple, str)):
        size = len(value)
        if isinstance(value, tuple) and size and isinstance(value[0], (tuple, str)):
            size += sum(len(v) for v in value if isinstance(v, (tuple, str)))
        if size > WIDE:
            raise Undefined("too large")
    return value


class Fn:
    """How an operation with a function argument binds names and what it returns."""
    __slots__ = ("name", "phrase", "bits", "run")

    def __init__(self, name, phrase, bits, run):
        self.name, self.phrase, self.bits, self.run = name, phrase, bits, run


FNS = {}


def higher(name, phrase, bits):
    def add(run):
        FNS[name] = Fn(name, phrase, bits, run)
        return run
    return add


def rebuild(xs, items):
    return "".join(items) if isinstance(xs, str) and all(isinstance(i, str) for i in items) else tuple(items)


@higher("map", "for each {n} in {1}: {0}", 4)
def _map(f, xs):
    return tuple(f(x, i) for i, x in enumerate(xs))


@higher("keep", "the {n} in {1} where {0}", 4)
def _keep(f, xs):
    return rebuild(xs, [x for i, x in enumerate(xs) if f(x, i)])


@higher("count_if", "how many {n} in {1} satisfy: {0}", 5)
def _count_if(f, xs):
    return sum(1 for i, x in enumerate(xs) if f(x, i))


@higher("every", "for every {n} in {1}: {0}", 5)
def _every(f, xs):
    return all(f(x, i) for i, x in enumerate(xs))


@higher("any", "for some {n} in {1}: {0}", 5)
def _any(f, xs):
    return any(f(x, i) for i, x in enumerate(xs))


@higher("pick", "the first {n} in {1} where {0}", 4)
def _pick(f, xs):
    for i, x in enumerate(xs):
        if f(x, i):
            return x
    raise Undefined("nothing qualifies")


@higher("spot", "the position of the first {n} in {1} where {0}", 6)
def _spot(f, xs):
    for i, x in enumerate(xs):
        if f(x, i):
            return i
    raise Undefined("nothing qualifies")


@higher("most", "the {n} in {1} with the largest: {0}", 5)
def _most(f, xs):
    return xs[max(range(len(xs)), key=lambda i: (f(xs[i], i), -i))]


@higher("least", "the {n} in {1} with the smallest: {0}", 5)
def _least(f, xs):
    return xs[min(range(len(xs)), key=lambda i: (f(xs[i], i), i))]


@higher("order", "{1} ordered by: {0}", 5)
def _order(f, xs):
    return rebuild(xs, [x for _, _, x in sorted([(f(x, i), i, x) for i, x in enumerate(xs)], key=lambda t: t[:2])])


@higher("sum_of", "the sum over {n} in {1} of: {0}", 5)
def _sum_of(f, xs):
    return number(sum(f(x, i) for i, x in enumerate(xs)))


@higher("fold", "start with {1}; for each {n} in {2} replace it by: {0}", 7)
def _fold(f, start, xs):
    for i, x in enumerate(xs):
        start = bounded(f(start, x))
    return start


@higher("times", "apply {2} times, starting from {1}: {0}", 7)
def _times(f, start, n):
    if not 0 <= n <= 5000:
        raise Undefined("too many steps")
    for _ in range(n):
        start = bounded(f(start, 0))
    return start


@higher("settle", "repeat until nothing changes, starting from {1}: {0}", 7)
def _settle(f, start):
    for _ in range(2000):
        after = bounded(f(start, 0))
        if after == start:
            return start
        start = after
    raise Undefined("never settles")


@higher("seek", "the first whole number {n} from {1} where {0}", 6)
def _seek(f, start):
    for n in range(start, start + 200000):
        if f(n, 0):
            return n
    raise Undefined("nothing found")


@higher("seek_down", "the largest whole number {n} up to {1} where {0}", 7)
def _seek_down(f, start):
    for n in range(start, max(-1, start - 200000), -1):
        if f(n, 0):
            return n
    raise Undefined("nothing found")


@higher("grow", "build a list from its own beginning {n}, adding {0}, until {1}", 8)
def _grow(f, stop, limit=2000):
    done = ()
    while not stop(done, len(done)):
        if len(done) >= limit:
            raise Undefined("never finishes")
        done += (f(done, len(done)),)
    return done


@higher("peel", "take {0} from {2}, continue with {1}, and join the pieces", 8)
def _peel(head, rest, start):
    out = None
    for _ in range(3000):
        if start in ((), "", 0):
            return () if out is None else out
        piece = head(start, 0)
        out = piece if out is None else _join(out, piece)
        after = rest(start, 0)
        if after == start:
            raise Undefined("never finishes")
        start = after
    raise Undefined("never finishes")


# ---------------------------------------------------------------- interpreter

class Steps:
    """A fuel limit shared by one evaluation."""
    __slots__ = ("left",)

    def __init__(self, left):
        self.left = left


SPECIAL = {}     # operations supplied by mechanisms: name -> run(args values, library) for ('name', payload, *args)


def evaluate(expr, env, library=None, steps=None):
    """Value of an expression. Raises an exception when it has none."""
    return _value(expr, env, library or {}, steps or Steps(4_000_000))


# The next two hand on everything they need. As functions inside `evaluate` they would hold each other and leave a
# circle behind at every evaluation, which only the garbage collector can clear: a quarter of the time of every search.

def _value(e, env, library, steps):
    head = e[0]
    if head == "var":
        return env[e[1]]
    if head == "const":
        return e[1]
    steps.left -= 1
    if steps.left < 0:
        raise Undefined("evaluation limit")
    f = OPS.get(head)
    if f is not None:
        if head == "choose":
            return _value(e[2] if _value(e[1], env, library, steps) else e[3], env, library, steps)
        if head == "both":
            return _value(e[1], env, library, steps) and _value(e[2], env, library, steps)
        if head == "some":
            return _value(e[1], env, library, steps) or _value(e[2], env, library, steps)
        return f.run(*[_value(a, env, library, steps) for a in e[1:]])
    f = FNS.get(head)
    if f is not None:
        return f.run(*[_function(a, env, library, steps) if a[0] == "fn" else _value(a, env, library, steps) for a in e[1:]])
    if head == "table":
        key = _value(e[2], env, library, steps)
        for a, b in e[1]:
            if a == key and type(a) is type(key):
                return b
        raise Lacking(f"no entry for {key!r}", str(key))
    if head in SPECIAL:
        return SPECIAL[head](e[1], [_value(a, env, library, steps) for a in e[2:]], library)
    if head in library:
        names, body = library[head]
        return _value(body, dict(zip(names, [_value(a, env, library, steps) for a in e[1:]])), library, steps)
    raise Undefined(f"unknown operation {head}")


def _function(fn, env, library, steps):
    names, body = fn[1], fn[2]
    if len(names) == 1:
        return lambda x, i=0: _value(body, {**env, names[0]: x}, library, steps)
    return lambda x, i=0: _value(body, {**env, names[0]: x, names[1]: i}, library, steps)


FAULTS = (ValueError, TypeError, IndexError, KeyError, ZeroDivisionError, OverflowError, AttributeError,
          ArithmeticError, DivisionByZero, InvalidOperation, RecursionError, StopIteration, MemoryError)


def reason(error):
    """Why a program has no value for some case, in words a person can use."""
    if isinstance(error, (Undefined, reflect.NoRule)):
        return str(error)
    if isinstance(error, (ZeroDivisionError, DivisionByZero)):
        return "it would have to divide by zero"
    if isinstance(error, (OverflowError, RecursionError, MemoryError)):
        return "the calculation grows too large"
    if isinstance(error, IndexError):
        return "it needs an item that is not there"
    return "a step of it cannot be carried out on this"


def attempt(expr, env, library=None, steps=None):
    """(True, value) or (False, reason)."""
    try:
        return True, evaluate(expr, env, library, Steps(steps) if steps else None)
    except FAULTS as error:
        return False, str(error) or type(error).__name__


# ---------------------------------------------------------------- types

def match(pattern, kind, bound):
    """Extend a type assignment so that kind fits the pattern, or return None."""
    if isinstance(pattern, tuple):
        if not isinstance(kind, tuple) or kind[0] != pattern[0] or len(kind) != len(pattern):
            return None
        for p, k in zip(pattern[1:], kind[1:]):
            bound = match(p, k, bound)
            if bound is None:
                return None
        return bound
    if pattern == "num":
        if kind not in (I, D):
            return None
        return {**bound, "num": D if D in (kind, bound.get("num")) else I}
    if pattern == "ord":
        if kind not in (I, D, S) and not (isinstance(kind, tuple) and all(k in (I, D, S) for k in kind[1:])):
            return None
        return {**bound, "ord": kind} if bound.get("ord", kind) == kind else None
    if len(pattern) == 1:
        return {**bound, pattern: kind} if bound.get(pattern, kind) == kind else None
    return bound if pattern == kind else None


def build(pattern, bound):
    if isinstance(pattern, tuple):
        return (pattern[0], *(build(p, bound) for p in pattern[1:]))
    return bound.get(pattern, pattern)


# ---------------------------------------------------------------- structure helpers

def free(expr, bound=frozenset()):
    """Variables an expression needs from outside, in order of first use."""
    out = []
    _free(expr, frozenset(bound), out)
    return out


def _free(e, bound, out):
    if e[0] == "var":
        if e[1] not in bound and e[1] not in out:
            out.append(e[1])
    elif e[0] == "fn":
        _free(e[2], bound | set(e[1]), out)
    elif e[0] != "const":
        for a in e[1:]:
            if e[0] == "table":
                if a is not e[1]:
                    _free(a, bound, out)
            elif isinstance(a, tuple) and a and isinstance(a[0], str):
                _free(a, bound, out)


def steps_in(e):
    """How many operations a program is made of. One, or none, means that EIC could already do this and only had to notice."""
    return (e[0] not in ("var", "const", "fn")) + sum(map(steps_in, children(e)))


def children(e):
    if e[0] in ("var", "const"):
        return ()
    if e[0] == "fn":
        return (e[2],)
    if e[0] == "table" or e[0] in SPECIAL:
        return tuple(e[2:])
    return tuple(e[1:])


def with_children(e, kids):
    if e[0] in ("var", "const"):
        return e
    if e[0] == "fn":
        return ("fn", e[1], kids[0])
    if e[0] == "table" or e[0] in SPECIAL:
        return (e[0], e[1], *kids)
    return (e[0], *kids)


def spots(expr, bound=frozenset(), path=()):
    """Every place in a program, with the names bound there."""
    yield path, expr, bound
    if expr[0] in SPECIAL:
        return
    inner = bound | set(expr[1]) if expr[0] == "fn" else bound
    for i, k in enumerate(children(expr)):
        yield from spots(k, inner, (*path, i))


def put(expr, path, new):
    if not path:
        return new
    kids = list(children(expr))
    kids[path[0]] = put(kids[path[0]], path[1:], new)
    return with_children(expr, kids)


def substitute(expr, names):
    """Replace variables by expressions."""
    if expr[0] == "var":
        return names.get(expr[1], expr)
    if expr[0] == "fn":
        inner = {k: v for k, v in names.items() if k not in expr[1]}
        return ("fn", expr[1], substitute(expr[2], inner))
    return with_children(expr, [substitute(k, names) for k in children(expr)])


def count_nodes(expr):
    return 1 + sum(map(count_nodes, children(expr)))


def operations(expr):
    """Names of operations used, with repeats."""
    out = [] if expr[0] in ("var", "const", "fn") else [expr[0]]
    for k in children(expr):
        out += operations(k)
    return out


def bits(expr, prices=None, library=None):
    """Length of a program in bits under a price list: the prior against which evidence is weighed."""
    prices = prices or {}
    head = expr[0]
    if head == "var":
        return 3.0
    if head == "const":
        return constant_bits(expr[1])
    if head == "fn":
        return bits(expr[2], prices, library)
    if head == "table":
        from .values import weight
        return 6 + sum(weight(a) + weight(b) for a, b in expr[1]) + sum(bits(k, prices, library) for k in children(expr))
    own = OPS[head].bits if head in OPS else FNS[head].bits if head in FNS else 6
    if head in SPECIAL:
        own = SPECIAL[head].bits(expr[1]) if hasattr(SPECIAL[head], "bits") else 20
    return prices.get(head, own) + sum(bits(k, prices, library) for k in children(expr))


def constant_bits(value):
    if isinstance(value, bool):
        return 3.0
    if isinstance(value, int):
        return 3.0 + 1.5 * abs(value).bit_length()
    if isinstance(value, Decimal):
        return 5.0 + 3.33 * len(value.as_tuple().digits)
    if isinstance(value, str):
        return 4.0 + 4.0 * len(value)
    return 4.0 + sum(constant_bits(v) for v in value)


# ---------------------------------------------------------------- plain-language description

def describe(expr, names=None, library=None, depth=0):
    """A readable account of what a program does."""
    names = names or {}
    library = library or {}
    head = expr[0]
    if head == "var":
        return names.get(expr[1], expr[1])
    if head == "const":
        return repr(expr[1]) if isinstance(expr[1], str) else str(expr[1]) if not isinstance(expr[1], tuple) else str(list(expr[1]))
    inner = lambda e: describe(e, names, library, depth + 1)
    if head in OPS:
        text = OPS[head].phrase.format(*[inner(a) for a in expr[1:]])
        return f"({text})" if depth and head in ("add", "sub", "mul", "div", "both", "some", "choose") else text
    if head in FNS:
        shown, bound = [], "n"
        for a in expr[1:]:
            if a[0] == "fn":
                bound = {**names, **{x: x for x in a[1]}}[a[1][0]]
                shown.append(describe(a[2], {**names, **{x: x for x in a[1]}}, library, depth + 1))
            else:
                shown.append(inner(a))
        return FNS[head].phrase.format(*shown, n=bound)
    if head == "table":
        return f"the learned entry for {inner(expr[2])}"
    if head in SPECIAL:
        teller = getattr(SPECIAL[head], "describe", None)
        parts = [inner(a) for a in expr[2:]]
        return teller(expr[1], parts) if teller else f"{head}({', '.join(parts)})"
    if head in library:
        return f"{head}({', '.join(inner(a) for a in expr[1:])})"
    return head


def phrase_words():
    """Content words in each operation's plain-language description, for matching the wording of requests."""
    dull = set("the of in a an and or to is by with from for each every some up but not including its it at one another where which that this be are "
               "first number item items result without between into until while on as if than".split())
    out = {}
    for name, f in {**OPS, **FNS}.items():
        words = {w.lower() for w in "".join(c if c.isalpha() else " " for c in f.phrase).split()}
        out[name] = {w[:6] for w in words - dull if len(w) > 2}
    return out


from . import constrain, reflect, steps  # noqa: E402,F401  (operations supplied by whole mechanisms)

SPECIAL["complete"] = constrain.run
SPECIAL["like_these"] = reflect.like_these
