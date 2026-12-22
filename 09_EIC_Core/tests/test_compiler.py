"""Box 3 of the flow map, through compile_models. Synthetic practice cases: the code works, no stage score."""
from dataclasses import replace
import math
from pathlib import Path
import random
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic import compiler, reserve as rules  # noqa: E402
from eic.cases import run  # noqa: E402
from eic.compiler import NONE, UNKNOWN, compile_models, equations  # noqa: E402
from eic.contracts import Grounding, Plan, Role, Settings  # noqa: E402
from eic.ontology import Link, load  # noqa: E402
from synthetic import CAUSES, SyntheticWorld  # noqa: E402

PERFORMANCE, REGULATED, EFFORT, RESERVE = "BCSO:0025", "BCSO:0027", "BCSO:0042", "BCSO:0050"
BCSO = load()


def explorer(seed):
    """Practice in which moves are tried at random, so that what they do can be learned."""
    rng = random.Random(f"{seed}/tries")

    def act(port):
        move = rng.choice(("look_ab", "look_cd", "look_deep", "support", "mend", "rebuild"))
        if rng.random() < (0.25 if move.startswith("look") else 0.1):
            site = dict(mend=CAUSES[:2], rebuild=CAUSES[2:]).get(move)
            port.request(move, dict(site=rng.choice(site)) if site else {}, approved=True)
    return act


def case(seed, tries=False, **options):
    return run(SyntheticWorld(seed=seed, **options), seed=seed, controller=explorer(seed) if tries else None, answer_key=True)[0]


def roles(episode, sure=0.95):
    return Grounding({s: Role(r, sure if r else 0.0) for s, r in episode.key["roles"].items()})


PRACTICE = tuple(case(f"unit-practice{i}", True) for i in range(30))


def compiled(episode, shown, practice=PRACTICE, ontology=BCSO, grounding=None):
    return compile_models(ontology, episode.brief, grounding or roles(episode), episode.readings[:shown], practice, Settings())


def named(episode, role):
    return [s for s, r in episode.key["roles"].items() if r == role]


def middle(forecast, signal):
    return np.array(forecast.signals[signal])[:, 1]


# --- links to equations ---
def test_equations_follow_the_relation_type():
    shapes = lambda o, r: {(e.shape, e.sign) for e in equations(o, r) if len(e.path) <= 2}
    assert ("spent", 1) in shapes(BCSO, EFFORT)
    # Regulation holds a variable until reserve runs out, and does not say which way it then goes.
    assert shapes(BCSO, REGULATED) == {("lack", 1), ("lack", -1)}
    fills = BCSO.replace(Link(EFFORT, "BCSOR:023", RESERVE), Link(EFFORT, "BCSOR:017", RESERVE))
    assert ("spent", -1) in shapes(fills, EFFORT) and ("spent", 1) not in shapes(fills, EFFORT)
    assert equations(BCSO, None) == ()
    for e in equations(BCSO, EFFORT):
        assert e.path and e.unit and e.delay and set(e.path) <= set(BCSO.links)


def test_changing_a_link_changes_the_forecast_as_the_link_predicts():
    """No practice and no fault yet in the readings, so only the links can say what a loss would do."""
    fills = BCSO.replace(Link(EFFORT, "BCSOR:023", RESERVE), Link(EFFORT, "BCSOR:017", RESERVE))
    change = {}
    for name, ontology in (("drains", BCSO), ("fills", fills)):
        change[name] = []
        for i in range(12):
            e = case(f"unit-link{i}", cause=CAUSES[i % 4])
            shown = e.key["onset"]
            model = next(m for m in compiled(e, shown, (), ontology) if m.repair and m.repair["move"] == "mend")
            path = middle(model.forecast(e.readings[:shown], None, 40), named(e, EFFORT)[0])
            change[name].append(path[-1] / path[0] - 1)
    assert np.mean(np.array(change["drains"]) > 0) >= 0.9
    assert np.mean(np.array(change["fills"]) < 0) >= 0.9


def test_a_signal_whose_links_are_cut_loses_its_equation_and_the_others_keep_theirs():
    cut = BCSO.replace(Link(REGULATED, "BCSOR:009", "BCSO:0039"), Link(REGULATED, "BCSOR:009", "BCSO:0242"))
    assert equations(cut, REGULATED) == ()
    assert equations(cut, EFFORT) == equations(BCSO, EFFORT)


# --- pool, capacity and reserve ---
def test_simulation_keeps_the_reserve_rules():
    supports, deliver = np.array([0.5, 2.0, 1.0]), np.array([1.0, 1.0, 1.0])
    assert compiler._capacity(supports, deliver).tolist() == [rules.capacity(pool_supports=a, can_deliver=b)
                                                              for a, b in zip(supports, deliver)]
    theta = dict(loss=np.array([0.05]), most=np.array([2.0]), lag=np.array([1.0]), use=np.array([0.0]),
                 step=np.array([0.0]), lasts=np.array([np.inf]), back=np.array([0.0]))
    out, _ = compiler.simulate(theta, np.array([3.0]), np.array([np.inf]), {}, 30)
    pool = 1 - out["emptied"][0]
    assert np.allclose(pool[:3], 1) and np.allclose(np.diff(pool[2:20]), -0.05)
    reserve = 2 * pool - 1                                      # capacity minus demand, and it goes below zero
    assert np.allclose(out["drawn"][0], (1 - reserve) / 2)
    assert reserve.min() < 0 and np.all((out["lack"][0] > 1e-9) == (reserve < -1e-9))
    whole, _ = compiler.simulate(theta, np.array([3.0]), np.array([np.inf]), {}, 30)
    _, state = compiler.simulate(theta, np.array([3.0]), np.array([np.inf]), {}, 12)
    rest, _ = compiler.simulate(theta, np.array([3.0]), np.array([np.inf]), {}, 30, state, 13)
    assert np.allclose(whole["spent"][:, 13:], rest["spent"])
    # The loss stops at tick 10. A store that refills comes back at its own rate; one that does not stays where it was.
    for back in (0.0, 0.2):
        gone = compiler.simulate(dict(theta, back=np.array([back])), np.array([3.0]), np.array([10.0]), {}, 30)[0]["emptied"][0]
        assert gone[9] > 0.1 and np.allclose(gone[10:], gone[9] * (1 - back) ** np.arange(1, 22))


# --- fitted models ---
def test_forecasts_beat_last_value_and_trend_with_honest_ranges():
    errors, inside = [], []
    for i in range(12):
        e = case(f"unit-forecast{i}")
        for shown in (16, 26, 36):
            models = [m for m in compiled(e, shown) if m.odds > 0.02]
            played = [(m.odds, m.forecast(e.readings[:shown], None, 10)) for m in models]
            for s in played[0][1].signals:
                past = [(r.tick, r.signals[s]) for r in e.readings[:shown] if r.signals[s] is not None]
                a, b = np.polyfit(*zip(*past[-10:]), 1)
                ours = sum(w * middle(f, s) for w, f in played) / sum(w for w, _ in played)
                for k, r in enumerate(e.readings[shown:shown + 10]):
                    if (v := r.signals[s]) is not None:
                        errors.append(np.abs([ours[k] - v, past[-1][1] - v, a * r.tick + b - v]) / abs(past[0][1]))
                        low, _, high = played[0][1].signals[s][k]
                        inside.append(low <= v <= high)
    ours, last, trend = np.mean(errors, axis=0)
    assert ours < 0.75 * last and ours < 0.75 * trend
    assert 0.8 < np.mean(inside) < 0.98


def test_causes_come_from_moves_and_practice_and_equal_fits_stay_rivals():
    e = case("unit-rivals", cause="alpha")
    models = compiled(e, 40)
    causes = {m.cause: m for m in models}
    assert {NONE, UNKNOWN, "strain", "support", *CAUSES, *compiler.STRANGE} == set(causes)
    assert math.isclose(sum(m.odds for m in models), 1, abs_tol=1e-9)
    assert causes["beta"].repair == dict(move="mend", arguments=dict(site="beta"))
    assert causes["strain"].repair is None and causes[NONE].repair is None
    assert sum(causes[c].odds for c in CAUSES) > 0.8                # a loss, but the signals cannot say which
    assert max(causes[c].odds for c in CAUSES) < 0.7
    assert causes["alpha"].links and not causes[UNKNOWN].links


def test_a_repair_is_forecast_to_help_only_the_cause_it_mends():
    e = case("unit-repair", cause="alpha")
    alpha, beta = (next(m for m in compiled(e, 24) if m.cause == c) for c in ("alpha", "beta"))
    mend = Plan("act", "mend", dict(site="alpha"), "", False, {})
    harm = lambda m, plan: sum(m.forecast(e.readings[:24], plan, 36).harm)
    assert harm(alpha, mend) < 0.6 * harm(alpha, None)
    assert harm(beta, mend) == pytest.approx(harm(beta, None), rel=0.05)
    assert harm(beta, Plan("act", "support", {}, "", False, {})) < harm(beta, None)


def test_forecast_cache_is_private(monkeypatch):
    """A planner can extend one delay curve without changing later forecasts."""
    e = case("unit-repair", cause="alpha")
    model = next(m for m in compiled(e, 24) if m.cause == "alpha")
    mend = Plan("act", "mend", dict(site="alpha"), "", False, {})
    simulate = compiler._Futures._harms
    calls = []

    def counted(self, many, first, last):
        calls.append((first, last))
        return simulate(self, many, first, last)

    monkeypatch.setattr(compiler._Futures, "_harms", counted)

    def curve(ticks):
        return model.delayed(e.readings[:24], mend, [0, 1, 3], ticks)

    first = curve(12)
    expected = first.copy()
    assert len(expected) == 3
    first.append(50.0)  # The planner appends the no-repair endpoint.
    second = curve(12)
    assert second == expected
    second[0] = -1.0
    assert curve(12) == expected
    assert len(calls) == 1
    assert len(curve(13)) == 3
    assert len(calls) == 2


def test_a_changed_system_is_noticed_and_rebuilt_and_a_steady_one_is_not():
    e = case("unit-change", cause="none")
    moved = [s for s, r in e.key["roles"].items() if r]
    changed = replace(e, readings=tuple(replace(r, signals={
        s: v * 1.6 if v is not None and s in moved and r.tick >= 30 else v for s, v in r.signals.items()}) for r in e.readings))
    assert compiled(e, 45)[0].rebuilt_at is None
    models = compiled(changed, 45)
    assert abs(models[0].rebuilt_at - 30) <= 4
    s = named(e, REGULATED)[0]
    ahead = middle(models[0].forecast(changed.readings[:45], None, 5), s)
    assert np.allclose(ahead, np.median([r.signals[s] for r in changed.readings[32:45] if r.signals[s]]), rtol=0.05)
    told = compiled(changed, 45, grounding=replace(roles(e), rebuild=True))
    assert abs(told[0].rebuilt_at - 30) <= 4


# --- honest unknowns ---
def test_bad_input_never_invents():
    e = case("unit-bad", cause="gamma")
    a, b, c, *_ = sorted(e.key["roles"])
    broken = replace(e, readings=tuple(replace(r, signals={**r.signals, a: None, b: 7.0, c: float("nan")}) for r in e.readings))
    models = compiled(broken, 30)
    f = models[0].forecast(broken.readings[:30], None, 5)
    assert a not in f.signals and c not in f.signals                # never seen: no forecast, not a zero
    assert np.isfinite(np.array(list(f.signals.values()))).all() and np.isfinite(f.harm).all()
    assert math.isclose(sum(m.odds for m in models), 1, abs_tol=1e-9)
    for shown in (0, 1, 2):
        short = compiled(e, shown)
        assert math.isclose(sum(m.odds for m in short), 1, abs_tol=1e-9)
        assert short[0].forecast(e.readings[:shown], None, 3).signals == {}
    nobody = compiled(e, 30, grounding=Grounding({s: Role(None, 0.0) for s in e.key["roles"]}))
    assert all(not m.links for m in nobody)


def test_same_input_same_output_and_no_practice_teaches_no_test():
    e = case("unit-same", cause="delta")
    first, second = (compiled(e, 25)[0].forecast(e.readings[:25], None, 6) for _ in range(2))
    assert first == second
    assert all(m.expects("look_ab") == {} and m.heard(e.readings) == 0.0 for m in compiled(e, 25, ()) if m.odds > 0)
