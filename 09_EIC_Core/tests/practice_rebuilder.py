"""Practice for the Rebuilder: a small settings-driven searcher on artificial problems.

A family is a number that draws its own structure: how many unknowns, how stretched and rotated
the landscape is, how rough, how noisy, how far away the answer lies. A draw of a family changes the
start, the noise and the place of the answer. The version sets how the searcher works; the score is how many
factors of ten it closed of the starting gap, and the cost is the readings it took.

    python3 tests/practice_rebuilder.py [runs] [first run]      independent runs, each from its own seed
"""
from functools import lru_cache
from pathlib import Path
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.rebuilder import Rebuilder, Store, founder

READINGS, MOST = 120, 8
SPACE = dict(
    first_step=dict(area="reason", low=-2.0, high=1.0),          # log10 of the first step size
    repeats=dict(area="reason", low=1.0, high=6.0),              # readings averaged for each comparison
    widen=dict(area="discover", low=1.0, high=2.0),              # step size after a success
    narrow=dict(area="discover", low=0.5, high=1.0),             # and after a failure
    share=dict(area="discover", low=0.1, high=1.0),              # share of the unknowns moved at once
    leap=dict(area="invent", low=0.0, high=0.5),                 # how often to try something far away
    leap_size=dict(area="invent", low=1.0, high=10.0),
    shape=dict(area="invent", options=["even", "heavy", "two_point"]),
    carry=dict(area="learn", low=0.0, high=0.95),                # how much of the last success is repeated
    per_unknown=dict(area="learn", low=0.0, high=0.5))           # how fast each unknown learns its own step
@lru_cache(maxsize=4096)
def structure(family):
    r = np.random.default_rng([family, 77])
    n = int(r.integers(2, MOST + 1))
    turn = np.eye(MOST)
    if r.random() < 0.5:
        turn[:n, :n] = np.linalg.qr(r.normal(size=(n, n)))[0]
    weights = np.where(np.arange(MOST) < n, 10 ** (r.uniform(0, 2) * r.random(MOST)), 0.0)
    return n, turn, weights, r.uniform(0, 0.5) * (r.random() < 0.5), 10 ** r.uniform(-4, -1), r.uniform(0.5, 3)


def evaluate(version, problems, seed):
    v = version["values"]
    m = len(problems)
    n, turn, weights, rough, noise, far = (np.array(x) for x in zip(*(structure(p["family"]) for p in problems)))
    used = np.arange(MOST) < n[:, None]
    answer = np.stack([np.random.default_rng([p["family"], p["draw"]]).normal(size=MOST) for p in problems])
    answer *= far[:, None] / np.sqrt(n)[:, None]
    r = np.random.default_rng(seed)

    def gap(x):
        z = np.einsum("mij,mj->mi", turn, (x - answer) * used)
        return (weights * (z ** 2 + rough[:, None] * (1 - np.cos(4 * z)))).sum(1)
    x, last, own = np.zeros((m, MOST)), np.zeros((m, MOST)), np.zeros((m, MOST))
    size = np.full(m, 10.0 ** v["first_step"])
    start = gap(x)
    repeats = int(round(v["repeats"]))
    here = start * (1 + noise * r.normal(size=m) / np.sqrt(repeats))
    for _ in range(READINGS // repeats - 1):
        z, coin, scale = r.normal(size=(m, MOST)), r.random((m, MOST)), np.abs(r.normal(size=m))
        shape = dict(even=z, heavy=z / np.maximum(scale, 0.1)[:, None], two_point=np.sign(z))[v["shape"]]
        chosen = used & ((coin < v["share"]) | (coin == np.where(used, coin, 2).min(1, keepdims=True)))
        leap = np.where(r.random(m) < v["leap"], v["leap_size"], 1.0)
        move = (shape * np.exp(own) * (size * leap)[:, None] + v["carry"] * last) * chosen
        there = gap(x + move)
        seen = there + noise * start * r.normal(size=m) / np.sqrt(repeats)
        won = seen < here
        x = np.where(won[:, None], x + move, x)
        here = np.where(won, seen, here)
        last = np.where(won[:, None], move, 0.5 * last)
        size = np.clip(size * np.where(won, v["widen"], v["narrow"]), 1e-6, 1e3)
        drift = v["per_unknown"] * won[:, None] * chosen * (np.abs(z) - 0.8)      # 0.8: the mean of |z|
        own = np.clip(own + drift, -3, 3)
    return np.clip(np.log10(start / np.maximum(gap(x), 1e-12)), -1, 6).tolist(), float(m * READINGS)


def charter(run):
    r = np.random.default_rng([run, 5])
    families = r.choice(10 ** 9, 72, replace=False).tolist()
    return dict(space=SPACE, practice=families[:24], unrelated=families[24:], min_gain=0.05, tolerance=0.3, error_rate=0.05,
                seed=run, screen=48, confirm=192, draws=24, searches=40, max_changes=40)


def start(run):
    """A first version with every setting drawn at random: nobody picked it to be easy or hard to improve."""
    r = np.random.default_rng([run, 6])
    return {n: str(r.choice(s["options"])) if "options" in s else float(r.uniform(s["low"], s["high"])) for n, s in SPACE.items()}


def chain(run, attempts=6, path=None):
    """Attempts in a row from a random start. Returns the store and what each attempt found."""
    store = Store(path or ":memory:", charter(run), founder(start(run), charter(run)))
    builder = Rebuilder(store)
    return store, [builder.step(store.live(), evaluate, lambda report: True) for _ in range(attempts)]


def without_learning(run, child):
    """The control: the same first change, judged from the same start, with all that the search learned left out."""
    first = founder(start(run), charter(run))
    store = Store(":memory:", charter(run), first)
    return Rebuilder(store).step(store.live(), evaluate, lambda report: True, dict(first, values=child["values"]))


def longest(records):
    best = now = 0
    for r in records:
        now = now + 1 if r["state"] == "released" else 0
        best = max(best, now)
    return best


if __name__ == "__main__":
    runs, first = (int(x) for x in (sys.argv[1:] + ["10", "9000"][len(sys.argv) - 1:]))
    reached = 0
    for run in range(first, first + runs):
        store, records = chain(run)
        reached += longest(records) >= 3
        print("run", run, "longest row of released versions", longest(records), flush=True)
        for r in records:
            b, q = r.get("better", {}), r.get("quicker", {})
            print(f"   {r['reason'][:44]:44s} {str(r.get('change')):60s} gain {b.get('gain', 0):.3f} p {b.get('p', 1):.4f}  "
                  f"cost {q.get('cost_before', 0):.0f} -> {q.get('cost_after', 0):.0f} p {q.get('p', 1):.4f} "
                  f"gave up {q.get('gave_up')}  level {r['level']:.4f}", flush=True)
        made = next((r for r in records if r["child"]), None)
        control = without_learning(run, store.body(made["child"])) if made else {}
        q = control.get("quicker", {})
        print(f"   first change with the learning left out: {control.get('reason')}, "
              f"cost {q.get('cost_before', 0):.0f} -> {q.get('cost_after', 0):.0f} p {q.get('p', 1):.4f}", flush=True)
    print(f"three in a row in {reached} of {runs} runs")
