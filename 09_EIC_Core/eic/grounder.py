"""Box 2 of the flow map, the Grounder (stage 1): which BCSO role does each unlabeled signal play?

  anchor on what must not fail -> score every signal against every role -> does any role fit?
  no: None, listed in `unfit` for the Inventor -> is one role clearly ahead? no: propose a safe push,
  and subtract our own effect from what follows -> estimate hidden roles and mark the doubt.

What a role should look like is read from BCSO links by `behaviours`, never from a list of roles, so
changing a link changes what is expected and scrambled links leave nothing to expect. How well each
expected course explains the signals, all together, is worked out in courses.py. Signals are compared
only by shape and order in time: size and unit are divided out by each signal's own start.

Practice teaches one thing: how many signals of each role such a brief shows. Only cases of the same system
(the same moves and number of signals) count. It never teaches what a role looks like.

A signal that never moves could be anything. It gets role None unless its small changes, or the number
of signals each role is known to have, settle it. `sure` is the probability of the answer given, None included.

Input faults: signals that are missing, stale, constant or contradictory (see problem_finder.clean) get
role None with `sure` 0. Too few readings: every role is None.
"""
from collections import Counter
from dataclasses import dataclass
import math

import numpy as np

from . import courses, permissions
from .contracts import Grounding, Role
from .problem_finder import BASE, clean, level, noise

PERFORMANCE, LOSS, REGULATED, EFFORT = "BCSO:0025", "BCSO:0026", "BCSO:0027", "BCSO:0042"
POOL, CAPACITY, RESERVE, DEMAND = "BCSO:0047", "BCSO:0048", "BCSO:0050", "BCSO:0052"
SEEN = (PERFORMANCE, LOSS, REGULATED, EFFORT)          # quantities a system usually shows
HIDDEN = (RESERVE, POOL, CAPACITY, DEMAND)             # quantities it can show but usually hides

DEPLETES, DRAWS, REPLENISHES = "BCSOR:023", "BCSOR:016", "BCSOR:017"
REGULATED_BY, CONTROLLED_BY, HAS_TARGET = "BCSOR:009", "BCSOR:012", "BCSOR:008"
MODERATED_BY, CONSTRAINED_BY, CONTRIBUTES, HAS_VARIABLE = "BCSOR:027", "BCSOR:018", "BCSOR:025", "BCSOR:007"

# Design values, set on practice cases of two unlike systems.
AHEAD = 2.0            # odds over the runner-up that make a role clearly ahead, at normal caution
PRESSED = 3.0          # limit of one comparison between two signals, in log odds
MOVED = 6.0            # shift, in standard errors, that counts as moving; slow healthy drift stays below
SEEN_FALL, SEEN_RISE = 4.0, 2.0     # the same for a shift worth comparing with another signal's
DEEPER, WIDTH = 0.2, 0.1            # log ratio (about 1.2 to 1) by which function falls deeper than what is regulated
REWARD = 1.0           # limit on the other side of that comparison: falling deeper supports function but does not prove it
OUTGROWS, BLUR = 0.2, 0.05          # what is regulated, once it slips up, grows beyond effort by this on the log scale
MINOR = 0.3            # a move this small beside the largest is a side effect: the signal is mostly holding
SMALL = 0.12           # ... unless it is more than this share of normal, which is no side effect
LOOK_BACK = 10         # ticks between the two groundings compared to see if the system changed
SURE_BEFORE = 0.9      # how sure the earlier role must have been for a change to count
# Without practice: the chance that 0, 1, 2 or 3 signals show a role. Each further one is 0.3 times as likely.
SHOWN, PROTECTED = (0.12, 0.7, 0.15, 0.03), (0.05, 0.88, 0.05, 0.02)      # a brief likely shows what must not fail
RARELY, NO_ROLE = (0.98, 0.016, 0.003, 0.001), (0.3, 0.5, 0.15, 0.05)
# How each behaviour answers a move that relieves a strained system: -1 falls, 1 rises, 0 no change.
# What follows or is held rises only if it had fallen, so while both still hold no relief can part them.
RELIEF = dict(works=-1, follows=1, held=1, loads=0, spills=-1, drains=1)


def behaviours(ontology):
    """Class id -> the ways it should behave, each derived from links around it."""
    out = {}
    for k in ontology.links:
        out.setdefault((k.source, k.relation), set()).add(k.target)

    def ends(source, *relations):
        return set().union(*(out.get((source, r), ()) for r in relations))

    classes = SEEN + HIDDEN
    stores = {t for (_, r), found in out.items() if r in (DEPLETES, DRAWS, REPLENISHES) for t in found}
    limits, edge = set(), set(stores)
    while edge:                                        # what limits a store, and what limits that
        edge = set().union(*(ends(s, CONSTRAINED_BY) for s in edge)) - limits - stores
        limits |= edge
    short = {s for (s, r), found in out.items() if r == HAS_VARIABLE and found & (stores | limits)}
    works = {c for c in classes if ends(c, DEPLETES, DRAWS) and ends(c, CONSTRAINED_BY)}
    rules = dict(
        works=works,                                                                  # spends a store, has a ceiling
        held={c for c in classes if ends(c, REGULATED_BY, CONTROLLED_BY, HAS_TARGET)},
        follows={c for c in classes if ends(c, MODERATED_BY) & works},                # lasts only while effort lasts
        spills={c for c in classes if any(c in ends(d, CONTRIBUTES) for d in short)}, # comes from running short
        drains={c for c in classes if c in stores | limits},
        loads={c for c in classes if c not in works and any(c in ends(s, MODERATED_BY) for s in stores)})
    return {c: tuple(sorted(w for w, members in rules.items() if c in members)) for c in classes}


@dataclass
class Trace:
    """One signal relative to its own start."""
    x: np.ndarray            # change from normal as a share of normal, by tick; nan where missing
    smooth: np.ndarray
    s: float                 # reading noise on the same scale
    peak: float              # largest smoothed change, signed
    moved: bool
    from_zero: bool


def _smooth(x):
    padded = np.pad(x, 1, constant_values=np.nan)
    near = np.stack([padded[:-2], padded[1:-1], padded[2:]])
    count = np.sum(~np.isnan(near), axis=0)
    total = np.nansum(near, axis=0)
    y = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    known = np.flatnonzero(~np.isnan(y))
    return np.interp(np.arange(len(y)), known, y[known])


def _by_tick(ticks, values, size):
    x = np.full(size, np.nan)
    x[ticks.astype(int)] = values
    return x


def _trace(ticks, values, size, effects=()):
    x = _by_tick(ticks, values, size)
    for at, step, _ in effects:                           # take our own push back out
        x[at + 1:] -= step
    middle = float(np.mean(values[:BASE]))
    from_zero = middle == 0
    near_zero = abs(middle) <= 2 * (noise(values) or 0.0)   # a share of nearly nothing means nothing: use its own span
    unit = (float(np.max(np.abs(values))) or 1.0) if from_zero or near_zero else abs(middle)
    x = (x - middle) / unit
    s = max((noise(values) or 0.0) / unit, 1e-6)
    y = _smooth(x)
    peak = float(y[np.argmax(np.abs(y))])
    error = math.hypot(s * math.sqrt(1 / 3 + 1 / BASE), *(doubt / unit for _, _, doubt in effects))
    return Trace(x, y, s, peak, abs(peak) > MOVED * error, from_zero)


def _acts(brief, readings):
    return [r.tick for r in readings for done in r.results
            if done.get("done") is not False and brief["moves"].get(done.get("move"), {}).get("kind") == "act"]


def _own_effects(series, acts):
    """Signal -> [(tick, step, its error)] for every act of ours."""
    effects = {n: [] for n in series}
    for name, (ticks, values) in series.items():
        for at in acts:
            near = (ticks > at - 6) & (ticks <= at + 6)
            t, v = ticks[near] - at, values[near]
            if np.sum(t <= 0) < 3 or np.sum(t > 0) < 3:
                continue                               # too soon to tell our effect from the rest
            form = np.stack([np.ones(len(t)), t, t > 0], axis=1).astype(float)
            fit = np.linalg.lstsq(form, v, rcond=None)[0]
            spread = max(noise(values) or 0.0, float(np.std(v - form @ fit, ddof=min(3, len(t) - 1))), 1e-12)
            error = spread * math.sqrt(np.linalg.pinv(form.T @ form)[2, 2])
            if abs(fit[2]) > 3 * error:
                effects[name].append((at, float(fit[2]), error))
    return effects


def _pairs(series, traces):
    """Log odds from comparing two signals: (course, course) -> [signal, signal].

    Where both fall, function falls deeper than what is regulated. Where both rise, effort stops at its ceiling
    and an error in what is regulated does not, so neither function nor an error rises like effort: function no
    further, an error beyond."""
    n = len(series)
    deeper, outgrows, no_more = np.zeros((3, n, n))
    error = math.sqrt(1 / 3 + 1 / BASE)
    falls = {i: t for i, t in enumerate(traces) if not t.from_zero and -t.peak > SEEN_FALL * t.s * error}
    for i, a in falls.items():
        for j, b in falls.items():
            if i != j:
                both = ~np.isnan(a.x) & ~np.isnan(b.x)
                slope = float(a.x[both] @ b.x[both]) / float(b.x[both] @ b.x[both])
                deeper[i, j] = np.clip((math.log(max(slope, 1e-3)) - DEEPER) / WIDTH, -PRESSED, REWARD)
    rises = {}
    for i, x in enumerate(series):
        y = level(x[~np.isnan(x)])
        if not traces[i].from_zero:
            after = np.convolve(y, np.ones(3) / 3, "valid")[3:]
            top, doubt = float(after.max() - y[:BASE].mean()), courses.spread(y) * error
            if top > SEEN_RISE * doubt:
                rises[i] = top, doubt
    for i, (a, doubt) in rises.items():
        for j, (b, other) in rises.items():
            if i != j:
                beyond = float(np.clip((a - b - OUTGROWS) / math.hypot(doubt, other, BLUR), -PRESSED, PRESSED))
                outgrows[i, j], no_more[i, j] = min(beyond, 0), -max(beyond, 0)
    return {("follows", "held"): deeper, ("held", "works"): outgrows, ("follows", "works"): no_more}


def _shown(roles, brief, stake, practice):
    """Role -> the chance that 0, 1, 2 ... signals show it, from practice on the same system."""
    alike = [Counter(e.key["roles"].values()) for e in practice if e.key and e.key.get("roles")
             and e.brief["moves"] == brief["moves"] and len(e.brief["signals"]) == len(brief["signals"])]
    out = {}
    for role in roles:
        first = np.array(NO_ROLE if role is None else PROTECTED if role == stake.protect else RARELY if role in HIDDEN else SHOWN)
        chance = np.concatenate([first, first[-1] * 0.3 ** np.arange(1, max(len(brief["signals"]) - 2, 2))])
        seen = np.bincount([c[role] for c in alike], minlength=len(chance))[:len(chance)]
        out[role] = (chance / chance.sum() + seen) / (1 + len(alike))
    return out


def _score(ontology, brief, stake, series, acts, practice):
    """Signal -> {class or None: probability}."""
    expected = {role: ways for role, ways in behaviours(ontology).items() if ways}
    options = {}
    for role, ways in expected.items():
        options.setdefault(ways, []).append(role)
    options[None,] = [None]
    shown = _shown([*expected, None], brief, stake, practice)
    counts = []
    for roles in options.values():                       # roles that should look alike are one option until the end
        chance = np.ones(1)
        for role in roles:
            chance = np.convolve(chance, shown[role])[:len(shown[None])]
        counts.append(chance)
    names, rows = list(series), list(series.values())
    pairs = _pairs(rows, [_trace(np.flatnonzero(~np.isnan(x)), x[~np.isnan(x)], len(x)) for x in rows])
    found = courses.weigh(rows, [t + 1 for t in acts if BASE <= t < len(rows[0]) - 1], list(options), counts, pairs)
    table = {}
    for name, chances in zip(names, found):
        table[name] = {}
        for roles, chance in zip(options.values(), chances):
            share = [1 - shown[r][0] for r in roles]
            table[name].update({r: float(chance * k / sum(share)) for r, k in zip(roles, share)})
    return table, expected


def _pick(chances, settings, happened):
    """(the role clearly ahead or None, whether "no role" is itself clearly ahead)."""
    order = sorted(chances, key=lambda r: (-chances[r], str(r)))
    best, second = order[0], order[1] if len(order) > 1 else None
    clear = len(order) == 1 or chances[best] >= AHEAD * settings.caution * chances[second]
    ranked = tuple((r, chances[r]) for r in order if r is not None)
    if best is None or not clear:
        return Role(None, chances[None], ranked), clear and happened and best is None
    return Role(best, chances[best], ranked), False


def _push(brief, stake, readings, expected, tied):
    """The cheapest free, undoable act whose expected effect differs between tied roles.

    What a named act does is not known, so only acts on the system as a whole are used: one that must be
    aimed at a place would be a guess at the cause. Any such act that helps takes load off."""
    def answer(role, fallen):
        return {RELIEF[w] if fallen or w not in ("follows", "held") else 0 for w in expected[role]}
    if readings[-1].busy or not any(not answer(a, fallen) & answer(b, fallen) for a, b, fallen in tied):
        return None
    tried = {r.asked["move"] for r in readings if r.asked and r.asked.get("status") == "started"}
    offers = [(brief["moves"][m]["cost"], brief["moves"][m]["ticks"], m) for m, a in permissions.every_move(brief)
              if not a and m not in tried and brief["moves"][m]["kind"] == "act"
              and brief["moves"][m]["reversible"] is True and permissions.check(stake, brief, m, a, readings).ok]
    return dict(move=min(offers)[2], arguments={}) if offers else None


def _hidden(roles, traces):
    """Reserve, pool, capacity and demand as shares of the most the healthy system could deliver.

    Function delivered per unit of effort falls as the pool falls, so that ratio is the pool's share, and
    capacity's. The highest effort seen bounds what demand can be of the most deliverable."""
    unknown = dict.fromkeys(HIDDEN)
    def sure(role):
        return [traces[n] for n, r in roles.items() if r.role == role]
    efforts, outputs = sure(EFFORT), sure(PERFORMANCE)
    if not efforts:
        return unknown

    def now(found):
        """(value now, its error): the end of a line through the last readings, as the value may be moving."""
        pairs = []
        for t in found:
            y = t.x[-6:]
            at = np.flatnonzero(~np.isnan(y))
            if len(at) >= 3:
                form = np.stack([np.ones(len(at)), at - 5.0], axis=1)
                error = t.s * math.sqrt(np.linalg.inv(form.T @ form)[0, 0] + 1 / BASE)
                pairs.append((1 + float(np.linalg.lstsq(form, y[at], rcond=None)[0][0]), error))
        if not pairs:
            return None
        return max(sum(p[0] for p in pairs) / len(pairs), 0.0), max(p[1] for p in pairs)
    effort, output = now(efforts), now(outputs)
    if effort is None or effort[0] <= 0:
        return unknown
    if output is None:
        if any(t.moved and t.peak < 0 for n, t in traces.items() if roles[n].role in (REGULATED, None)):
            return unknown                             # function may be failing unseen
        output = 1.0, 0.1                              # what is regulated still holds: function is near normal
    pool = output[0] / effort[0]
    doubt = 2 * math.hypot(output[1] / effort[0], pool * effort[1] / effort[0])
    low, high = max(0.0, pool - doubt), min(1.0, pool + doubt)
    middle = min(max(pool, low), high)
    most = max(1.0, max(1 + t.peak for t in efforts))
    failing = any(t.moved and t.peak < 0 for t in outputs)
    need = 1.0 if failing else output[0]               # output below need says nothing about need
    ceiling = min(1.0, (need + 2 * output[1]) / most)
    levelled = failing and all(np.ptp(t.smooth[-6:]) < 0.1 * (1 + t.peak) for t in efforts)
    floor = 0.8 * ceiling if levelled else 0.0         # effort has stopped rising: its ceiling has been seen
    demand = (floor + ceiling) / 2, floor, ceiling
    return {POOL: (middle, low, high), CAPACITY: (middle, low, high), DEMAND: demand,
            RESERVE: (middle - demand[0], low - ceiling, high - floor)}


def _changed(earlier, roles, traces):
    """Has the system itself changed? Yes if a role that was clear is now clearly another, if a signal has
    crossed to the far side of normal, or if two signals of one role that moved together have parted."""
    if any(earlier[n].role and roles[n].role and earlier[n].role != roles[n].role
           and min(earlier[n].sure, roles[n].sure) >= SURE_BEFORE for n in roles):
        return True
    share = {}
    for n, t in traces.items():
        recent = t.x[-5:][~np.isnan(t.x[-5:])]
        if t.moved and earlier[n].role and len(recent) >= 3:
            share[n] = float(np.mean(recent)) / t.peak
            if share[n] < 0 and abs(np.mean(recent)) > max(SMALL, MOVED * t.s * math.sqrt(1 / len(recent) + 1 / BASE)):
                return True
    return any(earlier[a].role == earlier[b].role and traces[a].peak * traces[b].peak > 0
               and abs(share[a] - share[b]) > 0.5 for a in share for b in share if a < b)


def _ground(ontology, brief, stake, readings, settings, practice):
    names = list(brief["signals"])
    # Once every signal reads exactly zero the system is gone; what follows describes no role.
    while readings and all(v in (0, None) for v in readings[-1].signals.values()):
        readings = readings[:-1]
    series, bad = clean(readings, names)
    usable = {n: s for n, s in series.items() if n not in bad and len(s[1]) >= BASE + 2}
    roles = {n: Role(None, 0.0) for n in names}
    if not usable:
        return roles, {}, {}, {}, ()
    size, acts = readings[-1].tick + 1, _acts(brief, readings)
    effects = _own_effects(usable, acts)
    traces = {n: _trace(*s, size, effects[n]) for n, s in usable.items()}
    largest = max((abs(t.peak) for t in traces.values() if not t.from_zero), default=0.0)
    for t in traces.values():
        t.moved = t.moved and (t.from_zero or abs(t.peak) >= min(MINOR * largest, SMALL))
    table, expected = _score(ontology, brief, stake, {n: _by_tick(*s, size) for n, s in usable.items()}, acts, practice)
    happened, unfit = any(t.moved for t in traces.values()), []
    for name, chances in table.items():
        roles[name], strange = _pick(chances, settings, happened)
        if strange:
            unfit.append(name)
    return roles, traces, table, expected, tuple(unfit)


def ground(ontology, brief, stake, readings, settings, practice=()):
    readings = tuple(readings)
    roles, traces, table, expected, unfit = _ground(ontology, brief, stake, readings, settings, practice)
    tied = []
    if any(t.moved for t in traces.values()):
        for name, role in roles.items():
            if role.role is None and name in table and name not in unfit:
                if len(role.ranked) > 1:
                    tied.append((role.ranked[0][0], role.ranked[1][0], traces[name].moved and traces[name].peak < 0))
    earlier = _ground(ontology, brief, stake, readings[:-LOOK_BACK], settings, practice)[0]
    return Grounding(roles, _hidden(roles, traces), _changed(earlier, roles, traces), unfit,
                     _push(brief, stake, readings, expected, tied) if tied else None)
