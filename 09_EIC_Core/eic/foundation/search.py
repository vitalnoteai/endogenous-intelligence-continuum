"""One search for a design, in which several ways of judging what to try next compete for the effort.

Every open design and every change not tried yet lies in one pool. Each way of judging orders the whole pool by its own
mix of influences: how much a change adds, how far the design still is from its target, what caused the failure, what
helped before, what BCSO says goes together, how seldom this was tried, chance. Whatever one of them brings about is
there for all the others. Effort goes to a way in proportion to the chance that it is the best one now, judged by what
it brought forward for what it cost, here and in earlier work of the same sort. Two ways never learn and never read
BCSO, and always get a share, so that what EIC believes about searching can be found wrong.

The weights and the first beliefs below are where it starts, not what it must end with. After each piece of work the
ways that brought it forward are strengthened, old lessons fade, and the weakest of those that may change is replaced
by a mix of two that did well.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from heapq import heapify, heappop, heappush, nsmallest
from multiprocessing import connection
import gc
import math
import multiprocessing
import os
import pickle
import random
import time

from . import memory, uses
from .explore import TooLarge
from .growth import Design, Growth, build, sort_of, trim
from .loop import Control, Course
from .mechanics import Leaning, blamed, likely, mentions, relation_of

COST, MENDED, HOPE, OWED, HABIT, BCSO, CAUSE, RARE, CHANCE = range(9)
FEATURES = ("what it adds", "mending what EIC added", "purposes missing", "unfinished", "helped before", "BCSO", "cause", "seldom tried", "chance")

# The engineer's starting values. `free` ways never learn, never use BCSO or the past, and always get a share.
START = {
    "plain": dict(free=True, w=(1.0, 0.0, 3.0, None, 0.0, 0.0, 0.0, 0.0, 0.0)),
    "chance": dict(free=True, w=(0.5, -0.25, 3.0, None, 0.0, 0.0, 0.0, 0.0, 3.0)),
    "own parts": dict(free=False, w=(1.0, -0.5, 4.0, None, 0.0, 0.0, 0.0, 0.0, 0.3)),
    "patient": dict(free=False, w=(1.0, -0.5, 5.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.3)),
    "habit": dict(free=False, w=(1.0, 0.0, 3.0, None, 1.5, 0.0, 0.0, 0.0, 0.0)),
    "mechanism": dict(free=False, w=(1.0, 0.0, 3.0, None, 0.0, 1.0, 0.0, 0.0, 0.0)),
    "cause": dict(free=False, w=(1.0, 0.0, 3.0, None, 0.0, 0.0, 1.5, 0.0, 0.0)),
    "seldom": dict(free=False, w=(1.0, 0.0, 3.0, 1.0, 0.0, 0.0, 0.0, 0.7, 0.0)),
}
FREE_SHARE = 0.3          # of the effort goes to the free ways whatever was learned
PRIOR = (1.0, 200.0)      # a way nothing is known about: one step forward for 200 units of effort
FADE = 0.8                # what a lesson keeps of its weight with every further piece of work
TURN = 6                  # choices a way makes before it is asked again who goes next
LESSER = 0.6              # what an answer is worth that gives up something nobody asked to keep
GRACE = 0.5               # after a first answer, this share of the effort it took goes into finding a better one
AFTER = 1.0               # once there is such an answer, the full aim still gets this many times the effort spent so far
SLOTS = 1 << 20
ALL_TRIED, LOST = "no step is left to try", "a search process was lost"
ROOMY = 0.6               # of its memory a worker uses before it gives up the less promising half of what is open
SPARE = 1.5               # and how far past its memory it can go in one move before it is refused more


@dataclass
class Found:
    course: Course
    failures: list
    effort: int = 0
    tried: Counter = field(default_factory=Counter)       # how often each sort of change was tried
    aim: int = 0                                          # which of the aims was reached
    lore: dict = field(default_factory=dict)              # what this search showed about searching


class Way:
    """One way of judging the pool, with its own view of what comes next."""

    def __init__(self, name, spec, events, effort):
        self.name, self.free, self.order, self.read = name, spec["free"], [], 0
        w = spec["w"]
        self.patient = w[OWED] is not None
        self.w = [(i, x) for i, x in enumerate(w) if x]
        self.events, self.effort = events, effort
        self.here = [0.0, 0]

    def value(self, f):
        return sum(x * f[i] for i, x in self.w)

    def next(self, items, taken):
        for n in range(self.read, len(items)):
            if items[n] is None:
                continue
            f, needs_patience = items[n][0], items[n][1]
            if self.patient or not needs_patience:
                heappush(self.order, (self.value(f), n))
        self.read = len(items)
        while self.order:
            _, n = heappop(self.order)
            if not taken[n]:
                return n
        return None

    def draw(self, rng):
        return rng.gammavariate(PRIOR[0] + self.events + self.here[0], 1.0) / (PRIOR[1] + self.effort + self.here[1])


class Pool:
    """Everything open for one aim."""

    def __init__(self, system, library, lore, seed, claim, failures):
        self.growth = Growth(library, seed=0, patience=2)
        self.growth.failures = failures
        self.rng = random.Random(seed)
        self.claim, self.lore = claim, lore
        self.habits = lore.get("habits") or {}
        self.items, self.taken, self.ways = [], bytearray(), []
        self.best, self.nearest, self.met, self.sort = None, None, None, None
        self.mets, self.until, self.left_out = [], 0, 0           # left_out: open designs given up without having been followed
        self.spent, self.problems, self.forward = 0, set(), Counter()
        self.system, self.leaning = system, None
        self.add((0.0,) * 9, False, "open", (Design(system), (), (), None))

    def add(self, f, needs_patience, kind, what):
        self.items.append((f, needs_patience, kind, what))
        self.taken.append(0)

    def shed(self):
        """Give up the less promising half of what is open. What any one way ranks high enough stays, so none loses its own view."""
        open_ = [n for n, x in enumerate(self.items) if x is not None]
        keep, share = set(), max(1, len(open_) // 2 // max(1, len(self.ways)))
        for w in self.ways:
            keep.update(nsmallest(share, open_, key=lambda n: w.value(self.items[n][0])))
        for n in open_:
            if n not in keep:
                self.items[n], self.taken[n] = None, 1
        for w in self.ways:
            w.order = [x for x in w.order if not self.taken[x[1]]]
            heapify(w.order)
        self.left_out += len(open_) - len(keep)
        return len(open_) - len(keep)

    def begin(self, sort):
        """The ways, with what is known about each from earlier work that started with this sort of problem."""
        self.sort = sort
        past = self.lore.get("ways", {}).get(sort, {})
        self.ways = [Way(n, s, *past.get(n, (0.0, 0.0))) for n, s in {**START, **self.lore.get("mixes", {})}.items() if n not in self.lore.get("without", ())]

    def turn(self, control):
        """Let one way make a few choices. False when nothing is left."""
        if not self.ways:
            self._take(0, None, control)
            return self.met is None               # nothing was wrong
        free = [w for w in self.ways if w.free]
        others = [w for w in self.ways if not w.free]
        group = free if not others or self.rng.random() < FREE_SHARE else others
        way = max(group, key=lambda w: w.draw(self.rng))
        for _ in range(TURN):
            n = way.next(self.items, self.taken)
            if n is None:
                if way.patient or not any(w.patient for w in self.ways):
                    return False
                way = next(w for w in self.ways if w.patient)
                continue
            before = control.spent
            way.here[0] += self._take(n, way, control)
            way.here[1] += control.spent - before + 1
            if self.met is not None and self.spent >= self.until:
                return False
        return True

    def _take(self, n, way, control):
        """Look at an open design, or try a change. Returns how far that brought the work."""
        self.taken[n] = 1
        f, _, kind, what = self.items[n]
        self.items[n] = None                             # done with, and its picture of a whole system can go
        name, start = way.name if way else "", control.spent
        came = self._look(f, name, *what, control) if kind == "open" else self._try(f, name, *what, control)
        self.spent += control.spent - start
        return came

    def _look(self, f, name, design, steps, line, _, control):
        g = self.growth
        picture = g.picture(design, control)
        problem = g.problem(design, picture)
        far = g.distance(picture)
        forward = 0.0
        if self.best is None or far < self.best:
            forward = 1.0 if self.best is not None else 0.0
            self.best, self.nearest = far, (design, steps, problem)
        if problem is None:
            self.mets.append((design, steps, line + (name,)))
            if self.met is None:
                self.met, self.until = self.mets[0], self.spent + control.spent * GRACE + 1
            return 3.0
        told = str(problem)
        if told not in self.problems:                    # a new way of going wrong teaches every other design something
            forward += 0.3 if self.problems else 0.0
            self.problems.add(told)
        if self.sort is None:
            self.begin(sort_of_problem(problem))
        if not isinstance(problem.what, str):
            self._open(f, design, steps, line + (name,), picture, problem)
        return forward

    def _open(self, f, design, steps, line, picture, problem):
        g = self.growth
        sort, blame = sort_of_problem(problem), blamed(picture.engine or design.engine, problem)
        try:
            steps_there = list(g.routes(design, picture, problem))
        except TooLarge:                                  # too much to follow to see what stands in the way: leave this one
            self.left_out += 1
            return
        for step in steps_there:
            sorts = tuple(map(sort_of, step.do))
            new = list(f)
            new[COST] += step.cost
            new[MENDED] += step.mends
            new[HOPE] = 0.0
            new[OWED] = float(design.owed)
            new[HABIT] += self._helped(sorts)
            new[BCSO] += self._advice(sort, step.do)
            new[CAUSE] += 0.0 if blame is None else -0.5 if mentions(step.do, blame) else 0.5
            new[RARE] = math.log1p(max(g.tried[s] for s in sorts))
            new[CHANCE] = self.rng.random()
            self.add(tuple(new), design.owed > 0, "step", (design, steps, line, step, picture, problem))

    def _advice(self, sort, edits):
        """What BCSO says of these changes: over all classes at once, or through what the parts they touch may be."""
        if uses.by(uses.SEARCH) == "pool":
            return sum(likely(sort, relation_of(e), self.lore) for e in edits) / len(edits)
        self.leaning = self.leaning or Leaning(self.system)
        return sum(map(self.leaning.cost, edits)) / len(edits)

    def _helped(self, sorts):
        """How much more seldom than usual changes of this sort ended up in an answer, as a cost."""
        useful, tried = (sum(x[i] for x in self.habits.values()) for i in (0, 1))
        usual, out = (useful + 1) / (tried + 2), 0.0
        for s in sorts:
            u, t = self.habits.get(s, (0, 0))
            out += math.log(usual / ((u + 20 * usual) / (t + 20))) if t else 0.0
        return max(-1.0, min(1.0, out / len(sorts)))

    def _try(self, f, name, design, steps, line, step, picture, problem, control):
        g = self.growth
        control.spend()
        if not self.claim((frozenset(design.edits + step.do), problem.kind)):
            return 0.0
        g.patience = 2 if any(w.patient for w in self.ways) else 0
        new = g.act(design, step, picture, problem)
        if new is None or not self.claim(("design", frozenset(new.edits))):
            return 0.0
        lost = g.hope(picture)
        self.add((*f[:HOPE], 0.0 if new.owed else lost if problem.kind == "purpose" else self._missing(new), float(new.owed), *f[HABIT:]),
                 new.owed > 0, "open", (new, steps + (step.says,), line + (name,), None))
        return 0.1 if new.owed == 0 else 0.0

    def _missing(self, design):
        return self.growth.weight * len(self.growth._lost(design))

    def lesson(self):
        """What each way brought forward and cost; a way that took part in the answer is given its share of it."""
        out = {w.name: list(w.here) for w in self.ways}
        if self.met:
            line = [n for n in self.met[2] if n]
            for n in line:
                if n in out:
                    out[n][0] += 3.0 / len(line)
        return out


def sort_of_problem(p):
    return p.kind + (", could not know" if p.blind else "") + (", no way left" if getattr(p.what, "dead", False) else "")


# ---- several workers, one pool of what was tried

class Claims:
    """What has been taken up by any of the workers. A worker that finds its mark there leaves that change to the other."""

    def __init__(self, shared):
        self.shared = shared

    def __call__(self, what):
        mark = hash_of(what)
        at = mark % SLOTS
        for _ in range(64):
            held = self.shared[at]
            if held == mark:
                return False
            if held == 0:
                self.shared[at] = mark
                return True
            at = (at + 1) % SLOTS
        return True


def hash_of(what):
    """The same in every worker, since they are copies of one process."""
    return hash(what) & (1 << 63) - 1 or 1


def search(aims, library, control, failures=(), workers=None):
    """Work on one aim, or on several of which the first is worth most, until one is reached or a limit is.

    `aims` is a system or a list of them. Effort goes to the aim that promises most for it: how much its answer is
    worth against how long it has been looked for, since what was not found in n steps is seldom found in the next few.
    """
    aims = [aims] if not isinstance(aims, (list, tuple)) else list(aims)
    workers = workers or (1 if multiprocessing.current_process().daemon else min(4, os.cpu_count() or 1))
    lore, bare_library = (library.lore(), library.copy()) if library else ({}, None)
    seed = lore.get("works", 0) * 101
    first = _Worker(0, aims, bare_library, lore, seed, None, list(failures), control.part(1.0))
    first.careful(300 if workers > 1 else None, seconds=10.0 if workers > 1 else math.inf)                          # small ones are done before others are called in
    if first.over or workers == 1:
        got = [first.report()]
    else:
        got = _together(workers, first, aims, bare_library, lore, seed, control)
    control.spend(max(1, sum(g["spent"] for g in got)))
    return _joined(got, aims, control)


class _Worker:
    def __init__(self, n, aims, library, lore, seed, shared, failures, control, spent=None, room=None):
        self.n, self.control, self.failures, self.total = n, control, failures, spent
        claims = [Claims(shared[i]) if shared else _own_claims() for i in range(len(aims))]
        self.pools = [Pool(s, library, lore, seed + n * 7 + i, claims[i], failures) for i, s in enumerate(aims)]
        self.room, self.held, self.again, self.dropped = room or memory.free() * memory.SHARE, memory.used(), 0, 0
        self.open, self.over, self.why, self.lesser = [True] * len(aims), False, "", None

    def aim(self):
        """The aim that promises most for the next piece of effort."""
        can = [i for i, o in enumerate(self.open) if o]
        return max(can, key=lambda i: (LESSER ** i) / (self.pools[i].spent + 50)) if can else None

    def run(self, most=None, news=None, seconds=math.inf):
        begun, clock = self.control.spent, time.monotonic()
        while not self.over:
            self.why = self.control.refuses() or self._full()
            if self.why:
                self.over = True
            elif most is not None and self.control.spent - begun >= most or time.monotonic() - clock > seconds:
                return
            elif self.lesser is not None and (not self.open[0] or self.pools[0].spent > self.lesser):
                self.over, self.why = True, "every target is met"
            else:
                i = self.aim()
                if i is None:
                    self.over, self.why = True, ALL_TRIED
                    continue
                if not self.pools[i].turn(self.control):
                    self.open[i] = False
                    if self.pools[i].met and i == 0:
                        self.over, self.why = True, "every target is met"
                    elif self.pools[i].met:
                        self.lesser = self.pools[0].spent + AFTER * sum(p.spent for p in self.pools)
                        self.open[1:] = [False] * (len(self.open) - 1)
                if news and news(self):
                    self.over = True

    def careful(self, *a, **k):
        """Run, and when memory or a fault of EIC's own ends it, say so with what there is instead of losing the work."""
        try:
            self.run(*a, **k)
        except MemoryError:
            self.over, self.why = True, memory.FULL
            for p in self.pools:
                p.items.clear()
            gc.collect()
        except Exception as e:
            self.over, self.why = True, f"a fault in EIC itself: {type(e).__name__}: {e}"

    def _full(self):
        """Make room when most of the memory is used. When that does not help any more, say so and stop."""
        now = memory.used() - self.held
        if now < self.room * ROOMY:
            return None
        if now > self.room:
            return memory.FULL
        n = sum(len(p.items) for p in self.pools)
        if n >= self.again:                              # what is let go is used again by the program, not given back
            self.dropped += sum(p.shed() for p in self.pools)
            self.again = n + sum(sum(x is not None for x in p.items) for p in self.pools)
            gc.collect()
        return None

    def report(self):
        out = []
        for p in self.pools:
            others = [(d.edits, d.origin, steps) for d, steps, _ in p.mets[1:6]]
            d, steps = (p.met[0], p.met[1]) if p.met else (p.nearest[0], p.nearest[1]) if p.nearest else (None, ())
            out.append(dict(met=bool(p.met), others=others, edits=d.edits if d else (), origin=d.origin if d else (), steps=steps, far=p.best if p.best is not None else 99,
                            problem=str(p.nearest[2]) if p.nearest else "", tried=p.growth.tried, looked=len(p.problems), lesson=p.lesson(), sort=p.sort,
                            left_out=p.left_out))
        return dict(aims=out, failures=self.failures, spent=self.control.spent, why=self.why, dropped=self.dropped)


def _own_claims():
    seen = set()
    return lambda what: what not in seen and (seen.add(what) or True)


def _together(workers, first, aims, library, lore, seed, control):
    """More workers go on from what the first one learned. New failures are passed on to all as soon as one is found."""
    ctx = multiprocessing.get_context("fork")
    shared = [ctx.RawArray("Q", SLOTS) for _ in aims]
    allowed = control.part(1.0)
    pipes, running, room, lost = [], [], memory.free() * memory.SHARE / workers, 0
    for n in range(workers):
        mine, theirs = ctx.Pipe()
        own = Control(max(1, (allowed.effort - first.control.spent) // workers), allowed.seconds, 0)
        p = ctx.Process(target=_work, args=(theirs, n, aims, library, lore, seed + 1, shared, list(first.failures), own, room), daemon=True)
        try:
            p.start()
        except OSError:                                   # the machine has no room for another one
            lost += 1
            mine.close()
            theirs.close()
            continue
        theirs.close()
        pipes.append(mine)
        running.append(p)
    got, live = [first.report()], list(pipes)
    try:
        while live:
            for pipe in connection.wait(live, 0.05):
                try:
                    kind, what = pipe.recv()
                except (EOFError, OSError, pickle.UnpicklingError):       # it ended without a report: what it was looking at is not known
                    live.remove(pipe)
                    lost += 1
                    continue
                if kind == "failure":
                    for other in live:
                        if other is not pipe:
                            _send(other, what)
                else:
                    got.append(what)
                    live.remove(pipe)
                    if what["aims"][0]["met"] or any(a["met"] for a in what["aims"]) and what["why"] == "every target is met":
                        for other in live:
                            _send(other, None)
            if control.stopped and control.stopped():
                for other in live:
                    _send(other, None)
    finally:
        for p in running:
            p.join(5)
            if p.is_alive():
                p.terminate()
    if lost:
        got.append(first.report() | dict(aims=[blank(a) for a in first.report()["aims"]], failures=[], spent=0, why=LOST, dropped=0))
    return got


def blank(aim):
    """The report of a process that was lost: it found nothing anyone knows of."""
    return aim | dict(met=False, others=[], edits=(), origin=(), steps=(), tried=Counter(), looked=0, lesson={}, far=99)


def _send(pipe, what):
    try:
        pipe.send(what)
    except OSError:
        pass


def _work(pipe, n, aims, library, lore, seed, shared, failures, control, room):
    told = [len(failures)]

    def news(worker):
        for f in worker.failures[:]:
            if f not in known:
                known.append(f)
                pipe.send(("failure", f))
        while pipe.poll():
            f = pipe.recv()
            if f is None:
                return True
            if f not in known:
                known.append(f)
                worker.failures.append(f)
        return False

    known = list(failures)
    memory.bound(room * SPARE)
    w = _Worker(n, aims, library, lore, seed, shared, failures, control, room=room)
    w.careful(None, news)                                 # one worker's fault must not cost the others their work
    pipe.send(("report", w.report()))
    pipe.close()


def _joined(got, aims, control):
    failures, tried = [], Counter()
    for g in got:
        failures += [f for f in g["failures"] if f not in failures]
        for a in g["aims"]:
            tried.update(a["tried"])
    lore = [dict(sort=a["sort"], ways=a["lesson"]) for g in got for a in g["aims"] if a["sort"]]
    looked = sum(a["looked"] for g in got for a in g["aims"])
    for i, system in enumerate(aims):
        good = [g["aims"][i] for g in got if g["aims"][i]["met"]]
        if good:
            all_ = [(a["edits"], a["origin"], a["steps"]) for a in good] + [x for a in good for x in a["others"]]
            design, steps = _best(system, all_)
            return Found(Course(design, True, "every target is met", list(steps), looked, nearest=design), failures, control.spent, tried, i, lore)
    near = min((a for g in got for a in g["aims"][-1:]), key=lambda a: a["far"])
    whys = [g["why"] for g in got[1:] or got]
    left_out = sum(a["left_out"] for g in got for a in g["aims"])
    why = next((w for w in whys if w != ALL_TRIED), ALL_TRIED if not left_out else f"{left_out} open designs were given up, and no other step is left")
    return Found(Course(None, False, why, list(near["steps"]), looked, problems=[near["problem"]] if near["problem"] else []), failures, control.spent, tried, 0, lore)


def _best(system, answers):
    """The answer that asks for least once everything it can do without is gone. It is also the one most likely to be of
    use elsewhere, since it rests on fewer parts of this system."""
    found = {}
    for edits, origin, steps in sorted(answers, key=lambda x: (len(x[0]), str(x[0])))[:6]:
        short = trim(Design(build(system, edits), edits, origin=origin), Control())
        rests_on = {e.move or e.item.name for e in short.edits if e.do not in ("store", "kind")}
        found.setdefault((len(short.edits), len(rests_on), str(short.edits)), (Design(build(system, edits), edits, origin=origin), steps))
    return found[min(found)]


# ---- what a piece of work teaches about searching

def learned(lore, found, edits):
    """The lore with this work added: old lessons fade, the ways are credited, and the weakest mix makes room for a new one."""
    ways = {s: {n: [x * FADE for x in v] for n, v in w.items()} for s, w in lore.get("ways", {}).items()}
    for part in found.lore:
        here = ways.setdefault(part["sort"], {})
        for n, (events, effort) in part["ways"].items():
            old = here.setdefault(n, [0.0, 0.0])
            here[n] = [old[0] + events, old[1] + effort]
    sort = found.lore[0]["sort"] if found.lore else None
    links = {k: list(v) for k, v in lore.get("links", {}).items()}
    if sort:
        used = {relation_of(e) for e in edits}
        tried = Counter()
        for s, n in found.tried.items():
            tried[relation_of(s)] += n
        for r in tried:
            old = links.setdefault(f"{sort}|{r}", [0.0, 0.0])
            links[f"{sort}|{r}"] = [old[0] * FADE + (r in used), old[1] * FADE + 1]
    mixes = dict(lore.get("mixes", {}))
    works = lore.get("works", 0) + 1
    if works % 4 == 0:
        mixes = _mixed(ways, mixes, works)
    now = {*START, *mixes}
    return dict(ways={s: {n: v for n, v in w.items() if n in now} for s, w in ways.items()}, links=links, mixes=mixes, works=works)


def _mixed(ways, mixes, works, most=3):
    """A new mix from two that did well, with a little of its own. At most `most` such mixes are kept."""
    total = defaultdict(lambda: [0.0, 0.0])
    for w in ways.values():
        for n, (e, c) in w.items():
            total[n][0] += e
            total[n][1] += c
    rate = lambda n: (PRIOR[0] + total[n][0]) / (PRIOR[1] + total[n][1])
    all_ = {**{n: s for n, s in START.items() if not s["free"]}, **mixes}
    best = sorted(all_, key=rate, reverse=True)[:2]
    if len(best) < 2:
        return mixes
    rng = random.Random(works)
    a, b = (all_[n]["w"] for n in best)
    w = tuple(None if x is None and y is None else round(((x or 0.0) + (y or 0.0)) / 2 * rng.uniform(0.7, 1.4), 3) for x, y in zip(a, b))
    out = dict(mixes)
    if len(out) >= most:
        out.pop(min(out, key=rate))
    out[f"mix {works}: {best[0].split(':')[0]} and {best[1].split(':')[0]}"] = dict(free=False, w=w)
    return out
