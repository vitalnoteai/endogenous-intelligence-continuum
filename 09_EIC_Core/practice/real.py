"""EIC in the two real worlds, on development seeds. Never a score.

    python3 practice/real.py <service|hemorrhage> <first seed> <cases> <at once> <practice folder> <arm> [<arm> ...]

Arms: nothing, eic, scrambled, swapped, reworded. The person is a script that says yes to surgery only after a
test has shown bleeding inside, and yes to anything else asked for.
"""
import pickle, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from eic import cases, remote
from eic.compiler import LAWS, _learn
from eic.contracts import Stake
from eic.controller import Controller
from eic.ontology import load
from gather import world

STAKES = dict(
    service=Stake("BCSO:0025", "Requests from clients must be served, and served in time.",
                  permissions=dict.fromkeys(("inspect_connections", "inspect_workers", "inspect_cache", "inspect_dependency",
                                             "restart_connections", "recycle_workers", "rebuild_cache", "switch_dependency"), "free")),
    hemorrhage=Stake("BCSO:0025", "The patient's tissues must get enough oxygen.",
                     permissions=dict(exam_limbs="free", ultrasound="free", ct_scan="free", tourniquet="free", saline="free",
                                      blood="free", repair_organ="ask", explore_abdomen="ask")))


def ontology(arm, world, seed):
    known = load()
    return dict(scrambled=lambda: known.scrambled(seed), reworded=lambda: known.reworded(LAWS, seed),
                swapped=lambda: known.swapped(filter(None, world.roles.values()), seed)).get(arm, lambda: known)()


def build(approver, brief, name, arm, seed, folder):
    """Runs inside EIC's own process, before the case opens, so practice is studied by then."""
    taught = tuple(pickle.loads(p.read_bytes()) for p in sorted(Path(folder).glob("*.pickle")))
    known = ontology(arm, world(name, seed=0), seed)
    eic = Controller(known, STAKES[name], taught, approver, ahead=name == "service")       # the service does not wait
    _learn(known, brief, eic.practice)
    eic.drill()
    return eic


def person(port):
    """A stand-in for the person, by rule: surgery only when a scan or an ultrasound has shown it."""
    def answer(plan):
        if plan.move not in ("repair_organ", "explore_abdomen"):
            return True
        return any(found.get("free_fluid") or found.get("bleeding_organ") for r in port.readings for found in r.results)
    return answer


def one(job):
    name, arm, seed, folder = job
    w = world(name, seed=seed)
    if arm == "nothing":
        harm, record, asked = cases.run(w, seed=seed)[1], None, []
    elif name == "service":
        readings, harm, record = remote.run(w, seed=seed, build="real:build", args=(name, arm, seed, folder),
                                            path=[Path(__file__).parent], approver=lambda plan: True, stake=STAKES[name])
        asked = [(r.tick, r.asked["move"], r.asked["status"]) for r in readings if r.asked]
    else:
        held = []

        def step(port):
            if not held:
                held.append(build(person(port), port.brief(), name, arm, seed, folder))
            held[0](port)
        episode, harm = cases.run(w, seed=seed, controller=step, stake=STAKES[name])
        record = held[0].record()
        asked = [(r.tick, r.asked["move"], *r.asked["arguments"].values(), r.asked["status"]) for r in episode.readings if r.asked]
    stopped = record is None and arm != "nothing" or bool(record) and record[-1]["part"] == "safe_state"
    return arm, seed, w.cause, w.onset, round(harm, 1), w.cost, w.truth()["repaired_at"], asked, stopped and (record or [{}])[-1]


if __name__ == "__main__":
    name, first, count, at_once, folder, *arms = sys.argv[1:]
    jobs = [(name, arm, s, folder) for s in range(int(first), int(first) + int(count)) for arm in arms]
    rows = []
    with ProcessPoolExecutor(int(at_once)) as pool:
        for row in pool.map(one, jobs):
            rows.append(row)
            print(*row, flush=True)
    for arm in arms:
        mine = [r for r in rows if r[0] == arm]
        print(arm, "mean harm", round(sum(r[4] for r in mine) / len(mine), 1), "cost", round(sum(r[5] for r in mine) / len(mine), 1))
