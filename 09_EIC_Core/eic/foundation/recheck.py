"""A second way to the same verdict, sharing no evaluation or search code with explore.py.

It keeps the state as named entries, reads formulas straight from their text each time and walks depth first, so a
fault in the compiled engine is unlikely to be repeated here.
"""
import ast
from itertools import product

from .systems import FIXED


def _value(node, names, state):
    match node:
        case ast.Constant():
            return node.value
        case ast.Name():
            return names[node.id]
        case ast.Subscript():
            inner = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
            return state[(node.value.id,) + tuple(names[p.id] for p in inner)]
        case ast.UnaryOp():
            return not _value(node.operand, names, state)
        case ast.BoolOp(op=ast.And()):
            return all(_value(v, names, state) for v in node.values)
        case ast.BoolOp():
            return any(_value(v, names, state) for v in node.values)
        case ast.Compare():
            same = _value(node.left, names, state) == _value(node.comparators[0], names, state)
            return same if isinstance(node.ops[0], ast.Eq) else not same
    raise TypeError(ast.dump(node))


def _read(text):
    return ast.parse(text, mode="eval").body


def _fill(params, sizes):
    return [dict(zip([p for p, _ in params], v)) for v in product(*[range(sizes[k]) for _, k in params])]


def _next(system, sizes, state, only=None, happenings=True):
    kinds = {s.name: s for s in system.stores}
    for m in system.moves:
        if not m.by and not happenings:
            continue
        of = dict(m.params)
        for a in _fill(m.params, sizes):
            who = [(of[p], a[p]) for p in m.by]
            if len(set(who)) != len(who) or m.copies and a[m.copies[0]] == a[m.copies[1]]:
                continue
            if only is not None and any(w not in only for w in who):
                continue
            if not all(_value(_read(f), a, state) for f in m.needs):
                continue
            new = dict(state)
            if m.copies:
                kind, giver, taker = of[m.copies[0]], a[m.copies[0]], a[m.copies[1]]
                for key in state:
                    s = kinds[key[0]]
                    if s.held != FIXED and s.index[s.held] == kind and key[1 + s.held] == taker:
                        source = list(key)
                        source[1 + s.held] = giver
                        new[key] = state[tuple(source)]
            for where, f in m.sets:
                node = _read(where)
                inner = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
                new[(node.value.id,) + tuple(a[p.id] for p in inner)] = _value(_read(f), a, state)
            yield new


def _walk(system, sizes, only=None, happenings=True, most=40000):
    start = {}
    for s in system.stores:
        for where in product(*[range(sizes[k]) for k in s.index]):
            holder = where[0 if s.held == FIXED else s.held]
            start[(s.name,) + where] = {"empty": False if s.value == "bool" else None, "all": True, "first": 0,
                                        "one": holder == 0}[s.start]
    stack, met = [start], {tuple(start.values())}
    while stack:
        state = stack.pop()
        yield state
        for new in _next(system, sizes, state, only, happenings):
            key = tuple(new.values())
            if key not in met:
                if len(met) >= most:
                    raise OverflowError("too many situations for the second check")
                met.add(key)
                stack.append(new)


def recheck(system, sizes=None):
    """Which limits and purposes hold, how many situations were looked at, and whether the check was complete."""
    sizes = dict(sizes or system.sizes)
    broken, looked = set(), 0
    try:
        for state in _walk(system, sizes):
            looked += 1
            for x in system.limits:
                if not all(_value(_read(x.holds), a, state) for a in _fill(x.params, sizes)):
                    broken.add(x.name)
        lost = set()
        for p in system.purposes:
            kinds = dict(p.each + p.some)
            for a in _fill(p.each, sizes):
                if not any(_value(_read(p.reach), {**a, **b}, state) for b in _fill(p.some, sizes)
                           for state in _walk(system, sizes, None if p.alone is None else
                                              [(kinds[x], {**a, **b}[x]) for x in p.alone], False)):
                    lost.add(p.name)
        return dict(complete=True, looked=looked, broken=sorted(broken), lost=sorted(lost), sizes=sizes)
    except OverflowError as e:
        return dict(complete=False, looked=looked, broken=sorted(broken), lost=[], sizes=sizes, why=str(e))
