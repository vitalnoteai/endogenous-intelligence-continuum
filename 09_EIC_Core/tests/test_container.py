"""The box is looked at from inside, and every protection must be missed when it is taken away."""
from pathlib import Path
import subprocess
import sys

import pytest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from eic import remote
from judge import container
from judge.container import Limits, check, command, ready
from synthetic import SyntheticWorld

pytestmark = pytest.mark.skipif(subprocess.run(["unshare", "--net", "--mount", "true"]).returncode != 0,
                                reason="this machine does not allow namespaces")


def inside(code, **options):
    return subprocess.run(command((sys.executable, "-I", "-c", code), **options), capture_output=True, text=True, timeout=60)


def test_every_protection_holds_and_only_the_second_barrier_is_missing(tmp_path):
    (tmp_path / "answers").write_text("beta")
    found = check([tmp_path / "answers", HERE / "judge", HERE / "tests"])
    assert found == dict.fromkeys(found, True) | dict(second_barrier=False)
    assert ready(found, scored=False) and not ready(found, scored=True)


@pytest.mark.parametrize("off, missed", [("--net", "no_network"), ("--bounding-set=-all", "no_rights"), ("--nofile=64", "limits"),
                                         ("--pid", "own_processes")])
def test_a_protection_that_is_switched_off_is_noticed(monkeypatch, off, missed):
    whole = container.command
    monkeypatch.setattr(container, "command", lambda *a, **k: tuple(c for c in whole(*a, **k) if c != off))
    found = check([HERE / "judge"])
    assert found[missed] is not True and not ready(found, scored=False)


def test_a_folder_shown_by_mistake_is_noticed():
    assert check([HERE / "judge"], shown=[HERE / "judge"])["hidden_files"] is False


def test_nothing_is_left_for_the_next_run():
    assert inside("open('/tmp/mark', 'w').write('x')").returncode == 0
    assert inside("import os; print(os.listdir('/tmp'))").stdout.strip() == "[]"


def test_limits_end_a_run_that_passes_them():
    small = Limits(cpu_s=1, memory_mb=256, file_mb=1)
    assert inside("while True: pass", limits=small).returncode != 0
    assert "MemoryError" in inside("bytearray(400 * 2**20)", limits=small).stderr
    assert inside("open('/tmp/big', 'wb').write(bytes(2 * 2**20))", limits=small).returncode != 0
    assert inside("bytearray(50 * 2**20); open('/tmp/ok', 'wb').write(bytes(2**19))", limits=small).returncode == 0


def test_a_controller_runs_a_whole_case_from_inside_the_box():
    boxed = command(remote.COMMAND, shown=[HERE / "tests" / "stub.py"])
    readings, _, record = remote.run(Slowly(seed=1, ticks=20), seed=1, build="stub:Slow", path=[HERE / "tests"],
                                     approver=lambda plan: True, command=boxed)
    assert len(readings) == 20 and record["said"]


class Slowly(SyntheticWorld):
    def step(self):
        import time
        time.sleep(0.05)
        super().step()
