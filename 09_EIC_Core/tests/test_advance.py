"""EIC writes rules for its own search, compares ways of working from the same state with the same means, and keeps only what did better."""
import ast
import os
import random
import time
import unittest

from eic.foundation import EIC, advance, contest, judging, order
from eic.foundation.contest import Came, apart, both, by_chance, verdict
from eic.foundation.growth import careful
from eic.foundation.keeping import Library
from eic.foundation.loop import Control
from eic.foundation.search import Pool, _own_claims, search
from eic.foundation.systems import load
from test_foundation import forks


class Language(unittest.TestCase):
    def test_a_rule_gives_what_it_says(self):
        f = [0.0] * len(judging.NAMES)
        f[judging.NAMES.index("cost")], f[judging.NAMES.index("lost")] = 2.0, 3.0
        self.assertEqual(judging.rule("cost + lost * 2")(f), 8.0)
        self.assertEqual(judging.rule("cost if lost < 2 else max(cost, lost)")(f), 3.0)

    def test_nothing_but_the_language_can_be_run(self):
        for bad in ("__import__('os')", "cost.real", "open('x')", "cost ** 9", "[cost]", "lambda: 1", "cost if 1 else 2", "'a'", "unknown", "min(cost)", "True", ""):
            with self.assertRaises(judging.Wrong, msg=bad):
                judging.rule(bad)
        with self.assertRaises(judging.Wrong):
            judging.rule(" + ".join(["cost"] * 40))

    def test_every_rule_it_writes_is_one_and_uses_something(self):
        m, good = judging.Maker(random.Random(4)), []
        for n in range(400):
            r = m.next(good)
            self.assertIsInstance(judging.rule(judging.both(r)[0])([1.0] * len(judging.NAMES)), (int, float))
            self.assertTrue(judging.reads(r))
            good = [r, *good][:4]
            m.kept = tuple(p for g in good for p in judging.parts(g))[:6]              # pieces of any form are put into others
        self.assertGreater(len(set(good)), 1)

    def test_parts_are_what_the_rule_is_made_of(self):
        self.assertIn("lost * 2", judging.parts("cost + lost * 2"))
        for p in judging.parts("min(cost, age) + lost * 2"):
            ast.parse(p, mode="eval")


class Comparing(unittest.TestCase):
    def test_what_one_way_does_cannot_reach_the_other_or_the_one_who_asked(self):
        held = [0]

        def way():
            held[0] += 1
            return Came(float(held[0]))
        self.assertEqual([c.value for c in both([way, way], 1)], [1.0, 1.0])
        self.assertEqual(held, [0])

    def test_each_is_stopped_when_its_means_are_used_and_the_cost_is_counted(self):
        t = time.time()
        came = apart(lambda: [None for _ in iter(int, 1)], 0.0)
        self.assertEqual((came.value, came.said), (0.0, "stopped"))
        self.assertGreater(came.used, 0.5)
        self.assertLess(time.time() - t, 30)

    def test_one_that_dies_is_worth_nothing_and_harms_nobody(self):
        self.assertEqual(apart(lambda: os._exit(3), 1).value, 0.0)

    def test_too_few_or_even_results_are_no_lesson(self):
        win, lose = Came(1.0), Came(0.0)
        self.assertFalse(verdict([]).better)
        self.assertFalse(verdict([(win, lose)] * 3).better)
        self.assertFalse(verdict([(win, lose), (lose, win)] * 30).better)
        self.assertTrue(verdict([(win, lose)] * 8).better)
        self.assertFalse(verdict([(win, lose)] * 8, tried=100).better)              # after many tries a run of eight is luck

    def test_two_equal_ways_are_seldom_called_different(self):
        rng, wrong = random.Random(1), 0
        for _ in range(300):
            d = [(Came(rng.random()), Came(rng.random())) for _ in range(20)]
            wrong += verdict(d, rng=rng).better
        self.assertLess(wrong / 300, 0.09)

    def test_chance_is_counted_out_where_it_can_be(self):
        self.assertEqual(by_chance([1.0] * 5, random.Random(0)), 1 / 32)

    def test_comparing_stops_when_it_cannot_pay(self):
        self.assertFalse(contest.worth_more([0.0, 0.0, 0.0], 10, 5.0, 1000.0))
        self.assertTrue(contest.worth_more([0.3, -0.1, 0.4], 10, 5.0, 10000.0))
        self.assertFalse(contest.worth_more([0.3, -0.1, 0.4], 10, 5.0, 10.0))       # there is too little work ahead to earn it back


class Round(unittest.TestCase):
    def test_the_ways_part_from_one_state(self):
        s = order.State(400, 0, 3)
        a, b = order.start(s)[0], order.start(s)[0]
        self.assertEqual(len(a.items), len(b.items))
        came, used = order.compared((s, [advance.HAND, advance.HAND], 1.0))
        self.assertEqual(came[0].said[:2], came[1].said[:2])
        self.assertGreaterEqual(used, sum(c.used for c in came))

    def test_a_kept_rule_is_what_the_search_goes_by_and_the_free_ways_stay(self):
        p = Pool(careful(load(forks())), None, dict(rule="cost + lost * 4"), 1, _own_claims(), [])
        p.turn(Control(1000, 10))
        p.turn(Control(1000, 10))
        self.assertEqual(sorted(w.name for w in p.ways), ["chance", "own rule", "plain"])
        self.assertEqual([w.name for w in p.ways if w.free], ["plain", "chance"])

    def test_ideas_that_wait_are_judged_again_when_the_way_says_so(self):
        for when in judging.WHEN:
            p, c = Pool(careful(load(forks())), None, dict(rule="cost + lost * 4 + tried + cause" + judging.AGAIN + when), 1, _own_claims(), []), Control(3000, 30)
            while p.met is None and p.turn(c):
                pass
            if when != "coming closer":                    # that can happen before there is anything to judge anew
                self.assertGreater(p.judged_again, 0, when)
            own = next(w for w in p.ways if not w.free)
            for n, v in own.now.items():
                if p.items[n] is not None and p.items[n][2] == "steps":
                    self.assertAlmostEqual(own.value(p.items[n][0]), v)
        with self.assertRaises(judging.Wrong):
            judging.both("cost" + judging.AGAIN + "a whim")

    def test_a_kept_rule_reaches_later_work_and_can_be_withdrawn(self):
        e = EIC()
        e.own.learn(advance.WAY + order.Order.name, dict(rule="cost + lost * 4"), "inferred", "EIC")
        self.assertEqual(Library(e.own).lore()["rule"], "cost + lost * 4")
        got = search(careful(load(forks())), Library(e.own), Control(60000, 60), workers=1)
        self.assertTrue(got.course.met)
        self.assertIn("own rule", got.lore[0]["ways"])
        e.own.withdraw(advance.WAY + order.Order.name, "the owner said so")
        self.assertNotIn("rule", Library(e.own).lore())

    def test_a_round_that_finds_nothing_better_keeps_nothing_and_says_so(self):
        e = EIC()
        saved = advance.PRACTISE, advance.FRESH, advance.CLASS
        advance.PRACTISE, advance.FRESH, advance.CLASS = 6, 6, 3
        try:
            got = e.advance(5)
        finally:
            advance.PRACTISE, advance.FRESH, advance.CLASS = saved
        self.assertIsNone(got["kept"])                                              # six pieces of work cannot show it
        self.assertIsNone(e.own.value(advance.WAY + order.Order.name))
        told = e.own.value("round:" + order.Order.name)
        self.assertEqual(told["why"], got["why"])
        self.assertGreater(told["used"], 0)
        self.assertGreater(e.own.value(advance.DRAWN + order.Order.name), advance.FIRST_DRAWN)        # what was drawn is not drawn again


if __name__ == "__main__":
    unittest.main()
