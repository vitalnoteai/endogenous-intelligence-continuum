"""Pre-declared ablation and closed-loop matrix on the open S1 simulator.

Conditions are fixed here before any result is read. 100 seeds per budget regime.
Primary outcome: mean deficit D per cycle over 90 cycles (lower is better).
Secondary: fraction of the 90 decisions that differ from the full controller.
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # python -I does not add the script folder

import json, platform, sys, time
from multiprocessing import Pool
import numpy as np
import s1sim

SEEDS = range(1000, 1100)
REGIMES = {"ample": 40.0, "scarce": 10.0}
CONDITIONS = {
    "full": dict(),
    "no_lifecycle_score": dict(use_P=False),
    "no_lifecycle_dynamics": dict(couple=False),
    "no_lifecycle_at_all": dict(use_P=False, couple=False),
    "shuffled_weights": dict(omega="shuffle"),
    "horizon1": dict(H=1),
    "horizon1_no_lifecycle_score": dict(H=1, use_P=False),
    "stripped_model": dict(model="stripped"),
    "stripped_model_no_lifecycle_score": dict(model="stripped", use_P=False),
    "closed_loop": dict(connect=True),
    "closed_loop_no_lifecycle_score": dict(connect=True, use_P=False),
    # Added after the first run showed connect=True is exactly inert (see README): F computed per candidate course.
    "closed_loop_per_course": dict(connect="course"),
    "closed_loop_per_course_no_lifecycle_score": dict(connect="course", use_P=False),
    "reactive": dict(policy="reactive"),
    "no_action": dict(policy="none"),
}


def one(args):
    regime, seed = args
    w = s1sim.World(seed, REGIMES[regime])
    out = {}
    for name, kw in CONDITIONS.items():
        kw = dict(kw)
        if kw.get("omega") == "shuffle":
            kw["omega"] = np.random.default_rng(seed + 7).permutation(s1sim.OMEGA)
        D, dec = s1sim.run(w, **kw)
        out[name] = (D, dec)
    base = out["full"][1]
    return regime, seed, {k: dict(deficit=v[0], changed=sum(a != b for a, b in zip(v[1], base)) / len(base),
                                   actions=sum(a is not None for a in v[1])) for k, v in out.items()}


def paired(a, b, rng):
    d = np.array(b) - np.array(a)
    boots = [rng.choice(d, len(d)).mean() for _ in range(4000)]
    return dict(mean_difference=float(d.mean()), ci95=[float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
                worse=int((d > 1e-9).sum()), better=int((d < -1e-9).sum()), same=int((np.abs(d) <= 1e-9).sum()))


if __name__ == "__main__":
    t0 = time.time()
    jobs = [(r, s) for r in REGIMES for s in SEEDS]
    with Pool() as p:
        rows = p.map(one, jobs, chunksize=4)
    rng = np.random.default_rng(0)
    summary = {}
    for regime in REGIMES:
        rs = [x[2] for x in rows if x[0] == regime]
        def col(c): return [r[c]["deficit"] for r in rs]
        summary[regime] = dict(
            mean_deficit={c: float(np.mean(col(c))) for c in CONDITIONS},
            decisions_changed_vs_full={c: float(np.mean([r[c]["changed"] for r in rs])) for c in CONDITIONS},
            contrasts={
                "remove lifecycle score terms (H=4, exact model)": paired(col("full"), col("no_lifecycle_score"), rng),
                "remove lifecycle dynamics coupling": paired(col("full"), col("no_lifecycle_dynamics"), rng),
                "remove both": paired(col("full"), col("no_lifecycle_at_all"), rng),
                "shuffle the 19 weights": paired(col("full"), col("shuffled_weights"), rng),
                "remove score terms when horizon is 1": paired(col("horizon1"), col("horizon1_no_lifecycle_score"), rng),
                "remove score terms when forecast model is stripped": paired(col("stripped_model"), col("stripped_model_no_lifecycle_score"), rng),
                "connect F and epsilon (closed loop) vs open": paired(col("full"), col("closed_loop"), rng),
                "remove score terms in the closed loop": paired(col("closed_loop"), col("closed_loop_no_lifecycle_score"), rng),
                "connect F per candidate course vs open": paired(col("full"), col("closed_loop_per_course"), rng),
                "remove score terms with F per course": paired(col("closed_loop_per_course"), col("closed_loop_per_course_no_lifecycle_score"), rng),
                "horizon 4 vs 1": paired(col("full"), col("horizon1"), rng),
                "predictive vs reactive": paired(col("full"), col("reactive"), rng),
            })
    meta = dict(seeds=len(SEEDS), python=platform.python_version(), numpy=np.__version__, seconds=round(time.time() - t0, 1))
    json.dump(dict(meta=meta, summary=summary, rows=[dict(regime=r, seed=s, conditions=c) for r, s, c in rows]),
              open(sys.argv[1] if len(sys.argv) > 1 else "results.json", "w"), indent=1)
    print(json.dumps(dict(meta=meta, summary=summary), indent=1))
