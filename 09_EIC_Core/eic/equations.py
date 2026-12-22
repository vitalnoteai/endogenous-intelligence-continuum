"""The Compiler's first steps: the one mechanism the BCSO links describe, and where each role sits in it.

  a demand is met by effort -> effort draws on a store that is limited -> what is regulated is held while that lasts ->
  once it runs out, what was held slips, what depended on the effort falls, and losses appear

A role gets an equation only for the place its own links give it in that mechanism (behaviours.py reads the place). The
Grounder uses the same reading to recognise a signal, so both boxes stand on the same links. A link that only says two
things vary together gives no equation: until December 2026 it did, any path of four links would do, and BCSO then
allowed performance every equation there was, which is the same as knowing nothing.

Kept apart from compiler.py so that it can be asked for without loading any arithmetic.
"""
from dataclasses import dataclass
from functools import lru_cache

from .behaviours import CAPACITY, DEMAND, POOL, REGULATED_BY, REPLENISHES, RESERVE, SEEN, rules  # noqa: F401

CONSUMES, DEPLETES, DRAWS = "BCSOR:015", "BCSOR:023", "BCSOR:016"
MEANS = dict(drawn="how far the reserve is called on", emptied="how far the store is run down", demand="the load",
             spent="the effort being spent", lack="the share of need left unmet")


@dataclass(frozen=True)
class Law:
    """What one relation type says about its two ends."""
    says: str
    delay: str          # "mobilises" (first-order lag, rate fitted) or "at once"
    unit: str


LAWS = {
    **dict.fromkeys((CONSUMES, DRAWS, DEPLETES), Law("drains", "mobilises", "share of pool per tick")),
    REPLENISHES: Law("fills", "mobilises", "share of pool per tick"),
    "BCSOR:018": Law("limits", "at once", "share of need"),
    "BCSOR:025": Law("adds", "at once", "signal units per share"),
    "BCSOR:007": Law("is made of", "at once", "signal units per share"),
    "BCSOR:027": Law("changes", "at once", "signal units per share"),
    **dict.fromkeys(("BCSOR:008", REGULATED_BY, "BCSOR:012"), Law("holds", "at once", "signal units per share of need"))}


@dataclass(frozen=True)
class Equation:
    """signal = base + direction * gain * shape, the gain never below zero. `path` is the links it stands on."""
    shape: str
    sign: int
    prior: float
    path: tuple
    delay: str
    unit: str


@lru_cache(maxsize=64)
def _mechanism(ontology):
    """{class id: {(shape, direction): (weight, links)}}"""
    found = rules(ontology)
    stores = {role for (role, way) in found if way == "drains"} | {RESERVE, POOL}
    spends = {}
    for k in ontology.links:
        if k.relation in (CONSUMES, DRAWS, DEPLETES) and k.target in stores:
            spends.setdefault(k.source, []).append(k)
    out = {}

    def add(role, shape, sign, weight, links):
        out.setdefault(role, {})[shape, sign] = weight, tuple(dict.fromkeys(links))
    for (role, way), links in sorted(found.items()):
        if way == "works":
            add(role, "spent", 1, 1.0, links)
        elif way == "held":                      # held by something that uses a store up. Which way it then goes BCSO leaves open
            holders = [k for k in links if k.relation == REGULATED_BY and k.target in spends]
            for sign in (1, -1) if holders else ():
                add(role, "lack", sign, 0.5, [*holders, *(x for k in holders for x in spends[k.target])])
        elif way == "follows":                   # it is what the effort is for: it grows with the need served, and falls with what is not
            add(role, "lack", -1, 0.8, links)
            load = [x for (_, w), ks in found.items() if w == "loads" for x in ks if x.source in {k.target for k in links} or x.target in stores]
            if load:
                add(role, "demand", 1, 0.2, [*links, *load])
        elif way == "spills":
            add(role, "lack", 1, 1.0, links)
        elif way == "drains":
            add(role, "drawn" if role == RESERVE else "emptied", -1, 1.0, links)
        elif way == "loads":
            add(role, "demand", 1, 1.0, links)
    for k in ontology.links:                     # what fills a store instead of spending it is let up as the store runs down
        if k.relation == REPLENISHES and k.target in stores and (k.source, "works") not in found and k.source in SEEN:
            add(k.source, "spent", -1, 1.0, [k])
    return out


@lru_cache(maxsize=4096)
def _equations(ontology, role):
    found = _mechanism(ontology).get(role, {})
    total = sum(w for w, _ in found.values())
    return tuple(Equation(shape, sign, w / total, links,
                          "mobilises" if any(LAWS[k.relation].delay == "mobilises" for k in links) else "at once",
                          LAWS[links[0].relation].unit)
                 for (shape, sign), (w, links) in sorted(found.items()))


def equations(ontology, role):
    """Every equation the links give this role, or none."""
    return _equations(ontology, role) if role else ()
