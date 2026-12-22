"""Rival candidates from one starting point, each paid for from the same budget, judged on services left out of their lessons.

Two ways of finding a representation are run side by side, with the same number of attempts and the same lessons:

    built     EIC changes the best set of views it has: adds one, takes one away or swaps one, several rivals at a time.
              A change stays only if families left out of the lessons are understood better with it.
    by lot    the same number of sets drawn by lot from the same views. What `built` finds has to beat this, or the
              way of finding it was worth nothing.

Every attempt is written to the ledger, the ones that failed too. The final test is not here: `judge.py` runs it in a
process of its own on families nobody trained on.
"""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import random
import time

from . import fitting
from .views import every_view

RIVALS, ENOUGH, MOST = 4, .002, 24          # candidates side by side, the least gain in bits that counts, the most views in a set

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


def drawn(rng):
    return "by lot", rng.sample(every_view(), rng.randint(1, MOST))


def search(table, folds, attempts, way="built", seed=0, start=(), hold=fitting.HOLD, workers=RIVALS):
    """Returns the best set found, its mean bits on families left out, and the ledger of every attempt."""
    global _table
    _table = table
    rng, best, ledger, began = random.Random(seed), list(start), [], time.monotonic()
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        top, each, cost = pool.submit(_attempt, best, hold, folds).result()
        ledger.append(dict(way=way, seed=seed, attempt=0, what="start", views=best, bits=round(top, 4), families=each, seconds=round(cost, 2), kept=True))
        while len(ledger) <= attempts:
            tries = [changed(best, rng) if way == "built" else drawn(rng) for _ in range(min(workers, attempts + 1 - len(ledger)))]
            jobs = [(what, v, pool.submit(_attempt, v, hold, folds)) for what, v in tries]
            parent, winner = top, None
            for what, v, job in jobs:
                bits, each, cost = job.result()
                ledger.append(dict(way=way, seed=seed, attempt=len(ledger), what=what, views=v, bits=round(bits, 4), families=each, seconds=round(cost, 2), kept=False))
                if bits > top + ENOUGH:
                    top, best, winner = bits, v, ledger[-1]
            if winner:
                winner["kept"], winner["gain"] = True, round(top - parent, 4)
    return best, top, dict(way=way, seed=seed, attempts=attempts, hold=hold, bits=round(top, 4), views=best,
                           wall_seconds=round(time.monotonic() - began, 1), cpu_seconds=round(sum(x["seconds"] for x in ledger), 1), rows=ledger)
