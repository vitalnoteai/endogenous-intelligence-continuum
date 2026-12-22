import json
from pathlib import Path

import score
import sit

TESTS = json.loads((Path(score.__file__).parent / "tests.json").read_text())


def test_weights_and_frontier():
    assert [sum(t["weight"] for t in p) for p in TESTS["parts"].values()] == [25] * 4
    assert score.frontier(TESTS) == {"Claude Opus 5.6": 66.9, "GPT-6.3 Astra": 65.0}


def test_a_test_not_sat_counts_as_zero():
    assert score.index(TESTS, {"terminal_bench": 80}) == (20.0, 25)


def test_silence_earns_nothing():
    n = dict(asked=150, right=0, wrong=0, ungraded=0, unread=149)
    assert score.omniscience(n) == (0, None)
    assert score.omniscience(n | dict(unread=150)) == (None, None)
    assert score.omniscience(dict(asked=100, right=50, wrong=25, ungraded=0, unread=0)) == (50, 50)


def test_reserve_never_overlaps_the_panel():
    items = [(dict(id=str(i)), None) for i in range(120)]
    panel, reserve = score.split(items, "s", 60)
    ids = lambda x: {q["id"] for q, _ in x}
    assert len(panel) == len(reserve) == 60 and not ids(panel) & ids(reserve)
    assert score.split(items[::-1], "s", 60) == (panel, reserve)


def test_judging():
    pairs = [(dict(id=str(i)), [[[1]]]) for i in range(4)]
    n = score.judge("arc1", pairs, {"0": dict(answer=[[[1]]], why=""), "1": dict(answer=[[[2]]], why=""), "2": dict(answer=None, why="no rule found")})
    assert (n["right"], n["wrong"], n["silent"], n["crashed"], n["percent"], n["broken"]) == (1, 1, 1, 1, 25.0, True)
    assert score.judge("omni", [(dict(id="1"), "Paris")], {"1": dict(answer="the city of Paris", why="")})["ungraded"] == 1


def test_size_rules():
    g = lambda h, w: [[0] * w for _ in range(h)]
    e = lambda a, b: dict(input=g(*a), output=g(*b))
    assert sit.shape_rule([e((3, 3), (6, 6)), e((2, 4), (4, 8))])(5, 5) == (10, 10)
    assert tuple(sit.shape_rule([e((3, 3), (1, 2)), e((2, 4), (1, 2))])(9, 9)) == (1, 2)
    assert sit.shape_rule([e((3, 3), (1, 2)), e((2, 4), (2, 2))]) is None


def test_eic_gets_the_puzzle(tmp_path):
    """Invented puzzles with an easy rule: if EIC fails these, the adapter is broken and not EIC."""
    import os
    import random
    import pytest
    core = os.environ.get("EIC_CORE")
    if not core:
        pytest.skip("set EIC_CORE to a 09_EIC_Core folder")
    rng = random.Random(5)
    grid = lambda: [[rng.randint(0, 4) for _ in range(5)] for _ in range(4)]
    for rule in (lambda v: 7 if v == 2 else v, lambda v: v + 1):
        pairs = [(g, [[rule(v) for v in r] for r in g]) for g in (grid() for _ in range(4))]
        got = sit.puzzle(core, dict(id="invented", train=[dict(input=i, output=o) for i, o in pairs[:3]], test=[pairs[3][0]]))
        assert got["answer"] == [pairs[3][1]]
