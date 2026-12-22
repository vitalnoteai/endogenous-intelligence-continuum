"""Which roles go together: handed on by the Grounder, and used by the Compiler to refuse a fault that no signal shows."""
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
from itertools import product
from pathlib import Path
import math
import sys

import pytest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from develop import STAKE, practice
from eic import cases, cause_finder
from eic.compiler import NONE, compile_models
from eic.contracts import Settings, pack
from eic.grounder import ground
from eic.ontology import load
from synthetic import SyntheticWorld

BCSO, EFFORT = load(), "BCSO:0042"
taught = lru_cache(maxsize=1)(lambda: practice(30))


@lru_cache(maxsize=None)
def quiet(seed, ticks=33):
    """A system with nothing wrong, and what the Grounder makes of it."""
    episode, _ = cases.run(SyntheticWorld(seed=seed, cause="none"), seed=seed)
    readings = episode.readings[:ticks]
    return episode.brief, readings, ground(BCSO, episode.brief, STAKE, readings, Settings(), taught())


def odds(brief, readings, grounding):
    return {m.cause: m.odds for m in compile_models(BCSO, brief, grounding, readings, taught(), Settings())}


def test_the_whole_says_the_same_of_each_signal_as_the_signal_alone():
    _, _, g = quiet(61001)
    chance = defaultdict(float)
    for p, chosen in g.together:
        for s, word in chosen.items():
            for role, share in word:
                chance[s, role] += p * share
    said = sum(p for p, _ in g.together)
    assert 0.99 < said <= 1 + 1e-9 and list(g.together) == sorted(g.together, key=lambda x: -x[0])
    for s, r in g.roles.items():
        for role, p in r.ranked:
            assert chance[s, role] == pytest.approx(p, abs=1 - said + 1e-6)
    pack(g)


def test_practice_says_that_some_signal_shows_effort_though_no_one_signal_is_known_to():
    _, _, g = quiet(61001)
    alone = math.prod(1 - dict(r.ranked).get(EFFORT, 0) for r in g.roles.values())
    whole = sum(p for p, chosen in g.together if not any(role == EFFORT for word in chosen.values() for role, _ in word))
    assert alone > 0.2 and whole < 0.02


def test_a_fault_that_no_signal_shows_is_not_believed_when_one_of_them_must():
    before = after = 0
    for seed in (61001, 61022, 61023, 61025):
        brief, readings, g = quiet(seed)
        apart, whole = odds(brief, readings, replace(g, together=())), odds(brief, readings, g)
        assert whole[NONE] > apart[NONE]
        before, after = before + apart[NONE] / 4, after + whole[NONE] / 4
    assert after > before + 0.1


def test_doubts_that_have_nothing_to_do_with_each_other_give_the_old_answer():
    brief, readings, g = quiet(61001)
    kept = {s: {role: p for role, p in r.ranked if p > 0.05} for s, r in g.roles.items()}
    rows = [[*((p, ((role, 1.0),)) for role, p in ways.items()), (1 - sum(ways.values()), ())] for ways in kept.values()]
    apart = tuple((math.prod(p for p, _ in row), dict(zip(kept, (word for _, word in row)))) for row in product(*rows))
    old, new = odds(brief, readings, replace(g, together=())), odds(brief, readings, replace(g, together=apart))
    for cause in old:
        assert new[cause] == pytest.approx(old[cause], abs=0.02)


def test_what_was_not_handed_over_is_not_taken_for_impossible():
    brief, readings, g = quiet(61001)
    few = odds(brief, readings, replace(g, together=g.together[:1]))
    assert all(math.isfinite(v) for v in few.values()) and sum(few.values()) == pytest.approx(1)


def test_a_changed_role_does_not_keep_the_old_whole():
    _, _, g = quiet(61001)
    assert all(not way.together for _, _, *ways in cause_finder._swap_roles(g, None) for way in ways)
