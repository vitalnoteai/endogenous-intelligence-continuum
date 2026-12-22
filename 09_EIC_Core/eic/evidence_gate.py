"""Box 11 of the flow map, the evidence gate (stage 4).

  repeat on fresh cases (`_gain`, the loop in `decide`) -> does it hold up? no: reject,
  keep the record -> is there enough proof? no: hold as unknown -> was it already
  known? yes: label it recall (`_novel`) -> accept it, with its limits (`_limits`).

`trial(claim, n, seed)` returns n pairs (loss with the claim, loss without it), or
(with, without, facts) where `facts` are numbers known about the case beforehand. A loss is
harm, error or cost: zero or more, lower is better. The seed must choose the cases.

Each case gives a gain, (without - with) / (without + with), between -1 and 1. Two bets run
at once and either may stop the trial after any batch:
  for       "on average the claim gains nothing"  -> accepted when this bet pays 1 / FALSE_BELIEF
  against   "it gains at least WORTH"             -> rejected when this bet pays 1 / FALSE_REJECT
A bet's fair price is 1 at every look, so by Ville's inequality the chance that it EVER pays
1 / a when its statement is true is at most a, however often we look. Nothing is assumed about
the shape of the losses, only that cases are independent.

Faults in the input: a missing or unusable result (None, NaN, negative) is scored as the worst
possible for each bet, so gaps can only move a claim towards unknown. More results than asked
for, or a result that is not a pair, is a broken trial and raises ValueError.
"""
from hashlib import sha256
from math import isfinite

import numpy as np
from scipy.stats import t as student

from .contracts import Verdict, pack

# The stage 4 mark is no false belief in 300 empty claims. The chance of at least one is at most
# 300 * FALSE_BELIEF, so this gives a 95% chance or better of passing.
FALSE_BELIEF = 0.05 / 300
FALSE_REJECT = 0.05          # a wrong rejection loses a useful claim but plants nothing false
WORTH = 0.05                 # a relative gain under 5% is not worth a place in the chart
BATCH = 20
MAX_CASES = 400              # beyond this the claim is held as unknown. See the measured power in the tests.
MAPPING = 80                 # extra cases after acceptance: an estimate free of early-stopping luck, and the limits
BANDS = 4
KNOWN = 0.5                  # the chart already held it more likely than not
# Stakes for the bets. The average over a spread of stakes is itself a fair bet, so none need be tuned.
STAKES = np.array([1 / 32, 1 / 16, 1 / 8, 1 / 4, 1 / 2, 0.9])[:, None]


def _usable(x):
    return isinstance(x, (int, float, np.number)) and not isinstance(x, bool) and isfinite(x)


def _gain(pair):
    if pair is None:
        return None
    if not isinstance(pair, (tuple, list)) or len(pair) not in (2, 3):
        raise ValueError("a trial result must be (with, without) or (with, without, facts)")
    a, b = pair[:2]
    if not (_usable(a) and _usable(b)) or min(a, b) < 0:
        return None
    return (b - a) / (a + b) if a + b else 0.0


def _payout(steps):
    """Log of the average bet's payout. Each step is how far the case went the bettor's way."""
    logs = np.log1p(STAKES * np.asarray(steps, float)).sum(axis=1)
    return float(np.logaddexp.reduce(logs) - np.log(len(STAKES)))


def _novel(before):
    """None: nobody looked, so neither recall nor discovery can be claimed."""
    return before < KNOWN if _usable(before) and 0 <= before <= 1 else None


def _limits(rows):
    """Each band of each condition: does it still work there? True, False or None (cannot tell)."""
    names = sorted({k for row in rows for k in row[1]})
    found = {}
    for name in names:
        known = sorted(((r[1][name], r[0]) for r in rows if _usable(r[1].get(name))), key=lambda r: r[0])
        if not known:
            continue
        found[name] = bands = []
        for band in np.array_split(np.array(known, float), BANDS):
            if not len(band):
                continue
            low, high = band[:, 1].mean(), band[:, 1].mean()
            if len(band) > 2:
                # 95% over all bands of all conditions together.
                reach = student.ppf(1 - 0.025 / (BANDS * len(names)), len(band) - 1)
                spread = reach * band[:, 1].std(ddof=1) / len(band) ** 0.5
                low, high = low - spread, high + spread
                works = True if low > 0 else False if high < WORTH else None
            else:
                works = None
            bands.append(dict(low=float(band[0, 0]), high=float(band[-1, 0]), cases=len(band), works=works))
    return found


def decide(claim, trial, *, seed=0):
    """Verdict on one claim. Use a new `seed` for every recheck, or the cases are not fresh."""
    text = pack(claim)
    gains, pairs, used = [], [], 0

    def run(n):
        nonlocal used
        # The batch's place in the sequence is part of its seed, so no case is used twice.
        key = int.from_bytes(sha256(f"{seed}/{used}/{text}".encode()).digest()[:6], "big")
        got = list(trial(claim, n, key))
        if len(got) > n:
            raise ValueError("the trial returned more cases than were asked for")
        got += [None] * (n - len(got))
        used += n
        fresh = [_gain(p) for p in got]
        gains.extend(fresh)
        pairs.extend((g, p) for g, p in zip(fresh, got) if g is not None)
        return fresh, got

    state, why = "unknown", "not enough proof within the case limit"
    while used < MAX_CASES:
        run(min(BATCH, MAX_CASES - used))
        proof = _payout([-1.0 if g is None else g for g in gains])
        against = _payout([WORTH - (1.0 if g is None else g) for g in gains])
        if proof >= -np.log(FALSE_BELIEF):
            state, why = "accepted", "it held up on fresh cases"
            break
        if against >= -np.log(FALSE_REJECT):
            state, why = "rejected", "it does not give a gain worth having"
            break

    limits = dict(cases=used, missing=gains.count(None), error_rate=FALSE_BELIEF, log_e_value=proof,
                  log_e_value_against=against, smallest_gain=WORTH)
    if state == "accepted":
        fresh, got = run(MAPPING)
        rows = []
        for gain, pair in zip(fresh, got):
            if gain is not None:
                # Severity is the average of both arms: using one arm alone would show a gain where there is none.
                facts = pair[2] if len(pair) == 3 and isinstance(pair[2], dict) else {}
                rows.append((gain, {**facts, "severity": (pair[0] + pair[1]) / 2}))
        limits.update(cases=used, missing=gains.count(None), where=_limits(rows),
                      gain=float(np.mean([r[0] for r in rows])) if rows else None)
        # Better in most cases but worse in total is not a belief to act on.
        if sum(p[1] - p[0] for _, p in pairs) <= 0:
            state, why = "unknown", "it helps in relative terms but total loss is not lower"
    limits["why"] = why
    accepted = state == "accepted"
    # Recheck once as many new cases have passed as the proof rests on: from then on it is the minority of experience.
    return Verdict(claim, state, _novel(claim.before), limits, used if accepted else None)
