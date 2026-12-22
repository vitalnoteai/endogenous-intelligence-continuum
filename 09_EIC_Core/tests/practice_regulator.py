"""A practice task for the Regulator, its fit, and the stage 6 comparison with random timing.

One of several causes is draining a reserve. Each tick the controller tests or commits to a
repair. Its odds assume normal noise, but in some cases the noise rises without notice, so its
odds become too sure of themselves and only its prediction errors show it. A wrong repair does
harm and wastes time. An empty reserve does harm every tick. The Regulator is told only what a
controller would know. Every case draws its own constants.

    python3 tests/practice_regulator.py          measure the shipped law on the fresh seeds
    python3 tests/practice_regulator.py fit      fit it again first, about ten minutes
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.contracts import Settings
from eic.regulator import GAINS, Regulator

LEAD, ODDS = 4, 5.0                    # ODDS: what the plain controller wants before it commits
SINGLE, LONG = 60, 240                 # ticks: a case with one fault, and a run of faults one after another
FIT_SEEDS, FRESH_SEEDS = range(10_000, 10_400), range(700_000, 700_600)


def slope(points):
    t, v = np.array(points).T
    t = t - t.mean()
    return float(t @ v / (t @ t))


def case(seed, tune, ticks=SINGLE):
    """Play one case. `tune(busy, state) -> Settings` is asked every tick, told whether a decision is due.
    Returns harm plus cost, and every setting that was used to decide something."""
    r = np.random.default_rng([seed, 1])
    draws = np.random.default_rng([seed, 2])
    loud = np.ones(ticks)                          # spells of extra noise, about half the time in a long run
    at = int(r.integers(0, 12)) if r.random() < 0.5 else int(r.integers(12, 60))
    while at < ticks:
        length = int(r.integers(8, 25))
        loud[at:at + length] = r.uniform(2, 3.5)
        at += length + int(r.integers(8, 40))
    noise, gaps, blur = draws.normal(size=(ticks, 6)), draws.random(ticks), draws.normal(size=ticks)
    signal, wrong = r.uniform(0.5, 0.9), r.uniform(5, 20)

    def fault():
        n = int(r.integers(3, 7))
        return n, int(r.integers(n)), np.exp(r.uniform(np.log(0.01), np.log(0.12))), int(r.integers(5, 30))

    n, cause, drain, pause = fault()
    log_odds, reserve, harm, cost = np.zeros(n), 1.0, 0.0, 0.0
    estimates, errors, repairing, resume, used = [], [], None, None, []
    for tick in range(ticks):
        if repairing and repairing[0] == tick:
            if repairing[1] == cause:
                if ticks == SINGLE:
                    break
                n, cause, drain, pause = fault()
                resume, log_odds = tick + pause, np.zeros(n)
            else:
                harm += wrong
                log_odds[repairing[1]] -= 4
            repairing = None
        if resume == tick:
            resume = None
        reserve = min(1.0, reserve + 0.05) if resume else max(0.0, reserve - drain)
        harm += reserve <= 0
        odds = np.exp(log_odds - log_odds.max())
        odds /= odds.sum()
        estimates.append((tick, None if gaps[tick] < 0.1 else reserve + 0.03 * blur[tick]))
        known = [(t, v) for t, v in estimates[-8:] if v is not None]
        busy = bool(repairing or resume)
        settings = tune(busy, dict(ticks=tick, cost=cost, ticks_left=ticks - tick, lead=LEAD + 1,
                                   reserve=estimates[-1][1], reserve_trend=slope(known) if len(known) > 2 else None,
                                   doubt=0.0 if resume else float(1 - odds.max()), errors=errors[-12:]))
        if busy:
            continue
        used.append(settings)
        top = int(odds.argmax())
        if odds[top] >= (1 - odds[top]) * ODDS * settings.caution / settings.pace:
            repairing = (tick + LEAD, top)
            continue
        spread = 1 / np.sqrt(settings.effort)
        seen = signal * (np.arange(n) == cause) + spread * loud[tick] * noise[tick, :n]
        width = np.sqrt(spread ** 2 + signal ** 2 * odds * (1 - odds))
        errors.append(float(np.sqrt(np.mean(((seen - signal * odds) / width) ** 2))))
        log_odds += signal * seen / spread ** 2
        cost += 0.2 * settings.effort
    return harm + cost, used


def regulated(seed, gains=GAINS, ticks=SINGLE):
    regulator = Regulator({}, gains)
    return case(seed, lambda busy, state: regulator.adjust(state), ticks)


def replay(seed, trace, ticks=SINGLE):
    """The given settings, handed out one at a time as they are used, whatever the case is doing."""
    given = [0]

    def tune(busy, state):
        given[0] += not busy
        return trace[(given[0] - 1) % len(trace)]
    return case(seed, tune, ticks)[0]


# What the fit may move: (row, name, lowest, highest). Signs follow meaning, except that what stress
# should do to effort is left open.
FREE = (("effort", "stress", -8, 4), ("effort", "doubt", 0, 4), ("caution", "stress", 0, 4), ("caution", "urgency", -4, 0),
        ("pace", "stress", -4, 0), ("pace", "urgency", 0, 4),
        ("rate", "rise", .1, .95), ("rate", "decay", .05, .95), ("rate", "memory", 0, .95))

START = (-3, 2, 2, -1, -1, 1, .8, .5, .3)      # a rough hand-made law that worked on seeds 200,000 to 200,200


def fit(seeds=FIT_SEEDS, rounds=9, size=16, keep=4):
    """Cross-entropy search on the same long practice cases for every candidate."""
    seeds = list(seeds)
    low, high = np.array([f[2:] for f in FREE], float).T
    r = np.random.default_rng(0)

    def gains(x):
        out = {k: dict(v) for k, v in GAINS.items()}
        for (row, name, *_), value in zip(FREE, x):
            out[row][name] = round(float(value), 2)
        return out

    def loss(x):
        return np.mean([regulated(s, gains(x), LONG)[0] for s in seeds])
    middle, spread, elite = np.array(START), (high - low) / 4, []
    for _ in range(rounds):
        tried = np.clip(r.normal(middle, spread, (size, len(FREE))), low, high)
        elite = sorted(elite + [(loss(x), tuple(x)) for x in tried])[:keep]
        best = np.array([x for _, x in elite])
        middle, spread = best.mean(0), 0.6 * spread + 0.4 * best.std(0)
        print(round(elite[0][0], 3), gains(elite[0][1]), flush=True)
    return gains(elite[0][1])


def compare(seeds, gains=GAINS, ticks=SINGLE, shuffles=8):
    """Loss per case for the Regulator and for each control. Lower is better."""
    seeds = list(seeds)
    rows, traces = {}, {}
    rows["regulator"], used = zip(*(regulated(s, gains, ticks) for s in seeds))
    traces = dict(zip(seeds, used))
    everything = [x for t in used for x in t]
    average = Settings(**{k: float(np.exp(np.mean([np.log(getattr(x, k)) for x in everything])))
                          for k in ("effort", "caution", "pace")})
    rows["never adjusted"] = [replay(s, [Settings()], ticks) for s in seeds]
    rows["its average, held"] = [replay(s, [average], ticks) for s in seeds]
    for name in ("shuffled in time", "shifted in time", "another case's"):
        rows[name] = []
    for i, s in enumerate(seeds):
        r, t = np.random.default_rng([s, 3]), traces[s]
        rows["shuffled in time"].append(np.mean([replay(s, [t[j] for j in r.permutation(len(t))], ticks) for _ in range(shuffles)]))
        rows["shifted in time"].append(np.mean([replay(s, t[k:] + t[:k], ticks) for k in r.integers(1, max(2, len(t)), shuffles)]))
        rows["another case's"].append(np.mean([replay(s, traces[seeds[(i + int(k)) % len(seeds)]], ticks)
                                               for k in r.integers(1, len(seeds), shuffles)]))
    return {k: np.array(v, float) for k, v in rows.items()}


def margin(rows, control, draws=10_000, seed=0):
    """Mean saving per case against a control, with its 95% bootstrap range."""
    gap = rows[control] - rows["regulator"]
    means = gap[np.random.default_rng(seed).integers(0, len(gap), (draws, len(gap)))].mean(1)
    return gap.mean(), *np.quantile(means, [0.025, 0.975])


if __name__ == "__main__":
    gains = fit() if "fit" in sys.argv else GAINS
    for ticks, seeds in ((SINGLE, FRESH_SEEDS), (LONG, FRESH_SEEDS)):
        rows = compare(seeds, gains, ticks)
        print(ticks, "ticks,", len(seeds), "fresh cases, regulator", round(rows["regulator"].mean(), 2), flush=True)
        for name in list(rows)[1:]:
            print(f"  {name:20s} {rows[name].mean():6.2f}  saving %.2f (%.2f to %.2f)" % margin(rows, name))
