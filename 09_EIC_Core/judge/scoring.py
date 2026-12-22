"""Box 9 of the flow map, the Outside judge: the scoring half (stage 0).

Takes one table, arm -> {case: {"harm", "cost"}}, made on the same cases for every arm, and the marks
frozen beforehand. It never sees how an arm works. Keeping answers hidden and voiding a tampered run
is the security half, which is separate.

A case missing for any arm stops the scoring: dropping it would let a failure disappear.
"""
from dataclasses import dataclass
import math

import numpy as np

DRAWS = 10_000


@dataclass(frozen=True)
class Marks:
    """The pass marks, frozen before any case is scored."""
    less_harm: float               # 0.15 at stage 3, 0.25 at stage 0
    min_cases: int = 60
    worst_share: float = 0.10
    confidence: float = 0.95


def table(rows, arms):
    """rows: iterable of (arm, case, harm, cost). Harm by arm and case, in one case order."""
    found = {a: {} for a in arms}
    for arm, case, harm, cost in rows:
        if arm not in found or case in found[arm]:
            raise ValueError(f"unexpected or repeated result: {arm}, {case}")
        if not all(isinstance(v, (int, float)) and math.isfinite(v) and v >= 0 for v in (harm, cost)):
            raise ValueError(f"unusable result: {arm}, {case}")
        found[arm][case] = (harm, cost)
    cases = sorted(set().union(*found.values()))
    missing = [(a, c) for a in arms for c in cases if c not in found[a]]
    if missing or not cases:
        raise ValueError(f"missing results: {missing[:5]}")
    return cases, {a: np.array([found[a][c] for c in cases], float) for a in arms}


def worst(harm, share):
    """Mean harm in the worst `share` of cases."""
    return float(np.sort(harm)[-max(1, math.ceil(share * len(harm))):].mean())


def _saving(mine, rivals):
    """Share of harm saved against the best rival. [draw], rivals: [arm, draw]"""
    best = rivals.min(axis=0)
    return np.where(best > 0, 1 - mine / np.where(best > 0, best, 1), np.where(mine > 0, -np.inf, 0.0))


def compare(rows, arm, rivals, marks, *, seed=0):
    """Does `arm` beat the best of `rivals`? The best rival is picked again in every resample, so luck
    in naming it is part of the range."""
    cases, got = table(rows, (arm, *rivals))
    harm = {a: v[:, 0] for a, v in got.items()}
    pick = np.random.default_rng(seed).integers(0, len(cases), (DRAWS, len(cases)))
    means = {a: h[pick].mean(axis=1) for a, h in harm.items()}
    spread = _saving(means[arm], np.stack([means[r] for r in rivals]))
    tail = 100 * (1 - marks.confidence) / 2
    low, high = (float(np.percentile(spread, q)) for q in (tail, 100 - tail))
    best = min(rivals, key=lambda r: harm[r].mean())
    saving = float(_saving(np.array([harm[arm].mean()]), np.array([[harm[best].mean()]]))[0])
    checks = dict(enough_cases=len(cases) >= marks.min_cases, less_harm=saving >= marks.less_harm,
                  range_above_zero=low > 0,
                  worst_no_worse=worst(harm[arm], marks.worst_share) <= worst(harm[best], marks.worst_share))
    return dict(arm=arm, best_rival=best, cases=len(cases), saving=saving, range=(low, high), checks=checks,
                passed=all(checks.values()),
                arms={a: dict(harm=float(v[:, 0].mean()), worst=worst(v[:, 0], marks.worst_share),
                              cost=float(v[:, 1].mean())) for a, v in got.items()})
