import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
from judge.scoring import Marks, compare, table

MARKS = Marks(less_harm=0.15)


def rows(**arms):
    return [(a, c, float(h), 1.0) for a, harms in arms.items() for c, h in enumerate(harms)]


def test_a_clear_gain_passes_and_a_small_one_does_not():
    base = np.random.default_rng(1).gamma(2, 50, 60)
    assert compare(rows(eic=base * 0.7, a=base, b=base * 1.1), "eic", ("a", "b"), MARKS)["passed"]
    small = compare(rows(eic=base * 0.9, a=base), "eic", ("a",), MARKS)
    assert not small["checks"]["less_harm"] and small["checks"]["range_above_zero"]


def test_better_on_average_but_worse_in_the_worst_cases_fails():
    rival = np.full(100, 50.0)
    mine = np.r_[np.full(95, 10.0), np.full(5, 300.0)]
    got = compare(rows(eic=mine, a=rival), "eic", ("a",), MARKS)
    assert got["checks"]["less_harm"] and not got["checks"]["worst_no_worse"] and not got["passed"]


def test_too_few_cases_never_pass():
    assert not compare(rows(eic=[1] * 59, a=[9] * 59), "eic", ("a",), MARKS)["passed"]


def test_range_excludes_zero_by_luck_about_as_often_as_it_says():
    r, wins = np.random.default_rng(2), 0
    for k in range(200):
        wins += compare(rows(eic=r.gamma(2, 50, 60), a=r.gamma(2, 50, 60)), "eic", ("a",), MARKS, seed=k)["checks"]["range_above_zero"]
    assert wins <= 14           # 2.5% expected, 5 of 200; 14 or more has chance under 0.001


def test_missing_repeated_and_unusable_results_stop_the_scoring():
    for bad in ([("eic", 0, 1.0, 1.0)], rows(eic=[1], a=[1]) + [("a", 0, 1.0, 1.0)], [("eic", 0, float("nan"), 1.0), ("a", 0, 1.0, 1.0)]):
        with pytest.raises(ValueError):
            table(bad, ("eic", "a"))
