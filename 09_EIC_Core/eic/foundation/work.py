"""The loop's words for a whole piece of work, whatever it is about.

The desired state is a list of claims that have to be true. The underlying problem is the first thing one of them
rests on that is missing, false or disputed. The routes are the abilities that can supply it. Every ability returns
claims, which change the current state, and the case is read again from the start.
"""
from dataclasses import dataclass, field
import uuid

from .journal import Journal
from .loop import Course, Step, pursue
from .record import Stale
from .rules import CONFLICT, FALSE, TRUE, UNKNOWN, holds, open_parts


@dataclass(frozen=True)
class Ability:
    """Something EIC can do, said by what it needs and what it settles, so the loop can choose it without knowing it."""
    name: str
    stage: str
    gives: tuple                      # names of the claims it can settle
    needs: dict                       # claim name -> the status it must have first
    run: object                       # (case, control) -> None; it writes what it found in the case
    cost: float = 1.0
    outside: bool = False             # it changes something beyond the case
    grounds: object = None            # (case) -> facts for the permission rule, when it acts outside
    also: tuple = ()                  # other claims it may write beside those it settles
    direct: bool = False              # it goes through the way out (effects.py), which keeps its own record of what it began
    finishing: bool = False           # it finishes what there is, so it may use the reserve


@dataclass(frozen=True)
class Gap:
    """The underlying problem: what is not as it should be, what sort of lack that is, and the way down to it."""
    target: str
    name: str
    state: str
    lack: str                         # "fact", "model", "ability" or "permission"
    path: tuple
    route: object = field(default=None, compare=False)

    def __str__(self):
        return f"{self.name} is {self.state} ({self.lack})"


class Work:
    lasting = True

    def __init__(self, abilities, targets, maker=None):
        """maker: what to do about a claim nothing here can settle; see `skills.Maker`."""
        self.given, self.targets, self.maker = list(abilities), list(targets), maker
        self.abilities = self.given
        self.done = []                # (stage, ability, what it was for), in the order it happened

    def picture(self, case, control):
        if self.maker:                # an ability made for this case works from the moment it is there
            self.abilities = self.given + self.maker.abilities(case)
        names = {n for a in self.abilities for n in (*a.gives, *a.needs)} | set(self.targets)
        return {n: case.status(n) for n in names}

    def problem(self, case, picture):
        for t in self.targets:
            if picture[t] != TRUE:
                return self._down(picture, t, t, TRUE, ())
        return None

    def _down(self, picture, target, name, wanted, path):
        """Follow what `name` rests on to the first thing that stands in the way."""
        if name in path:
            return Gap(target, name, picture[name], "ability", path)
        able = [a for a in self.abilities if name in a.gives]
        ready = [a for a in able if self.ready(a, picture)]
        if ready:
            lack = "model" if picture[name] in (CONFLICT, FALSE) else "fact"
            return Gap(target, name, picture[name], lack, path + (name,), min(ready, key=lambda a: a.cost))
        deeper = []
        for a in sorted(able, key=lambda a: a.cost):
            for need, state in a.needs.items():
                if picture[need] != state:
                    gap = self._down(picture, target, need, state, path + (name,))
                    if gap.route:
                        return gap
                    deeper.append(gap)
                    break
        return deeper[0] if deeper else Gap(target, name, picture[name], "ability", path + (name,))

    @staticmethod
    def ready(ability, picture):
        return all(picture[n] == s for n, s in ability.needs.items())

    def routes(self, case, picture, problem):
        first = problem.route
        others = [a for a in self.abilities if first and problem.name in a.gives and a is not first and self.ready(a, picture)]
        for a in ([first] if first else []) + sorted(others, key=lambda a: a.cost):
            yield Step(a.name, a.cost, a, problem.name, finishing=a.finishing)

    def act(self, case, step, picture, problem):
        ability = step.do
        if case.state != "open":
            return None
        if ability.outside and not holds("P007", ability.grounds(case)):
            case.learn("waiting", dict(step=ability.name, needs=open_parts("P007", ability.grounds(case))),
                       "inferred", "permission rule")
            return None
        told = dict(stage=ability.stage, did=ability.name, gap=str(problem), target=problem.target, spent=self.control.spent)
        self.done.append((ability.stage, ability.name, str(problem)))
        if ability.outside or ability.direct:
            before = case.rev
            ability.run(case, self.control)
            if case.rev == before:
                return None
            case.mark(ability.stage, ability.name, **{k: v for k, v in told.items() if k not in ("stage", "did")})
            return case
        j = Journal(case, ability.name, (*ability.gives, *ability.also))
        ability.run(j.case, self.control)
        try:
            return case if j.commit(uuid.uuid4().hex, **told) else None        # nothing learned: this was not a step
        except Stale as e:
            case.mark("CC", "a result that came too late was not taken over", why=str(e))
            return None

    def mark(self, case, step, problem):
        """What this step would work from. The same step on the same claims would only repeat itself."""
        return step.says, problem.name, tuple(c.id for n in sorted(step.do.needs) for c in case.claims(n))

    def key(self, case):
        return case.rev

    def distance(self, picture):
        return sum(picture[t] != TRUE for t in self.targets)

    def go(self, case, control) -> Course:
        self.control = control
        stop = control.stopped
        control.stopped = lambda: case.state in ("paused", "stopped") or bool(stop and stop())
        return pursue(self, case, control)
