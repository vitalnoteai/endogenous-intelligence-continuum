"""The slow loop on the synthetic system, case after case: play, find what went wrong, learn, prove, use. Never a score.

    python3 practice/learn.py <practice cases> <first seed> <cases> <chart file> [scrambled]

Prints each case, what the Cause finder said, and every belief with the gate's verdict. Then it plays fresh cases with
what EIC knew at the start and with what it knows now.
"""
from pathlib import Path
import sys
import time

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from develop import STAKE, practice
from eic import cases, trials
from eic.chart import Chart
from eic.contracts import Settings
from eic.ontology import load
from eic.slow_loop import Knowledge, SlowLoop
from synthetic import SyntheticWorld

LEARN_EVERY = 5


def draw(n, seed):
    """Fresh known cases for the gate. The seeds lie far from every other seed used here."""
    return practice(n, first=10**9 + seed % 10**12 * 1000)


def play(knowledge, seed, approver=lambda plan: True, **options):
    eic, ports = knowledge.controller(STAKE, approver, **options), []

    def step(port):
        ports[:] = [port]
        eic(port)
    harm = cases.run(SyntheticWorld(seed=seed), seed=seed, controller=step, stake=STAKE)[1]
    return eic, harm, ports[0]


def one_case(loop, seed):
    knowledge = loop.knowledge()
    eic, harm, port = play(knowledge, seed)

    def build(**options):
        return knowledge.controller(STAKE, lambda plan: True, **options)
    replay = trials.Replay(lambda: SyntheticWorld(seed=seed), seed, build, STAKE, eic)
    faults = loop.review(seed, eic, port.readings, port.brief(), replay)
    return harm, faults, replay.count


def main(taught, first, count, path, arm="intact"):
    ontology = load().scrambled(first) if arm == "scrambled" else load()
    began = practice(taught)
    loop = SlowLoop(ontology, began, Chart(path), None, lambda what: print("  the person is asked:", what) or True)
    loop.trial = trials.answer_error(loop, draw, STAKE)
    for seed in range(first, first + count):
        start = time.time()
        harm, faults, replays = one_case(loop, seed)
        print(seed, f"harm {harm:.0f}", [f.part or f.evidence[-1][:60] for f in faults], f"{replays} replays, {time.time() - start:.0f} s", flush=True)
        if (seed - first + 1) % LEARN_EVERY == 0 and (told := loop.learn()):
            name, verdict = told
            print("  belief", name, verdict.state, {k: verdict.limits.get(k) for k in ("cases", "gain", "why")}, flush=True)
            loop.recheck()
    print("faults blamed on", {p: sum(f.part == p for *_, f in loop.faults) for p in ("role", "equation", "choice", "clash", "chance", None)})
    now, fresh = loop.knowledge(), range(first + 100_000, first + 100_000 + count)
    before = Knowledge(ontology, began, {}, Settings())
    for name, known in (("as it began", before), ("as it is now", now)):
        print(name, "practice cases", len(known.practice), "mean harm", round(sum(play(known, s)[1] for s in fresh) / count, 1), flush=True)


if __name__ == "__main__":
    n, first, count, path, *arm = sys.argv[1:]
    main(int(n), int(first), int(count), path, *arm)
