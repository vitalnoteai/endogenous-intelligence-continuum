"""Collects practice cases from a real world: known answers, and moves tried at random.

    python3 practice/gather.py <service|hemorrhage> <first seed> <cases> <at once> <folder>

Causes are taken in turn so each is seen equally often. In half the cases the right repair is also
given at a random time, so its effect is seen. Seeds from 10,000 to 19,999 are practice, never scored.
"""
import pickle, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from eic.cases import run

TEST, ACT = 0.35, 0.08      # chance per free tick of a test, and of some act


def world(name, **options):
    if name == "service":
        from eic.worlds.service_world import ServiceWorld as World
    else:
        from eic.worlds.hemorrhage_world import HemorrhageWorld as World
    return World(**options)


def causes(name):
    if name == "service":
        from eic.worlds.service_world import REPAIR
        return [*REPAIR, *REPAIR, "surge", "none"]
    from eic.worlds.hemorrhage_world import SEVERITY
    return [*SEVERITY, "stress", "none"]


def gather(job):
    name, seed, cause, path = job
    if path.exists():
        return seed, "already there"
    rng, w = random.Random(f"{seed}/teacher"), world(name, seed=seed, cause=cause)
    right = w.onset + rng.randrange(2, max(3, w.ticks // 2)) if rng.random() < 0.5 else None

    def teacher(port):
        now = port.readings[-1]
        if now.busy or now.tick < 4:
            return
        key = w.truth()
        if right and now.tick >= right and key["repair"] and not key["repaired_at"] and not given:
            options = w.moves[key["repair"]].options
            given.append(port.request(key["repair"], {k: key["cause"] for k in options}, approved=True))
        elif (draw := rng.random()) < TEST + ACT:
            move = rng.choice([m for m, about in w.moves.items() if about.kind == ("test" if draw < TEST else "act")])
            port.request(move, {k: rng.choice(v) for k, v in w.moves[move].options.items()}, approved=True)
    given = []
    try:
        episode, harm = run(w, seed=seed, controller=teacher, answer_key=True)
    except RuntimeError as fault:
        return seed, cause, f"void: {fault}"
    path.write_bytes(pickle.dumps(episode))
    return seed, cause, round(harm, 1)


if __name__ == "__main__":
    name, first, count, at_once, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
    folder.mkdir(parents=True, exist_ok=True)
    turn = causes(name)
    jobs = [(name, first + i, turn[i % len(turn)], folder / f"{first + i}.pickle") for i in range(count)]
    with ProcessPoolExecutor(at_once) as pool:
        for row in pool.map(gather, jobs):
            print(*row, flush=True)
