"""How much time went by, and what that can have meant for something that moves in steps.

A wait is measured, and a measurement has a range. So a wait does not give one number of steps but every number that
fits, each with the part of a step that is left over. What must not go wrong has to hold for all of them. A deadline in
local time can name two instants, or none. Where that makes no difference to the choice it is used, and where it does it
is refused.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import math
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .systems import top


class Unmeasured(ValueError):
    """The time that passed is not known well enough, or lies outside what the model was checked for."""


def exact(x):
    """A number as written: 5.8 is 58 tenths, not the nearest binary fraction."""
    if isinstance(x, bool) or isinstance(x, float) and not math.isfinite(x):
        raise Unmeasured(f"not a number: {x}")
    return Fraction(str(x)) if isinstance(x, float) else Fraction(x)


@dataclass(frozen=True)
class Passed:
    """One number of steps a wait can have been, and how far into the next step it then ended: (least, most) seconds."""
    ticks: int
    left: tuple


@dataclass(frozen=True)
class Pace:
    """How a model's steps lie in real time. At a step every clock moves at once, from the values before it."""
    seconds: object                      # length of one step
    most: object = None                  # the longest wait the model was checked for, in seconds

    def __post_init__(self):
        if exact(self.seconds) <= 0:
            raise Unmeasured("a step has to take time")

    def passed(self, least, most=None, into=(0, 0)):
        """Every number of steps that fits a wait between `least` and `most` seconds, fewest first.

        `into`: how far into a step the wait began, (least, most) seconds: what an earlier wait left over.
        """
        every, low, high = exact(self.seconds), exact(least), exact(least if most is None else most)
        early, late = map(exact, into)
        if not 0 <= low <= high or not 0 <= early <= late or late > every:
            raise Unmeasured("a wait cannot be negative or end before it began")
        if self.most is not None and high > exact(self.most):
            raise Unmeasured(f"the wait may be longer than the {self.most} seconds the model was checked for")
        low, high = low + early, high + late
        return tuple(Passed(n, (max(low - n * every, Fraction(0)), min(high - n * every, every)))
                     for n in range(low // every, high // every + 1))

    def round_trip(self, ticks):
        """The seconds that so many steps take, exactly."""
        return ticks * exact(self.seconds)


def situations(engine, belief, passed):
    """{number of steps: every situation it can have led to}, for a described system in which time passes in steps.

    Where something that is done at once is still open the description lets no time pass, though time did. Then the
    description does not fit what was measured, and that is said instead of a guess.
    """
    ticks = {i for i, (m, _) in enumerate(engine.calls) if m.ticks}
    clocks = [(k, s.runs, top(s.value)) for s in engine.system.stores if s.runs for (name, _), k in engine.slot.items() if name == s.name]
    if not ticks:
        raise Unmeasured("nothing in the description says what time does")
    out, now, done = {}, frozenset(belief), 0
    for p in sorted(passed, key=lambda p: p.ticks):
        while done < p.ticks:
            there = set()
            for s in now:
                t = next((t for i, t in engine.after(s) if i in ticks), None)
                if t is None and any(s[k] < end if way == "up" else s[k] > 0 for k, way, end in clocks):
                    raise Unmeasured("time went by while something that is done at once was still to be done")
                there.add(s if t is None else t)              # every clock is at its end
            now, done = frozenset(there), done + 1
        out[p.ticks] = now
    return out


# ---- instants and deadlines

def instant(text):
    """A moment as UTC. One without an offset could be anywhere on Earth, so it is refused."""
    when = datetime.fromisoformat(text) if isinstance(text, str) else text
    if not isinstance(when, datetime) or when.utcoffset() is None:
        raise Unmeasured(f"no zone or offset: {text}")
    return when.astimezone(timezone.utc)


@dataclass(frozen=True)
class Deadline:
    """A deadline as it was given, and every instant it can mean, earliest first."""
    given: str
    zone: str
    instants: tuple
    why: str = ""

    def kept(self, least, most=None):
        """Whether something that ends between `least` and `most` is in time: True, False, or None when that depends on
        what was meant, or on when it really ends."""
        least, most = instant(least), instant(least if most is None else most)
        return True if most <= self.instants[0] else False if least > self.instants[-1] else None


def deadline(given, zone=None):
    """Read a deadline. A local time that comes twice, or is skipped when clocks change, keeps both of its meanings."""
    when = datetime.fromisoformat(given)
    if when.utcoffset() is not None:
        return Deadline(given, zone or str(when.tzinfo), (instant(when),))
    if zone is None:
        raise Unmeasured(f"no zone or offset: {given}")
    try:
        there = ZoneInfo(zone)
    except (ZoneInfoNotFoundError, ValueError) as e:
        raise Unmeasured(f"unknown zone: {zone}") from e
    found = sorted({when.replace(tzinfo=there, fold=f).astimezone(timezone.utc) for f in (0, 1)})
    real = found[0].astimezone(there).replace(tzinfo=None) == when
    return Deadline(given, zone, tuple(found), "" if len(found) == 1 else "comes twice that day" if real else "is skipped that day")


def about(when, error):
    """(earliest, latest) of a moment whose clock may be off by `error` seconds either way."""
    when, off = instant(when), timedelta(seconds=float(error))
    return when - off, when + off
