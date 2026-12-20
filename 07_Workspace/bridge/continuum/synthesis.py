"""Numeric program induction. Also runs as a standalone isolated worker.

The only input is a JSON message containing positional training pairs, an
optional library of unweighted feature graphs, and fixed search limits.
"""
import itertools
import json
import math
import operator
import sys
from statistics import fmean

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "min": min, "max": max}
VERSION = 1


def feature(code, x):
    stack = []
    for token in code:
        if type(token) is int and 0 <= token < len(x):
            stack.append(x[token])
        elif token in OPS and len(stack) >= 2:
            right = stack.pop()
            stack[-1] = OPS[token](stack[-1], right)
        else:
            raise ValueError("Invalid numeric program.")
    if len(stack) != 1 or not math.isfinite(stack[0]):
        raise ValueError("Undefined feature.")
    return stack[0]


def predict(program, x):
    if program["version"] != VERSION or len(x) != program["width"]:
        raise ValueError("Incompatible method version or input width.")
    value = program["bias"] + math.fsum(
        weight * feature(code, x) for weight, code in program["terms"])
    if not math.isfinite(value):
        raise ValueError("Forecast outside the numerical envelope.")
    for name, limit in program.get("readout", ()):
        if name not in ("min", "max") or not math.isfinite(limit):
            raise ValueError("Unknown output transformation.")
        value = OPS[name](value, limit)
    return value


def loss(program, examples):
    return max(abs(y - predict(program, x)) for x, y in examples)


def programs(width, order, macros, depth):
    """Breadth by graph size with bounded priority for previously useful fragments."""
    level = [[(i,) for i in range(width)]]
    yield from level[0]
    for code in macros[:12]:
        if len(code) <= 2 * depth + 1:
            yield tuple(code)
    for size in range(1, depth + 1):
        layer = []
        for op in order:
            for left in range(size):
                for a, b in itertools.product(level[left], level[size - left - 1]):
                    if op != "-" and repr(a) > repr(b):
                        continue
                    code = a + b + (op,)
                    layer.append(code)
                    yield code
        level.append(layer)


def length(values):
    return math.sqrt(math.sumprod(values, values))


def subtract(a, b, scale):
    return [x - scale * y for x, y in zip(a, b)]


def fit(rows, budget, depth, tolerance, order, macros):
    """Propose a second fit when repeated observations suggest censored outputs.

    Estimate candidate limits from discovery data only. A repeated extremum
    might be a coincidence, so test all proposed transformations on *all*
    discovery rows and charge both searches to the same visit budget.
    """
    values = [y for _, y in rows]
    readout = [(op, extremum) for op, extremum in (("max", min(values)), ("min", max(values)))
               if values.count(extremum) >= 3]
    usable = [(x, y) for x, y in rows if all(y != edge for _, edge in readout)]
    if (not readout or depth < len(readout) or len(usable) < max(6, len(rows[0][0]) + 2)
            or budget < 2 * (len(readout) + len(rows[0][0]))):
        return regress(rows, budget, depth, tolerance, order, macros)
    regional = regress(usable, budget // 2 - len(readout), depth - len(readout), tolerance, order, macros)
    regional["program"] = dict(regional["program"], readout=readout)
    regional["visits"] += len(readout)
    regional["train_error"] = loss(regional["program"], rows)
    plain = regress(rows, budget - regional["visits"], depth, tolerance, order, macros)
    best, other = sorted([plain, regional], key=lambda r: (r["train_error"] > tolerance, r["train_error"]))
    return dict(program=best["program"], train_error=best["train_error"],
                visits=plain["visits"] + regional["visits"],
                projections=plain["projections"] + regional["projections"],
                unique=plain["unique"] + regional["unique"],
                rivals=[other["program"], *best["rivals"][:2]])


def regress(rows, budget, depth, tolerance, order, macros):
    """Induce quantities, fit an affine readout, then combine residual predictors.

    A modified Gram-Schmidt basis represents each selected column in terms
    of the original executable features. No target constants are enumerated.
    """
    xs, ys = zip(*rows)
    width = len(xs[0])
    mean = fmean(ys)
    center = [y - mean for y in ys]
    best = dict(version=VERSION, width=width, bias=mean, terms=[])
    error = loss(best, rows)
    visits = 0
    projections = 0
    rivals = []
    columns = []
    signatures = set()
    if error > tolerance:
        stream = programs(width, order, macros, depth)
        for code in itertools.islice(stream, budget):
            if visits == width:
                best, error, work = combine(columns, rows, center, mean, best, error, tolerance)
                projections += work
                if error <= tolerance:
                    break
            visits += 1
            values = [feature(code, x) for x in xs]
            offset = fmean(values)
            values = [v - offset for v in values]
            norm = length(values)
            if norm < 1e-12:
                continue
            unit = [v / norm for v in values]
            # Collapse affine duplicates on observed data only. New evidence
            # may separate these equivalence classes on the next search.
            sign = 1 if max(unit, key=abs) > 0 else -1
            sig = tuple(round(sign * v, 10) for v in unit)
            if sig in signatures:
                continue
            signatures.add(sig)
            columns.append((code, unit, norm, offset))
            coefficient = math.sumprod(unit, center) / norm
            candidate = dict(version=VERSION, width=width, bias=mean - coefficient * offset,
                             terms=[[coefficient, code]])
            err = max(map(abs, subtract(center, unit, coefficient * norm)))
            if err < error:
                best, error = candidate, err
            if len(rivals) < 5 or err < rivals[-1][0]:
                rivals.append((err, candidate))
                rivals.sort(key=operator.itemgetter(0))
                del rivals[5:]
            if error <= tolerance:
                break

    for anchor in (False, True):
        if error <= tolerance:
            break
        best, error, work = combine(columns, rows, center, mean, best, error, tolerance, anchor)
        projections += work
    return dict(program=best, train_error=loss(best, rows), visits=visits, projections=projections,
                unique=len(columns), rivals=[p for _, p in rivals if p != best][:3])


def combine(columns, rows, center, mean, best, error, tolerance, anchor=False):
    # Greedy sparse regression, at most six terms, preserving degrees of freedom.
    width = len(rows[0][0])
    projections = 0
    basis, chosen = [], []
    residual = center
    for _ in range(min(6, len(rows) // 3)):
        if error <= tolerance:
            break
        winner, gain = None, 0
        # A second path fits main effects first, then searches for structure
        # in the residual. A greedy nonlinear term can otherwise mask both.
        raw = [c for c in columns[:width] if len(c[0]) == 1 and c[0] not in chosen] if anchor else []
        for col in raw or columns:
            projections += 1
            value = abs(math.sumprod(col[1], residual))
            if value > gain and col[0] not in chosen:
                winner, gain = col, value
        if not winner or gain < 1e-12:
            break
        code, unit, norm, offset = winner
        chosen.append(code)
        # Carry the affine coordinates along with each orthogonalization.
        coord = [1 / norm if k == code else 0 for k in chosen] + [-offset / norm]
        for old, weights in basis:
            dot = math.sumprod(old, unit)
            unit = subtract(unit, old, dot)
            coord = subtract(coord, weights[:-1] + [0] * (len(coord) - len(weights)) + weights[-1:], dot)
        size = length(unit)
        if size < 1e-8:
            continue
        unit = [v / size for v in unit]
        basis.append((unit, [v / size for v in coord]))
        residual = subtract(residual, unit, math.sumprod(unit, residual))
        terms, bias = [0.0] * len(chosen), mean
        for vector, weights in basis:
            scale = math.sumprod(vector, center)
            bias += weights[-1] * scale
            for i, v in enumerate(weights[:-1]):
                terms[i] += v * scale
        candidate = dict(version=VERSION, width=width, bias=bias,
                         terms=[[v, k] for v, k in zip(terms, chosen) if v])
        err = loss(candidate, rows)
        if err < error:
            best, error = candidate, err
    return best, error, projections


if __name__ == "__main__":
    json.dump(fit(**json.load(sys.stdin)), sys.stdout, allow_nan=False)
