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

A fault inside a mechanism (any exception) is not hidden: it is recorded and a person takes over.
"""
from dataclasses import dataclass
import math

from . import act, compiler, grounder, planner, problem_finder, reasoner
from .contracts import Settings, pack
from . import instruments
from .regulator import Regulator
from .safe_state import SafeState

RESERVE, CAPACITY = "BCSO:0050", "BCSO:0048"
RANGE_Z = 1.645          # a prediction's range is its central 90%


@dataclass(frozen=True)
class Step:
    """One handoff in the run record. `input` and `output` are contract objects."""
    tick: int
    part: str
    input: tuple
    output: object


class Controller:
    def __init__(self, ontology, stake, practice, approver, *, ask_llm=None, llm_calls=1, tuning=False, swap=None,
                 tools=None, base=Settings(), past=None):
        """`ask_llm(brief, stake, readings)` gives an Answer or None. It is never handed
        this arm's ontology, so scrambling BCSO for EIC cannot change what the LLM is asked. `tuning` turns on the smart half
        of the Regulator, which is stage 6; the hard limits always hold. `swap(part, tick, output)` lets the
        Cause finder replay a case with one part's output replaced. `tools` are accepted inventions, and `base` the
        live version's settings; both come from the slow loop.
        `past`: (tick, part) -> output already on record, taken instead of thinking it through again."""
        self.ontology, self.stake, self.practice, self.approver = ontology, stake, tuple(practice), approver
        self.ask_llm, self.llm_left, self.tuning, self.swap = ask_llm, llm_calls if ask_llm else 0, tuning, swap
        self.tools, self.base, self.past = dict(tools or {}), base, past or {}
        self.regulator = self._limits()
        self.safe, self.steps, self.actions = SafeState(), [], []
        self.paused = False
        self.settings = base
        self.needs, self._asked, self._told = {}, set(), None
        self._lead, self._turns, self._unsure = None, 0, 0
        self._pending, self._llm = [], None
        self._seen = False
        self._reserve, self._trend, self._doubt, self._errors, self._tries = None, None, None, [], 0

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
        if self.safe.stopped or now.busy or now.tick >= port.brief()["ticks"]:
            return
        try:
            plan = self._think(port)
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

    def _think(self, port):
        readings, brief, stake = tuple(port.readings), port.brief(), self.stake
        tick = readings[-1].tick
        self.settings = self._regulate(brief, readings)
        settings = self.settings
        problem = self._part(tick, "problem_finder", problem_finder.find, brief, stake, readings, self.practice, settings)
        self._seen = self._seen or problem.present is True
        # Unknown before anything was ever seen wrong is "keep watching". Unknown after that goes on, but only to a test.
        if settings.stop or problem.present is False or not self._seen:
            return None
        grounding = self._part(tick, "grounder", grounder.ground, self.ontology, brief, stake, readings, settings,
                               self.practice)
        self._note_reserve(grounding)
        models = self._part(tick, "compiler", compiler.compile_models, self.ontology, brief, grounding, readings,
                            self.practice, settings)
        if self.tools:
            models = self._part(tick, "instruments", instruments.weigh, self.tools, models, grounding, readings)
        answer = self._part(tick, "reasoner", reasoner.reason, self.ontology, models, brief, problem, stake,
                            readings, settings)
        self._note_doubt(answer)
        self._note_needs(tick, problem, grounding, answer)
        if self.llm_left and problem.present and answer.state != "commit":
            self.llm_left -= 1
            self._llm = self._part(tick, "llm_partner", self.ask_llm, brief, stake, readings)
        answers = tuple(a for a in (answer, self._llm) if a)
        plan = self._part(tick, "planner", planner.choose, answers, models, brief, stake, problem, readings, settings)
        if plan.kind == "wait" and not plan.needs_person and grounding.push and problem.present:
            push = self._part(tick, "planner", planner.push, grounding.push, answers, models, brief, stake, readings, settings)
            plan = push or plan
        return plan

    def _part(self, tick, name, run, *inputs):
        output = self.past[tick, name] if (tick, name) in self.past else run(*inputs)
        if self.swap:
            output = self.swap(name, tick, output)
        self._record(tick, name, inputs, output)
        return output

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

    def _note_reserve(self, grounding):
        reserve, capacity = grounding.hidden.get(RESERVE), grounding.hidden.get(CAPACITY)
        now = reserve[0] if reserve and capacity else None
        self._trend = now - self._reserve if None not in (now, self._reserve) else None
        self._reserve = now

    # --- the run record ------------------------------------------------------
    def record(self):
        """Every handoff as text, with the seals. Models hold fitted arrays, so each is given by its account."""
        return [dict(tick=s.tick, part=s.part, output=_text(s.output)) for s in self.steps]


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
