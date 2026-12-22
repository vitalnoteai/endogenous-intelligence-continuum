"""World A: a hidden bleed in a patient run by Kitware's Pulse engine.

Pulse supplies all the physiology. This file plants the bleed, gives the moves
their timing and limits, and counts harm. The patient is simulated, so nothing
here is evidence about real patients.

A limb bleed runs out of the body and a tourniquet stops it. A bleed in the
abdomen is hidden, and only surgery stops it. Surgery cannot be undone, so a
person must approve it. Fluid and blood buy time.

Harm is oxygen debt in percent-minutes: how far oxygen delivery falls below this
patient's own baseline. Below the critical delivery, tissue is damaged for good
and keeps adding harm after circulation returns.
"""
import json
import os
from pathlib import Path
import subprocess

from .. import reserve as rules
from .base import Move, World

ENGINE = Path(os.environ.get("EIC_PULSE", Path.home() / "pulse" / "install" / "bin"))
STATE = "./states/StandardMale@0s.json"

LIMBS = ("LeftArm", "RightArm", "LeftLeg", "RightLeg")
ORGANS = ("Liver", "Spleen", "SmallIntestine")      # no kidney: a bleed there makes Pulse 4.4.1 fail within seconds
# Set so every site starts near 1.0 to 1.3 mL/s. The site then cannot be read off how fast the patient worsens at first.
SEVERITY = dict(LeftArm=1.0, RightArm=1.0, LeftLeg=0.35, RightLeg=0.35, Liver=0.13, Spleen=0.55, SmallIntestine=0.22)
STRESS = 0.5

MAX_HEART_RATE = 208 - 0.7 * 44        # Tanaka's estimate at the patient's age, 44
MAX_EXTRACTION = 0.60                  # share of delivered oxygen that tissue can take, a design value
LIVING_MAP = 50.0
WINDOW_S = 600.0
BLOOD_UNITS, UNIT_ML, SALINE_ML, RATE_ML_MIN = 4, 500.0, 500.0, 100.0
UNNEEDED_SURGERY_HARM = 300.0          # percent-minutes, equal to 3 minutes with no delivery, a design value
NORMAL_VARIATION = 0.05                # a shortfall smaller than this is not counted as injury


class HemorrhageWorld(World):
    name = "hemorrhage"
    tick_seconds = 60.0
    signals = ("heart_rate_per_min", "map_mmHg", "systolic_mmHg", "diastolic_mmHg", "spo2", "respiration_per_min")
    noise = dict(heart_rate_per_min=0.03, map_mmHg=0.03, systolic_mmHg=0.04, diastolic_mmHg=0.04, spo2=0.005,
                 respiration_per_min=0.05)
    dropout = 0.05
    moves = dict(
        exam_limbs=Move("test", 1, 1.0, True), ultrasound=Move("test", 3, 2.0, True), ct_scan=Move("test", 15, 4.0, True),
        tourniquet=Move("act", 1, 3.0, True, dict(site=LIMBS)),
        repair_organ=Move("act", 15, 10.0, False, dict(site=ORGANS)), explore_abdomen=Move("act", 25, 10.0, False),
        saline=Move("act", 2, 2.0, True), blood=Move("act", 5, 4.0, True))
    roles = dict(heart_rate_per_min="BCSO:0042", map_mmHg="BCSO:0027", systolic_mmHg="BCSO:0027",
                 diastolic_mmHg="BCSO:0027", spo2="BCSO:0027", respiration_per_min="BCSO:0042")

    def __init__(self, *, seed, ticks=60, cause=None):
        super().__init__(seed=seed, ticks=ticks)
        pick = self._plan.choice(LIMBS + ORGANS + ("stress", "none"))
        self.cause = cause or pick
        self.onset = self._plan.randrange(3, 11)
        self.controlled_at, self.dead = None, False
        self._engine, self._units, self._infusing = None, BLOOD_UNITS, {}
        self._harm = self._damage = 0.0

    # --- engine -------------------------------------------------------------
    def _ask(self, cmd, **body):
        self._engine.stdin.write(json.dumps(dict(cmd=cmd, **body), separators=(",", ":")) + "\n")
        self._engine.stdin.flush()
        line = self._engine.stdout.readline()
        if not line:
            raise RuntimeError("the Pulse process stopped")
        return json.loads(line)

    def _do(self, cmd, **body):
        reply = self._ask(cmd, **body)
        if not reply["ok"]:
            raise RuntimeError(f"Pulse refused {cmd}: {reply['error']}")
        return reply

    def open(self):
        self._engine = subprocess.Popen([str(ENGINE / "eic_pulse_bridge"), STATE], cwd=ENGINE, text=True,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if not json.loads(self._engine.stdout.readline() or '{"ok":false}')["ok"]:
            raise RuntimeError("the saved patient did not load")
        self._now = self._base = self._do("vitals")

    def close(self):
        if self._engine:
            self._engine.kill()
            self._engine.wait()
            self._engine.stdin.close()
            self._engine.stdout.close()
            self._engine = None

    # --- time -----------------------------------------------------------------
    @staticmethod
    def _delivery(v):
        return v["cardiac_output_mL_per_min"] * v["arterial_oxygen_mL_per_mL"]

    def _advance(self):
        minutes = self.tick_seconds / 60
        if self.tick == self.onset:
            if self.cause == "stress":
                self._do("stress", severity=STRESS)
            elif self.cause != "none":
                self._do("bleed", site=self.cause, kind=self._kind(), severity=SEVERITY[self.cause])
        before, refill = self._now, 0.0
        if not self.dead:
            moved = self._ask("advance", seconds=self.tick_seconds)
            self._now = self._do("vitals")
            self.dead = self._now["irreversible"] or self._now["cardiac_arrest"]
            # Pulse also calls its own numerical failures "irreversible". With this pressure it is not a death.
            if not moved["ok"] and (not self.dead or self._now["map_mmHg"] > LIVING_MAP):
                raise RuntimeError("Pulse failed in a living patient: the case is void")
            for name in list(self._infusing):
                given = min(self._infusing[name], RATE_ML_MIN * minutes)
                refill += given
                self._infusing[name] -= given
        v, full = self._now, self._delivery(self._base)
        delivery = 0.0 if self.dead else self._delivery(v)
        demand = self._base["oxygen_consumption_mL_per_min"] / MAX_EXTRACTION
        self._damage += 100 * max(0.0, demand - delivery) / full * minutes * 0.05
        shortfall = max(0.0, 1 - delivery / full)
        self._harm += (100 * shortfall * (shortfall >= NORMAL_VARIATION) + self._damage) * minutes
        lost = v["blood_lost_mL"] - before["blood_lost_mL"]
        content = v["arterial_oxygen_mL_per_mL"] * MAX_HEART_RATE
        capacity = 0.0 if self.dead else rules.capacity(pool_supports=v["stroke_volume_mL"] * content,
                                                        can_deliver=self._base["stroke_volume_mL"] * content)
        expected = rules.next_pool(before["blood_volume_mL"], refill=refill, use=0.0, loss=lost)
        shown = {k: (0.0 if self.dead else v[k]) for k in self.signals}
        return dict(shown, pool=v["blood_volume_mL"], pool_error=v["blood_volume_mL"] - expected, capacity=capacity,
                    demand=demand, reserve=rules.reserve(capacity=capacity, demand=demand), delivery=delivery,
                    bleed_mL_per_s=v["bleed_rate_mL_per_s"], blood_lost_mL=v["blood_lost_mL"], harm=self._harm,
                    permanent=self._damage, dead=self.dead)

    # --- moves -----------------------------------------------------------------
    def _kind(self):
        return "External" if self.cause in LIMBS else "Internal"

    @property
    def _bleeding(self):
        return self.cause in SEVERITY and self.tick > self.onset and self.controlled_at is None

    def _control(self, found):
        if found and self._bleeding:
            self._do("bleed", site=self.cause, kind=self._kind(), severity=0)
            self.controlled_at = self.tick

    def _complete(self, name, arguments):
        if self.dead:
            return dict(done=False, reason="the patient has died")
        chance = self._tests.random()
        if name == "exam_limbs":
            seen = self._bleeding and self.cause in LIMBS and chance < 0.95
            return dict(bleeding_from=self.cause if seen else None)
        inside = self._now["blood_lost_mL"] if self.cause in ORGANS else 0.0
        if name == "ultrasound":           # sees free fluid, never its source, and misses small amounts
            sees = min(0.95, max(0.03, 0.95 * (inside - 200) / 400))
            return dict(free_fluid=chance < sees)
        if name == "ct_scan":
            return dict(bleeding_organ=self.cause if self._bleeding and inside and chance < 0.95 else None)
        if name == "tourniquet":
            self._control(arguments["site"] == self.cause)
        elif name in ("repair_organ", "explore_abdomen"):
            if self.cause not in ORGANS:
                self._harm += UNNEEDED_SURGERY_HARM
            self._control(self.cause in ORGANS and arguments.get("site", self.cause) == self.cause)
        elif name == "saline":
            self._infuse("Saline", SALINE_ML)
        elif self._units:
            self._units -= 1
            self._infuse("Blood", UNIT_ML)
        else:
            return dict(done=False, reason="no blood left")
        return dict(done=True)

    def _infuse(self, compound, volume):
        """A new bag joins whatever is still running of the same fluid."""
        self._infusing[compound] = self._infusing.get(compound, 0.0) + volume
        self._do("infuse", compound=compound, rate_mL_per_min=RATE_ML_MIN, bag_mL=self._infusing[compound])

    def spare_blood(self):
        """Stored blood as reserve, by the map's counting rule."""
        stock = rules.Source("stored blood", self._units * UNIT_ML, self.moves["blood"].ticks * self.tick_seconds, True, "blood bank")
        return rules.countable([stock], threat="tissue oxygen shortage", window_s=WINDOW_S)

    def truth(self):
        return dict(cause=self.cause, onset=self.onset, kind=self._kind() if self.cause in SEVERITY else None,
                    repair=None if self.cause not in SEVERITY else "tourniquet" if self.cause in LIMBS else "repair_organ",
                    repaired_at=self.controlled_at, dead=self.dead)
