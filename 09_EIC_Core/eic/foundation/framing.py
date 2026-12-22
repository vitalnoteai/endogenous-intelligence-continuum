"""How a problem is taken up, whole or in some order of pieces, as something EIC can find out about itself (see advance.py).

The ways are those of pieces.py. They are the engineer's; which one pays, on what EIC meets, is not said there. The work
is made of drawn problems that EIC was able to solve one by one, so that together they can be solved for sure, and some
are tied to each other by one more limit, so that no way of dividing them is safe.
"""
import random
import time

from .advance import HAND, Task
from .contest import Came, apart, worth
from .exercises import drawn, together
from .growth import Design, Growth, careful
from .loop import Control
from .pieces import FRAMES, WHOLE
from .search import search
from .systems import load

BLOCK, EASY = 80, 1.0            # drawn problems looked through for one piece of work, and the seconds each may take


def solve(system, seconds, frame, workers=1):
    wide, t = careful(system), time.process_time()
    found = search([wide, system] if wide != system else [system], None, Control(10 ** 9, seconds), workers=workers, frame=frame)
    return found, time.process_time() - t


def made(number):
    """(numbers of the drawn problems, tie) for one piece of work, or None."""
    rng, seeds, first = random.Random(f"work {number}"), [], 10 ** 7 + number * BLOCK
    want = rng.choice((1, 2, 2, 3))
    for seed in range(first, first + BLOCK):
        s = load(drawn(seed))
        g, c = Growth(), Control(10 ** 6, 5)
        if g.problem(Design(s), g.picture(Design(s), c)) is None:
            continue
        if solve(s, EASY, WHOLE)[0].course.met:
            seeds.append(seed)
        if len(seeds) == want:
            return tuple(seeds), rng.randrange(10 ** 6) if want > 1 and rng.random() < 0.34 else None
    return None


class Finite:
    """Proposes the ways there are, for a task that has only a few."""
    kept, used = (), 0.0

    def __init__(self, rng, ways):
        self.rng, self.ways = rng, ways

    def next(self, good):
        return self.rng.choice(self.ways)


class Framing(Task):
    name, usual = "how a problem is taken up", 6.0
    supplied = ("the ways of taking a problem apart", "the sort of work it sets itself", "what an outcome is worth")

    def maker(self, rng, own=None):
        return Finite(rng, FRAMES)

    def fit(self, work, seconds, now):
        def look():
            pieces = made(work)
            if pieces is None or not seconds:
                return Came(0.0, said=("open" if pieces else "nothing found", pieces))
            found, took = solve(load(together(*pieces)), seconds, WHOLE if now == HAND else now)
            return Came(took, said=("done" if found.course.met else "not done", pieces))
        came = apart(look, seconds + 150)
        kind, pieces = came.said if isinstance(came.said, tuple) else ("stopped", None)
        return pieces, kind, 0, came.value, came.used

    def compared(self, work, ways, seconds):
        out, order = [None] * len(ways), list(range(len(ways)))
        random.Random(str(work)).shuffle(order)
        for i in order:
            def follow(way=WHOLE if ways[i] == HAND else ways[i]):
                found, took = solve(load(together(*work)), seconds, way)
                met = found.course.met
                return Came(worth(met, took / seconds), float(met and took < seconds / 4), said=(met, found.aim))
            out[i] = apart(follow, 2 * seconds + 5)
        return out, sum(c.used for c in out)
