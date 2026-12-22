"""The Controller: runs boxes 1 to 7 and 15 in the map's order, once per tick (stage 3).

  finish or recheck the move under way -> hard limits -> problem finder -> grounder -> compiler ->
  reasoner, and separately the LLM partner -> planner -> act

Use one per case, as the controller of cases.run. It can be paused and resumed, records every
handoff, and stops in the safe state when a limit, a refusal or a fault inside a part ends its turn.

The LLM is asked at most `llm_calls` times, only while something is wrong and EIC cannot commit alone.
It is asked without EIC's answer. A missing LLM changes nothing but the number of answers.

A fault inside a mechanism (any exception) is not hidden: it is recorded and a person takes over.
"""
from dataclasses import dataclass
import math

from . import act, compiler, grounder, planner, problem_finder, reasoner
from .contracts import Settings, pack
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
    def __init__(self, ontology, stake, practice, approver, *, ask_llm=None, llm_calls=1, tuning=False, swap=None):
        """`ask_llm(brief, stake, readings)` gives an Answer or None. It is never handed
        this arm's ontology, so scrambling BCSO for EIC cannot change what the LLM is asked. `tuning` turns on the smart half
        of the Regulator, which is stage 6; the hard limits always hold. `swap(part, tick, output)` lets the
        Cause finder replay a case with one part's output replaced."""
        self.ontology, self.stake, self.practice, self.approver = ontology, stake, tuple(practice), approver
        self.ask_llm, self.llm_left, self.tuning, self.swap = ask_llm, llm_calls if ask_llm else 0, tuning, swap
        limits = dict(max_tries=stake.max_tries)
        if stake.max_cost is not None:
            limits["max_cost"] = stake.max_cost
        self.regulator = Regulator(limits)
        self.safe, self.steps, self.actions = SafeState(), [], []
        self.paused = False
        self.settings = Settings()
        self._pending, self._llm = [], None
        self._seen = False
        self._reserve, self._trend, self._doubt, self._errors, self._tries = None, None, None, [], 0

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False

    # --- once a tick -----------------------------------------------------
    def __call__(self, port):
        if self.paused:
            return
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
        elif plan and plan.kind != "wait":
            action = act.begin(plan, port, self.stake, self.approver, self.safe)
            self.actions.append(action)
            if action.status == "started":
                self._pending.append(action)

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
        grounding = self._part(tick, "grounder", grounder.ground, self.ontology, brief, stake, readings, settings)
        self._note_reserve(grounding)
        models = self._part(tick, "compiler", compiler.compile_models, self.ontology, brief, grounding, readings,
                            self.practice, settings)
        answer = self._part(tick, "reasoner", reasoner.reason, self.ontology, models, brief, problem, stake,
                            readings, settings)
        self._doubt = 1 - max((h.odds for h in answer.rivals), default=0.0)
        if self.llm_left and problem.present and answer.state != "commit":
            self.llm_left -= 1
            self._llm = self._part(tick, "llm_partner", self.ask_llm, brief, stake, readings)
        answers = tuple(a for a in (answer, self._llm) if a)
        return self._part(tick, "planner", planner.choose, answers, models, brief, stake, problem, readings, settings)

    def _part(self, tick, name, run, *inputs):
        output = run(*inputs)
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
            reserve=self._reserve, reserve_trend=self._trend, doubt=self._doubt, errors=list(self._errors)))
        return tuned if self.tuning or tuned.stop else Settings()

    def _may(self, move):
        return self.stake.permissions.get(move) in ("free", "ask")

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
