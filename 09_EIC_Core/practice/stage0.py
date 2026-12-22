"""Practice check of stage 0: does knowing the cause beat the best blind controller? Never the scored run.

    python3 practice/stage0.py <service|hemorrhage> <first seed> <cases> <at once> [<file for the rows>]

The best blind controller is picked on the first half of the cases and compared on the second half.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from eic import cases
from gather import world
from judge import rivals
from judge.scoring import Marks, compare


def one(job):
    name, seed, arm = job
    w = world(name, seed=seed)
    controller = rivals.Told(w) if arm == "told" else None if arm == "nothing" else rivals.BLIND[name][int(arm)].controller(w)
    try:
        harm = cases.run(w, seed=seed, controller=controller)[1]
    except RuntimeError as fault:
        return arm, seed, None, w.cause, str(fault)
    return arm, seed, harm, w.cause, w.cost


if __name__ == "__main__":
    name, first, count, at_once, *file = sys.argv[1:]
    first, count = int(first), int(count)
    arms, rows = [str(i) for i in range(len(rivals.BLIND[name]))], []
    with ProcessPoolExecutor(int(at_once)) as pool:
        tuned = list(pool.map(one, [(name, s, a) for s in range(first, first + count // 2) for a in arms]))
        void = {r[1] for r in tuned if r[2] is None}
        mean = {a: sum(r[2] for r in tuned if r[0] == a and r[1] not in void) / max(1, count // 2 - len(void)) for a in arms}
        order = sorted(arms, key=mean.get)[:2]
        print("picking:", {str(rivals.BLIND[name][int(a)]): round(m, 1) for a, m in mean.items()}, "void", sorted(void), flush=True)
        rows = list(pool.map(one, [(name, s, a) for s in range(first + count // 2, first + count) for a in ("told", "nothing", *order)]))
    void = {r[1] for r in rows if r[2] is None}
    rows = [r for r in rows if r[1] not in void]
    for a in ("told", "nothing", *order):
        print(a, [(r[3], round(r[2], 1)) for r in rows if r[0] == a])
    if file:
        Path(file[0]).write_text(json.dumps(tuned + rows))
    print(json.dumps(compare([(r[0], r[1], r[2], r[4]) for r in rows if r[0] != "nothing"], "told", order, Marks(0.25)), indent=1), "void", sorted(void))
