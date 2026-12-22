"""What BCSO suggests trying first for a trouble, and what past work added to that.

A trouble and a change are both written as BCSO relations, by what they are and never by name. Two relations are close
when the same BCSO classes, or classes directly linked, state both of them. A change whose relations are close to the
trouble's is tried earlier. Nothing is ruled out here: UBSRL rules on each change by itself (`Edit.licence`), and at
least one search never listens to this file, so a gap in BCSO cannot hide an idea.
"""
from collections import defaultdict
from functools import lru_cache
from math import sqrt

from ..ontology import load
from .systems import BOOL, FIXED, NUMBER

# what each sort of change states, in the words of the relations' own UBSRL conditions
STORE, AGREED, AMOUNT = "BCSOR:007", "BCSOR:059", "BCSOR:077"          # characterises a state; policy; a kind of quantity
NEED, WITHIN = "BCSOR:041", "BCSOR:018"                                # a required condition; the scope of a constraint
CHANGES, USES, REFILLS = "BCSOR:013", "BCSOR:015", "BCSOR:017"         # an effector; consumes; replenishes
ACTOR, HANDS, TAKES_PART, BOUNDS = "BCSOR:054", "BCSOR:058", "BCSOR:003", "BCSOR:001"
# what each sort of trouble states
VIOLATED, UNSEEN, AIM, HELD_UP = "BCSOR:018", "BCSOR:010", "BCSOR:039", "BCSOR:115"


def of_change(e):
    if e.do == "store":
        return {STORE} | ({AGREED} if e.item.held == FIXED else set()) | ({AMOUNT} if e.item.sort == NUMBER else set())
    if e.do == "need":
        return {NEED} | ({WITHIN} if "<" in e.what or ">" in e.what else set())
    if e.do == "set":
        return {CHANGES} | ({USES} if " - " in e.to else {REFILLS} if " + " in e.to else set())
    if e.do == "move":
        return {ACTOR} | ({HANDS} if len(e.item.by) > 1 else set())
    return {TAKES_PART} if e.do in ("join", "act") else {BOUNDS}


def of_trouble(problem):
    if problem.kind == "purpose":
        return {AIM, HELD_UP}
    dead = getattr(problem.what, "dead", False)
    return ({AIM, HELD_UP} if dead else {VIOLATED}) | ({UNSEEN} if problem.blind else set())


class Guide:
    def __init__(self, graph=None, learned=()):
        """graph: BCSO, or a scrambled copy as a control. learned: (trouble, change, times) from this project's own work."""
        graph = graph or load()
        near = defaultdict(set)
        states = defaultdict(set)
        for k in graph.links:
            if k.relation != "is_a":
                states[k.source].add(k.relation)
                near[k.source].add(k.target)
        self.at = defaultdict(lambda: defaultdict(float))
        for c in states:
            for r in states[c]:
                self.at[r][c] += 1.0
            for d in near[c]:
                for r in states.get(d, ()):
                    self.at[r][c] += 0.5 / len(near[c])
        self.learned = defaultdict(int, {(a, b): n for a, b, n in learned})
        self.cache = {}

    def close(self, a, b):
        """How much two relations are stated around the same classes, from 0 to 1."""
        if (a, b) not in self.cache:
            x, y = self.at.get(a, {}), self.at.get(b, {})
            both = sum(v * y[c] for c, v in x.items() if c in y)
            size = sqrt(sum(v * v for v in x.values()) * sum(v * v for v in y.values()))
            self.cache[a, b] = both / size if size else 0.0
        return self.cache[a, b]

    def weight(self, problem, edits):
        """Below 1 for changes to be tried sooner, above 1 for later."""
        trouble = of_trouble(problem)
        said = set().union(*map(of_change, edits))
        score = sum(max(self.close(t, r) for t in trouble) for r in said) / len(said)
        usual = self._usual(frozenset(trouble))
        return min(1.5, max(0.67, sqrt((usual + 0.02) / (score + 0.02))))

    def _usual(self, trouble):
        if trouble not in self.cache:
            every = (STORE, AGREED, AMOUNT, NEED, WITHIN, CHANGES, USES, REFILLS, ACTOR, HANDS, TAKES_PART, BOUNDS)
            self.cache[trouble] = sum(max(self.close(t, r) for t in trouble) for r in every) / len(every)
        return self.cache[trouble]


@lru_cache(maxsize=4)
def guide():
    return Guide()
