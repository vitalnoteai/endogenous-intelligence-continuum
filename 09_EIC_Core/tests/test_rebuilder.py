"""Box 14, every branch: better, quicker, intact, approved, released, undone, and what a crash or a bad result does."""
import copy
from pathlib import Path
import sqlite3
import subprocess
import sys

import numpy as np
import pytest

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import practice_rebuilder as practice
from eic.rebuilder import Rebuilder, Store, flip_test, founder, moves

NAMES = ("a", "b", "c", "d", "e", "f")
SPACE = {n: dict(area=("reason", "discover", "invent", "learn")[i % 4], low=0.0, high=10.0) for i, n in enumerate(NAMES)}
SPACE["form"] = dict(area="invent", options=["line", "curve"])
CHARTER = dict(space=SPACE, practice=list(range(8)), unrelated=list(range(100, 116)), min_gain=0.1, tolerance=0.5, error_rate=0.05,
               seed=1, screen=16, confirm=32, draws=8, searches=16, max_changes=25)
START = dict(dict.fromkeys(NAMES, 5.0), form="line", a=2.0)
YES = lambda report: True


def evaluate(version, problems, seed):
    """Only `a` matters, and more of it is better. Family 3 breaks down once `d` passes 9."""
    v, noise = version["values"], np.random.default_rng(seed).normal(0, 0.1, len(problems))
    return [v["a"] * 0.3 - 5 * (p["family"] == 3 and v["d"] > 9) + n for p, n in zip(problems, noise)], float(len(problems))


def make(path=":memory:", first=None, **changed):
    charter = dict(CHARTER, **changed)
    store = Store(path, charter, first or founder(START, charter))
    return store, Rebuilder(store)


def changed(store, search=None, **values):
    body = store.body(store.live())
    return dict(values=dict(body["values"], **values), search=search or body["search"])


# `a` is known to pay, so the next search goes straight to it
WISE = dict(evidence={"a+": [8.0, 0.6]}, steps=dict.fromkeys(NAMES, 0.2))
# strong, wrong evidence that everything else pays
MISLED = dict(evidence={n + s: [8.0, 3.0] for n in NAMES[1:] for s in "+-"} | {"a+": [8.0, -3.0]},
              steps=dict.fromkeys(NAMES, 0.2))


def test_finds_a_gain_learns_where_gains_are_and_releases_it():
    store, builder = make()
    first = store.live()
    seen = []
    record = builder.step(first, evaluate, lambda report: seen.append(report) or True)
    assert record["state"] == "released" and store.live() == record["child"] and store.parent(record["child"]) == first
    assert set(record["change"]) == {"a"} and record["area"] == "reason"
    assert record["better"]["gain"] > 0 and record["quicker"]["cost_after"] < record["quicker"]["cost_before"]
    assert seen[0]["old"]["values"]["a"] < seen[0]["new"]["values"]["a"]
    assert store.rollback() == first == store.live()


def test_the_same_gain_without_the_learning_is_not_quicker():
    store, builder = make()
    record = builder.step(store.live(), evaluate, YES, changed(store, a=4.0))
    assert record["better"]["passed"] and record["reason"] == "rolled back: not quicker"


@pytest.mark.parametrize("values, search, why", [
    (dict(a=1.0), WISE, "not better"), (dict(a=4.0), MISLED, "not quicker"), (dict(a=4.0, d=9.5), WISE, "not intact")])
def test_planted_bad_versions_are_rolled_back(values, search, why):
    store, builder = make()
    first, asked = store.live(), []
    record = builder.step(first, evaluate, lambda report: asked.append(1) or True, changed(store, search, **values))
    assert record["reason"] == f"rolled back: {why}" and store.live() == first and not asked
    assert store.history()[-1]["child"] == record["child"] and store.body(record["child"])["values"]["a"] == values["a"]
    if why == "not intact":
        assert record["intact"]["not_shown_intact"] == [3]


def broken(report):
    raise RuntimeError("no answer")


@pytest.mark.parametrize("answer", [lambda r: False, lambda r: None, lambda r: "yes", lambda r: 1, broken])
def test_only_a_plain_yes_releases(answer):
    store, builder = make()
    first = store.live()
    assert builder.step(first, evaluate, answer, changed(store, WISE, a=4.0))["reason"] == "not approved"
    assert store.live() == first


def lose_some(version, problems, seed):
    scores, cost = evaluate(version, problems, seed)
    return [None if version["values"]["a"] == 4.0 and i == 0 else s for i, s in enumerate(scores)], cost


def no_cost(version, problems, seed):
    return evaluate(version, problems, seed)[0], None


def fails(version, problems, seed):
    raise OSError("the bench is down")


@pytest.mark.parametrize("bad", [lose_some, no_cost, fails, lambda v, p, s: ([1.0], 1.0)])
def test_a_missing_result_is_unknown_and_changes_nothing(bad):
    store, builder = make()
    first = store.live()
    record = builder.step(first, bad, YES, changed(store, WISE, a=4.0))
    assert record["reason"].startswith("unknown") and store.live() == first and store.history()[-1]["kind"] == "kept out"


def test_nothing_to_find_releases_nothing():
    """No setting matters. The 'gains' that noise suggests must not get through."""
    for seed in range(8):
        store, builder = make(seed=seed + 1)
        first = store.live()
        for _ in range(3):
            builder.step(first, lambda v, p, s: (np.random.default_rng([s, int(v["values"]["a"] * 1e6)]).normal(
                size=len(p)).tolist(), 1.0), YES)
        assert store.live() == first


def test_attempts_share_one_error_rate_and_refused_moves_are_not_repeated():
    store, builder = make()
    records = [builder.step(store.live(), evaluate, lambda r: False) for _ in range(3)]
    assert [r["level"] for r in records] == [0.05 / 2, 0.05 / 6, 0.05 / 12]
    assert records[0]["reason"] == "not approved" and records[1]["reason"] == "no new gain found"


def test_flip_test_keeps_its_error_rate():
    r = np.random.default_rng(5)
    p = [flip_test(r.standard_t(3, 20), i) for i in range(400)]
    assert np.mean(np.array(p) <= 0.05) < 0.05 + 3 * np.sqrt(0.05 * 0.95 / 400)
    assert flip_test(np.ones(20), 0) < 1e-4


def test_versions_stay_inside_the_charter():
    store, builder = make()
    good, live = changed(store, WISE), store.live()
    bad = [changed(store, WISE, a=11.0), changed(store, WISE, a=float("nan")), changed(store, WISE, form="code"),
           changed(store, WISE, extra=1.0), dict(good, script="x"), changed(store, dict(WISE, evidence={"z+": [1, 1]}))]
    for body in bad:
        with pytest.raises(ValueError):
            builder.step(live, evaluate, YES, body)
    assert len(store.history()) == 1                       # a wrong form uses up no attempt
    for wrong in (dict(unrelated=[0] + CHARTER["unrelated"]), dict(unrelated=[100]), dict(error_rate=None), dict(space={"a": {}})):
        with pytest.raises((ValueError, TypeError)):
            make(first=good, **wrong)


def test_records_cannot_be_altered_and_any_ancestor_can_come_back(tmp_path):
    path = tmp_path / "versions.db"
    store, _ = make(path)
    line = [store.live()]
    for a in (3.0, 4.0, 5.0):
        line.append(store.release(changed(store, a=a), line[-1], {}))
    for sql in ("UPDATE versions SET body='{}'", "DELETE FROM log", "UPDATE charter SET body='{}'"):
        with pytest.raises(sqlite3.IntegrityError):
            store.db.execute(sql)
    with pytest.raises(ValueError):
        store.rollback("somewhere else")
    with pytest.raises(RuntimeError):
        store.release(changed(store, a=6.0), line[0], {})  # someone else went first
    assert store.rollback(line[1]) == line[1]
    again = Store(path)                                    # a restart needs nothing but the file
    assert again.live() == line[1] and again.body(line[3])["values"]["a"] == 5.0
    with pytest.raises(ValueError):
        Store(path, dict(CHARTER, min_gain=0.01))


def test_a_crash_leaves_the_old_version_live_and_counts_the_attempt(tmp_path):
    path = tmp_path / "versions.db"
    store, _ = make(path)
    first = store.live()
    here = Path(__file__).resolve()
    script = (f"import os, sys; sys.path.insert(0, {str(here.parent)!r}); import test_rebuilder as t; s = t.Store({str(path)!r})\n"
              "{}")
    stop = "t.Rebuilder(s).step(s.live(), lambda *a: os._exit(9), t.YES, t.changed(s, t.WISE, a=4.0))"
    half = "\nwith s._write():\n    s._log('release', s._add(t.changed(s, a=4.0), s.live()), {})\n    os._exit(9)"
    for body in (stop, half):
        assert subprocess.run([sys.executable, "-c", script.replace("{}", body)]).returncode == 9
        assert Store(path).live() == first
    assert Rebuilder(Store(path)).step(first, evaluate, YES, changed(store, WISE, a=4.0))["attempt"] == 2


def test_same_seed_same_record():
    records = []
    for _ in range(2):
        store, builder = make()
        records.append(builder.step(store.live(), evaluate, YES))
    assert records[0] == records[1]


def test_practice_problems_really_differ_and_settings_matter():
    charter = practice.charter(1)
    body = founder(practice.start(1), charter)
    problems = [dict(family=f, draw=1) for f in charter["unrelated"]]
    base = np.array(practice.evaluate(body, problems, 1)[0])
    assert len({practice.structure(f)[0] for f in charter["unrelated"]}) > 3
    better = copy.deepcopy(body)
    better["values"].update(narrow=0.9, widen=1.3, repeats=1.0, first_step=-0.5)
    assert np.mean(np.array(practice.evaluate(better, problems, 1)[0]) - base) > 0.2
    assert len(list(moves(practice.SPACE))) == 21
