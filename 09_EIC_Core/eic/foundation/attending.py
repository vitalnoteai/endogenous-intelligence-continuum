"""Staying with a case while time goes by.

Everything else here answers when it is asked. This is what asks: it takes in what the sources say, looks at every
outcome that is due, thinks again if anything has changed, makes at most one step, and works out when it next has to
look even if nobody says anything. A paused or stopped case makes no new step, but what is still owed for earlier ones
is followed up all the same.

It keeps nothing of its own that matters. What was heard, chosen, sent and owed is in the record, so another process
can go on from there after a crash, and a duty held by one that died comes free when its lease runs out.
"""
from dataclasses import dataclass
from datetime import timedelta
import json
import time

from .coordinate import CHOSEN
from .elapsed import instant
from .events import event

FAR = timedelta(days=1)          # nothing is allowed, so only news can change the answer
SOON = 0.001                      # seconds: a duty is late only after the moment it was due


@dataclass(frozen=True)
class Turn:
    """What one look at the case came to."""
    at: str
    heard: int = 0                # readings that were new
    followed: tuple = ()          # (duty, whether it is settled, why not)
    choice: str = ""              # the choice this turn worked on, if any
    sent: object = None           # what became of it: a coordinate.Sent


class Attending:
    def __init__(self, coordinator, feeds=()):
        """feeds: the sources as something to read from. Each has a `name` and `read(after, missing)`, which gives what the
        source has said beyond its number `after`, and any of the numbers in `missing` that it can still give: the
        fields of an `events.Event`, without `case`, `revision` and `received_utc`. When EIC heard of it is EIC's to say."""
        self.one, self.feeds = coordinator, tuple(feeds)
        self.case, self.log = coordinator.case, coordinator.log
        self._thought = None                                # (revision, until when) of the last thought that led to no step

    # ---- one look

    def turn(self):
        at = self.one.now().isoformat()
        self.one.resume()                                   # first of all, what became of anything under way
        heard = sum(map(self._hear, self.feeds))
        followed = tuple((id, found.met, found.why) for id, found in self.one.follow_up().items())
        id, sent = self._step() if self.case.state == "open" and self.one.engines else ("", None)
        return Turn(at, heard, followed, id, sent)

    def _hear(self, feed):
        """Take in what one source has to say. One that fails or talks nonsense is on record and holds up none of the others."""
        held = [e for _, e in self.log.events() if e.source == feed.name]
        try:
            said = list(feed.read(max((e.sequence for e in held), default=-1), self.log.gaps(feed.name)))
        except Exception as e:
            self.case.learn(f"silent:{feed.name}", f"{type(e).__name__}: {e}", "measured", "attending")
            return 0
        self.case.withdraw(f"silent:{feed.name}", "it answers again")
        known, new = {e.event_id: e.revision for e in held}, 0
        for one in said:
            name = one.get("event_id") if isinstance(one, dict) else None
            try:
                e = event(**{**one, "source": feed.name, "case": self.case.id, "received_utc": self.one.now(),
                             "revision": known.get(name, self.case.rev)})      # the same word again belongs where it first did
                new += bool(self.log.take(e).changed)
            except (TypeError, ValueError) as wrong:
                self.case.learn(f"unreadable:{feed.name}:{name}", str(wrong), "measured", "attending")
        return new

    def _step(self):
        """Go on with the choice that is waiting to be made, or make a new one if there is reason to."""
        waiting = self._waiting()
        if waiting:
            sent = self.one.send(waiting["id"])
            if sent.state != "cancelled":
                return waiting["id"], sent
        if self._thought and self._thought[0] == self.case.rev and self.one.now() < self._thought[1]:
            return "", None                                 # nothing has happened that could change the answer
        id, choice = self.one.consider()
        chosen = choice.chosen
        if id and chosen and chosen.steps:
            self._thought = None
            return id, self.one.send(id)
        if id:
            self._thought = self.case.rev, instant(chosen.expires) if chosen else self.one.now() + FAR
        return id or "", None

    def _waiting(self):
        return self.one.db.execute('SELECT * FROM choices WHERE "case"=? AND state=? ORDER BY rev DESC', (self.case.id, CHOSEN)).fetchone()

    # ---- when to look again

    def wake(self):
        """The next moment at which there is something to do even if nobody says anything, or None."""
        now, moments = self.one.now(), []
        for d in self.one.duties.open(self.case):
            due = instant(d["due"]) + timedelta(seconds=SOON)
            if due > now:
                moments.append(due)
            elif d["held_by"] not in (None, self.one.who) and d["held_until"] > now.timestamp():
                moments.append(now + timedelta(seconds=d["held_until"] - now.timestamp()))      # another one is at it, or has died
        if self.case.state == "open":
            waiting = self._waiting()
            if waiting:
                start = instant(json.loads(waiting["step"])["start"][0])        # past it, only leave is missing: no moment is known
                moments.append(start if start > now else max(now, instant(waiting["expires"])))
            elif self._thought:
                moments.append(max(now, self._thought[1]))
        return min(moments, default=None)

    def over(self):
        """Nothing is left to do: the case is closed and nothing is owed for it."""
        return self.case.state in ("stopped", "done") and not self.one.duties.open(self.case)

    def run(self, seconds, every=1.0, sleep=time.sleep, stopped=None):
        """Stay with the case for so many seconds, looking at least `every` so often. Returns the turns in which something happened.

        It ends earlier only when nothing is left to do, or when `stopped()` is true. What is still owed then is in the record.
        """
        turns, end = [], self.one.now() + timedelta(seconds=seconds)
        while not (stopped and stopped()):
            turn = self.turn()
            if turn.heard or turn.followed or turn.sent:
                turns.append(turn)
            now = self.one.now()
            if now >= end or self.over():
                break
            wake = self.wake()
            rest = min(every, (end - now).total_seconds(), max(SOON, (wake - now).total_seconds()) if wake else every)
            sleep(rest)
        return turns
