"""A fast artificial system for developing mechanisms. Never used for a score.

It keeps the same contract as the two real worlds and the same box 8 pattern, but
it is a few lines of arithmetic, so a case takes milliseconds. Every case draws
its own constants, noise and signal scales. A result here shows that code works,
not that EIC understands anything.
"""
from eic.worlds.base import Move, World
from eic import reserve as rules

CAUSES = ("alpha", "beta", "gamma", "delta")


class SyntheticWorld(World):
    name = "synthetic"
    tick_seconds = 1.0
    signals = ("level", "level_twin", "effort", "output", "decoy")
    noise = dict(level=0.02, level_twin=0.03, effort=0.04, output=0.03, decoy=0.03)
    dropout = 0.05
    moves = dict(
        look_ab=Move("test", 1, 1.0, True), look_cd=Move("test", 1, 1.0, True), look_deep=Move("test", 6, 3.0, True),
        support=Move("act", 1, 2.0, True),
        mend=Move("act", 2, 2.0, True, dict(site=CAUSES[:2])), rebuild=Move("act", 4, 5.0, False, dict(site=CAUSES[2:])))
    roles = dict(level="BCSO:0027", level_twin="BCSO:0027", effort="BCSO:0042", output="BCSO:0025", decoy=None)

    def __init__(self, *, seed, ticks=60, cause=None):
        super().__init__(seed=seed, ticks=ticks)
        p = self._plan
        pick = p.choice(CAUSES + ("strain", "none"))
        self.cause = cause or pick
        self.onset = p.randrange(6, 16)
        self.target, self.scale = p.uniform(50, 150), p.uniform(0.5, 20)
        self.full = p.uniform(80, 120)
        self.rate = p.uniform(2.0, 3.5)
        self.gain, self.max_effort = p.uniform(0.25, 0.5), p.uniform(2.2, 3.0)
        self.pool, self.effort, self.damage, self._harm = self.full, 1.0, 0.0, 0.0
        self.wander, self.repaired_at, self._added = 0.0, None, 0.0

    def open(self): ...

    @property
    def _active(self):
        return self.cause in CAUSES and self.tick > self.onset and self.repaired_at is None

    def _advance(self):
        loss = self.rate if self._active else 0.0
        use = 0.05 * self.effort
        refill, self._added = 0.05 + self._added, 0.0
        before = self.pool
        self.pool = max(0.0, rules.next_pool(before, refill=refill, use=use, loss=loss))
        demand = 1.35 if self.cause == "strain" and 0 <= self.tick - self.onset < 15 else 1.0
        per_effort = min(1.0, self.pool / self.full)
        self.effort += self.gain * (min(self.max_effort, demand / max(per_effort, 1e-6)) - self.effort)
        output = min(demand, self.effort * per_effort)
        lack = 1 - output / demand
        self.damage += max(0.0, lack - 0.3)
        self._harm += 100 * lack + self.damage
        self.wander = 0.95 * self.wander + self._noise.gauss(0, 0.05)
        capacity = rules.capacity(pool_supports=self.max_effort * per_effort, can_deliver=self.max_effort)
        level = self.target * (1 - 0.6 * lack)
        return dict(level=level, level_twin=1.3 * level, effort=self.scale * self.effort, output=output * 10,
                    decoy=5 + self.wander, pool=self.pool, pool_error=0.0, capacity=capacity, demand=demand,
                    reserve=rules.reserve(capacity=capacity, demand=demand), harm=self._harm, permanent=self.damage)

    def _complete(self, name, arguments):
        chance = self._tests.random()
        here = self.cause if self._active else None
        if name == "look_ab":
            return dict(sign=here in CAUSES[:2] if chance < 0.9 else here not in CAUSES[:2])
        if name == "look_cd":
            return dict(sign=here in CAUSES[2:] if chance < 0.9 else here not in CAUSES[2:])
        if name == "look_deep":
            return dict(found=here if chance < 0.95 else None)
        if name == "support":
            self._added += 0.2 * self.full
        elif arguments["site"] == here:
            self.repaired_at = self.tick
        return dict(done=True)

    def truth(self):
        repair = "mend" if self.cause in CAUSES[:2] else "rebuild" if self.cause in CAUSES else None
        return dict(cause=self.cause, onset=self.onset, repair=repair, repaired_at=self.repaired_at)
