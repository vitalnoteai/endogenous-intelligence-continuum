"""Units as they stand in ordinary text: which kind of quantity they measure, and how a value in one of them becomes a value in another.

A dose written in milligrams and drawn up in micrograms is the same drug and a thousandfold error. So what a formula needs and what the
files hold are compared by a program, and only units of the same kind can be turned into each other. Anything else is a misreading.
"""
import math
import re

KINDS = {"m": {"m": 1}, "g": {"kg": 1}, "s": {"s": 1}, "K": {"K": 1}, "mol": {"mol": 1}, "A": {"A": 1}, "rad": {"rad": 1}}
FORCE, ENERGY = {"kg": 1, "m": 1, "s": -2}, {"kg": 1, "m": 2, "s": -2}
PRESSURE, POWER, VOLUME = {"kg": 1, "m": -1, "s": -2}, {"kg": 1, "m": 2, "s": -3}, {"m": 3}
# symbol: (kind, how many of the basic units one of it is, whether it takes prefixes such as milli and kilo)
UNITS = {"m": (KINDS["m"], 1, True), "g": (KINDS["g"], 1e-3, True), "s": (KINDS["s"], 1, True), "K": (KINDS["K"], 1, True), "mol": (KINDS["mol"], 1, True), "A": (KINDS["A"], 1, True),
         "N": (FORCE, 1, True), "J": (ENERGY, 1, True), "W": (POWER, 1, True), "Pa": (PRESSURE, 1, True), "bar": (PRESSURE, 1e5, True), "atm": (PRESSURE, 101325, False), "mmHg": (PRESSURE, 133.322, False),
         "V": ({**POWER, "A": -1}, 1, True), "Hz": ({"s": -1}, 1, True), "L": (VOLUME, 1e-3, True), "l": (VOLUME, 1e-3, True), "M": ({"mol": 1, "m": -3}, 1e3, True), "cal": (ENERGY, 4.184, True), "eV": (ENERGY, 1.602176634e-19, True),
         "min": (KINDS["s"], 60, False), "h": (KINDS["s"], 3600, False), "d": (KINDS["s"], 86400, False), "a": (KINDS["s"], 31557600, False), "ha": ({"m": 2}, 1e4, False), "rad": (KINDS["rad"], 1, True), "deg": (KINDS["rad"], math.pi / 180, False), "%": ({}, 0.01, False), "ppm": ({}, 1e-6, False), "1": ({}, 1, False)}
PREFIXES = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "μ": 1e-6, "m": 1e-3, "c": 1e-2, "d": 1e-1, "h": 1e2, "k": 1e3, "M": 1e6, "G": 1e9, "T": 1e12}
WORDS = {"kelvin": "K", "kelvins": "K", "second": "s", "seconds": "s", "sec": "s", "metre": "m", "metres": "m", "meter": "m", "meters": "m", "gram": "g", "grams": "g", "mole": "mol", "moles": "mol", "minute": "min", "minutes": "min", "hour": "h", "hours": "h", "hr": "h", "hrs": "h", "day": "d", "days": "d",
         "year": "a", "years": "a", "yr": "a", "yrs": "a", "pascal": "Pa", "pascals": "Pa", "watt": "W", "watts": "W", "joule": "J", "joules": "J", "litre": "L", "litres": "L", "liter": "L", "liters": "L", "degree": "deg", "degrees": "deg", "radian": "rad", "radians": "rad", "percent": "%", "fraction": "1", "dimensionless": "1", "unitless": "1"}
CELSIUS = r"(?i)^\s*(?:°\s*C|deg(?:rees?)?[ _]*C(?:elsius)?|celsius|C)\s*$"
HIGH = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


def one(word):
    """(kind, how many basic units) of a single unit, or None."""
    word = WORDS.get(word.lower(), word) if len(word) > 1 else word
    if word in UNITS:
        return UNITS[word][:2]
    kind, size, takes = UNITS.get(word[1:], ({}, 0, False))
    return (kind, size * PREFIXES[word[0]]) if takes and word[0] in PREFIXES else None


def read(text):
    """(kind, how many basic units one of it is, what has to be added to come to kelvin), or None if this is no unit that is known."""
    if not text.strip():
        return None
    if re.match(CELSIUS, text):
        return {"K": 1}, 1.0, 273.15
    text = re.sub(r"[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^" + m[0].translate(HIGH), text.strip().strip("[].,;")).replace("**", "^").replace("−", "-")
    text = re.sub(r"(?i)\bper\b", "/", re.sub(r"[·*×⋅.]", " ", text))
    kind, size, sign, level, before = {}, 1.0, 1, 0, None
    for m in re.finditer(r"\s+|(?P<open>\()|(?P<close>\))|(?P<over>/)|(?P<unit>[A-Za-zµμ%]+|1(?![\d.]))(?:\^?\(?(?P<power>[-+]?\d+)\)?)?|(?P<else>.)", text):
        if m["else"]:
            return None
        if m["open"]:
            level += 1
        elif m["close"]:
            level, sign = level - 1, 1
        elif m["over"]:
            sign = -1
        elif m["unit"]:
            word, amount = re.sub(r"^([kmuµμ]?g)[CNP]$", r"\1", m["unit"]), before in ({"mol": 1}, {"kg": 1})
            if amount and not m["power"] and word in ("N", "C", "P", "S") or amount and not one(word) and word[0].isupper():
                before = None                   # of what it is, as in mol CO2, does not change how much it is
                continue
            if not (known := one(word)):
                return None
            before, power = known[0], sign * int(m["power"] or 1)
            size *= known[1] ** power
            for k, n in known[0].items():
                kind[k] = kind.get(k, 0) + n * power
            if not level:
                sign = 1                    # what stands behind the next unit is no longer below the line
    return {k: n for k, n in kind.items() if n}, size, 0.0


def turned(have, need):
    """(factor, what is added) by which a value in the unit that is there becomes one in the unit that is needed, or None if the two do not measure the same kind of quantity."""
    a, b = read(have), read(need)
    if not a or not b or a[0] != b[0] or not a[0]:
        return None
    factor, more = a[1] / b[1], (a[2] - b[2]) / b[1]
    return float(f"{factor:.12g}"), float(f"{more:.12g}")


def formula(name, given, way):
    """The same as a formula that can stand in a program."""
    factor, more = way
    return f"{name}={given}" + (f"*{factor:g}" if factor != 1 else "") + (f"{more:+g}" if more else "")
