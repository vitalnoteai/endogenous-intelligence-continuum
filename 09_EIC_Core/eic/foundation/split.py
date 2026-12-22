"""Which parts of a system have nothing to do with each other."""
from dataclasses import replace

from .systems import FIXED, NOBODY, TICK, references, tree


def _reads(*formulas):
    return {name for f in formulas for name, _ in references(tree(f))}


def _touched(system, move):
    out = _reads(*move.needs, *(x for pair in move.sets for x in pair))
    if move.copies:
        kind = move.kinds[move.copies[0]]
        out |= {s.name for s in system.stores if s.held not in (FIXED, NOBODY) and s.index[s.held] == kind}
    return out


def pieces(system):
    """The systems this one falls into: no record is touched, or spoken of, in two of them.

    What holds in every situation of each piece holds in every situation of the whole, since a situation of the whole is one
    of each piece side by side, and a move in one changes nothing in another. Things done at once are the exception: time
    waits for them, whatever piece they are in, so a system that has them is left whole.
    """
    group = {s.name: s.name for s in system.stores}

    def top(x):
        while group[x] != x:
            x = group[x]
        return x
    moves = [m for m in system.moves if m != TICK]
    about = [(m, _touched(system, m)) for m in moves] + [(x, _reads(x.holds)) for x in system.limits] + [(p, _reads(p.reach)) for p in system.purposes]
    for _, names in about:
        names = sorted(names)
        for a, b in zip(names, names[1:]):
            group[top(a)] = top(b)
    if len(system.stores) < 2 or system.urgent and TICK in system.moves or any(not names for _, names in about):                     # something speaks of nothing: it cannot be told where it belongs
        return [system]
    out = []
    for root in dict.fromkeys(top(s.name) for s in system.stores):
        mine = lambda xs: tuple(x for x in xs if top(next(iter(next(n for y, n in about if y is x)))) == root)
        its = mine(moves)
        stores = tuple(s for s in system.stores if top(s.name) == root)
        its += (TICK,) if TICK in system.moves and any(s.runs for s in stores) else ()
        names = {m.name for m in its}
        out.append(replace(system, stores=stores, moves=its, limits=mine(system.limits), purposes=mine(system.purposes),
                           keep=tuple(k for k in system.keep if k in names)))
    return out
