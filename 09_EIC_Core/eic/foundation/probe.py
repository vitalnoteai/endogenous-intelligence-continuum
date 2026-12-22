"""Ask of a finished design what BCSO says belongs to its new parts and nobody has looked at yet, and try it.

Each relation that the closest BCSO class states and the new part does not account for becomes something that may happen
at any time, and the design is followed again with it. What a relation turns into is fixed here, once for each relation
and for no class in particular: uncertainty is an effect that arrives in part, delay is one that arrives late, a
disturbance is a record that falls back to how it began, a hazard is one member's records in another's hands.
"""
from dataclasses import replace
from functools import lru_cache
from itertools import product

from ..ontology import Link

from .explore import Engine, TooLarge
from . import uses
from .binding import bind
from .meaning import meanings, questions
from .systems import BOOL, NOBODY, Move, Store, references, reference, tree

MOST = 60            # situations looked at for whether a happening strands anybody
UNCERTAIN, HAZARD, DELAY, DISTURBED = "BCSOR:032", "BCSOR:098", "BCSOR:071", "BCSOR:019"


def asked_of(system, name, more=()):
    """The risks worth trying for one part. By parts: those its likely classes state more often than classes do on the whole."""
    if uses.by(uses.CHECKS) == "all":
        return {UNCERTAIN, HAZARD, DELAY, DISTURBED}
    if uses.by(uses.CHECKS) == "pool":
        return {r for r, _ in questions(system, name, more)}
    b = _bound(system, uses.graph(uses.CHECKS))
    v, read, out = b.odds[name][:-1], b.reading, set()
    for r in (UNCERTAIN, HAZARD, DELAY, DISTURBED):
        states = sorted({read.at[k.source] for k in (*read.graph.links, *(Link(*x) for x in more)) if k.relation == r and k.source in read.at})
        if states and v[states].sum() / v.sum() > len(states) / len(read.ids):
            out.add(r)
    return out


@lru_cache(maxsize=8)
def _bound(system, graph):
    return bind(system, (), graph)


def happenings(system, more=()):
    """(relation, what may happen in words, the move for it, who must differ) for every open question that can be tried."""
    for s in system.stores:
        if s.name in system.made and isinstance(s.held, int) and DISTURBED in asked_of(system, s.name, more):
            params = tuple((f"p{i}", k) for i, k in enumerate(s.index))
            entry = f"{s.name}[{','.join(p for p, _ in params)}]"
            for to in {repr(s.begins(w)) for w in product(*(range(dict(system.sizes)[k]) for k in s.index))} & {"True", "False", "None"}:
                yield DISTURBED, f"what is kept in {s.name} is lost and reads {to}", Move(f"lost_{s.name}_{to}", params, (), (), ((entry, to),), (), False), ()
    for m in [x for x in system.moves if x.name in system.made or {x.kinds[p] for p in x.by} & set(system.made)]:
        asked = asked_of(system, m.name, more)
        if UNCERTAIN in asked and len(m.by) > 1:
            for dropped in m.by:
                kept = tuple(s for s in m.sets if _holder(system, s[0]) != dropped)
                if kept and len(kept) < len(m.sets):
                    yield UNCERTAIN, f"{m.name} takes effect for everyone except {dropped}", \
                        Move(f"{m.name}_without_{dropped}", m.params, (), m.needs, kept, (), False), m.by
        if DELAY in asked and len(m.by) > 1:
            yield DELAY, f"{m.name} takes effect for one side first and for the other later", m, m.by
        if HAZARD in asked:
            for kind in {s.index[s.held] for s in system.stores if s.name in system.made and isinstance(s.held, int)}:
                yield HAZARD, f"everything one {kind} holds is copied to another {kind}", \
                    Move(f"copied_{kind}", (("a", kind), ("b", kind)), (), (), (), ("a", "b"), False), ()


def _holder(system, entry):
    name, where = reference(tree(entry))
    held = system.store(name).held
    return where[held] if isinstance(held, int) else None


def probe(system, more=()):
    """What each happening does to the limits, and whether it can leave a purpose unreachable that was reachable.

    Each report says how many variants the question needs and how many were followed to the end. `keeps` is False as soon
    as one breaks a limit, True only when all of them were followed, and None with a `reason` in every other case.
    """
    out = []
    for relation, says, move, apart in happenings(system, more):
        if relation == DELAY:
            out.append(_late(system, says, move))
            continue
        moved = replace(system, moves=system.moves + (move,))
        if apart:            # the two halves need different members, as the whole move did
            moved = replace(moved, moves=system.moves + (replace(move, copies=()),))
        found = dict(relation=relation, says=says, required=1, completed=0, keeps=None)
        try:
            broken = _breach(Engine(moved), move.name, apart)
            found |= dict(completed=1, keeps=broken is None)
            if broken:
                found["breaks"] = broken.limit
                found["how"] = [s[0] for s in broken.steps]
            else:
                found["costs"], found["all_costs_seen"] = _stranded(moved, move, apart)
        except TooLarge:
            found |= dict(reason=UNFINISHED) if found["keeps"] is None else dict(costs=[], all_costs_seen=False)
        out.append(found)
    return out


UNFINISHED = "there are too many situations to follow them all"


def settled(report):
    """Whether the question was answered: something broke, everything it needs was followed, or it does not arise."""
    return report["keeps"] is not None or report.get("applies") is False


def _late(system, says, m):
    """The move in two parts: each side in turn acts first, and the rest arrives at any later time, or not yet.

    What the late side will be told is worked out when the move is made, from how things stood then, and travels as it is.
    """
    sides = [(first, tuple(s for s in m.sets if _holder(system, s[0]) == first)) for first in m.by]
    sides = [(first, now, tuple(s for s in m.sets if s not in now)) for first, now in sides if now and len(now) < len(m.sets)]
    found = dict(relation=DELAY, says=says, required=len(sides), completed=0, keeps=None, orderings=[])
    if not sides:
        return found | dict(completed_orderings=0, applies=False, reason="no side has a part of its own that could come first")
    for first, now, then in sides:
        look = dict(first=first, later=[t for t, _ in then])
        found["orderings"].append(look)
        slow, way, sent = _slowed(system, m, now, then)
        engine = Engine(slow)
        try:
            broken = engine.breach(keep=True)
        except TooLarge:
            look["reason"] = UNFINISHED
            continue
        if broken:
            return found | dict(completed_orderings=found["completed"], keeps=False, breaks=broken.limit, how=[s[0] for s in broken.steps])
        if _overtaken(engine, m, way, sent):
            look["reason"] = "the same members can send something else before the first has arrived, and which counts is not described"
            continue
        found["completed"] += 1
    found["completed_orderings"] = found["completed"]
    if found["completed"] == len(sides):
        return found | dict(keeps=True)
    return found | dict(reason="; ".join(dict.fromkeys(x["reason"] for x in found["orderings"] if "reason" in x)))


def _slowed(system, m, now, then):
    """The system with this move cut in two, and what is on its way between the halves kept in records nobody holds."""
    names, kinds = ",".join(p for p, _ in m.params), tuple(k for _, k in m.params)
    taken = {s.name for s in system.stores}

    def free(name):
        while name in taken:
            name += "_"
        taken.add(name)
        return name
    way = free("on_its_way")
    stores, sent, arrives, clear = [Store(way, kinds, BOOL, NOBODY)], [], [], []
    for target, to in then:
        node = tree(to)
        if not references(node) and to in ("True", "False", "None", *(p for p, _ in m.params)) or to.lstrip("-").isdigit():
            arrives.append((target, to))             # it is the same whenever it arrives
            continue
        s = system.store(reference(tree(target))[0])
        kept = free("sent_" + s.name)
        empty = "0" if s.start is not None and type(s.start) is int or ".." in str(s.value) else "False" if s.value == BOOL else "None"
        stores.append(Store(kept, kinds, s.value, NOBODY))
        sent.append((f"{kept}[{names}]", to))
        arrives.append((target, f"{kept}[{names}]"))
        clear.append((f"{kept}[{names}]", empty))
    entry = f"{way}[{names}]"
    moves = tuple(replace(m, sets=(*now, *sent, (entry, "True"))) if x is m else x for x in system.moves)
    arrival = Move(free("arrives"), m.params, (), (entry,), (*arrives, *clear, (entry, "False")), (), False, True)
    return replace(system, stores=system.stores + tuple(stores), moves=moves + (arrival,)), way, [k.split("[")[0] for k, _ in sent]


def _overtaken(engine, m, way, sent):
    """Whether something is sent again, with another content, while the first is still on its way."""
    if not sent:
        return False
    slots = {}
    for i, (move, a) in enumerate(engine.calls):
        if move.name == m.name:
            at = tuple(a[p] for p, _ in m.params)
            slots[i] = engine.slot[way, at], [engine.slot[s, at] for s in sent]
    for s in engine.reached:
        if any(s[flag] for flag, _ in slots.values()):
            for i, t in engine.after(s):
                if i in slots and s[slots[i][0]] and any(s[k] != t[k] for k in slots[i][1]):
                    return True
    return False


def _breach(engine, name, apart):
    _apart(engine, name, apart)
    return engine.breach()


def _apart(engine, move, names):
    """A half-finished joint move still involves different members, though nobody is recorded as making it."""
    if not names:
        return
    whole = engine.after

    def after(s):
        return [(i, t) for i, t in whole(s) if engine.calls[i][0].name != move or len({engine.calls[i][1][n] for n in names}) == len(names)]
    engine.after = after


def _stranded(system, move, apart):
    """Purposes that can be reached just before the happening and never again after it, and whether every such moment was looked at."""
    e = Engine(system)
    _apart(e, move.name, apart)
    e.breach(keep=True)
    lost, looked = set(), 0
    for s in list(e.reached):
        for i, t in e.after(s):
            if e.calls[i][0].name != move.name:
                continue
            looked += 1
            if looked > MOST:
                return sorted({name for name, _ in lost}), False
            lost |= set(_reach(e, s)) - set(_reach(e, t))
    return sorted({name for name, _ in lost}), True


def _reach(engine, s):
    """The purposes, with the members they are for, that can still come about from here."""
    from .systems import members
    found, queue = {s}, [s]
    while queue:
        for i, t in engine.after(queue.pop()):
            if engine.calls[i][0].counted and t not in found:
                found.add(t)
                queue.append(t)
    out = []
    for p in engine.system.purposes:
        for a in members(engine.system.sizes, p.each):
            tests = [engine.test(p.reach, {**a, **b}) for b in members(engine.system.sizes, p.some)]
            if any(t(x) for t in tests for x in found):
                out.append((p.name, tuple(a.items())))
    return out


def described(system, more=()):
    """Each part EIC added, with the BCSO classes it behaves like."""
    return {name: meanings(system, name, more=more) for name in system.made if name not in dict(system.sizes)}
