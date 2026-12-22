"""Care pathways and what follows from how a system answers. Practice systems only: the code works, no stage score."""
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parents[1] / "practice")]
from eic import act, pathway, reserve  # noqa: E402
from eic.contracts import Course, Reading  # noqa: E402
from eic.equations import LAWS  # noqa: E402
from eic.ontology import load  # noqa: E402
from eic.picture import CAPACITY, EFFORT, FUNCTION, POOL, RESERVE  # noqa: E402

BCSO = load()
FIX = ("act", "fix", ())


def test_bcso_sets_which_steps_wait_for_what_and_wrong_links_lose_it():
    known = pathway.rules(BCSO)
    assert known.open == frozenset(pathway.AIMS) and known.before and any(known.needs.values())
    shuffled = pathway.rules(BCSO.scrambled(1))
    assert (shuffled.open, shuffled.before, shuffled.needs) != (known.open, known.before, known.needs)
    assert pathway.rules(BCSO.reworded(LAWS, 1)) != known or pathway.rules(BCSO.swapped([FUNCTION, EFFORT], 1)) == known


def played(lack):
    lack = np.array([lack] * 4, float)
    whole = np.ones(lack.shape)
    return Course({FUNCTION: 1 - lack, EFFORT: whole, POOL: 1 - lack, RESERVE: 2 - 3 * lack, CAPACITY: 3 * (1 - lack)},
                  lack > 0, whole, lack > 1, np.zeros(4, bool))


def courses(with_it, without, *, odds=1.0, done=()):
    """One rival whose course is given, so that only the questions asked about the move are tested."""
    rival = SimpleNamespace(links=BCSO.links[:3], course=lambda many, ticks: [played(with_it if acts else without) for acts in many],
                            _case=SimpleNamespace(acts=done))
    c = object.__new__(pathway.Courses)
    c.game = SimpleNamespace(view=np.array([odds, 1 - odds]), rivals=[rival, rival], cures=[FIX, None], repairs=[FIX],
                             moves=[("act", "fix", {})], permitted=lambda *_: True, in_time=lambda _: True)
    c.whole, c.staged = False, set()
    c.brief, c.now, c.left = dict(moves=dict(fix=dict(ticks=1, kind="act"), look=dict(ticks=1, kind="test"))), 10, 6
    c._grounds, c._acts, c._idle, c.known = {}, {}, None, set(BCSO.links)
    return c


def test_a_move_is_ruled_out_in_a_state_it_would_tip_over():
    fails, holds, brief_dip = [0, .2, .6, .8, .9, .9], [0] * 6, [0, .9, 0, 0, 0, 0]
    assert courses(fails, holds).grounds(FIX) == dict(P007=reserve.FALSE, P018=reserve.FALSE)
    assert courses(holds, fails).grounds(FIX) == dict(P007=reserve.TRUE, P018=reserve.TRUE)
    assert courses(brief_dip, holds).grounds(FIX)["P007"] == reserve.TRUE           # an interruption is not a collapse
    assert courses(fails, fails).grounds(FIX)["P007"] == reserve.TRUE               # lost either way: the move did not do it


def test_a_repair_is_not_made_again_unless_the_failure_is_shown_to_be_back():
    done = ((8, dict(move="fix", arguments={})),)
    since = (Reading(9, {}, (dict(move="look", arguments={}, found="x"),)),)
    assert courses([0] * 6, [0] * 6, odds=0.3).again(FIX, ())                        # never made
    assert not courses([0] * 6, [0] * 6, odds=0.6, done=done).again(FIX, ())
    assert courses([0] * 6, [0] * 6, odds=0.6, done=done).again(FIX, since)          # a test has looked since
    assert courses([0] * 6, [0] * 6, odds=0.9, done=done).again(FIX, ())


@pytest.mark.parametrize("seen, matched, word, because", [
    (5.0, True, reserve.UNKNOWN, None),            # answered as foretold. Whether it also did harm was not measured
    (9.9, False, "true", "nonresponse"), (14.0, False, "true", "paradoxical_response"), (9.9, None, reserve.UNKNOWN, None)])
def test_no_answer_or_the_wrong_answer_reopens_the_diagnosis(seen, matched, word, because):
    facts = act._response("act", dict(a=(4.0, 6.0)), dict(a=(9.0, 11.0)), dict(a=seen), matched)
    assert act.evaluate(act.REOPENS, facts) == (reserve.FALSE if matched else word)
    assert because is None or facts[because]
