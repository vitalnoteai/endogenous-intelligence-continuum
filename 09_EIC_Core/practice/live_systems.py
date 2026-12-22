"""Does BCSO help EIC to find out what a live system does that its description leaves out? Same systems, same number of steps, one arm each.

    python practice/live_systems.py out.json --trials 8 15 30 --shuffles 3

EIC runs in a process of its own with one setting of its mechanism proposals (eic/foundation/uses.py). The rules it hands in are judged by
evaluator/live.py, which shares no code with it. A system counts once, whatever number of steps it was tried with. The systems were made by EIC's
engineer (practice/labelled.py), so this is development evidence only.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]

import eic.foundation as foundation                                    # noqa: E402
from eic.foundation import forecasts, uses                             # noqa: E402
from evaluator.live import Port, Twin, right                           # noqa: E402
from evaluator.stats import compared                                   # noqa: E402
from labelled import SYSTEMS                                           # noqa: E402

EFFORT, SECONDS = 60000, 60


def one(job):
    name, arm, trials = job
    s = SYSTEMS[name]
    if arm.get("labels"):
        forecasts.bind = lambda system, events=(), graph=None, bind=forecasts.bind: named(bind(system, events, graph), s.labels)
    uses.switch(proposals=arm["proposals"])
    eic, twin = foundation.EIC(), Twin(s.description, s.truth)
    eic.outside.ports["move"] = port = Port(twin)
    eic.ask("rig", s.description)
    for m in s.description["moves"]:
        eic.outside.grant(m["name"], "owner", "move", m["name"], 1000, 1000)
    try:
        got = eic.examine("rig", port, trials=trials, effort=EFFORT, seconds=SECONDS, mode="clean")
    except Exception as e:                                   # a crash is a failed attempt, not a missing one
        return dict(system=name, arm=arm["name"], trials=trials, right=False, foretold=0.0, bare=0.0, crashed=f"{type(e).__name__}: {e}")
    rules = eic.record.open("rig").value("rules") or []
    share, bare = right(rules, s.description, s.truth)
    return dict(system=name, arm=arm["name"], trials=trials, right=share == 1.0 and bool(rules or bare == 1.0), foretold=share, bare=bare, steps=got["trials"],
                shown=[x.get("shown", 0.0) for x in rules], says=[a["says"] for a in got["abilities"]])


def named(binding, labels):
    """A control: the right classes, written in by hand."""
    import numpy as np
    for p in binding.odds:
        v = np.zeros_like(binding.odds[p])
        v[[binding.reading.at[c] for c in labels.get(p, ())] or [-1]] = 1
        binding.odds[p] = v / v.sum()
    return binding


def arms(shuffles):
    parts = lambda links: dict(links=links, by="parts")
    return [dict(name="no BCSO", proposals="off"), dict(name="pool", proposals="as it is"),
            *(dict(name=f"pool, links scrambled {i}", proposals={"scrambled": i}) for i in range(shuffles)), dict(name="parts", proposals=parts("as it is")),
            dict(name="parts, right classes given", proposals=parts("as it is"), labels=True),
            *(dict(name=f"parts, targets shuffled {i}", proposals=parts({"targets": i})) for i in range(shuffles)),
            *(dict(name=f"right classes, targets shuffled {i}", proposals=parts({"targets": i}), labels=True) for i in range(shuffles))]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out")
    p.add_argument("--trials", type=int, nargs="+", default=[8, 15, 30])
    p.add_argument("--shuffles", type=int, default=3)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    chosen = arms(a.shuffles)
    jobs = [(n, arm, t) for t in a.trials for n in SYSTEMS for arm in chosen]
    with ProcessPoolExecutor(a.workers, mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=1) as pool:
        rows = list(pool.map(one, jobs))
    of = lambda arm: {(r["system"], r["trials"]): r for r in rows if r["arm"] == arm}
    out = dict(standing="development, systems by the same engineer", limits=dict(effort=EFFORT, seconds=SECONDS), rows=rows, arms={}, comparisons=[])
    for arm in chosen:
        mine = [r for r in rows if r["arm"] == arm["name"]]
        out["arms"][arm["name"]] = {f"right at {t}": sum(r["right"] for r in mine if r["trials"] == t) for t in a.trials} | dict(
            of=len(SYSTEMS), foretold=round(sum(r["foretold"] for r in mine) / len(mine), 3), crashed=sum("crashed" in r for r in mine))
    pairs = [("pool", "no BCSO"), ("parts", "no BCSO"), ("parts", "pool"), ("parts, right classes given", "pool"),
             *(("pool", f"pool, links scrambled {i}") for i in range(a.shuffles)), *(("parts", f"parts, targets shuffled {i}") for i in range(a.shuffles)), *(("parts, right classes given", f"right classes, targets shuffled {i}") for i in range(a.shuffles))]
    for new, old in pairs:
        x, y = of(new), of(old)
        got = compared([(k[0], int(x[k]["right"]), int(y[k]["right"])) for k in sorted(x)], 0.1, {}, 1 - 0.05 / len(pairs))
        out["comparisons"].append(dict(new=new, old=old, **{k: got[k] for k in ("verdict", "why", "effect", "interval", "families", "runs")}))
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(dict(arms=out["arms"], comparisons=out["comparisons"]), indent=1))


if __name__ == "__main__":
    main()
