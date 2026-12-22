"""An artificial system that goes by the clock, as something outside EIC. Never used for a score.

EIC reaches it in two ways only: a port that carries out one move at a time, and a feed that says what its sensors and its
own log of moves say. It does not wait for EIC: when the clock has gone on, so has the system.
"""
from datetime import datetime, timedelta, timezone

from eic import permissions
from eic.cases import Blinded
from eic.foundation.shadow import FINISHED, STARTED, Numeric, Same

ACTION, SYSTEM, MOVES = "move", "system", "moves"


class Live:
    name, sure = "live", True          # it can prove that a move was not made: its own log says so

    def __init__(self, world, seed, start):
        """`start`: the clock, in seconds, at which its first tick begins to run."""
        self.world, self.start, self.now = world, start, start
        self.port = Blinded(world, seed=seed)
        self.said, self.under_way, self.made = [], None, {}

    def _at(self, tick):
        return (datetime.fromtimestamp(self.start, timezone.utc) + timedelta(seconds=tick * self.world.tick_seconds)).isoformat()

    def _say(self, tick, entity, field, value, operation=None):
        n = len(self.said)
        self.said.append(dict(event_id=f"e{n}", sequence=n, entity=entity, field=field, value=value, unit="", event_time_utc=self._at(tick),
                              clock_error=0.0, valid_interval=(self._at(tick), None), quality="missing" if value is None else "good",
                              evidence_id=f"tick {tick}", operation_id=operation))

    def clock(self):
        return self.now

    def sleep(self, seconds):
        """Time goes by, and the system with it."""
        self.now += seconds
        while not self.world.over and self.now >= self.start + (self.world.tick + 1) * self.world.tick_seconds:
            self.world.step()
            reading = self.port.read()
            for signal, value in sorted(reading.signals.items()):
                self._say(reading.tick, SYSTEM, signal, value)
            for result in reading.results:
                self._say(reading.tick, MOVES, FINISHED, result, self.under_way)

    # ---- the port

    def send(self, key, target, body):
        said = self.port.request(target, body["with"], approved=True)            # a yes was the grant's to give
        if said != "started":
            raise PermissionError(said)
        self.under_way, self.made[key] = key, body
        self._say(self.world.tick, MOVES, STARTED, dict(move=target, arguments=body["with"]), key)
        return dict(started=self.world.tick)

    def look(self, key, target):
        return self.made.get(key)

    # ---- the feed

    def read(self, after, missing):
        return [e for e in self.said if e["sequence"] > after or e["sequence"] in missing]

    # ---- its numeric adviser

    def adviser(self, controller, watch=None):
        """The numeric controller on this system's events, for `EIC.attend`. `watch`: the signal by which a move is judged."""
        brief = self.port.brief()
        same = [Same(m, tuple(sorted(a.items())), ACTION, m, {"with": a}) for m, a in permissions.every_move(brief)]
        return lambda log: Numeric(controller, log, {s: (SYSTEM, s) for s in brief["signals"]}, self._at(0), brief, same, MOVES,
                                   watch and (SYSTEM, watch))
