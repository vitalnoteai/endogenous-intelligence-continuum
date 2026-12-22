"""Development runs on the cases that do not end at the repair (course_world.py). Never a score.

    python3 practice/course.py <practice cases> <first seed> <cases> <arms...>

Arms: nothing, eic, onemove (EIC without its care pathways), free (pathways without BCSO's order and conditions), and
scrambled, swapped, reworded (pathways on wrong links, one wiring for the whole run).
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import random
import sys
import time

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from eic import compiler
from eic.cases import run
from eic.compiler import LAWS
from eic.contracts import Stake
from eic.controller import Controller
from eic.ontology import load
from course_world import CourseWorld

STAKE = Stake("BCSO:0025", "the output must not fail", permissions=dict(
    look_ab="free", look_cd="free", look_deep="free", hold="free", release="free", secure="free", mend="free", rebuild="ask"))


def practice(count, first=20_000):
    """Known cases. Moves are asked for at random, more of the right repair, so that what follows a repair is seen too."""
    cases = []
    for seed in range(first, first + count):
        rng, world = random.Random(f"{seed}/teacher"), CourseWorld(seed=seed)

        def teacher(port):
            if port.readings[-1].tick >= 10 and not port.readings[-1].busy and rng.random() < 0.15:
                name, truth = rng.choice(list(world.moves)), world.truth()
                if world._active and rng.random() < 0.4:
                    port.request(truth["repair"], dict(site=world.cause), approved=True)
                elif world.repaired_at is not None and rng.random() < 0.4:
                    port.request("secure", approved=True)
                else:
                    port.request(name, {k: rng.choice(v) for k, v in world.moves[name].options.items()}, approved=True)
        cases.append(run(world, seed=seed, controller=teacher, answer_key=True)[0])
    return tuple(cases)


def wiring(arm, first):
    return dict(scrambled=lambda: load().scrambled(first), reworded=lambda: load().reworded(LAWS, first),
                swapped=lambda: load().swapped(filter(None, CourseWorld.roles.values()), first)).get(arm, load)()


def one(job):
    seed, arm = job
    world = CourseWorld(seed=seed)
    options = dict(onemove=dict(pathways=False), free=dict(pathways="free")).get(arm, {})
    eic = None if arm == "nothing" else Controller(WIRED[arm], STAKE, TAUGHT, lambda plan: True, **options)
    began = time.time()
    _, harm = run(world, seed=seed, controller=eic)
    moves = [(a.asked, a.plan.move, *a.plan.arguments.values()) for a in eic.actions if a.status == "started"] if eic else []
    stopped = eic.safe.history[-1]["reason"] if eic and eic.safe.stopped else None
    return arm, seed, world.cause, world.onset, round(harm, 1), world.repaired_at, world.relapsed_at, moves, stopped, round(time.time() - began)


if __name__ == "__main__":
    n, first, count = map(int, sys.argv[1:4])
    arms, TAUGHT = sys.argv[4:], practice(n)
    WIRED, rows = {a: wiring(a, first) for a in arms}, []
    for arm in set(arms) - {"nothing"}:            # studied once here, and shared by the processes that play the cases
        compiler.learned(WIRED[arm], TAUGHT[0].brief, TAUGHT)
    with ProcessPoolExecutor(3) as pool:
        for row in pool.map(one, [(s, a) for s in range(first, first + count) for a in arms]):
            rows.append(row)
            print(*row, flush=True)
    for arm in arms:
        mine = [r[4] for r in rows if r[0] == arm]
        print(arm, "mean harm", round(sum(mine) / len(mine), 1), "relapses", sum(r[6] is not None for r in rows if r[0] == arm))
