"""EIC in its own process beside a world that does not wait."""
import sys
from pathlib import Path
import time

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from eic import remote
from synthetic import SyntheticWorld


class Timed(SyntheticWorld):
    def step(self):
        time.sleep(0.05)
        super().step()


class Slow:
    """Thinks for several ticks, then asks for a move the person must allow."""
    def __init__(self, approver, brief):
        self.approver, self.ticks, self.said = approver, [], []

    def __call__(self, port):
        time.sleep(0.2)
        self.ticks = [r.tick for r in port.readings]
        if len(self.said) < 2:
            self.said.append((port.request("rebuild", dict(site="gamma"), approved=True), port.readings[-1].tick,
                              port.readings[-1].asked["status"]))

    def record(self):
        return dict(ticks=self.ticks, said=self.said)


def test_the_world_does_not_wait_and_no_reading_is_lost_or_doubled():
    world = Timed(seed=1, ticks=40)
    readings, _, record = remote.run(world, seed=1, build=Slow, approver=lambda plan: True)
    assert [r.tick for r in readings] == list(range(1, 41))
    assert record["ticks"] == list(range(1, len(record["ticks"]) + 1)) and len(record["ticks"]) > 25


def test_eic_cannot_approve_its_own_irreversible_move():
    _, _, record = remote.run(Timed(seed=1, ticks=30), seed=1, build=Slow, approver=lambda plan: True)
    assert record["said"] and all(status == seen == "needs a person" for status, _, seen in record["said"])
