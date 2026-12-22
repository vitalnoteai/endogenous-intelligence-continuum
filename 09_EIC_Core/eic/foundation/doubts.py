"""Before a course that cannot be tried or taken back: what the description may have left out, which question to ask first, and what to commit to.

A description says what each step does. It can leave out that something runs out, needs something else first, takes effect late, fades by itself, or
works only from the so-manieth time. Each of these, for each part, is a possibility here and is followed step by step with the rest of the system.
So EIC knows, before anything is done, under which of them a course still has what is needed at the moment it is needed, and what each question
is worth: how much surer the best course gets by its answer. Then it asks, a few times at most, and commits.

What BCSO's records state about the classes a part may be (cards.py) changes only how likely a possibility is taken to be, so which question comes first and
which course is preferred while doubts are left. It never answers a question. With no cards every possibility of a part is equally likely.

The five sorts, and which statements in the records speak for which, are the engineer's. At most one thing is taken to have been left out.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from . import cards
from .explore import Engine
from .systems import BOOL, NUMBER, top

RUNS_OUT, NEEDS_FIRST, LATE, FADES, SEVERAL = SORTS = ("runs out", "needs first", "comes late", "fades", "takes several")
WAIT = "(wait)"
MOST = 3                    # how often, how late or how many times: 1 to this
NOTHING = 0.2               # how likely it is taken to be that nothing was left out
SPEAKS = 4.0                # how much likelier a possibility is where a record states it than where it does not

# sort -> the statements in the cards that speak for it: (slot, what it says)
STATED = {
    RUNS_OUT: {("ended by", "used up by"), ("ended by", "goes on until"), ("amount", "levels off"), ("amount", "falls as something goes on"),
               ("condition", "limited by"), ("condition", "past a limit"), ("condition", "needs some of")},
    NEEDS_FIRST: {("condition", "needs first"), ("condition", "comes first"), ("condition", "comes after"), ("condition", "let through by")},
    LATE: {("time", "starts after a delay"), ("time", "starts after")},
    FADES: {("ended by", "ends by itself"), ("ended by", "holds only while"), ("time", "lasts for a time"), ("time", "lasts")},
    SEVERAL: {("amount", "adds up with each"), ("amount", "only adds up")},
}


@dataclass(frozen=True)
class Left:
    """One thing a description may have left out.

    runs out        the move takes effect `n` times, and again after `other` (None: never again)
    needs first     the move takes effect only once `other` has been made, or while the record `other` is not empty
    comes late      what the move does shows `n` steps later
    fades           the record falls by one, or goes out, when it was last raised `n` steps ago
    takes several   the move takes effect from the `n`-th time on
    """
    part: str
    sort: str
    n: int = 1
    other: object = None


class Followed:
    """A described system in which one thing was left out, followed one step at a time. One member of each kind."""

    def __init__(self, system):
        if any(size != 1 for _, size in system.sizes):
            raise ValueError("only systems with one member of each kind can be followed here")
        self.system, self.engine = system, Engine(system)
        self.names = [m.name for m, _ in self.engine.calls]
        self.slot = {name: k for (name, _), k in self.engine.slot.items()}
        self.start, self._after = self.engine.start, {}

    def said(self, s):
        """move -> what the description says comes of it."""
        if s not in self._after:
            self._after[s] = {self.names[i]: t for i, t in self.engine.after(s)}
        return self._after[s]

    def step(self, at, move, left):
        """`at` is (situation, count, still to come). None when the move cannot be made there."""
        s, count, coming = at
        t = s if move == WAIT else self.said(s).get(move)
        if t is None:
            return None
        if left is None:
            return t, 0, ()
        mine, sort, other = move == left.part, left.sort, left.other
        if sort == RUNS_OUT:
            if mine:
                t, count = (s, count) if count >= left.n else (t, count + 1)
            elif move == other:
                count = 0
        elif sort == NEEDS_FIRST:
            if mine and not (s[self.slot[other]] if other in self.slot else count):
                t = s
            count = 1 if move == other else count
        elif sort == SEVERAL and mine:
            count += 1
            t = t if count >= left.n else s
        elif sort == LATE:
            due = [c for wait, c in coming if wait == 1]
            coming = tuple((wait - 1, c) for wait, c in coming if wait > 1)
            if mine:
                coming += ((left.n, tuple((k, b if isinstance(b, bool) else b - a) for k, (a, b) in enumerate(zip(s, t)) if a != b)),)
                t = s
            for changes in due:
                t = self._come(t, changes)
        elif sort == FADES:
            k = self.slot[left.part]
            raised = t[k] > s[k]
            count = 0 if raised else count + 1
            if not raised and t[k] and count >= left.n:
                t, count = (*t[:k], False if t[k] is True else t[k] - 1, *t[k + 1:]), 0
        return t, count, coming

    def _come(self, t, changes):
        t = list(t)
        for k, c in changes:
            if isinstance(c, bool):
                t[k] = c
            else:
                t[k] = min(max(t[k] + c, 0), self._top(k))
        return tuple(t)

    @lru_cache(maxsize=None)
    def _top(self, k):
        return top(self.system.stores[k].value)

    def end(self, course, left):
        """The situation after the whole course, or None when a step in it could not be made."""
        at = self.start, 0, ()
        for move in course:
            at = self.step(at, move, left)
            if at is None:
                return None
        return at[0]

    def best(self, wanted, steps, left):
        """A course of exactly so many steps that has what is wanted at the end: with the fewest moves, made as early as they can be. None if there is none."""
        reached = {(self.start, 0, ()): (0, ())}
        for _ in range(steps):
            new = {}
            for at, (moves, course) in reached.items():
                for n, move in enumerate((*self.said(at[0]), WAIT)):
                    to = self.step(at, move, left)
                    found = (moves + (move != WAIT), (*course, move))
                    if to not in new or self._first(found) < self._first(new[to]):
                        new[to] = found
            reached = new
        fits = [c for at, c in reached.items() if wanted(at[0])]
        return min(fits, key=self._first)[1] if fits else None

    @staticmethod
    def _first(found):
        return found[0], [m == WAIT for m in found[1]], found[1]


def possibilities(system):
    """Everything of the five sorts that may have been left out, for the parts that do or hold something."""
    names, records = [m.name for m in system.moves], [s.name for s in system.stores]
    out = []
    for m in system.moves:
        if not m.sets:
            continue
        others = [x for x in names if x != m.name]
        out += [Left(m.name, RUNS_OUT, n, o) for n in range(1, MOST + 1) for o in (None, *others)]
        out += [Left(m.name, NEEDS_FIRST, 1, o) for o in (*others, *records)]
        out += [Left(m.name, LATE, n) for n in range(1, MOST + 1)]
        out += [Left(m.name, SEVERAL, n) for n in range(2, MOST + 1)]
    for s in system.stores:
        if s.sort == NUMBER or s.value == BOOL:
            out += [Left(s.name, FADES, n) for n in range(1, MOST + 1)]
    return out


def stated(say=cards.of):
    """class -> the sorts its card speaks for. `say`: class -> card."""
    return lambda c: frozenset(s for s, words in STATED.items() if any((slot, r["says"]) in words for slot, rows in say(c).items() if rows != cards.UNKNOWN for r in rows))


def leaning(binding, speaks):
    """(part, sort) -> how much likelier the cards make it, over every class the part may be and "none of these". It averages 1 over all classes, so that
    a sort many records speak of gains nothing by that. `speaks`: class -> sorts."""
    ids = binding.reading.ids
    on = np.array([[s in speaks(c) for s in SORTS] for c in ids], float)
    by = np.vstack([np.where(on, SPEAKS, 1.0) / (1 + (SPEAKS - 1) * on.mean(0)), np.ones(len(SORTS))])
    return {(p, s): float(v) for p, odds in binding.odds.items() for s, v in zip(SORTS, odds @ by)}


class Open(Exception):
    """A question nobody here can answer yet."""


def _after(it, p, asked, q, left):
    """The odds once a question is answered, which is noted with what it was worth."""
    before = float((it.works @ p).max())
    p = it.told(p, q, left)
    asked.append(dict(question=q, answer=left, sure_before=round(before, 4), sure_after=round(float((it.works @ p).max()), 4)))
    return p


class Commitment:
    """One choice that cannot be tried first. `wanted`: a formula on the records, needed after exactly `steps` steps."""

    def __init__(self, system, wanted, steps):
        self.followed = f = Followed(system)
        self.wanted = f.engine.test(wanted, {"a": 0})
        self.left = [None, *possibilities(system)]
        found = [f.best(self.wanted, steps, x) for x in self.left]
        self.courses = list(dict.fromkeys(c for c in found if c is not None))
        self.works = np.array([[(s := f.end(c, x)) is not None and self.wanted(s) for x in self.left] for c in self.courses], bool).reshape(len(self.courses), len(self.left))
        self.asked = {}
        for i, x in enumerate(self.left[1:], 1):
            self.asked.setdefault((x.part, x.sort), []).append(i)

    def odds(self, lean=None):
        """How likely each possibility is before anything is asked."""
        p = np.zeros(len(self.left))
        for q, held in self.asked.items():
            p[held] = (1.0 if lean is None else lean.get(q, 1.0)) / len(held)
        return np.append(NOTHING, p[1:] / p[1:].sum() * (1 - NOTHING))

    def worth(self, p):
        """question -> how sure the best course is expected to be after its answer. An answer says what was left out there, or that nothing was."""
        by = self.works * p
        out = {}
        for q, held in self.asked.items():
            rest = by.sum(1) - by[:, held].sum(1)
            out[q] = float(by[:, held].max(0).sum() + rest.max())
        return out

    def question(self, p, but=(), tie=None):
        """The question worth most, or None when no answer could make the course surer. `tie` orders questions worth the same."""
        now, worth = float((self.works @ p).max()), {q: v for q, v in self.worth(p).items() if q not in but}
        most = max(worth.values(), default=now)
        if most <= now + 1e-9:
            return None
        same = [q for q, v in worth.items() if v >= most - 1e-9]
        return min(same, key=tie) if tie else same[0]

    def told(self, p, q, answer):
        """The odds after an answer: a Left, or None for "nothing was left out there"."""
        new = np.zeros_like(p)
        if answer is None:
            new[:] = p
            new[self.asked[q]] = 0
        elif answer in self.left:
            new[self.left.index(answer)] = 1
        else:
            raise ValueError(f"an answer nobody thought of: {answer}")
        return new / new.sum()

    def course(self, p):
        """What to commit to now, or None when nothing EIC can think of would do."""
        return self.courses[int(np.argmax((self.works @ p).round(9)))] if self.courses else None

    def settle(self, ask, questions, lean=None, tie=None):
        """Ask at most so many questions, then commit. It ends early when `ask` raises Open: nobody can say yet. Every question is kept with what it was worth."""
        p, asked = self.odds(lean), []
        for _ in range(questions):
            q = self.question(p, [a["question"] for a in asked], tie)
            if q is None:
                break
            try:
                p = _after(self, p, asked, q, ask(*q))
            except Open:
                break
        self.p = p                                  # where the odds stand now
        return dict(course=self.course(p), sure=float((self.works @ p).max()) if self.courses else 0.0, asked=asked)


def commit(case, system, wanted, steps, ask=None, questions=3):
    """Settle on a course for a case, from what was answered before, and what `ask(part, sort)` answers now (a Left, or None for nothing).

    Without somebody to ask, the question worth most is written down in the case and it waits: told(case, ...) answers it.
    How sure EIC is says nothing about whether it may: the course still needs its permission before each step.
    """
    it, waiting = Commitment(system, wanted, steps), None

    def answer(part, sort):
        nonlocal waiting
        name = _name(part, sort)
        if not case.claims(name):
            if ask is None:
                waiting = dict(part=part, sort=sort)
                raise Open
            told(case, part, sort, ask(part, sort))
        said = case.value(name)
        return Left(part, sort, **said["left out"]) if said["left out"] else None

    case.mark("04", "counted what the description may have left out", possibilities=len(it.left) - 1, lean="none")
    got = it.settle(answer, questions)
    asked = [a | dict(answer=a["answer"] and vars(a["answer"])) for a in got["asked"]]
    got |= dict(asked=asked, waiting_for=waiting, breaks_it=_breaking(it, it.p))
    case.mark("08", "asked what could change the course" if asked or waiting else "found no question that could change the course", asked=len(asked), waiting_for=waiting)
    case.learn("committed", got | dict(wanted=wanted, steps=steps), "inferred", "EIC", [c for c in ("asked", *(_name(*a["question"]) for a in asked)) if case.claims(c)])
    return got


def told(case, part, sort, left, source="owner"):
    """What somebody found was left out there, or None for nothing."""
    if left is not None and (left.part, left.sort) != (part, sort):
        raise ValueError("that answers another question")
    case.learn(_name(part, sort), {"left out": None if left is None else dict(n=left.n, other=left.other)}, "measured", source)


def _name(part, sort):
    return f"left out:{part}:{sort}"


def _breaking(it, p):
    """What could still be so under which the course would fail, the likeliest first."""
    if not it.courses:
        return []
    row = it.works[it.courses.index(it.course(p))]
    return [vars(it.left[i]) for i in np.argsort(-p, kind="stable") if i and p[i] > 0 and not row[i]][:5]
