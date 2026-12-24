"""Calculating backwards: which short calculation leads from the values of a request to the answer that is known to be right?

A number says as much as it has digits. A short calculation with round constants that hits it closely is hardly an accident, as long as
it takes less to write it down than it explains. So every calculation is weighed like a message: the digits of the right answers that it
gets right, less what it costs to say it, which is a little for each value and step and more for each digit of a constant. What is left
over says how unlikely an accident is. PROVED was measured: of 470 sets of answers that had nothing to do with the values, none left as
many bits to spare. One answer is rarely enough for that, and two or three of the same kind mostly are.

Nothing in here knows a formula. What is searched is a value or a sum of values, plus a constant times a product of up to three simple things.
"""
import ast
import re
from itertools import combinations
from math import cbrt, ceil, exp, floor, isfinite, log, log2, log10, pi, sqrt

import numpy as np

DIGIT, PROVED, FITS = log2(10), 14.0, -7.0
LARGE = 250000                      # how many things with a shifted value are tried
ROUND = sorted({m * 10 ** e for e in range(4) for m in range(1, 10)} | {m * 10 ** e for e in range(2) for m in range(10, 100)})
CLOSE = 0.002                       # an answer may rest on numbers that somebody rounded on the way
PLAIN = (ast.BinOp, ast.UnaryOp, ast.Call, ast.Name, ast.Constant, ast.Compare, ast.BoolOp, ast.IfExp, ast.operator, ast.unaryop, ast.cmpop, ast.boolop, ast.expr_context)
FAULTS = (SyntaxError, NameError, TypeError, ValueError, ZeroDivisionError, OverflowError, RecursionError, AttributeError)
KNOWN = {"sqrt": sqrt, "cbrt": cbrt, "log": log, "log10": log10, "exp": exp, "floor": floor, "ceil": ceil, "min": min, "max": max, "round": lambda x, n=0: round(x, int(n)), "abs": abs, "pi": pi}


def figures(x):
    """The digits of a constant without its size: 24 for 0.024 and for 2.4, 1 for 1000."""
    return re.sub(r"e.*", "", f"{abs(x):.12g}").replace(".", "").strip("0") or "0"


def digits(x):
    return len(figures(x))


def named(text):
    """The constants that stand in a text. One that somebody has written down without knowing the right answer costs little to say again."""
    return {figures(float(x.replace(",", ""))) for x in re.findall(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?", text)}


def written(text):
    """(a number, half of its last written place), or None. 137.84 is only known to within 0.005."""
    m = re.fullmatch(r"\s*([+-]?\d+)(?:\.(\d+))?\s*", str(text).replace(",", "").replace("−", "-"))
    return (float(m[0]), 0.5 * 10.0 ** -len((m[2] or "").rstrip("0") or "")) if m else None


def explained(gives, right, half):
    """Bits of the right answers that a calculation gets right, for arrays of shape (calculations, cases). Minus infinity where it is off."""
    off = np.abs(gives - right)
    size = np.abs(right)
    with np.errstate(divide="ignore", invalid="ignore"):
        bits = np.log2(np.maximum(size / np.maximum(off, half), 1.0)).sum(-1)
    return np.where((off <= np.maximum(half, CLOSE * size)).all(-1), bits, -np.inf)


def easy(right, half):
    """Bits that the right answers give away without any calculation: one that is a round number by itself, or several that lie close together."""
    if len(right) == 1:
        return max([0.0, *(float(explained(np.array([[c]]), right, half)[0]) - m * DIGIT - 1 for m in (1, 2, 3) if (c := float(f"{right[0]:.{m - 1}e}")))])
    return max(0.0, float(np.log2(np.maximum(np.abs(right) / np.maximum(np.abs(right - right.mean()), half), 1.0)).sum()) - DIGIT - 1)


def price(tree, names, said=()):
    """What it costs to say a formula, in bits."""
    each, bits = log2(max(names, 2)), 0.0
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant):
            dear = digits(n.value) * DIGIT + 1 if n.value not in (0, 1) else 1
            bits += min(dear, log2(len(said)) + 2) if figures(n.value) in said else dear
        elif isinstance(n, ast.Name):
            bits += each if n.id not in KNOWN else 0
        elif isinstance(n, (ast.BinOp, ast.Call, ast.Compare, ast.IfExp)):
            bits += 1
    return bits


def parsed(formula):
    """The tree of a formula in which nothing stands but numbers, names and the functions above."""
    tree = ast.parse(formula.strip(), mode="eval").body
    if any(not isinstance(n, PLAIN) or isinstance(n, ast.Constant) and type(n.value) not in (int, float) or isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in KNOWN) for n in ast.walk(tree)):
        raise ValueError("this is no plain calculation")
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant):
            n.value = float(n.value)            # whole numbers without end could keep a machine busy for good
    return tree


def work_out(tree, values):
    out = eval(compile(ast.Expression(tree), "formula", "eval"), {"__builtins__": {}}, {**KNOWN, **{n: float(x) for n, x in values.items()}})
    if isinstance(out, complex) or not isfinite(float(out)):
        raise ValueError("this gives no number")
    return float(out)


def solved(formula, cases, name="c"):
    """A formula with one constant left open, with the constant that the right answers ask for, taken for the round number it is nearest to."""
    try:
        tree, (values, answer) = parsed(formula), cases[-1]
        if name in values or not any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(tree)):
            return formula
        goal, at = written(answer)[0], lambda x: work_out(tree, {**values, name: x})
        found = []
        for turned in (False, True):            # the constant is a factor or a summand, or it stands under the line
            y = [at(1 / x if turned else x) for x in (1.0, 2.0, 3.0)]
            if abs(y[2] - 2 * y[1] + y[0]) <= 1e-9 * max(map(abs, y)) and y[1] != y[0] and (x := 1 + (goal - y[0]) / (y[1] - y[0])):
                found.append(1 / x if turned else x)
        if not found:                           # or somewhere else, such as in a power
            steps = [sign * 10 ** (e / 4) for sign in (1, -1) for e in range(-16, 17)]
            for a, b in zip(steps, steps[1:]):
                try:
                    low, high = at(a) - goal, at(b) - goal
                except FAULTS:
                    continue
                if a * b > 0 and low * high <= 0:
                    for _ in range(60):
                        mid = (a + b) / 2
                        a, b = (mid, b) if (at(mid) - goal) * low > 0 else (a, mid)
                    found.append(a)
                    break
        put = [re.sub(rf"(?<!\w){name}(?!\w)", f"{y:.12g}" if y > 0 else f"({y:.12g})", formula) for x in found for m in range(1, 7) if (y := float(f"{x:.{m - 1}e}"))]
        return max(put, key=lambda f: worth(f, cases)[0]) if put else formula
    except FAULTS:
        return formula


def worth(formula, cases, said=()):
    """(how many bits a formula leaves to spare, what it gives for the last case), or minus infinity and the reason. cases: [({name: value}, the right answer as written)]."""
    try:
        tree = parsed(formula)
        gives = [work_out(tree, values) for values, _ in cases]
    except FAULTS as fault:
        return -np.inf, f"{type(fault).__name__}: {fault}"
    right, half = (np.array([written(r)[i] for _, r in cases]) for i in (0, 1))
    return float(explained(np.array([gives]), right, half)[0]) - easy(right, half) - price(tree, len(cases[-1][0]), said), gives[-1]


def fits(formula, values, right):
    """Does a formula give the right answer for these values?"""
    return worth(formula, [(values, right)])[0] > float("-inf")


def misread(formula, values, right, numbers):
    """Was only one value read wrongly? [(name, number)]: other numbers of the request that give the right answer when they stand in place of one value, unless so many were tried that one of them had to."""
    used = [n for n in values if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", formula)]
    tries = [(n, x) for n in used for x in dict.fromkeys(numbers) if x != values[n]]
    goal, half = written(right) or (0.0, 1.0)

    def close(n, x):
        try:
            return log2(max(abs(goal) / max(abs(work_out(tree, {**values, n: x}) - goal), half), 1.0)) - log2(len(tries)) >= -FITS
        except FAULTS:
            return False
    tree = parsed(formula)
    return [t for t in tries if close(*t)]


def parted(cases, stop=None, said=()):
    """The same calculation with another constant for one group, such as 0.6 for men and 0.5 for women: [(bits to spare, formula)]. A group is a value that is 1 for yes and 0 for no."""
    out, tried = [], {}
    for n in [n for n in cases[-1][0] if {v.get(n) for v, _ in cases} == {0, 1}]:
        yes, no = ([c for c in cases if c[0][n] == x] for x in (1, 0))
        large, small = sorted((yes, no), key=len, reverse=True)
        key = tuple(map(id, large))
        for _, f in tried.get(key) or tried.setdefault(key, search(large, 5, stop, said)):
            places = [(m.start(), m.end(), m[0]) for m in re.finditer(r"(?<![\w.])\d+(?:\.\d+)?(?:e[+-]?\d+)?", f)]
            for start, end, text, before, after in [*((a, b, k, f[:a], f[b:]) for a, b, k in places), (0, 0, "1", f"({f}) * ", "")]:
                new = solved(f"{before}c{after}", small)
                other = new[len(before):len(new) - len(after)]
                if other not in ("c", text):
                    whole = f"{before}({text} if {n} else {other}){after}" if large is yes else f"{before}({other} if {n} else {text}){after}"
                    out.append((worth(whole, cases, said)[0], whole))
    return sorted(out, key=lambda x: -x[0])[:3]


def best(cases, most=8, stop=None, said=()):
    """What search finds for all cases, for all with another constant for one group of them, or for all but one, since a value can be read wrongly: [(bits to spare, formula)]."""
    found = search(cases, most, stop, said)
    if len(cases) > 1 and not (found and found[0][0] >= PROVED):
        found += parted(cases, stop, said)
    if len(cases) > 2 and not max((b for b, _ in found), default=0) >= PROVED:
        found += [(bits - log2(len(cases)), f) for i in range(len(cases)) for bits, f in search([*cases[:i], *cases[i + 1:]], most, stop, said)[:1] if bits - log2(len(cases)) >= PROVED]
    return sorted(found, key=lambda x: -x[0])[:most]


def single(value, say):
    """Simple things without a constant: (over the line, under it, bits, values used, numbers)."""
    out = []
    for n, x in value.items():
        out += [([n], [], say, {n}, x), ([], [n], say + 1, {n}, 1 / x), ([f"{n} ** 2"], [], say + 2, {n}, x * x), ([], [f"{n} ** 2"], say + 3, {n}, 1 / (x * x))]
        if (x > 0).all():
            out += [([f"sqrt({n})"], [], say + 1, {n}, np.sqrt(x)), ([], [f"sqrt({n})"], say + 2, {n}, 1 / np.sqrt(x)), ([f"cbrt({n})"], [], say + 1, {n}, np.cbrt(x)), ([], [f"cbrt({n})"], say + 2, {n}, 1 / np.cbrt(x))]
    for a, b in combinations(value, 2):
        if (value[a] != value[b]).all():
            out.append(([f"({a} - {b})"], [], 2 * say + 1, {a, b}, value[a] - value[b]))
        out.append(([f"({a} + {b})"], [], 2 * say + 1, {a, b}, value[a] + value[b]))
    return out


def shifted(value, say):
    """What a value has above a round number, or what share of it."""
    out = []
    for n, x in value.items():
        for d in ROUND:
            for text, y, dear in ((f"({n} - {d:g})", x - d, 1), (f"({n} / {d:g} - 1)", x / d - 1, 3), (f"({n} + {d:g})", x + d, 1)):
                if y.all():
                    out.append(([text], [], say + dear + digits(d) * DIGIT + 1, {n}, y))
    return out


def times(a, b):
    return a[0] + b[0], a[1] + b[1], a[2] + b[2] + 1, a[3] | b[3], a[4] * b[4]


def search(cases, most=8, stop=None, said=()):
    """[(bits to spare, formula)], the best first. cases: [({name: value}, the right answer as written)]. said: constants that somebody named who did not know the right answers."""
    cases = [(v, r) for v, r in cases if written(r) and written(r)[0]]
    names = [n for n in cases[-1][0] if all(isinstance(v.get(n), (int, float)) and isfinite(v[n]) and v[n] for v, _ in cases) and any(v[n] != 1 for v, _ in cases)][:7] if cases else []
    if not names:
        return []
    right, half = (np.array([written(r)[i] for _, r in cases]) for i in (0, 1))
    value, say = {n: np.array([float(v[n]) for v, _ in cases]) for n in names}, log2(max(len(names), 2))
    one, plain, own = ([], [], 0.0, set(), np.ones_like(right)), single(value, say), shifted(value, say)
    pairs = [times(a, b) for a, b in combinations(plain, 2) if not a[3] & b[3]]
    cheap = [p for p in pairs if p[2] < 2 * say + 3]
    free = [one, *plain, *pairs, *(times(a, b) for a in cheap for b in plain if len(b[3]) == 1 and max(b[3]) > max(a[3])), *(times(a, b) for a, b in combinations(sorted(pairs, key=lambda x: x[2])[:120], 2) if not a[3] & b[3])]
    left = [one, *plain, *cheap]
    table = np.array([x[4] for x in free]), np.array([x[2] for x in free])
    # a simple thing times a shifted value: too many to write out, so only their numbers, and of these the ones that cost least
    costs = (np.array([x[2] for x in left])[:, None] + np.array([x[2] for x in own])[None, :] + 1).ravel() if own else np.zeros(0)
    keep = np.argpartition(costs, LARGE)[:LARGE] if len(costs) > LARGE else np.arange(len(costs))
    mixed = np.array([x[4] for x in left])[keep // len(own)] * np.array([x[4] for x in own])[keep % len(own)] if own else np.zeros((0, len(right)))
    wide = np.concatenate([table[0], mixed]), np.concatenate([table[1], costs[keep]])
    thing = lambda i: free[i] if i < len(free) else times(left[keep[i - len(free)] // len(own)], own[keep[i - len(free)] % len(own)])
    few = 1 + len(plain) + len(pairs)
    starts = [("", 0.0, np.zeros_like(right), wide), *((n, say + 1, value[n], wide) for n in names)]
    starts += [(f"{a} {s} {b}", 2 * say + 2, value[a] + (value[b] if s == "+" else -value[b]), table) for a in names for b in names for s in "+-" if a != b and (s == "-" or a < b)]
    small = [*free[:few], *own]
    small = small, np.array([x[4] for x in small]), np.array([x[2] for x in small])
    starts += [(f"{a} - {b} - {c}", 3 * say + 3, value[a] - value[b] - value[c], small[1:]) for a in names for b, c in combinations(names, 2) if a not in (b, c)]
    starts += [(f"{d:g}", digits(d) * DIGIT + 2, np.full_like(right, d), (table[0][1:few], table[1][1:few])) for d in ROUND]
    found, w, least = [], 1 / np.maximum(np.abs(right), 1e-9) ** 2, FITS + easy(right, half) - 8 * bool(said)
    for start, cost, a, (things, prices) in starts:
        if stop is not None and stop.is_set():
            return []
        which = small[0].__getitem__ if things is small[1] else (lambda i: free[i + 1]) if start[:1].isdigit() else thing
        with np.errstate(all="ignore"):
            slope = (things * (right - a) * w).sum(-1) / (things * things * w).sum(-1)
            for turned in (False, True):
                exact = 1 / slope if turned else slope
                size = np.floor(np.log10(np.abs(exact)))
                for m in range(turned, 5):
                    c = np.round(exact / 10.0 ** (size - m + 1)) * 10.0 ** (size - m + 1) if m else np.sign(slope)
                    gain = explained(a + (things / c[:, None] if turned else things * c[:, None]), right, half) - prices - cost - (m * DIGIT + 2 if m else 0)
                    gain[~np.isfinite(gain)] = -np.inf
                    for i in np.argpartition(-gain, min(12, len(gain) - 1))[:12]:
                        if gain[i] > least:
                            found.append((float(gain[i]), spelled(start, which(i), float(c[i]), turned)))
    found += [(worth(f, cases)[0] - FITS + least, f) for f in sums(value, right)]
    known = [x for x in found if said and any(figures(float(d)) in said for d in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", x[1]))]
    out, shaken = [], [{n: float(value[n][-1]) * (1 + 0.137 * (i + 1) * (j % 3 + 1)) for i, n in enumerate(names)} for j in range(2)]
    for formula in dict.fromkeys(f for some in (found, known) for _, f in sorted(some, key=lambda x: -x[0])[:400]):
        bits, _ = worth(formula, cases, said)
        try:
            alike = tuple(f"{work_out(parsed(formula), v):.6g}" for v in shaken)
        except FAULTS:
            continue
        if bits > FITS:
            out.append((bits, formula, alike))
    seen = set()                    # the same calculation written in another way is there once
    return [(bits, formula) for bits, formula, alike in sorted(out, key=lambda x: (-x[0], len(x[1]))) if not (alike in seen or seen.add(alike))][:most]


def sums(value, right):
    """Sums in which every value has a constant of its own, such as 2 * a + b / 18 + c / 2.8, once there are as many cases as constants. One constant after the other is taken for the round number it is nearest to, and the rest is worked out afresh."""
    out, things = [], [*value.items(), ("", np.ones_like(right))]
    for some in (x for t in (2, 3) if t <= len(right) for x in combinations(things, t)):
        left, goal, text = list(some), right.copy(), {}
        while left:
            c, *_ = np.linalg.lstsq(np.stack([x for _, x in left], -1), goal, rcond=None)
            near = []
            for i, x in enumerate(c):
                if not isfinite(x) or abs(x) < 1e-9:
                    break
                near += [(m + 2000 * abs(y / z - 1), i, z if not turned else 1 / z, f"{abs(z):.12g}", turned) for turned, y in ((False, x), (True, 1 / x)) for m in (1, 2, 3) if (z := float(f"{y:.{m - 1}e}"))]
            else:
                _, i, x, said_, turned = min(near)
                name, numbers = left.pop(i)
                goal = goal - x * numbers
                sign = "-" if x < 0 else "+"
                text[name] = f"{sign} " + (said_ if not name and not turned else f"1 / {said_}" if not name else name if said_ == "1" else f"{name} / {said_}" if turned else f"{said_} * {name}")
                continue
            break
        else:
            whole = " ".join(text[n] for n, _ in some)
            out.append(whole[2:] if whole[0] == "+" else "-" + whole[2:])
    return out


def spelled(start, thing, c, turned):
    """A formula in plain Python: a sum of values, plus a constant times what stands over the line, through what stands under it."""
    over, under, sign = list(thing[0]), list(thing[1]), "-" if c < 0 else "+"
    c = abs(c)
    if c != 1:
        (under if turned else over).insert(0, f"{c:.12g}")
    text = " * ".join(over) or "1"
    if under:
        text += f" / {under[0]}" if len(under) == 1 else f" / ({' * '.join(under)})"
    return f"{start} {sign} {text}" if start else text if sign == "+" else f"-{text}"
