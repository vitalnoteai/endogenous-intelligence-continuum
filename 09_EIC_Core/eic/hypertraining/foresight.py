"""Finds out by itself what foretells a measured quantity in a world that is noisy and changes.

The rules in `foundation/laws.py` hold for worlds where the same thing always follows: one wrong forecast ends a rule. A
measured world is not like that. Here EIC says each value before it is shown, with how far off it expects to be, and
decides from its own errors what to look at. A value that was not measured is filled in to look back on, but it is no evidence:
nothing is learned from it and no forecast is judged by it.

What it may look at is any window of the past of any quantity: how long ago it ends, how long it is, and whether its
level counts or how much it went up. It is not told of days, weeks or seasons. If the world has a rhythm, EIC has to find it.

Supplied by the engineer: these windows, adding them up with weights (least squares), and the five ways to change a set of
windows (`WAYS`). Found by EIC: which windows, and which of the five ways pays off, from what each has brought so far.
Compared with sets drawn by lot, with as many attempts.
"""
from collections import namedtuple
import random

import numpy as np

Window = namedtuple("Window", "what ends long kind")          # the quantity, steps before the last one known, steps in it, "level" or "rise"
FARTHEST, LONGEST, MOST = 400, 200, 12
SMALL = 1e-3                       # how much weight is held back, for each value learned from
ENOUGH = 5e-4                      # a gain that counts, as a share of the error of "it stays as it is"
WAYS = ("new", "move", "stretch", "listen", "drop")


class World:
    """Measured quantities, one column each, one row for each step of time. Column `aim` is what has to be foretold."""

    def __init__(self, table, aim, ahead):
        x = np.array(table, float)
        self.known = ~np.isnan(x[:, aim])
        for c in x.T:                                          # a gap is filled with the last value that was known then
            seen = np.where(np.isnan(c), 0, np.arange(len(c)))
            c[:] = c[np.maximum.accumulate(seen)]
        x = np.nan_to_num(x)
        self.aim, self.ahead, self.raw = aim, ahead, x[:, aim]
        self.sums = np.vstack([np.zeros(x.shape[1]), np.cumsum(x, 0)])
        self.quantities = x.shape[1]
        self.start = FARTHEST + 2 * LONGEST + ahead            # the first step for which every window lies in the record

    def seen(self, window, steps):
        """The value of a window for forecasts of these steps. It ends at least `ahead` steps before each of them."""
        end = steps - self.ahead - window.ends + 1
        s = self.sums[:, window.what]
        level = (s[end] - s[end - window.long]) / window.long
        return level if window.kind == "level" else level - (s[end - window.long] - s[end - 2 * window.long]) / window.long

    def table(self, windows, steps):
        return np.column_stack([np.ones(len(steps)), self.raw[steps - self.ahead], *(self.seen(w, steps) for w in windows)])


def fit(a, y, weigh=None):
    b = a if weigh is None else a * weigh[:, None]
    middle = a[:, 1:].std(0) + 1e-9
    hold = np.diag(np.concatenate([[1e-9], middle ** 2])) * SMALL * len(a)
    return np.linalg.solve(b.T @ a + hold, b.T @ y)


def tried(world, windows, until, parts=3):
    """Mean error on three later stretches, each foretold from what came before it, as a share of the error of "it stays as it is"."""
    steps = np.arange(world.start, until)
    steps = steps[world.known[steps]]
    a, y = world.table(windows, steps), world.raw[steps]
    cuts = np.linspace(len(steps) // 2, len(steps), parts + 1).astype(int)
    shares, left, all_left = [], np.zeros(len(steps)), np.zeros(until)
    for lo, hi in zip(cuts, cuts[1:]):
        w = fit(a[:lo], y[:lo])
        left[lo:hi] = y[lo:hi] - a[lo:hi] @ w
        shares.append(np.mean(left[lo:hi] ** 2) / np.mean((y[lo:hi] - a[lo:hi, 1]) ** 2))
    all_left[steps[cuts[0]:]] = left[cuts[0]:]                 # in the order of time, nothing where nothing was measured
    return float(np.mean(shares)), all_left[steps[cuts[0]]:]


def echo(left, rng, ahead):
    """How long ago the errors that remain were like the ones now: a delay drawn from the strongest."""
    x = left - left.mean()
    n = 2 ** int(np.ceil(np.log2(2 * len(x))))
    f = np.fft.rfft(x, n)
    alike = np.abs(np.fft.irfft(f * np.conj(f), n)[ahead:ahead + FARTHEST])
    best = np.argsort(-alike)[:8]
    return int(rng.choice(list(best)))


def drawn(world, rng):
    return Window(rng.randrange(world.quantities), min(FARTHEST - 1, int(np.exp(rng.uniform(0, np.log(FARTHEST)))) - 1), max(1, int(np.exp(rng.uniform(0, np.log(LONGEST))))), rng.choice(("level", "level", "rise")))


def changed(world, windows, way, left, rng):
    new, i = list(windows), rng.randrange(len(windows)) if windows else None
    if way == "new" or i is None:
        new.append(drawn(world, rng))
    elif way == "listen":
        new.append(Window(world.aim, echo(left, rng, world.ahead), rng.choice((1, 1, 2, 3)), "level"))
    elif way == "drop":
        new.pop(i)
    elif way == "move":
        new[i] = new[i]._replace(ends=max(0, min(FARTHEST - 1, new[i].ends + rng.choice((-3, -2, -1, 1, 2, 3)))))
    else:
        new[i] = new[i]._replace(long=max(1, min(LONGEST, round(new[i].long * rng.choice((.5, .75, 1.5, 2))))))
    return list(dict.fromkeys(new))[-MOST:]


def search(world, until, attempts=400, way="built", seed=0):
    """Returns the best windows, their score on the past before `until`, and every attempt. Nothing at or after `until` is looked at."""
    rng, best = random.Random(seed), []
    top, left = tried(world, best, until)
    gain, ledger = {w: [1.0, 1.0] for w in WAYS}, [dict(attempt=0, how="start", score=round(top, 5), windows=[])]
    for n in range(1, attempts):
        if way == "by lot":
            how, new = "by lot", list({drawn(world, rng) for _ in range(rng.randint(1, MOST))})
        else:
            how = max(WAYS, key=lambda w: rng.betavariate(gain[w][0], gain[w][1]))
            new = changed(world, best, how, left, rng)
        score, rest = tried(world, new, until)
        better = score < top - ENOUGH * (len(new) - len(best) if len(new) > len(best) else 0) if way == "built" else score < top
        if way == "built":
            gain[how][0 if better else 1] += 1
        ledger.append(dict(attempt=n, how=how, score=round(score, 5), kept=bool(better), windows=[list(w) for w in new]))
        if better:
            top, best, left = score, new, rest
    return best, top, ledger


def follow(world, windows, first, last, every=168, memory=24 * 365, keep_learning=True):
    """Foretells every step from `first` to `last` before it is shown. Learns again from everything shown so far after each
    `every` steps, the older the less. Returns the forecasts and the expected size of the error of each."""
    said, width = np.zeros(last - first), np.zeros(last - first)
    a, y = world.table(windows, np.arange(world.start, last)), world.raw[world.start:last]
    w = None
    for lo in range(first, last, every):
        k = lo - world.start - world.ahead + 1                 # what is known when the first of these steps has to be foretold
        if w is None or keep_learning:
            m = np.flatnonzero(world.known[world.start:world.start + k])
            weigh = .5 ** ((k - 1 - m) / memory)
            w = fit(a[m], y[m], weigh)
            off = np.sqrt(np.average((y[m] - a[m] @ w) ** 2, weights=weigh))
        hi = min(last, lo + every)
        said[lo - first:hi - first], width[lo - first:hi - first] = a[lo - world.start:hi - world.start] @ w, off
    return said, width


def together(world, sets, first, last, memory=24 * 28, sharp=2.0, **k):
    """Keeps rival explanations side by side, "it stays as it is" among them, and leans to those that foretold best of late.
    How well each did is only known `ahead` steps later. Returns the forecasts, the expected error of each, and the mean weights."""
    rivals = [follow(world, s, first, last, **k)[0] for s in sets] + [world.raw[np.arange(first, last) - world.ahead]]
    said, real, known = np.array(rivals), world.raw[first:last], world.known[first:last]
    fade, wrong, seen = .5 ** (1 / memory), np.full(len(said), 0.0), 0.0
    out, width, lean, off = np.zeros(last - first), np.zeros(last - first), np.zeros(len(said)), 0.0
    for i in range(last - first):
        j = i - world.ahead                                    # the newest forecast whose result is known by now
        if j >= 0 and known[j]:
            wrong, seen, off = fade * wrong + (said[:, j] - real[j]) ** 2, fade * seen + 1, fade * off + (out[j] - real[j]) ** 2
        share = wrong / max(seen, 1e-9)
        w = np.ones(len(said)) if seen < 24 else (share.min() / np.maximum(share, 1e-12)) ** (sharp * 2)
        w /= w.sum()
        out[i], width[i] = w @ said[:, i], np.sqrt(off / seen) if seen >= 24 else np.inf
        lean += w / (last - first)
    return out, width, lean


def usual(world, ahead):
    """What an engineer who knows of days and weeks would look at: every hour of the last day, and this hour on each day of the last week."""
    back = [d * 24 - ahead for d in range(1, 8) if d * 24 >= ahead]
    return [Window(world.aim, k, 1, "level") for k in sorted({*range(1, 24), *(b for b in back if b > 0)})]


def study(table, aim, ahead, half=None, seeds=(1, 2, 3), attempts=400):
    """Looks for windows in the first half of a record, then foretells the second half once. Every way keeps its rivals side by side
    in the same manner: the sets of its three searches, or the engineer's one set, always with "it stays as it is" among them.
    Returns the squared error of each way for each step, and what was found."""
    world = World(table, aim, ahead)
    n = len(world.raw)
    half = half or n // 2
    found = {way: [search(world, half, attempts, way, s) for s in seeds] for way in ("built", "by lot")}
    sets = {way: [f[0] for f in some] for way, some in found.items()} | {"by hand": [usual(world, ahead)]}
    steps, real, known = np.arange(half, n), world.raw[half:], world.known[half:]
    told = {way: together(world, s, half, n) for way, s in sets.items()}
    said = {way: t[0] for way, t in told.items()} | {"as it is": world.raw[steps - ahead], "a day ago": world.raw[steps - 24]}
    off = {k: np.where(known, (real - s) ** 2, 0) for k, s in said.items()}
    inside = np.mean((np.abs(real - told["built"][0]) <= 1.96 * told["built"][1])[known])
    return off, dict(ahead=ahead, practice=half, test=int(known.sum()), windows=[[list(w) for w in s] for s in sets["built"]], on_practice={k: [round(f[1], 4) for f in some] for k, some in found.items()},
                     lean=[round(float(x), 3) for x in told["built"][2]], share_of_error={k: round(float(v.mean() / off["as it is"].mean()), 4) for k, v in off.items()}, within_its_95_percent=round(float(inside), 4))


def better(a, b, block=168, draws=2000, seed=0):
    """By what share a's error is below b's, with the 95% range when whole weeks are drawn anew."""
    rng, n = np.random.default_rng(seed), len(a) // block
    a, b = a[:n * block].reshape(n, block).sum(1), b[:n * block].reshape(n, block).sum(1)
    pick = rng.integers(0, n, (draws, n))
    drawn = np.sort(1 - a[pick].sum(1) / b[pick].sum(1))
    return dict(less_error=round(float(1 - a.sum() / b.sum()), 4), low=round(float(drawn[int(.025 * draws)]), 4), high=round(float(drawn[int(.975 * draws) - 1]), 4), weeks=n)
