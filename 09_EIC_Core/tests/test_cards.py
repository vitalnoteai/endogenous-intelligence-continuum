"""The cards say only what stands in the records, keep what is unknown unknown, and change nothing unless switched on."""
import csv
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "cards"), str(ROOT / "practice")]

import read_records as reader                                            # noqa: E402
from eic.foundation import cards, uses                                   # noqa: E402
from eic.foundation.binding import reading                               # noqa: E402
from eic.foundation.forecasts import Stated, claims                      # noqa: E402

ROWS = list(csv.DictReader(open(cards.TABLE, encoding="utf-8", newline="")))
RECORDS = reader.records()
READ = reading()
KINDS = {c: int(k) for c, k in zip(READ.ids, READ.kind)}


def test_the_table_is_what_the_records_give():
    assert reader.text(reader.rows()) == cards.TABLE.read_text(encoding="utf-8")


def test_every_word_and_number_stands_in_its_record():
    for r in ROWS:
        if r["rule"] == "link":
            continue
        assert r["words"] in RECORDS[r["class"]][1][int(r["field"])]
        assert r["rule"] and r["scope"] in ("class", "quantity", "example")


def test_numbers_of_one_organ_or_trial_never_count_as_facts_of_the_class():
    assert all(r["scope"] == "example" for r in ROWS if r["rule"] == "parameter row")
    for id in RECORDS:
        for rows in cards.of(id).values():
            assert rows == cards.UNKNOWN or all(r["scope"] != "example" for r in rows)


def test_what_was_not_read_is_unknown_and_weighs_nothing():
    silent = next(c for c in READ.ids if cards.ways(c)["amount"] == cards.UNKNOWN)
    assert Stated(READ, relied=0.9).speaks("amount", "each")[READ.at[silent]] == 1.0
    assert Stated(READ, relied=0.9).speaks("amount", "each")[-1] == 1.0        # and "none of these" too


def test_cards_not_relied_on_weigh_nothing():
    for slot, way in (("ended by", "itself"), ("condition", "before"), ("amount", "each")):
        assert np.allclose(Stated(READ, relied=0.0).speaks(slot, way), 1.0)


def test_a_statement_speaks_for_what_it_says_and_against_the_rest():
    v, ids = Stated(READ, relied=0.5).speaks("ended by", "itself"), READ.at
    assert v[ids["BCSO:0508"]] > 1 > v[ids["BCSO:0055"]]                       # a refractory state passes by itself; what is consumed is taken away


@pytest.mark.parametrize("how", ["classes", "same kind", "values"])
def test_controls_keep_what_they_claim_to_keep(how):
    real, other = cards.dealt("as it is", 0, KINDS), cards.dealt(how, 1, KINDS)
    pile = lambda held, slot: sorted(map(str, (sorted(v[slot]) if v[slot] != cards.UNKNOWN else "" for v in held.values())))
    assert real != other
    for slot in cards.WAYS:
        assert pile(real, slot) == pile(other, slot)
        if how == "values":
            assert all((real[c][slot] == cards.UNKNOWN) == (other[c][slot] == cards.UNKNOWN) for c in real)
        if how == "same kind":
            for k in set(KINDS.values()):
                some = lambda held: {c: v for c, v in held.items() if KINDS[c] == k}
                assert pile(some(real), slot) == pile(some(other), slot)


def test_signs_and_factors_of_terms():
    assert reader.what("-", "k·x", "x") == ["back"]
    assert reader.what("-", "k·u(t)·x", "x") == ["taken"]
    assert reader.what("+", "s(t)", "x") == ["put in"]
    assert reader.what("+", "a·x", "x") == ["itself"]
    assert reader.what("+", "f(x, u)", "x") == ["unclear"]
    assert reader.what("+", "k·(goal - x)", "x") == ["back"]


def test_what_an_explanation_claims():
    tired = "(0 if 0 < x[@1] else s + x[@0])"
    assert claims("lift", tired, "0", ("lift", "rest"), "{} < 3") == [("amount", "each"), ("ended by", "other")]
    assert claims("lift", tired, "0", ("lift", "(waited)"), "{} < 3") == [("amount", "each"), ("ended by", "itself")]
    assert claims("lift", tired, "0", ("prime", "lift"), "{} >= 3") == [("condition", "before")]


def test_off_unless_switched_on():
    assert uses.cards() is None
    uses.switch_cards(dict(deal="values", seed=1, relied=0.2))
    assert uses.cards()["seed"] == 1
    uses.switch_cards(None)
    assert uses.cards() is None


def test_a_limit_and_a_delay_named_without_a_value_become_questions_to_the_case():
    asked = {(q, r["with"]) for q, r in cards.asks("BCSO:0050")}               # reserve capacity
    assert ("what the limit is now", "BCSO:0049") in asked and ("how long the delay is", "BCSO:0227") in asked


def test_what_is_said_is_true_false_unknown_or_in_conflict(monkeypatch):
    assert cards.state("BCSO:0508", "ended by", "itself") is True
    assert cards.state("BCSO:0055", "ended by", "itself") is False
    assert cards.state("BCSO:0227", "amount", "each") == cards.UNKNOWN
    monkeypatch.setattr(cards, "ways", lambda id: {"ended by": frozenset(["never", "other"])})
    assert cards.state("BCSO:0001", "ended by", "other") == cards.CONFLICT


def test_rival_classes_keep_their_odds_and_the_option_that_none_fits():
    from eic.foundation.binding import bind
    from eic.foundation.systems import load
    from labelled import SYSTEMS
    got = cards.rivals(bind(load(SYSTEMS["hoist"].description)), "lift")
    assert len(got["candidates"]) > 1 and got["none"] > 0
    assert got["none"] + sum(c["odds"] for c in got["candidates"]) <= 1.001


def test_the_row_that_changed_a_weight_can_be_named():
    odds = np.zeros(len(READ.ids) + 1)
    odds[READ.at["BCSO:0508"]] = 1
    (found,) = Stated(READ, relied=0.5).trace(odds, "ended by", "itself")
    assert found["id"] == "BCSO:0508" and found["moved"] > 0
    assert any("Spontaneous resolution" in words for _, words in found["rows"])
