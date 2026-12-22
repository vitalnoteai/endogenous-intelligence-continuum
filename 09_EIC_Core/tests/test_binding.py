"""Matching parts of an unknown system to BCSO classes, the forecasts made from candidate links, and the three switches."""
from itertools import product
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]

from eic import ontology                                                                                     # noqa: E402
from eic.foundation import binding, mechanics, mechanisms, uses                                              # noqa: E402
from eic.foundation.binding import ACT, STATE, UNSEEN, Binding, Rates, Reading, Tie, bind                     # noqa: E402
from eic.foundation.forecasts import START, Belief, Forecasts, trust                                          # noqa: E402
from eic.foundation.laws import Law, Memory, SIGHT, PAST                                                      # noqa: E402
from eic.foundation.operate import replace_law                                                                # noqa: E402
from eic.foundation.systems import load                                                                       # noqa: E402
from labelled import SYSTEMS                                                                                  # noqa: E402

DRAWN = "(s + x[@0])"
REFILLED = "(0 if 0 < x[@1] else s + x[@0])"


@pytest.fixture(autouse=True)
def as_before():
    held = uses.switch()
    yield
    uses.switch(**held)


def small(links, n=5):
    """A little ontology of `n` classes, half of them things done and half of them things kept."""
    labels = {f"C:{i}": f"class {i}" for i in range(n)}
    roots = [ontology.Link(f"C:{i}", "is_a", "ACT:Event" if i % 2 else "KEPT:Quality") for i in range(n)]
    return ontology.Ontology(labels, tuple(roots) + tuple(ontology.Link(*x) for x in links))


RATES = Rates({("lowers", "uses"): 0.6, ("raises", "fills"): 0.7, ("undoes", "undoes"): 0.5}, {(ACT, ACT): 0.8, (ACT, STATE): 0.1, (ACT, ""): 0.1, (STATE, ACT): 0.1, (STATE, STATE): 0.8, (STATE, ""): 0.1}, 0.3)
LINKS = [("C:1", "BCSOR:015", "C:0"), ("C:3", "BCSOR:017", "C:0"), ("C:1", "BCSOR:015", "C:2"), ("C:3", "BCSOR:126", "C:1")]


def exact(what, ties, read):
    """The odds by going through every way to give the parts classes."""
    names, n = sorted(what), len(read.ids) + 1
    out = {p: np.zeros(n) for p in names}
    for one in product(range(n), repeat=len(names)):
        of = dict(zip(names, one))
        w = np.prod([read.prior(what[p])[of[p]] for p in names]) * np.prod([read.speaks[t.sort][of[t.source], of[t.target]] for t in ties])
        for p in names:
            out[p][of[p]] += w
    return {p: v / v.sum() for p, v in out.items()}


def test_the_odds_are_those_of_going_through_every_possibility():
    read = Reading(small(LINKS), RATES)
    what = {"draw": ACT, "fill": ACT, "level": STATE}
    ties = [Tie("draw", "lowers", "level"), Tie("fill", "raises", "level")]
    got, want = Binding(what, ties, read), exact(what, ties, read)
    assert got.settled
    for p in what:
        assert np.allclose(got.odds[p], want[p], atol=1e-6) and got.odds[p].sum() == pytest.approx(1)
    assert got.candidates("draw", 1)[0]["id"] == "C:1" and got.candidates("fill", 1)[0]["id"] == "C:3"


def test_what_is_seen_moves_the_odds_and_nothing_seen_leaves_them():
    read = Reading(small(LINKS), RATES)
    alone, tied = Binding({"m": ACT, "s": STATE}, [], read), Binding({"m": ACT, "s": STATE}, [Tie("m", "lowers", "s")], read)
    assert np.allclose(alone.odds["m"], read.prior(ACT) / read.prior(ACT).sum())
    assert tied.odds["m"][read.at["C:1"]] > alone.odds["m"][read.at["C:1"]]


def test_names_say_nothing():
    import json
    d = SYSTEMS["stock"].description
    other = json.loads(json.dumps(d))
    for m in other["moves"]:
        m["name"] = {"use": "zeta", "refill": "alpha", "order": "mid"}.get(m["name"], m["name"])
    a, b = bind(load(d)), bind(load(other))
    for old, new in (("use", "zeta"), ("refill", "alpha"), ("s", "s")):
        assert np.allclose(a.odds[old], b.odds[new], atol=1e-5)


def test_a_part_has_several_candidates_and_may_be_none_of_them():
    said = bind(load(SYSTEMS["stock"].description)).said()
    for p in said["parts"].values():
        assert len(p["candidates"]) > 1 and p["none"] > 0
        assert sum(c["odds"] for c in p["candidates"]) + p["none"] + p["others"] == pytest.approx(1, abs=0.01)
    assert all({"source", "sort", "target", "seen"} == set(e) for e in said["evidence"])


def test_a_change_that_never_came_is_no_evidence():
    system = load(SYSTEMS["hoist"].description)
    never = [dict(move="lift", before={"h[0]": 2}, after={"h[0]": 2})] * 3
    assert Tie("lift", "raises", "h") in binding.ties(system) and Tie("lift", "raises", "h") not in binding.ties(system, never)


# ---- forecasts

def one_class(names, read):
    """A binding in which the class of every part is certain."""
    b = Binding({p: ACT for p in names}, [], read)
    for p, c in names.items():
        b.odds[p] = np.zeros(len(read.ids) + 1)
        b.odds[p][read.at[c]] = 1
    return b


def test_a_link_counts_with_its_direction_and_both_ends():
    read = Reading(small(LINKS), RATES)
    right, turned = (Forecasts(one_class(dict(zip(("a", "b", "asked"), c)), read)) for c in (("C:1", "C:3", "C:1"), ("C:3", "C:1", "C:1")))
    claim = "asked", REFILLED, "0", ("a", "b"), "{} < 2"
    assert right.weight(*claim) > turned.weight(*claim)
    # C:3 fills C:0 alone; once the user draws on another record the two no longer meet in one thing
    apart = Reading(small([("C:1", "BCSOR:015", "C:2"), ("C:3", "BCSOR:017", "C:0")]), RATES)
    met = Reading(small([("C:1", "BCSOR:015", "C:0"), ("C:3", "BCSOR:017", "C:0")]), RATES)
    of = {"a": "C:1", "b": "C:3", "asked": "C:1"}
    assert Forecasts(one_class(of, met)).weight(*claim) > Forecasts(one_class(of, apart)).weight(*claim)


def test_wrong_forecasts_cost_trust_and_bcso_can_never_cost_more_than_its_share():
    read = Reading(small(LINKS), RATES)
    f = Forecasts(one_class({"a": "C:1", "b": "C:3", "asked": "C:1"}, read))
    liked, disliked = (REFILLED, "0", ("a", "b"), "{} < 2"), (REFILLED, "0", ("b", "a"), "{} < 2")
    b = Belief(f, "asked", [liked, disliked])
    assert b.weight(liked) > b.weight(disliked) >= 1 - START
    assert b.shown(liked) > 0 > b.shown(disliked)
    assert trust(b.shown(disliked)) < START < trust(b.shown(liked)) and trust(0) == START
    worn = Belief(f, "asked", [liked, disliked], bits=-30)
    assert worn.weight(liked) == pytest.approx(worn.weight(disliked), abs=1e-6)


def test_evidence_decides_between_candidate_classes():
    """Two classes are open for one part. What the results rule out takes odds from the class whose link forecast it."""
    read = Reading(small(LINKS), RATES)
    b = one_class({"a": "C:1", "b": "C:3", "asked": "C:1"}, read)
    b = Binding(b.what, [], read)
    f, before = Forecasts(b), [(REFILLED, "0", ("a", "b"), "{} < 2"), (REFILLED, "0", ("b", "a"), "{} < 2")]
    left = f.after("asked", before, before[:1])
    ratio = lambda x: x.odds["a"][read.at["C:1"]] / x.odds["a"][read.at["C:3"]]
    assert ratio(left) > ratio(b) and ratio(f.after("asked", before, before[1:])) < ratio(b)


def test_candidate_links_keep_relation_direction_and_target():
    b = bind(load(SYSTEMS["stock"].description))
    whole = {(k.source, k.relation, k.target) for k in ontology.load().links}
    got = Forecasts(b).candidate_links("use")
    assert got and all((x["source"], x["relation"], x["target"]) in whole and 0 < x["odds"] <= 1 for x in got)


# ---- the switches

def test_each_switch_changes_its_own_use_only():
    lore, forms = mechanics._together(), mechanisms.known()
    from eic.foundation import meaning
    checks = meaning._links()[0]
    uses.switch(search="off")
    assert mechanics._together() != lore and mechanisms.known() == forms and meaning._links()[0] == checks
    uses.switch(search="as it is", proposals="off")
    assert mechanics._together() == lore and mechanisms.known() == [] and meaning._links()[0] == checks
    uses.switch(proposals="as it is", checks="off")
    assert mechanics._together() == lore and mechanisms.known() == forms and meaning._links()[0] == {}
    with pytest.raises(ValueError):
        uses.switch(search=dict(by="all"))
    with pytest.raises(ValueError):
        uses.switch(answers="off")


def test_shuffled_targets_keep_every_source_and_relation():
    whole = ontology.load()
    uses.switch(search={"targets": 3})
    other = uses.graph(uses.SEARCH)
    key = lambda g, *at: sorted(tuple(getattr(k, a) for a in at) for k in g.links)
    assert key(whole, "source", "relation") == key(other, "source", "relation") and key(whole, "relation", "target") == key(other, "relation", "target")
    assert key(whole, "source", "relation", "target") != key(other, "source", "relation", "target")


def test_advice_through_the_parts_sees_targets_and_pooled_advice_does_not():
    system = load(SYSTEMS["stock"].description)
    from eic.foundation.growth import Edit
    edits = [Edit("need", move=m, what=f"{s}[a] > 0") for m in ("use", "refill", "order") for s in ("s", "made")]

    def both():
        lean = mechanics.Leaning(system)
        return mechanics._together(), [lean.cost(e) for e in edits]
    pooled, leaning = both()
    assert all(-1 <= c <= 1 for c in leaning) and any(leaning)
    uses.switch(search={"targets": 1})
    other, turned = both()
    assert other == pooled and turned != leaning
    uses.switch(search="off")
    assert not any(both()[1])


def test_a_remembering_rule_can_be_set_against_one_in_sight():
    """Such a pair ended EIC with an error, since the second rule was not given the record it reads."""
    from eic.foundation.explore import Engine
    from eic.foundation.laws import Foresight
    e = Engine(load(SYSTEMS["tank"].description))
    seen = [dict(move="put", said={("level", (0,)): (1,)}, before={("level", (0,)): 0, ("valve", (0,)): False}, after={("level", (0,)): 0, ("valve", (0,)): False}, **{"with": {"a": 0}})]
    law = Law("put", ("level", ("a",)), "d if f0 else e", ("d", "e", "h"), PAST, (("s", "0"),))
    memory = Memory(e)
    other = replace_law(law, "d if v1 != 0 else e", memory, seen)
    assert other.level == SIGHT and "v1" in other.names
    s, t = (0, False), (1, False)
    (move,) = [m for m in e.system.moves if m.name == "put"]
    assert Foresight(memory, [other]).after(move, {"a": 0}, s, t, 2) == (0, False)
    assert Foresight(memory, [other]).after(move, {"a": 0}, (0, True), (1, True), 2) == (1, True)


# ---- through EIC and the evaluator

def test_forecasts_run_through_a_live_system_and_the_trust_is_kept():
    from eic.foundation import EIC, TRUST
    from evaluator.live import Port, Twin, right
    s = SYSTEMS["hoist"]
    uses.switch(proposals=dict(links="as it is", by="parts"))
    eic, twin = EIC(), Twin(s.description, s.truth)
    eic.outside.ports["move"] = port = Port(twin)
    eic.ask("rig", s.description)
    for m in s.description["moves"]:
        eic.outside.grant(m["name"], "owner", "move", m["name"], 1000, 1000)
    eic.examine("rig", port, trials=30, effort=60000, seconds=60, mode="candidate")
    rules = eic.record.open("rig").value("rules")
    assert right(rules, s.description, s.truth)[0] == 1.0
    assert any(x["supported"] and x["shown"] for x in rules) and eic.own.value(TRUST)["cases"] == ["rig"]
    before, now = bind(load(s.description)).said()["parts"], eic.matched("rig")["parts"]
    assert set(now) == set(before) and now["lift"] != before["lift"]             # what came true of the forecasts moved the odds
    assert all(sum(c["odds"] for c in p["candidates"]) + p["none"] + p["others"] == pytest.approx(1, abs=0.01) for p in now.values())


def test_the_judge_of_live_rules_knows_right_from_wrong():
    from evaluator.live import right
    s = SYSTEMS["hoist"]
    good = dict(move="lift", entry=["h", ["a"]], text="d if f0 < 3 else e", hidden=[["0 if 0 < x[2] else s + x[0]", "0"]])
    assert right([good], s.description, s.truth)[0] == 1.0
    assert right([dict(good, text="d if f0 < 2 else e")], s.description, s.truth)[0] < 1.0
    share, bare = right([], s.description, s.truth)
    assert share == bare < 1.0


def test_the_proposed_fields_stand_in_the_records():
    got = subprocess.run([sys.executable, "proposals/make_fields.py", "--check"], cwd=ROOT, capture_output=True, text=True)
    assert got.returncode == 0, got.stdout + got.stderr


def test_every_line_of_the_trace_points_at_something_that_exists():
    import csv
    import re
    mine, known = Path(__file__).read_text(encoding="utf-8"), {r["id"] for r in csv.DictReader((ROOT / "assurance" / "RUNTIME_MATRIX.csv").open(encoding="utf-8"))}
    for r in csv.DictReader((ROOT / "assurance" / "bcso_trace.csv").open(encoding="utf-8")):
        assert all(r.values()) and r["requirement"] in known
        for part in r["code"].split(";"):
            path, name = part.split(":")
            assert re.search(rf"(?m)^(def|class) {name}\b", (ROOT / path).read_text(encoding="utf-8")), part
        assert all(f"def {name}(" in mine for name in r["test"].split(";"))
