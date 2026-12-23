"""How far to trust a method, learned from what later proved right or wrong.

The chance that a method is right rises with how much shorter it is than the evidence it explains,
and with how surprising the unseen answers were that it got right. How strongly each of these should
count is not assumed: every reported outcome refits the weights, starting from cautious guesses.
"""
from collections import Counter
from math import exp, log, log2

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
    """Logistic regression by Newton steps, pulled toward the starting guesses."""
    w = list(start)
    n = len(w)
    for _ in range(12):
        grad = [HOLD * (s - v) * 4 for s, v in zip(start, w)]
        hess = [[HOLD * 4 * (i == j) for j in range(n)] for i in range(n)]
        for x, right in rows:
            p = chance(w, x)
            for i in range(n):
                grad[i] += (right - p) * x[i]
                for j in range(n):
                    hess[i][j] += p * (1 - p) * x[i] * x[j]
        step = _solve(hess, grad)
        w = [v + s for v, s in zip(w, step)]
        if max(map(abs, step)) < 1e-6:
            break
    # More compression or a harder test may never count against a method.
    return [w[0], max(0.0, w[1]), max(0.0, w[2]), min(0.0, w[3]), min(0.0, w[4])]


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
