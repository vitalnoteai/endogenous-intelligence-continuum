"""Shared arithmetic of the Grounder (box 2, stage 1): how well does each expected course explain the signals?

A case is taken as rest, then one spell of trouble at a time. In a spell effort leaves rest first (`a`), what depends
on the reserve may leave from the same tick or later (`b`), and all are back at rest from `d`, if ever. When only
demand rises, effort and function rise together and nothing falls short. The ticks are unknown and shared by all
signals, so one signal's course is evidence about another's. All ways are summed, none is picked.

Every signal is put on a log-like scale of its own resting size, so a wait that grows a hundredfold and a rate that
loses a third can be weighed together. Its noise is estimated from itself and never compared between signals.
A path away from rest is a random walk: any shape is allowed and only its start, end and side matter.

Input faults: missing readings are skipped. A signal needs BASE readings before this module is called.
"""
from functools import lru_cache
from itertools import combinations
import math

import numpy as np
from scipy.special import gammaln, log_ndtr, logsumexp

from .problem_finder import BASE, level, noise

COURSES = ("works", "held", "follows", "spills", "drains", "loads", None)

# Design values, set on practice cases of two unlike systems. Probabilities unless stated.
SPELL = (0.6, 0.2, 0.2)          # a record holds a shortage, only more demand, or nothing
OURS = 0.1                       # a disturbance that starts with an act of ours was caused by that act
KEPT = 0.1                       # what depends on the reserve still shows nothing while others fall short
DIP = 0.5                        # what is regulated dips for some ticks when demand jumps, until effort has caught up
UNRELATED, DRIFTING = 0.01, 0.5  # a signal with no role leaves rest for good, or drifts slowly about it
ZERO = 0.9                       # a signal that rests at exactly nothing counts what comes of running short
COUPLED = 0.7                    # effort and what it holds or delivers share their small changes
STARTS, WALKS = (0.1, 1.0), (0.25, 4.0, 30.0)     # first step from rest (log units); later steps (noise variances a tick)
DRIFTS, DRIFT_SIZE = (0.01, 0.03, 0.1), 0.1
CEILING, SOFT = 1.0, 0.25        # effort has a ceiling: at 4.4 times rest it stands log(5.4 / 2) above it on this scale
AT_LEAST = 0.06                  # and it climbs by a tenth or more before anything fails
SURE_NOISE = 2.0                 # readings' worth of trust in the noise estimate
LEAST = 0.01                     # noise is not taken as less than 1%
TOP = 400                        # placings of a spell kept, best first
LIMIT = 150_000                  # role assignments weighed at most; the least likely courses are dropped first
WHOLE = 400                      # whole assignments handed on, likeliest first; what is left out is said by the total
SPELLS, SETTLED = 3, 8           # spells looked for in one record, and ticks after one before the next is sought


@lru_cache(maxsize=256)
def _placings(size):
    """(a, b, d) of a shortage, and (a, end of the demand, end of what lingers)."""
    short = {(a, a + b, min(a + b + c, size)) for a in range(BASE - 1, size) for b in (0, 1, 2, 3, 4, 6, 8, 12, 16, 24)
             for c in (1, 2, 3, 4, 6, 8, 12, 16, 20, 24, 32, size) if a + b < size}
    demand = {(a, min(a + c, size), min(a + c + g, size)) for a in range(BASE - 1, size)
              for c in (1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 20, 24, 32, size) for g in (0, 1, 2, 3, 5)}
    return tuple(np.array(sorted(s), int).reshape(-1, 3).T for s in (short, demand))


def _mix(*logs):
    return np.logaddexp.reduce(logs) - math.log(len(logs))


def _odds(p, yes, no):
    return np.logaddexp(math.log(p) + yes, math.log(1 - p) + no)


def spread(y):
    known = y[~np.isnan(y)]
    # The median ignores jumps, and is zero for a signal that mostly repeats itself: then the mean counts.
    return max(noise(known) or 0.0, 0.3 * float(np.sqrt(np.mean(np.diff(known) ** 2) / 2)), LEAST)


def _walks(y, s, rest, settings, starts):
    """Log evidence of every window [i, j) under random walks from rest: [setting, i, j]. `settings` is (first, later)."""
    size, first, later = len(y), *(np.array(v)[:, None] for v in zip(*settings))
    known, begun = ~np.isnan(y), np.arange(starts)
    count = SURE_NOISE + np.arange(size + 1) / 2
    steady = gammaln(count) - gammaln(SURE_NOISE) + SURE_NOISE * math.log(SURE_NOISE * s * s) \
        - np.arange(size + 1) / 2 * math.log(2 * math.pi)
    shape = len(settings), starts
    at, var = np.full(shape, rest), np.broadcast_to((first / s) ** 2 + 1 / BASE, shape).copy()
    miss, logs, seen, out = np.zeros(shape), np.zeros(shape), np.zeros(starts, int), np.zeros((*shape, size + 1))
    for t in range(size):
        n = min(t + 1, starts)                         # windows that have opened
        if known[t]:
            total = var[:, :n] + 1
            error, gain = y[t] - at[:, :n], var[:, :n] / total
            miss[:, :n] += error ** 2 / total
            logs[:, :n] += np.log(total)
            at[:, :n] += gain * error
            var[:, :n] -= gain * var[:, :n]
            seen[:n] += 1
        var[:, :n] += later
        out[:, :n, t + 1] = steady[seen[:n]] - count[seen[:n]] * np.log(SURE_NOISE * s * s + miss[:, :n] / 2) - logs[:, :n] / 2
    return out


def _still(n, total, square, s, rest, wide):
    """Log evidence that n readings with this sum and sum of squares share one level within `wide` of rest."""
    lean = 1 / ((wide / s) ** 2 + 1 / BASE)
    left = np.maximum(SURE_NOISE * s * s + (square + lean * rest ** 2 - (lean * rest + total) ** 2 / (lean + n)) / 2, 1e-12)
    count = SURE_NOISE + n / 2
    return gammaln(count) - gammaln(SURE_NOISE) + SURE_NOISE * math.log(SURE_NOISE * s * s) - count * np.log(left) \
        + np.log(lean / (lean + n)) / 2 - n / 2 * math.log(2 * math.pi)


def _count(k, n, p, q):
    return gammaln(k + p) + gammaln(n - k + q) - gammaln(n + p + q) - gammaln(p) - gammaln(q) + gammaln(p + q)


def _explain(x, acts):
    """Course -> log evidence of one signal under every placing: shortages, demands, nothing, and (if any) our own act."""
    size, (short, demand) = len(x), _placings(len(x))
    known = ~np.isnan(x)
    split = np.cumsum([short.shape[1], demand.shape[1], 1])
    pack = lambda in_short, in_demand, idle, ours: np.concatenate(
        [np.broadcast_to(in_short, short.shape[1]), np.broadcast_to(in_demand, split[1] - split[0]), [idle], [ours] if acts else []])
    (a, b, d), (e, f, g) = short, demand
    if not np.any(x[known][:BASE]):                    # rests at exactly nothing: what counts is when it does not
        hits, n = (np.concatenate([[0], np.cumsum(v)]) for v in (known & (np.nan_to_num(x) != 0), known))
        other = float(_count(hits[-1], n[-1], 0.1, 2)) + math.log(1 - ZERO)
        out = {q: pack(other, other, other, other) for q in COURSES}
        inside, reach = hits[d] - hits[b], n[d] - n[b]
        idle = float(_count(hits[-1], n[-1], 0.05, 5))      # almost never seen at rest
        out["spills"] = pack(_count(inside, reach, 1, 1) + _count(hits[-1] - inside, n[-1] - reach, 0.05, 5), idle, idle, other) \
            + math.log(ZERO)
        return out
    y = level(x)
    s, seen = spread(y), y[known]
    rest = float(np.mean(seen[:BASE]))
    n, total, square = (np.concatenate([[0], np.cumsum(np.where(known, v, 0))]) for v in (known * 1.0, y, y * y))
    n_in, t_in, s_in = (np.triu(c[None, :] - c[:, None]) for c in (n, total, square))
    outside = _still(n[-1] - n_in, total[-1] - t_in, square[-1] - s_in, s, rest, STARTS[0])
    flat = float(outside[0, 0])
    settings = [(first, later) for first in STARTS for later in WALKS]
    path = np.zeros((size + 1, size + 1))
    path[:size] = _mix(*_walks(y, s, rest, settings, size))
    held_level = _still(n_in, t_in, s_in, s, rest, STARTS[-1])
    shift = np.where(n_in > 0, t_in / np.maximum(n_in, 1), rest) - rest
    error = s * np.sqrt(1 / np.maximum(n_in, 1) + 1 / BASE)
    up, down = (math.log(2) + log_ndtr(sign * shift / error) for sign in (1, -1))
    bounded = up + log_ndtr((CEILING - shift) / np.hypot(error, SOFT)) + log_ndtr((AT_LEAST - shift) / -AT_LEAST * 2)
    away = outside + path

    def later(side):                                   # leaves rest with effort at the earliest, most likely after it
        return _mix(*(away[i, d] + side[i, d] for i in ((a + b) // 2, b, b)))
    kept = lambda course: _odds(KEPT, flat, course)
    dips = _mix(*(away[e, np.minimum(e + k, g)] for k in (2, 4, 7)))
    slow = np.convolve(seen, np.ones(BASE) / BASE, "valid")
    drifts = _mix(*_walks(y, s, rest, [(STARTS[-1], q) for q in DRIFTS], 1)[:, 0, size]) - (np.ptp(slow) / 2 / DRIFT_SIZE) ** 2 / 2
    unrelated = float(_odds(UNRELATED, logsumexp(away[a, d]) - math.log(len(a)), _odds(DRIFTING, drifts, flat)))
    ours = float(_mix(*(outside[k, size] + held_level[k, size] for k in acts))) if acts else flat
    out = dict(
        works=pack((away + bounded)[a, d], (away + bounded)[e, g], flat, ours),
        held=pack(kept(later(0 * up)), _odds(DIP, dips, flat), flat, ours),
        follows=pack(kept(later(down)), _mix(np.full(len(e), flat), (away + bounded)[e, f]), flat, ours),
        spills=pack(later(up), flat, flat, ours),
        drains=pack((away + down)[a, d], (away + down)[e, g], flat, ours),
        loads=pack((outside + held_level + bounded)[a, d], (outside + held_level + bounded)[e, f], flat, ours))
    out[None] = pack(unrelated, unrelated, flat, ours)
    return {q: v + math.log(1 - ZERO if q == "spills" else ZERO) for q, v in out.items()}


def _shared(y, z, until):
    """Log odds that two signals share their small changes, from readings before the spell."""
    known = np.flatnonzero(~np.isnan(y[:until]) & ~np.isnan(z[:until]))
    if len(known) <= BASE:
        return 0.0
    y, z = (np.clip(v, -2.5 * v.std(), 2.5 * v.std()) for v in (np.diff(y[known]), np.diff(z[known])))
    if not y.any() or not z.any():
        return 0.0
    r, n = float(y @ z / math.sqrt((y @ y) * (z @ z))), len(y) * 2 / 3        # neighbouring changes overlap
    rho = np.linspace(0.05, 0.95, 10)
    return float(_odds(COUPLED, logsumexp(n / 2 * np.log(1 - rho ** 2) - n * np.log(1 - rho * r)) - math.log(len(rho)), 0.0))


def _choose(best):
    """The courses still open to each signal, given the best evidence of each: [signal, option] -> lists of options."""
    keep = [list(range(best.shape[1])) for _ in best]
    behind = best.max(1, keepdims=True) - best
    for i, o in sorted(np.ndindex(best.shape), key=lambda at: -behind[at]):
        if math.prod(map(len, keep)) <= LIMIT:
            break
        if len(keep[i]) > 1:
            keep[i].remove(o)
    return keep


def weigh(series, acts, options, counts, pairs):
    """(probability of each option for each signal: [signal, option], the likeliest whole assignments: [(probability,
    option of each signal)]). The second says what the first cannot: that two signals share one doubt, or one role.

    `series`: one array per signal, by tick, nan where missing. `acts`: ticks at which an act of ours could first show.
    `options`: tuples of courses, one of them (None,). `counts[o][k]`: probability that k signals have option o.
    `pairs[p, q][i, j]`: log odds added if signal i has course p and signal j course q.
    """
    names, whole, keep, log = range(len(series)), series, None, 0.0
    for spell in range(SPELLS):
        size = len(series[0])
        short, demand = _placings(size)
        first = [math.log(SPELL[0] / max(short.shape[1], 1))] * short.shape[1] + [math.log(SPELL[1] / max(demand.shape[1], 1))] \
            * demand.shape[1] + [math.log(SPELL[2] * (1 - OURS * bool(acts)))] + [math.log(SPELL[2] * OURS)] * bool(acts)
        first = np.array(first)
        found = [_explain(x, acts) for x in series]
        logs = [np.array([_mix(*(v[q] for q in o)) for o in options]) for v in found]
        most = first + sum(v.max(0) for v in logs)
        top = np.argsort(-most)[:TOP]
        if keep is None:
            keep = _choose(np.array([v[:, top].max(1) for v in logs]))
        parts = [v[k][:, top] for v, k in zip(logs, keep)]
        parts = [np.exp(np.maximum(v - v.max(), -600)) for v in parts]
        sizes = [len(k) for k in keep]
        half = min(range(len(sizes) + 1), key=lambda i: abs(math.log(math.prod(sizes[:i]) / math.prod(sizes[i:]))))
        sides = []
        for side in (parts[:half], parts[half:]):
            table = np.ones((1, len(top)))
            for v in side:
                table = (table[:, None] * v[None]).reshape(-1, len(top))
            sides.append(table)
        total = (sides[0] * np.exp(first[top] - first[top].max())) @ sides[1].T
        log = log + np.log(np.maximum(total, 1e-300)).reshape(sizes)
        place = int(top[0])
        starts, ends = (size, size) if place >= short.shape[1] + demand.shape[1] else \
            np.concatenate([short, demand], axis=1)[[0, 2], place]
        if spell == 0:
            until = int(starts) + 2
        if size - ends < SETTLED:
            break
        # Look again after the spell, keeping the rest readings before it as the measure of normal.
        series = [np.concatenate([x[:BASE + 1], x[ends:]]) for x in series]
        acts = [k - (ends - BASE - 1) for k in acts if k > ends + 2]
        if any(np.sum(~np.isnan(x[:BASE + 1])) < 2 for x in series):
            break
    log = log + _together(whole, keep, options, counts, pairs, until)
    chance = np.exp(log - logsumexp(log))
    out = np.zeros((len(whole), len(options)))
    for i in names:
        out[i, keep[i]] = chance.sum(tuple(j for j in names if j != i))
    likely = np.argsort(-chance, axis=None, kind="stable")[:WHOLE]
    return out, [(float(chance.flat[n]), tuple(keep[i][k] for i, k in zip(names, np.unravel_index(n, chance.shape))))
                 for n in likely if chance.flat[n] > 0]


def _together(series, keep, options, counts, pairs, until):
    """What an assignment gains or loses as a whole: links between signals, and how many signals share a role."""
    where = np.indices([len(k) for k in keep])
    option = [np.array(k)[w] for k, w in zip(keep, where)]
    has = {q: [np.array([q in o for o in options])[v] for v in option] for q in COURSES}
    levels = [level(x) for x in series]
    log = np.zeros(where.shape[1:])
    efforts = np.maximum(sum(v * 1 for v in has["works"]), 1)
    leaning = [h | f for h, f in zip(has["held"], has["follows"])]
    for i, j in combinations(range(len(series)), 2):
        shared = _shared(levels[i], levels[j], until)
        log += shared * (leaning[i] * has["works"][j] * 1.0 + leaning[j] * has["works"][i]) / efforts
    for (p, q), table in pairs.items():
        others = np.maximum(sum(v * 1 for v in has[q]), 1)
        for i, j in np.argwhere(table):
            log += table[i, j] * (has[p][i] & has[q][j]) / others
    for o, chances in enumerate(counts):
        many = sum((v == o) * 1 for v in option)
        log += np.log(np.concatenate([chances, np.full(len(series), 1e-9)]))[many] + gammaln(many + 1)
    return log
