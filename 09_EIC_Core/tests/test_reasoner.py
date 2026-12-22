"""Box 4 of the flow map, through reason(). Synthetic practice cases: the code works, no stage score."""
from dataclasses import replace
import math

import numpy as np

from test_compiler import BCSO, EFFORT, PRACTICE, RESERVE, case, compiled
from eic.compiler import NONE, UNKNOWN
from eic.contracts import Problem, Settings, Stake
from eic.ontology import Link
from eic.reasoner import reason
from synthetic import CAUSES

MOVES = ("look_ab", "look_cd", "look_deep", "support", "mend", "rebuild")
STAKE = Stake("BCSO:0025", "keep output up", permissions=dict.fromkeys(MOVES, "free"), fallback=("support",))
WRONG = Problem(True, "level", "missing_answer", None, 5.0)


def told(episode, *results):
    """The same case with finished test results written into its readings."""
    found = {}
    for tick, move, report in results:
        found.setdefault(tick, []).append(dict(move=move, arguments={}, **report))
    return replace(episode, readings=tuple(replace(r, results=tuple(found.get(r.tick, r.results))) for r in episode.readings))


def answer(episode, shown, problem=WRONG, settings=Settings(), ontology=BCSO, stake=STAKE, models=None):
    models = compiled(episode, shown) if models is None else models
    return reason(ontology, models, episode.brief, problem, stake, episode.readings[:shown], settings)


def odds(a):
    return {h.cause: h.odds for h in a.rivals}


CASE = case("unit-reason", cause="alpha", ticks=60)


def test_equal_rivals_ask_for_a_test_that_could_prove_each_wrong():
    a = answer(CASE, 26)
    assert a.source == "eic" and not a.proven and a.state == "distinguish"
    assert math.isclose(sum(h.odds for h in a.rivals), 1, abs_tol=1e-9)
    assert [h.odds for h in a.rivals] == sorted((h.odds for h in a.rivals), reverse=True)
    lead = a.rivals[0]
    assert lead.test["move"] in MOVES[:3]
    assert math.isclose(sum(lead.predicts["look_ab"]["sign"].values()), 1, abs_tol=1e-9)


def test_results_move_the_odds_by_the_accuracy_practice_has_shown():
    before = odds(answer(CASE, 26))
    ab = odds(answer(told(CASE, (24, "look_ab", dict(sign=True))), 26))
    assert ab["alpha"] > before["alpha"] and ab.get("gamma", 0) < before["gamma"] / 2
    deep = answer(told(CASE, (24, "look_ab", dict(sign=True)), (25, "look_deep", dict(found="alpha"))), 26)
    assert deep.state == "commit" and deep.rivals[0].cause == "alpha"
    assert deep.rivals[0].repair == dict(move="mend", arguments=dict(site="alpha"))
    # A test run before the fault began says little about it.
    early = odds(answer(told(CASE, (2, "look_deep", dict(found=None))), 26))
    late = odds(answer(told(CASE, (25, "look_deep", dict(found=None))), 26))
    assert sum(early.get(c, 0) for c in CAUSES) > sum(late.get(c, 0) for c in CAUSES)


def test_contradictory_results_leave_doubt():
    a = answer(told(CASE, (23, "look_ab", dict(sign=True)), (24, "look_ab", dict(sign=False)),
                    (25, "look_cd", dict(sign=True)), (26, "look_cd", dict(sign=False))), 27)
    assert a.state == "distinguish" and a.rivals[0].odds < 0.7


def test_ubsrl_removes_only_what_is_false():
    models = compiled(CASE, 26)
    elsewhere = BCSO.replace(Link(EFFORT, "BCSOR:023", RESERVE), Link(EFFORT, "BCSOR:017", RESERVE))
    kept = odds(answer(CASE, 26, ontology=elsewhere, models=models))
    assert not set(CAUSES) & set(kept)                              # built on a link that does not hold
    assert UNKNOWN in kept
    sure = odds(answer(told(CASE, *[(t, "look_deep", dict(found="alpha")) for t in (22, 23, 24, 25)]), 26))
    assert "alpha" in sure and "gamma" not in sure


def test_nothing_left_or_nothing_known_is_revise():
    assert answer(CASE, 26, models=()).state == "revise"
    only = [m for m in compiled(CASE, 26) if m.cause == UNKNOWN]
    assert answer(CASE, 26, models=only).state == "revise"


def test_no_time_left_to_test_and_repair():
    assert answer(CASE, 59).state == "out_of_time"


def test_untrusted_signals_never_commit():
    sure = told(CASE, (24, "look_ab", dict(sign=True)), (25, "look_deep", dict(found="alpha")))
    assert answer(sure, 26, Problem(None, None, None, None, None)).state != "commit"


def test_caution_raises_the_odds_needed():
    likely = told(CASE, (24, "look_deep", dict(found="alpha")))
    top = answer(likely, 26).rivals[0].odds
    assert answer(likely, 26, settings=Settings(caution=0.5)).state == "commit"
    assert answer(likely, 26, settings=Settings(caution=100.0)).state != "commit" or top >= 0.99


def test_too_many_rivals_keep_what_changes_the_action_and_the_lost_odds_stay_visible():
    a = answer(CASE, 26, settings=Settings(effort=0.5))
    assert len(a.rivals) == 3 and UNKNOWN in odds(a)
    assert math.isclose(sum(h.odds for h in a.rivals), 1, abs_tol=1e-9)


def test_forbidden_tests_are_not_offered():
    a = answer(CASE, 26, stake=replace(STAKE, permissions=dict(STAKE.permissions, look_deep="never")))
    assert all("look_deep" not in h.predicts and h.test["move"] != "look_deep" for h in a.rivals)


def test_odds_are_about_right_on_fresh_cases():
    pairs = []
    for i in range(30):
        e = case(f"unit-odds{i}", True)
        for shown in (20, 34):
            key = e.key
            sound = shown <= key["onset"] or shown >= (key["repaired_at"] or math.inf) \
                or key["cause"] == "strain" and shown >= key["onset"] + 15
            truth = NONE if sound else key["cause"]
            top = answer(e, shown).rivals[0]
            pairs.append((top.odds, top.cause == truth))
    claimed, right = np.mean(pairs, axis=0)
    assert abs(claimed - right) < 0.15 and right > 0.55
