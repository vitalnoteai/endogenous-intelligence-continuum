"""Box 1 through its entry point: every branch, and the ways its input fails."""
from functools import lru_cache
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic.cases import run
from eic.contracts import Reading, Settings, Stake
from eic.problem_finder import find
from synthetic import SyntheticWorld

FREE = Stake("BCSO:0025", "the output", permissions=dict.fromkeys(SyntheticWorld.moves, "free"))


@lru_cache(maxsize=None)
def case(seed, cause=None):
    return run(SyntheticWorld(seed=seed, cause=cause), seed=seed, answer_key=True)[0]


@pytest.fixture(scope="module")
def practice():
    return tuple(case(f"practice/{i}", "none" if i % 3 else None) for i in range(30))


def look(episode, practice, tick=None, stake=FREE, readings=None):
    return find(episode.brief, stake, readings or episode.readings[:tick], practice, Settings())


def test_healthy_cases_stay_quiet_at_every_tick(practice):
    alarms = 0
    for i in range(30):
        quiet = case(f"quiet/{i}", "none")
        alarms += any(look(quiet, practice, k).present for k in range(8, 61))
    assert alarms <= 2


def test_a_fault_is_found_in_time_with_kind_onset_and_why(practice):
    for i in range(12):
        bad = case(f"bad/{i}", "alpha")
        onset = bad.key["onset"]
        first = next(k for k in range(1, 61) if look(bad, practice, k).present)
        found = look(bad, practice, first)
        assert onset < first <= onset + 20
        assert onset - 2 <= found.since <= first
        assert found.surprise in ("effort", "trend", "level") and found.gap > 1
        assert found.stuck == "missing_facts"


def flat(values, brief):
    """Hand-made readings: a lively steady signal unless `values` says otherwise."""
    return tuple(Reading(t + 1, {n: values.get(n, lambda t: 10 + 0.1 * ((t * 7) % 5 - 2))(t) for n in brief["signals"]})
                 for t in range(30))


def wiggle(t):
    return 0.1 * ((t * 7) % 5 - 2)


@pytest.mark.parametrize("change, kind", [
    (lambda t: 0.0 if t < 15 else 4 + wiggle(t), "loss"),
    (lambda t: 10 + wiggle(t) + 5 * (t >= 15), "effort"),
    (lambda t: 10 + wiggle(t) - 5 * (t >= 15), "level"),
    (lambda t: 10 + wiggle(t) - 0.4 * max(0, t - 12), "trend"),
    (lambda t: 10 + wiggle(t) * (9 if t >= 20 else 1), "spread")])
def test_each_kind_of_surprise_is_named(change, kind):
    brief = case(1).brief
    found = find(brief, FREE, flat(dict(s2=change), brief), (), Settings())
    assert (found.present, found.surprise) == (True, kind)


def test_bad_signals_are_marked_and_the_rest_still_used():
    brief = case(1).brief
    readings = flat(dict(s1=lambda t: float("nan"), s2=lambda t: 10 + wiggle(t) if t < 20 else 11.0), brief)
    found = find(brief, FREE, readings, (), Settings())
    assert set(found.untrusted) == {"s1", "s2"} and found.present is False


def test_unknown_when_most_signals_are_bad_contradict_or_the_case_is_too_short():
    brief = case(1).brief
    gone = flat({n: lambda t: None for n in ("s1", "s2", "s3")}, brief)
    whole = flat({}, brief)
    twice = whole + tuple(Reading(r.tick, {n: v + 1 for n, v in r.signals.items()}) for r in whole)
    for readings in (gone, twice, whole[:4], ()):
        found = find(brief, FREE, readings, (), Settings())
        assert found.present is None and found.stuck == "missing_facts" and found.gap is None


def test_why_stuck_follows_what_has_been_tried_and_allowed():
    bad = case("bad/0", "alpha")
    offered = [("support", {})] + [("mend", dict(site=s)) for s in ("alpha", "beta")]
    offered += [("rebuild", dict(site=s)) for s in ("gamma", "delta")]

    def after(*moves):
        done = tuple(dict(move=m, arguments=a, done=True) for m, a in moves)
        last = bad.readings[-1]
        return bad.readings[:-1] + (Reading(last.tick, last.signals, done),)

    assert look(bad, (), readings=after()).stuck == "missing_facts"
    assert look(bad, (), readings=after(("look_ab", {}))).stuck == "missing_answer"
    assert look(bad, (), readings=after(*offered)).stuck == "missing_tool"
    never = Stake("BCSO:0025", "the output", permissions=dict(look_ab="free"))
    found = look(bad, (), stake=never)
    assert found.stuck == "impossible" and "permitted" in found.why
