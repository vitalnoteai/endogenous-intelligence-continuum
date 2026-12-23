"""How far to trust a method, learned from what later proved right or wrong.

The chance that a method is right rises with how much shorter it is than the evidence it explains,
and with how surprising the unseen answers were that it got right. How strongly each of these should
count is not assumed: every reported outcome refits the weights, starting from cautious guesses.
"""
from collections import Counter
from math import exp, log, log1p, log2

START = (-0.6, 0.45, 0.75, -0.8, -0.5)      # base, margin, surprise, learned anew each time, second route disagreed
HOLD = 0.35                                 # how firmly the starting guesses are held (precision of the prior)


def surprise(answer, seen):
    """Bits of luck needed to give this answer without knowing the rule."""
    counts = Counter(seen)
    return min(8.0, -log2((counts[answer] + 0.5) / (len(seen) + 0.5 * len(counts) + 1)))


def facts(bits, evidence, surprised, anew=False, disagreed=False):
    """What is known about a method before anyone reports on it."""
    return (1.0, min(4.0, max(-2.0, (evidence - bits) / 30)), min(4.0, surprised / 5), float(anew), float(disagreed))


def chance(weights, x):
    z = sum(w * v for w, v in zip(weights, x))
    return 1 / (1 + exp(-max(-30.0, min(30.0, z))))


def refit(rows, start=START):
    """Logistic regression by Newton steps, pulled toward the starting guesses. A step that would fit worse is shortened.

    More compression or a harder test may never count against a method, and learning anew or a second
    route that disagreed may never count for it. Those limits hold during the fit, so that the other
    weights take up what a limited one may not express.
    """
    signs, w, pinned = (0, 1, 1, -1, -1), list(start), set()
    while True:
        w = _fit(rows, start, w, pinned)
        crossed = {i for i, v in enumerate(w) if v * signs[i] < 0}
        if crossed:
            pinned |= crossed
            w = [0.0 if i in crossed else v for i, v in enumerate(w)]
            continue
        # A weight held at its limit is let go when the data would now move it the permitted way.
        slope = _slope(rows, start, w)
        free = {i for i in pinned if slope[i] * signs[i] > 1e-6}
        if not free:
            return w
        pinned -= {max(free, key=lambda i: abs(slope[i]))}


def _loss(rows, start, w):
    total = 2 * HOLD * sum((a - b) ** 2 for a, b in zip(w, start))
    for x, right in rows:
        z = sum(a * b for a, b in zip(w, x))
        total += max(0.0, z) - z * right + log1p(exp(-abs(z)))
    return total


def _slope(rows, start, w):
    """The direction in which each weight would improve the fit."""
    out = [HOLD * 4 * (s - v) for s, v in zip(start, w)]
    for x, right in rows:
        p = chance(w, x)
        for i, v in enumerate(x):
            out[i] += (right - p) * v
    return out


def _fit(rows, start, w, pinned):
    free = [i for i in range(len(w)) if i not in pinned]
    now = _loss(rows, start, w)
    for _ in range(60):
        slope = _slope(rows, start, w)
        hess = [[HOLD * 4 * (i == j) for j in free] for i in free]
        for x, _ in rows:
            p = chance(w, x)
            for a, i in enumerate(free):
                for b, j in enumerate(free):
                    hess[a][b] += p * (1 - p) * x[i] * x[j]
        step, size = dict(zip(free, _solve(hess, [slope[i] for i in free]))), 1.0
        moved = lambda size: [v + size * step.get(i, 0.0) for i, v in enumerate(w)]
        while size > 1e-6 and _loss(rows, start, moved(size)) > now:
            size /= 2
        w = moved(size)
        now = _loss(rows, start, w)
        if max(map(abs, step.values())) * size < 1e-7:
            break
    return w


def _solve(a, b):
    n = len(b)
    m = [row[:] + [v] for row, v in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                k = m[r][i] / m[i][i]
                m[r] = [x - k * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def blend(answers):
    """[(answer, bits, chance)] from rival methods -> (best answer, share of belief, all answers). Shorter methods weigh more."""
    low, mass = min(b for _, b, _ in answers), {}
    for text, size, p in answers:
        mass[text] = mass.get(text, 0.0) + p * 2 ** (-(size - low) / 3)
    best = max(mass, key=mass.get)
    return best, mass[best] / sum(mass.values()), sorted(mass, key=mass.get, reverse=True)


def score(rows, weights):
    """Average log loss, for reporting whether learning helped."""
    return -sum(log(max(1e-9, chance(weights, x) if right else 1 - chance(weights, x))) for x, right in rows) / max(1, len(rows))
