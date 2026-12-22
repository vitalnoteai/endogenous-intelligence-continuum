"""Operations EIC was not given, made by EIC because the ones it has cannot settle the work in front of it.

It has a few operations on numbers. What it can do with them besides is to go on with something: a number of times, or for
as long as something holds, and look at where that ends or how long it took. An operation made in this way has no name but
a counter's, and says nothing about what it is for. It is found where it is missed: on work the present operations could
not settle, by looking for something to go on with that would. It is kept only when, with it at hand, other work drawn
later is settled better with the same means, although every further operation makes every search wider.

Supplied by the engineer: `repeat`, `settle` and `count` and the first operations in procedure.py, and the sort of work it
sets itself. Which operations are made of them is not.
"""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import hashlib
import json
import random
import time

from .advance import CORES, HAND, Task
from .contest import Came, apart, worth
from .loop import Control
from .procedure import INT, OPS, YES, compiled, make, operations, runner
from .rules import TRUE

ARGS = ("a", "b")
OP = "skill:op_"


# ---- all that can be made, the short first

POINTS = [(a, b) for a in (0, 1, 2, 3, 5, 7, 12, 20) for b in (1, 2, 3, 4, 6, 9)]


def _expressions(leaves, most):
    """Texts of numbers over these leaves, by cost."""
    by = {1: list(leaves)}
    for cost in range(2, most + 1):
        by[cost] = [f"({x} {op} {y})" for op in "+-*" for i in range(1, cost - 1) for x in by[i] for y in by.get(cost - 1 - i, ())
                    if not (op in "+*" and x > y) and x != y or op in "+*" and x == y]
    return by


def candidates(control, words=None):
    """(text, sort) of operations that do something none of the present ones and none before does, shortest first."""
    have, seen = compiled(words), set()

    def new(text):
        f, gives = runner(text, list(ARGS), have), []
        for a, b in POINTS:
            try:
                gives.append(f(a, b))
            except OverflowError:
                gives.append(None)
                if gives.count(None) > len(POINTS) // 2:          # it hardly ever ends
                    return None
        gives = tuple(gives)
        if gives in seen:
            return None
        seen.add(gives)
        return YES if bool in map(type, gives) else INT
    plain = ["a", "b", "0", "1", "2"]
    for x in plain:
        new(x)
    ops = {**OPS, **operations(words)}
    pairs = [f.format(x, y) for ins, out, f in ops.values() if ins == (INT, INT) and out == INT for x in plain for y in plain]
    for x in pairs:                                           # what one operation already does, and two of the simplest
        new(x)
    for ins, out, f in ops.values():
        if ins == (INT, INT):
            for x, y in product(pairs, ("a", "b", "1")):
                new(f.format(x, y))
                new(f.format(y, x))
    steps = _expressions(["s", "a", "b", "1", "k"], 3)
    steps = [(c, t) for c, ts in steps.items() for t in ts if "s" in t and t != "s"]
    tests = [f"{x} {op} {y}" for op in ("<", "==", "!=") for x in ("s", "(s + a)", "(s + b)", "(s * s)") for y in ("a", "b", "0", "1")] + \
            [f"{y} < {x}" for x in ("s", "(s * s)") for y in ("a", "b", "0", "1")] + [f"not ({x} < {y})" for x in ("s",) for y in ("a", "b", "1")]
    for cost, step in steps:
        for start in ("a", "b", "0", "1"):
            for times in ("a", "b"):
                if control.refuses():
                    return
                control.spend()
                text = f"repeat(lambda s, k: {step}, {start}, {times})"
                sort = new(text)
                if sort:
                    yield text, sort
            if "k" in step:
                continue
            for test in tests:
                for how in ("settle", "count"):
                    if control.refuses():
                        return
                    control.spend()
                    text = f"{how}(lambda s: {step}, {start}, lambda s: {test})"
                    sort = new(text)
                    if sort:
                        yield text, sort


def called(text):
    """A name that belongs to what it does, so that it can never come to mean something else."""
    return "op_" + hashlib.sha256(text.encode()).hexdigest()[:8]


def as_ability(text, sort):
    """In the form EIC keeps what it made in; `operation` says that it can be used on anything of its sort."""
    return dict(text=text, names=list(ARGS), sorts=[INT, INT], gives=sort, operation=True)


# ---- the work EIC sets itself: something that goes on by a rule, to be foreseen from how it began

def process(seed):
    """(names, function) of a process drawn at random. Drawn by the engineer's generator; no answer is stored with it."""
    rng = random.Random(seed)
    leaves = ["s", "s", "a", "b", "1", "2", "k"]

    def some(deep):
        if deep == 0 or rng.random() < 0.3:
            return rng.choice(leaves)
        return f"({some(deep - 1)} {rng.choice('++--*')} {some(deep - 1)})"
    step = some(2)
    while "s" not in step or step == "s":
        step = some(2)
    if rng.random() < 0.5:                                    # something else happens where a mark is passed
        x, y = rng.sample(["s", "a", "b", "k", "(s + a)", "(s + b)"], 2)
        step = f"({some(1)} if {x} {rng.choice(['<', '=='])} {y} else {step})"
    start, ends = rng.choice(["a", "b", "0", "1"]), rng.random() < 0.4
    names = ["a", "b"] if ends or rng.random() < 0.4 else ["a", "b", "n"]
    if ends:
        test = f"{rng.choice(['s', '(s + b)', '(s + a)'])} {rng.choice(['<', '!='])} {rng.choice(['a', 'b'])}"
        test = test if rng.random() < 0.6 else f"not ({test})"
        text = f"{rng.choice(['settle', 'count'])}(lambda s: {step.replace('k', '1')}, {start}, lambda s: {test})"
    else:
        text = f"repeat(lambda s, k: {step}, {start}, {'n' if 'n' in names else rng.choice(['a', 'b'])})"
    return names, runner(text, names)


def wanted(seed, shown=16, hidden=24):
    """(cases to work from, cases to judge by), or None where the process says nothing worth foreseeing."""
    names, f = process(seed)
    rng, got = random.Random(seed + 1), {}
    for _ in range(400):
        i = {n: rng.randint(0, 24) if n != "b" else rng.randint(1, 9) for n in names}
        try:
            v = f(**i)
        except OverflowError:
            continue
        if abs(v) < 10 ** 6:
            got[tuple(i.values())] = (i, v)
        if len(got) == shown + hidden:
            break
    cases = list(got.values())
    if len(cases) < shown + hidden or len({v for _, v in cases}) < 4:
        return None
    return cases[:shown], cases[shown:]


def settled(got, words, seconds):
    """Whether what was made from the cases shown also gives those that were not shown, and what it took."""
    cases, hidden = got
    t = time.process_time()
    made = make(cases, Control(10 ** 9, seconds), words)
    took = time.process_time() - t
    right = False
    if made.text:
        f = runner(made.text, sorted(cases[0][0]), compiled(words))
        try:
            right = all(f(**i) == o for i, o in hidden)
        except OverflowError:
            pass
    return right, took, made


# ---- finding what is missed

def missing(cases, found, words, seconds):
    """Which of these operations would settle this piece of work, joined with a little of what there is."""
    names, goal = sorted(cases[0][0]), [o for _, o in cases]
    have = compiled(words)
    small = [*names, "1", "2", "0", *(f"({x} {op} {y})" for op in "+-*" for x in names for y in (*names, "1") if x != y)][:18]
    gives = [[runner(p, names)(**i) for i, _ in cases] for p in small]
    ends = {tuple(goal): "{0}"}
    for p, g in zip(small, gives):
        ends.setdefault(tuple(o - v for o, v in zip(goal, g)), "({0} + " + p + ")")
        ends.setdefault(tuple(v - o for o, v in zip(goal, g)), "(" + p + " - {0})")
        ends.setdefault(tuple(o + v for o, v in zip(goal, g)), "({0} - " + p + ")")
    first, second = {e[0] for e in ends}, {e[:2] for e in ends}
    until, out = time.process_time() + seconds, []
    for text, sort in found:
        if sort != INT:
            continue
        f = runner(text, list(ARGS), have)
        if time.process_time() > until:
            break
        for x, gx in zip(small, gives):
            for y, gy in zip(small, gives):
                try:
                    v = f(gx[0], gy[0])
                    if v not in first or (v, f(gx[1], gy[1])) not in second:
                        continue
                    if tuple(map(f, gx, gy)) in ends:
                        out.append(text)
                        break
                except OverflowError:
                    continue
            if out and out[-1] == text:
                break
    return out


class Operations(Task):
    """The making of operations, as advance.py needs a task to be. A way is the list of operations made so far."""
    name, usual = "operations of its own", 4.0
    supplied = ("repeat, settle and count", "the first operations", "the sort of work it sets itself", "what an outcome is worth")
    others, unsolved = (HAND,), 1.0                           # all of it has an answer, and what is missed is what to learn from

    def __init__(self, source=None):
        """source: number -> (cases to work from, cases to judge by), or None where there is none. Without it EIC sets itself work.
        The cases to judge by are read only after an answer was made."""
        self.missed, self.source = [], source or wanted

    def words(self, way):
        return {called(t): as_ability(t, s) for t, s in json.loads(way)} if way != HAND else {}

    def present(self, own):
        """Those that stand: one that was withdrawn since is not in use."""
        now = [[c.value["text"], c.value["gives"]] for c in own.claims() if c.name.startswith(OP) and own.status(c.name) == TRUE]
        return json.dumps(now) if now else HAND

    def kept(self, own, way):
        for name, k in self.words(way).items():
            if own.value("skill:" + name) is None:
                own.learn("skill:" + name, k | dict(worked=[], built_on=[u for u in self.words(way) if u != name and u + "(" in k["text"]], scope="this project",
                          made_for=None, standing="borne out by work that had no part in making it"), "simulated", "EIC", ["round:" + self.name])

    def maker(self, rng, own=None):
        return Finder(rng, self, self.present(own) if own else HAND)

    def fit(self, work, seconds, now):
        got = self.source(work)
        if got is None:
            return work, "nothing to foresee", 0, 0.0, 0.0
        if not seconds:
            return work, "open", 0, 0.0, 0.0

        def look():
            right, took, made = settled(got, self.words(now), seconds)
            return Came(took, said="done" if right else "wrong" if made.text else "not done")
        came = apart(look, seconds + 5)
        if came.said != "done":
            self.missed.append(work)
        return work, "small" if came.said == "done" and came.value < 0.2 else "not done" if came.said != "done" else "done", 0, came.value, came.used

    def compared(self, work, ways, seconds):
        out, got = [], self.source(work)
        for way in ways:
            def follow(words=self.words(way)):
                right, took, made = settled(got, words, seconds)
                return Came(worth(right, took / seconds), float(right and took < seconds / 4), said=(right, made.text))
            out.append(apart(follow, seconds + 5))
        return out, sum(c.used for c in out)


class Finder:
    """Proposes operations that work was missed for want of, and lists of them that belong together."""

    def __init__(self, rng, task, now):
        self.rng, self.task, self.now, self.kept, self.used = rng, task, now, (), 0.0
        self.settles = None

    def look(self):
        """For each piece of work that was missed, everything that would settle it."""
        words = self.task.words(self.now)
        came = apart(lambda: Came(0.0, said=list(candidates(Control(10 ** 7, 60), words))), 60)
        self.used += came.used
        found = came.said if isinstance(came.said, list) else []
        self.sorts, self.settles = dict(found), {}
        with ThreadPoolExecutor(CORES) as ex:
            for work, c in zip(self.task.missed, ex.map(lambda w: apart(lambda: Came(0.0, said=missing(self.task.source(w)[0], found, words, 20)), 25), self.task.missed)):
                self.used += c.used
                for text in c.said if isinstance(c.said, list) else ():
                    self.settles.setdefault(text, set()).add(work)

    def next(self, good):
        if self.settles is None:
            self.look()
        base = [] if self.now == HAND else json.loads(self.now)
        for _ in range(100):
            r, way = self.rng.random(), json.loads(self.rng.choice(good)) if good else list(base)
            if good and r < 0.2 and len(way) > len(base):
                way.pop(self.rng.randrange(len(base), len(way)))
            else:
                names = list(self.settles) if r < 0.9 and self.settles else list(self.sorts)
                done = set().union(*(self.settles.get(t, set()) for t, _ in way))          # what is there already settles these
                text = self.rng.choices(names, [len(self.settles.get(n, set()) - done) ** 2 or 0.1 for n in names])[0]
                if [text, self.sorts[text]] in way:
                    continue
                way.append([text, self.sorts[text]])
            if way:
                return json.dumps(way)
        return json.dumps(way or [[t, self.sorts[t]] for t in list(self.sorts)[:1]])
