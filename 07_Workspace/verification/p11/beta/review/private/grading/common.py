"""Inspection-only JSON and bounded integer grammar, independent of the candidate."""
import json
import math
import operator
from pathlib import Path


def need(condition, msg):
    if not condition:
        raise ValueError(msg)


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True)+'\n').encode('utf-8')


def _unique(items):
    out = {}
    for key, value in items:
        need(key not in out, 'duplicate field')
        out[key] = value
    return out


def _real(token):
    val = float(token)
    need(math.isfinite(val), 'nonfinite number')
    return val


def decode(source):
    return json.loads(source, object_pairs_hook=_unique, parse_float=_real, parse_constant=_real)


def load(path):
    return decode(Path(path).read_text(encoding='utf-8-sig'))


def keys(obj, *fields):
    return type(obj) is dict and set(obj) == set(fields)


def ints(obj, length):
    return type(obj) is list and len(obj) == length and all(type(k) is int for k in obj)


def assessment(checks, detail=None):
    need(checks and all(type(v) is bool for v in checks.values()), 'malformed grade')
    failed = [k for k, passed in checks.items() if not passed]
    return {'pass': not failed, 'checks': checks, 'failed': failed, 'detail': detail or {}}


ops = {'+': operator.add, '-': operator.sub, '*': operator.mul, 'min': min, 'max': max,
       '//': operator.floordiv, '%': operator.mod, '<': lambda a,b: int(a < b),
       '==': lambda a,b: int(a == b), 'abs': abs, 'if': lambda c,a,b: a if c else b}
arity = {op: (3 if op == 'if' else 1 if op == 'abs' else 2) for op in ops}


def integer_program(tree, width):
    """Build a data-only postfix sequence and return a bounded evaluator."""
    need(1 <= width <= 5, 'width')
    variables = {'x'+str(i): i for i in range(width)}
    steps = []
    nodes = 0

    def read(node, depth):
        nonlocal nodes
        nodes += 1
        need(nodes <= 128 and depth <= 24, 'oversize expression')
        if type(node) is int:
            need(-4 <= node <= 4, 'out-of-range constant')
            steps.append(('const', node))
        elif type(node) is str:
            need(node in variables, 'unknown feature')
            steps.append(('var', variables[node]))
        else:
            need(type(node) is list and len(node) in (2,3,4), 'expected prefix expression')
            op = node[0]
            need(type(op) is str and op in ops, 'unknown operation')
            need(len(node) == 1+arity[op], 'wrong arity')
            for child in node[1:]:
                read(child, depth+1)
            steps.append(('op', op))

    read(tree, 1)

    def apply(row):
        need(ints(row, width), 'bad row shape or type')
        stack = []
        for kind, val in steps:
            if kind == 'const':
                result = val
            elif kind == 'var':
                result = row[val]
            else:
                n = arity[val]
                args = stack[-n:]
                del stack[-n:]
                result = ops[val](*args)
            need(type(result) is int and abs(result) <= 100000000, 'out-of-range intermediate')
            stack.append(result)
        need(len(stack) == 1, 'stack imbalance')
        return stack[0]

    return apply


def score_structure(task, key, obj):
    data = task['data']
    train, test, probes = data['train'], data['test'], key['probes']
    expected = key['outputs']
    checks = {'answer_shape': keys(obj, 'program', 'predictions')}
    pred = obj.get('predictions') if type(obj) is dict else None
    checks['integer_predictions'] = ints(pred, len(test))
    checks['predictions_correct'] = checks['integer_predictions'] and pred == expected
    detail = {}
    if checks['integer_predictions']:
        detail['claimed_test_matches'] = sum(a == b for a,b in zip(expected, pred))
    apply = None
    try:
        apply = integer_program(obj.get('program') if type(obj) is dict else None, len(test[0]))
    except ValueError as exc:
        detail['program_error'] = str(exc)
    checks['program_syntax'] = apply is not None
    for group, cases in [('training', train), ('test', [x+[y] for x,y in zip(test, expected)]),
                         ('private', probes)]:
        generated = []
        for case in cases:
            try:
                generated.append(None if apply is None else apply(case[:-1]))
            except (ValueError, ArithmeticError) as exc:
                generated.append(None)
                detail.setdefault('program_error', str(exc))
        correct = sum(a == b[-1] for a,b in zip(generated, cases))
        checks['program_'+group] = correct == len(cases)
        if group == 'test':
            checks['program_matches_claims'] = checks['integer_predictions'] and generated == pred
        detail[group] = {'correct':correct, 'total':len(cases)}
    return assessment(checks, detail)
