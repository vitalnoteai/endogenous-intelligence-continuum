"""The clinical picture: does it say of a system what the UBSRL rules and the BCSO records say?"""
import csv
from pathlib import Path
import random
import re
import sys

import numpy as np

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parents[1] / "practice")]
from develop import STAKE, practice  # noqa: E402
from eic import compiler, grounder, picture as P, problem_finder, reasoner  # noqa: E402
from eic.cases import run  # noqa: E402
from eic.contracts import Course, Problem, Settings  # noqa: E402
from eic.ontology import load  # noqa: E402
from synthetic import SyntheticWorld  # noqa: E402
from translator.logic import evaluate  # noqa: E402
import translator  # noqa: E402

TAUGHT, BCSO = practice(24), load()


def course(lack, effort, pool, *, ill=False, supported=False, reach=3.0, gives_way=False):
    """One draw, tick by tick."""
    lack, effort, pool = (np.array([v], float) for v in (lack, effort, pool))
    flat = lambda v: np.broadcast_to(np.array(v), lack.shape)
    return Course({P.FUNCTION: 1 - lack, P.EFFORT: effort, P.POOL: pool, P.RESERVE: reach * pool - 1, P.CAPACITY: reach * pool},
                  flat(ill), np.ones(lack.shape), flat(supported), np.array([gives_way]))


def last(c):
    return {P.NAMES[k]: bool(v[0][0, -1]) for k, v in P.states(c).items()}


def test_the_rules_answer_as_the_repositorys_own_logic_does():
    with open(translator.__path__[0] + "/predicates.tsv", encoding="utf-8") as f:
        rules = {r["id"]: r["require"] for r in csv.DictReader(f, delimiter="\t")}
    atoms = {a for f in rules.values() for a in re.findall(r"[a-zA-Z_]\w+", f)} - {"known"} - set(rules)
    rng = random.Random(0)
    for name in P.STATES * 40:
        facts = {a: rng.choice((True, False, None)) for a in atoms}

        def full(n):
            return evaluate(rules[n], facts | {q: full(q) for q in re.findall(r"P\d{3}", rules[n])})
        yes, no = P.judge(name, {k: None if v is None else np.array([v]) for k, v in facts.items()} | {"size": np.array([True])})
        assert {(1, 0): "true", (0, 1): "false", (0, 0): "unknown", (1, 1): "conflict"}[int(yes[0]), int(no[0])] == full(name)


def test_normal_output_is_not_health_when_effort_holds_it_up():
    held = last(course([0] * 6, [1, 1.2, 1.3, 1.4, 1.5, 1.6], [1, .9, .8, .75, .7, .65], ill=True))
    assert held["viable"] and held["compensated"] and held["strained"] and held["looks normal but not shown well"]
    assert not held["recovered"] and not held["decompensated"]


def test_effort_that_falls_as_function_is_lost_is_not_relief():
    lost = last(course([0, 0, .3, .5, .7, .8], [1.5, 2, 2.5, 2.5, 1.5, 1.0], [.7, .5, .3, .2, .1, .05], ill=True))
    assert lost["decompensated"] and lost["getting worse"] and not lost["stable"] and not lost["viable"]


def test_support_is_not_the_systems_own_compensation_and_not_recovery():
    on = last(course([0] * 6, [1] * 6, [.95] * 6, ill=True, supported=True))
    off = last(course([0] * 6, [1] * 6, [1] * 6))
    assert on["stable"] and not on["compensated"] and not on["recovered"]
    assert off["recovered"] and not off["looks normal but not shown well"]
    assert not last(course([0] * 6, [1] * 6, [1] * 6, gives_way=True))["recovered"]


def test_what_was_not_measured_stays_unknown():
    facts = P.facts(course([0] * 6, [1.5] * 6, [.8] * 6, ill=True))
    yes, no = P.judge(P.COMPENSATED, facts | {"deficit_persists": None})
    assert not yes.any() and not no.any()


def painted(world, shown, taught=TAUGHT):
    e = run(world, seed=world.seed if hasattr(world, "seed") else 1, controller=None, answer_key=True)[0]
    seen = e.readings[:shown]
    roles = grounder.ground(BCSO, e.brief, STAKE, seen, Settings(), taught)
    models = compiler.compile_models(BCSO, e.brief, roles, seen, taught, Settings())
    return e, seen, models, P.paint(models, roles, seen)


def test_the_picture_of_a_whole_case_follows_what_really_happens():
    world = SyntheticWorld(seed=61000, cause="alpha")
    _, _, _, early = painted(world, world.onset + 10)
    assert early.said[P.VIABLE] == "true" and early.said[P.COMPENSATED] == "true" and early.said[P.RECOVERED] == "false"
    _, _, _, late = painted(SyntheticWorld(seed=61000, cause="alpha"), 36)
    assert late.said[P.DECOMPENSATED] == "true" and late.said[P.VIABLE] == "false"
    assert world.onset < late.since[P.DECOMPENSATED] <= 36


def test_a_slight_gap_in_a_system_shown_to_compensate_is_something_wrong():
    world = SyntheticWorld(seed=61000, cause="alpha")
    e, seen, _, shown = painted(world, world.onset + 10)
    slight = Problem(None, "slight", None, None, 4.0)
    found = problem_finder.reread(slight, shown, e.brief, STAKE, seen)
    assert found.present is True and found.surprise == "compensated"
    _, seen, _, sound = painted(SyntheticWorld(seed=61003, cause="none"), 36)
    assert problem_finder.reread(slight, sound, e.brief, STAKE, seen) is slight


class Failing(SyntheticWorld):
    """Something no practice case holds: what does the work gives out, with the store full."""
    def _advance(self):
        if self.tick > self.onset:
            self.max_effort *= 0.93
        return super()._advance()


def test_a_failure_never_met_is_still_told_apart_by_what_is_failing():
    world = Failing(seed=61005, cause="none")
    e, seen, models, _ = painted(world, 45)
    odds = reasoner.weigh_proof(models, seen)
    by = {}
    for m in models:
        by[m.mechanism] = by.get(m.mechanism, 0) + odds.get(m.cause, 0)
    assert max(by, key=by.get) == compiler.SAYS[compiler.FAILING], by
    answer = reasoner.reason(BCSO, models, e.brief, Problem(True, "trend", None, 15, 9.0), STAKE, seen, Settings())
    assert answer.state == "revise" and answer.rivals[0].mechanism == compiler.SAYS[compiler.FAILING]
