"""How far to trust a method, learned from what later proved right or wrong.

The chance that a method is right rises with how much shorter it is than the evidence it explains,
and with how surprising the unseen answers were that it got right. How strongly each of these should
count is not assumed: every reported outcome refits the weights, starting from cautious guesses.

A method is only known to work for requests like those it was tested on. `scope` says what its examples
covered and `beyond` how a request departs from that. `unlike` does the same for the answer: a 34th day of
a month, or a fee below nought, shows that the method has been carried to where it no longer holds. How often
methods that hold also reach that far is a record of its own: success with ordinary requests, however long,
says nothing about it.
"""
from collections import Counter
from decimal import Decimal
from math import exp, log, log1p, log2

START = (-0.6, 0.45, 0.75, -0.8, -0.5,      # base, margin, surprise, learned anew each time, second route disagreed
         0.8, 0.7, 0.5)                     # how often a method that holds also reaches a request somewhat unlike its examples, one far beyond them, and one that states what none of them did
LEVELS = (0.5, 0.75, 1.0)                   # and how these three are marked
HOLD = 1.0                                  # how firmly the first five guesses are held (precision of the prior)
REACHED = 3.0                               # and the others, as the number of findings each is worth
FEW = 5                                     # methods that must have been judged before the guesses give way at all
WORDS = 3                                   # so many different words, or fewer, cannot show what a method makes of another one
CHANCE = 0.01                               # a number is far out if one like it would come up less often than this among numbers like those seen


def surprise(answer, seen):
    """Bits of luck needed to give this answer without knowing the rule."""
    counts = Counter(seen)
    return min(8.0, -log2((counts[answer] + 0.5) / (len(seen) + 0.5 * len(counts) + 1)))


def facts(bits, evidence, surprised, anew=False, disagreed=False, strange=0.0):
    """What is known about a method, and about the request it is used on, before anyone reports on the answer."""
    return (1.0, min(4.0, max(-2.0, (evidence - bits) / 30)), min(4.0, surprised / 5), float(anew), float(disagreed), float(strange))


def scope(rows, uses=(), answers=()):
    """What the examples of one kind cover: for every quantity, how often each value occurred, each length if it is a list, and its numbers.

    uses: the quantities that the method rests on; answers: the known answers, as [(kind, value)].
    """
    seen, uses = {}, set(uses)
    if any(name in uses and tag.endswith("as written") for name, _, _, tag in (rows or [()])[0]):
        uses |= {name for name, *_ in rows[0]}                  # it works on the text, and everything is in there
    for told in rows:
        for name, kind, value, tag in told:
            values, sizes, numbers = seen.setdefault(name, (Counter(), Counter(), []))
            values[value] += 1
            if isinstance(kind, tuple) and kind[0] == "list":
                sizes[len(value)] += 1
            numbers += _numbers(kind, value)
    given = {}
    for kind, value in answers:
        for place, number in parts(kind, value):
            given.setdefault(place, []).append(number)
    return {"examples": len(rows), "uses": uses, "seen": {n: (values, sizes, spread(numbers)) for n, (values, sizes, numbers) in seen.items()},
            "answers": {place: spread(numbers) for place, numbers in given.items()}}


def _numbers(kind, value):
    return (value,) if kind in ("int", "dec") else value if kind in (("list", "int"), ("list", "dec")) else ()


def parts(kind, value, place=()):
    """[(where, number)]: the numbers in a value. All items of a list stand in one place, and each part of a record in its own."""
    if kind in ("int", "dec"):
        return [(place, value)]
    if not isinstance(kind, tuple) or not isinstance(value, tuple):
        return []
    if kind[0] == "list":
        return [found for item in value for found in parts(kind[1], item, (*place, "each"))]
    return [found for i, (k, item) in enumerate(zip(kind[1:], value)) for found in parts(k, item, (*place, i))] if kind[0] == "tup" else []


def spread(numbers):
    """(lowest, highest, how many, the step between neighbours, whether they are spread by size and not evenly). None without numbers."""
    if not numbers:
        return None
    low, high, n = min(numbers), max(numbers), len(numbers)
    step = 1.0 if all(type(v) is int for v in numbers) else 10.0 ** min(0, min(Decimal(v).as_tuple().exponent for v in numbers))
    sized = False
    if low > 0 and high > low:                          # which of the two makes these very numbers likelier?
        sized = -sum(log(v) for v in numbers) / n - log(log(high / low) + step / float(high)) > -log(float(high - low) + step)
    return low, high, n, step, sized


def outside(span, numbers, many=1):
    """(The number furthest beyond what the examples held, 0.5 or 0.75), if numbers so far out hardly ever come up by chance. None if there is none.

    Among n numbers drawn alike, the next one is the largest with a chance of 1 in n + 1, and then it seldom is so by much. many: how many
    quantities are looked at beside this one, which gives chance as many more goes. A step beyond the last of them that is small against the
    whole range is no news, however many there were. 0.75 means that it lies further out than the whole range is wide.
    """
    low, high, n, step, sized = span
    if n < 8:
        return None

    def rare(v):
        """(How often one so far out would come up, how far out it is as a share of the whole range)."""
        if low <= v <= high:
            return 1.0, 0.0
        if (v > 0) - (v < 0) not in {(end > 0) - (end < 0) for end in (low, high)}:         # the first below 0, or the first 0 itself
            return 0.0, 0.0
        if sized:
            room, past = log(high / low) + step / float(high), log(v / high) if v > high else log(low / v)
        else:
            room, past = float(high - low) + step, float(v - high if v > high else low - v)
        return 1.0 if past < room / 20 else 2 * len(numbers) * many / (n + 1) * (room / (room + past)) ** (n - 1), past / room

    found = min(((*rare(v), v) for v in numbers), key=lambda t: (t[0], -t[1]), default=None)
    return (found[2], 0.75 if found[1] > 1 else 0.5) if found and found[0] < CHANCE else None


def unlike(scope, kind, value):
    """In what way an answer is unlike every known one: (0.5 or 0.75, in words). None if it is not."""
    found = {}
    for place, number in parts(kind, value):
        found.setdefault(place, []).append(number)
    vary = {place: span for place, span in scope["answers"].items() if span and span[0] != span[1]}
    for place, numbers in found.items():
        odd = outside(vary[place], numbers, len(vary)) if place in vary else None
        if odd is not None:
            low, high = vary[place][:2]
            return odd[1], f"the answer would {'be' if not place else 'have'} {odd[0]}{' in it' if place else ''}, and those of the examples go from {low} to {high}{' there' if place else ''}"
    return None


def beyond(scope, told):
    """How a request departs from every example: (0 or one of the levels, the departures in words).

    A value no example had is news only where the examples left little room for it: the same everywhere,
    a few that kept coming back, or numbers further out than chance would have it. 1 means the request states something
    the examples never did, so nothing at all is known about the difference it makes.
    """
    n, worst, said = scope["examples"], 0.0, []
    many = sum(1 for name, kind, value, tag in told if (scope["seen"].get(name) or (0, 0, None))[2] and not tag.endswith("as written")) or 1
    for name, kind, value, tag in told:
        values, sizes, span = scope["seen"].get(name, ((), (), None))
        if tag.endswith("as written") or not values or value in values:
            continue
        odd = outside(span, _numbers(kind, value), many) if span and n >= 8 else None
        what, only = f" for “{tag}”" if tag else "", next(iter(values)) if len(values) == 1 else None
        rare = n >= 8 and sum(c == 1 for c in values.values()) < 0.1 * n        # another new value was unlikely (Good and Turing)
        if tag.endswith("forms"):
            level = 1.0 * bool(set(value) - {f for v in values for f in v})
            words = "part of it is worded like nothing in the examples"
        elif sizes and not min(sizes) <= len(value) <= max(sizes):
            level = 1.0 if max(sizes) == 0 else 0.5
            words = f"it holds {len(value)} item{'s' * (len(value) != 1)}{what}, and the examples hold " + (f"{min(sizes)} to {max(sizes)}" if len(sizes) > 1 else f"{max(sizes)}" if max(sizes) else "none")
        elif len(values) == 1 and tag.endswith("form"):
            level, words = 0.5, "it is worded like none of the examples"
        elif len(values) == 1 and only in ("", ()):
            level, words = 1.0 if any(c.isdigit() for c in str(value)) else 0.5, f"it also says {str(value)[:80]!r}"
        elif not sizes and (len(values) == 1 or rare and (kind == "str" or len(values) == 2)):
            level = 1.0 if kind == "str" and name in scope["uses"] and len(values) <= WORDS else 0.5
            words = f"it has {str(value)[:60]!r}{what}, and the examples have only {', '.join(repr(str(v)[:40]) for v in list(values)[:4])}"
        elif odd is not None:
            level, words = odd[1], f"it has {odd[0]}{what}, and the examples go from {span[0]} to {span[1]}"
        else:
            continue
        if level:
            worst = max(worst, level)
            said.append(words)
    return worst, said[:3]


def reach(weights, strange):
    """How often a method that is right about requests like its examples is also right about one this far from them."""
    return 1.0 if not strange else weights[5 + sum(level < strange for level in LEVELS)]


def chance(weights, x):
    z = sum(w * v for w, v in zip(weights[:5], x))
    return reach(weights, x[5] if len(x) > 5 else 0.0) / (1 + exp(-max(-30.0, min(30.0, z))))


def findings(trials):
    """What judged answers have to teach: [(facts, right, how much it counts)] from (method, facts, right).

    However often one method is judged, that is one finding about its evidence, and one more for each
    distance beyond its examples. Counting every answer would let a single method outvote all others.
    """
    group = lambda method, x: (method, x[5] if len(x) > 5 else 0.0)
    count = Counter(group(m, x) for m, x, _ in trials)
    mass = Counter()
    for m, x, right in trials:
        mass[tuple(x), right] += 1 / count[group(m, x)] if m is not None else 1.0
    return [(x, right, much) for (x, right), much in mass.items()]


def refit(rows, start=START):
    """What the outcomes so far say about evidence, and then about reach.

    rows: (facts, right) or (facts, right, how much it counts). Requests like the examples teach what the
    evidence is worth. The others are compared with what that would have promised: a method that was as
    good there as at home reaches all the way, and none is expected to do better.
    """
    rows = [((*x, *(0.0,) * (6 - len(x))), right, sum(much) if much else 1.0) for x, right, *much in rows]     # older records say less
    w, held = _evidence([(x[:5], right, much) for x, right, much in rows if not x[5]], start[:5]), []
    for first, level in zip(start[5:], LEVELS):
        there = [(chance(w, x[:5]), right, much) for x, right, much in rows if x[5] == level]
        held.append(min(1.0, (REACHED * first + sum(right * much for _, right, much in there)) / (REACHED + sum(p * much for p, _, much in there))))
    near, far, new = held
    new = min(near, new)
    return [*w, near, min(near, max(far, new)), new]            # what lies further off is never safer


def _evidence(rows, start):
    """Logistic regression by Newton steps, pulled toward the starting guesses. A step that would fit worse is shortened.

    More compression or a harder test may never count against a method. Learning anew or a second route
    that disagreed may never count for it. Those limits hold during the fit, so that the other weights
    take up what a limited one may not express.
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
    for x, right, much in rows:
        z = sum(a * b for a, b in zip(w, x))
        total += much * (max(0.0, z) - z * right + log1p(exp(-abs(z))))
    return total


def _slope(rows, start, w):
    """The direction in which each weight would improve the fit."""
    out = [HOLD * 4 * (s - v) for s, v in zip(start, w)]
    for x, right, much in rows:
        p = chance(w, x)
        for i, v in enumerate(x):
            out[i] += much * (right - p) * v
    return out


def _fit(rows, start, w, pinned):
    free = [i for i in range(len(w)) if i not in pinned]
    now = _loss(rows, start, w)
    for _ in range(60):
        slope = _slope(rows, start, w)
        hess = [[HOLD * 4 * (i == j) for j in free] for i in free]
        for x, _, much in rows:
            p = chance(w, x)
            for a, i in enumerate(free):
                for b, j in enumerate(free):
                    hess[a][b] += much * p * (1 - p) * x[i] * x[j]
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
    """[(answer, bits, chance)] from rival methods -> (best answer, share of belief, all answers). Shorter methods weigh more. None stands for no answer."""
    low, mass = min(b for _, b, _ in answers), {}
    for text, size, p in answers:
        mass[text] = mass.get(text, 0.0) + p * 2 ** (-(size - low) / 3)
    every = sorted((text for text in mass if text is not None), key=mass.get, reverse=True)
    return every[0], mass[every[0]] / sum(mass.values()), every


def score(rows, weights):
    """Average log loss, for reporting whether learning helped."""
    return -sum(log(max(1e-9, chance(weights, x) if right else 1 - chance(weights, x))) for x, right, *_ in rows) / max(1, len(rows))
