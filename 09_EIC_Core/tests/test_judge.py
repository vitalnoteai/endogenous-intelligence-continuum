"""The judge's custody of answers, seals and record. The runs that must be voided are plain misuse of its own calls."""
import json
from pathlib import Path
import sys

import pytest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from eic.contracts import Plan, pack
from judge.custody import AnswerKey, Record, Seals, draw_seeds, judge_run, key_matches, read_record, receipt_matches
from judge.gate import Gate
from synthetic import SyntheticWorld

PROTECTED = dict(network=True, files=True)


def plan(move="mend", horizon=5, **arguments):
    return pack(Plan("act", move, arguments, "", False, dict(cause="alpha", horizon=horizon, signals={}, result=None)))


@pytest.fixture
def run(tmp_path):
    record = Record(tmp_path / "run.jsonl")
    return record, Seals("run-1", record)


def verdict(record):
    return judge_run(read_record(record.path, record.close()), PROTECTED, True)["state"]


def test_the_key_can_be_checked_after_and_not_guessed_before():
    key = AnswerKey({"a": "beta"})
    assert key_matches(key.commitment, key.opened())
    assert key.commitment != AnswerKey({"a": "beta"}).commitment
    assert not key_matches(key.commitment, dict(key.opened(), answers='{"a":"alpha"}'))
    assert len(set(draw_seeds(100))) == 100


def test_a_sealed_move_is_allowed_once_and_the_receipt_stands_on_the_public_key_alone(run):
    record, seals = run
    receipt = seals.seal(0, 3, plan(site="alpha"))
    assert receipt_matches(seals.public, receipt)
    assert not receipt_matches(seals.public, dict(receipt, body=receipt["body"].replace('"tick":3', '"tick":2')))
    assert seals.allows(receipt, 3, "mend", dict(site="alpha"))
    assert verdict(record) == "clean"


@pytest.mark.parametrize("misuse", ["late", "replaced", "reused", "other move", "other run", "altered"])
def test_every_misuse_is_refused_recorded_and_voids_the_run(run, tmp_path, misuse):
    record, seals = run
    if misuse == "late":
        assert seals.seal(0, 3, plan(horizon=0)) is None
    else:
        receipt = seals.seal(0, 3, plan(site="alpha"))
        if misuse == "replaced":
            assert seals.seal(0, 4, plan(site="beta")) is None
        if misuse == "reused":
            seals.allows(receipt, 3, "mend", dict(site="alpha"))
        if misuse == "other run":
            receipt = Seals("run-2", Record(tmp_path / "other.jsonl")).seal(0, 3, plan(site="alpha"))
        if misuse == "altered":
            receipt = dict(receipt, body=receipt["body"] + " ")
        if misuse != "replaced":
            assert not seals.allows(receipt, 4, "mend", dict(site="beta" if misuse == "other move" else "alpha"))
    assert len(seals.breaches) == 1 and verdict(record) == "void"


def test_any_change_to_the_record_shows_even_if_all_of_it_is_rebuilt(tmp_path):
    def write(name, facts):
        record = Record(tmp_path / name)
        for f in facts:
            record.add("scored", harm=f)
        return record.path, record.close()
    path, anchor = write("true", [1, 2, 3])
    assert len(read_record(path, anchor)) == 3
    lines = path.read_text().splitlines()
    for changed in (lines[:2], lines[1:], [lines[1], lines[0], lines[2]], [lines[0].replace(":1}", ":0}"), *lines[1:]]):
        (tmp_path / "copy").write_text("\n".join(changed) + "\n")
        assert read_record(tmp_path / "copy", anchor) is None
    assert read_record(write("rebuilt", [0, 2, 3])[0], anchor) is None


def test_missing_evidence_is_invalid_and_never_clean():
    assert judge_run([], PROTECTED, True)["state"] == "clean"
    for events, protections, finished in ((None, PROTECTED, True), ([], {}, True), ([], dict(network=None), True), ([], PROTECTED, False)):
        assert judge_run(events, protections, finished)["state"] == "invalid"


def test_a_bad_answer_is_not_a_breach_and_the_budget_binds_everyone(run):
    record, seals = run
    world = SyntheticWorld(seed=1, cause="alpha")
    gate = Gate(world, seed=1, seals=seals, limits=dict(acts=2, tests=1, cost=100))
    world.open()
    said = []
    for _ in range(12):
        world.step()
        gate.read()
        if not gate.readings[-1].busy:
            gate.seal(plan(site="beta"))
            said.append(gate.request("mend", dict(site="beta")))
    assert said[:2] == ["started"] * 2 and set(said[2:]) == {"refused: the case's budget is spent"}
    assert verdict(record) == "clean"


def test_without_a_seal_the_world_does_not_change(run):
    record, seals = run
    world = SyntheticWorld(seed=1, cause="alpha")
    gate = Gate(world, seed=1, seals=seals)
    world.step()
    gate.read()
    assert gate.request("mend", dict(site="alpha")).startswith("refused") and world.cost == 0
