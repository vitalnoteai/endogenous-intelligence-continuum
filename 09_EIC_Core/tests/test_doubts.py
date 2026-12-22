"""Committing before anything can be tried: EIC's following of a system against the evaluator's own, and what questions are worth."""
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
from eic.foundation import doubts                                                      # noqa: E402
from eic.foundation.doubts import Commitment, Followed, Left, WAIT, possibilities      # noqa: E402
from eic.foundation.systems import load                                                # noqa: E402
from evaluator import commit                                                           # noqa: E402


def plain(name="rig", stores=(("h", "0..4", 0), ("ok", "bool", "empty")), moves=None):
    moves = moves or [("lift", ["h[a] < 4"], {"h[a]": "h[a] + 1"}), ("down", ["h[a] > 0"], {"h[a]": "h[a] - 1"}), ("grant", ["not ok[a]"], {"ok[a]": "True"}),
                      ("revoke", ["ok[a]"], {"ok[a]": "False"}), ("rest", [], {})]
    return dict(name=name, kinds=dict(unit=1), stores=[dict(name=n, index=["unit"], value=v, held=0, start=s) for n, v, s in stores],
                moves=[dict(name=n, params=dict(a="unit"), by=["a"], needs=a, sets=b) for n, a, b in moves], limits=[], purposes=[])


def test_two_readings_agree_on_random_courses():
    d = plain()
    system, rng = load(d), random.Random(4)
    f, some = Followed(system), [None, *possibilities(system)]
    refused = 0
    for _ in range(6000):
        left = rng.choice(some)
        live = commit.Live(dict(description=d, hidden=left and vars(left)))
        at = f.start, 0, ()
        for _ in range(8):
            move = rng.choice([*f.names, WAIT])
            at, done = f.step(at, move, left), live.step(move)
            assert (at is not None) == done, (left, live.history)
            if at is None:
                refused += 1
                break
            assert at[0] == tuple(live.now[n] for n in f.slot), (left, live.history)
    assert refused > 500


def case(hidden, wanted="h[a] == 3", steps=5):
    return dict(description=plain(), wanted=wanted, steps=steps, hidden=hidden and vars(hidden))


def owner(c):
    def ask(part, sort):
        said = commit.answer(c, part, sort)
        return said and Left(part, sort, **said)
    return ask


def test_the_right_question_turns_a_failure_into_a_course_that_holds():
    left = Left("lift", doubts.RUNS_OUT, 2, "rest")
    c = case(left)
    it = Commitment(load(c["description"]), c["wanted"], c["steps"])
    assert not commit.holds(c, it.settle(owner(c), 0)["course"])
    got = it.settle(owner(c), 1, lean={("lift", doubts.RUNS_OUT): 50})
    assert got["asked"][0]["question"] == ("lift", doubts.RUNS_OUT) and commit.holds(c, got["course"]) and got["sure"] == 1


def test_all_that_can_be_mended_is_mended_when_every_question_may_be_asked():
    system = load(plain())
    it = Commitment(system, "h[a] == 2", 5)
    for left in it.left:
        c = case(left, "h[a] == 2")
        got = it.settle(owner(c), 99)
        assert commit.holds(c, got["course"]) == bool(it.works[:, it.left.index(left)].any()), left


def test_nothing_is_asked_that_could_not_change_the_course():
    it = Commitment(load(plain()), "h[a] == 2", 5)
    asked = {a["question"] for a in it.settle(lambda *_: None, 99)["asked"]}
    assert asked and not any(part in ("ok", "revoke", "grant") for part, _ in asked)


def test_cards_change_odds_and_never_answer():
    it = Commitment(load(plain()), "h[a] == 3", 5)
    even, leant = it.odds(), it.odds({("lift", doubts.LATE): 9})
    assert even.sum() == pytest.approx(1) and leant.sum() == pytest.approx(1) and (leant > 0).all() and leant[0] == even[0]


def test_an_answer_nobody_thought_of_is_not_forced_into_one_that_was():
    it = Commitment(load(plain()), "h[a] == 3", 5)
    with pytest.raises(ValueError):
        it.told(it.odds(), ("lift", doubts.LATE), Left("lift", doubts.LATE, 9))


def test_a_case_waits_for_its_answer_goes_on_from_it_and_falls_when_it_is_taken_back():
    from eic.foundation import EIC
    from eic.foundation.journal import trace
    eic, left = EIC(), Left("lift", doubts.RUNS_OUT, 2, "rest")
    case_ = eic.ask("rig", plain())
    asked = []
    while (got := eic.commit("rig", "h[a] == 3", 5, questions=9))["waiting_for"]:
        q = got["waiting_for"]
        asked.append((q["part"], q["sort"]))
        assert len(asked) == len(set(asked)) < 10
        doubts.told(case_, q["part"], q["sort"], left if asked[-1] == (left.part, left.sort) else None)
    assert (left.part, left.sort) in asked and got["sure"] == 1 and commit.holds(case(left), got["course"])
    assert {"04", "08"} <= {x["stage"] for x in trace(case_)}
    case_.withdraw("left out:lift:" + doubts.RUNS_OUT, "it was a mistake")
    assert case_.value("committed") is None
