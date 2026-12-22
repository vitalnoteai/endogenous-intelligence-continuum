"""What each BCSO role should do when a system is strained, read from the links around it (box 2's knowledge).

Kept apart from grounder.py so that it can be asked for without loading anything else: `rules` names every
conclusion with the links it stands on, so another program can check that changing a link changes the conclusion.
"""
from functools import lru_cache

PERFORMANCE, LOSS, REGULATED, EFFORT = "BCSO:0025", "BCSO:0026", "BCSO:0027", "BCSO:0042"
POOL, CAPACITY, RESERVE, DEMAND = "BCSO:0047", "BCSO:0048", "BCSO:0050", "BCSO:0052"
SEEN = (PERFORMANCE, LOSS, REGULATED, EFFORT)          # quantities a system usually shows
HIDDEN = (RESERVE, POOL, CAPACITY, DEMAND)             # quantities it can show but usually hides

DEPLETES, DRAWS, REPLENISHES = "BCSOR:023", "BCSOR:016", "BCSOR:017"
REGULATED_BY, CONTROLLED_BY, HAS_TARGET = "BCSOR:009", "BCSOR:012", "BCSOR:008"
MODERATED_BY, CONSTRAINED_BY, CONTRIBUTES, HAS_VARIABLE = "BCSOR:027", "BCSOR:018", "BCSOR:025", "BCSOR:007"

MEANS = dict(works="does the work: it rises under strain, spends a store and stops at a ceiling",
             held="is held near its target while what holds it can still work harder, then slips",
             follows="lasts only while the effort behind it lasts, then falls",
             spills="appears once a store or its limit runs short",
             drains="is a store, or limits one: it runs down under strain",
             loads="is a load on a store")


@lru_cache(maxsize=64)
def rules(ontology):
    """{(class id, way it should behave): the links that say so}."""
    leaving = {}
    for k in ontology.links:
        leaving.setdefault((k.source, k.relation), []).append(k)

    def out(source, *relations):
        return [k for r in relations for k in leaving.get((source, r), ())]

    def onto(target, sources, relation):
        return [k for s in sources for k in out(s, relation) if k.target == target]

    stores = {}
    for k in ontology.links:
        if k.relation in (DEPLETES, DRAWS, REPLENISHES):
            stores.setdefault(k.target, []).append(k)
    limits, edge = {}, stores
    while edge:                                        # what limits a store, and what limits that
        further = {}
        for s in edge:
            for k in out(s, CONSTRAINED_BY):
                if k.target not in stores and k.target not in limits:
                    further.setdefault(k.target, []).append(k)
        limits |= further
        edge = further
    drains = limits | stores
    short = {}
    for (s, r), links in leaving.items():
        if r == HAS_VARIABLE and any(k.target in drains for k in links):
            short[s] = [k for k in links if k.target in drains]
    classes, found = SEEN + HIDDEN, {}
    works = {c: out(c, DEPLETES, DRAWS) + out(c, CONSTRAINED_BY) for c in classes
             if out(c, DEPLETES, DRAWS) and out(c, CONSTRAINED_BY)}
    for c in classes:
        found[c, "works"] = works.get(c)
        found[c, "held"] = out(c, REGULATED_BY, CONTROLLED_BY, HAS_TARGET)
        found[c, "follows"] = [k for k in out(c, MODERATED_BY) if k.target in works]
        found[c, "spills"] = onto(c, short, CONTRIBUTES)
        found[c, "drains"] = drains.get(c)
        found[c, "loads"] = onto(c, stores, MODERATED_BY) if c not in works else None
    # A conclusion that leans on another one stands on that one's links as well.
    first = {k: v for k, v in found.items() if v}
    behind = dict(follows=lambda k: works[k.target], spills=lambda k: short[k.source], loads=lambda k: stores[k.source])
    return {(c, way): tuple(dict.fromkeys(links + [x for k in links for x in behind[way](k)] if way in behind else links))
            for (c, way), links in first.items()}


def behaviours(ontology):
    """Class id -> the ways it should behave, each derived from links around it."""
    found = rules(ontology)
    return {c: tuple(sorted(way for role, way in found if role == c)) for c in SEEN + HIDDEN}
