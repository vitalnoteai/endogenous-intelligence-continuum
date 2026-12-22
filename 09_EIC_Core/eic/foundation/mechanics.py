"""Two sources of advice for the search: what caused a failure, and what BCSO says goes with a constraint.

A cause is found by changing the facts. Take the situation just before a limit was broken, change one fact in it, and
make the same step again. If the limit now holds, or the step can no longer be made, that fact mattered. When no
single fact does, pairs are changed together.

What BCSO says is read as relations. A class that is constrained by something also states what it requires, what state
it has, what it acts through, what fills it again. How often those go together is the first belief about which sort of
change answers which sort of problem. What EIC then sees in its own work outweighs it.
"""
from functools import lru_cache
from itertools import combinations, product
import math

import numpy as np

from . import uses
from .binding import UNSEEN, bind
from .growth import Edit, sort_of
from .systems import BOOL, NUMBER, references, top, tree

# The engineer's reading of each change, and of each sort of problem, as BCSO relations.
CHANGES = dict(need="BCSOR:041", store="BCSOR:006", move="BCSOR:013", join="BCSOR:001", act="BCSOR:001", kind="BCSOR:006",
               more="BCSOR:017", less="BCSOR:015", mark="BCSOR:019")
PROBLEMS = dict(limit="BCSOR:018", purpose="BCSOR:027")
BELIEF = 4.0              # what BCSO says counts like this many pieces of EIC's own work
MOST = 400                # changed situations tried for one failure


def relation_of(e):
    """The BCSO relation a change stands for. Takes a change, or its sort as text."""
    s = sort_of(e) if isinstance(e, Edit) else e
    kind = s.split()[0]
    if kind == "set":
        kind = "more" if "+" in s else "less" if " - " in s else "mark"
    return CHANGES[kind]


def _together():
    return _together_in(uses.graph(uses.SEARCH))


@lru_cache(maxsize=8)
def _together_in(graph):
    return together(graph)


def together(graph):
    """(problem, relation) -> how much more or less often than usual a class that states the one states the other."""
    states = {}
    for k in graph.links:
        if k.relation != "is_a":
            states.setdefault(k.source, set()).add(k.relation)
    out = {}
    for name, p in PROBLEMS.items():
        those = [s for s in states.values() if p in s]
        for r in set(CHANGES.values()):
            usual = (sum(r in s for s in states.values()) + 1) / (len(states) + 2)
            out[name, r] = ((sum(r in s for s in those) + 5 * usual) / (len(those) + 5), usual)
    return out


def likely(sort, relation, lore):
    """A cost: below zero for changes that go with this sort of problem, above for those that do not."""
    if lore.get("no BCSO"):
        share, usual = 0.3, 0.3
    else:
        share, usual = (lore["graph"] if "graph" in lore else _together())[sort.split(",")[0], relation]
    useful, seen = lore.get("links", {}).get(f"{sort}|{relation}", (0.0, 0.0))
    first = 0.3 * share / usual                                   # BCSO speaks of more or less than usual; 0.3 is the engineer's guess
    return -math.log(max(0.02, min(1.0, (min(1.0, first) * BELIEF + useful) / (BELIEF + seen)))) - math.log(1 / 0.3)


class Leaning:
    """Advice that sees both ends of a link: how much BCSO speaks for the relation a change makes, between what its two ends may be.

    An end that the change adds is not known yet, so any class may stand there. Off, or where nothing is known of either end, it is 0.
    """

    def __init__(self, system):
        self.binding = bind(system, (), uses.graph(uses.SEARCH))
        read, self.held = self.binding.reading, {}
        self.on = {}
        for r in set(CHANGES.values()):
            on = np.zeros((len(read.ids),) * 2)
            for k in read.graph.links:
                if k.relation == r:
                    on[read.at[k.source], read.at[k.target]] = 1
            self.on[r] = on

    def cost(self, e):
        """Below zero for a change BCSO speaks for, above for one it speaks against; never more than 1 either way."""
        source = e.move or (e.item.name if e.do == "move" else UNSEEN)
        text = e.what if e.do in ("need", "set") else ""
        ends = {name for name, _ in references(tree(text))} if text else {UNSEEN}
        return sum(self._between(relation_of(e), source, t) for t in ends) / max(1, len(ends))

    def _between(self, relation, source, target):
        if (relation, source, target) not in self.held:
            on, odds, prior = self.on[relation], self.binding.odds, self.binding.reading.prior
            usual_a, usual_b = prior("act")[:-1], prior("state")[:-1]
            a, b = odds[source][:-1] if source in odds else usual_a, odds[target][:-1] if target in odds else usual_b
            here, usual = float(a @ on @ b), float(usual_a @ on @ usual_b)
            self.held[relation, source, target] = 0.0 if not usual else max(-1.0, min(1.0, -math.log((here + usual) / (2 * usual))))
        return self.held[relation, source, target]


def blamed(engine, problem):
    """The records that decided the last step of a failure, or None when there is no such step to ask about."""
    broken = problem.what
    if problem.kind != "limit" or broken.dead or not broken.steps:
        return None
    steps = [(m.name, tuple(a.items())) for m, a in engine.calls]
    if any(s not in steps for s in broken.steps):
        return None
    s = engine.start
    for step in broken.steps[:-1]:
        s = dict(engine.after(s)).get(steps.index(step))
        if s is None:
            return None
    at, facts = steps.index(broken.steps[-1]), list(engine.slot.items())

    def harmless(t):
        then = dict(engine.after(t)).get(at)
        return then is None or engine.broken(then) < 0

    tried = 0
    for size in (1, 2):
        found = set()
        for group in combinations(facts, size):
            for new in product(*(_others(engine, name, s[i]) for (name, _), i in group)):
                tried += 1
                if tried > MOST:
                    return found or None
                t = list(s)
                for (_, i), v in zip(group, new):
                    t[i] = v
                if engine.broken(tuple(t)) < 0 and harmless(tuple(t)):
                    found |= {name for (name, _), _ in group}
        if found:
            return found
    return None


def _others(engine, name, now):
    s = engine.system.store(name)
    if s.value == BOOL:
        return [not now]
    if s.sort == NUMBER:
        return [v for v in (now - 1, now + 1) if 0 <= v <= top(s.value)]
    return [v for v in (None, *range(dict(engine.system.sizes)[s.value])) if v != now]


def mentions(edits, records):
    """Whether these changes look at, or are kept in step with, any of the records that mattered."""
    for e in edits:
        for text in (e.what, e.to):
            if text and any(name in records for name, _ in references(tree(text))):
                return True
        if e.do in ("store", "move"):
            return True                                           # a new distinction may stand for a cause nobody recorded
    return False
