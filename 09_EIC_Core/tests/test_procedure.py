"""Making an ability that is missing, in the middle of the work that needs it. The rules here are the engineer's own."""
import random
import unittest

from eic.foundation import EIC, Control
from eic.foundation.procedure import make


def cases(draw, rule, n=30, seed=4):
    rng, out = random.Random(seed), []
    for _ in range(n):
        i = draw(rng)
        out.append((i, rule(**i)))
    return out


def row(rng, n=8):
    return [rng.randint(-5, 5) for _ in range(rng.randint(0, n))]


RULES = {
    "what is over": (lambda r: dict(a=r.randint(0, 20), b=r.randint(0, 20)), lambda a, b: a - b if b < a else 0),
    "pairs": (lambda r: dict(v=[[r.randint(0, 5), r.randint(0, 5)] for _ in range(r.randint(0, 7))]), lambda v: sum(x * y for x, y in v)),
    "rises": (lambda r: dict(v=row(r)), lambda v: sum(v[i] > v[i - 1] for i in range(1, len(v)))),
    "odd many": (lambda r: dict(v=row(r)), lambda v: sum(x > 2 for x in v) % 2 == 1),
    "peak less": (lambda r: dict(v=row(r), k=r.randint(0, 4)), lambda v, k: max([0] + v) - k),
}


class Procedures(unittest.TestCase):
    def test_a_rule_is_made_from_cases_and_holds_on_new_ones(self):
        for name, (draw, rule) in RULES.items():
            m = make(cases(draw, rule), Control(300000, 25))
            self.assertIsNotNone(m.text, (name, m.why))
            from eic.foundation.procedure import runner
            fresh = cases(draw, rule, 300, 99)
            f = runner(m.text, sorted(fresh[0][0]))
            self.assertEqual([f(**i) for i, _ in fresh], [o for _, o in fresh], (name, m.text))

    def test_what_has_no_rule_is_not_given_one(self):
        rng = random.Random(1)
        m = make([(dict(a=rng.randint(-99, 99), b=i), rng.randint(0, 9)) for i in range(30)], Control(60000, 15))
        self.assertIsNone(m.text)

    def test_cases_that_contradict_each_other_are_refused(self):
        self.assertIn("two different", make([(dict(a=1), 1), (dict(a=1), 2)] * 4, Control()).why)


class InTheWork(unittest.TestCase):
    def test_the_gap_is_found_the_ability_made_and_the_same_step_taken_again(self):
        eic = EIC()
        case = eic.record.open("x")
        case.learn("sales", [3, 5, 1, 4], "measured", "owner")
        self.assertFalse(eic.reach("x", "rises")["met"])                    # nothing can do it, and nobody said what it is
        eic.want("x", "rises", dict(v="sales"), cases(*RULES["rises"]))
        r = eic.reach("x", "rises")
        self.assertTrue(r["met"], r)
        self.assertEqual(r["value"], 2)
        self.assertEqual(r["able"]["came_from"], "built here")
        self.assertEqual([s[1].split()[0] for s in r["steps"]], ["make", "work"])
        case.learn("sales", [1, 2, 3], "measured", "owner")                 # a new reading: worked out again, not made again
        again = eic.reach("x", "rises")
        self.assertEqual((again["value"], len(again["steps"])), (2, 1))

    def test_it_is_used_again_elsewhere_by_what_it_does_and_built_on(self):
        eic = EIC()
        eic.record.open("x").learn("a", [1, 2], "measured", "owner")
        eic.want("x", "rises", dict(v="a"), cases(*RULES["rises"]))
        self.assertTrue(eic.reach("x", "rises")["met"])
        eic.record.open("y").learn("steps", [5, 1, 2], "measured", "owner")
        eic.want("y", "climbs", dict(h="steps"), [(dict(h=i["v"]), o) for i, o in cases(*RULES["rises"], seed=8)])
        r = eic.reach("y", "climbs")
        self.assertEqual((r["value"], r["able"]["came_from"]), (1, "kept ability way1"))
        z = eic.record.open("z")
        z.learn("h", [5, 6, 7], "measured", "owner")
        z.learn("n", 4, "measured", "owner")
        eic.want("z", "score", dict(v="h", n="n"), cases(lambda r: dict(v=row(r), n=r.randint(0, 6)),
                                                         lambda v, n: n * sum(v[i] > v[i - 1] for i in range(1, len(v)))))
        r = eic.reach("z", "score")
        self.assertEqual(r["value"], 8)
        self.assertEqual(r["able"]["built_on"], ["way1"])

    def test_failing_is_said_and_not_tried_again_without_something_new(self):
        eic, rng = EIC(), random.Random(3)
        eic.record.open("x").learn("a", 3, "measured", "owner")
        eic.want("x", "luck", dict(a="a"), [(dict(a=i), rng.randint(0, 9)) for i in range(20)])
        first = eic.reach("x", "luck", effort=30000, seconds=10)
        self.assertFalse(first["met"])
        self.assertIn("No way was found", first["question"]["says"])
        again = eic.reach("x", "luck", effort=30000, seconds=10)
        self.assertEqual((again["met"], again["steps"]), (False, []))
        eic.want("x", "luck", dict(a="a"), [(dict(a=i), i + 1) for i in range(20)])
        self.assertEqual(eic.reach("x", "luck")["value"], 4)


if __name__ == "__main__":
    unittest.main()
