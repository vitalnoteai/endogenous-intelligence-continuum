"""What was seen, from every source, in one form that is never changed afterwards.

When something happened and when EIC heard of it are two times. The first orders the world. The second says what EIC
could know when it chose. So a late or corrected reading is added beside the old one, the picture is worked out again
from the readings, and only what rested on a part of the picture that is now different falls. What was known at an
earlier choice can still be read, because nothing was overwritten.

A reading that is missing, doubted or contradicted leaves its place unknown. It is never filled in. A forecast is not a
reading: only a source the owner named can add one.
"""
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta
import hashlib
import json
import math

from .elapsed import Unmeasured, exact, instant
from .record import Stale

GOOD, SUSPECT, BAD, MISSING = "good", "suspect", "bad", "missing"
CLOCK = "clock offset"          # field: how many seconds the clock of the source named as entity is ahead
NEW, LATE, CORRECTION, DUPLICATE, DISPUTED = "new", "late", "correction", "duplicate", "disputed"
KNOWN, UNSEEN, STALE, CONFLICT = "known", "never seen", "too old", "conflict"
SECONDS = {"s": 1, "ms": exact("0.001"), "min": 60, "h": 3600}


@dataclass(frozen=True)
class Event:
    """One thing one source said once. Times are UTC, with the offset they were given in kept beside them."""
    case: str
    revision: int                 # the revision of the case it was sent for
    event_id: str
    source: str
    sequence: int                 # the source's own count
    entity: str
    field: str
    value: object                 # None only when quality is "missing"
    unit: str
    event_time_utc: str
    received_utc: str
    clock_error: float            # seconds the source's clock may be off, either way
    valid_interval: tuple         # (from, to); a `to` of None means until the next reading
    quality: str
    evidence_id: str
    operation_id: object = None   # the effect it belongs to, if the source says so
    offset: str = "+00:00"

    @property
    def place(self):
        return self.entity, self.field


def event(**said):
    """An Event from what a source sent, or a ValueError that says what is wrong with it. Nothing is filled in."""
    for name in ("event_id", "source", "entity", "field", "evidence_id", "case"):
        if not isinstance(said.get(name), str) or not said[name]:
            raise ValueError(f"no {name}")
    for name in ("revision", "sequence"):
        if type(said.get(name)) is not int or said[name] < 0:
            raise ValueError(f"no {name}")
    value, quality, error = said.get("value"), said.get("quality"), said.get("clock_error")
    if quality not in (GOOD, SUSPECT, BAD, MISSING) or (value is None) != (quality == MISSING):
        raise ValueError("a reading has a value and a quality, and one that is missing has no value")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("not a finite number")
    if not isinstance(said.get("unit"), str):
        raise ValueError("no unit; one without a dimension is written as an empty text")
    if isinstance(error, bool) or not isinstance(error, (int, float)) or not 0 <= error < math.inf:
        raise ValueError("it is not said how far the clock can be off")
    try:
        when = datetime.fromisoformat(said["event_time_utc"])
        since, to = said["valid_interval"]
        times = dict(event_time_utc=_text(when), received_utc=_text(said["received_utc"]),
                     valid_interval=(_text(since), None if to is None else _text(to)))
    except (KeyError, TypeError, Unmeasured) as e:
        raise ValueError(f"a time is missing or names no zone: {e}") from e
    if to is not None and instant(to) < instant(since):
        raise ValueError("valid until before it was valid")
    return Event(**{**said, **times, "offset": said.get("offset") or when.strftime("%z") or "+00:00"})


def _text(when):
    return instant(when).isoformat(timespec="microseconds")


@dataclass(frozen=True)
class Seen:
    """What can be said of one entry: a value in its base unit, or why there is none."""
    status: str
    value: object = None
    unit: str = ""
    when: object = None
    events: tuple = ()

    @property
    def known(self):
        return self.status == KNOWN


@dataclass(frozen=True)
class Taken:
    """What became of an event: which sort it was, the entries whose picture changed, and the choices to look at again."""
    sort: str
    changed: tuple = ()
    revisit: tuple = ()


class Log:
    """The events of one case, and the picture worked out from them."""

    def __init__(self, case, sources, units=None, near=None):
        """sources: the names that may add readings. units: unit -> (base unit, how many of it). near: field -> the
        difference between two sources, in the base unit, that is no contradiction."""
        self.case, self.sources = case, frozenset(sources)
        self.units, self.near = {**{u: ("s", n) for u, n in SECONDS.items()}, **(units or {})}, near or {}
        self._held = None

    # ---- adding

    def take(self, e, expected=None):
        """Add one event, once. `expected`: the revision the sender of this call last read."""
        if e.case != self.case.id or e.source not in self.sources:
            raise PermissionError("not a source of this case")
        with self.case.record.together():
            if expected is not None and expected != self.case.rev:
                raise Stale(self.case.id)
            if e.revision > self.case.rev:
                raise ValueError("it is for a revision that does not exist yet")
            held = self.events()
            twin = next((x for _, x in held if (x.source, x.event_id) == (e.source, e.event_id)), None)
            if twin and _same(twin, e):
                return Taken(DUPLICATE)
            known = [d for _, d in self._disputes() if _same(d, e)]
            if known:
                return Taken(DUPLICATE)
            other = twin or next((x for _, x in held if (x.source, x.sequence) == (e.source, e.sequence)), None)
            before = {p: self._line(p) for p in self._touched(e)}
            if other:                                     # one name for two different things: neither can be believed
                before |= {p: self._line(p) for p in self._touched(other)}
                self.case.learn(f"disputed:{e.source}:{e.sequence}:{len(self._disputes())}", asdict(e), "measured", e.source)
                sort = DISPUTED
            else:
                same = [x for _, x in held if x.place == e.place]
                sort = CORRECTION if any(x.source == e.source and x.event_time_utc == e.event_time_utc for x in same) else \
                    LATE if any(x.event_time_utc > e.event_time_utc for x in same) else NEW
                self.case.learn(f"event:{e.source}:{e.event_id}", asdict(e), "measured", e.source)
            changed = tuple(p for p, was in before.items() if self._line(p) != was)
            for place in changed:
                self._project(place)
            return Taken(sort, changed, self._revisit(changed, e))

    def _touched(self, e):
        """A reading touches its own entry. A word on a source's clock touches everything that source said."""
        places = [e.place]
        if e.field == CLOCK:
            places += [x.place for _, x in self.events() if x.source == e.entity]
        return dict.fromkeys(places)

    def _project(self, place):
        """The claims that later work rests on. One that comes out the same keeps standing, with all that rests on it."""
        name, now = "{}.{}".format(*place), self.see(*place)
        ids = [f"event:{x.source}:{x.event_id}" for x in now.events]
        course = hashlib.sha256(json.dumps(self._line(place)).encode()).hexdigest()[:20]
        self.case.learn(f"series:{name}", dict(course=course), "measured", "events", ids)
        if now.known:
            self.case.learn(f"now:{name}", dict(value=now.value, unit=now.unit), "measured", "events", ids)
        else:
            self.case.withdraw(f"now:{name}", now.status)

    # ---- reading

    def events(self):
        """[(place in the order of arrival, Event)]."""
        return self._all()[0]

    def _disputes(self):
        return self._all()[1]

    def _all(self):
        rev = self.case.rev
        if self._held is None or self._held[0] != rev:
            found = {"event": [], "disputed": []}
            for c in self.case.claims():
                sort = c.name.partition(":")[0]
                if sort in found and isinstance(c.value, dict) and "event_id" in c.value:
                    found[sort].append((c.id, Event(**{**c.value, "valid_interval": tuple(c.value["valid_interval"])})))
            self._held = rev, (found["event"], found["disputed"])
        return self._held[1]

    def in_order(self, place, known_by=None):
        """[(corrected time, Event)] for one entry, in the order in which things happened. The latest word of a source on
        one moment replaces its earlier ones. One whose name was used twice is kept as doubted."""
        heard = lambda i, e: known_by is None or (i <= known_by if type(known_by) is int else instant(e.received_utc) <= instant(known_by))
        mine = [e for i, e in self.events() if heard(i, e)]
        disputes = [d for i, d in self._disputes() if heard(i, d)]
        doubted = {(d.source, d.sequence) for d in disputes}, {(d.source, d.event_id) for d in disputes}
        unsure = lambda e: (e.source, e.sequence) in doubted[0] or (e.source, e.event_id) in doubted[1]
        clocks = [replace(e, quality=SUSPECT) if unsure(e) else e for e in mine if e.field == CLOCK and e.quality == GOOD]
        latest = {}
        for e in (e for e in mine if e.place == place):
            word = self._word(e, clocks)
            if unsure(e) or word and word.quality != GOOD:      # when it happened is as doubtful as the word on its clock
                e = replace(e, quality=SUSPECT)
            if instant(e.event_time_utc) > instant(e.received_utc) + timedelta(seconds=e.clock_error) and e.field != CLOCK and \
                    self._offset(e, clocks) is None:
                e = replace(e, quality=SUSPECT)           # it was heard of before it happened: that clock is wrong
            key = e.source, e.event_time_utc
            if key not in latest or e.sequence > latest[key].sequence:
                latest[key] = e
        return sorted(((instant(e.event_time_utc) - timedelta(seconds=self._offset(e, clocks) or 0), e) for e in latest.values()),
                      key=lambda x: (x[0], x[1].source, x[1].sequence))

    def _word(self, e, clocks):
        """The latest word on this source's clock as it was then, or None."""
        said = [c for c in clocks if c.entity == e.source and instant(c.valid_interval[0]) <= instant(e.event_time_utc)
                and (c.valid_interval[1] is None or instant(e.event_time_utc) <= instant(c.valid_interval[1]))]
        return max(said, key=lambda c: (c.received_utc, c.sequence), default=None)

    def _offset(self, e, clocks):
        """Seconds this source's clock was ahead then, or None if nobody said so soundly."""
        last = self._word(e, clocks)
        return float(exact(last.value) * self.units[last.unit][1]) if last and last.quality == GOOD and last.unit in SECONDS else None

    def base(self, e):
        """(value, unit) in the base unit. A unit nobody declared stays as it is and compares with nothing else."""
        if e.unit in self.units and isinstance(e.value, (int, float)) and not isinstance(e.value, bool):
            unit, size = self.units[e.unit]
            return float(exact(e.value) * exact(size)), unit
        return e.value, e.unit

    def see(self, entity, field, at=None, known_by=None):
        """What this entry was at a moment (now, if none is given), from what had been heard by `known_by`."""
        rows = [(t, e) for t, e in self.in_order((entity, field), known_by) if at is None or t <= instant(at)]
        if not rows:
            return Seen(UNSEEN)
        end, last = rows[-1]
        group = [e for t, e in rows if t + timedelta(seconds=e.clock_error) >= end - timedelta(seconds=last.clock_error)]
        newest = {}
        for e in group:                                   # of one source only its latest word on this moment
            newest[e.source] = e
        told, ids = [e for e in newest.values() if e.quality == GOOD], tuple(newest.values())
        if not told:
            return Seen(MISSING if last.quality == MISSING else "doubted", when=end, events=ids)
        # One sound source is enough: a doubted or silent one beside it takes nothing away.
        values = [self.base(e) for e in told]
        if any(not self._agree(field, values[0], v) for v in values[1:]):
            return Seen(CONFLICT, when=end, events=ids)
        until = [instant(e.valid_interval[1]) for e in told if e.valid_interval[1]]
        if at is not None and until and instant(at) > max(until) and len(until) == len(told):
            return Seen(STALE, when=end, events=ids)
        value, unit = self.base(told[-1])
        return Seen(KNOWN, value, unit, end, ids)

    def _agree(self, field, a, b):
        if a[1] != b[1]:
            return False
        numbers = all(isinstance(x[0], (int, float)) and not isinstance(x[0], bool) for x in (a, b))
        return abs(a[0] - b[0]) <= self.near.get(field, 0) if numbers else a[0] == b[0]

    def _line(self, place):
        """The whole course of one entry as plain data."""
        return [[t.isoformat(), e.source, *self.base(e), e.quality] for t, e in self.in_order(place)]

    def gaps(self, source):
        """Numbers a source skipped. Something was sent and never came; what it said is not known."""
        have = {e.sequence for _, e in [*self.events(), *self._disputes()] if e.source == source}
        return [n for n in range(min(have, default=0), max(have, default=0)) if n not in have]

    def account(self):
        """{source: how much came, how late, and what did not}. A missing reading is counted as missing and enters no average."""
        out = {}
        for source in sorted(self.sources):
            mine = [e for _, e in self.events() if e.source == source]
            late = [(instant(e.received_utc) - instant(e.event_time_utc)).total_seconds() for e in mine]
            out[source] = dict(heard=len(mine), usable=sum(e.quality == GOOD for e in mine), never_came=self.gaps(source),
                               disputed=sum(d.source == source for _, d in self._disputes()), longest_delay=max(late, default=None))
        return out

    # ---- what was known at a choice

    def cutoff(self):
        """The last thing heard so far, to be kept with a choice."""
        return max((i for i, _ in [*self.events(), *self._disputes()]), default=0)

    def remember(self, choice, places, at):
        """Keep what a choice was made on. This is history: a later reading adds a word to it and changes nothing in it."""
        cut = self.cutoff()
        knew = [dict(entity=n, field=f, **_plain(self.see(n, f, at, cut))) for n, f in places]
        self.case.learn(f"knew:{choice}", dict(at=_text(at), cutoff=cut, knew=knew), "inferred", "EIC")

    def _revisit(self, changed, e):
        """Choices that rested on something now known to have been otherwise at the time."""
        out = []
        for c in self.case.claims():
            if not c.name.startswith("knew:"):
                continue
            for k in c.value["knew"]:
                if (k["entity"], k["field"]) in changed:
                    now = _plain(self.see(k["entity"], k["field"], c.value["at"]))
                    choice = c.name.partition(":")[2]
                    name = f"revisit:{choice}:{k['entity']}.{k['field']}"
                    last = self.case.value(name, dict(was=k))["was"]          # what was last taken to have been so
                    if any(now[x] != last[x] for x in ("status", "value", "unit")):
                        self.case.learn(name, dict(knew=k, was=now, heard=e.event_id), "inferred", "EIC")
                        out.append(choice)
        return tuple(dict.fromkeys(out))


def _plain(seen):
    return dict(status=seen.status, value=seen.value, unit=seen.unit, when=seen.when and seen.when.isoformat())


def _same(a, b):
    """The same thing said again. It may arrive a second time later, so the time of arrival does not count."""
    return json.dumps(asdict(replace(a, received_utc="")), sort_keys=True) == json.dumps(asdict(replace(b, received_utc="")), sort_keys=True)
