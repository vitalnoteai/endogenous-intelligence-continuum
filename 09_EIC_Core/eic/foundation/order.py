"""How the search for designs chooses its next idea, as something EIC can improve (see advance.py).

A way here is a rule in the language of judging.py. The work to practise on is what EIC sets itself (exercises.py), and
the ways are compared from one state of one search: everything open, tried and learned so far is the same for each.
"""
from dataclasses import dataclass
import os
import random
import time

from .advance import FREE, HAND, Task
from .contest import Came, apart, worth
from .exercises import drawn
from .growth import Design, Growth, careful, wider
from .judging import Maker, parts
from .loop import Control
from .proof import apart as contradicts, beyond, clash
from .search import Pool, _own_claims
from .systems import load

LATEST = 0.3                    # a comparison starts somewhere in the first part of the work, up to this share of it
SMALL = 0.25                    # work done faster than this many seconds teaches nothing about order


@dataclass(frozen=True)
class State:
    """Where a comparison starts: a piece of work, and how far it had been taken when the ways part."""
    work: int
    after: int                  # units of effort
    seed: int


class Order(Task):
    """The task, as advance.py needs it."""
    name, usual = "which idea comes next", 2.0
    supplied = ("what can be read off an idea", "the operations of the language", "when ideas may be judged again", "what an outcome is worth")
    others = (FREE, HAND)

    def maker(self, rng, own=None):
        return Maker(rng)

    def parts(self, way):
        return parts(way)

    def fit(self, work, seconds, now):
        return fit(work, seconds, now)

    def states(self, found, rng):
        return states(found, rng)

    def compared(self, state, ways, seconds):
        return compared((state, ways, seconds))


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


def states(found, rng, each=1):
    out = []
    for w, effort, took in found:
        out += [State(w, int(rng.random() * LATEST * effort) if rng.random() < 0.5 else 0, rng.randrange(10 ** 6)) for _ in range(each)]
    return out
