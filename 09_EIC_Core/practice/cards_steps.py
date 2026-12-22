"""How many steps EIC needs until its rule is right, with the right classes given: without cards, with the real ones, with their values dealt out
again, and with cards that say exactly what is so (hidden_ways.py). The last is no result of BCSO. It shows the most that any card could do here.

    python practice/cards_steps.py [--first 6 --last 26] [--systems hoist gate]
"""
import argparse
import multiprocessing
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

from live_cards import PARTS, cards, live, questions, reading, relied, uses                     # noqa: E402
from hidden_ways import WAYS                                                                    # noqa: E402

ARMS = {"no cards": None, "real": ("as it is", 0), "values dealt 0": ("values", 0), "values dealt 1": ("values", 1), "what is so": ("so", 0)}


def one(job):
    name, arm, trials = job
    if ARMS[arm]:
        how, seed = ARMS[arm]
        r = reading()
        kinds = {c: int(k) for c, k in zip(r.ids, r.kind)}
        if how == "so":
            true, part = {c: dict(v) for c, v in cards.dealt("as it is", 0, kinds).items()}, WAYS[name][0]
            for c in live.SYSTEMS[name].labels.get(part, ()):
                true[c].update({s: frozenset([w]) for s, w in WAYS[name][1].items()})
            cards.dealt = lambda *_: true
            uses.switch_cards(dict(relied=0.9))
        else:
            uses.switch_cards(dict(deal=how, seed=seed, relied=relied(cards.dealt(how, seed, kinds), questions(), kinds, (name,))))
    return live.one((name, dict(name=arm, proposals=PARTS, labels=True), trials))["right"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--first", type=int, default=6)
    p.add_argument("--last", type=int, default=26)
    p.add_argument("--systems", nargs="+", default=[n for n, (part, _) in WAYS.items() if part in live.SYSTEMS[n].labels])
    a = p.parse_args()
    budgets = range(a.first, a.last + 1)
    jobs = [(n, arm, t) for n in a.systems for arm in ARMS for t in budgets]
    with multiprocessing.get_context("fork").Pool(4, maxtasksperchild=1) as pool:      # a fresh copy for every attempt: settings are kept per process
        got = dict(zip(jobs, pool.map(one, jobs, chunksize=1)))
    print(f"{'steps until right for good':28}", *(f"{x:>15}" for x in ARMS))
    for n in a.systems:
        row = []
        for arm in ARMS:
            wrong = [t for t in budgets if not got[n, arm, t]]
            row.append(f"over {a.last}" if a.last in wrong else str(max(wrong, default=a.first - 1) + 1))
        print(f"{n:28}", *(f"{x:>15}" for x in row))
