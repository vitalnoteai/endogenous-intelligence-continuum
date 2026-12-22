"""The Controller: runs boxes 1 to 7 and 15 in the map's order, once per tick (stage 3).

  finish or recheck the move under way -> hard limits -> problem finder -> grounder -> compiler ->
  reasoner, and separately the LLM partner -> planner -> act

Use one per case, as the controller of cases.run. It can be paused, stopped and told to go on, records every
handoff, and stops in the safe state when a limit, a refusal or a fault inside a part ends its turn. The message
it writes then goes into the record and to the person.

When the Planner can go no further without the person, the person is asked, once for each reason. A yes means "go on
as you are". Anything else stops EIC. When nothing better is open and two roles are tied, the Grounder's safe push
is made if the Planner finds it does no harm by itself.

`needs` keeps what this case could not settle: signals no role fits, a missing tool, a call to start again from the
causes. The slow loop reads it between cases.

The LLM is asked at most `llm_calls` times, only while something is wrong and EIC cannot commit alone.
It is asked without EIC's answer. A missing LLM changes nothing but the number of answers.

With `ahead`, for a world that does not wait: while a move runs, EIC thinks through what it would do next if the
likeliest result came back. If that result does come, and the signals look no better than expected, the next move goes
out at once. Otherwise the thought is dropped and EIC thinks again from what it sees.

A fault inside a mechanism (any exception) is not hidden: it is recorded and a person takes over.
"""
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
from functools import partial
import math

from . import act, compiler, grounder, pathway, picture, planner, problem_finder, reasoner
from .contracts import Reading, Settings, falls, pack
from . import instruments
from .regulator import Regulator
from .safe_state import SafeState

RESERVE, CAPACITY = "BCSO:0050", "BCSO:0048"
RANGE_Z = 1.645          # a prediction's range is its central 90%
NOTES = ("settings", "needs", "_lead", "_turns", "_unsure", "_seen", "_reserve", "_trend", "_doubt")     # what thinking changes


@dataclass(frozen=True)
class Step:
    """One handoff in the run record. `input` and `output` are contract objects."""
    tick: int
    part: str
    input: tuple
    output: object


class Controller:
    def __init__(self, ontology, stake, practice, approver, *, ask_llm=None, llm_calls=1, tuning=False, swap=None,
                 tools=None, base=Settings(), past=None, ahead=False, pathways=True):
        """`ask_llm(brief, stake, readings)` gives an Answer or None. It is never handed
        this arm's ontology, so scrambling BCSO for EIC cannot change what the LLM is asked. `tuning` turns on the smart half
        of the Regulator, which is stage 6; the hard limits always hold. `swap(part, tick, output)` lets the
        Cause finder replay a case with one part's output replaced. `tools` are accepted inventions, and `base` the
        live version's settings; both come from the slow loop.
        `pathways`: plan the whole course each diagnosis calls for. "free" does so without BCSO's order and conditions; both
        other settings are controls.
        `past`: (tick, part) -> output already on record, taken instead of thinking it through again."""
        self.ontology, self.stake, self.practice, self.approver = ontology, stake, tuple(practice), approver
        self.ask_llm, self.llm_left, self.tuning, self.swap = ask_llm, llm_calls if ask_llm else 0, tuning, swap
        self.tools, self.base, self.past = dict(tools or {}), base, past or {}
        self.regulator = self._limits()
        self.safe, self.steps, self.actions = SafeState(), [], []
        self.paused = False
        self.ahead, self._next, self.pathways = ahead, None, pathways
        self.settings = base
        self.needs, self._asked, self._told = {}, set(), None
        self._lead, self._turns, self._unsure = None, 0, 0
        self._pending, self._llm = [], None
        self._seen, self._thought = False, ()
        self._reserve, self._trend, self._doubt, self._errors, self._tries = None, None, None, [], 0

    def drill(self):
        """Think through one practice case and forget it, so nothing is worked out for the first time in an emergency."""
        def looks(e):
            return sum(e.brief["moves"][x["move"]]["kind"] == "test" for r in e.readings for x in r.results)
        known = [e for e in self.practice if e.key and e.key.get("onset") is not None and e.key.get("repair")]
        if not known:
            return
        case = max(known, key=looks)
        with self._imagining():
            self._seen = True
            for end in (case.key["onset"] + 4, len(case.readings) - 1):
                self._think(case.readings[:end], case.brief)

    @contextmanager
    def _imagining(self):
        """Think without it counting: no LLM is asked, and the record, the notes and the standing against the limits are
        afterwards as they were."""
        steps, notes, asks, limits = self.steps, {k: deepcopy(getattr(self, k)) for k in NOTES}, self.llm_left, self.regulator
        self.steps, self.llm_left, self.regulator = [], 0, limits.copy()
        try:
            yield
        finally:
            self.steps, self.llm_left, self.regulator = steps, asks, limits
            for k, v in notes.items():
                setattr(self, k, v)

    def propose(self, readings, brief):
        """(the Plan, the handoffs that led to it, what thinking it would change in the notes), for someone else to decide on.

        No port is involved, nobody is asked and nothing is kept, so it can be called beside a live case. A hard limit that
        is crossed shows in the changed settings, and then there is no plan."""
        with self._imagining():
            before = {k: deepcopy(getattr(self, k)) for k in NOTES}
            plan = self._think(tuple(readings), deepcopy(brief))
            return plan, self.steps, {k: v for k in NOTES if (v := getattr(self, k)) != before[k]} | dict(regulator=self.regulator)

    def failed(self, tries):
        """How many repairs in a row did not work, when someone else makes the moves and looks at what came of them."""
        self._tries = tries

    def adopt(self, changes):
        """Take over what `propose` would have changed, once whoever decides has gone on from there."""
        for k in changes.keys() & {*NOTES, "regulator"}:
            setattr(self, k, changes[k])

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False

    def stop(self, port, why="a person said to stop"):
        self.safe.stop(why, stake=self.stake, readings=port.readings)
        self._hand_over(port)

    def go_on(self, person, *, stake=None, tick=None):
        """After a stop. `person(handover)` must answer exactly True. The hard limits start again from the person's
        own `stake`; a limit still crossed stops EIC again, so to go past one the person has to change it."""
        if self.safe.resume(person, tick=tick):
            self.stake = stake or self.stake
            self.regulator, self.settings = self._limits(), self.base
            self._tries, self._turns, self._unsure, self._errors, self._asked, self._told = 0, 0, 0, [], set(), None
        return not self.safe.stopped

    def _limits(self):
        given = dict(self.stake.guards, max_tries=self.stake.max_tries)
        if self.stake.max_cost is not None:
            given["max_cost"] = self.stake.max_cost
        return Regulator(given)

    def _hand_over(self, port):
        if self.safe.stopped and self._told is not self.safe.handover:
            self._told = self.safe.handover
            self._record(port.readings[-1].tick if port.readings else 0, "safe_state", (), self._told)
            if hasattr(port, "tell"):
                port.tell(self._told)

    # --- once a tick -----------------------------------------------------
    def __call__(self, port):
        if not self.paused:
            self._turn(port)
            self._hand_over(port)

    def _turn(self, port):
        self._recheck(port)
        now = port.readings[-1]
        if self.safe.stopped or now.tick >= port.brief()["ticks"]:
            return
        try:
            if stop := self._regulate(port.brief(), tuple(port.readings)).stop:      # also while a move is under way
                self.safe.stop(stop, stake=self.stake, readings=port.readings)
                return
            if _busy(now):
                return
            plan = self._prepared(port) or self._think(tuple(port.readings), port.brief())
        except Exception as error:
            self._record(port.readings[-1].tick, "controller", (), f"{type(error).__name__}: {error}")
            self.safe.stop(f"a part of EIC failed ({type(error).__name__})", stake=self.stake, readings=port.readings)
            return
        if self.settings.stop:
            self.safe.stop(self.settings.stop, stake=self.stake, readings=port.readings, plan=plan)
        elif plan and plan.kind == "wait" and plan.needs_person:
            self._ask(plan, port)
        elif plan and plan.kind != "wait":
            action = act.begin(plan, port, self.stake, self.approver, self.safe)
            self.actions.append(action)
            if action.status == "started":
                self._pending.append(action)
                if self.ahead and not self.llm_left:
                    self._think_ahead(plan, port)

    def _ask(self, plan, port):
        """EIC cannot settle this alone. The numbers in a reason change from tick to tick; the reason does not."""
        about = plan.reason.split(".")[0]
        if about in self._asked:
            return
        self._asked.add(about)
        said = self.approver(plan)
        self._record(port.readings[-1].tick, "person", (plan,), "go on" if said is True else "no yes given")
        if said is not True:
            self.safe.stop(plan.reason.rstrip("."), stake=self.stake, readings=port.readings, plan=plan)

    def _think_ahead(self, plan, port):
        """The next plan, if this move reports what the leading account expects."""
        planned = next((s for s in reversed(self.steps) if s.part == "planner"), None)
        if planned is None or planned.output is not plan or not isinstance(planned.input[0], tuple):
            return                                     # a push, or a plan put in its place: nothing to think on from
        answer, models, readings, brief = planned.input[0][0], planned.input[1], tuple(port.readings), port.brief()
        said = compiler.likeliest(models, answer.rivals, plan.move) if plan.kind == "test" else {}
        lead = next((m for m in models if m.cause == answer.rivals[0].cause), None)
        if said is None or lead is None:
            return
        ticks, now = max(1, brief["moves"][plan.move]["ticks"]), readings[-1].tick
        if now + ticks >= brief["ticks"]:
            return
        seen = lead.forecast(planned.input[5], plan, now + ticks - planned.tick).signals
        done = dict(move=plan.move, arguments=dict(plan.arguments), **({k: v for k, (_, v) in said.items()} or dict(done=True)))
        imagined = readings + tuple(
            Reading(now + t, {s: v[now + t - planned.tick - 1][1] for s, v in seen.items()}, (done,) if t == ticks else (), t < ticks)
            for t in range(1, ticks + 1))
        try:
            with self._imagining():
                follow = self._think(imagined, brief)
                if follow and follow.kind != "wait" and not self.settings.stop:
                    found = next(s.output for s in self.steps if s.part == "problem_finder")
                    self._next = now + ticks, {k: r for k, (r, _) in said.items()}, found, follow, self.steps, \
                        {k: getattr(self, k) for k in NOTES}
        except Exception as error:                     # the real thought that follows meets the same fault, and stops EIC
            self._record(now, "controller", (), f"thinking ahead: {type(error).__name__}: {error}")

    def _prepared(self, port):
        """The plan thought through while the last move ran, if what was expected is what came."""
        ready, self._next, readings = self._next, None, tuple(port.readings)
        if not ready or ready[0] != readings[-1].tick:
            return None
        _, said, expected, plan, steps, notes = ready
        result = next(iter(readings[-1].results), {})
        problem = problem_finder.find(port.brief(), self.stake, readings, self.practice, self.settings)
        # Looking worse than expected is no reason to wait. Looking better is one not to act, though a look stays open.
        if _alarm(problem) < min(_alarm(expected), 1 if plan.kind == "test" else 2) or problem.stuck == "impossible" \
                or any(not _agrees(result.get(k), report) for k, report in said.items()):
            return None
        self.steps += steps
        for k, v in notes.items():
            setattr(self, k, v)
        return plan

    def _think(self, readings, brief):
        stake, tick = self.stake, readings[-1].tick
        self.settings = self._regulate(brief, readings)
        settings = self.settings
        problem = self._part(tick, "problem_finder", problem_finder.find, brief, stake, readings, self.practice, settings)
        self._seen = self._seen or problem.present is True or problem.surprise == "slight"
        # Signals that cannot be trusted, before anything was ever seen wrong, are "keep watching". After that EIC goes
        # on, but only to a test.
        going = self.pathways and self._seen and problem.present is False and pathway.is_open(
            compiler.learned(self.ontology, brief, self.practice), readings)
        if settings.stop or problem.present is False and not going or not self._seen:
            return None
        grounding = self._part(tick, "grounder", grounder.ground, self.ontology, brief, stake, readings, settings,
                               self.practice)
        self._note_reserve(grounding)
        models = self._part(tick, "compiler", compiler.compile_models, self.ontology, brief, grounding, readings,
                            self.practice, settings)
        self._forget(models)
        if self.tools:
            models = self._part(tick, "instruments", instruments.weigh, self.tools, models, grounding, readings)
        if self.pathways:
            seen = self._part(tick, "picture", picture.paint, models, grounding, readings)
            again = problem_finder.reread(problem, seen, brief, stake, readings)
            if again is not problem:
                problem = self._part(tick, "problem_finder", lambda *_: again, problem, seen)
        answer = self._part(tick, "reasoner", reasoner.reason, self.ontology, models, brief, problem, stake,
                            readings, settings)
        self._note_doubt(answer)
        self._note_needs(tick, problem, grounding, answer)
        if self.llm_left and problem.present and answer.state != "commit":
            self.llm_left -= 1
            self._llm = self._part(tick, "llm_partner", self.ask_llm, brief, stake, readings)
        answers = tuple(a for a in (answer, self._llm) if a)
        # How courses are worked out is a way of planning, not something handed over, so the record keeps only the forms.
        courses = (lambda game: pathway.Courses(game, self.ontology, free=self.pathways == "free")) if self.pathways else None
        plan = self._part(tick, "planner", partial(planner.choose, courses=courses), answers, models, brief, stake, problem, readings, settings)
        known = compiler.learned(self.ontology, brief, self.practice)
        staged = {*known.undoes, *known.undoes.values(), *known.secures}       # a step of a course is no way to try out a role
        if plan.kind == "wait" and not plan.needs_person and grounding.push and problem.present and grounding.push["move"] not in staged:
            push = self._part(tick, "planner", planner.push, grounding.push, answers, models, brief, stake, readings, settings)
            plan = push or plan
        return plan

    def _part(self, tick, name, run, *inputs):
        output = self.past[tick, name] if (tick, name) in self.past else run(*inputs)
        if self.swap:
            output = self.swap(name, tick, output)
        self._record(tick, name, inputs, output)
        return output

    def _forget(self, models):
        """What models worked out for one thought is not kept for the next: a whole case of it would fill the memory."""
        for model in self._thought:
            if getattr(model, "_case", None) is not None:
                model._case.futures.clear()
        self._thought = models

    def _record(self, tick, part, inputs, output):
        self.steps.append(Step(tick, part, inputs, output))

    # --- what came of earlier moves ----------------------------------------
    def _recheck(self, port):
        for action in list(self._pending):
            outcome = act.recheck(action, port)
            if outcome is None:
                continue
            self._pending.remove(action)
            self._record(port.readings[-1].tick, "act", (action.plan,), outcome)
            if (miss := _miss(outcome)) is not None:
                self._errors.append(miss)
            if action.plan.kind == "act":        # the repeat limit is on repairs that did not work, in a row
                self._tries = self._tries + 1 if outcome.matched is False else 0 if outcome.matched else self._tries

    def _regulate(self, brief, readings):
        started = [r.asked["move"] for r in readings if r.asked and r.asked["status"] == "started"]
        tests = [m["ticks"] for n, m in brief["moves"].items() if m["kind"] == "test" and self._may(n)]
        acts = [m["ticks"] for n, m in brief["moves"].items() if m["kind"] == "act" and self._may(n)]
        tuned = self.regulator.adjust(dict(
            ticks=readings[-1].tick, ticks_left=brief["ticks"] - readings[-1].tick, tries=self._tries,
            cost=sum(brief["moves"][m]["cost"] for m in started), lead=min(tests, default=0) + min(acts, default=0),
            reserve=self._reserve, reserve_trend=self._trend, doubt=self._doubt, errors=list(self._errors),
            unsure=self._unsure, turns=self._turns))
        if tuned.stop:
            return tuned
        base = self.base
        return Settings(tuned.effort * base.effort, tuned.caution * base.caution, tuned.pace * base.pace) if self.tuning else base

    def _may(self, move):
        return self.stake.permissions.get(move) in ("free", "ask")

    def _note_doubt(self, answer):
        lead = max(answer.rivals, key=lambda h: h.odds, default=None)
        self._doubt = 1 - (lead.odds if lead else 0.0)
        self._unsure = self._unsure + 1 if self._doubt > 0.5 else 0
        if lead and self._lead and lead.cause != self._lead:
            self._turns += 1
        self._lead = lead.cause if lead else self._lead

    def _note_needs(self, tick, problem, grounding, answer):
        for signal in grounding.unfit:
            self.needs.setdefault("unfit", {}).setdefault(signal, tick)
        if problem.stuck:
            self.needs.setdefault("stuck", {}).setdefault(problem.stuck, tick)
        if answer.state == "revise":
            self.needs.setdefault("revise", tick)
            if said := next((h.mechanism for h in answer.rivals if h.mechanism), None):
                self.needs.setdefault("mechanism", {}).setdefault(said, tick)

    def _note_reserve(self, grounding):
        reserve, capacity = grounding.hidden.get(RESERVE), grounding.hidden.get(CAPACITY)
        now = reserve[0] if reserve and capacity else None
        self._trend = now - self._reserve if None not in (now, self._reserve) else None
        self._reserve = now

    # --- the run record ------------------------------------------------------
    def record(self):
        """Every handoff as text, with the seals. Models hold fitted arrays, so each is given by its account."""
        return [dict(tick=s.tick, part=s.part, output=_text(s.output)) for s in self.steps]


def _busy(now):
    """A move is under way, or was started after this reading."""
    return now.busy or bool(now.asked) and now.asked["status"] == "started"


def _alarm(problem):
    return 2 if problem.present else 1 if problem.surprise == "slight" else 0


def _agrees(value, report):
    """Did a test report what was expected: a number in the expected range, or the same word."""
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    inside = falls(value, report) if number else None
    return inside if inside is not None else value == report


def _miss(outcome):
    """How far off the sealed ranges were, as miss / expected miss. None when nothing could be compared."""
    spans = (outcome.plan.prediction or {}).get("signals") or {}
    seen = (outcome.actual or {}).get("signals") or {}
    units = [(seen[k] - (lo + hi) / 2) * 2 * RANGE_Z / (hi - lo)
             for k, (lo, hi) in spans.items() if seen.get(k) is not None and hi > lo]
    return math.sqrt(sum(u * u for u in units) / len(units)) if units else None


def _text(value):
    if isinstance(value, tuple):
        return [_text(v) for v in value]
    if hasattr(value, "odds") and hasattr(value, "links"):
        return dict(cause=value.cause, repair=value.repair, odds=value.odds)
    return value if value is None or isinstance(value, str) else pack(value)
