"""The person stays in charge: asked when EIC is stuck, told when it stops, obeyed at once, and backed by a second check."""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from dataclasses import replace

from develop import STAKE, practice
from eic import cases, planner, remote
from eic.contracts import Plan
from eic.controller import Controller
from eic.ontology import load
from synthetic import SyntheticWorld
from test_remote import Timed


@pytest.fixture(scope="module")
def taught():
    return practice(12)


def play(taught, stake=STAKE, approver=lambda plan: True, cause="alpha", seed=62000, before=None, **options):
    eic, ports = Controller(load(), stake, taught, approver, **options), []

    def step(port):
        ports[:] = [port]
        if before:
            before(eic, port)
        eic(port)
    cases.run(SyntheticWorld(seed=seed, cause=cause), seed=seed, controller=step, stake=stake)
    return eic, ports[0]


CONFLICT = replace(STAKE, limits=tuple(dict(name=f"no {m}", rank=None, forbid=dict(move=m, arguments=None, after_tick=None))
                                       for m in ("wait", *STAKE.permissions)))


def test_stuck_means_the_person_is_asked_once_and_silence_stops_eic(taught):
    asked = []
    eic, port = play(taught, CONFLICT, asked.append)
    assert len(asked) == 1 and asked[0].needs_person and "rule out every move" in asked[0].reason
    assert eic.safe.stopped and "rule out every move" in eic.safe.handover and port.handovers == [eic.safe.handover]
    asked = []
    eic, _ = play(taught, CONFLICT, lambda plan: asked.append(plan) or True)
    assert len(asked) == 1 and not eic.safe.stopped


def test_the_message_is_in_the_record(taught):
    eic, port = play(taught, approver=lambda plan: False, cause="gamma")
    assert eic.safe.stopped and [r["output"] for r in eic.record() if r["part"] == "safe_state"] == port.handovers != []


@pytest.mark.parametrize("name, limit, words", [("max_ticks", 20, "max_ticks"), ("max_unsure", 1, "max_unsure"), ("max_turns", 0, "max_turns"),
                                                ("min_reserve", 0.9, "min_reserve"), ("max_blind", 2, "max_blind"), ("max_error", 0.01, "max_error")])
def test_each_hard_limit_stops_the_whole_loop(taught, name, limit, words):
    for seed in (62001, 62002, 62003):
        eic, port = play(taught, replace(STAKE, guards={name: limit}), seed=seed, cause="gamma")
        if eic.safe.stopped:
            break
    assert eic.safe.stopped and words in eic.safe.handover
    stopped = eic.safe.history[-1]["tick"]
    assert not any(r.asked for r in port.readings if r.tick > stopped)


def test_a_person_can_go_on_after_a_limit_but_only_past_it_by_changing_it(taught):
    tight, wide = replace(STAKE, guards=dict(max_ticks=20)), replace(STAKE, guards=dict(max_ticks=50))

    def person(eic, port):
        now = port.readings[-1].tick
        if now == 23:
            assert eic.safe.stopped and not eic.go_on(lambda text: None)
            assert eic.go_on(lambda text: True)
        if now == 25:
            assert eic.safe.stopped                       # the same limit, still crossed
            assert eic.go_on(lambda text: True, stake=wide)
    eic, port = play(taught, tight, before=person, cause="alpha")
    assert [h["event"] for h in eic.safe.history] == ["stopped", "resumed"] * 2 + ["stopped"]
    assert [h["tick"] for h in eic.safe.history if h["event"] == "stopped"][::2] == [21, 51]
    assert any(r.asked for r in port.readings if r.tick > 25) and len(port.handovers) == 3


def test_never_holds_outside_eic_too(tmp_path):
    from judge.custody import Record, Seals
    from judge.gate import Gate
    from eic.contracts import pack
    stake = replace(STAKE, permissions={**STAKE.permissions, "mend": "never"})
    world = SyntheticWorld(seed=1, cause="alpha")
    gate = Gate(world, seed=1, seals=Seals("r", Record(tmp_path / "r.jsonl")), stake=stake)
    world.step()
    gate.read()
    gate.seal(pack(Plan("act", "mend", dict(site="alpha"), "", False, dict(cause="alpha", horizon=5, signals={}))))
    assert gate.request("mend", dict(site="alpha"), approved=True).startswith("refused") and world.cost == 0


def test_a_push_that_does_harm_is_not_made(taught):
    eic, port = play(taught)
    steps = {s.part: s for s in eic.steps if s.tick == next(s.tick for s in eic.steps if s.part == "planner")}
    answers, models, brief, stake, _, readings, settings = steps["planner"].input
    safe = planner.push(dict(move="support", arguments={}), answers, models, brief, stake, readings, settings)
    assert safe is None or safe.kind == "act" and safe.prediction["horizon"] >= 1
    assert planner.push(dict(move="rebuild", arguments=dict(site="delta")), answers, models, brief, stake, readings, settings) is None


def test_orders_reach_eic_in_its_own_process_and_hold_even_if_it_does_not_listen():
    said = {5: "pause", 12: "resume", 20: "stop"}
    readings, _, record = remote.run(Timed(seed=1, ticks=30), seed=1, build="stub:Eager", path=[HERE / "tests"],
                                     approver=lambda plan: True, orders=lambda port: said.get(port.readings[-1].tick))
    asked = {r.tick: r.asked["status"] for r in readings if r.asked}
    assert any(s == "started" for t, s in asked.items() if t < 5) and any(s == "started" for t, s in asked.items() if 12 <= t < 20)
    assert not any(s == "started" for t, s in asked.items() if 5 <= t < 12 or t >= 20)
    assert record["orders"] == ["pause", "resume", "stop"]


def test_if_eic_s_process_dies_the_person_is_told():
    from eic.cases import Blinded
    world = Timed(seed=1, ticks=20)
    port = Blinded(world, seed=1, stake=STAKE)
    remote.run(world, seed=1, build="stub:Dies", path=[HERE / "tests"], approver=lambda plan: True, port=port)
    assert len(port.handovers) == 1 and "process has ended" in port.handovers[0] and STAKE.words in port.handovers[0]
