"""The two ways of thinking EIC has, each put forward as proposals and nothing more.

Neither is given a way out. The numeric controller is asked through `propose`, which has no port, asks nobody and keeps
nothing. The symbolic side works on its own description of the system. Both see the same events up to the same moment.
What was not seen stays unknown on both sides, and what they predict stays in the proposal.
"""
from dataclasses import dataclass
from datetime import timedelta
import math

from .. import pathway, permissions, planner
from ..contracts import Reading
from .effects import reviewed
from .elapsed import Unmeasured, exact, instant, situations
from .events import GOOD
from .explore import TooLarge
from .operate import Model
from .proposals import UNMET, Judged, Proposal, Rival, Step, nothing
from .systems import members

STARTED, FINISHED = "started", "finished"         # fields of the entity `moves`: which move, and what it reported
LONGEST = 20                  # steps of a symbolic course written out


def readings(log, signals, origin, seconds, at, moves=None):
    """The events as ticks. A tick with no reading, or with one that may belong to the next tick, has None there.

    signals: name -> (entity, field). moves: the entity whose `started` and `finished` events tell of moves.
    """
    pace, start, at = exact(seconds), instant(origin), instant(at)
    now = int(exact((at - start).total_seconds()) // pace)
    known = log.cutoff()
    rows = {t: dict(signals=dict.fromkeys(signals)) for t in range(1, now + 1)}

    def tick(when, error):
        """The tick a moment belongs to, or None when its clock leaves that open."""
        early, late = (math.floor(exact((when - start).total_seconds() + e) / pace) for e in (-error, error))
        return early if early == late else None
    for name, place in signals.items():
        said = {}
        for when, e in log.in_order(place, known):
            if (t := tick(when, e.clock_error)) in rows:
                said.setdefault(t, []).append((when, e))
        for t, found in said.items():
            seen = log.see(*place, at=found[-1][0], known_by=known)
            number = isinstance(seen.value, (int, float)) and not isinstance(seen.value, bool)
            rows[t]["signals"][name] = seen.value if seen.known and number else None
    begun, ended = {}, {}
    for field, into in ((STARTED, begun), (FINISHED, ended)):
        for when, e in log.in_order((moves, field), known) if moves else ():
            if e.quality == GOOD and (t := tick(when, e.clock_error)) in rows:
                into.setdefault(t, []).append(e)
    out, running = [], set()
    for t, row in rows.items():
        over = ended.get(t, [])
        running -= {e.operation_id for e in over}
        asked = begun.get(t, [])
        out.append(Reading(t, row["signals"], tuple(e.value for e in over), bool(running),
                           dict(move=asked[-1].value["move"], arguments=asked[-1].value["arguments"], status="started") if asked else None))
        running |= {e.operation_id for e in asked}
    return tuple(out)


@dataclass(frozen=True)
class Same:
    """One action under the names both sides and the outside have for it."""
    move: str                         # the numeric controller's
    arguments: tuple                  # its arguments, (name, value) pairs
    action: str                       # the port's
    target: str
    body: dict

    def fits(self, step):
        return (step.action, step.target, step.body) == (self.action, self.target, self.body)


class Numeric:
    """The numeric controller as an adviser. The controller given here is a private one, connected to nothing."""
    name = "numeric"

    def __init__(self, controller, log, signals, origin, brief, same, moves=None, watch=None, uses=(), version="1"):
        """watch: (entity, field) of the signal that tells how a move did. uses: move -> ((resource, amount), ...)."""
        self.controller, self.log, self.signals, self.origin, self.brief = controller, log, signals, origin, brief
        self.same, self.moves, self.watch, self.uses, self.version = tuple(same), moves, watch, dict(uses), version
        self.models, self.odds, self.seen, self.changes, self.stopped = (), (), (), {}, ""

    def propose(self, revision, at):
        every = self.brief["tick_seconds"]
        self.models, self.odds, self.changes, self.stopped = (), (), {}, ""
        self.seen = readings(self.log, self.signals, self.origin, every, at, self.moves)
        idle = nothing(self.log.case.id, revision, (instant(at) + timedelta(seconds=every)).isoformat())
        if not self.seen or self.seen[-1].tick >= self.brief["ticks"] or self.seen[-1].busy or self.seen[-1].asked:
            return [idle]
        self.controller.failed(self._failed())
        plan, handoffs, self.changes = self.controller.propose(self.seen, self.brief)
        if self.changes.get("settings", self.controller.settings).stop:
            self.stopped = self.changes["settings"].stop                   # past a hard limit nobody acts, whoever proposes it
            raise RuntimeError(self.stopped)
        planned = next((s for s in reversed(handoffs) if s.part == "planner"), None)
        if plan is None or planned is None:
            return [idle]
        said = next(s.input for s in handoffs if s.part == "planner")
        self.models, self.odds = planner.weigh(*said[:4], said[5], said[6])
        out = [idle]
        if plan.kind != "wait":
            now = self.seen[-1].tick
            first = plan.move, dict(plan.arguments), now
            courses = [[first]]
            for c in plan.course:                       # the move now, and what each account would have follow it
                follows = [(s.move, dict(s.arguments), s.start) for s in c.stages]
                courses.append(follows if follows[:1] == [first] else [first, *follows])
            for course in courses:
                steps = self._steps(course, plan, revision, at)
                if steps:
                    out.append(Proposal(self.log.case.id, revision, f"{self.name} {self.version}", steps, plan.prediction,
                                        {m.cause: float(o) for m, o in zip(self.models, self.odds)}, steps[0].fallback,
                                        (instant(at) + timedelta(seconds=every)).isoformat(),
                                        float(sum(self.brief["moves"][m]["cost"] for m, _, _ in course)), plan.reason))
        return out

    def _failed(self):
        """Repairs in a row that did not do what was forecast. Read from the record each time, so that starting again does not
        hand out the tries anew. One whose outcome is not known yet counts neither way."""
        n = 0
        for action, target, body, fits in reviewed(self.log.case):
            body = {k: v for k, v in body.items() if k != "occurrence"} if isinstance(body, dict) else body
            same = next((x for x in self.same if (x.action, x.target, x.body) == (action, target, body)), None)
            if same and self.brief["moves"][same.move]["kind"] == "act" and fits is not None:
                n = 0 if fits else n + 1
        return n

    def kept(self):
        self.controller.adopt(self.changes)

    def _steps(self, course, plan, revision, at):
        """The course in real time, or () if a move in it has no name outside."""
        every, out = self.brief["tick_seconds"], []
        for n, (move, arguments, tick) in enumerate(course):
            same = next((x for x in self.same if x.move == move and dict(x.arguments) == dict(arguments)), None)
            if same is None:
                return ()
            begins = max(instant(self.origin) + timedelta(seconds=float(exact(tick) * exact(every))), instant(at))
            took = self.brief["moves"][move]["ticks"] * every
            expects = watch = None
            if self.watch and (move, dict(arguments)) == (plan.move, dict(plan.arguments)):
                name = next(k for k, v in self.signals.items() if v == self.watch)
                expects = plan.prediction.get("signals", {}).get(name)
                check = max(plan.prediction.get("horizon", 1) * every - took, 0)
                watch = (*self.watch, check, check + every)
            out.append(Step(f"{self.name}:{revision}:{n}", same.action, same.target, same.body,
                            (begins.isoformat(), (begins + timedelta(seconds=every)).isoformat()), (took, took),
                            "stop and tell the person", list(expects) if expects else "a change as forecast", watch if expects else None, (),
                            tuple(self.uses.get(move, ())), self.brief["moves"][move].get("reversible") is True))
        return tuple(out)

    def rivals(self):
        """Its accounts of what is wrong. When it has none, the person's limits still speak through it."""
        return [Rival(self.name, m.cause, float(o), lambda p, m=m: self._judge(m, p)) for m, o in zip(self.models, self.odds)] or \
            [Rival(self.name, "the limits", 1.0, lambda p: self._judge(None, p))]

    def _judge(self, model, p):
        """What this account expects of any course, whoever proposed it."""
        if p.steps and self.stopped:
            return Judged(veto=self.stopped)
        now = self.seen[-1].tick if self.seen else 0
        acts, begun, left = [], instant(self.origin), self.brief["ticks"] - now
        for s in p.steps:
            same = next((x for x in self.same if x.fits(s)), None)
            if same is None:
                return Judged()
            move, arguments = same.move, dict(same.arguments)
            permit = permissions.check(self.controller.stake, self.brief, move, arguments, self.seen, approved=True)     # a yes is the grant's to give
            if not permit.ok:
                return Judged(veto=permit.why)
            tick = max(now, math.floor((instant(s.start[0]) - begun).total_seconds() / self.brief["tick_seconds"]))
            end = tick + max(1, self.brief["moves"][move]["ticks"])
            if end <= now + left:
                acts.append((end, dict(move=move, arguments=arguments)))
        if model is None:
            return Judged()
        run = model.course((tuple(acts),), left)[0]
        return Judged(min(1.0, max(0.0, float((1 - run.parts[pathway.FUNCTION])[:, 1:].mean()))))


class Symbolic:
    """The described system as an adviser: every situation that fits what was seen, and the surest way on from there."""
    name = "symbolic"

    def __init__(self, system, log, entries, aims, seconds, action="move", since=None, pace=None, fallback="look again and choose another route",
                 uses=(), costs=(), version="1"):
        """entries: (record, members) -> (entity, field). aims: as for `operate`. seconds: (least, most) a move takes.

        since: (moment, situations) when more was known than now; with `pace`, what time alone has done since is worked out.
        """
        self.model, self.log, self.entries, self.seconds, self.action = Model(system), log, dict(entries), seconds, action
        self.aims = [(x["reach"], dict(x.get("with", {})), dict(x.get("some", {}))) for x in aims]
        self.since, self.pace, self.fallback, self.uses, self.costs, self.version = since, pace, fallback, dict(uses), dict(costs), version
        self.belief = frozenset()

    def view(self, at):
        """What can be seen now. An entry nobody has read soundly is left out, and so stays open."""
        found = {k: self.log.see(*place, at=at) for k, place in self.entries.items()}
        whole = lambda v: int(v) if isinstance(v, float) and v.is_integer() else v
        return {k: whole(s.value) for k, s in found.items() if s.known}

    def situations(self, at):
        """Every situation the system can be in, for every number of steps that may have gone by."""
        view = self.view(at)
        if self.since is None:
            return self.model.known(view)
        when, belief = self.since
        early, late = when if isinstance(when, tuple) else (when, when)
        waited = [max(0.0, (instant(at) - instant(t)).total_seconds()) for t in (late, early)]
        led = situations(self.model.engine, belief, self.pace.passed(*waited))
        fits = self.model.fitting(frozenset().union(*led.values()), view)
        if not fits:
            raise Unmeasured("what is seen does not fit the time that went by")
        return fits

    def good(self, s):
        e = self.model.engine
        return e.broken(s) < 0 and all(any(e.test(f, {**a, **b})(s) for b in members(self.model.system.sizes, tuple(some.items())))
                                       for f, a, some in self.aims)

    def propose(self, revision, at):
        self.belief = self.situations(at)
        out = [nothing(self.log.case.id, revision, (instant(at) + timedelta(seconds=float(self.seconds[1]))).isoformat())]
        steps, belief, begins = [], self.belief, (instant(at), instant(at) + timedelta(seconds=float(self.seconds[1])))
        while belief and not all(map(self.good, belief)) and len(steps) < LONGEST:
            i = self.model.route(belief, self.good, lambda m: True)
            there = None if i is None or i == "wait" else self.model.step(belief, i)
            if not there:
                break
            m, a = self.model.call(i)
            steps.append(self._step(m, a, there, begins, revision, len(steps)))
            begins = tuple(t + timedelta(seconds=float(self.seconds[1])) for t in begins)
            belief = there
        if steps:
            out.append(Proposal(self.log.case.id, revision, f"{self.name} {self.version}", tuple(steps), self._shown(belief),
                                dict(situations=len(self.belief)), self.fallback, begins[1].isoformat(),
                                float(sum(self.costs[s.target] for s in steps)) if {s.target for s in steps} <= self.costs.keys() else None,
                                "reaches the aim" if all(map(self.good, belief)) else "leads towards the aim"))
        return out

    def _step(self, m, a, there, begins, revision, n):
        """`there`: every situation it can lead to. It is watched by an entry it changes to one value in all of them."""
        shown, watch, expects = self._shown(there), None, "a change as described"
        before = self._shown(self.belief)
        told = next((k for k in self.entries if len(shown[k]) == 1 and before[k] != shown[k]), None)
        if told is not None:
            expects, watch = shown[told][0], (*self.entries[told], 0.0, float(self.seconds[1]))
        return Step(f"{self.name}:{revision}:{n}", self.action, m.name, {"with": a}, tuple(t.isoformat() for t in begins), self.seconds,
                    self.fallback, expects, watch, (), tuple(self.uses.get(m.name, ())))

    def _shown(self, belief):
        slot = self.model.engine.slot
        return {k: sorted({s[slot[k]] for s in belief}, key=repr) for k in self.entries}

    def rivals(self):
        return [Rival(self.name, "the description", 1.0, self._judge)] if self.belief else []

    def _judge(self, p):
        """Every situation has to allow each step and stay within the limits; the loss is the share that misses the aim."""
        belief, calls = self.belief, {(m.name, tuple(sorted(a.items()))): i for i, (m, a) in enumerate(self.model.engine.calls)}
        for s in p.steps:
            i = calls.get((s.target, tuple(sorted((s.body or {}).get("with", {}).items())))) if s.action == self.action and isinstance(s.body, dict) else None
            if i is None:
                return Judged()
            try:
                there = self.model.step(belief, i, careful=False)
                careful = self.model.step(belief, i)
            except TooLarge:
                return Judged()
            if not there:
                return Judged(veto=f"{s.target} cannot be made in every situation that fits what was seen")
            if not careful:
                return Judged(veto=f"{s.target} would break a limit in a situation that fits what was seen")
            belief = there
        return Judged(sum(not self.good(s) for s in belief) / len(belief))
