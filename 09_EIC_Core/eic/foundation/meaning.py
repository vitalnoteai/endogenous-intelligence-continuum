"""Place what EIC makes in BCSO, by what it does and never by its name.

Each part of a design is written as BCSO relations to the parts around it. The classes whose own links agree best are
its candidate meanings, and rivals stay listed. The links such a class has and the design does not are questions:
things BCSO says belong to that concept and nobody has yet looked at.
"""
from collections import Counter
from functools import lru_cache
from math import log

from ..ontology import load
from .systems import FIXED

AGENT, INVARIANT, NEED, STATE, VARIABLE, EFFECT = (
    "Agent", "Safety invariant", "Precondition", "System state", "State variable", "Effector")
CONSTRAINED, REQUIRES, HANDED, HAS_STATE, HAS_VARIABLE, THROUGH = (
    "BCSOR:018", "BCSOR:041", "BCSOR:058", "BCSOR:006", "BCSOR:007", "BCSOR:013")


@lru_cache(maxsize=1)
def _links():
    """For every class, the (relation, label of target) pairs it states; and how telling each pair is."""
    graph, out = load(), {}
    for k in graph.links:
        if k.relation != "is_a":
            out.setdefault(k.source, set()).add((k.relation, graph.labels.get(k.target, k.target)))
    often = Counter(pair for pairs in out.values() for pair in pairs)
    return out, {pair: log(len(out) / n) for pair, n in often.items()}, graph.labels


def signature(system, name):
    """What a move or a record that EIC added does, as BCSO relations."""
    if name in {s.name for s in system.stores}:
        gates = any(name + "[" in f for m in system.moves for f in m.needs)
        return {(HAS_VARIABLE, VARIABLE)} | ({(CONSTRAINED, INVARIANT), (REQUIRES, NEED)} if gates else set())
    if name in dict(system.sizes):
        return set()
    m = system.move(name)
    out = {(HAS_STATE, STATE)} if m.sets else set()
    if len(m.by) > 1:
        out.add((HANDED, AGENT))
    if m.needs:
        out.add((REQUIRES, NEED))
    return out


def meanings(system, name, most=3):
    """The BCSO classes that behave most like this part, best first, with the share of its links they account for."""
    links, weight, labels = _links()
    mine = signature(system, name)
    total = sum(weight.get(p, 0) for p in mine) or 1
    scored = []
    for c, pairs in links.items():
        shared = sum(weight[p] for p in mine & pairs)
        if shared:
            scored.append((shared / total, -len(pairs), c))
    scored.sort(reverse=True)
    return [dict(id=c, label=labels[c], share=round(s, 2)) for s, _, c in scored[:most]]


def questions(system, name):
    """What the best-fitting class is linked to that this part says nothing about."""
    found = meanings(system, name, 1)
    if not found:
        return []
    links, _, _ = _links()
    return sorted(links[found[0]["id"]] - signature(system, name))
