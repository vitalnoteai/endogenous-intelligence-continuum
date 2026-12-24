"""Units as they stand in ordinary text: which kind of quantity they measure, and how a value in one of them becomes a value in another.

A dose written in milligrams and drawn up in micrograms is the same drug and a thousandfold error. So what a formula needs and what the
files hold are compared by a program, and only units of the same kind can be turned into each other. Anything else is a misreading.
"""
import ast
import math
import re

from scipy import constants

from . import formulas as F

KINDS = {"m": {"m": 1}, "g": {"kg": 1}, "s": {"s": 1}, "K": {"K": 1}, "mol": {"mol": 1}, "A": {"A": 1}, "rad": {"rad": 1}}
FORCE, ENERGY = {"kg": 1, "m": 1, "s": -2}, {"kg": 1, "m": 2, "s": -2}
PRESSURE, POWER, VOLUME = {"kg": 1, "m": -1, "s": -2}, {"kg": 1, "m": 2, "s": -3}, {"m": 3}
# symbol: (kind, how many of the basic units one of it is, whether it takes prefixes such as milli and kilo)
UNITS = {"m": (KINDS["m"], 1, True), "g": (KINDS["g"], 1e-3, True), "s": (KINDS["s"], 1, True), "K": (KINDS["K"], 1, True), "mol": (KINDS["mol"], 1, True), "A": (KINDS["A"], 1, True),
         "N": (FORCE, 1, True), "J": (ENERGY, 1, True), "W": (POWER, 1, True), "Pa": (PRESSURE, 1, True), "bar": (PRESSURE, 1e5, True), "atm": (PRESSURE, 101325, False), "mmHg": (PRESSURE, 133.322, False), "cmH2O": (PRESSURE, 98.0665, False),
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


def needed(trees, known):
    """The unit that formulas need for a name, worked out from the units of all the others, the way units are cancelled before a dose is drawn up: ({name: (kind, how many basic units)}, the names that are degrees Celsius, how often the formulas contradict the known units).

    trees: [(what a formula works out, its expression)], known: {name: its unit, as text or read}. The two sides of an equation and everything that is added up or compared measure the same. Where formulas contradict each other about a name, most of them decide. Where numbers stand in an exp or a log they are left out, because they often carry units there that nobody mentions."""
    join = lambda a, b, by=1.0: {k: v for k in {*a, *b} if abs(v := a.get(k, 0) + by * b.get(k, 0)) > 1e-9}
    same, celsius = [], set()

    def walk(n):                                    # (powers of the names, the basic units and the size of the unit; is it only a number?)
        if isinstance(n, ast.Constant):
            return ({"size": -math.log10(n.value)} if n.value > 0 and F.unit(n.value) else {}), True
        if isinstance(n, ast.Name):
            return {f"?{n.id}": 1.0}, False
        if isinstance(n, ast.UnaryOp):
            return walk(n.operand)
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)) and isinstance(n.right, ast.Constant) and n.right.value in F.ZERO:
            if isinstance(n.left, ast.Name) and isinstance(n.op, ast.Add):
                celsius.add(n.left.id)
            return {"K": 1.0}, False
        sides = [walk(x) for x in ([n.left, n.right] if isinstance(n, ast.BinOp) else n.args)]
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Mult, ast.Div)):
            return join(sides[0][0], sides[1][0], 1.0 if isinstance(n.op, ast.Mult) else -1.0), sides[0][1] and sides[1][1]
        what = "" if isinstance(n, ast.BinOp) else n.func.id.removeprefix("f__")
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow) or what in ("power", "pow", "sqrt", "square"):
            power = {"sqrt": 0.5, "square": 2.0}.get(what) or (value.value if isinstance(value := (n.right if isinstance(n, ast.BinOp) else n.args[1]), ast.Constant) else 0.0)
            return join({}, sides[0][0], power), sides[0][1]
        if isinstance(n, ast.BinOp) or what in ("min", "max", "minimum", "maximum", "amin", "amax", "clip", "abs", "fabs", "absolute"):
            real = [x for x, number in sides if not number]
            same.extend(join(real[0], x, -1.0) for x in real[1:])
            return (real[0], False) if real else ({}, True)
        if len(sides) == 1 and not sides[0][1] and all(F.unit(x.value) for x in ast.walk(n) if isinstance(x, ast.Constant)):
            same.append(sides[0][0])                # what stands in an exp or a log without any number of its own has no unit
        return {}, False

    for name, tree in trees:
        side, number = walk(tree)
        if name and not number:
            same.append(join({f"?{name}": 1.0}, side, -1.0))
    held = {n: {**x[0], "size": math.log10(x[1])} for n, u in known.items() if (x := read(u) if isinstance(u, str) else u)}
    given = set(held)
    while True:
        ways, against = {}, 0
        for form in same:
            rest = {}
            for k, power in form.items():
                rest = join(rest, held[k[1:]], power) if k[0] == "?" and k[1:] in held else join(rest, {k: power})
            open_ = [k for k in rest if k[0] == "?"]
            against += bool(rest) and not open_
            if len(open_) == 1:
                ways.setdefault(open_[0][1:], []).append({k: round(v, 6) for k, v in join({}, {k: v for k, v in rest.items() if k != open_[0]}, -1 / rest[open_[0]]).items()})
        if not ways:
            return {n: ({k: v for k, v in x.items() if k != "size"}, 10 ** x.get("size", 0.0)) for n, x in held.items() if n not in given}, celsius, against
        held.update({n: max(x, key=x.count) for n, x in ways.items()})


def turning(trees, known, names):
    """Which of these names have to be turned into another unit for the formulas to hold, as far as that can be worked out: {name: (factor, what is added)}, (1.0, 0.0) if it is right as it is. What leaves the fewest contradictions is taken. If two are as good and lead to different results, it is the one that leads to basic units, or none."""
    known, out = dict(known), {}
    celsius = needed(trees, known)[1]
    for n in names:
        if n in celsius and isinstance(known.get(n), str) and (way := turned(known[n], "°C")):
            out[n], known[n] = way, "°C"
    without = lambda n: needed(trees, {k: u for k, u in known.items() if k != n})
    while True:
        against, tries = needed(trees, known)[2], []
        for n in (n for n in names if n not in out and isinstance(known.get(n), str) and read(known[n])):
            found, _, left = without(n)
            have = read(known[n])
            if n in found and found[n][0] == have[0] and left < against:
                tries.append((left, abs(math.log10(found[n][1])), n, found.pop(n), found))
        best = sorted((x for x in tries if x[0] == min(y[0] for y in tries)), key=lambda x: x[:3])
        if any(x[4] != best[0][4] for x in best):
            best = [x for x in best if x[1] < 1e-9]           # a formula is more likely to want mol than millionths of a pascal
        if not best or any(x[4] != best[0][4] for x in best):
            break
        _, _, n, unit, _ = best[0]                  # where all else comes out the same, it does not matter which one is turned
        out[n], known[n] = (float(f"{read(known[n])[1] / unit[1]:.9g}"), 0.0), unit
    for n in (n for n in names if n not in out and isinstance(known.get(n), str) and read(known[n])):
        found = without(n)[0]
        if n in found and found[n][0] == read(known[n])[0] and math.isclose(found[n][1], read(known[n])[1], rel_tol=1e-6):
            out[n] = 1.0, 0.0
    return out


def constant(name):
    """(what it is called, its value, its unit) of the constant of nature that scipy.constants holds under a name, or None."""
    value = vars(constants).get(name)
    if not isinstance(value, float) or not value:
        return None
    called = [(k, u) for k, (x, u, _) in constants.physical_constants.items() if math.isclose(x, value, rel_tol=1e-9) and not re.search(r"relationship|unit of|inverse", k)]
    kinds = {str(read(u)) for _, u in called}
    return (called[0][0], value, called[0][1]) if len(kinds) == 1 else None           # one number under two units is not one constant


def formula(name, given, way):
    """The same as a formula that can stand in a program."""
    factor, more = way
    return f"{name}={given}" + (f"*{factor:g}" if factor != 1 else "") + (f"{more:+g}" if more else "")
