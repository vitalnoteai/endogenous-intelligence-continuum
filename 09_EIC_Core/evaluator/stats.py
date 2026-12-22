"""Comparing two arms at the level of families, from the same problems, seeds and limits.

Runs of one family share its structure, so they are averaged first and a family counts once. Two intervals are given. The
one the verdict rests on makes no assumption about the shape of the differences: it is exact for any independent
values between -1 and 1 with a common mean, also when all of them are equal, where a bootstrap would shrink to a point.
The bootstrap over families is shown beside it.
"""
from math import comb
import random

import numpy as np

STEPS = 400                                        # the interval is worked out to a 200th
STAKES = [i / 12 for i in range(1, 12)]            # shares of the largest stake allowed


def no_failure_bound(failures, trials, sure=0.95):
    """The largest failure rate that still fits what was seen, one-sided. 0 of 35 gives about 8.2 percent."""
    if not trials:
        return 1.0
    if failures >= trials:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(60):
        rate = (low + high) / 2
        at_most = sum(comb(trials, k) * rate ** k * (1 - rate) ** (trials - k) for k in range(failures + 1))
        low, high = (rate, high) if at_most > 1 - sure else (low, rate)
    return high


def any_shape(values, sure=0.95):
    """The interval for the mean of independent values in [-1, 1], with no assumption on their shape.

    For a supposed mean, bet against it on every value, with stakes that could never lose more than all. If the supposed mean is the
    true one, the average gain over the stakes is 1 or less, so it passes 1 / (1 - sure) with a chance of at most 1 - sure
    (Markov). Means against which the bets have gained more than that are left out.
    """
    if not values:
        return [-1.0, 1.0]
    x, m = (np.asarray(values, float) + 1) / 2, np.arange(1, STEPS)[:, None] / STEPS
    stakes = np.concatenate([np.array(STAKES) / m, -np.array(STAKES) / (1 - m)], axis=1)          # for every supposed mean, both ways
    gains = np.prod(1 + stakes[:, :, None] * (x - m[:, :, None]), axis=2).mean(axis=1)
    left = [2 * i / STEPS - 1 for i in 1 + np.flatnonzero(gains < 1 / (1 - sure))]
    left += [end for end in (-1.0, 1.0) if all(v == end for v in values)]             # at the ends one value elsewhere rules it out
    step = 2 / STEPS
    return [round(float(max(-1.0, min(left) - step)), 4), round(float(min(1.0, max(left) + step)), 4)] if left else [round(sum(values) / len(values), 4)] * 2


def bootstrap(values, sure=0.95, draws=4000, seed=0):
    if not values:
        return [-1.0, 1.0]
    r, n = random.Random(seed), len(values)
    means = sorted(sum(r.choices(values, k=n)) / n for _ in range(draws))
    cut = int((1 - sure) / 2 * draws)
    return [round(means[cut], 4), round(means[-1 - cut], 4)]


def by_family(pairs):
    """[(family, new, old)] with 1 for success and 0 for failure -> family -> (runs, new share, old share, difference)."""
    out = {}
    for family, new, old in pairs:
        out.setdefault(family, []).append((new, old))
    return {f: dict(runs=len(v), new=sum(a for a, _ in v) / len(v), old=sum(b for _, b in v) / len(v), difference=sum(a - b for a, b in v) / len(v))
            for f, v in sorted(out.items())}


def compared(pairs, worthwhile, critical, sure=0.95, few=20):
    """Better, worse or not shown, and what that rests on.

    worthwhile: the smallest gain that counts. critical: family -> the loss that may be allowed there.
    Better needs the whole interval at or above the worthwhile gain, and no critical family past its allowed loss.
    """
    families = by_family(pairs)
    differences = [f["difference"] for f in families.values()]
    low, high = any_shape(differences, sure)
    mean = sum(differences) / len(differences) if differences else 0.0
    losses = {f: -families[f]["difference"] for f, allowed in critical.items() if f in families and -families[f]["difference"] > allowed + 1e-12}
    missing = [f for f in critical if f not in families]
    if high < 0:
        verdict, why = "worse", "the whole interval lies below no change"
    elif low >= worthwhile and mean > 0 and not losses and not missing:
        verdict, why = "better", "the whole interval lies at or above the smallest gain that counts"
    else:
        verdict = "not shown"
        why = "a critical family lost more than allowed" if losses else "a critical family was not run" if missing else \
            "the interval reaches below the smallest gain that counts" if low < worthwhile else "no gain"
    return dict(verdict=verdict, why=why, effect=round(mean, 4), interval=[low, high], sure=sure, bootstrap=bootstrap(differences, sure),
                families=len(families), runs=len(pairs), worthwhile=worthwhile, critical_losses=losses, critical_not_run=missing,
                each_pair={f: v for f, v in families.items()} if len(families) <= few else None)


def families_needed(gain, spread, worthwhile, power=0.8, sure=0.95, tries=200, most=200, seed=0):
    """How many families are needed to show a true gain, by trying it out with the same interval.

    `spread` is the standard deviation of the family differences, estimated on development problems. Differences are drawn as -1, 0 or 1 with
    that mean and as near that spread as those values allow. Returns None when `most` families are not enough.
    """
    r = random.Random(seed)
    either = min(1.0, max(abs(gain), spread ** 2 + gain ** 2))            # the chance that a family differs at all
    up = (either + gain) / 2
    enough = lambda n: sum(any_shape(r.choices((1, -1, 0), (up, either - up, 1 - either), k=n), sure)[0] >= worthwhile for _ in range(tries)) >= power * tries
    n = 4
    while n <= most and not enough(n):
        n *= 2
    low = n // 2
    while n - low > 1 and n <= 2 * most:
        mid = (n + low) // 2
        low, n = (low, mid) if enough(mid) else (mid, n)
    return n if n <= most else None
