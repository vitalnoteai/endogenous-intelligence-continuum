"""Rival candidates from one starting point, each paid for from the same budget, judged on services left out of their lessons.

Three ways of finding a representation are run side by side, with the same number of attempts and the same lessons:

    built     EIC learns from its own attempts, the failed ones most of all, what each piece of a view is worth: which part
              of the message, what is taken from it, how the two are related. It draws its next rivals by that, also views it
              has never tried, and keeps changing the best set it has. A change stays only if families left out of the
              lessons are understood better with it.
    climbing  the same changes to the best set, but drawn by lot
    by lot    the same number of sets drawn by lot from the same views. What `built` finds has to beat this, or the
              way of finding it was worth nothing.

Every attempt is written to the ledger, the ones that failed too. The final test is not here: `judge.py` runs it in a
process of its own on families nobody trained on.
"""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import random
import time

import numpy as np

from . import fitting
from .views import every_view

RIVALS, ENOUGH, MOST = 4, .002, 12          # candidates side by side, the least gain in bits that counts, the most views in a set
FIRST = .2                                  # the share of attempts drawn by lot before anything can be learned from them

_table = None                               # shared with the worker processes by forking, so it is worked out only once


def _attempt(views, hold, folds):
    begin = time.process_time()
    each = fitting.by_family(_table, views, folds, hold)
    return sum(each.values()) / len(each), {str(k): round(v, 4) for k, v in each.items()}, time.process_time() - begin


def _prepare(view):
    names, rows, cols, amounts = _table.view(view)
    return view, (names, rows, cols, amounts)


def prepare(table, workers=RIVALS):
    """Works out every view once, side by side."""
    global _table
    _table = table
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        table.seen.update(pool.map(_prepare, every_view(), chunksize=2))
    return table


def changed(views, rng):
    """One change to a set of views."""
    rest = [v for v in every_view() if v not in views]
    what = rng.choice(("add", "add", "take away", "swap") if len(views) > 1 else ("add",))
    if len(views) >= MOST and what == "add":
        what = "swap"
    left = list(views)
    if what != "add":
        left.remove(rng.choice(left))
    return what, left + ([rng.choice(rest)] if what != "take away" else [])


def pieces(view):
    """What a view is made of. What is learned about a piece holds for every view that has it."""
    return [("all",), (view[0],), *((view[0], k, x) for k, x in enumerate(view[1:])), ("view", *view)]


class Worth:
    """What each piece has been worth, from every attempt so far: bits of a set, as a sum over the pieces in it."""

    def __init__(self, pull=3.0):
        self.pull, self.sets, self.bits = pull, [], []

    def learn(self, views, bits):
        if views:
            self.sets.append(views)
            self.bits.append(bits)

    def of(self):
        """view -> what adding it should be worth."""
        names = {p: i for i, p in enumerate(dict.fromkeys(p for v in every_view() for p in pieces(v)))}
        row = lambda views: np.bincount([names[p] for v in views for p in pieces(v)], minlength=len(names)).astype(float)
        x, y = np.array([row(v) for v in self.sets]), np.array(self.bits)
        middle, mean = y.mean(), x.mean(0)
        w = np.linalg.solve((x - mean).T @ (x - mean) + self.pull * np.eye(len(names)), (x - mean).T @ (y - middle))
        return {v: float(row([v]) @ w) for v in every_view()}


def meant(best, worth, rng, warm):
    """A change to the best set, or a new set, drawn by what the pieces have been worth. warm: how much is still left to chance."""
    of = worth.of()
    spread = (max(of.values()) - min(of.values())) * warm + 1e-9
    draw = lambda views, sign: max(views, key=lambda v: sign * of[v] + spread * rng.gauss(0, 1))
    if rng.random() < warm:
        left = set(every_view())
        out = []
        for _ in range(rng.randint(4, MOST)):
            out.append(draw(sorted(left), 1))
            left.remove(out[-1])
        return "new set", out
    out = list(best)
    what = rng.choice(("add", "swap", "swap two", "take away")) if len(out) > 2 else "add"
    if len(out) >= MOST and what == "add":
        what = "swap"
    for _ in range({"add": 0, "swap": 1, "swap two": 2, "take away": 1}[what]):
        out.remove(draw(out, -1))
    for _ in range({"add": 1, "swap": 1, "swap two": 2, "take away": 0}[what]):
        out.append(draw([v for v in every_view() if v not in out], 1))
    return what, out


def drawn(rng):
    return "by lot", rng.sample(every_view(), rng.randint(1, MOST))


def search(table, folds, attempts, way="built", seed=0, start=(), hold=fitting.HOLD, workers=RIVALS):
    """Returns the best set found, its mean bits on families left out, and the ledger of every attempt."""
    global _table
    _table = table
    rng, best, ledger, worth, began = random.Random(seed), list(start), [], Worth(), time.monotonic()
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        top, each, cost = pool.submit(_attempt, best, hold, folds).result()
        ledger.append(dict(way=way, seed=seed, attempt=0, what="start", views=best, bits=round(top, 4), families=each, seconds=round(cost, 2), kept=True))
        while len(ledger) <= attempts:
            at = len(ledger) / attempts
            tries = [drawn(rng) if way == "by lot" or way == "built" and at < FIRST else changed(best, rng) if way == "climbing"
                     else meant(best, worth, rng, .5 * (1 - at)) for _ in range(min(workers, attempts + 1 - len(ledger)))]
            jobs = [(what, v, pool.submit(_attempt, v, hold, folds)) for what, v in tries]
            parent, winner = top, None
            for what, v, job in jobs:
                bits, each, cost = job.result()
                worth.learn(v, bits)
                ledger.append(dict(way=way, seed=seed, attempt=len(ledger), what=what, views=v, bits=round(bits, 4), families=each, seconds=round(cost, 2), kept=False))
                if bits > top + ENOUGH:
                    top, best, winner = bits, v, ledger[-1]
            if winner:
                winner["kept"], winner["gain"] = True, round(top - parent, 4)
    return best, top, dict(way=way, seed=seed, attempts=attempts, hold=hold, bits=round(top, 4), views=best,
                           wall_seconds=round(time.monotonic() - began, 1), cpu_seconds=round(sum(x["seconds"] for x in ledger), 1), rows=ledger)
