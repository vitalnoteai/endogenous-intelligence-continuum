"""What a field of a source means, found by comparing it with values EIC already has.

A heading does not say what a column holds, nor in which unit. If it holds the quantity asked for, then its values and the
known ones lie on one straight line, whatever the units. A related quantity gives a cloud around a line; the same one
gives points on it, as near as the printed digits allow. That difference is what is tested, so a field that merely goes
along with the wanted one is not taken for it.
"""
from dataclasses import dataclass
from itertools import combinations
from math import comb

from ..laws import LUCK

ENOUGH = 8                            # pairs, below which no line is looked for: two of them make it, so fewer say little


@dataclass(frozen=True)
class Line:
    slope: float
    offset: float
    on: int                           # pairs on the line
    of: int                           # pairs there were
    luck: float                       # how likely this many would lie so close if they only lay near it

    def __call__(self, x):
        return self.slope * x + self.offset

    def back(self):
        return Line(1 / self.slope, -self.offset / self.slope, self.on, self.of, self.luck)


def line(pairs, tried=1):
    """The line that turns x into y, or None. pairs: (x, y, rounding of x, rounding of y). tried: how many fields were looked at.

    Two sources often differ on a thing, so not every pair has to fit. That the numbers are simply the same is asked first
    and needs no more than that they are so too often for luck. Any other line was chosen to fit, so most pairs have to be on it.
    """
    pairs = sorted(set(pairs))
    if len(pairs) < ENOUGH or len({p[0] for p in pairs}) < 3 or len({p[1] for p in pairs}) < 3:
        return None
    same = _judged(pairs, 1.0, 0.0, 0, tried)
    best = None
    for p, q in combinations(pairs, 2):
        a = (q[1] - p[1]) / (q[0] - p[0]) if p[0] != q[0] else 0
        if a:
            on = _near(pairs, a, p[1] - a * p[0], 1)
            if best is None or len(on) > len(best[2]):
                best = a, p[1] - a * p[0], on
    other = None
    if best and 2 * len(best[2]) > len(pairs):
        a, c, on = best
        for _ in range(3):                                    # the slope came from two rounded points: settle it on all of them
            a2, c2 = _fitted(on)
            on2 = _near(pairs, a2, c2, 1)
            if len(on2) < len(on) or not a2:
                break
            a, c, on = a2, c2, on2
        other = _judged(pairs, *_plain(pairs, a, c, len(on)), 2, tried)
    return min((x for x in (same, other) if x), key=lambda x: x.luck, default=None)


def _judged(pairs, a, c, chosen, tried):
    """Points that only lie near a line are spread over it, so a fifth of those within five roundings lie within one.
    chosen: how many points the line was made to go through."""
    k, n = len(_near(pairs, a, c, 1)), len(_near(pairs, a, c, 5)) - chosen
    luck = sum(comb(n, i) * 0.2 ** i * 0.8 ** (n - i) for i in range(k - chosen, n + 1)) * tried
    return Line(a, c, k, len(pairs), luck) if k > max(chosen, 2) and luck <= LUCK else None


def _near(pairs, a, c, times):
    return [p for p in pairs if abs(a * p[0] + c - p[1]) <= times * (abs(a) * p[2] + p[3]) * (1 + 1e-9) + 1e-12 * abs(p[1])]


def _fitted(on):
    n = len(on)
    mx, my = sum(p[0] for p in on) / n, sum(p[1] for p in on) / n
    xx = sum((p[0] - mx) ** 2 for p in on)
    a = sum((p[0] - mx) * (p[1] - my) for p in on) / xx if xx else 0.0
    return a, my - a * mx


def _plain(pairs, a, c, on):
    """The same line with the shortest slope that keeps every point on it, and the offset in the middle of what the points say."""
    for digits in range(1, 12):
        x = float(f"{a:.{digits}g}")
        rest = sorted(p[1] - x * p[0] for p in _near(pairs, a, c, 1))
        y = float(f"{rest[len(rest) // 2]:.10g}")
        if x and len(_near(pairs, x, y, 1)) >= on:
            return x, y
    return a, c
