"""Typed values shared by every mechanism.

Lists are stored as tuples so any value can be hashed and compared. A type is a string
('int', 'dec', 'bool', 'str') or a tuple: ('list', T) for a sequence, ('tup', A, B, ...)
for a record. A string also behaves as a sequence of one-character strings.
"""
from decimal import Decimal, Context, ROUND_HALF_EVEN

MATH = Context(prec=28, rounding=ROUND_HALF_EVEN)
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


def near(a, b):
    """Equality for results. Decimals agree when they match at the coarser stated precision."""
    if a is b:
        return True
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(map(near, a, b))
    if isinstance(a, Decimal) or isinstance(b, Decimal):
        if isinstance(a, (bool, str, tuple)) or isinstance(b, (bool, str, tuple)):
            return False
        a, b = Decimal(a), Decimal(b)
        if a == b:
            return True
        if not (a.is_finite() and b.is_finite()):
            return False
        gap = abs(a - b)
        # A rounded statement of the same number is the same number.
        places = min(-a.as_tuple().exponent, -b.as_tuple().exponent)
        if places >= 1 and gap <= Decimal(1).scaleb(-places) * Decimal("0.500001"):
            return True
        return gap <= max(abs(a), abs(b)) * Decimal("1e-9")
    return type(a) is type(b) and a == b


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
