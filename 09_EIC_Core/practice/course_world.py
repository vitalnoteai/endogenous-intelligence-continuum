"""Practice cases that do not end at the repair. For developing care pathways, never for a score.

The two test worlds stop being interesting once the cause is mended. Here a mended system can fail again, its store does
not refill by itself, and the support that keeps it going makes it dependent the longer it stays on. So a case is
only done well by a whole course: tell the cause, support, repair, secure the repair, refill, take the support away, watch.

Like synthetic.py this is a few lines of arithmetic with its own numbers in each case. It shows that code works.
"""
from eic.worlds.base import Move
from synthetic import CAUSES, SyntheticWorld


class CourseWorld(SyntheticWorld):
    name = "course"
    moves = dict(
        look_ab=Move("test", 1, 1.0, True), look_cd=Move("test", 1, 1.0, True), look_deep=Move("test", 6, 3.0, True),
        hold=Move("act", 1, 2.0, True), release=Move("act", 1, 1.0, True, undoes="hold"), secure=Move("act", 2, 3.0, True),
        mend=Move("act", 2, 2.0, True, dict(site=CAUSES[:2])), rebuild=Move("act", 12, 5.0, False, dict(site=CAUSES[2:])))

    def __init__(self, *, seed, ticks=90, cause=None):
        super().__init__(seed=seed, ticks=ticks, cause=cause)
        p = self._plan
        self.weak = p.random() < 0.6                 # whether this repair gives way if nothing secures it
        self.gives_way = p.randrange(6, 15)          # ticks after the repair
        self.flow = p.uniform(1.0, 1.5) * self.rate  # what support adds to the store in a tick
        self.wear = p.uniform(0.02, 0.04)            # share of the reach of effort lost for each tick on support
        self.best_effort, self.supported, self.secured = self.max_effort, False, False
        self.relapsed_at, self.held = None, []

    def _advance(self):
        if self.repaired_at is not None and self.weak and not self.secured and self.tick >= self.repaired_at + self.gives_way:
            self.repaired_at, self.relapsed_at, self.weak = None, self.tick, False      # it gives way once
        if self.supported:
            self._added += min(self.flow, self.full - self.pool)
        least = 0.7
        self.max_effort = max(least, self.max_effort * (1 - self.wear)) if self.supported \
            else min(self.best_effort, self.max_effort * 1.05)
        return super()._advance()

    def _complete(self, name, arguments):
        if name in ("hold", "release"):
            self.supported = name == "hold"
            return dict(done=True)
        if name == "secure":
            self.secured = self.secured or self.repaired_at is not None      # there must be a repair to secure
            return dict(done=True)
        return super()._complete(name, arguments)

    def truth(self):
        return dict(super().truth(), relapsed_at=self.relapsed_at, secured=self.secured)
