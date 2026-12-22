"""Do the cards help EIC to find out what a live system does unseen? The arms of live_systems.py, with one more thing switched.

    python practice/live_cards.py out.json --trials 8 15 30 --deals 3

Every arm reads the links by parts. How far the cards are relied on is counted anew for each arm and each system, with that system left out, so a
control is not made to trust cards more than they have earned. Practice systems by EIC's engineer: development evidence only.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                       # four processes with four threads each stand in each other's way
import live_systems as live                                              # noqa: E402
from cards_fit import questions, relied                                  # noqa: E402
from eic.foundation import cards, uses                                   # noqa: E402
from eic.foundation.binding import reading                               # noqa: E402

PARTS = dict(links="as it is", by="parts")


def one(job):
    name, arm, trials = job
    if arm["deal"]:
        r = reading()
        kinds = {c: int(k) for c, k in zip(r.ids, r.kind)}
        share = relied(cards.dealt(arm["deal"], arm["seed"], kinds), questions(), kinds, (name,)) if arm["relied"] is None else arm["relied"]
        uses.switch_cards(dict(deal=arm["deal"], seed=arm["seed"], relied=share))
    return live.one((name, dict(name=arm["name"], proposals=PARTS, labels=arm["labels"]), trials)) | dict(relied=(uses.cards() or {}).get("relied"))


def arms(deals, relied=None):
    out = []
    for labels, said in ((False, "EIC's own matches"), (True, "right classes given")):
        for deal in (None, "as it is", "classes", "same kind", "values"):
            for seed in range(deals if deal not in (None, "as it is") else 1):
                out.append(dict(name=f"{said}, {'no cards' if deal is None else 'real cards' if deal == 'as it is' else f'cards dealt by {deal} {seed}'}", deal=deal, seed=seed, labels=labels, relied=relied))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out")
    p.add_argument("--trials", type=int, nargs="+", default=[8, 15, 30])
    p.add_argument("--deals", type=int, default=3)
    p.add_argument("--relied", type=float, help="the same share for every arm instead of what was counted")
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    chosen = arms(a.deals, a.relied)
    jobs = [(n, arm, t) for t in a.trials for n in live.SYSTEMS for arm in chosen]
    with ProcessPoolExecutor(a.workers, mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=1) as pool:
        rows = list(pool.map(one, jobs))
    out = dict(standing="development, systems by the same engineer", rows=rows, arms={})
    for arm in chosen:
        mine = [r for r in rows if r["arm"] == arm["name"]]
        out["arms"][arm["name"]] = {f"right at {t}": sum(r["right"] for r in mine if r["trials"] == t) for t in a.trials} | dict(
            of=len(live.SYSTEMS), foretold=round(sum(r["foretold"] for r in mine) / len(mine), 3), crashed=sum("crashed" in r for r in mine))
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, v in out["arms"].items():
        print(f"{k:50}", v)


if __name__ == "__main__":
    main()
