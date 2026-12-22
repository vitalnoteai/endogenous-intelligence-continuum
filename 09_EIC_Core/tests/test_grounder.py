"""Box 2 through its entry point: every branch, and the ways its input fails."""
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic.cases import run
from eic.contracts import Reading, Settings, Stake
from eic.grounder import ground
from eic.ontology import Link, Ontology, load
from synthetic import SyntheticWorld

FREE = Stake("BCSO:0025", "the output", permissions=dict.fromkeys(SyntheticWorld.moves, "free"))
BCSO = load()
PERFORMANCE, REGULATED, EFFORT = "BCSO:0025", "BCSO:0027", "BCSO:0042"


@lru_cache(maxsize=None)
def case(seed, cause="alpha"):
    world = SyntheticWorld(seed=seed, cause=cause)
    return run(world, seed=seed, answer_key=True)[0], world


def look(episode, tick=None, ontology=BCSO, stake=FREE, readings=None, settings=Settings(), practice=()):
    return ground(ontology, episode.brief, stake, readings or episode.readings[:tick], settings, practice)


@lru_cache(maxsize=1)
def taught():
    return tuple(case(f"taught/{i}", None)[0] for i in range(20))


def right(ontology, seeds, cause, practice=None):
    practice = taught() if practice is None else practice
    hits = [look(e, ontology=ontology if isinstance(ontology, Ontology) else ontology(s), practice=practice).roles[n].role == role
            for s in seeds for e in [case(s, cause)[0]] for n, role in e.key["roles"].items()]
    return sum(hits) / len(hits)


def test_roles_are_right_when_something_happened_and_wrong_links_destroy_it():
    seeds = [f"g/{i}" for i in range(25)]
    classes = {r for r in case("g/0", "gamma")[0].key["roles"].values() if r}
    assert right(BCSO, seeds, "gamma") >= 0.95
    assert right(BCSO, seeds, "strain") >= 0.8
    assert right(BCSO, seeds, "gamma", practice=()) >= 0.75        # without knowing how many signals show each role
    assert right(lambda s: BCSO.scrambled(s), seeds, "gamma") <= 0.3
    assert right(lambda s: BCSO.swapped(classes, s), seeds, "gamma") <= 0.3


def test_practice_on_another_system_teaches_nothing():
    episode, _ = case("g/6", "gamma")
    other = tuple(replace(e, brief={**e.brief, "moves": {}}) for e in taught())
    assert look(episode, practice=other).roles == look(episode).roles != look(episode, practice=taught()).roles


def test_exchanging_the_links_of_two_classes_exchanges_the_roles():
    swap = {REGULATED: EFFORT, EFFORT: REGULATED}
    links = tuple(Link(swap.get(k.source, k.source), k.relation, swap.get(k.target, k.target)) for k in BCSO.links)
    episode, _ = case("g/3", "gamma")
    before, after = look(episode), look(episode, ontology=Ontology(BCSO.labels, links))
    assert EFFORT in [r.role for r in before.roles.values()]
    for name, role in before.roles.items():
        assert after.roles[name].role == swap.get(role.role, role.role)


def test_unit_and_scale_do_not_matter():
    episode, _ = case("g/4", "gamma")
    scaled = tuple(Reading(r.tick, {n: None if v is None else v * 1000 for n, v in r.signals.items()}, r.results)
                   for r in episode.readings)
    assert {n: r.role for n, r in look(episode).roles.items()} == \
           {n: r.role for n, r in look(episode, readings=scaled).roles.items()}


def test_a_quiet_case_is_unknown_and_not_handed_to_the_inventor():
    episode, _ = case("quiet/1", "none")
    seen = look(episode)
    assert all(r.role is None and r.sure < 0.5 for r in seen.roles.values())
    assert seen.unfit == () and seen.push is None and set(seen.hidden.values()) == {None}


def test_a_signal_no_role_explains_goes_to_the_inventor():
    found = 0
    for i in range(20):
        episode, _ = case(f"g/{i}", "gamma")
        seen = look(episode)
        decoy = next(n for n, r in episode.key["roles"].items() if r is None)
        found += decoy in seen.unfit
        assert all(seen.roles[n].role is None for n in seen.unfit)
    assert found >= 10


def test_a_tie_gets_a_safe_push_and_only_if_free_and_undoable():
    ties = [e for i in range(20) for e in [case(f"tie/{i}", "strain")[0]] if look(e, 22).push]
    assert ties
    for episode in ties:
        assert look(episode, 22).push == dict(move="support", arguments={})
        ask = Stake("BCSO:0025", "the output", permissions=dict(support="ask", rebuild="free"))
        assert look(episode, 22, stake=ask).push is None
        ban = Stake("BCSO:0025", "the output", permissions=FREE.permissions,
                    limits=(dict(name="none", rank=1, forbid=dict(move="support")),))
        assert look(episode, 22, stake=ban).push is None


def test_our_own_push_is_taken_back_out():
    """A step in every signal just after our act must not be read as a disturbance."""
    episode, _ = case("quiet/2", "none")
    act = (dict(move="support", arguments={}, done=True),)
    def shifted(results):
        return tuple(Reading(r.tick, {n: v if v is None or r.tick <= 30 else v * 1.4 for n, v in r.signals.items()},
                             results if r.tick == 30 else ()) for r in episode.readings)
    assert look(episode, readings=shifted(())).push            # unexplained: something happened, and roles are tied
    seen = look(episode, readings=shifted(act))
    assert seen.push is None and seen.unfit == () and not any(r.role for r in seen.roles.values())


def test_hidden_roles_are_ranges_that_hold_the_truth():
    inside = total = 0
    for i in range(20):
        episode, world = case(f"g/{i}", "gamma")
        for tick in (40, 60):
            hidden, true = look(episode, tick).hidden, world.history[tick - 2]
            most = world.max_effort
            for role, value in (("BCSO:0047", true["pool"] / world.full), ("BCSO:0048", true["capacity"] / most),
                                ("BCSO:0052", true["demand"] / most), ("BCSO:0050", true["reserve"] / most)):
                if hidden[role] is not None:
                    middle, low, high = hidden[role]
                    assert low <= middle <= high
                    inside, total = inside + (low - 0.02 <= value <= high + 0.02), total + 1
    assert total > 100 and inside / total >= 0.9


def test_a_signal_that_changes_role_mid_case_asks_for_a_rebuild():
    episode, _ = case("g/3", "gamma")
    roles = {r: n for n, r in episode.key["roles"].items()}
    a, b = roles[EFFORT], roles[PERFORMANCE]
    assert not look(episode).rebuild
    base = {n: next(r.signals[n] for r in episode.readings if r.signals[n]) for n in (a, b)}
    def crossed(r):
        """From tick 48 the signal that was effort collapses to nothing and the other soars."""
        if r.tick < 48 or None in (r.signals[a], r.signals[b]):
            return r
        wave = 1 + 0.03 * (r.tick % 3 - 1)
        return Reading(r.tick, {**r.signals, a: 0.02 * base[a] * wave, b: 6 * base[b] * wave})
    seen = look(episode, readings=tuple(map(crossed, episode.readings[:55])))
    assert look(episode, 47).roles[a].role == EFFORT
    assert seen.rebuild


def test_missing_stale_and_short_input_stay_unknown():
    episode, _ = case("g/5", "gamma")
    lost, stuck = episode.brief["signals"][:2]
    broken = tuple(Reading(r.tick, {**r.signals, lost: None, stuck: 7.0}) for r in episode.readings)
    seen = look(episode, readings=broken)
    for name in (lost, stuck):
        assert seen.roles[name].role is None and seen.roles[name].sure == 0 and name not in seen.unfit
    assert any(r.role for r in seen.roles.values())
    assert all(r.role is None for r in look(episode, 4).roles.values())
    assert all(r.role is None for r in ground(BCSO, episode.brief, FREE, (), Settings()).roles.values())


def test_more_caution_names_fewer_roles():
    named = [sum(r.role is not None for i in range(15) for r in
                 look(case(f"g/{i}", "strain")[0], 30, settings=Settings(caution=c)).roles.values()) for c in (1, 20)]
    assert named[1] < named[0]
