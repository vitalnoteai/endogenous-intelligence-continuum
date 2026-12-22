"""Box 10. A small working pipeline runs on the practice world, one part is broken on purpose,
and the cause finder must name it or say it cannot tell. The pipeline is a stand-in, not EIC."""
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic.cause_finder import explain
from eic.contracts import Answer, Fault, Grounding, Hypothesis, Outcome, Plan, Role, pack
from synthetic import CAUSES, SyntheticWorld

OUTPUT, EFFORT, LEVEL, OTHER = "BCSO:0025", "BCSO:0042", "BCSO:0027", "BCSO:0008"
SITES = {c: dict(move="mend" if c in CAUSES[:2] else "rebuild", arguments=dict(site=c)) for c in CAUSES}
ACT, JUDGE = 20, 45
FAULTS = ("role", "equation", "choice", "weighing", "two")


@dataclass(frozen=True)
class Model:
    cause: str
    repair: dict | None
    odds: float


class Case:
    """Ground, compile, weigh, plan, act, judge. Any part's output can be replaced."""

    def __init__(self, seed, fault=None):
        self.seed, self.fault, self.rng = seed, fault, random.Random(f"{seed}/{fault}")
        self.replays, self.steps = 0, []
        self.sure = {s: self.rng.uniform(0.4, 0.75) for s in SyntheticWorld.signals}
        self.odds = sorted((self.rng.random() for _ in range(3)), reverse=True)
        self.second = self.rng.choice([1, 2, 3])
        self.outcome = self.run({})
        self.steps = self.record

    def rerun(self, part, replacement):
        self.replays += 1
        return self.run({part: replacement})

    def ground(self):
        true = dict(SyntheticWorld.roles)
        said = dict(true)
        if self.fault in ("role", "two"):
            said["effort"], said["output"] = OUTPUT, EFFORT
        roles = {}
        for s in true:
            p = self.sure[s]
            rest = [c for c in (true[s], OUTPUT, EFFORT, LEVEL, OTHER) if c is not None and c != said[s]]
            rest = list(dict.fromkeys(rest))[:3]
            roles[s] = Role(said[s], p, ((said[s], p), *((c, (1 - p) / 2 ** (i + 1)) for i, c in enumerate(rest))))
        return Grounding(roles)

    def compile(self, cause):
        order = [cause] + [c for c in CAUSES if c != cause]
        if self.fault == "equation":
            order[0], order[self.second] = order[self.second], order[0]
        odds = [0.6] + [0.4 * o / sum(self.odds) for o in self.odds]
        return tuple(Model(c, SITES[c], o) for c, o in zip(order, odds))

    def weigh(self, models):
        ranked = sorted(models, key=lambda m: -m.odds)
        if self.fault == "weighing":
            ranked[0], ranked[1] = replace(ranked[1], odds=ranked[0].odds), replace(ranked[0], odds=ranked[1].odds)
        return Answer("eic", tuple(Hypothesis(m.cause, m.repair, m.odds) for m in ranked), "commit")

    def plan(self, answer, roles, seen):
        pick = answer.rivals[1 if self.fault in ("choice", "two") else 0]
        bands = {}
        for s, role in roles.roles.items():
            early = [r[s] for r in seen[1:6] if r[s] is not None]
            if role.role == OUTPUT and early:
                usual = sum(early) / len(early)
                bands[s] = (0.88 * usual, 1.12 * usual)
        return Plan("act", pick.repair["move"], pick.repair["arguments"], "leading cause", False,
                    dict(cause=pick.cause, horizon=JUDGE - ACT, signals=bands, result=None))

    def follow(self, plan, noise):
        world = SyntheticWorld(seed=self.seed, ticks=JUDGE, cause=random.Random(self.seed).choice(CAUSES))
        world._noise = random.Random(f"{self.seed}/{noise}")
        world.rate, seen = 3.0, []
        while not world.over:
            world.step()
            seen.append(world.observe()["signals"])
            if world.tick == ACT and plan:
                made = plan(world.cause, seen)
                if made.kind != "wait":
                    assert world.request(made.move, made.arguments, approved=True) == "started"
        late = {s: [r[s] for r in seen[-5:] if r[s] is not None] for s in world.signals}
        return {s: sum(v) / len(v) if v else None for s, v in late.items()}, world.harm

    def run(self, given):
        """Every part before a replaced one keeps its first output; every part after it runs again."""
        self.record, saved = [], {s["part"]: s["output"] for s in self.steps}
        started = not given

        def step(part, data, work):
            nonlocal started
            output = given.get(part) if part in given else work() if started else saved[part]
            started = started or part in given
            self.record.append(dict(part=part, input=data, output=output))
            return output

        def decide(cause, seen):
            roles = step("grounder", None, self.ground)
            models = step("compiler", roles, lambda: self.compile(cause))
            answer = step("reasoner", models, lambda: self.weigh(models))
            return step("planner", (answer, models), lambda: self.plan(answer, roles, seen))

        actual, harm = self.follow(decide, self.replays)
        untreated, _ = self.follow(None, "untreated")
        plan = self.record[-1]["output"]
        checks = [low <= actual[s] <= high for s, (low, high) in plan.prediction["signals"].items()
                  if actual[s] is not None]
        return Outcome(plan, "", True, dict(signals=untreated), dict(signals=actual, harm=harm),
                       all(checks) if checks else None)


def survey(seeds, faults=FAULTS):
    """For each planted fault, what was blamed. Cases where the fault did no damage are left out."""
    table = {}
    for fault in faults:
        table[fault] = Counter()
        for seed in seeds:
            case = Case(seed, fault)
            if case.outcome.matched is False:
                table[fault][explain(case.outcome, case.steps, case.rerun).part] += 1
    return table


def stub(matched=False, *, kind="act", happened=True, actual=5.0, untreated=5.0, band=(9, 11), extra=None):
    plan = Plan(kind, "mend", {}, "", False, dict(cause="a", horizon=3, signals={"s1": band, **(extra or {})}))
    values = {"s1": actual, **{s: (b[0] + b[1]) / 2 for s, b in (extra or {}).items()}}
    return Outcome(plan, "", happened, dict(signals=dict(s1=untreated)), dict(signals=values), matched)


def recorded(outcome):
    a, b = Model("a", dict(move="mend", arguments={}), 0.6), Model("b", dict(move="rebuild", arguments={}), 0.4)
    grounding = Grounding({"s1": Role("X", 0.6, (("X", 0.6), ("Y", 0.4)))})
    answer = Answer("eic", tuple(Hypothesis(m.cause, m.repair, m.odds) for m in (a, b)), "commit")
    return [dict(part="grounder", input=None, output=grounding), dict(part="compiler", input=grounding, output=(a, b)),
            dict(part="planner", input=(answer, (a, b)), output=outcome.plan)]


class CauseFinder(unittest.TestCase):
    def test_planted_faults_are_named_and_never_pinned_on_another_part(self):
        table = survey(range(8100, 8130))
        for fault in ("role", "equation", "choice"):
            total = sum(table[fault].values())
            self.assertGreater(total, 15)
            self.assertGreaterEqual(table[fault][fault], 0.8 * total, table)
        for fault in FAULTS:
            named = {p for p in table[fault] if p in ("role", "equation", "choice")}
            self.assertLessEqual(named, {fault}, table)

    def test_right_for_the_right_reason_or_by_luck(self):
        never = lambda *_: self.fail("nothing to replay")
        good = explain(stub(True, actual=10, untreated=5), [], never)
        self.assertEqual((good.part, good.right_reason), (None, True))
        lucky = explain(stub(True, actual=10, untreated=10), [], never)
        self.assertEqual((lucky.part, lucky.right_reason), ("chance", False))
        self.assertIsNone(explain(stub(True, actual=10, untreated=None), [], never).right_reason)
        # Ranges that overlap: weak evidence for the move is neither credited nor called luck.
        self.assertIsNone(explain(stub(True, actual=10, untreated=(8, 10.4)), [], never).right_reason)

    def test_chance_is_ruled_out_before_blame(self):
        near = stub(actual=11.1, extra={f"s{i}": (0, 1) for i in range(2, 9)})
        self.assertEqual(explain(near, recorded(near), lambda *_: self.fail()).part, "chance")
        # The same miss, when doing nothing would explain it better, is not excused.
        idle = replace(near, untreated=dict(signals=dict(s1=11.1)))
        self.assertNotEqual(explain(idle, recorded(idle), lambda *_: stub()).part, "chance")
        far = stub()
        flips = iter([False, True, False])
        self.assertEqual(explain(far, recorded(far), lambda *_: stub(next(flips))).part, "chance")

    def test_clash_when_either_change_fits_in_its_own_way(self):
        failed = stub()

        def rerun(part, new):
            fine = stub(True, actual=10)
            if part == "grounder" and new.roles["s1"].role == "Y":
                return fine
            if part == "compiler" and new[0].cause == "b":
                return replace(fine, plan=replace(fine.plan, move="rebuild"))
            return stub(None if part == "grounder" and new.roles["s1"].role is None else False)
        steps = recorded(failed)
        self.assertEqual(explain(failed, steps, lambda p, n: stub(None) if p == "compiler" and len(n) == 1
                                 else rerun(p, n)).part, "clash")
        # If the failure stays with the suspects taken out, they are not its cause.
        stays = lambda p, n: rerun(p, n) if p == "planner" or p == "grounder" and n.roles["s1"].role == "Y" else stub()
        self.assertIsNone(explain(failed, steps, stays).part)

    def test_cannot_tell(self):
        failed = stub()
        steps = recorded(failed)
        cases = dict(moved=(stub(happened=False), steps), overdue=(stub(happened=None), steps), unjudged=(stub(None), steps), nothing=(None, steps),
                     no_steps=(failed, []), no_grounder=(failed, steps[1:]),
                     other_plan=(replace(failed, plan=replace(failed.plan, move="x")), steps))
        for name, (outcome, given) in cases.items():
            with self.subTest(name):
                self.assertIsNone(explain(outcome, given, lambda *_: stub()).part)
        for answer in (None, stub(), stub(None)):
            result = explain(failed, steps, lambda *_: answer)
            self.assertIsNone(result.part)
            self.assertTrue(pack(Fault(result.part, result.evidence)))

    def test_doing_nothing_is_not_a_fix_unless_harm_fell(self):
        failed = stub()
        steps = recorded(failed)
        steps[2]["input"] = Answer("eic", (Hypothesis("none", None, 1.0),), "commit")

        def rerun(harms):
            def go(part, new):
                quiet = part == "planner" and new.kind == "wait"
                out = stub(quiet, kind=new.kind if part == "planner" else "act", actual=10, untreated=10)
                return replace(out, actual=dict(out.actual, harm=harms[quiet]))
            return go
        self.assertIsNone(explain(failed, steps, rerun({True: None, False: None})).part)
        scored = replace(failed, actual=dict(failed.actual, harm=9.0))
        self.assertIsNone(explain(scored, steps, rerun({True: 9.0, False: 9.0})).part)
        self.assertEqual(explain(scored, steps, rerun({True: 2.0, False: 9.0})).part, "choice")


if __name__ == "__main__":
    unittest.main()
