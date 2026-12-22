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
from .compiler import done_so_far
from .contracts import Pathway, Stage, Target
from .ontology import ORDER
from .picture import ADEQUATE, DECOMPENSATED, FUNCTION, HOLD, MET, RECOVERED, STABLE, VIABLE, states
from . import reserve  # noqa: F401  puts the repository's translator on the path
from translator.logic import FALSE, evaluate

NEEDS = "BCSOR:041"
SUPPORT, CORRECT, PREVENT, WEAN = "BCSO:0136", "BCSO:0135", "BCSO:0164", "BCSO:0442"
DIAGNOSED = "BCSO:0124"
DEPENDENT, RECURS, RISK = "BCSO:0440", "BCSO:0162", "BCSO:0163"
DYSFUNCTION, RECHECK = "BCSO:0078", "BCSO:0456"
# What a kind of step is for, as BCSO says it: one of these links has to be there.
AIMS = {SUPPORT: (("BCSOR:039", FUNCTION), ("BCSOR:021", "BCSO:0057")), CORRECT: (("BCSOR:039", DYSFUNCTION),),
        PREVENT: (("BCSOR:052", RISK),), WEAN: (("BCSOR:039", DEPENDENT),)}
SPARE = 0.1            # reserve, as a share of normal demand, below which a system is not called recovered
SURE = 0.7             # chance at which a state a step needs is taken to hold
WORTHWHILE = 0.01      # share of the harm at stake a step beside the Planner's must save
EVIDENCE = 0.025       # share of the harm expected if nothing is done that an act must save to be warranted: one chance in forty of a cure
TIPS = 0.2             # chance of tipping over a system that would have held, at which a move is ruled out in this state
LATER = (0, 2, 4, 7, 11, 16, 23, 32)      # ticks after the last step at which support might be taken away
AGAIN = 4              # fewest ticks taken to see that a repair gave way and tell what to do


PERMITTED = "safety & authority & preconditions & resources & ~hard_contraindication"                   # UBSRL P007
WARRANTED = "target & rationale & maintained_link & evidence_threshold_met & ~proxy_only"               # UBSRL P018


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
                 {k: tuple(s for s, c in ((DIAGNOSED, DIAGNOSED), (STABLE, STABLE), (RECOVERED, "BCSO:0235")) if (k, NEEDS, c) in have) for k in kinds})


FREE = Rules(frozenset(AIMS), frozenset(), {k: () for k in AIMS})     # a control: every step open, in any order, at any time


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
        self.whole = bool(self.on or L.secures or support)        # is there more to a course here than the repair?
        self.staged = {*L.undoes, *L.undoes.values(), *L.secures}     # support, its end and securing: steps of a course, not guesses
        self._best, self._grounds, self._acts, self._delays, self._idle = {}, {}, {}, {}, None
        self.known = set(ontology.links)

    def _ticks(self, move):
        return max(1, self.brief["moves"][move]["ticks"])

    def _written(self, i, begin, lead):
        """Courses for rival i as [(kind, move, arguments, start tick)]. `begin`: the step made now, None if it is the Planner's
        own move. `lead`: ticks of looking that still come before the repair."""
        cure, out = self.game.cures[i], []
        kinds = {**{m: SUPPORT for m in self.support}, **{m: PREVENT for m in self.secure},
                 **{u: WEAN for m, u in self.undo.items() if m in self.on}}
        ways = [[begin]] if begin else [[]]
        if not begin and not lead and cure:                                    # the Planner's move is this rival's repair
            out_of_order = (SUPPORT, CORRECT) in self.rules.before
            ways = [["cure"], *(["cure", s] for s in self.support if not out_of_order)]
        elif not begin:
            ways += [["", s] for s in self.support]                            # the Planner's move, then support
        if cure and CORRECT in self.rules.open and "cure" not in ways[0]:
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

    def _answer(self, i):
        """Ticks from a repair giving way to its being mended again. Nothing says EIC will see it sooner than it did the first time,
        so the time from the start of the trouble to the first repair (or to now) is what a second round is taken to need."""
        kinds, began = self.brief["moves"], self.game.rivals[i].began()
        fixes = [t for t, x in self.game.rivals[i]._case.acts if kinds[x["move"]]["kind"] == "act" and x["move"] not in self.staged]
        took = (min(fixes, default=self.now) - began) if began is not None else 0
        return max(AGAIN + (self._ticks(self.game.cures[i][1]) if self.game.cures[i] else 1), round(took))

    def best(self, i, begin=None, lead=0, without=None, must=None):
        """`without`: a move left out of every course. `must`: a kind of step each has to hold. (conditions not met, loss, number of steps, steps, course) of the course that does least harm in rival i. One whose
        conditions are met comes before any whose are not."""
        key = i, begin, lead, without, must
        if key not in self._best:
            written = [w for w in self._written(i, begin, lead) if without not in [s[1] for s in w] and must in [None, *(s[0] for s in w)] and all(s[3] + self._ticks(s[1]) <= self.now + self.left for s in w)]
            many = tuple(tuple((t + self._ticks(m), dict(move=m, arguments=a)) for _, m, a, t in w) for w in written)
            answer = self._answer(i)
            rows = []
            for steps, run in zip(written, self.game.rivals[i].course(many, self.left, answer) if written else ()):
                rows.append((not self._allowed(steps, run), self._price(steps, run), len(steps), steps, run))
            self._best[key] = min(rows, key=lambda r: r[:3], default=None)
        return self._best[key]

    def _price(self, steps, run):
        return 100 * float((1 - run.parts[FUNCTION])[:, 1:].mean(0).sum()) + self.price * sum(self.brief["moves"][s[1]].get("cost") or 0 for s in steps)

    def row(self, i, m, spent):
        """What follows move m in rival i when the rest of the course is carried out too: (loss if the cause is never repaired,
        loss if its repair starts after 0, 1, 2 ... more ticks). While support is on, a repair played by itself seems to do nothing,
        because the support hides the loss. Its worth only shows in the course that takes the support away."""
        never, late = self._later(i)
        if self.game.cures[i] == m:
            return late[0], None
        return spent + never, None if late is None else spent + late[self._ticks(m[1]) if m[1] else 1:]

    def _later(self, i):
        """(loss of rival i's best course without its repair, loss if the repair starts after 0, 1, 2 ... ticks). The course is
        worked out once and then moved along, which is far cheaper than looking for the best one again at every tick."""
        if i not in self._delays:
            cure = self.game.cures[i]
            never = self.best(i, None, 1, without=cure and cure[1])
            never = never[1] if never else self._price((), self._alone()[i])
            first, late = self.best(i, None, 1, must=CORRECT) if cure else None, None
            if first is not None:
                begin, ticks, later = next(s[3] for s in first[3] if s[0] == CORRECT), [], []
                while (d := max(ticks[-1] + 1, round(1.6 * ticks[-1])) if ticks else 0) < self.left:
                    moved = [(*s[:3], s[3] + (d - 1) * (s[3] >= begin)) for s in first[3]]
                    moved = [s for s in moved if s[3] + self._ticks(s[1]) <= self.now + self.left]
                    if CORRECT not in [s[0] for s in moved]:
                        break
                    ticks.append(d)
                    later.append(moved)
                many = tuple(tuple((t + self._ticks(n), dict(move=n, arguments=a)) for _, n, a, t in w) for w in later)
                runs = self.game.rivals[i].course(many, self.left, self._answer(i))
                late = np.interp(np.arange(self.left + 1), [*ticks, ticks[-1] + 1], [*map(self._price, later, runs), never])
            self._delays[i] = never, late
        return self._delays[i]

    def _allowed(self, steps, run):
        """Does each step find the state BCSO says it needs? That the cause is known is for the Reasoner and Planner to say."""
        held = None
        for kind, _, _, start in steps:
            for state in self.rules.needs[kind]:
                if kind == WEAN and state == STABLE:
                    # "The condition that required support is stabilized or resolving" (BCSO:0442). That is the trouble itself, not
                    # function: support kept on too long can be what holds function down, and would then never be taken away.
                    if (~run.ill[:, start - self.now]).mean() < SURE:
                        return False
                elif state != DIAGNOSED:
                    held = held or states(run, [s for needs in self.rules.needs.values() for s in needs])
                    if held[state][0][:, start - self.now].mean() < SURE:
                        return False
        return True

    def _waits(self, lead):
        """Ticks before each rival's own repair. `lead`: how long the Planner's look takes, or its repair, which one rival needs
        and which only keeps the others waiting."""
        return [lead if isinstance(lead, int) else 0 if c == lead else self._ticks(lead[1]) for c in self.game.cures]

    def loss(self, begin, lead, without=None):
        """Expected loss over the rivals, each on its own best course. Infinite if what BCSO says must hold first likely does not."""
        rows = [self.best(i, begin, wait, without) for i, wait in enumerate(self._waits(lead))]
        if None in rows or float(self.game.view @ [not r[0] for r in rows]) < SURE:
            return math.inf
        return float(self.game.view @ [r[1] for r in rows])

    def advance(self, lead):
        """(move, its loss, the loss without it) of the step the courses call for now, or None if the Planner's move comes first."""
        found = {m: self.loss(m, lead) for m in self.firsts()}
        if not found:
            return None
        pick, plain = min(found, key=found.get), self.loss(None, lead)
        if not found[pick] < plain - self.game.small:                          # later is as good
            return None
        # One more tick of delay always looks cheap, so what a step is worth is judged against never making it.
        never = self.loss(None, lead, without=pick)
        return (pick, found[pick], plain) if found[pick] < never - WORTHWHILE * self.game.stake_size else None

    def firsts(self):
        """Every step of a course, other than a repair or a test, that could be made now."""
        now = self._now()
        firsts = [*(self.support if now[VIABLE] < SURE or now[ADEQUATE] < SURE else []), *(m for m in self.secure if m not in self.done), *(self.undo[m] for m in self.on if m in self.undo)]
        # Whether a step is worth making only shows within the course, so that is left to `advance`.
        return [m for m in firsts if self.grounds(("act", m, ()))["P007"] != FALSE]

    # --- may this move be made in this state? -------------------------------------------------------
    def _alone(self):
        if self._idle is None:
            self._idle = [r.course(((),), self.left)[0] for r in self.game.rivals]
        return self._idle

    def _now(self):
        """Chance of each state now, over the rivals."""
        rows = [states(c, (VIABLE, ADEQUATE)) for c in self._alone()]
        return {k: float(self.game.view @ [r[k][0][:, 0].mean() for r in rows]) for k in (VIABLE, ADEQUATE)}

    def _ends_lost(self, run):
        return states(run, (DECOMPENSATED,))[DECOMPENSATED][0][:, -1]

    def grounds(self, m):
        """UBSRL's two questions about an act, answered from what the models say it does here and now, not from its name.

        P007, permitted: one move helps in one state and harms in another, so it is ruled out where it would tip over a system
        that would have held without it. P018, warranted: it has a target, a reason that stands on links BCSO still holds, and does
        more for function than leaving things alone, not only for a signal."""
        if m not in self._grounds:
            tips, gain, reasons = 0.0, 0.0, []
            for w, r, idle, run in zip(self.game.view, self.game.rivals, self._alone(), self._made(m)):
                tips += w * float((run[1] & ~self._ends_lost(idle)).mean())
                gain += float(w) * (run[0] - float(idle.parts[FUNCTION][:, 1:].mean(0).sum()))
                reasons += r.links if w > 0 else ()
            permitted = self.game.permitted(m[1], dict(m[2]))
            idle = sum(float(w) * float((1 - c.parts[FUNCTION])[:, 1:].mean(0).sum()) for w, c in zip(self.game.view, self._alone()))
            if self.whole and m[1] not in self.staged:                  # what it saves is judged within the course it belongs to
                idle, made = (float(self.game.view @ [self.row(i, n, 0.0)[0] for i in range(len(self.game.rivals))])
                              for n in (("wait", None, ()), m))
                gain = idle - made
            shown = bool(gain > EVIDENCE * idle)
            self._grounds[m] = dict(
                P007=evaluate(PERMITTED, dict(safety=permitted, authority=permitted, preconditions=True,
                                              resources=self.game.in_time(m[1]), hard_contraindication=bool(tips >= TIPS))),
                P018=evaluate(WARRANTED, dict(target=True, rationale=bool(reasons), maintained_link=set(reasons) <= self.known,
                                              evidence_threshold_met=True if shown else None, proxy_only=bool(gain <= 0))))
        return self._grounds[m]

    def _made(self, m):
        """[(function kept, which draws end lost)] of one act alone, by rival. All acts on offer are played together."""
        if m not in self._acts:
            offered = list(dict.fromkeys([m, *(("act", n, tuple(sorted(a.items()))) for k, n, a in self.game.moves if k == "act")]))
            many = tuple(((self.now + self._ticks(n), dict(move=n, arguments=dict(a))),) for _, n, a in offered)
            for r in self.game.rivals:
                for a, run in zip(offered, r.course(many, self.left)):
                    self._acts.setdefault(a, []).append((float(run.parts[FUNCTION][:, 1:].mean(0).sum()), self._ends_lost(run)))
        return self._acts[m]

    def again(self, m, readings):
        """May a repair already made be made again? Only if the failure is back or the repair is shown not to have taken: the
        odds that its cause is at work now must be good, and better still if no test has looked since."""
        made = [t for t, x in self.game.rivals[0]._case.acts if x["move"] == m[1] and dict(x.get("arguments") or {}) == dict(m[2])]
        if not made or m not in self.game.repairs:
            return True
        looked = any(self.brief["moves"][x["move"]]["kind"] == "test" and t > made[-1] for t, x in done_so_far(readings))
        return sum(w for w, c in zip(self.game.view, self.game.cures) if c == m) >= (0.5 if looked else SURE)

    # --- written out for people and for the record --------------------------------------------------
    def pathways(self, lead, begin=None):
        """The course each rival diagnosis calls for, likeliest first."""
        out, waits = [], self._waits(lead)
        for i in np.argsort(-self.game.view, kind="stable"):
            row, idle = self.best(int(i), begin, waits[i]), self._alone()[i]
            if row is not None:
                out.append(self._write(self.game.rivals[i], float(self.game.view[i]), row, idle))
        return tuple(out)

    def _write(self, model, odds, row, idle):
        _, loss, _, steps, run = row
        middle = {k: np.median(v, axis=0) for k, v in run.parts.items()}
        reached = lambda k, goal: next((self.now + t for t in range(len(middle[k])) if (middle[k][t:] >= goal).all()), None)
        goals = {FUNCTION: 1 - MET, terms.POOL: 0.9, terms.RESERVE: SPARE}
        targets = tuple(Target(k, float(middle[k][0]), ("at least", g), reached(k, g)) for k, g in goals.items()
                        if middle[k][0] < g or np.median(idle.parts[k], axis=0).min() < g)
        stages = []
        for n, (kind, move, arguments, start) in enumerate(steps):
            end = start + self._ticks(move)
            check = min(end + HOLD, steps[n + 1][3] if n + 1 < len(steps) and steps[n + 1][3] > end else end + HOLD, self.now + self.left)
            stages.append(Stage(kind, move, arguments, start, self.rules.needs[kind], model.shown(
                tuple((t + self._ticks(m), dict(move=m, arguments=a)) for _, m, a, t in steps[:n + 1]), check), check, RECHECK))
        fixed = next((s.start + self._ticks(s.move) for s in stages if s.does == CORRECT), self.now)
        return Pathway(model.cause, odds, targets, tuple(stages), ((RECURS, fixed, self.now + self.left),), round(loss, 2),
                       round(100 * float((1 - idle.parts[FUNCTION])[:, 1:].mean(0).sum()), 2))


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
