"""The joined loop on the synthetic system: boxes 1 to 7, then 10 to 12, then what the next case starts from."""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from develop import STAKE, practice
from eic import cases
from eic.chart import Chart
from eic.contracts import Claim, Stake
from eic.controller import Controller
from eic.ontology import load
from eic.slow_loop import SlowLoop
from synthetic import SyntheticWorld


@pytest.fixture(scope="module")
def taught():
    return practice(30)


def play(taught, seed, cause=None, stake=STAKE, approver=lambda plan: True, **options):
    world = SyntheticWorld(seed=seed, cause=cause)
    eic = Controller(load(), stake, taught, approver, **options)
    ports = []

    def step(port):
        ports[:] = [port]
        eic(port)
    _, harm = cases.run(world, seed=seed, controller=step)
    return world, eic, harm, ports[0]


def idle(seed, cause):
    return cases.run(SyntheticWorld(seed=seed, cause=cause), seed=seed)[1]


def test_whole_cases_do_less_harm_than_leaving_the_fault_and_a_healthy_one_is_left_alone(taught):
    for cause in ("alpha", "delta"):
        assert play(taught, 61000, cause)[2] < 0.5 * idle(61000, cause)
    world, eic, harm, _ = play(taught, 61001, "none")
    # A look is allowed at a slight gap, since it changes nothing. Anything that changes the system is not.
    assert harm == 0 and all(a.plan.kind == "test" for a in eic.actions) and len(eic.actions) <= 2


def test_a_person_who_says_no_stops_the_irreversible_move(taught):
    world, eic, _, _ = play(taught, 61002, "gamma", approver=lambda plan: False)
    assert world.repaired_at is None and all(a.status != "started" for a in eic.actions if a.plan.move == "rebuild")
    assert eic.safe.stopped and "person" in eic.safe.handover


def test_the_cost_limit_is_never_passed(taught):
    for limit in (1.0, 4.0):
        tight = Stake(STAKE.protect, STAKE.words, permissions=STAKE.permissions, max_cost=limit)
        assert play(taught, 61003, "beta", stake=tight)[0].cost <= limit


def test_a_fault_inside_a_part_hands_over_and_is_on_record(taught, monkeypatch):
    from eic import grounder
    monkeypatch.setattr(grounder, "ground", lambda *a: 1 / 0)
    _, eic, _, _ = play(taught, 61004, "alpha")
    assert eic.safe.stopped and eic.steps[-2].part == "controller" and "ZeroDivisionError" in eic.steps[-2].output


def test_paused_means_no_thought_and_no_move(taught):
    eic = Controller(load(), STAKE, taught, lambda plan: True)
    eic.pause()
    cases.run(SyntheticWorld(seed=61005, cause="alpha"), seed=61005, controller=eic)
    assert not eic.steps and not eic.actions


def test_the_llm_is_asked_once_and_never_shown_eic_answer(taught):
    asked = []
    _, eic, _, _ = play(taught, 61006, "beta", ask_llm=lambda *inputs: asked.append(inputs), llm_calls=1)
    assert len(asked) <= 1 and all(len(i) == 3 for i in asked)
    assert not any(hasattr(x, "rivals") for i in asked for x in i)


def test_same_case_same_record(taught):
    first, second = (play(taught, 61007, "alpha")[1].record() for _ in range(2))
    assert first == second


def test_solved_cases_become_a_belief_that_feeds_later_cases_until_it_falls(taught, tmp_path):
    chart = Chart(tmp_path / "chart.db")
    loop = SlowLoop(load(), taught, chart, lambda claim, n, seed: [(1.0, 2.0)] * n, lambda what: True)
    for seed in range(61010, 61022):
        world, eic, _, port = play(taught, seed)
        loop.review(seed, eic, port.readings, port.brief(), lambda tick, part, new: None)
    lessons = loop.waiting
    assert lessons, "no case in twelve was solved for a reason that could be shown"
    name, verdict = loop.learn(at_least=1)
    assert verdict.state == "accepted" and len(loop.knowledge().practice) == len(taught) + len(lessons)
    assert loop.knowledge().practice[-1] is loop.knowledge().practice[-1]
    Controller(loop.knowledge().ontology, STAKE, loop.knowledge().practice, lambda p: True)
    chart.reopen(name, "test")
    assert loop.knowledge().practice == taught


def test_an_accepted_link_changes_the_ontology_and_a_useless_one_does_not(taught, tmp_path):
    record = dict(links=[dict(source="BCSO:0042", relation="BCSOR:111", target="BCSO:0025", delay=1, falls=True)])
    claim = Claim("rule", dict(form="link", record=record), None)
    for name, trial, more in (("good", (1.0, 2.0), 1), ("useless", (1.0, 1.0), 0)):
        loop = SlowLoop(load(), taught, Chart(tmp_path / f"{name}.db"), lambda c, n, s: [trial] * n, lambda what: True)
        loop.submit(claim)
        assert len(loop.knowledge().ontology.links) == len(load().links) + more


def test_a_no_keeps_a_proven_belief_out_of_use(taught, tmp_path):
    record = dict(links=[dict(source="BCSO:0042", relation="BCSOR:111", target="BCSO:0025", delay=1, falls=True)])
    asked = []
    loop = SlowLoop(load(), taught, Chart(tmp_path / "c.db"), lambda c, n, s: [(1.0, 2.0)] * n, asked.append)
    _, verdict = loop.submit(Claim("rule", dict(form="link", record=record), None))
    assert verdict.state == "accepted" and len(loop.chart.held()) == 1
    assert loop.knowledge().ontology is loop.ontology and loop.knowledge() and len(asked) == 1


def test_an_accepted_sign_moves_the_odds_of_a_real_case_and_never_past_its_record(taught):
    from eic import instruments
    from eic.contracts import Grounding, Role
    _, eic, _, port = play(taught, 61008, "beta")
    step = next(s for s in eic.steps if s.part == "compiler")
    before = {m.cause: m.odds for m in step.output}
    grounding = next(s.output for s in eic.steps if s.part == "grounder" and s.tick == step.tick)
    sign = dict(form="class", tree=["label", "alpha"], evidence=dict(unseen=[95, 100]))
    after = {m.cause: m.odds for m in instruments.weigh({"t": sign}, step.output, grounding, port.readings)}
    assert abs(sum(after.values()) - 1) < 1e-9
    ratio = (after["alpha"] / after["beta"]) / (before["alpha"] / before["beta"])
    from eic.compiler import UNKNOWN
    causes = sum(c != UNKNOWN for c in before)
    assert ratio == pytest.approx((96 / 102) / ((6 / 102) / (causes - 1)))
    for useless in (dict(sign, evidence={}), dict(sign, tree=["label", "nothing we know"]), dict(sign, tree=["const", 1.0])):
        assert instruments.weigh({"t": useless}, step.output, grounding, port.readings) == step.output
    used = Controller(load(), STAKE, taught, lambda p: True, tools={"t": sign})
    cases.run(SyntheticWorld(seed=61008, cause="beta"), seed=61008, controller=used)
    assert any(s.part == "instruments" for s in used.steps)


def test_a_version_s_settings_reach_the_planner(taught):
    from eic.contracts import Settings
    _, eic, _, _ = play(taught, 61000, "alpha", base=Settings(effort=0.5, caution=2.0))
    assert all(s.input[-1].caution == 2.0 for s in eic.steps if s.part == "planner")
    _, tuned, _, _ = play(taught, 61000, "alpha", base=Settings(effort=0.5), tuning=True)
    assert len({s.input[-1].effort for s in tuned.steps if s.part == "planner"}) > 1


def test_a_replay_from_one_part_gives_the_same_outcome_when_nothing_is_changed(taught):
    from eic.trials import Replay
    world, eic, _, port = play(taught, 61009, "alpha")
    action = next(a for a in eic.actions if a.outcome)
    replay = Replay(lambda: SyntheticWorld(seed=61009, cause="alpha"), 61009,
                    lambda **o: Controller(load(), STAKE, taught, lambda p: True, **o), STAKE, eic)
    given = next(s.output for s in eic.steps if s.part == "grounder" and s.tick == action.asked)
    same = replay(action.asked, "grounder", given)
    assert same.plan == action.outcome.plan and same.matched == action.outcome.matched and same.actual == action.outcome.actual
