"""Place what EIC makes in BCSO, by what it does and never by its name.

Each part of a design is written as BCSO relations to the parts around it. The classes whose own links agree best are
its candidate meanings, and rivals stay listed. The links such a class has and the design does not are questions:
things BCSO says belong to that concept and nobody has yet looked at.
"""
from collections import Counter
from functools import lru_cache
from math import log

from . import uses
from .systems import FIXED

AGENT, INVARIANT, NEED, STATE, VARIABLE, EFFECT = (
    "Agent", "Safety invariant", "Precondition", "System state", "State variable", "Effector")
CONSTRAINED, REQUIRES, HANDED, HAS_STATE, HAS_VARIABLE, THROUGH = (
    "BCSOR:018", "BCSOR:041", "BCSOR:058", "BCSOR:006", "BCSOR:007", "BCSOR:013")

DRAWN, FILLED = "BCSOR:015", "BCSOR:017"                       # consumes; replenishes
FLOW = 3.0                                                     # what being used that way weighs, about one telling link


def _links():
    return _links_in(uses.graph(uses.CHECKS))


@lru_cache(maxsize=8)
def _links_in(graph):
    """For every class, the (relation, label of target) pairs it states; and how telling each pair is."""
    out = {}
    for k in graph.links:
        if k.relation != "is_a":
            out.setdefault(k.source, set()).add((k.relation, graph.labels.get(k.target, k.target)))
    often = Counter(pair for pairs in out.values() for pair in pairs)
    return out, {pair: log(len(out) / n) for pair, n in often.items()}, graph.labels


def _flows():
    return _flows_in(uses.graph(uses.CHECKS))


@lru_cache(maxsize=8)
def _flows_in(graph):
    """The classes each relation is stated towards: what BCSO says is drawn on, and what it says is filled again."""
    out = {DRAWN: Counter(), FILLED: Counter()}
    for k in graph.links:
        if k.relation in out:
            out[k.relation][k.target] += 1
    return out


def flows(system, name):
    """How an amount is used: drawn on, filled again, or both."""
    changes = [to for m in system.moves for entry, to in m.sets if entry.startswith(name + "[")]
    return {r for r, sign in ((DRAWN, " - "), (FILLED, " + ")) if any(sign in to for to in changes)}


def _with(links, more):
    """BCSO with the links the owner approved for this project. BCSO itself is not touched."""
    if not more:
        return links
    links, labels = dict(links), _links()[2]
    for source, relation, target in more:
        links[source] = links.get(source, set()) | {(relation, labels.get(target, target))}
    return links


def unstated(system, more=()):
    """Links a design shows between the classes its new parts behave like, and BCSO does not state yet."""
    stores = {s.name for s in system.stores if s.name in system.made}
    top = {n: found[0]["id"] for n in system.made if n not in dict(system.sizes) and (found := meanings(system, n, 1, more))}
    links, _, labels = _links()
    links, out = _with(links, more), []
    for m in system.moves:
        if m.name not in top:
            continue
        for relation, texts in ((THROUGH, [a for a, _ in m.sets]), (REQUIRES, m.needs)):
            for s in sorted(stores):
                if s in top and any(s + "[" in t for t in texts) and top[s] != top[m.name] \
                        and (relation, labels[top[s]]) not in links.get(top[m.name], ()):
                    out.append((top[m.name], relation, top[s]))
    return list(dict.fromkeys(out))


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


def meanings(system, name, most=3, more=()):
    """The BCSO classes that behave most like this part, best first, with the share of its links they account for."""
    links, weight, labels = _links()
    links = _with(links, more)
    mine = signature(system, name)
    total = sum(weight.get(p, 0) for p in mine) or 1
    use = flows(system, name) if name in {s.name for s in system.stores} else set()
    total += FLOW * len(use)
    scored = []
    for c, pairs in links.items():
        shared = sum(weight[p] for p in mine & pairs) + FLOW * sum(_flows()[r][c] > 0 for r in use)
        if shared:
            scored.append((shared / total, -len(pairs), c))
    scored.sort(reverse=True)
    return [dict(id=c, label=labels[c], share=round(s, 2)) for s, _, c in scored[:most]]


def questions(system, name, more=()):
    """What the best-fitting class is linked to that this part says nothing about."""
    found = meanings(system, name, 1, more)
    if not found:
        return []
    links, _, _ = _links()
    return sorted(_with(links, more)[found[0]["id"]] - signature(system, name))
