"""The slow loop: boxes 10 to 14 between cases (stages 4 to 6). Nothing here runs during a case.

  case -> 10 cause finder -> 11 evidence gate -> 12 living chart -> what the next case starts from
  13 inventor: only when a case ended stuck for want of a tool
  14 rebuilder: only when a person has approved the attempt, and again before a release

Everything here waits for the person: a belief that passed the gate is used only after a yes to that belief,
and a rebuild needs one yes to try and one to release.

What the next case starts from is `knowledge()`: practice plus EIC's own confirmed cases, BCSO plus
accepted links and classes, and the live version's settings. All of it is worked out from beliefs the
chart holds now, so a belief that is reopened or retracted stops being used at once.

`trial(claim, n, seed)` is supplied by whoever owns the practice worlds. It must never use scored cases.
"""
from collections import Counter
from dataclasses import asdict, dataclass
import json

from . import cause_finder, evidence_gate, inventor
from .contracts import Claim, Episode, Problem, Reading, Settings, pack
from .chart import key
from .controller import Controller
from .ontology import Link

SURE = 0.9          # a role enters EIC's own label for a case only if the Grounder was this sure


@dataclass(frozen=True)
class Knowledge:
    """What a Controller is built from."""
    ontology: object
    practice: tuple
    tools: dict
    settings: Settings

    def controller(self, stake, approver, **options):
        return Controller(self.ontology, stake, self.practice, approver, tools=self.tools, base=self.settings, **options)


class SlowLoop:
    def __init__(self, ontology, practice, chart, trial, approve, *, rebuilder=None):
        self.ontology, self.practice, self.chart = ontology, tuple(practice), chart
        self.trial, self.approve, self.rebuilder = trial, approve, rebuilder
        self.seen, self.waiting, self.faults, self._episodes = 0, [], [], {}
        self.needs, self.agreed = [], {}

    # --- what the next case starts from ------------------------------------
    def knowledge(self, *, add=None, leave_out=None):
        """`add` and `leave_out` are claims, for a trial of what one claim is worth."""
        labels, links, tools, lessons = {}, [], {}, []
        rows = [r for r in self.chart.held() if self._agreed(r)]
        without = {key(c) for c in (add, leave_out) if c}
        rows = [r for r in rows if r["id"] not in without]
        if add:
            rows.append(dict(id=key(add), claim=json.loads(pack(add))))
        for row in rows:
            said = row["claim"]["statement"]
            if said.get("form") == "lessons":
                lessons += [self._episode(e) for e in said["episodes"]]
            elif said.get("form") == "link":
                links += [Link(k["source"], k["relation"], k["target"]) for k in said["record"]["links"]]
            elif said.get("form") == "class":
                labels[row["id"]] = said["record"]["definition"]
                links += [Link(k["source"], k["relation"], row["id"]) for k in said["record"]["links"]]
            if "tree" in said:
                tools[row["id"]] = said
        known = self.ontology.labels.keys() | labels.keys()
        links = [k for k in links if k.source in known and k.target in known]      # a link between plain signals is only a tool
        ontology = self.ontology.extended(labels, links) if labels or links else self.ontology
        return Knowledge(ontology, self.practice + tuple(lessons), tools, self._settings())

    def _agreed(self, row):
        """The person's yes to this belief, asked for once. Without it the belief stays on the chart, proven and unused."""
        if row["id"] not in self.agreed:
            self.agreed[row["id"]] = self.approve(f"use what was learned: {_said(row['claim']['statement'])}") is True
        return self.agreed[row["id"]]

    def _settings(self):
        if self.rebuilder is None:
            return Settings()
        store = self.rebuilder.store
        return Settings(**{k: v for k, v in store.body(store.live())["values"].items() if k in ("effort", "caution", "pace")})

    def _episode(self, said):
        """The same object each time, so a case already studied is not studied again."""
        if said["case"] not in self._episodes:
            self._episodes[said["case"]] = Episode(said["case"], said["brief"], tuple(
                Reading(**{**r, "results": tuple(r["results"])}) for r in said["readings"]), said["key"])
        return self._episodes[said["case"]]

    # --- after each case ------------------------------------------------------
    def review(self, case, controller, port_readings, brief, rerun):
        """10: what went wrong, or right and why. `rerun(tick, part, replacement)` replays this case."""
        self.seen += 1
        if controller.needs:
            self.needs.append((case, controller.needs))
        steps = [dict(part=s.part, input=s.input, output=s.output) for s in controller.steps]
        found = []
        for action in controller.actions:
            if action.outcome is None:
                continue
            fault = cause_finder.explain(action.outcome, steps, lambda part, new: rerun(action.asked, part, new))
            found.append(fault)
            self.faults.append((case, action.asked, fault))
            if fault.part in ("role", "equation"):
                self._doubt(fault)
            elif fault.right_reason and action.plan.kind == "act":
                self.waiting.append(self._lesson(case, controller, action, port_readings, brief))
        return found

    def _doubt(self, fault):
        """A belief learned from cases is under suspicion once most recent faults blame what it feeds."""
        recent = Counter(f.part for *_, f in self.faults[-10:])
        if recent["role"] + recent["equation"] <= 5:
            return
        feeds = dict(role=("class", "lessons"), equation=("link", "lessons"))[fault.part]
        for row in self.chart.held():
            if row["claim"]["statement"].get("form") not in feeds:
                continue
            self.chart.reopen(row["id"], f"recent failures blame a {fault.part}: {fault.evidence[-1]}")

    def _lesson(self, case, controller, action, readings, brief):
        """A case EIC solved, labelled with EIC's own answer. Nobody's answer key is used."""
        before = [s for s in controller.steps if s.tick <= action.asked]
        roles = next(s.output.roles for s in reversed(before) if s.part == "grounder")
        problem = next(s.output for s in reversed(before) if s.part == "problem_finder")
        done = action.asked + brief["moves"][action.plan.move]["ticks"]
        answer = dict(cause=action.plan.prediction["cause"], repair=action.plan.move, arguments=action.plan.arguments,
                   onset=problem.since, repaired_at=done, roles={k: r.role if r.sure >= SURE else None for k, r in roles.items()})
        return Episode(str(case), brief, tuple(readings), answer)

    # --- 11 and 12 -------------------------------------------------------------
    def learn(self, *, at_least=5):
        """Put the waiting lessons to the gate together. One lesson alone is too small to test."""
        if len(self.waiting) < at_least:
            return None
        lessons, self.waiting = self.waiting, []
        # asdict turns tuples of forms into tuples of dicts; the chart stores them as text.
        return self.submit(Claim("repair", dict(form="lessons", episodes=[asdict(e) for e in lessons]), None,
                                 self._in_use()))

    def _in_use(self):
        """The learned classes, links and tools these cases were solved with. If one falls, so do the lessons."""
        return tuple(r["id"] for r in self.chart.held() if self._agreed(r)
                     and r["claim"]["statement"].get("form") != "lessons")

    def submit(self, claim):
        """One claim through the gate and into the chart, whatever the verdict."""
        claim = Claim(claim.kind, claim.statement, claim.before if claim.before is not None else self.chart.before(claim),
                      claim.depends_on)
        verdict = evidence_gate.decide(claim, self.trial, seed=self.seen)
        return self.chart.save(verdict, at=self.seen), verdict

    def recheck(self):
        """Test again what is due. A belief that no longer holds falls, with everything built on it."""
        return [self.submit(_claim(self.chart.belief(name))) for name in self.chart.due(self.seen)]

    # --- 13 ----------------------------------------------------------------------
    def wanted(self, *, at_least=3):
        """The problem for the Inventor once enough cases asked for a tool, or None. Asking is a signal no role fits,
        a missing tool, or a call to start again from the causes."""
        if len(self.needs) < at_least:
            return None
        kinds = Counter(k for _, need in self.needs for k in need)
        self.needs, cases = [], len(self.needs)
        return Problem(True, None, "missing_tool", None, None, (), f"{cases} cases could not be settled: {dict(kinds)}")

    def invent(self, problem, trial):
        """`trial(candidate, n, seed)` is the problem's own fresh cases. An invention still has to pass the gate."""
        known = self.knowledge()
        claim = inventor.invent(problem, known.tools, known.ontology, trial)
        if claim is None or claim.statement.get("form") == "existing":
            return claim, None
        return claim, self.submit(Claim(claim.kind, claim.statement, claim.before))

    # --- 14 ----------------------------------------------------------------------
    def rebuild(self, evaluate):
        if self.rebuilder is None or self.approve("try a rebuild") is not True:
            return None
        return self.rebuilder.step(self.rebuilder.store.live(), evaluate, self.approve)


def _said(statement):
    form = statement.get("form")
    return f"{len(statement['episodes'])} solved cases" if form == "lessons" else f"a {form}: {statement.get('words', '')}"


def _claim(row):
    return Claim(**{**row["claim"], "depends_on": tuple(row["claim"]["depends_on"])})
