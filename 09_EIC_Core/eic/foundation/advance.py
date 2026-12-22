"""EIC finds out where its own way of working falls short, invents another way, and keeps it only if it does better.

Nothing here knows what a good way looks like. It is given: a way to write candidates (a Maker), a source of work to
practise on, and what an outcome is worth. From these:

  1. gap()     does the present way miss work that can be done with more time? If not, there is nothing to repair here.
  2. invent()  write candidates, follow each from the same states with the same means, drop the worst half, give the
               rest more states, and write the next ones from what is left. Parts that good candidates share become words.
  3. confirm() the one that is left against the present way, on work drawn after it was chosen.

Every second any of this uses, for the way that wins as for those that lose, is counted in what it cost.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import os
import random
import time

from .contest import Came, apart, verdict
from .exercises import drawn
from .growth import Design, Growth, careful, wider
from .judging import Maker, parts
from .loop import Control
from .proof import apart as contradicts, beyond, clash
from .search import Pool, _own_claims
from .systems import load

# Supplied by the engineer: how much is compared, not what wins.
CORES = min(4, os.cpu_count() or 1)
CLASS = 24                      # candidates written at a time
FIRST = 6                       # states each is first tried on; what is left gets twice as many each time
LATEST = 0.3                    # a comparison starts somewhere in the first part of the work, up to this share of it
PRACTISE, FRESH = 48, 140        # pieces of work to practise on, and to confirm on
WAY, DRAWN, FIRST_DRAWN = "way:which idea comes next", "practice drawn", 10 ** 6      # below that number the engineer may have looked
SMALL = 0.25                    # work done faster than this many seconds teaches nothing about order


@dataclass(frozen=True)
class State:
    """Where a comparison starts: a piece of work, and how far it had been taken when the ways part."""
    work: int
    after: int                  # units of effort
    seed: int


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


# ---- the search for designs, as the work whose way is to be improved

def start(state):
    s = load(drawn(state.work))
    wide = careful(s)
    p = Pool(wide, None, {}, state.seed, _own_claims(), [])
    p.until = 0
    control, going = Control(10 ** 9, 10 ** 6), True
    while going and p.met is None and control.spent < state.after:
        going = p.turn(control)
    return p, control, going


def follow(p, control, rule, seconds, ways=None):
    """Go on from here in one way until the work is done or the means are used."""
    def work():
        t = time.process_time()
        p.judge_by(rule)
        if ways is not None:
            p.ways = [w for w in p.known_ways() if w.name in ways]
        going, far, soon, first = True, p.best, None, None
        while going and p.met is None and (now := time.process_time() - t) < seconds:
            if soon is None and now >= seconds / 4:
                soon = 0.0
            going = p.turn(control)
        now = time.process_time() - t
        met = p.met is not None and now < seconds * 1.1
        return Came(worth(met, now / seconds), 1.0 if met and soon is None else 0.0, said=(met, p.best, control.spent))
    return apart(work, seconds)


def worth(done, share):
    """What the owner is after: that the work is done at all counts half, how little of the means it took the other half."""
    return 0.5 + 0.5 * max(0.0, 1.0 - share) if done else 0.0


FREE, HAND = "the free ways alone", "the ways the engineer set"


def compared(job):
    """One state, followed in each of the ways. A way is a rule, FREE or HAND."""
    state, rules, seconds = job

    def work():
        p, control, going = start(state)
        if p.met is not None or not going:
            return Came(0.0, said=None)
        order, out = list(range(len(rules))), [None] * len(rules)
        random.Random(state.seed).shuffle(order)
        for i in order:
            r = rules[i]
            out[i] = follow(p, control, None if r in (FREE, HAND) else r, seconds, ("plain", "chance") if r == FREE else None)
        return Came(0.0, said=out)
    t = os.times()
    came = apart(work, (len(rules) + 1) * (seconds + 1) + 20)
    return came.said if isinstance(came.said, list) else None, came.used + sum(x.used for x in came.said if x) if isinstance(came.said, list) else came.used


def improve(own, seconds, usual=2.0, seed=None, say=lambda *_: None):
    """One round of EIC working on how it searches. own: its own case. seconds: processor seconds for all of it.

    Returns Told. Whatever comes of it is written down, also that nothing did. Work is drawn once and never used again.
    """
    told, before = Told(), own.value(WAY)
    now = before["rule"] if before else HAND
    first = own.value(DRAWN, FIRST_DRAWN)
    rng = random.Random(first if seed is None else seed)
    found, seen, used, first = gather(first, PRACTISE, 4 * usual, now)
    own.learn(DRAWN, first, "measured", "EIC")
    told.used += used
    told.gap = gap(found, usual) | {"seen": dict(seen)}
    say(told.gap)
    if len(found) < FIRST:
        told.why = "there was not enough work to practise on"
    else:
        good = invent(states(found, rng), usual, seconds * 0.6 - used, rng, told, say, [before["rule"]] if before else [])
        found, _, used, first = gather(first, FRESH, 0)
        own.learn(DRAWN, first, "measured", "EIC")
        told.used += used
        verdicts, done = confirm(good[0], [now, FREE] + ([HAND] if before else []), states(found, rng), usual, told)
        told.confirmed = {k: dict(better=v.better, gain=round(v.gain, 4), chance=round(v.chance, 5), states=v.states, soon=round(v.soon, 4), why=v.why)
                          for k, v in verdicts.items()} | {"done": done}
        if verdicts[now].better and good[0] != now:
            told.kept, told.why = good[0], "it did better than the present way on work drawn after it was chosen"
        else:
            told.why = verdicts[now].why
    row = dict(rule=told.kept, best=told.line[-1]["best"] if told.line else None, why=told.why, used=round(told.used, 1), tried=told.tried, gap=told.gap,
               line=told.line, words=list(told.words), confirmed=told.confirmed, instead_of=now, usual=usual)
    own.learn("round:" + WAY, row, "measured", "EIC")
    if told.kept:
        own.learn(WAY, dict(rule=told.kept, origin="made by EIC", supplied=["what can be read off an idea", "the operations of the language", "what an outcome is worth"]),
                  "inferred", "EIC", ["round:" + WAY])
    return told


def spread(jobs):
    with ThreadPoolExecutor(CORES) as ex:
        return list(ex.map(compared, jobs))


# ---- finding the gap

def fit(work, seconds, now=HAND):
    """Whether this piece of work can teach anything: (kind, effort, seconds used). With no seconds it is not tried at all."""
    def look():
        s = load(drawn(work))
        g, c = Growth(), Control(10 ** 6, 5)
        if g.problem(Design(s), g.picture(Design(s), c)) is None:
            return Came(0.0, said=("nothing was wrong", 0))
        if clash(s) or contradicts(s) or beyond(s, wider(s), c):
            return Came(0.0, said=("cannot be done", 0))
        if not seconds:
            return Came(0.0, said=("open", 0))
        t = time.process_time()
        p, control, going = start(State(work, 0, 0))
        p.judge_by(None if now in (FREE, HAND) else now)
        while going and p.met is None and time.process_time() - t < seconds:
            going = p.turn(control)
        took = time.process_time() - t
        return Came(took, said=("small" if p.met and took < SMALL else "done" if p.met else "not done" if going else "no step left", control.spent))
    came = apart(look, seconds + 20)
    return (work, *(came.said if isinstance(came.said, tuple) else ("stopped", 0)), came.value, came.used)


def gather(first, want, seconds, now=HAND, most=4000):
    """Work of the right size, from what EIC sets itself, starting at number `first`. Also what was seen of the rest.

    Without seconds all work comes back that is not known to be impossible. A comparison that is to decide needs that: work
    chosen because the present way was slow at it would speak for any other way.
    """
    found, seen, used, n = [], Counter(), 0.0, first
    with ThreadPoolExecutor(CORES) as ex:
        while len(found) < want and n < first + most:
            for w, kind, effort, took, u in ex.map(lambda i: fit(i, seconds, now), range(n, n + 32)):
                seen[kind] += 1
                used += u
                if kind in ("done", "open") or kind == "not done" and sum(t is None for *_, t in found) * 2 < want:
                    found.append((w, effort, took if kind == "done" else None))
            n += 32
    return found[:want], seen, used, n


def gap(found, seconds):
    """What the present way misses with the usual means though it can be done with more: that is the sign that the order is at fault."""
    late = [w for w, _, took in found if took and took > seconds]
    return dict(looked=len(found), done=sum(bool(t and t <= seconds) for *_, t in found), only_with_more=len(late), not_even_then=sum(t is None for *_, t in found))


def states(found, rng, each=1):
    out = []
    for w, effort, took in found:
        out += [State(w, int(rng.random() * LATEST * effort) if rng.random() < 0.5 else 0, rng.randrange(10 ** 6)) for _ in range(each)]
    return out


# ---- inventing and confirming

def invent(practice, seconds, means, rng, told, say=lambda *_: None, known=()):
    """The best rules found with these means (processor seconds). Starts from nothing, or from what an earlier round kept."""
    maker, good, seen, began = Maker(rng), [(r, 0.0) for r in known], {}, told.used
    generation = 0
    while not generation or told.used - began < means:
        generation += 1
        fresh = [r for r, _ in good]
        while len(fresh) < CLASS:
            r = maker.next([r for r, _ in good])
            if r not in fresh:
                fresh.append(r)
        told.tried += sum(r not in seen for r in fresh)
        n = FIRST
        order = telling(practice, seen, rng)
        while True:
            at = order[:n]
            jobs = [(s, [r for r in fresh if s not in seen.setdefault(r, {})], seconds) for s in at]
            for (s, rules, _), (came, used) in zip(jobs, spread([j for j in jobs if j[1]] or [])) if all(j[1] for j in jobs) else _some(jobs):
                told.used += used
                for r, c in zip(rules, came or [None] * len(rules)):
                    seen[r][s] = c.value if c else None
            score = {r: _mean(seen[r][s] for s in at) for r in fresh}
            fresh.sort(key=lambda r: (-score[r], len(r)))
            if len(fresh) <= 4 or n >= len(practice):
                break
            fresh, n = fresh[:max(4, len(fresh) // 2)], min(2 * n, len(practice))
        good = [(r, score[r]) for r in fresh[:4]]
        shared = Counter(p for r in {r for r in seen if len(seen[r]) >= 2 * FIRST} for p in set(parts(r)) if len(p) < 40)
        maker.kept = tuple(p for p, k in shared.most_common(6) if k > 1)
        told.words = maker.kept
        told.line.append(dict(generation=generation, best=good[0][0], score=round(good[0][1], 3), states=n, tried=told.tried, used=round(told.used)))
        say(told.line[-1])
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


def _some(jobs):
    left = [j for j in jobs if j[1]]
    return zip(left, spread(left))


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else 0.0


def confirm(rule, others, fresh, seconds, told, tried=1):
    """The rule against each of the others on work it has not met. Returns {other: Verdict}."""
    ways = [rule, *others]
    got = spread([(s, ways, seconds) for s in fresh])
    told.used += sum(u for _, u in got)
    got = [c for c, _ in got if c]
    return {o: verdict([(c[0], c[i]) for c in got], tried) for i, o in enumerate(ways) if i}, \
        {w: (sum(c[i].said != "stopped" and c[i].said[0] for c in got), len(got)) for i, w in enumerate(ways)}
