"""Ask of a finished design what BCSO says belongs to its new parts and nobody has looked at yet, and try it.

Each relation that the closest BCSO class states and the new part does not account for becomes something that may happen
at any time, and the design is followed again with it. What a relation turns into is fixed here, once for each relation
and for no class in particular: uncertainty is an effect that arrives in part, delay is one that arrives late, a
disturbance is a record that falls back to how it began, a hazard is one member's records in another's hands.
"""
from dataclasses import replace
from itertools import product

from .explore import Engine, TooLarge
from .meaning import meanings, questions
from .systems import BOOL, NOBODY, Move, Store, reference, tree

UNCERTAIN, HAZARD, DELAY, DISTURBED = "BCSOR:032", "BCSOR:098", "BCSOR:071", "BCSOR:019"


def happenings(system, more=()):
    """(relation, what may happen in words, the move for it, who must differ) for every open question that can be tried."""
    for s in system.stores:
        if s.name in system.made and isinstance(s.held, int) and DISTURBED in {r for r, _ in questions(system, s.name, more)}:
            params = tuple((f"p{i}", k) for i, k in enumerate(s.index))
            entry = f"{s.name}[{','.join(p for p, _ in params)}]"
            for to in {repr(s.begins(w)) for w in product(*(range(dict(system.sizes)[k]) for k in s.index))} & {"True", "False", "None"}:
                yield DISTURBED, f"what is kept in {s.name} is lost and reads {to}", Move(f"lost_{s.name}_{to}", params, (), (), ((entry, to),), (), False), ()
    for m in [x for x in system.moves if x.name in system.made or {x.kinds[p] for p in x.by} & set(system.made)]:
        asked = {r for r, _ in questions(system, m.name, more)}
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
    """What each happening does to the limits, and whether it can leave a purpose unreachable that was reachable."""
    out = []
    for relation, says, move, apart in happenings(system, more):
        if relation == DELAY:
            out.append(_late(system, says, move))
            continue
        moved = replace(system, moves=system.moves + (move,))
        if apart:            # the two halves need different members, as the whole move did
            moved = replace(moved, moves=system.moves + (replace(move, copies=()),))
        found = dict(relation=relation, says=says)
        try:
            broken = _breach(Engine(moved), move.name, apart)
            found["keeps"] = broken is None
            if broken:
                found["breaks"] = broken.limit
                found["how"] = [s[0] for s in broken.steps]
            else:
                found["costs"] = _stranded(moved, move, apart)
        except TooLarge:
            found["keeps"] = None
        out.append(found)
    return out


def _late(system, says, m):
    """The move in two parts: each side in turn acts first, and the rest arrives at any later time, or not yet."""
    found = dict(relation=DELAY, says=says, keeps=True)
    for first in m.by:
        now = tuple(s for s in m.sets if _holder(system, s[0]) == first)
        then = tuple(s for s in m.sets if s not in now)
        if not now or not then or any("[" in to for _, to in then):
            continue                       # one side has no part in it, or the rest would be worked out from what has changed since
        way = Store("on_its_way", tuple(k for _, k in m.params), BOOL, NOBODY)
        entry = f"on_its_way[{','.join(p for p, _ in m.params)}]"
        moves = tuple(replace(m, sets=(*now, (entry, "True"))) if x is m else x for x in system.moves)
        slow = replace(system, stores=system.stores + (way,), moves=moves + (
            Move("arrives", m.params, (), (entry,), (*then, (entry, "False")), (), False, True),))
        try:
            broken = Engine(slow).breach()
        except TooLarge:
            return found | dict(keeps=None)
        if broken:
            return found | dict(keeps=False, breaks=broken.limit, how=[s[0] for s in broken.steps])
    return found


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
    """Purposes that can be reached just before the happening and never again after it."""
    e = Engine(system)
    _apart(e, move.name, apart)
    e.breach(keep=True)
    lost, looked = set(), 0
    for s in list(e.reached):
        for i, t in e.after(s):
            if e.calls[i][0].name != move.name or looked > 60:
                continue
            looked += 1
            lost |= set(_reach(e, s)) - set(_reach(e, t))
    return sorted({name for name, _ in lost})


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
