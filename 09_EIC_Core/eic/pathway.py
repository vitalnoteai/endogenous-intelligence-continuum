"""From proof to a course of treatment, for any system. Between boxes 3 and 4 of the flow map, and inside box 6.

  proof       what each signal and finished test says, weighed by how far it can be trusted   (boxes 1 to 3)
  picture     the whole system as the proof shows it: stores, capacity, load, reserve, function, and what is unknown
  diagnosis   the cause that best explains the picture, held with odds                         (box 4)
  targets     what has to improve, and by when, set before anything is done
  pathway     the course that diagnosis calls for: support, correct, keep it from coming back, take support away, watch
  proof       what each step should show, and what follows if it does not

One pathway per rival diagnosis. No course is written down anywhere: a move is known by what it does in the Compiler's
models, the order and the conditions come from BCSO's links, and the timing is whatever does least harm when the course
is played out. The map's Planner still gives out one move at a time. `advance` says when the course calls for
another move than the Planner's own.

What the links decide (see `Rules`):
  aims       a kind of step is open only if BCSO ties it to what this case needs
  order      "precedes" links: what may not start after what
  needs      "requires precondition" links: the state that must hold before a step starts
Take the links away or wire them wrongly and these are lost or wrong.

Unknown stays unknown: with no model to play a course in, there is no pathway and the Planner goes on alone.
"""
from dataclasses import dataclass
from functools import lru_cache
import math

import numpy as np

from . import equations as terms
from .compiler import UNKNOWN, done_so_far
from .contracts import Pathway, Picture, Stage, Target
from .ontology import ORDER
from .reasoner import weigh_proof

NEEDS = "BCSOR:041"
SUPPORT, CORRECT, PREVENT, WEAN = "BCSO:0136", "BCSO:0135", "BCSO:0164", "BCSO:0442"
DIAGNOSED, STABLE, RECOVERED, WORSE = "BCSO:0124", "BCSO:0156", "BCSO:0235", "BCSO:0155"
FUNCTION, EFFORT, DEPENDENT, RECURS, RISK = "BCSO:0025", "BCSO:0042", "BCSO:0440", "BCSO:0162", "BCSO:0163"
DYSFUNCTION, RECHECK = "BCSO:0078", "BCSO:0456"
# What a kind of step is for, as BCSO says it: one of these links has to be there.
AIMS = {SUPPORT: (("BCSOR:039", FUNCTION), ("BCSOR:021", "BCSO:0057")), CORRECT: (("BCSOR:039", DYSFUNCTION),),
        PREVENT: (("BCSOR:052", RISK),), WEAN: (("BCSOR:039", DEPENDENT),)}
HOLD = 3               # ticks a state has to last before it is said to hold
ENOUGH_FUNCTION = 0.05 # share of the need that may go unmet in a system called stable
SPARE = 0.1            # reserve, as a share of normal demand, below which a system is not called recovered
SURE = 0.7             # chance at which a state a step needs is taken to hold
LATER = (0, 2, 4, 7, 11, 16, 23, 32)      # ticks after the last step at which support might be taken away
AGAIN = 4              # ticks taken to see that a repair gave way
RANGE = (5, 50, 95)


# --- what the links allow ---------------------------------------------------------------------------------
@dataclass(frozen=True)
class Rules:
    open: frozenset            # kinds of step BCSO knows a use for
    before: frozenset          # (kind, kind): the first may not start after the second
    needs: dict                # kind -> states that must hold first


@lru_cache(maxsize=64)
def rules(ontology):
    have, kinds = {(k.source, k.relation, k.target) for k in ontology.links}, tuple(AIMS)
    return Rules(frozenset(k for k in kinds if any((k, r, t) in have for r, t in AIMS[k])),
                 frozenset((a, b) for a in kinds for b in kinds if (a, ORDER, b) in have),
                 {k: tuple(s for s in (DIAGNOSED, STABLE, RECOVERED) if (k, NEEDS, s) in have) for k in kinds})


FREE = Rules(frozenset(AIMS), frozenset(), {k: () for k in AIMS})     # a control: every step open, in any order, at any time


# --- the picture ------------------------------------------------------------------------------------------
def picture(models, grounding, readings):
    """The state of the system over every rival account, each by its odds. It names no cause. None if no model can say."""
    odds = weigh_proof(models, readings)
    seen = [(m, odds.get(m.cause, 0.0)) for m in models if odds.get(m.cause, 0.0) > 1e-3 and m.cause != UNKNOWN]
    if not seen or not readings:
        return None
    now = readings[-1].tick
    runs = [m.course(((),), HOLD + 1)[0] for m, _ in seen]
    weight = np.concatenate([np.full(len(next(iter(r.values()))), w / len(next(iter(r.values())))) for r, (_, w) in zip(runs, seen)])
    whole = {k: np.concatenate([r[k] for r in runs]) for k in runs[0]}
    held = states(whole)
    unknown = [s for s, r in grounding.roles.items() if r.role is None or r.sure < 0.5]
    if (doubt := odds.get(UNKNOWN, 0.0)) > 0.5:
        unknown.append(DYSFUNCTION)
    noise = {s: float(x.relative) for s, x in seen[0][0]._case.signals.items()}
    return Picture(now, {k: _spread(v[:, 0], weight) for k, v in whole.items()}, {k: _spread(v[:, -1], weight) for k, v in whole.items()},
                   HOLD, {k: float(weight @ v[:, 0] / weight.sum()) * (1 - doubt) for k, v in held.items()},
                   {s: (r.role, r.sure, noise.get(s)) for s, r in grounding.roles.items() if r.role}, tuple(unknown))


def _spread(values, weight):
    order = np.argsort(values, kind="stable")
    at = np.cumsum(weight[order]) / weight.sum()
    return tuple(float(values[order][min(np.searchsorted(at, p / 100), len(at) - 1)]) for p in RANGE)


def states(course):
    """[draw, tick] for each state, from what BCSO says makes it: BCSO:0156 worsening has ceased and the vital variables are
    in range, for a time. BCSO:0235 function is back and the reserve is adequate. BCSO:0155 the store or the function falls."""
    lack, pool, reserve = 1 - course[FUNCTION], course[terms.POOL], course[terms.RESERVE]
    falls = np.diff(pool, axis=1, append=pool[:, -1:] + (pool[:, -1:] - pool[:, -2:-1])) < -1e-3
    fine = (lack < ENOUGH_FUNCTION) & ~falls & (reserve > 0)
    stable = _lasts(fine)
    return {STABLE: stable, WORSE: falls | (lack >= ENOUGH_FUNCTION), RECOVERED: _lasts(fine & (reserve >= SPARE) & (pool > 0.9))}


def _lasts(holds):
    out = holds.copy()
    for k in range(1, min(HOLD, holds.shape[1])):
        out[:, :-k] &= holds[:, k:]
    return out


# --- the course for one diagnosis ------------------------------------------------------------------------
class Courses:
    """Every course worth playing out for the rivals of one Planner's game, and what each would cost."""

    def __init__(self, game, ontology, *, free=False):
        self.game, self.rules = game, FREE if free else rules(ontology)
        L = game.rivals[0]._case.learned
        self.brief, self.now, self.left, self.price = game.brief, game.now, game.left, game.price
        self.acts = {m[1]: m for m in map(tuple, ((k, n, tuple(sorted(a.items()))) for k, n, a in game.moves)) if m[0] == "act"}
        on = {x[0] for x in L.held_now(game.rivals[0]._case.acts)}
        self.on = sorted(on)
        support = [m for m in L.undoes if m in self.acts and L.holds.get(m, (0, 0))[0] > 0 and m not in on]
        self.support = support if SUPPORT in self.rules.open else []
        self.secure = [m for m in L.secures if m in self.acts] if PREVENT in self.rules.open else []
        self.undo = {m: L.undoes[m] for m in L.undoes if L.undoes[m] in self.brief["moves"]} if WEAN in self.rules.open else {}
        self.done = {x["move"] for _, x in game.rivals[0]._case.acts}
        self._best = {}

    def _ticks(self, move):
        return max(1, self.brief["moves"][move]["ticks"])

    def _written(self, i, begin, lead):
        """Courses for rival i as [(kind, move, arguments, start tick)]. `begin`: the step made now, None if it is the Planner's
        own move. `lead`: ticks of looking that still come before the repair."""
        cure, out = self.game.cures[i], []
        kinds = {**{m: SUPPORT for m in self.support}, **{m: PREVENT for m in self.secure},
                 **{u: WEAN for m, u in self.undo.items() if m in self.on}}
        ways = [[begin]] if begin else [[]]
        if not begin:
            ways += [["", s] for s in self.support]                            # the Planner's move, then support
        if cure and CORRECT in self.rules.open:
            ways = [w + ["cure"] for w in ways] + ([["cure", *w] for w in ways if w and w[0] in self.support]
                                                   if (SUPPORT, CORRECT) not in self.rules.before else [])
        for way in ways:
            for last in (None, *(s for s in self.secure if s not in way)):
                steps, t, wait = [], self.now, lead
                for n, m in enumerate(way + ([last] if last else [])):
                    if m == "":
                        t, wait = t + wait, 0
                        continue
                    if m == "cure" or not begin and n == 0:
                        t, wait = t + wait, 0
                    if m == "cure":
                        steps.append((CORRECT, cure[1], dict(cure[2]), t))
                    else:
                        steps.append((kinds[m], m, {}, t))
                    t += self._ticks(steps[-1][1])
                held = [m for m in [*self.on, *(s[1] for s in steps if s[0] == SUPPORT)]
                        if m in self.undo and self.undo[m] not in [s[1] for s in steps]]
                out.append(steps)
                for m in held[:1]:
                    out += [steps + [(WEAN, self.undo[m], {}, t + d)] for d in LATER if t + d + 1 < self.now + self.left]
        return out

    def best(self, i, begin=None, lead=0):
        """(conditions not met, loss, number of steps, steps, course) of the course that does least harm in rival i. One whose
        conditions are met comes before any whose are not."""
        key = i, begin, lead
        if key not in self._best:
            written = [w for w in self._written(i, begin, lead) if all(s[3] + self._ticks(s[1]) <= self.now + self.left for s in w)]
            many = tuple(tuple((t + self._ticks(m), dict(move=m, arguments=a)) for _, m, a, t in w) for w in written)
            answer = AGAIN + (self._ticks(self.game.cures[i][1]) if self.game.cures[i] else 1)
            rows = []
            for steps, run in zip(written, self.game.rivals[i].course(many, self.left, answer) if written else ()):
                harm = 100 * float((1 - run[FUNCTION])[:, 1:].mean(0).sum())
                rows.append((not self._allowed(steps, run), harm + self.price * sum(self.brief["moves"][s[1]].get("cost") or 0 for s in steps),
                             len(steps), steps, run))
            self._best[key] = min(rows, key=lambda r: r[:3], default=None)
        return self._best[key]

    def _allowed(self, steps, run):
        """Does each step find the state BCSO says it needs? That the cause is known is for the Reasoner and Planner to say."""
        held = None
        for kind, _, _, start in steps:
            for state in self.rules.needs[kind]:
                if state != DIAGNOSED:
                    held = held or states(run)
                    if held[state][:, start - self.now].mean() < SURE:
                        return False
        return True

    def loss(self, begin, lead):
        """Expected loss over the rivals, each on its own best course. Infinite if what BCSO says must hold first likely does not."""
        rows = [self.best(i, begin, lead) for i in range(len(self.game.rivals))]
        if None in rows or float(self.game.view @ [not r[0] for r in rows]) < SURE:
            return math.inf
        return float(self.game.view @ [r[1] for r in rows])

    def advance(self, lead):
        """(move, its loss, the loss without it) of the step the courses call for now, or None if the Planner's move comes first."""
        found = {m: self.loss(m, lead) for m in self.firsts()}
        pick, plain = min(found, key=found.get, default=None), self.loss(None, lead)
        return (pick, found[pick], plain) if pick and found[pick] < plain - self.game.small else None

    def firsts(self):
        """Every step of a course, other than a repair or a test, that could be made now."""
        return [*self.support, *(m for m in self.secure if m not in self.done), *(self.undo[m] for m in self.on if m in self.undo)]

    # --- written out for people and for the record --------------------------------------------------
    def pathways(self, lead, begin=None):
        """The course each rival diagnosis calls for, likeliest first."""
        out = []
        for i in np.argsort(-self.game.view, kind="stable"):
            row, idle = self.best(int(i), begin, lead), self.game.rivals[i].course(((),), self.left)[0]
            if row is not None:
                out.append(self._write(self.game.rivals[i], float(self.game.view[i]), row, idle))
        return tuple(out)

    def _write(self, model, odds, row, idle):
        _, loss, _, steps, run = row
        middle = {k: np.median(v, axis=0) for k, v in run.items()}
        reached = lambda k, goal: next((self.now + t for t in range(len(middle[k])) if (middle[k][t:] >= goal).all()), None)
        goals = {FUNCTION: 1 - ENOUGH_FUNCTION, terms.POOL: 0.9, terms.RESERVE: SPARE}
        targets = tuple(Target(k, float(middle[k][0]), ("at least", g), reached(k, g)) for k, g in goals.items()
                        if middle[k][0] < g or np.median(idle[k], axis=0).min() < g)
        stages = []
        for n, (kind, move, arguments, start) in enumerate(steps):
            end = start + self._ticks(move)
            check = min(end + HOLD, steps[n + 1][3] if n + 1 < len(steps) and steps[n + 1][3] > end else end + HOLD, self.now + self.left)
            stages.append(Stage(kind, move, arguments, start, self.rules.needs[kind], model.shown(
                tuple((t + self._ticks(m), dict(move=m, arguments=a)) for _, m, a, t in steps[:n + 1]), check), check, RECHECK))
        fixed = next((s.start + self._ticks(s.move) for s in stages if s.does == CORRECT), self.now)
        return Pathway(model.cause, odds, targets, tuple(stages), ((RECURS, fixed, self.now + self.left),), round(loss, 2),
                       round(100 * float((1 - idle[FUNCTION])[:, 1:].mean(0).sum()), 2))


def is_open(learned, readings):
    """Is there more to a course than waiting for something to go wrong? Support is on, or a repair may yet give way."""
    finished = done_so_far(readings)
    if not finished:
        return False
    if learned.held_now(finished):
        return True
    now = readings[-1].tick
    if not learned.weak or not learned.secures:
        return False
    acts = [t for t, x in finished if any(r and r["move"] == x["move"] and r["arguments"] == dict(x.get("arguments") or {})
                                          for r in learned.repairs.values()) and x["move"] not in learned.secures]
    return bool(acts) and not any(x["move"] in learned.secures and t > acts[-1] for t, x in finished) and now - acts[-1] <= max(learned.delays) + 1
