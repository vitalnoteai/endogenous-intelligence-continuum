"""Box 2 of the flow map, the Grounder (stage 1): which BCSO role does each unlabeled signal play?

  anchor on what must not fail -> score every signal against every role -> does any role fit?
  no: None, listed in `unfit` for the Inventor -> is one role clearly ahead? no: propose a safe push,
  and subtract our own effect from what follows -> estimate hidden roles and mark the doubt.

What a role should look like is read from BCSO links by `behaviours`, never from a list of roles, so
changing a link changes what is expected and scrambled links leave nothing to expect. Signals are
compared only by shape and order in time: size and unit are divided out by each signal's own start.

A signal that never moves in a case where nothing moves could be anything. It gets role None and a flat
`ranked`; it is not `unfit`. `sure` is the probability of the answer given, None included.

Input faults: signals that are missing, stale, constant or contradictory (see problem_finder.clean) get
role None with `sure` 0. Too few readings: every role is None.
"""
from dataclasses import dataclass
import math

import numpy as np

from . import permissions
from .contracts import Grounding, Role
from .problem_finder import BASE, clean, noise

PERFORMANCE, LOSS, REGULATED, EFFORT = "BCSO:0025", "BCSO:0026", "BCSO:0027", "BCSO:0042"
POOL, CAPACITY, RESERVE, DEMAND = "BCSO:0047", "BCSO:0048", "BCSO:0050", "BCSO:0052"
SEEN = (PERFORMANCE, LOSS, REGULATED, EFFORT)          # quantities a system usually shows
HIDDEN = (RESERVE, POOL, CAPACITY, DEMAND)             # quantities it can show but usually hides

DEPLETES, DRAWS, REPLENISHES = "BCSOR:023", "BCSOR:016", "BCSOR:017"
REGULATED_BY, CONTROLLED_BY, HAS_TARGET = "BCSOR:009", "BCSOR:012", "BCSOR:008"
MODERATED_BY, CONSTRAINED_BY, CONTRIBUTES, HAS_VARIABLE = "BCSOR:027", "BCSOR:018", "BCSOR:025", "BCSOR:007"

# Scores below are log odds against "no role fits". They are design values set on practice seeds.
LIMIT = 3.0            # no single clue may count for more than about 20 to 1
AHEAD = 3.0            # odds over the runner-up that make a role clearly ahead, at normal caution
ANCHOR = 0.3           # a brief is more likely to show what must not fail: a nudge, never a decision
RARELY_SHOWN = -1.5    # hidden quantities need more evidence before a signal is taken for one
MOVED = 6.0            # shift, in standard errors, that counts as moving; slow healthy drift stays below
SAME_EVENT = 0.7       # correlation above which two rises are taken as one event
DEEPER = 0.2           # log ratio (about 1.2 to 1) by which one fall must exceed another to be the deeper
MINOR = 0.3            # a move this small beside the largest is a side effect: the signal is mostly holding
SMALL = 0.12           # ... unless it is more than this share of normal, which is no side effect
GONE = 0.8             # share lost at which a function has failed outright, not just been displaced
WANDER = 0.3           # neighbour correlation, summed over three lags, halfway between held and drifting
LOOK_BACK = 10         # ticks between the two groundings compared to see if the system changed
SURE_BEFORE = 0.9      # how sure the earlier role must have been for a change to count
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
    half: int                # first tick at which half of it had happened
    full: int                # and nine tenths
    moved: bool
    from_zero: bool
    minor: bool = False      # moved, but little beside another signal

    @property
    def came_back(self):
        after = self.smooth[int(np.argmax(np.abs(self.smooth))):]
        return abs(float(np.mean(after[-4:]))) < abs(self.peak) / 3


def _clue(value, middle, width):
    return float(np.clip((value - middle) / width, -LIMIT, LIMIT))


def _smooth(x):
    padded = np.pad(x, 1, constant_values=np.nan)
    near = np.stack([padded[:-2], padded[1:-1], padded[2:]])
    count = np.sum(~np.isnan(near), axis=0)
    total = np.nansum(near, axis=0)
    y = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    known = np.flatnonzero(~np.isnan(y))
    return np.interp(np.arange(len(y)), known, y[known])


def _trace(ticks, values, size, effects):
    x = np.full(size, np.nan)
    x[ticks.astype(int)] = values
    for at, step, _ in effects:                           # take our own push back out
        x[at + 1:] -= step
    middle = float(np.mean(values[:BASE]))
    from_zero = middle == 0
    near_zero = abs(middle) <= 2 * (noise(values) or 0.0)   # a share of nearly nothing means nothing: use its own span
    unit = (float(np.max(np.abs(values))) or 1.0) if from_zero or near_zero else abs(middle)
    x = (x - middle) / unit
    s = max((noise(values) or 0.0) / unit, 1e-6)
    y = _smooth(x)
    at = int(np.argmax(np.abs(y)))
    peak = float(y[at])
    half, full = (int(np.argmax(y * np.sign(peak) >= abs(peak) * k)) if peak else size for k in (0.5, 0.9))
    error = math.hypot(s * math.sqrt(1 / 3 + 1 / BASE), *(doubt / unit for _, _, doubt in effects))
    return Trace(x, y, s, peak, half, full, abs(peak) > MOVED * error, from_zero)


def _own_effects(series, brief, readings):
    """Signal -> [(tick, step, its error)], and the total step in standard errors, for every act of ours."""
    acts = [r.tick for r in readings for done in r.results
            if done.get("done") is not False and brief["moves"].get(done.get("move"), {}).get("kind") == "act"]
    effects, answers = {n: [] for n in series}, {n: 0.0 for n in series}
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
                answers[name] += float(np.clip(fit[2] / error / 3, -LIMIT, LIMIT))
    return effects, answers


def _lingers(a, b):
    """How much longer `a` stays raised than `b` once their shared rise ends. Zero until it has ended."""
    both = a.smooth / a.peak + b.smooth / b.peak
    top = int(np.argmax(both))
    ended = np.flatnonzero(both[top:] < 1.0)
    if not len(ended):
        return 0.0
    end = top + int(ended[0])
    window = slice(max(end - 3, 0), end + 6)
    gap = (a.x / a.peak - b.x / b.peak)[window]
    gap = gap[~np.isnan(gap)]
    if len(gap) < 3:
        return 0.0
    error = math.hypot(a.s / a.peak, b.s / b.peak) * math.sqrt(len(gap))
    return float(np.clip(np.sum(gap) / error, -LIMIT, LIMIT))


def _unsteady(trace, lead):
    """Slow wandering (summed correlation of neighbouring readings, near 0 for a signal held at its target),
    and the slip in standard errors seen while effort is climbing. Effort answers an error, so what is
    regulated must slip a little first."""
    y = trace.x
    keep = ~np.isnan(y)
    parts = [np.ones(len(y))]
    if lead:
        parts.append(np.maximum(np.gradient(lead.smooth), 0))
        if trace.minor:
            parts.append(lead.smooth)
    form = np.stack(parts, axis=1)[keep]
    fit = np.linalg.lstsq(form, y[keep], rcond=None)[0]
    slip = None
    if lead:
        slip = abs(fit[1]) / max(trace.s * math.sqrt(np.linalg.pinv(form.T @ form)[1, 1]), 1e-12)
    left = y[keep] - form @ fit
    power = float(left @ left)
    return (sum(float(left[k:] @ left[:-k]) for k in (1, 2, 3)) / power if power else 0.0), slip


def _fits(name, traces, answers):
    """Log odds of each behaviour for one signal, against "no role"."""
    me = traces[name]
    movers = {n: t for n, t in traces.items() if t.moved and n != name}
    rises = {n: t for n, t in movers.items() if t.peak > 0 and not t.from_zero}
    falls = {n: t for n, t in movers.items() if t.peak < 0 and not (rises and t.came_back)}
    lead = min(rises.values(), key=lambda t: t.half, default=None)
    if not me.moved:
        if not movers:
            return dict.fromkeys(RELIEF, 0.0)          # nothing happened, so nothing can be told
        if me.from_zero:
            return dict(works=-3, held=-1, follows=-3, drains=-3, loads=-3, spills=1.5)
        wander, slip = _unsteady(me, max(rises.values(), key=lambda t: t.peak, default=None))
        sudden = any(t.full - t.half <= 4 for t in rises.values())     # too fast for the error to stay hidden
        steady = -_clue(wander, WANDER, 0.15)
        if slip is not None:
            steady += max(_clue(slip, 2, 1), -1.0 if sudden else 0.0)
        if any(t.peak < -GONE for t in falls.values()):
            steady -= 2                                # a function has failed outright, so nothing is held any more
        paired = any(np.corrcoef(a.smooth, b.smooth)[0, 1] > SAME_EVENT for n, a in rises.items()
                     for m, b in rises.items() if n < m)
        # Function would have shown it by now if something fell, or if a rise in demand lifted others.
        return dict(works=-3, held=steady, follows=steady - (LIMIT if falls or paired else 0.0),
                    drains=-3, loads=-3, spills=-3)
    size = _clue(abs(me.peak) / me.s, 4, 1.5)
    if me.from_zero:
        return dict(works=-1, held=-1, follows=-2, drains=-3, loads=-1, spills=size + 1)
    if me.peak > 0:
        peers = [t for t in rises.values() if np.corrcoef(me.smooth, t.smooth)[0, 1] > SAME_EVENT]
        # What is regulated slips up only once effort is near its ceiling, and an error can then outgrow effort.
        late = _clue(me.half - lead.full, 0, 1.5) if lead else -LIMIT
        outgrows = _clue(math.log(me.peak / lead.peak), 0.15, 0.1) if lead else 0.0
        slipped = max(late + outgrows / 2, -LIMIT)
        first = min((_clue(t.half - me.half, 1.5, 0.5) for t in peers), default=-1.0)
        before = min((_clue(t.half - me.half, 0, 2) for t in falls.values()), default=0.0)
        stays = sum(_lingers(me, t) for t in peers) / max(len(peers), 1)
        works = size + min(before, 1) - max(slipped, 0) + stays - answers[name]
        follows = size - stays - max(outgrows, 0) + answers[name] if peers and not falls else -LIMIT
        return dict(works=works, follows=follows, held=min(size, 1) + slipped,
                    loads=size + min(first, 0) - max(stays, 0) + min(before, 0), drains=-3, spills=-2)
    late = _clue(me.half - lead.half, 0, 1.5) if lead else 0.0
    beside = list(falls.values()) + [t for n, t in traces.items() if n != name and t.minor and t.peak < 0]
    if beside:
        most = min(beside, key=lambda t: t.peak)
        both = ~np.isnan(me.x) & ~np.isnan(most.x)
        slope = float(me.x[both] @ most.x[both]) / float(most.x[both] @ most.x[both])
        deep = _clue(math.log(max(slope, 1e-3)), DEEPER, 0.1)
    else:
        deep = max(_clue(-me.peak, 0.65, 0.1) / 2, -0.5)     # nothing to compare with: a weak clue
    deep = max(deep, _clue(-me.peak, GONE, 0.05))
    if me.came_back and lead:
        deep = -LIMIT                                  # slipped, then was brought back
    drains = size - 1 - late
    if lead:                                           # effort risen to e times normal means the store is near 1/e
        spent = lead.peak / (1 + lead.peak)
        drains += min(_clue(math.log(-me.peak / spent), -0.3, 0.15), 0)
    return dict(works=-3, loads=-3, spills=-3, held=size - max(deep, -1) + min(late, 1), drains=drains,
                follows=size + deep + min(late, 1) + max(answers[name], 0))


def _score(ontology, stake, traces, answers):
    """Signal -> {class or None: probability}."""
    expected = behaviours(ontology)
    table = {}
    for name in traces:
        fits = _fits(name, traces, answers)
        odds = {None: 0.0}
        for role, words in expected.items():
            if words:
                odds[role] = (max(fits[w] for w in words) + (ANCHOR if role == stake.protect else 0.0)
                              + (RARELY_SHOWN if role in HIDDEN else 0.0))
        total = sum(math.exp(v) for v in odds.values())
        table[name] = {role: math.exp(v) / total for role, v in odds.items()}
    return table, expected


def _pick(chances, settings, happened):
    """(the role clearly ahead or None, whether "no role" is itself clearly ahead)."""
    order = sorted(chances, key=lambda r: (-chances[r], str(r)))
    best, second = order[0], order[1] if len(order) > 1 else None
    clear = happened and (len(order) == 1 or chances[best] >= AHEAD * settings.caution * chances[second])
    ranked = tuple((r, chances[r]) for r in order if r is not None)
    if best is None or not clear:
        return Role(None, chances[None], ranked), clear and best is None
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
        if any(t.moved and t.peak < 0 for t in sure(REGULATED)):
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


def _ground(ontology, brief, stake, readings, settings):
    names = list(brief["signals"])
    # Once every signal reads exactly zero the system is gone; what follows describes no role.
    while readings and all(v in (0, None) for v in readings[-1].signals.values()):
        readings = readings[:-1]
    series, bad = clean(readings, names)
    usable = {n: s for n, s in series.items() if n not in bad and len(s[1]) >= BASE + 2}
    roles = {n: Role(None, 0.0) for n in names}
    if not usable:
        return roles, {}, {}, {}, ()
    size = readings[-1].tick + 1
    effects, answers = _own_effects(usable, brief, readings)
    traces = {n: _trace(*s, size, effects[n]) for n, s in usable.items()}
    largest = max((abs(t.peak) for t in traces.values() if not t.from_zero), default=0.0)
    for t in traces.values():
        if t.moved and not t.from_zero and abs(t.peak) < min(MINOR * largest, SMALL):
            t.moved, t.minor = False, True
    table, expected = _score(ontology, stake, traces, answers)
    happened, unfit = any(t.moved for t in traces.values()), []
    for name, chances in table.items():
        roles[name], strange = _pick(chances, settings, happened)
        if strange:
            unfit.append(name)
    return roles, traces, table, expected, tuple(unfit)


def ground(ontology, brief, stake, readings, settings):
    readings = tuple(readings)
    roles, traces, table, expected, unfit = _ground(ontology, brief, stake, readings, settings)
    tied = []
    if any(t.moved for t in traces.values()):
        for name, role in roles.items():
            if role.role is None and name in table and name not in unfit:
                if len(role.ranked) > 1:
                    tied.append((role.ranked[0][0], role.ranked[1][0], traces[name].moved and traces[name].peak < 0))
    earlier = _ground(ontology, brief, stake, readings[:-LOOK_BACK], settings)[0]
    return Grounding(roles, _hidden(roles, traces), _changed(earlier, roles, traces), unfit,
                     _push(brief, stake, readings, expected, tied) if tied else None)
