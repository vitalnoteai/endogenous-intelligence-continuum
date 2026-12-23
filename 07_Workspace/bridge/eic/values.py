"""Typed values shared by every mechanism.

Lists are stored as tuples so any value can be hashed and compared. A type is a string
('int', 'dec', 'bool', 'str') or a tuple: ('list', T) for a sequence, ('tup', A, B, ...)
for a record. A string also behaves as a sequence of one-character strings.
"""
from decimal import Decimal, Context, ROUND_HALF_EVEN

MATH = Context(prec=28, rounding=ROUND_HALF_EVEN)
ROUGH = Context(prec=20, rounding=ROUND_HALF_EVEN)
WIDE = Context(prec=99)             # for writing numbers down, where no digit may be lost
SCALARS = ("int", "dec", "bool", "str")


def unify(a, b):
    """Most specific common type, treating None as unknown. Raises TypeError on conflict."""
    if a is None:
        return b
    if b is None or a == b:
        return a
    if {a, b} == {"int", "dec"} if isinstance(a, str) and isinstance(b, str) else False:
        return "dec"
    if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == b[0]:
        if a[0] == "list":
            return ("list", unify(a[1], b[1]))
        if a[0] == "tup" and len(a) == len(b):
            return ("tup", *(unify(x, y) for x, y in zip(a[1:], b[1:])))
    raise TypeError(f"{a} and {b} have no common type")


def typeof(value):
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, Decimal):
        return "dec"
    if isinstance(value, str):
        return "str"
    if isinstance(value, tuple):
        inner = None
        for item in value:
            inner = unify(inner, typeof(item))
        return ("list", inner)
    raise TypeError(f"No type for {type(value).__name__}")


def coerce(value, kind):
    """Lift whole numbers to decimals where a type asks for decimals."""
    if kind == "dec":
        return value if isinstance(value, Decimal) else Decimal(value)
    if isinstance(kind, tuple) and kind[0] == "list":
        return tuple(coerce(v, kind[1]) for v in value)
    if isinstance(kind, tuple):
        return tuple(coerce(v, k) for v, k in zip(value, kind[1:]))
    return value


def known(kind):
    if kind is None:
        return False
    return all(known(k) for k in kind[1:]) if isinstance(kind, tuple) else True


def fill(kind, default="int"):
    """Replace unknown inner types, which only occur for always-empty lists."""
    if kind is None:
        return default
    return (kind[0], *(fill(k, default) for k in kind[1:])) if isinstance(kind, tuple) else kind


def near(value, stated):
    """Does a computed result say what was stated?

    People round what they state, so a decimal result may differ by what that rounding hides. It may not
    be the coarser of the two: 33.6 is no way of saying 33.634, and a rule that ignores a small amount is wrong.
    """
    if value is stated:
        return True
    if isinstance(value, tuple) and isinstance(stated, tuple):
        return len(value) == len(stated) and all(map(near, value, stated))
    if isinstance(value, Decimal) or isinstance(stated, Decimal):
        if isinstance(value, (bool, str, tuple)) or isinstance(stated, (bool, str, tuple)):
            return False
        a, b = Decimal(value), Decimal(stated)
        if a == b:
            return True
        if not (a.is_finite() and b.is_finite()):
            return False
        gap, places = abs(a - b), -b.as_tuple().exponent
        return places >= 1 and gap <= Decimal(1).scaleb(-places) * Decimal("0.500001") or gap <= max(abs(a), abs(b)) * Decimal("1e-9")
    return type(value) is type(stated) and value == stated


def cleaned(value):
    """The number a long division was on its way to. 500 / 3 * 6 leaves 999.9999999999999999999999998, and means 1000."""
    rough = ROUGH.plus(value)
    if rough == value and rough.same_quantum(value):        # it never had more than twenty digits
        return value
    short = rough.normalize(ROUGH)
    if len(short.as_tuple().digits) > 14:
        return value
    return short if short.as_tuple().exponent <= 0 else Decimal(int(short))


def weight(value):
    """Approximate information in a value, in bits. Used to weigh evidence against programs."""
    if isinstance(value, bool):
        return 1.0
    if isinstance(value, int):
        return 2.0 + 1.5 * abs(value).bit_length()
    if isinstance(value, Decimal):
        return 3.0 + 3.33 * len(value.as_tuple().digits)
    if isinstance(value, str):
        return 2.0 + 4.7 * len(value)
    return 2.0 + sum(weight(v) for v in value)


def plain(value):
    """JSON-ready form for display and storage."""
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, tuple):
        return [plain(v) for v in value]
    return value


def pack(value):
    """Lossless JSON form: decimals and tuples keep their identity."""
    if isinstance(value, Decimal):
        return {"d": str(value)}
    if isinstance(value, tuple):
        return [pack(v) for v in value]
    return value


def unpack(value):
    if isinstance(value, dict) and set(value) == {"d"}:
        return Decimal(value["d"])
    if isinstance(value, list):
        return tuple(unpack(v) for v in value)
    return value


def word(kind):
    """Plain-language name of a type."""
    names = {"int": "whole number", "dec": "number", "bool": "yes or no", "str": "text", None: "item"}
    if isinstance(kind, tuple):
        if kind[0] == "list":
            return "table" if isinstance(kind[1], tuple) and kind[1][0] == "list" else f"list of {word(kind[1])}s"
        return "(" + ", ".join(word(k) for k in kind[1:]) + ")"
    return names.get(kind, str(kind))


def tidy(x):
    """A number as it would be written: whole if it is whole."""
    x = Decimal(x)
    return int(x) if x == x.to_integral_value() and abs(x) < 10 ** 15 else x.normalize()


def simplest(low, high, above=False, below=False):
    """The number with the fewest digits from low to high, as near to the middle as can be. above, below: the end itself will not do."""
    low, high = Decimal(str(low)), Decimal(str(high))
    inside = lambda x: (low < x if above else low <= x) and (x < high if below else x <= high)
    if inside(Decimal(0)):
        return 0
    middle = (low + high) / 2
    for place in range(max(abs(low), abs(high)).adjusted() + 1, max(abs(low), abs(high)).adjusted() - 26, -1):
        step = Decimal(1).scaleb(place)
        nearest = (middle / step).to_integral_value() * step
        for x in (nearest, nearest - step, nearest + step):
            if inside(x):
                return tidy(x)
    return None
