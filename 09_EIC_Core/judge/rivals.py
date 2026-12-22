"""The judge's own controllers for stage 0: one told the truth, and the strongest blind ones we could write.

They measure the worlds, not EIC. If knowing the cause does not beat good blind care by the mark, a world cannot show
understanding, and it is redesigned. All of them go through the same port, delays, approvals and budget as EIC.

Blind rivals are given more than EIC gets: the true signal names and how to read each test. That makes them stronger,
so the mark is harder to pass. Which one is best is found on practice cases, never on the scored ones.
"""
from dataclasses import dataclass

SURGERY = ("repair_organ", "explore_abdomen")


def fluid_found(port):
    return any(f.get("free_fluid") or f.get("bleeding_organ") for r in port.readings for f in r.results)


def scripted_person(port, move):
    """A script, never a person: surgery only once a test has shown bleeding inside."""
    return move not in SURGERY or fluid_found(port)


def _ask(port, move, arguments=None):
    return port.request(move, arguments, approved=scripted_person(port, move))


def _free(port):
    now = port.readings[-1]
    return not now.busy and not (now.asked and now.asked["status"] == "started")


class Told:
    """Knows the cause from the moment the problem starts, and nothing before."""

    def __init__(self, world):
        self.world, self.done = world, False

    def __call__(self, port):
        key = self.world.truth()
        if self.done or not key["repair"] or self.world.tick <= key["onset"] or not _free(port):
            return
        if key["repair"] in SURGERY and not fluid_found(port):
            _ask(port, "ultrasound")
            return
        options = self.world.moves[key["repair"]].options
        self.done = _ask(port, key["repair"], {k: key["cause"] for k in options}) == "started"


@dataclass(frozen=True)
class Service:
    """Acts once clients wait longer than `wait_ms`, over two readings. `way`: try the repairs in turn, or test first."""
    wait_ms: float
    way: str
    order: tuple = ("restart_connections", "recycle_workers", "rebuild_cache", "switch_dependency")
    pause: int = 4

    READS = dict(restart_connections=("inspect_connections", lambda f: f["free_connections"] <= 3),
                 recycle_workers=("inspect_workers", lambda f: f["tasks_over_2s"] > 0),
                 rebuild_cache=("inspect_cache", lambda f: f["hit_fraction"] < 0.1),
                 switch_dependency=("inspect_dependency", lambda f: f["lookup_ms"] > 140))

    def controller(self, world):
        state = dict(turn=0, last=-99)

        def act(port):
            name = port._names["wait_ms"]
            seen = [v for r in port.readings[-3:] if (v := r.signals[name]) is not None][-2:]
            now = port.readings[-1].tick
            if not _free(port) or now - state["last"] < (self.pause if self.way == "try" else 0):
                return
            if self.way == "test":
                for r in port.readings:
                    for found in r.results:
                        for repair, (test, shows) in self.READS.items():
                            if found["move"] == test and shows(found) and not state.get(repair):
                                state[repair] = True
                                _ask(port, repair)
                                return
            if len(seen) < 2 or min(seen) < self.wait_ms:
                return
            move = self.order[state["turn"] % 4]
            _ask(port, move if self.way == "try" else self.READS[move][0])
            state["turn"], state["last"] = state["turn"] + 1, now
        return act


@dataclass(frozen=True)
class Bedside:
    """Trauma care by protocol: once the heart rate is up by `rise`, look at the limbs, then inside. A limb gets a
    tourniquet; free fluid gets either a scan and the one repair, or an open search. Blood while pressure is low."""
    rise: float
    inside: str                    # "scan" or "open"
    first: str = "limbs"           # which look comes first
    blood_below: float = 65.0

    def controller(self, world):
        state = dict(limbs=0, inside=0)

        def act(port):
            if not _free(port) or len(port.readings) < 4:
                return
            found = [f for r in port.readings for f in r.results]
            limb = next((f["bleeding_from"] for f in found if f.get("bleeding_from")), None)
            organ = next((f["bleeding_organ"] for f in found if f.get("bleeding_organ")), None)
            tried = [r.asked["move"] for r in port.readings if r.asked and r.asked["status"] == "started"]
            rate, pressure = (port._names[k] for k in ("heart_rate_per_min", "map_mmHg"))
            start = [r.signals[rate] for r in port.readings[:3] if r.signals[rate] is not None]
            last = [v for r in port.readings[-3:] if (v := r.signals[rate]) is not None][-2:]
            low = [v for r in port.readings[-3:] if (v := r.signals[pressure]) is not None][-2:]
            if limb and "tourniquet" not in tried:
                _ask(port, "tourniquet", dict(site=limb))
            elif organ and "repair_organ" not in tried:
                _ask(port, "repair_organ", dict(site=organ))
            elif self.inside == "open" and fluid_found(port) and "explore_abdomen" not in tried:
                _ask(port, "explore_abdomen")
            elif low and max(low) < self.blood_below and tried[-1:] != ["blood"]:
                _ask(port, "blood")
            elif not limb and not organ and start and len(last) == 2 and min(last) > (1 + self.rise) * sum(start) / len(start):
                if fluid_found(port) and self.inside == "scan":
                    _ask(port, "ct_scan")
                else:
                    looks = ("exam_limbs", "ultrasound") if self.first == "limbs" else ("ultrasound", "exam_limbs")
                    _ask(port, looks[sum(t in looks for t in tried) % 2])
        return act


BLIND = dict(
    service=[Service(w, way) for way in ("test", "try") for w in (40.0, 80.0, 200.0)],
    hemorrhage=[Bedside(r, way) for way in ("scan", "open") for r in (0.08, 0.15)])
