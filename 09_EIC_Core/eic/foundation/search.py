"""Look for a design with several searches at once, each weighing the same choices a little differently.

One order of looking can be lucky or unlucky. The searches run in rounds with twice the effort each time, and share
every failure they found between rounds, so what one learned about how the system breaks spares the others.
"""
from collections import Counter
from dataclasses import dataclass, field
import multiprocessing
import os

from .growth import Design, Growth, build
from .loop import Control, Course, pursue

# (cost of mending a part EIC added, weight of a lost purpose, unfinished changes in a row, uses what it learned about searching)
WAYS = ((1.0, 3.0, 0, True), (0.5, 4.0, 0, False), (1.0, 5.0, 2, True), (0.5, 5.0, 2, False))      # half always ignore it
FIRST = 1500


@dataclass
class Found:
    course: Course
    failures: list
    effort: int = 0
    tried: Counter = field(default_factory=Counter)       # how often each sort of change was tried


def search(system, library, control, failures=()):
    """The design with the fewest changes among those the first successful round finds, or how near it came."""
    failures, effort, nearest, sorts = list(failures), FIRST, None, Counter()
    while True:
        why = control.refuses()
        if why:
            return Found(_short(nearest, why), failures, control.spent, sorts)
        part = control.part(1.0)
        limit = min(effort, max(1, part.effort // len(WAYS)))
        got = _round(system, library, failures, limit, part)
        control.spend(max(1, sum(g[4] for g in got)))
        for g in got:
            failures += [f for f in g[3] if f not in failures]
            sorts.update(g[9])
        good = [g for g in got if g[0]]
        if good:
            edits, origin = min(((g[1], g[10]) for g in good), key=lambda e: (len(e[0]), str(e)))
            design = Design(build(system, edits), edits, origin=origin)
            tried, steps = sum(g[5] for g in got), next(g[2] for g in good if g[1] == edits)
            return Found(Course(design, True, "every target is met", steps, tried, nearest=design), failures, control.spent, sorts)
        for g in got:
            if nearest is None or g[6] < nearest[6]:
                nearest = g
        if got and all(g[7] == "no step is left to try" for g in got):
            return Found(_short(nearest, "no step is left to try"), failures, control.spent, sorts)
        effort *= 2


def _short(nearest, why):
    return Course(None, False, why, list(nearest[2]) if nearest else [], problems=[nearest[8]] if nearest else [])


def _one(way, system, library, failures, effort, seconds):
    mend, lost, patience, learned = WAYS[way]
    g = Growth(library, mend=mend, lost=lost, seed=way, patience=patience, habits=library.habits() if library and learned else None)
    g.failures = list(failures)
    control = Control(effort, seconds, reserve=0)
    c = pursue(g, Design(system), control)
    last = c.state or c.nearest
    edits, origin = (last.edits, last.origin) if last else ((), ())
    far = 0 if c.met else g.distance(g.picture(c.nearest, control)) if c.nearest else 99
    return c.met, edits, c.steps, g.failures, control.spent, c.tried, far, c.why, str(c.problems[0]) if c.problems else "", g.tried, origin


def _round(system, library, failures, effort, control):
    if library:
        library = library.copy()                 # plain data, so that no search touches the record
    jobs = [(w, system, library, failures, effort, control.seconds) for w in range(len(WAYS))]
    if (os.cpu_count() or 1) < 2 or multiprocessing.current_process().daemon:
        return [_one(*j) for j in jobs]
    with multiprocessing.get_context("fork").Pool(min(len(jobs), os.cpu_count())) as pool:
        waiting = [pool.apply_async(_one, j) for j in jobs]
        while not all(w.ready() for w in waiting):
            waiting[0].wait(0.05)
            for w in waiting:
                w.wait(0.02)
            if control.stopped and control.stopped():
                pool.terminate()
                return []
        return [w.get() for w in waiting]
