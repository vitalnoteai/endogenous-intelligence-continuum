"""Ask of a finished design what BCSO says belongs to its new parts and nobody has looked at yet, and try it.

A handoff has uncertainty: it can be lost half way. It has a hazard: what one member holds can end up in another's
hands. Each of these becomes something that may happen at any time, and the design is followed again with it.
"""
from dataclasses import replace

from .explore import Engine, TooLarge
from .meaning import meanings, questions
from .systems import Move, reference, tree

UNCERTAIN, HAZARD = "BCSOR:032", "BCSOR:098"


def happenings(system):
    """(relation, what may happen in words, the move for it) for every open question that can be tried."""
    for m in [x for x in system.moves if x.name in system.made or {x.kinds[p] for p in x.by} & set(system.made)]:
        asked = {r for r, _ in questions(system, m.name)}
        if UNCERTAIN in asked and len(m.by) > 1:
            for dropped in m.by:
                kept = tuple(s for s in m.sets if _holder(system, s[0]) != dropped)
                if kept and len(kept) < len(m.sets):
                    yield UNCERTAIN, f"{m.name} takes effect for everyone except {dropped}", \
                        Move(f"{m.name}_without_{dropped}", m.params, (), m.needs, kept, (), False), m.by
        if HAZARD in asked:
            for kind in {s.index[s.held] for s in system.stores if s.name in system.made and isinstance(s.held, int)}:
                yield HAZARD, f"everything one {kind} holds is copied to another {kind}", \
                    Move(f"copied_{kind}", (("a", kind), ("b", kind)), (), (), (), ("a", "b"), False), ()


def _holder(system, entry):
    name, where = reference(tree(entry))
    held = system.store(name).held
    return where[held] if isinstance(held, int) else None


def probe(system):
    """What each happening does to the limits, and whether it can leave a purpose unreachable that was reachable."""
    out = []
    for relation, says, move, apart in happenings(system):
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
    e.breach()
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


def described(system):
    """Each part EIC added, with the BCSO classes it behaves like."""
    return {name: meanings(system, name) for name in system.made if name not in dict(system.sizes)}
