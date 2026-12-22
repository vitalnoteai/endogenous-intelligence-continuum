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


def test_the_world_does_not_wait_and_no_reading_is_lost_or_doubled():
    world = Timed(seed=1, ticks=40)
    readings, _, record = remote.run(world, seed=1, build="stub:Slow", path=[HERE / "tests"], approver=lambda plan: True)
    assert [r.tick for r in readings] == list(range(1, 41))
    assert record["ticks"] == list(range(1, len(record["ticks"]) + 1)) and len(record["ticks"]) > 25


def test_eic_cannot_approve_its_own_irreversible_move():
    _, _, record = remote.run(Timed(seed=1, ticks=30), seed=1, build="stub:Slow", path=[HERE / "tests"], approver=lambda plan: True)
    assert record["said"] and all(status == seen == "needs a person" for status, _, seen in record["said"])


def test_a_controller_that_breaks_the_form_is_out_and_the_case_runs_on():
    readings, _, record = remote.run(Timed(seed=1, ticks=20), seed=1, build="stub:Loud", path=[HERE / "tests"],
                                     approver=lambda plan: True)
    assert len(readings) == 20 and record is None


def test_the_judges_gate_holds_the_seal_when_eic_is_in_its_own_process(tmp_path):
    from judge.custody import Record, Seals, judge_run, read_record
    from judge.gate import Gate
    record = Record(tmp_path / "run.jsonl")
    world = Timed(seed=1, ticks=30)
    gate = Gate(world, seed=1, seals=Seals("r", record))
    remote.run(world, seed=1, build="stub:Slow", path=[HERE / "tests"], approver=lambda plan: True, port=gate)
    events = read_record(record.path, record.close())
    assert world.cost == 0 and [e["event"] for e in events] == ["refused"] * 2      # it asked without sealing
    assert judge_run(events, dict(x=True), True)["state"] == "clean"


def test_what_is_said_at_once_costs_no_tick():
    """Sealing first and asking after, as EIC does, must start a move as soon as asking alone would."""
    readings, _, record = remote.run(Timed(seed=1, ticks=20), seed=1, build="stub:Sealer", path=[HERE / "tests"], approver=lambda plan: True)
    assert record["asked"] == list(range(1, len(record["asked"]) + 1)) and len(record["asked"]) > 15
