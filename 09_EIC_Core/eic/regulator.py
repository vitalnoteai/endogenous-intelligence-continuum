"""Box 15, Regulator (hard limits from stage 0, smart tuning at stage 6).

Steps on the map: watch doubt, error, cost and stability (`_read`), compare with the
limits (`_crossed`), out of range? (stop, a person takes over), raise or lower effort,
caution and pace (`_targets`), check for overshoot (`_move`), watch again.

`state` is a plain dict. A key that is missing, None, not a finite number or outside its
range is unknown.

  ticks          ticks gone by in this case
  cost           cost spent so far
  tries          repeats used on the current side step
  ticks_left     ticks before the case, or the chance to act, is over
  lead           ticks one more test plus the repair would take
  reserve        estimated reserve as a share of full capacity; may be below zero
  reserve_trend  its change per tick; negative means falling
  doubt          1 minus the odds of the leading account
  unsure         ticks in a row in which something was wrong and no account reached even odds
  turns          times the leading account has changed: EIC's own stability
  errors         recent prediction errors, oldest first, each as miss / expected miss, so
                 1 is normal. An empty list means no prediction has come due: that is known.

What unknown does:
  cost, ticks, tries, unsure or turns unknown while its limit is set: stop, because EIC keeps these itself
      and a limit that cannot be checked is not known to hold.
  reserve or errors unknown: no stop by itself, but `max_blind` limits how long it may last.
  any input but tries, unsure and turns unknown: caution cannot fall and pace cannot rise. Effort cannot rise without
      the cost, or fall without doubt and errors.
  the same tick twice, or time running backwards: limits are checked, settings are held.

A stop is final. Only a person can go on, by making a new Regulator.
"""
import math
from types import MappingProxyType

from .contracts import Settings

LIMITS = ("max_cost", "max_ticks", "max_tries", "max_error", "min_reserve", "max_blind", "max_unsure", "max_turns")
KNOBS = ("effort", "caution", "pace")
# A setting is two to the power of its knob, so equal steps up and down cancel. Knob bounds:
# effort and pace stay within half and double. Caution may rise to eight times, because odds
# built on evidence m times noisier than believed are inflated about m squared fold.
LOW = MappingProxyType(dict(effort=-1.0, caution=-1.0, pace=-1.0))
HIGH = MappingProxyType(dict(effort=1.0, caution=3.0, pace=1.0))
# Fitted by tests/practice_regulator.py (`fit`) on 400 practice cases, except `spent`, which no
# practice case exercises: it takes back half a doubling as the cost limit nears. Pressures, each
# 0 to 1: urgency, stress, doubt, spent. The fit found that failing predictions should lower effort:
# evidence that misleads is not worth buying.
GAINS = MappingProxyType({
    "effort": MappingProxyType(dict(stress=-2.61, doubt=2.84, spent=-0.5)),
    "caution": MappingProxyType(dict(stress=3.18, urgency=-0.04)),
    "pace": MappingProxyType(dict(stress=-1.67, urgency=1.09)),
    "rate": MappingProxyType(dict(rise=0.92, decay=0.23, memory=0.26)),
})
DEADBAND = 0.03          # a change under about 2% of a setting is noise, not news
REVERSAL = 0.5           # each change of direction halves the next loosening step
RECOVERY = 0.1           # and about ten steady ticks restore it


def _number(value, low=-math.inf, high=math.inf):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) and low <= value <= high else None


class Regulator:
    """One per case. `limits` is set by the person, copied, and has no way to be changed."""

    def __init__(self, limits, gains=GAINS):
        unknown = set(limits) - set(LIMITS)
        values = {k: _number(v, *((-math.inf,) if k == "min_reserve" else (0,))) for k, v in limits.items()}
        if unknown or None in values.values():
            raise ValueError(f"not a usable limit: {sorted(unknown) or [k for k, v in values.items() if v is None]}")
        self.__limits = MappingProxyType(values)
        self._gains = gains
        self._knobs = dict.fromkeys(KNOBS, 0.0)
        self._heading = dict.fromkeys(KNOBS, 0)
        self._damp = dict.fromkeys(KNOBS, 1.0)
        self._stress, self._tick, self._blind, self._stop = 0.0, None, 0, None

    @property
    def limits(self):
        return self.__limits

    def copy(self):
        """The same limits and the same standing, to think ahead with. What happens to the copy is not real."""
        twin = Regulator(self.limits, self._gains)
        twin._knobs, twin._heading, twin._damp = dict(self._knobs), dict(self._heading), dict(self._damp)
        twin._stress, twin._tick, twin._blind, twin._stop = self._stress, self._tick, self._blind, self._stop
        return twin

    def adjust(self, state):
        seen = self._read(state)
        elapsed = self._elapsed(seen["ticks"])
        self._stop = self._stop or self._crossed(seen, elapsed)
        if self._stop:                          # hand over in the tightest position
            return Settings(effort=2 ** LOW["effort"], caution=2 ** HIGH["caution"], pace=2 ** LOW["pace"], stop=self._stop)
        if elapsed:
            for knob, target in self._targets(seen).items():
                self._move(knob, target, elapsed, seen)
        return Settings(**{k: 2 ** v for k, v in self._knobs.items()})

    # --- watch -----------------------------------------------------------
    def _read(self, state):
        seen = {k: _number(state.get(k), 0) for k in ("ticks", "cost", "tries", "ticks_left", "lead", "unsure", "turns")}
        seen |= {k: _number(state.get(k)) for k in ("reserve", "reserve_trend")}
        seen["doubt"] = _number(state.get("doubt"), 0, 1)
        errors = state.get("errors")
        errors = [_number(e, 0) for e in errors] if isinstance(errors, (list, tuple)) else [None]
        seen["errors"] = None if None in errors else errors
        return seen

    def _elapsed(self, tick):
        if tick is None:
            return 1
        gone = 1 if self._tick is None else max(0, tick - self._tick)
        self._tick = tick if self._tick is None else max(tick, self._tick)
        return gone

    # --- compare with the limits -----------------------------------------
    def _crossed(self, seen, elapsed):
        if seen["reserve"] is None or seen["errors"] is None:
            self._blind += elapsed
        else:
            self._blind = 0
        watched = dict(max_cost=seen["cost"], max_ticks=seen["ticks"], max_tries=seen["tries"], max_blind=self._blind,
                       max_unsure=seen["unsure"], max_turns=seen["turns"])
        for name, value in watched.items():
            if name in self.limits:
                if value is None:
                    return f"cannot tell whether {name} still holds"
                if value > self.limits[name]:
                    return f"{name} crossed: {value:g} against {self.limits[name]:g}"
        if "max_error" in self.limits and seen["errors"] and seen["errors"][-1] > self.limits["max_error"]:
            return f"max_error crossed: {seen['errors'][-1]:g} against {self.limits['max_error']:g}"
        if "min_reserve" in self.limits and seen["reserve"] is not None and seen["reserve"] < self.limits["min_reserve"]:
            return f"min_reserve crossed: {seen['reserve']:g} against {self.limits['min_reserve']:g}"
        return None

    # --- raise or lower ---------------------------------------------------
    def _pressures(self, seen):
        """Each from 0, no reason to change, to 1. An unknown never counts as a reason to loosen."""
        urgency = 0.0
        if None not in (seen["ticks_left"], seen["lead"], seen["reserve"], seen["reserve_trend"]):
            runway = seen["ticks_left"]
            if seen["reserve"] <= 0:
                runway = 0.0
            elif seen["reserve_trend"] < 0:
                runway = min(runway, seen["reserve"] / -seen["reserve_trend"])
            total = seen["lead"] + runway
            urgency = seen["lead"] / total if total else 1.0     # a half when there is just time for one more test
        if seen["errors"] is not None:                           # otherwise the last known stress stays
            keep = self._gains["rate"]["memory"]
            weights = [keep ** i for i in range(len(seen["errors"]))]
            power = sum(w * e * e for w, e in zip(weights, reversed(seen["errors"])))
            miss = math.sqrt(power / sum(weights)) if weights else 0.0
            self._stress = min(1.0, max(0.0, miss - 1))          # full when misses are twice what was expected
        spent = 0.0
        if self.limits.get("max_cost") and seen["cost"] is not None:
            spent = min(1.0, seen["cost"] / self.limits["max_cost"])
        return dict(urgency=urgency, stress=self._stress, doubt=seen["doubt"] or 0.0, spent=spent)

    def _targets(self, seen):
        pressures = self._pressures(seen)
        return {k: max(LOW[k], min(HIGH[k], sum(g * pressures[p] for p, g in self._gains[k].items()))) for k in KNOBS}

    # --- check for overshoot ----------------------------------------------
    def _move(self, knob, target, elapsed, seen):
        """Tighten fast, loosen slowly, and loosen ever less while the knob keeps turning round."""
        gap = target - self._knobs[knob]
        heading = (gap > DEADBAND) - (gap < -DEADBAND)
        if heading and heading == -self._heading[knob]:
            self._damp[knob] *= REVERSAL
        else:
            self._damp[knob] = min(1.0, self._damp[knob] + RECOVERY * elapsed)
        if not heading:
            return
        self._heading[knob] = heading
        rate = self._gains["rate"]
        missing = {k for k, v in seen.items() if v is None and k not in ("tries", "unsure", "turns")}     # these only serve their limits
        if knob == "effort":
            if ("cost" in missing) if heading > 0 else missing & {"doubt", "errors"}:
                return
            share = rate["rise"] if heading > 0 else rate["decay"]
            damped = True
        else:
            loosening = heading == (-1 if knob == "caution" else 1)
            if loosening and missing:
                return
            share, damped = (rate["decay"], True) if loosening else (rate["rise"], False)
        step = 1 - (1 - share) ** elapsed        # below 1, so a knob can never pass its target
        self._knobs[knob] += gap * step * (self._damp[knob] if damped else 1.0)
