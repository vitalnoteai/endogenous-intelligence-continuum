"""The Compiler's first steps: which equation the BCSO links allow between a role and the reserve rule.

Kept apart from compiler.py, as behaviours.py is from grounder.py, so that it can be asked for without loading any
arithmetic. What a relation says about its two ends comes from its type alone, never from a class.
"""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache

POOL, CAPACITY, RESERVE, DEMAND = "BCSO:0047", "BCSO:0048", "BCSO:0050", "BCSO:0052"
# Each term of the reserve rule as (what is tracked, direction). The tracked amounts are zero at rest and
# grow with trouble: `drawn` reserve called on, `emptied` pool lost, `demand` above normal.
ANCHORS = {RESERVE: ("drawn", -1), POOL: ("emptied", -1), CAPACITY: ("emptied", -1), DEMAND: ("demand", 1)}
REACH = 4              # links followed from a role to the reserve rule: BCSO needs 4 to tie performance to shortfall

MEANS = dict(drawn="how far the reserve is called on", emptied="how far the store is run down", demand="the load",
             spent="the effort being spent", lack="the share of need left unmet")


@dataclass(frozen=True)
class Law:
    """What one relation type says. `read` turns what is known at one end into what follows at the other."""
    says: str
    delay: str          # "mobilises" (first-order lag, rate fitted) or "at once"
    unit: str


LAWS = {
    **dict.fromkeys(("BCSOR:015", "BCSOR:016", "BCSOR:023"), Law("drains", "mobilises", "share of pool per tick")),
    "BCSOR:017": Law("fills", "mobilises", "share of pool per tick"),
    "BCSOR:018": Law("limits", "at once", "share of need"),
    "BCSOR:021": Law("covers", "at once", "share of need"),
    **dict.fromkeys(("BCSOR:022", "BCSOR:024", "BCSOR:025"), Law("adds", "at once", "signal units per share")),
    "BCSOR:111": Law("subtracts", "at once", "signal units per share"),
    "BCSOR:009": Law("holds", "at once", "signal units per share of need")}
LAWS |= dict.fromkeys(("BCSOR:027", "BCSOR:064"), Law("varies with", "at once", "signal units per share"))


def _pass(says, forward, shape, sign):
    """Carry (shape, direction) across one link. Forward: the source is known. Direction 0: BCSO leaves it unstated."""
    if says in ("drains", "fills"):
        flow = "spent" if shape == "drawn" else shape
        return flow, sign if says == "fills" else -sign
    if says == "limits":                 # a ceiling bites only once it is reached, and says nothing about itself
        return None if forward else ("lack" if shape != "demand" else shape, sign)
    if says == "covers":                 # what the cover can no longer reach is what shows
        if forward:
            return ("lack", sign) if shape == "spent" else (shape, -sign)
        return shape, sign
    if says == "adds":
        return (shape, sign) if forward else None
    if says == "subtracts":
        return (shape, -sign) if forward else None
    if says == "holds":                  # held at target until what holds it runs out; which way it then goes is unstated
        return None if forward else ("lack" if shape != "demand" else shape, 0)
    return (shape, 0) if says == "varies with" and not (forward and shape == "drawn") else None


@dataclass(frozen=True)
class Equation:
    """signal = base + direction * gain * shape, the gain never below zero. `path` is the links it stands on."""
    shape: str
    sign: int
    prior: float
    path: tuple
    delay: str
    unit: str


@lru_cache(maxsize=4096)
def _equations(ontology, role):
    near = _neighbours(ontology)
    found = {}

    def walk(at, shape, sign, path, seen):
        if at == role:
            for s in ((sign,) if sign else (1, -1)):
                old = found.get((shape, s))
                if old is None or len(path) < len(old):
                    found[shape, s] = path
            return
        if len(path) < REACH:
            for link, forward in near.get(at, ()):
                there = link.target if forward else link.source
                if there not in seen:
                    passed = _pass(LAWS[link.relation].says, forward, shape, sign)
                    if passed:
                        walk(there, *passed, path + (link,), seen | {there})

    for anchor, (shape, sign) in ANCHORS.items():
        walk(anchor, shape, sign, (), {anchor} | (ANCHORS.keys() - {role}))
    total = sum(0.5 ** len(p) for p in found.values())          # each further link halves the prior weight
    return tuple(Equation(shape, sign, 0.5 ** len(path) / total, path,
                          "mobilises" if any(LAWS[k.relation].delay == "mobilises" for k in path) else "at once",
                          LAWS[path[-1].relation].unit if path else "share")
                 for (shape, sign), path in sorted(found.items()))


@lru_cache(maxsize=8)
def _neighbours(ontology):
    near = defaultdict(list)
    for link in ontology.links:
        if link.relation in LAWS:
            near[link.source].append((link, True))
            near[link.target].append((link, False))
    return dict(near)


def equations(ontology, role):
    """Every distinct equation the links allow between one role and the reserve rule, shortest path first in weight."""
    return _equations(ontology, role) if role else ()
