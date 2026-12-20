"""Candidate-free tests of the independent P3 scoring program."""
import copy
from fractions import Fraction
import importlib.util
import itertools
from pathlib import Path
import random
import unittest

spec = importlib.util.spec_from_file_location("service_p3", Path(__file__).with_name("p3_grade.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def conditional_example():
    # Need two different binary splits under each branch of the first observation.
    values = [i % 8 for i in range(12)]
    matrix = [[0 if x == k else 10 for k in range(8)] for x in values]
    sensors = [[x >> 2 for x in values]]
    for side in (0, 1):
        for bit in (0, 1):
            sensors.append([((x >> bit) & 1) if (x >> 2) == side else 0 for x in values])
    return p.Group(matrix, sensors + [[0]*12 for _ in range(3)])


def textbook(matrix, sensors, active, available, remaining):
    # Direct recursion on lists. It also tries sensor choices constant in a branch.
    if not remaining or len(active) <= 1:
        return min(sum(matrix[i][a] for i in active) for a in range(len(matrix[0])))
    outcomes = []
    for sensor in available:
        left = [k for k in available if k != sensor]
        parts = [[w for w in active if sensors[sensor][w] == bit] for bit in (0, 1)]
        outcomes.append(sum(textbook(matrix, sensors, part, left, remaining-1) for part in parts if part))
    return min(outcomes)


def controls():
    return [[(i >> bit) & 1 for i in range(12)] for bit in range(4)] + [[0]*12 for _ in range(4)]


def examples():
    cases = []
    for domain, (kind, unit, field) in p.g.SERVICES.items():
        for index in range(32):
            worlds = []
            for w in range(12):
                t = dict(kind=kind, unit=unit, version="service-1")
                if kind == "tank":
                    t.update(flows=[0,100,200,300,400], demand=[200]*5, initial=500, minimum_head=1,
                             capacity=900, rates=[j + 1 + w + index for j in range(5)])
                    plans = [list(x) for x in sorted(set(itertools.permutations([100,100,200,300,300])))[:10]]
                else:
                    tasks = [dict(id=str(i), release=0, duration=i+1, due=index + w + i + 1) for i in range(5)]
                    if kind == "track":
                        t.update(yard=4, separation=1)
                    else:
                        for j in tasks:
                            j.update(batch=1, energy=3, scrap=1)
                        t.update(energy_cap=25, scrap_cap=5, setup=1)
                    t.update(horizon=60, jobs=tasks)
                    plans = [list(x) for x in itertools.islice(itertools.permutations("01234"), 10)]
                worlds.append(t)
            cases.append(dict(domain=domain, group=index, worlds=worlds, plans=plans, sensors=controls()))
    return cases


class Checks(unittest.TestCase):
    def test_zero_immediate_returns(self):
        a, b = controls()[:2]
        matrix = [[0,10] if x == y else [10,0] for x,y in zip(a,b)]
        group = p.Group(matrix, [[0]*12, a, b] + [[0]*12 for _ in range(5)])
        scores, triple = group.references()
        self.assertEqual(scores["no_test"], 60)
        self.assertEqual(scores["random"], Fraction(375, 7))
        self.assertEqual(triple, [0,1,2])
        self.assertEqual(group.controls("one_step", p.ALL, 3), (0, 1))
        self.assertEqual(group.controls("entropy", p.ALL, 3), (0, 1))
        self.assertEqual(scores["adaptive"], 0)

    def test_conditional_advantage(self):
        group = conditional_example()
        costs, _ = group.references()
        self.assertEqual(costs["adaptive"], 0)
        self.assertGreater(costs["best_fixed"], 0)
        paths = [group.canonical_path(w) for w in range(12)]
        value, details = group.assess_paths(paths)
        self.assertEqual(value, 0)
        self.assertEqual(details["plan_tie_errors"], 0)

    def test_cross_check_dynamic_program(self):
        r = random.Random(780036)
        for _ in range(12):
            matrix = [[r.randrange(30) for _ in range(11)] for _ in range(12)]
            sensors = [[r.randrange(2) for _ in range(12)] for _ in range(8)]
            group = p.Group(matrix, sensors)
            expected = textbook(matrix, sensors, list(range(12)), list(range(8)), 3)
            self.assertEqual(group.controls("adaptive", p.ALL, 3)[0], expected)

    def test_plan_ties_and_full_information(self):
        group = p.Group([[7,7] for _ in range(12)], controls())
        costs, _ = group.references()
        self.assertTrue(all(c == 84 for c in costs.values()))
        self.assertEqual(group.canonical_path(3), {"tests": [], "plan": 0})
        _, diag = group.assess_paths([dict(tests=[], plan=1)] * 12)
        self.assertEqual(diag["plan_tie_errors"], 1)

    def test_future_knowledge(self):
        group = conditional_example()
        paths = [dict(tests=[], plan=k%8) for k in range(12)]
        with self.assertRaisesRegex(ValueError, "anticipates"):
            group.assess_paths(paths)
        paths = [dict(tests=[0], plan=0) for k in range(12)]
        paths[1]["tests"].append(2)
        with self.assertRaisesRegex(ValueError, "anticipates"):
            group.assess_paths(paths)

    def test_illegal_trace(self):
        group = conditional_example()
        for record in (dict(tests=[0,0], plan=0), dict(tests=[0,1,2,3], plan=0),
                       dict(tests=[8], plan=0), dict(tests=[False], plan=0),
                       dict(tests=[], plan=8), dict(tests=[], plan=True)):
            with self.assertRaises(ValueError):
                group.assess_paths([record]*12)

    def test_native_totals(self):
        groups = examples()
        train, water, machine = groups[0], groups[32], groups[64]
        self.assertEqual(p.cost(train["worlds"][0], list("01234")), 30)
        self.assertEqual(p.cost(water["worlds"][0], [200]*5), 30)
        self.assertEqual(p.cost(machine["worlds"][0], list("01234")), 20)
        for i, sample in enumerate((train,water,machine)):
            corrupt = copy.deepcopy(sample)
            if i == 1:
                corrupt["worlds"][0]["minimum_head"] = 8
            else:
                corrupt["worlds"][0]["horizon"] = 1
            with self.assertRaises(ValueError):
                p.cost_table(corrupt)

    def test_aggregate_including_ties(self):
        rows = []
        for k in range(32):
            losses = {method: (0 if method in ("adaptive","candidate","full_information") or k else 1)
                      for method in p.METHODS}
            rows.append(dict(loss=losses, regret=losses, difference=losses,
                             plan_count=10, audit=dict(plan_tie_errors=0, observations=3)))
        result = p.aggregate(rows)
        self.assertTrue(result["passed"])
        self.assertEqual(result["comparisons"]["fixed"]["tied"], 31)
        self.assertEqual(result["comparisons"]["fixed"]["mean_gain"]["exact"], "1/32")
        rows[0]["difference"]["fixed"] = 0
        self.assertFalse(p.aggregate(rows)["passed"])

    def test_full_shape_rejects_false_win(self):
        cases = examples()
        decisions = []
        for c in cases:
            group = p.Group(p.cost_table(c), c["sensors"])
            paths = [group.canonical_path(i) for i in range(12)]
            decisions.append(dict(domain=c["domain"], group=c["group"], decisions=paths))
        # Fixed sensors already suffice for at least one service. Matching
        # the oracle alone cannot satisfy the strict improvement requirement.
        report = p.grade(cases, decisions)
        self.assertEqual(report["decision"], "HOLD")
        self.assertTrue(all(v["checks"]["every_group_at_adaptive_optimum"]
                            for v in report["services"].values()))
        with self.assertRaises(ValueError):
            p.grade(cases, decisions[:-1])
        with self.assertRaises(ValueError):
            p.grade(cases, decisions[:-1]+[decisions[0]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
