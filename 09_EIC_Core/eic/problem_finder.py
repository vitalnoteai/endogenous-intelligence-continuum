"""Box 1 of the flow map, the Problem finder (stages 3 and 6): is something wrong, what kind, why stuck?

  start from what must not fail -> can the signals be trusted? no: mark the bad ones unknown ->
  compare expected with actual -> bigger than normal noise? no: keep watching ->
  name the kind of surprise -> why is EIC stuck?

Expected is each signal's own start of this case. Signal names mean nothing across cases, so
practice cases teach only what does carry over: how noisy a signal is, and how far a signal
wanders over a whole case in which nothing is wrong. That sets the alarm level.

Kinds of surprise: "loss" (something that never happens has begun), "effort" (something rises while
nothing falls: the system may be working harder to hold), "trend" (still moving), "level" (moved and
stayed), "spread" (noisier, same average), "slight" (too small to tell from noise, too large to ignore).

There are two alarm levels because a wrong look costs far less than a wrong repair. Past the lower one `present` is
None with surprise "slight": worth a test, and an act only once the Reasoner commits to a cause.

Output in range is not health (BCSO A08). `reread` looks again once the clinical picture is drawn: a slight gap in which the
whole system is shown to be compensating, or losing ground, is something wrong, though no signal alone says so. That kind
is called "compensated". A picture that is unsure changes nothing.

Input faults: missing, stale, not a number or contradicted readings are never filled in. The signal is
named in `untrusted`. If too few signals are left, or the case is too short, `present` is None.
"""
import math

import numpy as np
from scipy.special import chdtri

from . import permissions
from .contracts import Problem, Reading
from .picture import COMPENSATED, DECOMPENSATED, NAMES, STRAINED

BASE = 5               # readings that define a signal's normal; the earliest faults start soon after
WINDOWS = (2, 4, 8)    # ticks averaged: short sees a jump soon, long sees a small lasting shift
SPREAD = 10            # ticks used to judge noise now; fewer make a variance too uncertain
STALE = 4              # exact repeats of a noisy number that mean the sensor has stopped
RECENT = 6             # ticks looked at for missing readings
FALSE_ALARM = 0.02     # accepted chance of any alarm in one whole healthy case
LOOK = 0.5             # accepted chance of a needless look in one whole healthy case
MIN_QUIET = 5          # healthy practice cases needed before their alarm level is used
UNLEARNED = 6.0        # alarm level without practice: a drifting but healthy signal rarely passes it
LOOK_UNLEARNED = 3.0   # the lower level without practice: half the other
SPREAD_UNLEARNED = 3.0 # the same for the ratio of noise now to noise before
NOISE_WEIGHT = 5       # how many readings the typical noise from practice counts for
UNKNOWN_NOISE = 0.05   # relative noise assumed for that prior when there is no practice; half that on the log-like scale
GAP_LIMIT = 100.0      # a gap from exactly zero noise has no finite size; reported as this
_learned = [None, None]


def clean(readings, names):
    """Each signal as (ticks, values) with everything unusable dropped, and why any signal is untrusted."""
    seen, latest = {}, max((r.tick for r in readings), default=0)
    for r in readings:
        for name in names:
            value = r.signals.get(name)
            good = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            held = seen.setdefault(name, {})
            if not good:
                if value is not None:
                    held[r.tick] = None
            elif r.tick in held and held[r.tick] != value:
                held[r.tick] = None                    # one moment, two answers: neither is believed
            else:
                held[r.tick] = float(value)
    series, bad = {}, {}
    for name in names:
        ticks = [t for t, v in sorted(seen.get(name, {}).items()) if v is not None]
        values = [seen[name][t] for t in ticks]
        series[name] = np.array(ticks, float), np.array(values, float)
        asked = {r.tick for r in readings if r.tick > latest - RECENT}
        if not values:
            bad[name] = "never seen"
        elif len(asked) == RECENT and sum(t in asked for t in ticks) < RECENT / 2:
            bad[name] = "mostly missing now"
        elif len(values) >= STALE and values[-1] != 0 and len(set(values[-STALE:])) == 1:
            bad[name] = "stuck on one number"          # an exact zero can be a true count of nothing
    return series, bad


def level(x):
    """The signal on a log-like scale of its own resting size.

    A wait that rests between 1 and 70 and one that doubles are then both judged fairly: on the plain scale a few
    long waits in a healthy case look like a large shift."""
    size = float(np.median(np.abs(x[~np.isnan(x)][:BASE]))) or float(np.nanmax(np.abs(x))) or 1.0
    return np.sign(x) * np.log1p(np.abs(x) / size)


def noise(values):
    """Reading-to-reading noise. Differences are used so that a slow change is not counted as noise."""
    if len(values) < 3:
        return None
    return float(np.median(np.abs(np.diff(values))) * 1.4826 / math.sqrt(2))


def _gap(ticks, values, typical):
    """(shift, spread ratio) of the latest readings, in units of normal noise."""
    base, later = values[:BASE], values[BASE:]
    if len(later) < WINDOWS[0]:
        return 0.0, 1.0
    if not base.any():                                 # nothing at all happened before
        begun = np.count_nonzero(later[-3:]) >= 2
        return (GAP_LIMIT * float(np.sign(np.sum(later[-3:]))) if begun else 0.0), 1.0
    values = level(values)
    middle, later = float(np.mean(values[:BASE])), values[BASE:]
    own, count = noise(values) or 0.0, len(values)
    size = math.sqrt((count * own**2 + NOISE_WEIGHT * typical**2) / (count + NOISE_WEIGHT))
    shifts = [(float(np.mean(later[-w:])) - middle) / (size * math.sqrt(1 / w + 1 / BASE))
              for w in WINDOWS if len(later) >= w]
    shift = max(shifts, key=abs)
    ratio = 1.0
    if len(values) >= 2 * SPREAD:
        now, before = (float(np.mean(np.abs(np.diff(v)))) * 0.886 for v in (values[-SPREAD:], values[:-SPREAD]))
        ratio = math.hypot(now, size / 4) / math.hypot(before, size / 4)      # the floor keeps rounding from counting
    return float(np.clip(shift, -GAP_LIMIT, GAP_LIMIT)), ratio


def _alarm_level(peaks, chance=FALSE_ALARM / 2):
    """Largest value a healthy case reaches with this chance (halved for an alarm, as two measures are watched): Gumbel tail.

    A few cases understate how much cases differ, so the upper 90% limit of their spread is used."""
    free = len(peaks) - 1
    scale = float(np.std(peaks, ddof=1)) * math.sqrt(free / chdtri(free, 0.9)) * math.sqrt(6) / math.pi
    place = float(np.mean(peaks)) - 0.5772 * scale
    level = place - scale * math.log(-math.log(1 - chance))
    return level if chance > FALSE_ALARM else max(level, float(np.max(peaks)))


def learn(practice):
    """Typical relative noise, and the alarm levels (shift, spread, shift worth a look), from practice cases where nothing was wrong."""
    if _learned[0] is not None and _learned[0] is practice:
        return _learned[1]
    sizes, shifts, spreads = [], [], []
    for case in practice:
        if not case.key or case.key.get("cause") != "none":
            continue
        # An act changes the system, so only the part before the first one shows normal behaviour. A test only looks.
        quiet = []
        for r in case.readings:
            quiet.append(r)
            if r.asked and r.asked.get("status") == "started" and case.brief["moves"][r.asked["move"]]["kind"] == "act":
                break
        series, bad = clean(quiet, case.brief["signals"])
        usable = [s for n, s in series.items() if n not in bad and len(s[1]) >= 2 * SPREAD]
        if not usable:
            continue
        case_sizes = [noise(level(v)) for _, v in usable if v[:BASE].any()]
        sizes += case_sizes
        typical = float(np.median(case_sizes)) if case_sizes else UNKNOWN_NOISE / 2
        found = [_gap(t[:k], v[:k], typical) for t, v in usable for k in range(BASE + 2, len(v) + 1)]
        shifts.append(max(abs(f[0]) for f in found))
        spreads.append(max(f[1] for f in found))
    typical = float(np.median(sizes)) if sizes else UNKNOWN_NOISE / 2
    levels = UNLEARNED, SPREAD_UNLEARNED, LOOK_UNLEARNED
    if len(shifts) >= MIN_QUIET:
        levels = _alarm_level(shifts), _alarm_level(spreads), _alarm_level(shifts, LOOK)
    _learned[:] = practice, (typical, *levels)
    return _learned[1]


def _began(ticks, values):
    """The split into "before" and "a line after" that fits best, and whether it is still moving."""
    best = None
    for k in range(3, len(values) - 1):
        before, after = values[:k], values[k:]
        x = ticks[k:] - ticks[k - 1]
        slope = float(x @ (after - before.mean()) / (x @ x))
        flat = float(np.sum((after - after.mean())**2))
        line = float(np.sum((after - before.mean() - slope * x)**2))
        error = float(np.sum((before - before.mean())**2)) + min(flat, line)
        if best is None or error < best[0]:
            best = error, int(ticks[k]), line < flat
    return (best[1], best[2]) if best else (int(ticks[-1]), False)


def _stuck(brief, stake, readings, since):
    """Why is EIC stuck? The words of the map, with the reason."""
    tick = readings[-1].tick
    if permissions.standing(stake, brief, tick) is None:
        return "impossible", "the limits rule out every move, waiting included, and are not ranked"
    offered = permissions.every_move(brief)
    now = (Reading(tick, {}),)                         # today's rules, leaving out what has been tried
    allowed = [(m, a) for m, a in offered if any(permissions.check(stake, brief, m, a, now, approved=yes).ok
                                                 for yes in (None, True))]
    acts = [c for c in allowed if brief["moves"][c[0]]["kind"] == "act"]
    if not acts:
        return "impossible", "no act that could correct it is permitted"
    done = [(r["move"], r.get("arguments") or {}) for x in readings if since is None or x.tick >= since
            for r in x.results]
    if all(c in done for c in acts):
        return "missing_tool", "every permitted act has been done and the gap remains"
    tests = [c for c in allowed if brief["moves"][c[0]]["kind"] == "test"]
    if tests and not any(c in done for c in tests):
        return "missing_facts", "no test has been finished since it began"
    return "missing_answer", "there are test results, and no act has closed the gap"


def find(brief, stake, readings, practice, settings):
    names = list(brief["signals"])
    series, bad = clean(readings, names)
    untrusted = tuple(n for n in names if n in bad)
    marked = "; ".join(f"{n} is {bad[n]}" for n in untrusted)
    good = [n for n in names if n not in bad]
    ready = [n for n in good if len(series[n][1]) >= BASE + WINDOWS[0]]
    if len(good) * 2 < len(names) or not ready:
        early = len(good) * 2 >= len(names)
        why = "too few readings yet to know what is normal" if early else "most signals cannot be trusted"
        return Problem(None, None, "missing_facts", None, None, untrusted, "; ".join(filter(None, (why, marked))))
    typical, shift_level, spread_level, look_level = learn(practice)
    gaps = {n: _gap(*series[n], typical) for n in ready}
    moved = {n: g for n, (g, _) in gaps.items() if abs(g) > shift_level}
    noisier = {n: r for n, (_, r) in gaps.items() if r > spread_level}
    if not moved and not noisier:
        size = max(abs(g) for g, _ in gaps.values())
        if size > look_level:
            why = f"a slight gap for {stake.words}: worth a look, not yet a repair"
            stuck, reason = _stuck(brief, stake, readings, None)
            if stuck == "impossible":                      # said now, while there is time for the person to change the rules
                return Problem(None, "slight", stuck, None, size, untrusted, "; ".join(filter(None, (why, reason, marked))))
            return Problem(None, "slight", None, None, size, untrusted, "; ".join(filter(None, (why, marked))))
        why = f"no gap beyond normal noise for {stake.words}: keep watching"
        return Problem(False, None, None, None, size, untrusted, "; ".join(filter(None, (why, marked))))
    if moved:
        first = {n: _began(*series[n]) for n in moved}
        lead = max(moved, key=lambda n: abs(moved[n]))
        since, size = min(s for s, _ in first.values()), abs(moved[lead])
        if any(not series[n][1][:BASE].any() for n in moved):
            kind = "loss"
        elif all(g > 0 for g in moved.values()):
            kind = "effort"
        else:
            kind = "trend" if first[lead][1] else "level"
    else:
        lead = max(noisier, key=noisier.get)
        since, size, kind = int(series[lead][0][-SPREAD]), noisier[lead], "spread"
    stuck, reason = _stuck(brief, stake, readings, since)
    moves = ", ".join(f"{n} {'up' if g > 0 else 'down'}" for n, g in moved.items()) or f"{lead} is noisier"
    return Problem(True, kind, stuck, since, size, untrusted,
                   "; ".join(filter(None, (f"{stake.words} may be at risk: {moves}", reason, marked))))


def reread(problem, picture, brief, stake, readings):
    """The Problem once the picture is known. Only a slight gap is open to it: no picture is drawn where nothing was seen."""
    if problem.present is not None or problem.surprise != "slight" or problem.stuck == "impossible" or picture is None:
        return problem
    shown = [s for s in (DECOMPENSATED, STRAINED, COMPENSATED) if picture.said.get(s) == "true"]
    if not shown:
        return problem
    since = picture.since[shown[0]]
    stuck, reason = _stuck(brief, stake, readings, since)
    return Problem(True, "compensated", stuck, since, problem.gap, problem.untrusted,
                   f"{stake.words} may be at risk: no signal alone shows it, but the whole system is {NAMES[shown[0]]}; {reason}")
