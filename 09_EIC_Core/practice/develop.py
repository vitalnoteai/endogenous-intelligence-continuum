"""Development runs of the whole loop on the synthetic system. Never a score.

    python3 practice/develop.py <practice cases> <first seed> <cases>
"""
import sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from eic.cases import run
from eic.compiler import LAWS
from eic.contracts import Stake
from eic.controller import Controller
from eic.ontology import load
from synthetic import SyntheticWorld

ARMS = ("nothing", "eic", "scrambled", "swapped", "reworded")
STAKE = Stake("BCSO:0025", "the output must not fail", permissions=dict(
    look_ab="free", look_cd="free", look_deep="free", support="free", mend="free", rebuild="ask"))


def practice(count, first=10_000):
    """Known cases to learn from: each runs one move asked for at random, so moves and tests are seen working."""
    import random
    cases = []
    for seed in range(first, first + count):
        rng, world = random.Random(f"{seed}/teacher"), SyntheticWorld(seed=seed)

        def teacher(port):
            if port.readings[-1].tick >= 10 and not port.readings[-1].busy and rng.random() < 0.15:
                name = rng.choice(list(world.moves))
                port.request(name, {k: rng.choice(v) for k, v in world.moves[name].options.items()}, approved=True)
        cases.append(run(world, seed=seed, controller=teacher, answer_key=True)[0])
    return tuple(cases)


def one(job):
    seed, arm, taught = job
    world = SyntheticWorld(seed=seed)
    ontology = dict(scrambled=lambda: load().scrambled(seed), reworded=lambda: load().reworded(LAWS, seed),
                    swapped=lambda: load().swapped(filter(None, world.roles.values()), seed)).get(arm, load)()
    eic = None if arm == "nothing" else Controller(ontology, STAKE, taught, lambda plan: True)
    began = time.time()
    _, harm = run(world, seed=seed, controller=eic)
    if eic is None:
        return arm, seed, world.cause, harm, None, None, 0, None
    return (arm, seed, world.cause, harm, [(a.plan.move, a.plan.arguments, a.asked, a.status) for a in eic.actions],
            world.repaired_at, time.time() - began, eic.safe.history[-1]["reason"] if eic.safe.stopped else None)


def first_act(row):
    return next(((m, a) for m, a, _, status in row[4] or () if status == "started" and a), None)


if __name__ == "__main__":
    n, first, count = map(int, sys.argv[1:])
    taught = practice(n)
    jobs = [(s, a, taught) for s in range(first, first + count) for a in ARMS]
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(one, jobs))
    for r in rows:
        if r[0] == "eic":
            print(*r[1:])
    for arm in ARMS:
        mine = [r for r in rows if r[0] == arm]
        print(arm, "mean harm", round(sum(r[3] for r in mine) / len(mine), 1), "stops", sum(r[7] is not None for r in mine),
              "same first act as eic", sum(first_act(r) == first_act(e) for r, e in zip(mine, (r for r in rows if r[0] == "eic"))),
              "seconds a case", round(sum(r[6] for r in mine) / len(mine), 1))
