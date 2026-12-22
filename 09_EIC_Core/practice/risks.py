"""Does BCSO help EIC to ask the right questions of a design it has just made? The same finished designs for every arm.

    python practice/risks.py out.json --each 4 --shuffles 5

EIC designs an answer to each development problem once. Then every risk it knows how to try is tried on that design, whatever BCSO says:
that is the arm "every risk", and it shows which risks were real, meaning that a limit broke or a purpose became unreachable. An arm that goes
by BCSO tries some of them. It is good if it leaves out the risks that are nothing and none that is real. Trying is what costs, so each
arm is also set against picking as many at random. Whether a risk is real is judged by EIC's own probe, the same for every arm, so this
compares ways of picking and says nothing about the probe itself.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eic.foundation import EIC, uses                                   # noqa: E402
from eic.foundation.probe import happenings, probe, settled            # noqa: E402
from eic.foundation.systems import load                                # noqa: E402
from evaluator import families                                         # noqa: E402

EFFORT, SECONDS = 200_000, 40


def one(job):
    n, problem, shuffles = job
    eic = EIC()
    eic.ask(f"p{n}", problem["asked"])
    got = eic.pursue(f"p{n}", effort=EFFORT, seconds=SECONDS, mode="clean")
    design = got.get("design") or eic.record.open(f"p{n}").value("design") or {}
    if not design.get("system"):
        return dict(problem=n, family=problem["family"], designed=False)
    system = load(design["system"])
    uses.switch(checks=dict(by="all"))
    keys = [(r, says) for r, says, _, _ in happenings(system)]
    tried = [dict(risk=list(k), settled=settled(x), real=x["keeps"] is False or bool(x.get("costs"))) for k, x in zip(keys, probe(system), strict=True)]
    asks = {}
    for name, how in arms(shuffles).items():
        uses.switch(checks=how)
        asks[name] = [list(k) for k in ((r, says) for r, says, _, _ in happenings(system))]
    return dict(problem=n, family=problem["family"], designed=True, tried=tried, asks=asks)


def arms(shuffles):
    return {"no BCSO": dict(links="off", by="pool"), "pool": dict(links="as it is", by="pool"), "parts": dict(links="as it is", by="parts"),
            **{f"pool, targets shuffled {i}": dict(links={"targets": i}, by="pool") for i in range(shuffles)},
            **{f"parts, targets shuffled {i}": dict(links={"targets": i}, by="parts") for i in range(shuffles)}}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out")
    p.add_argument("--each", type=int, default=4)
    p.add_argument("--shuffles", type=int, default=5)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    problems = families.development(a.each, 0)
    with ProcessPoolExecutor(a.workers, mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=1) as pool:
        rows = list(pool.map(one, [(i, x, a.shuffles) for i, x in enumerate(problems)]))
    made = [r for r in rows if r["designed"]]
    all_, real = sum(len(r["tried"]) for r in made), sum(t["real"] for r in made for t in r["tried"])
    out = dict(standing="development, problems by the same engineering team", designs=len(made), families=len({r["family"] for r in made}),
               risks_tried=all_, real=real, not_settled=sum(not t["settled"] for r in made for t in r["tried"]), arms={"every risk": dict(tried=all_, real_found=real, families_with_one_missed=[])})
    for name in arms(a.shuffles):
        tried = found = 0
        missed = set()
        for r in made:
            asked = {tuple(k) for k in r["asks"][name]}
            tried += len(asked)
            found += sum(t["real"] and tuple(t["risk"]) in asked for t in r["tried"])
            missed |= {r["family"] for t in r["tried"] if t["real"] and tuple(t["risk"]) not in asked}
        out["arms"][name] = dict(tried=tried, real_found=found, by_luck=round(real * tried / all_, 1) if all_ else 0, families_with_one_missed=sorted(missed))
    out["rows"] = rows
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
