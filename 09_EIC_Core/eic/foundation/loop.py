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
    """The one budget of a piece of work, read before every move.

    Whoever works on a part of it gets an allowance out of it, and what they use is counted in it at once, whatever comes of
    their work. A share is kept back for finishing: looking for something better may not touch it.
    """
    effort: int = 20000
    seconds: float = 120.0
    reserve: float = 0.1
    stopped: object = None            # called with nothing; true when the owner has said stop
    spent: int = 0
    began: float = field(default_factory=time.monotonic)
    above: object = field(default=None, repr=False)        # the budget this one was taken from
    lent: dict = field(default_factory=dict, repr=False)   # who works beside this process -> effort promised to them
    room: float | None = None         # bytes of memory, for a worker that has its own
    account: list = field(default_factory=list, repr=False)

    def refuses(self, finishing=False):
        """Why the next move may not be made, or None."""
        keep = 0 if finishing else self.reserve
        if self.stopped and self.stopped():
            return "stopped by the owner"
        if self.spent + sum(self.lent.values()) >= self.effort * (1 - keep):
            return "effort used up"
        if time.monotonic() - self.began >= self.seconds * (1 - keep):
            return "time used up"
        return None

    def spend(self, n=1):
        """Count effort here and in every budget this one was taken from."""
        while self is not None:
            self.spent += n
            self = self.above

    def left(self):
        """(effort, seconds) that nobody has used and nobody was promised."""
        return max(0, self.effort - self.spent - sum(self.lent.values())), max(0.0, self.seconds - (time.monotonic() - self.began))

    def part(self, share):
        """A smaller allowance out of what is left, for one who works while the rest waits."""
        effort, seconds = self.left()
        return Control(int(effort * share), seconds * share, self.reserve, self.stopped, above=self)

    def allow(self, effort, seconds):
        """An allowance of a given size, for a comparison that needs one. It may not go past what is left by more than itself,
        and it is counted like everything else."""
        return Control(effort, seconds, stopped=self.stopped, above=self)

    def lend(self, workers, room=None):
        """Allowances for several who work at the same time in processes of their own: {name: Control}. What is promised to one
        cannot be promised to another. Each has to be settled."""
        effort, seconds = self.left()
        each = max(1, effort // len(workers))
        self.lent |= {w: each for w in workers}
        return {w: Control(each, seconds, 0, room=room and room / len(workers)) for w in workers}

    def settle(self, worker, spent=None, why=""):
        """Count what a worker used. Of one that never came back nobody knows, so all it was promised counts as used."""
        promised = self.lent.pop(worker, None)
        if promised is None:
            return                                         # settled before: an ending that is told twice costs nothing twice
        self.account.append(dict(who=str(worker), promised=promised, used=promised if spent is None else spent, why=why or ("lost" if spent is None else "")))
        self.spend(promised if spent is None else spent)


@dataclass(frozen=True)
class Step:
    says: str                         # what it does, in words
    cost: float
    do: object                        # what the field needs to carry it out
    expects: str = ""                 # what it should change
    mends: bool = False               # it finishes a part EIC added itself
    finishing: bool = False           # it brings to an end what there is, so it may use the reserve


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
    """One step after another, each of them real. The case is read again after every one.

    Once only the reserve is left, no step is taken but those that finish what there is.
    """
    steps, tried, refused, best, done = (), 0, 0, None, set()
    while True:
        why = control.refuses(finishing=True)
        if why:
            return _ended(best, why, tried, refused)
        picture = work.picture(state, control)
        problem = work.problem(state, picture)
        tried += 1
        if best is None or work.distance(picture) < best[0]:
            best = (work.distance(picture), state, steps, problem)
        if problem is None:
            return Course(state, True, "every target is met", list(steps), tried, refused, nearest=state)
        late = control.refuses()
        for step in work.routes(state, picture, problem):
            if late and not step.finishing:
                continue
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
            return _ended(best, late or "no step is left to try", tried, refused)


def _ended(best, why, tried, refused):
    if best is None:
        return Course(None, False, why, [], tried, refused)
    return Course(None, False, why, list(best[2]), tried, refused, [best[3]], nearest=best[1])
