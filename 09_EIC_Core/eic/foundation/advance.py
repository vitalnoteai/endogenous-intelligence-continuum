"""EIC finds out where its own way of working falls short, invents another way, and keeps it only if it does better.

Nothing here knows what a good way looks like. It is given: a way to write candidates (a Maker), a source of work to
practise on, and what an outcome is worth. From these:

  1. gap()     does the present way miss work that can be done with more time? If not, there is nothing to repair here.
  2. invent()  write candidates, follow each from the same states with the same means, drop the worst half, give the
               rest more states, and write the next ones from what is left. Parts that good candidates share become words.
  3. confirm() the one that is left against the present way, on work drawn after it was chosen.

Every second any of this uses, for the way that wins as for those that lose, is counted in what it cost, and the seconds given
are kept to: nothing is started that is expected not to fit. What each of the three may use is a share of the whole.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import os
import random

from .contest import verdict

# Supplied by the engineer: how much is compared, not what wins.
CORES = min(4, os.cpu_count() or 1)
CLASS = 24                      # candidates written at a time
FIRST = 6                       # states each is first tried on; what is left gets twice as many each time
STILL = 2                       # generations without gain after which inventing stops
PRACTISE, FRESH = 48, 140        # pieces of work to practise on, and to confirm on, at most
LOOK, SEEK = 0.2, 0.6           # looking for the gap ends at this share of the seconds, inventing at this one; the rest confirms
ROUNDS = 3                      # generations there should be room for: with fewer, nothing is learned from the one before
WAY, DRAWN, FIRST_DRAWN = "way:", "practice drawn:", 10 ** 6      # below that number the engineer may have looked


@dataclass
class Told:
    """What came of it, to be written down whole."""
    kept: str | None = None
    why: str = ""
    used: float = 0.0           # processor seconds, for everything
    tried: int = 0
    gap: dict = field(default_factory=dict)
    line: list = field(default_factory=list)      # the best of each generation, with where it came from
    confirmed: dict = field(default_factory=dict)
    words: tuple = ()


FREE, HAND = "the free ways alone", "the ways the engineer set"       # two ways every task may name to be held against


def improve(own, task, seconds, usual=None, seed=None, say=lambda *_: None):
    """One round of EIC working on one of its own ways of working. own: its own case. task: see order.py. seconds: processor seconds for all of it.

    Returns Told. Whatever comes of it is written down, also that nothing did. Work is drawn once and never used again.
    """
    usual = usual or task.usual
    told, now = Told(), task.present(own)
    known = [] if now == HAND else [now]
    first = own.value(DRAWN + task.name, FIRST_DRAWN)
    rng = random.Random(first if seed is None else seed)
    found, seen, used, first = gather(task, first, PRACTISE, 4 * usual, now, means=seconds * LOOK)
    own.learn(DRAWN + task.name, first, "measured", "EIC")
    told.used += used
    told.gap = gap(found, usual) | {"seen": dict(seen)}
    say(told.gap)
    if len(found) < FIRST:
        told.why = "there was not enough work to practise on"
    else:
        good = invent(task, task.states(found, rng), usual, seconds * SEEK - used, rng, told, say, known, own)
        found, _, used, first = gather(task, first, FRESH, 0, means=(seconds - told.used) / 2)
        own.learn(DRAWN + task.name, first, "measured", "EIC")
        told.used += used
        verdicts, done = confirm(task, good[0], list(dict.fromkeys([now, *task.others])), task.states(found, rng), usual, told, means=seconds - told.used)
        told.confirmed = {k: dict(better=v.better, gain=round(v.gain, 4), chance=round(v.chance, 5), states=v.states, soon=round(v.soon, 4), why=v.why)
                          for k, v in verdicts.items()} | {"done": done}
        if now not in verdicts:
            told.why = "no time was left to confirm anything"
        elif verdicts[now].better and good[0] != now:
            told.kept, told.why = good[0], "it did better than the present way on work drawn after it was chosen"
        else:
            told.why = verdicts[now].why
    row = dict(rule=told.kept, best=told.line[-1]["best"] if told.line else None, why=told.why, used=round(told.used, 1), tried=told.tried, gap=told.gap,
               line=told.line, words=list(told.words), confirmed=told.confirmed, instead_of=now, usual=usual)
    own.learn("round:" + task.name, row, "measured", "EIC")
    if told.kept:
        own.learn(WAY + task.name, dict(rule=told.kept, origin="made by EIC", supplied=list(task.supplied)),
                  "inferred", "EIC", ["round:" + task.name])
        task.kept(own, told.kept)
    return told


class Task:
    """What improve() needs to know of a way of working. order.py and words.py fill it in."""
    name, usual, supplied, others = "", 2.0, (), (HAND,)      # others: what a new way is held against besides the present one
    unsolved = 0.5            # how much of the practice may be work the present way could not do at all, which may be impossible

    def present(self, own):
        """The way in use."""
        kept = own.value(WAY + self.name)
        return kept["rule"] if kept else HAND

    def kept(self, own, way):
        """Something more to write down once a way is kept."""

    def maker(self, rng, own=None):
        """Something with next(good), which writes one more candidate, and `used`, the processor seconds it took itself."""
        raise NotImplementedError

    def parts(self, way):
        return []

    def fit(self, work, seconds, now):
        """(work, kind, effort, seconds, all it used) for the piece of work with this number; kind as in gather()."""
        raise NotImplementedError

    def states(self, found, rng):
        return [w for w, *_ in found]

    def compared(self, state, ways, seconds):
        """([Came for each way] or None, processor seconds): each way from this state with the same means."""
        raise NotImplementedError


def spread(task, jobs, means=float("inf")):
    """What came of each job, a few at a time, until the next few are not expected to fit in the processor seconds left."""
    out, used = [], 0.0
    with ThreadPoolExecutor(CORES) as ex:
        while len(out) < len(jobs):
            if used + CORES * used / max(len(out), 1) > means or means <= 0:
                break
            some = list(ex.map(lambda j: task.compared(*j), jobs[len(out):len(out) + CORES]))
            used += sum(u for _, u in some)
            out += some
    return out


# ---- finding the gap

def gather(task, first, want, seconds, now=HAND, most=4000, means=float("inf")):
    """Work of the right size, from what EIC sets itself, starting at number `first`. Also what was seen of the rest.

    Without seconds all work comes back that is not known to be impossible. A comparison that is to decide needs that: work
    chosen because the present way was slow at it would speak for any other way.
    """
    found, seen, used, n = [], Counter(), 0.0, first
    with ThreadPoolExecutor(CORES) as ex:
        while len(found) < want and n < first + most and used + CORES * used / max(n - first, 1) <= means:
            for w, kind, effort, took, u in ex.map(lambda i: task.fit(i, seconds, now), range(n, n + CORES)):
                seen[kind] += 1
                used += u
                if kind in ("done", "open") or kind == "not done" and sum(t is None for *_, t in found) < want * task.unsolved:
                    found.append((w, effort, took if kind == "done" else None))
            n += CORES
    return found[:want], seen, used, n


def gap(found, seconds):
    """What the present way misses with the usual means though it can be done with more: that is the sign that the order is at fault."""
    late = [w for w, _, took in found if took and took > seconds]
    return dict(looked=len(found), done=sum(bool(t and t <= seconds) for *_, t in found), only_with_more=len(late), not_even_then=sum(t is None for *_, t in found))


# ---- inventing and confirming

def invent(task, practice, seconds, means, rng, told, say=lambda *_: None, known=(), own=None):
    """The best rules found with these means (processor seconds). Starts from nothing, or from what an earlier round kept."""
    maker, good, seen, began = task.maker(rng, own), [(r, 0.0) for r in known], {}, told.used
    generation, rungs = 0, 3
    size = max(6, min(CLASS, int(means / (ROUNDS * rungs * FIRST * seconds))))    # halving the class and doubling the states: each rung costs as much
    left = lambda: means - (told.used - began)
    while not generation or left() > 0:
        generation += 1
        fresh = [r for r, _ in good]
        for _ in range(20 * size):                        # there may be fewer ways than that
            if len(fresh) >= size:
                break
            r = maker.next([r for r, _ in good])
            if r not in fresh:
                fresh.append(r)
        told.used, maker.used = told.used + maker.used, 0.0          # some makers look for what is missing, which is work too
        told.tried += sum(r not in seen for r in fresh)
        n = FIRST
        order = telling(practice, seen, rng)
        while True:
            at = order[:n]
            jobs = [(s, [r for r in fresh if s not in seen.setdefault(r, {})], seconds) for s in at]
            jobs = [j for j in jobs if j[1]]
            done = spread(task, jobs, left())
            for (s, rules, _), (came, used) in zip(jobs, done):
                told.used += used
                for r, c in zip(rules, came or [None] * len(rules)):
                    seen[r][s] = c.value if c else None
            score = {r: _mean(seen[r].get(s) for s in at) for r in fresh}
            fresh.sort(key=lambda r: (-score[r], len(r)))
            if len(fresh) <= 4 or n >= len(practice) or len(done) < len(jobs):
                break
            fresh, n = fresh[:max(4, len(fresh) // 2)], min(2 * n, len(practice))
        good = [(r, score[r]) for r in fresh[:4]]
        shared = Counter(p for r in {r for r in seen if len(seen[r]) >= 2 * FIRST} for p in set(task.parts(r)) if len(p) < 40)
        maker.kept = tuple(p for p, k in shared.most_common(6) if k > 1)
        told.words = maker.kept
        told.line.append(dict(generation=generation, best=good[0][0], score=round(good[0][1], 3), states=n, tried=told.tried, used=round(told.used)))
        say(told.line[-1])
        if generation > STILL and told.line[-1]["score"] - max(x["score"] for x in told.line[:-STILL]) < 0.01:
            break                                         # going on costs as much as before and brings nothing more
    return [r for r, _ in good]


def telling(practice, seen, rng):
    """Practice in the order to use it: work that told candidates apart before, and by turns work nobody was tried on or that
    told nothing yet. Work everyone fails or everyone does alike says nothing about which way is better."""
    apart_, rest = [], []
    for s in rng.sample(practice, len(practice)):
        got = [seen[r][s] for r in seen if seen[r].get(s) is not None]
        (apart_ if got and max(got) - min(got) > 0.05 else rest).append(s)
    out = []
    while apart_ or rest:
        out += [apart_.pop()] if apart_ else []
        out += [apart_.pop()] if apart_ else []
        out += [rest.pop()] if rest else []
    return out


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else 0.0


def confirm(task, rule, others, fresh, seconds, told, tried=1, means=float("inf")):
    """The rule against each of the others on work it has not met, as much of it as the seconds left allow: how much is never
    decided by how the comparison is going. Returns {other: Verdict}."""
    ways = [rule, *others]
    got = spread(task, [(s, ways, seconds) for s in fresh], means)
    told.used += sum(u for _, u in got)
    got = [c for c, _ in got if c]
    if not got:
        return {}, {}
    return {o: verdict([(c[0], c[i]) for c in got], tried) for i, o in enumerate(ways) if i}, \
        {w: (sum(c[i].said != "stopped" and c[i].said[0] for c in got), len(got)) for i, w in enumerate(ways)}
