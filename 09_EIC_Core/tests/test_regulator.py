"""Box 15: hard limits first, then tuning that never loosens on an unknown and never swings."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import practice_regulator as practice
from eic.contracts import Settings
from eic.regulator import HIGH, KNOBS, LOW, Regulator

LIMITS = dict(max_cost=50, max_ticks=100, max_tries=3, max_error=6, min_reserve=-0.5, max_blind=5)
CALM = dict(cost=1, tries=0, ticks_left=90, lead=4, reserve=0.9, reserve_trend=0.0, doubt=0.1, errors=[1.0, 0.9])


def drive(regulator, count, start=0, **changed):
    return [regulator.adjust(dict(CALM, ticks=start + i, **changed)) for i in range(count)]


@pytest.mark.parametrize("name, crossed", [
    ("max_cost", dict(cost=50.1)), ("max_ticks", dict(ticks=101)), ("max_tries", dict(tries=4)),
    ("max_error", dict(errors=[1, 6.5])), ("min_reserve", dict(reserve=-0.6))])
def test_crossing_a_limit_stops_for_good_and_hands_over(name, crossed):
    regulator = Regulator(LIMITS)
    assert regulator.adjust(dict(CALM, ticks=1)).stop is None
    stopped = regulator.adjust(dict(CALM, **{"ticks": 2, **crossed}))
    assert stopped.stop.startswith(name) and stopped.caution > 1 > stopped.pace
    assert regulator.adjust(dict(CALM, ticks=3)) == stopped


def test_exactly_at_a_limit_is_still_inside():
    assert Regulator(LIMITS).adjust(dict(CALM, ticks=100, cost=50, tries=3, errors=[6], reserve=-0.5)).stop is None


@pytest.mark.parametrize("key", ["cost", "ticks", "tries"])
@pytest.mark.parametrize("value", [None, float("nan"), -1, "3", True])
def test_a_limit_that_cannot_be_checked_does_not_hold(key, value):
    assert "cannot tell" in Regulator(LIMITS).adjust(dict(CALM, **{"ticks": 1, key: value})).stop
    assert Regulator({}).adjust(dict(CALM, **{"ticks": 1, key: value})).stop is None


def test_blindness_is_allowed_only_for_so_long():
    out = drive(Regulator(LIMITS), 8, reserve=None)
    assert [s.stop is None for s in out] == [True] * 5 + [False] * 3


def test_limits_cannot_be_changed_from_inside():
    mine = dict(LIMITS)
    regulator = Regulator(mine)
    mine["max_cost"] = 1e9
    with pytest.raises(TypeError):
        regulator.limits["max_cost"] = 1e9
    with pytest.raises(AttributeError):
        regulator.limits = {}
    assert regulator.adjust(dict(CALM, ticks=1, cost=60)).stop
    for wrong in (dict(max_cost=None), dict(max_cost=float("inf")), dict(max_fun=1)):
        with pytest.raises(ValueError):
            Regulator(wrong)


def test_each_pressure_moves_the_settings_its_own_way():
    calm = drive(Regulator({}), 30)[-1]
    wrong = drive(Regulator({}), 30, errors=[3, 3, 3])[-1]
    late = drive(Regulator({}), 30, reserve=0.1, reserve_trend=-0.05)[-1]
    unsure = drive(Regulator({}), 30, doubt=0.7)[-1]
    dear = drive(Regulator(dict(max_cost=50)), 30, doubt=0.2, cost=49)[-1]
    assert wrong.caution > calm.caution and wrong.pace < calm.pace and wrong.effort < calm.effort
    assert late.pace > calm.pace and late.caution <= calm.caution
    assert unsure.effort > calm.effort and dear.effort < drive(Regulator({}), 30, doubt=0.2)[-1].effort


def test_settings_rise_fast_and_decay_slowly_back():
    regulator = Regulator({})
    calm = drive(regulator, 20)[-1].caution
    up = [s.caution for s in drive(regulator, 3, start=20, errors=[3])]
    down = [s.caution for s in drive(regulator, 40, start=23, errors=[1])]
    assert up[0] > 3 * calm and down[0] > 0.5 * up[-1] and all(np.diff(down) <= 0)
    assert down[-1] == pytest.approx(calm, rel=0.05)


def test_an_unknown_never_loosens():
    r = np.random.default_rng(3)
    kinds = dict(cost=lambda: r.uniform(0, 40), ticks_left=lambda: r.uniform(0, 90), lead=lambda: r.uniform(1, 9),
                 reserve=lambda: r.uniform(-1, 1), reserve_trend=lambda: r.normal(0, 0.1), doubt=r.random,
                 errors=lambda: list(r.uniform(0, 4, 3)))
    for trial in range(300):
        regulator, before = Regulator({}), Settings()
        for tick in range(15):
            state = {k: f() for k, f in kinds.items()}
            gone = r.choice(list(kinds)) if tick % 3 else None
            if gone:
                state[gone] = [None, float("nan"), "bad"][trial % 3]
            now = regulator.adjust(dict(state, ticks=tick))
            if gone:
                assert now.caution >= before.caution and now.pace <= before.pace
                assert gone != "cost" or now.effort <= before.effort
                assert gone not in ("doubt", "errors") or now.effort >= before.effort
            assert all(2 ** LOW[k] <= getattr(now, k) <= 2 ** HIGH[k] for k in KNOBS)
            before = now
    assert Regulator({}).adjust({}) == Settings()


def test_a_stale_reading_changes_nothing():
    regulator = Regulator(LIMITS)
    now = drive(regulator, 5)[-1]
    assert regulator.adjust(dict(CALM, ticks=4, errors=[4])) == now
    assert regulator.adjust(dict(CALM, ticks=2, errors=[4])) == now
    assert regulator.adjust(dict(CALM, ticks=4, cost=99)).stop


def test_a_flickering_input_does_not_make_the_settings_swing():
    regulator = Regulator({})
    seen = [regulator.adjust(dict(CALM, ticks=i, errors=[3.0 if i % 2 else 1.0])) for i in range(80)]
    swing = lambda part: max(np.ptp(np.log2([getattr(s, k) for s in part])) for k in ("caution", "pace"))
    assert swing(seen[-10:]) < 0.1 * swing(seen[:10])


def test_caution_that_feeds_back_on_errors_settles():
    """More caution lowers the errors two ticks later, which lowers caution: the set-up that makes a poor regulator hunt."""
    regulator, past = Regulator({}), [1.0] * 3
    for tick in range(120):
        now = regulator.adjust(dict(CALM, ticks=tick, errors=[1 + 2 / past[-3]]))
        past.append(now.caution)
    assert np.ptp(np.log2(past[-30:])) < 0.1


def test_stage_6_comparison_beats_random_timing():
    """600 fresh cases were used for the reported result. These are 200 others, to keep the behaviour from slipping."""
    rows = practice.compare(range(800_000, 800_200), ticks=practice.LONG, shuffles=2)
    for control in ("shuffled in time", "shifted in time", "its average, held", "never adjusted"):
        saving, low, _ = practice.margin(rows, control)
        assert saving > 0 and low > 0, control
