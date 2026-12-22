"""A second way to the same verdict, sharing no evaluation or search code with explore.py.

It keeps the state as named entries, reads formulas straight from their text each time and walks depth first, so a
fault in the compiled engine is unlikely to be repeated here.
"""
import ast
from dataclasses import replace
from itertools import product

from .systems import FIXED, NOBODY, top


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
            a, b = _value(node.left, names, state), _value(node.comparators[0], names, state)
            match node.ops[0]:
                case ast.Eq():
                    return a == b
                case ast.NotEq():
                    return a != b
                case ast.Lt():
                    return a < b
                case ast.LtE():
                    return a <= b
                case ast.Gt():
                    return a > b
                case ast.GtE():
                    return a >= b
        case ast.BinOp():
            a, b = _value(node.left, names, state), _value(node.right, names, state)
            return a + b if isinstance(node.op, ast.Add) else a - b
    raise TypeError(ast.dump(node))


def _read(text):
    return ast.parse(text, mode="eval").body


def _fill(params, sizes):
    return [dict(zip([p for p, _ in params], v)) for v in product(*[range(sizes[k]) for _, k in params])]


def _next(system, sizes, state, only=None, happenings=True):
    kinds = {s.name: s for s in system.stores}
    for m in system.moves:
        if not m.by and not m.sure and not happenings:
            continue
        if m.ticks:
            busy = any(True for u in system.urgent for _ in _next(_only(system, u), sizes, state))
            new = {k: v if not kinds[k[0]].runs else min(v + 1, top(kinds[k[0]].value)) if kinds[k[0]].runs == "up" else max(v - 1, 0)
                   for k, v in state.items()}
            if not busy and new != state:
                yield new
            continue
        of = dict(m.params)
        for a in _fill(m.params, sizes):
            who = [(of[p], a[p]) for p in (m.by or m.apart)]
            if len(set(who)) != len(who) or m.copies and a[m.copies[0]] == a[m.copies[1]]:
                continue
            if only is not None and m.by and any(w not in only for w in who):
                continue
            if not all(_value(_read(f), a, state) for f in m.needs):
                continue
            new = dict(state)
            if m.copies:
                kind, giver, taker = of[m.copies[0]], a[m.copies[0]], a[m.copies[1]]
                for key in state:
                    s = kinds[key[0]]
                    if isinstance(s.held, int) and s.index[s.held] == kind and key[1 + s.held] == taker:
                        source = list(key)
                        source[1 + s.held] = giver
                        new[key] = state[tuple(source)]
            for where, f in m.sets:
                node = _read(where)
                inner = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
                new[(node.value.id,) + tuple(a[p.id] for p in inner)] = _value(_read(f), a, state)
            if all(top(kinds[k[0]].value) is None or 0 <= v <= top(kinds[k[0]].value) for k, v in new.items()):
                yield new


def _walk(system, sizes, only=None, happenings=True, most=40000):
    start = {}
    for s in system.stores:
        for where in product(*[range(sizes[k]) for k in s.index]):
            if top(s.value) is not None:
                first = s.start if type(s.start) is int else 0
            elif str(s.start).startswith("at:"):
                first = where[int(s.start[3:])] == 0
            else:
                first = {"empty": False if s.value == "bool" else None, "all": True, "first": 0}[s.start]
            start[(s.name,) + where] = first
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


def _lasts(system, sizes, p):
    """Whether the purpose can still come about from every situation, by crossing off those that can until none is added."""
    states = list(_walk(system, sizes))
    follow = {tuple(s.values()): [tuple(n.values()) for n in _next(system, sizes, s, None, False)] for s in states}
    for a in _fill(p.each, sizes):
        fine = {tuple(s.values()) for s in states if any(_value(_read(p.reach), {**a, **b}, s) for b in _fill(p.some, sizes))}
        while True:
            more = {s for s, after in follow.items() if s not in fine and any(n in fine for n in after)}
            if not more:
                break
            fine |= more
        if len(fine) < len(states):
            return False
    return True


def _circles(system, sizes):
    """Whether what is done at once could go on for ever without time passing: follow it from every situation and look for a return."""
    urgent, clear = [_only(system, m) for m in system.urgent], set()

    def follow(state, on):
        key = tuple(state.values())
        if key in on:
            return True
        if key in clear:
            return False
        found = any(follow(new, on | {key}) for one in urgent for new in _next(one, sizes, state))
        clear.add(key)
        return found
    try:
        return any(follow(s, frozenset()) for s in _walk(system, sizes))
    except RecursionError:
        raise OverflowError("too long a chain of things done at once for the second check") from None


def _only(system, move):
    return replace(system, moves=(move,), stores=tuple(replace(s, runs="") for s in system.stores), keep=(), stands=())


def recheck(system, sizes=None):
    """Which limits and purposes hold, how many situations were looked at, and whether the check was complete.

    A system too large to follow whole is followed in the parts that have nothing to do with each other.
    """
    whole = _recheck(system, sizes)
    parts = [] if whole["complete"] else _separate(system)
    if len(parts) < 2:
        return whole
    each = [_recheck(p, sizes) for p in parts]
    out = dict(complete=all(x["complete"] for x in each), looked=whole["looked"] + sum(x["looked"] for x in each),
               broken=sorted({b for x in each for b in x["broken"]}), lost=sorted({b for x in each for b in x["lost"]}), sizes=whole["sizes"], parts=len(parts))
    return out if out["complete"] else out | dict(why=whole["why"])


def _separate(system):
    """The parts that share no record, found by reading which records each thing names. Only for systems without time or copies."""
    if any(m.ticks or m.copies for m in system.moves):
        return []
    names = {s.name for s in system.stores}
    named = lambda *texts: {n.id for t in texts for n in ast.walk(_read(t)) if isinstance(n, ast.Name) and n.id in names}
    about = {("move", m.name): named(*m.needs, *(t for pair in m.sets for t in pair)) for m in system.moves}
    about |= {("limit", x.name): named(x.holds) for x in system.limits} | {("purpose", p.name): named(p.reach) for p in system.purposes}
    groups = [{n} for n in names]
    for used in about.values():
        if not used:
            return []
        meet = [g for g in groups if g & used]
        groups = [g for g in groups if not g & used] + [set().union(*meet)]
    inside = lambda what, xs, g: tuple(x for x in xs if about[what, x.name] <= g)
    return [replace(system, stores=tuple(s for s in system.stores if s.name in g), moves=inside("move", system.moves, g), limits=inside("limit", system.limits, g),
                    purposes=inside("purpose", system.purposes, g), keep=tuple(k for k in system.keep if about["move", k] <= g)) for g in groups]


def _recheck(system, sizes=None):
    sizes = dict(sizes or system.sizes)
    broken, looked = set(), 0
    try:
        for state in _walk(system, sizes):
            looked += 1
            for x in system.limits:
                if not all(_value(_read(x.holds), a, state) for a in _fill(x.params, sizes)):
                    broken.add(x.name)
        if any(m.ticks for m in system.moves) and _circles(system, sizes):
            broken.add("time goes on")
        lost = set()
        for p in system.purposes:
            kinds = dict(p.each + p.some)
            if p.always:
                if not _lasts(system, sizes, p):
                    lost.add(p.name)
                continue
            for a in _fill(p.each, sizes):
                if not any(_value(_read(p.reach), {**a, **b}, state) for b in _fill(p.some, sizes)
                           for state in _walk(system, sizes, None if p.alone is None else
                                              [(kinds[x], {**a, **b}[x]) for x in p.alone], False)):
                    lost.add(p.name)
        for m in system.moves:                          # a move that must not become useless has to be possible somewhere
            if m.name in system.keep:
                one = _only(system, m)
                if not any(True for state in _walk(system, sizes, None, False) for _ in _next(one, sizes, state)):
                    lost.add(m.name)
        return dict(complete=True, looked=looked, broken=sorted(broken), lost=sorted(lost), sizes=sizes)
    except OverflowError as e:
        return dict(complete=False, looked=looked, broken=sorted(broken), lost=[], sizes=sizes, why=str(e))
