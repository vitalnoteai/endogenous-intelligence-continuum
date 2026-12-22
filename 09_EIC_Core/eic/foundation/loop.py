"""The one loop everything in EIC runs on.

Read the current state, find the underlying problem, list the routes towards the desired state, take the best next
step, and read the state again, because what a step showed can change any of the others. A field says what those
words mean for one sort of work: a system being redesigned, a whole objective, or EIC's own abilities.
"""
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import count
import time


@dataclass
class Control:
    """Limits that are read before every move. A part of the effort is kept back so the work can be finished."""
    effort: int = 20000
    seconds: float = 120.0
    reserve: float = 0.1
    stopped: object = None            # called with nothing; true when the owner has said stop
    spent: int = 0
    began: float = field(default_factory=time.monotonic)

    def refuses(self, finishing=False):
        """Why the next move may not be made, or None."""
        keep = 0 if finishing else self.reserve
        if self.stopped and self.stopped():
            return "stopped by the owner"
        if self.spent >= self.effort * (1 - keep):
            return "effort used up"
        if time.monotonic() - self.began >= self.seconds * (1 - keep):
            return "time used up"
        return None

    def spend(self, n=1):
        self.spent += n

    def part(self, share):
        """A smaller allowance out of what is left, watched by the same owner."""
        left = max(0.0, self.seconds - (time.monotonic() - self.began))
        return Control(int((self.effort - self.spent) * share), left * share, self.reserve, self.stopped)


@dataclass(frozen=True)
class Step:
    says: str                         # what it does, in words
    cost: float
    do: object                        # what the field needs to carry it out
    expects: str = ""                 # what it should change
    mends: bool = False               # it finishes a part EIC added itself


@dataclass
class Course:
    """How a piece of work went: where it ended, why it stopped, and the steps that led there."""
    state: object
    met: bool
    why: str
    steps: list
    tried: int = 0
    refused: int = 0
    problems: list = field(default_factory=list)
    nearest: object = None


def pursue(work, start, control):
    """Work towards the desired state, keeping every open alternative when steps can be taken back.

    `work.lasting` is true when a step changes something outside this search. Then there is one current state, a
    problem that returns unchanged after the same step ends the attempt, and nothing is explored on the side.
    """
    if work.lasting:
        return _once(work, start, control)
    order, tie = [(0.0, 0, 0, 0.0, start, (), None, None)], count(1)
    known, tried, refused, best = {work.key(start)}, 0, 0, None
    while order:
        why = control.refuses()
        if why:
            return _ended(best, why, tried, refused)
        _, _, _, cost, state, steps, picture, todo = heappop(order)
        if todo:                                    # a step is only taken once nothing cheaper is left to look at
            control.spend()
            step, seen, problem = todo
            state = work.act(state, step, seen, problem)
            if state is None or work.key(state) in known:
                refused += 1
                continue
            known.add(work.key(state))
            steps += (step.says or work.told(step),)
        if picture is None:
            picture = work.picture(state, control)
            tried += 1
            problem = work.problem(state, picture)
            if best is None or work.distance(picture) < best[0]:
                best = (work.distance(picture), state, steps, problem)
            if problem is None:
                return Course(state, True, "every target is met", list(steps), tried, refused, nearest=state)
            heappush(order, (cost + work.hope(picture), work.tie(next(tie)), next(tie), cost, state, steps, picture, None))
            continue
        problem = work.problem(state, picture)
        for step in work.routes(state, picture, problem):
            total = cost + step.cost
            heappush(order, (total, work.tie(next(tie)), next(tie), total, state, steps, None, (step, picture, problem)))
    return _ended(best, "no step is left to try", tried, refused)


def _once(work, state, control):
    """One step after another, each of them real. The case is read again after every one."""
    steps, tried, refused, best, done = (), 0, 0, None, set()
    while True:
        why = control.refuses()
        if why:
            return _ended(best, why, tried, refused)
        picture = work.picture(state, control)
        problem = work.problem(state, picture)
        tried += 1
        if best is None or work.distance(picture) < best[0]:
            best = (work.distance(picture), state, steps, problem)
        if problem is None:
            return Course(state, True, "every target is met", list(steps), tried, refused, nearest=state)
        for step in work.routes(state, picture, problem):
            mark = work.mark(state, step, problem)
            if mark in done:
                continue                            # nothing it rests on has changed since the last attempt
            done.add(mark)
            control.spend()
            there = work.act(state, step, picture, problem)
            if there is not None:
                state, steps = there, steps + (step.says,)
                break
            refused += 1
        else:
            return _ended(best, "no step is left to try", tried, refused)


def _ended(best, why, tried, refused):
    if best is None:
        return Course(None, False, why, [], tried, refused)
    return Course(None, False, why, list(best[2]), tried, refused, [best[3]], nearest=best[1])
