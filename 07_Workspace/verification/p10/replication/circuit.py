"""Strict evaluator for public data-only expressions. No candidate code is loaded."""
import math
from collections import Counter
from mpmath import mp, iv
import numpy as np

iv.dps = 38
OPS = {'+': np.add, '-': np.subtract, '*': np.multiply, '/': np.divide,
       'sqrt': np.sqrt, 'log': np.log, 'exp': np.exp}
UNARY = ('sqrt', 'log', 'exp')


def inventory(field, expr):
    rows = expr['nodes']
    if type(rows) is not list or not rows or len(rows) > 128:
        raise ValueError('invalid DAG size')
    symbols = Counter()
    constants = set()
    for index, row in enumerate(rows):
        if type(row) is not list or not row or type(row[0]) is not str:
            raise ValueError('node syntax')
        name, *args = row
        symbols[name] += 1
        if name == 'x':
            if args:
                raise ValueError('unexpected x operands')
        elif name == 'c':
            if len(args) != 1 or type(args[0]) not in (int, float) or not math.isfinite(args[0]):
                raise ValueError('constant syntax')
            constants.add(float(args[0]))
        else:
            if name not in OPS or len(args) != (1 if name in UNARY else 2):
                raise ValueError('operation syntax')
            if not all(type(i) is int and 0 <= i < index for i in args):
                raise ValueError('invalid DAG edge')
    cost = sum(symbols[s] for s in OPS)
    if not symbols['x'] or not cost:
        raise ValueError('missing input or operation')
    if field == 'A':
        valid = cost <= 26 and len(constants) <= 12 and sum(symbols[s] for s in UNARY) <= 2
    else:
        valid = (cost <= 22 and len(constants) <= 10 and symbols['/'] <= (2 if field == 'B' else 1)
                 and symbols['sqrt'] <= 1 and symbols['exp'] == symbols['log'] == 0)
    if not valid:
        raise ValueError(f'budget failed {field} {cost} {len(constants)} {symbols}')
    return dict(operations=cost, constants=len(constants), histogram=dict(symbols))


def vector(expr, x):
    values = []
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        for op, *args in expr['nodes']:
            if op == 'x':
                y = x
            elif op == 'c':
                y = x.dtype.type(args[0])
            else:
                y = OPS[op](*(values[i] for i in args))
            values.append(y)
    if np.ndim(y) != 1 or y.dtype != x.dtype or y.shape != x.shape:
        raise ValueError('precision or shape mismatch')
    if not np.isfinite(y).all():
        raise ValueError('nonfinite output')
    return y


def scalar(expr, x):
    values = []
    for op, *args in expr['nodes']:
        if op == 'x':
            y = x
        elif op == 'c':
            y = mp.mpf(float(args[0]))
        elif op in UNARY:
            y = getattr(mp, op)(values[args[0]])
        else:
            a, b = (values[i] for i in args)
            if op == '+':
                y = a + b
            elif op == '-':
                y = a - b
            elif op == '*':
                y = a * b
            else:
                y = a / b
        values.append(y)
    return y


def interval_checks(field, expr):
    """Sufficient interval tests with automatic differentiation for A and B.

    An indeterminate interval is bisected. If the interval budget is exhausted
    the decision requires a separate algebraic check. This is no error bound.
    """
    derivative = field != 'C'
    lower, upper = {'A': (.1, 10.), 'B': (0., math.nextafter(1., 0.)), 'C': (-8., 8.)}[field]
    stack = [(lower, upper, 0)]
    boxes = 0
    deepest = 0

    def certify(left, right):
        values = []
        for op, *args in expr['nodes']:
            if op == 'x':
                y, d = iv.mpf([left, right]), iv.mpf(1)
            elif op == 'c':
                y, d = iv.mpf(float(args[0])), iv.mpf(0)
            else:
                a, da = values[args[0]]
                if op in UNARY:
                    if op == 'sqrt':
                        if a.a < 0 or (derivative and a.a <= 0):
                            return False
                        y = iv.sqrt(a)
                        d = da/(2*y) if derivative else iv.mpf(0)
                    elif op == 'exp':
                        y = iv.exp(a)
                        d = da*y
                    else:
                        if a.a <= 0:
                            return False
                        y, d = iv.log(a), da/a
                else:
                    b, db = values[args[1]]
                    if op == '+':
                        y, d = a+b, da+db
                    elif op == '-':
                        y, d = a-b, da-db
                    elif op == '*':
                        y = a**2 if args[0] == args[1] else a*b
                        d = a*db+b*da
                    else:
                        if b.a <= 0 <= b.b:
                            return False
                        y, d = a/b, (da*b-a*db)/(b**2)
            values.append((y, d))
        return ((not derivative or d.a > 0) and (field != 'A' or y.a > 0)
                and math.isfinite(float(y.a)) and math.isfinite(float(y.b)))

    while stack and boxes < 32768:
        left, right, depth = stack.pop()
        boxes += 1
        deepest = max(deepest, depth)
        if certify(left, right):
            continue
        mid = (left+right)/2
        if not left < mid < right or depth >= 58:
            return {'closed': False, 'at': [left, right], 'boxes': boxes}
        stack.extend([(left, mid, depth+1), (mid, right, depth+1)])
    return {'closed': not stack, 'boxes': boxes, 'depth': deepest,
            'bounds': [lower, upper], 'positive_derivative': derivative and not stack}


def shape(field, expr, mesh):
    y = vector(expr, mesh)
    check = interval_checks(field, expr)
    checks = {'intervals': check}
    if field == 'A':
        checks.update(positive=bool(np.all(y > 0)), monotone=bool(np.all(np.diff(y) > 0)))
    elif field == 'B':
        with mp.workdps(150):
            delta = mp.power(2, -160)
            slope = scalar(expr, delta)/delta
            pole = scalar(expr, 1-delta)*delta
            checks.update(monotone=bool(np.all(np.diff(y) > 0)),
                          exact_zero=bool(scalar(expr, mp.zero) == 0 and y[0] == 0),
                          slope=float(slope), pole=float(pole),
                          endpoint_check=bool(max(abs(slope-3), abs(pole-1)) <= mp.mpf('1e-12')))
    else:
        residual = np.max(abs(y - vector(expr, -mesh) - mesh))
        checks.update(exact_zero=bool(scalar(expr, mp.zero) == 0 and y[mesh == 0].item() == 0),
                      symmetry_residual=float(residual), symmetry=bool(residual <= 1e-12))
    checks['sample_pass'] = all(value for value in checks.values() if type(value) is bool)
    return checks
