"""How far the numbers in a rule could be moved before a known case spoke against it.

"High is anything above 140" may rest on readings of 130 and 144, and every limit between these explains them as
well. A rate of 1.1684 may rest on amounts so small that 1.1682 comes to the same cents. However a rule was found,
and however deep inside it a number stands, the known cases leave that number some play, like a loose joint. Here it
is measured on the finished rule: every number is moved down and up until a known case comes out differently. What a
request would get with a number elsewhere within its play is what the examples leave open about this request.

How far to believe the number itself is a matter of how simple it is. 1.19 within a play of a ten-thousandth is hardly
there by chance. A number that needs as many digits as the play is worth is no better than its neighbours.

Several numbers in one rule can make up for each other: a little more for each kilometre and a little less for getting in.
Moved one at a time, each of them seems to sit tight, though together they have a lot of room. So numbers that act on the same
cases are also looked at together. How much each case changes with each number, and how much its known answer allows, bounds
the room they have, and linear programming finds the least and the most a request could get within it.
"""
from collections import OrderedDict
from decimal import Context, Decimal
from math import log2
from time import monotonic

import numpy as np

from .language import attempt
from .scales import about
from .values import tidy

FINEST, WIDEST = 2.0 ** -20, 2.0 ** 20      # how far a number is moved at first and at most, as a share of it
OPEN = 0.05             # other answers that are together less likely than this are not worth a word
SLICES = 8              # the play of a number is looked at in so many places
STEPS = 200000
NUDGE = Decimal(2) ** -14       # how far a number is moved, as a share of it, to see what follows from it
MOST = 12               # numbers looked at together
HELD = OrderedDict()    # what was measured last: (rule, known cases) -> its play


def numbers(e, path=()):
    """[(where it stands, number)] for every number in a program, also in its tables and in the steps it has learned."""
    if not isinstance(e, tuple) or not e or e[0] in ("var", "like_these"):
        return []
    if e[0] == "const":
        return [((*path, 1), e[1])] if type(e[1]) in (int, Decimal) else []
    if e[0] == "table":
        return [((*path, 1, i, 1), b) for i, (_, b) in enumerate(e[1]) if type(b) in (int, Decimal)] + numbers(e[2], (*path, 2))
    return [found for i, part in enumerate(e) for found in numbers(part, (*path, i))]


def moved(e, path, number):
    """The same program with another number in one place."""
    return number if not path else (*e[:path[0]], moved(e[path[0]], path[1:], number), *e[path[0] + 1:])


def _reach(fits, x, way):
    """The furthest number in one direction that could stand in place of x."""
    size = abs(Decimal(x)) or Decimal(1)
    at = lambda share: tidy(Decimal(x) + way * size * Decimal(share))
    if fits(at(FINEST)):
        good, bad = FINEST, 4 * FINEST
        while bad <= WIDEST and fits(at(bad)):
            good, bad = bad, 4 * bad
        if bad > WIDEST:
            return at(good)
        for _ in range(12):
            middle = (good + bad) / 2
            good, bad = (middle, bad) if fits(at(middle)) else (good, middle)
        return at(good)
    if type(x) is not int or not fits(x + way):
        return x
    good, bad = 1, 2                            # only whole numbers will do, such as a place in a list or a number of times
    while bad <= 4096 and fits(x + way * bad):
        good, bad = bad, 2 * bad
    while bad - good > 1:
        middle = (good + bad) // 2
        good, bad = (middle, bad) if fits(x + way * middle) else (good, middle)
    return x + way * good


class Late(Exception):
    """There was no time to find out."""


class Play(dict):
    """{where: (lowest, the number, highest)}, and the groups of numbers that make up for each other."""
    groups = ()


def follows(expr, env, spots, library=None):
    """How much the result changes with each number, or None for a number it does not follow evenly. None if it has no number as its result."""
    ok, value = attempt(expr, env, library, STEPS)
    if not ok or type(value) not in (int, Decimal):
        return None
    out = []
    for path, x in spots:
        step = NUDGE * (abs(Decimal(x)) or 1)
        got = [attempt(moved(expr, path, Decimal(x) + k * step), env, library, STEPS) for k in (1, 2)]
        if not all(fine and type(v) in (int, Decimal) for fine, v in got):
            out.append(None)
            continue
        once, twice = (float(Decimal(v) - Decimal(value)) for _, v in got)
        out.append(once / float(step) if abs(twice - 2 * once) <= 0.01 * abs(once) + 1e-15 * abs(float(value)) else None)
    return value, out


class Group:
    """Numbers that act on the same cases, with the room that these leave them together."""

    def __init__(self, spots, slopes, low, high):
        """slopes: how much each case changes with each number; low, high: how much each may change."""
        self.spots, self.scale, self.unit = spots, np.maximum(np.abs(slopes).max(axis=0), 1e-300), max(1e-12, float((high - low).max()))
        self.table, self.low, self.high = slopes / self.scale, low / self.unit, high / self.unit
        self.most = [1000.0 * max(1.0, abs(float(x))) * c / self.unit for (_, x), c in zip(spots, self.scale)]
        price = 0.0
        for j, (_, x) in enumerate(spots):          # as many digits as each needs once those before it are settled
            a, b = self.reach([float(i == j) for i in range(len(spots))], settled=j)
            price += plain(x) - about(float(x) + a, float(x) + b)
        self.sure = 1 / (1 + 2 ** max(-60.0, min(60.0, price)))

    def reach(self, slopes, settled=0):
        """The least and the most by which something can change that changes so much with each of the numbers. The first few may be taken as settled."""
        from scipy.optimize import linprog
        want = np.array(slopes, float) / self.scale
        ends = []
        for sign in (1, -1):
            done = linprog(sign * want, A_ub=np.vstack([self.table, -self.table]), b_ub=np.concatenate([self.high, -self.low]),
                           bounds=[(0, 0) if j < settled else (-m, m) for j, m in enumerate(self.most)], method="highs")
            ends.append(sign * done.fun * self.unit if done.success else 0.0)
        return min(ends), max(ends)


def together(expr, cases, same, library, late):
    """The groups of two or more numbers that act on the same cases."""
    spots = numbers(expr)
    if not 2 <= len(spots) <= MOST:
        return ()
    rows, low, high, uneven = [], [], [], set()
    for i, case in enumerate(cases):
        if late():
            raise Late
        found = follows(expr, case, spots, library)
        if found is None:
            return ()
        value, slopes = found
        uneven |= {j for j, s in enumerate(slopes) if s is None}
        a, b = (_reach(lambda v: same(i, v), value, way) for way in (-1, 1))
        rows.append([s or 0.0 for s in slopes])
        low.append(float(Decimal(a) - Decimal(value)))
        high.append(float(Decimal(b) - Decimal(value)))
    slopes, groups = np.array(rows), []
    left = {j for j in range(len(spots)) if j not in uneven and slopes[:, j].any()}
    while left:
        group, new = set(), {left.pop()}
        while new:
            group |= new
            new = {k for k in left if (slopes[:, sorted(group)].any(axis=1) & (slopes[:, k] != 0)).any()}
            left -= new
        if len(group) > 1:
            own = sorted(group)
            groups.append(Group([spots[j] for j in own], slopes[:, own], np.array(low), np.array(high)))
    return tuple(groups)


def play(expr, cases, same, library=None, seconds=2.0):
    """{where: (lowest, the number, highest)} for every number the cases leave open. None if there was no time to measure it, or the rule does not explain the cases.

    same(i, value): is this the known answer to case i?
    """
    order, end, out = list(range(len(cases))), monotonic() + seconds, Play()

    def fits(program):
        for place, i in enumerate(order):
            if monotonic() > end:
                raise Late
            ok, value = attempt(program, cases[i], library, STEPS)
            if not ok or not same(i, value):
                order.insert(0, order.pop(place))           # what spoke against one number will soon speak against another
                return False
        return True

    try:
        if not fits(expr):
            return None
        for path, x in numbers(expr):
            low, high = (_reach(lambda v: fits(moved(expr, path, v)), x, way) for way in (-1, 1))
            if low != high:
                out[path] = low, x, high
        out.groups = together(expr, cases, same, library, lambda: monotonic() > end)
    except Late:
        return None
    return out


def remembered(expr, cases, answers, same, library=None, seconds=2.0):
    """The play of a rule's numbers, measured once for each state of the evidence."""
    key = repr((expr, cases, answers))
    if key not in HELD:
        HELD[key] = play(expr, cases, same, library, seconds)
    HELD.move_to_end(key)
    while len(HELD) > 40:
        HELD.popitem(last=False)
    return HELD[key]


def bounds(low, high):
    """The ends of a play in words, with as many digits as it takes to tell them apart."""
    for digits in range(3, 28):
        ends = [format(Context(prec=digits).create_decimal(x).normalize(), "f") for x in (low, high)]
        if ends[0] != ends[1]:
            break
    return ends


def plain(x):
    """What it takes to say a number."""
    return 5.0 + 3.33 * len(Decimal(x).normalize().as_tuple().digits) * (x != 0)


def belief(low, x, high):
    """How likely the number is the one that was meant, and not just any within its play."""
    return 1 / (1 + 2 ** (plain(x) - about(low, high)))


def leaves(expr, env, text, say, loose, library=None):
    """What else a request might get within the play of the rule's numbers.

    text: the rule's own answer; say(ok, value): an answer in words. Returns ({answer: how likely}, the number it turns on most, with its play),
    or None if the examples settle it. Where it turns on several numbers together, None stands for the number.
    """
    chances, most, on, joint = {text: 1.0}, 0.0, None, set()

    def count(here, by):
        """Take in what one number, or one group of them, leaves open."""
        nonlocal most, on
        kept = chances[text]
        chances[text] = kept * here.pop(text)
        for said, p in here.items():
            chances[said] = chances.get(said, 0.0) + kept * p
        if sum(here.values()) > most:
            most, on = sum(here.values()), by

    for group in getattr(loose, "groups", ()):
        found = follows(expr, env, group.spots, library)
        if found is None or None in found[1]:
            continue
        joint |= {path for path, _ in group.spots}
        if not any(found[1]):
            continue
        a, b = group.reach(found[1])
        at = lambda share: say(True, tidy(Decimal(found[0]) + Decimal(a + (b - a) * share)))
        if at(0.0) == at(1.0) == text:
            continue
        here = {text: group.sure}
        for k in range(SLICES):
            said = at((2 * k + 1) / (2 * SLICES))
            here[said] = here.get(said, 0.0) + (1 - group.sure) / SLICES
        count(here, None)
    for path, (low, x, high) in loose.items():
        if path in joint:
            continue
        at = lambda v: say(*attempt(moved(expr, path, v), env, library, STEPS))
        if at(low) == at(high) == text:
            continue
        sure, whole = belief(low, x, high), type(low) is int and type(high) is int and at(tidy((Decimal(low) + Decimal(high)) / 2)) is None
        here = {text: sure}
        for k in range(SLICES):
            v = Decimal(low) + (Decimal(high) - Decimal(low)) * (2 * k + 1) / (2 * SLICES)
            said = at(round(v) if whole else tidy(v))
            here[said] = here.get(said, 0.0) + (1 - sure) / SLICES
        count(here, (low, x, high))
    if chances[text] >= 1 - OPEN:
        return None
    return dict(sorted(chances.items(), key=lambda t: (t[0] is None, -t[1]))[:6]), on
