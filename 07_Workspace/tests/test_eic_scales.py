"""Constants that no request mentions: finding them, writing them simply, and knowing what the examples leave open.

None of the rules here is known to EIC. Each test draws its own examples and asks about cases that were not among them.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_scales.py.
"""
import random
import unittest
from decimal import Decimal
from unittest.mock import Mock

from at_once import Office
from bridge.eic import cover, scales, second, tactics, understand as U  # noqa: F401  (tactics registers the ways of searching)
from bridge.eic.language import attempt, bits, describe
from bridge.eic.search import Goal, Solution, agree
from bridge.eic.solve import Solver
from bridge.eic.workers import LONG, rivals

C = lambda x: ("const", x)
V = lambda n: ("var", n)


def goal(rows, out, kind, kinds=None, consts=U.CONSTANTS):
    names = sorted(rows[0])
    of = lambda v: "dec" if isinstance(v, Decimal) else type(v).__name__
    return Goal(names, kinds or {n: of(rows[0][n]) for n in names}, {n: [r[n] for r in rows] for n in names}, out, kind, consts)


def half_up(x, places=0):
    return Decimal(str(x)).quantize(Decimal(1).scaleb(-places), rounding="ROUND_HALF_UP")


class Finding(unittest.TestCase):
    """What the search finds from examples alone, tried on cases it never saw."""

    def solved(self, make, rule, kind, n=24, seconds=6.0, seed=1):
        rng = random.Random(seed)
        rows = [make(rng) for _ in range(n + 200)]
        solver, g = Solver(), goal(rows[:n], [rule(r) for r in rows[:n]], kind)
        found = solver.solve(g, seconds)
        self.assertTrue(found, (g.evidence(), solver.faults))
        self.assertEqual(solver.faults, [])
        best = min(rivals(solver, g, found, 5.0), key=lambda s: s.bits)
        right = sum(agree(attempt(best.expr, r)[1], rule(r)) for r in rows[n:])
        for r in rows[:6]:
            self.assertEqual(second.run(best.expr, r, {}), attempt(best.expr, r)[1])
        return best, right / 200

    def test_a_result_that_depends_on_how_large_a_total_is(self):
        size = lambda r: (t := r["a"] + r["b"]) and ("small" if t < 25 else "medium" if t <= 60 else "large")
        best, right = self.solved(lambda rng: {"a": rng.randint(1, 50), "b": rng.randint(1, 50)}, size, "str", 40)
        self.assertGreaterEqual(right, 0.93, describe(best.expr))

    def test_amounts_that_multiply_and_divide(self):
        """Weight over height squared, with the height in centimetres. Nothing says that a metre has a hundred of them."""
        index = lambda r: half_up(Decimal(r["kg"]) * 10000 / (r["cm"] ** 2), 1)
        best, right = self.solved(lambda rng: {"kg": rng.randint(40, 130), "cm": rng.randint(145, 205)}, index, "dec")
        self.assertEqual(right, 1.0, describe(best.expr))

    def test_a_whole_number_of_something(self):
        """Tiles of a third of a metre, and only whole boxes of eight."""
        boxes = lambda r: -(-r["m"] * r["w"] * 9 // 8)
        best, right = self.solved(lambda rng: {"m": rng.randint(2, 30), "w": rng.randint(2, 30)}, boxes, "int", 30)
        self.assertEqual(right, 1.0, describe(best.expr))

    def test_so_much_for_each_and_so_much_in_any_case(self):
        warmth = lambda r: half_up(Decimal(9) * r["c"] / 5 + 32, 1)
        best, right = self.solved(lambda rng: {"c": Decimal(rng.randint(-200, 450)) / 10}, warmth, "dec")
        self.assertEqual(right, 1.0, describe(best.expr))
        self.assertIn("32", describe(best.expr))

    def test_an_answer_with_three_parts_the_last_from_the_first(self):
        both = lambda r: ((s := r["a"] + r["b"]), r["a"] * r["b"], "heavy" if s > 40 else "light")
        best, right = self.solved(lambda rng: {"a": rng.randint(2, 40), "b": rng.randint(2, 40)}, both, ("tup", "int", "int", "str"), 40)
        self.assertGreaterEqual(right, 0.95, describe(best.expr))

    def test_what_all_answers_begin_or_end_with(self):
        """"Add an s" was out of reach: only pieces of the request were tried as the known end of an answer, never what all answers have in common."""
        word = lambda rng: {"v1": "".join(rng.choice("abdegiklmnoprtu") for _ in range(rng.randrange(3, 9)))}
        for rule in (lambda r: r["v1"] + "s", lambda r: "un" + r["v1"], lambda r: f"[{r['v1']}]"):
            self.assertEqual(self.solved(word, rule, "str", n=10)[1], 1.0, rule({"v1": "bed"}))

    def test_results_without_any_order_have_no_limits(self):
        """Labels thrown at random. Whatever explains them all would have to say more than the labels do."""
        rng = random.Random(4)
        rows = [{"a": rng.randint(1, 99), "b": rng.randint(1, 99)} for _ in range(30)]
        solver, g = Solver(only={"graded"}), goal(rows, [rng.choice(["red", "blue", "green"]) for _ in rows], "str")
        self.assertEqual(solver.solve(g, 1.5), [])


class Simplest(unittest.TestCase):
    def test_the_fewest_digits_that_fit(self):
        for low, high, kind, number in ((0.5428, 0.5571, {}, "0.55"), (31.2, 33, {}, "32"), (-17, -11, {}, "-14"), (8, 9, {"above": True}, "9"), (8, 9, {"below": True}, "8"),
                                        (-3, 5, {}, "0"), (0.00071, 0.00079, {}, "0.00075"), (61234, 61236, {}, "61235"), (0.9, 0.9, {}, "0.9")):
            self.assertEqual(str(scales.simplest(low, high, **kind)), number, (low, high, kind))
        self.assertIsNone(scales.simplest(3, 3, above=True))
        self.assertIs(type(scales.simplest(1.5, 2.5)), int)

    def test_a_number_the_request_mentions_is_preferred(self):
        """The examples allow any limit from 0.86 to 0.92. The request says 0.9."""
        g = goal([{"x": Decimal(x)} for x in ("0.2", "0.5", "0.7", "0.86", "0.92", "1.1", "1.4", "2.2")], [False] * 4 + [True] * 4, "bool", consts=(*U.CONSTANTS, ("dec", Decimal("0.9"), 5.0)))
        named = next(scales._grades(solver := Solver(), solver.node(g)))
        self.assertEqual(named.expr, ("less", C(Decimal("0.9")), V("x")))
        free = next(scales._grades(solver := Solver(), solver.node(goal([dict(r) for r in map(g.env, range(8))], g.out, "bool"))))
        self.assertLess(named.bits, free.bits)

    def test_words_that_the_request_mentions_are_no_limits(self):
        rows = [{"x": v} for v in (60, 101, 130, 144, 160, 190)]
        g = goal(rows, ["normal" if r["x"] < 140 else "high" for r in rows], "str", consts=(("str", "high", 3), ("int", 140, 3), ("dec", Decimal("141.5"), 4)))
        solver = Solver(only=["graded"])
        found = solver.solve(g, 3)
        self.assertEqual(solver.faults, [])
        self.assertIn("140", str(found[0].expr))

    def test_numbers_stated_in_every_request(self):
        read = lambda say: U.stated(U.Meaning.learn([say.format(a, b) for a, b in ((3, 8), (14, 5), (77, 31), (6, 92), (45, 18))]))
        self.assertEqual([(k, str(v)) for k, v, _ in read("Tank {} holds {} litres. Is that above 0.9 of the rest?")], [("dec", "0.9")])
        self.assertEqual(read("Valve B12 has {} turns and {} bars. Which 1 is it, or 2?"), ())                  # part of a name, and what is always offered
        self.assertEqual(read("Of 11, 12, 13, 14, 15, 16 and 17 take {} and {}."), ())                         # too many for any to stand out


class Open(unittest.TestCase):
    """What the examples leave open is known to be open."""

    def test_both_ends_of_a_range_come_along(self):
        g = goal([{"x": x} for x in (1, 2, 3, 4, 5, 7, 20, 22, 24, 25, 27, 30)], ["low"] * 6 + ["high"] * 6, "str")
        solver = Solver(only={"graded"})
        found = solver.solve(g, 1.0, want=9)
        says = lambda x: {attempt(s.expr, {"x": x})[1] for s in found}
        self.assertEqual([says(x) for x in (6, 8, 13, 19, 21)], [{"low"}, {"low", "high"}, {"low", "high"}, {"low", "high"}, {"high"}])
        self.assertLess(found[0].bits, min(s.bits for s in found[1:]))

    def test_nothing_is_open_between_neighbours(self):
        g = goal([{"x": x} for x in range(1, 13)], ["low"] * 6 + ["high"] * 6, "str")
        solver = Solver(only={"graded"})
        self.assertEqual(len({tuple(attempt(s.expr, {"x": x})[1] for x in range(1, 40)) for s in solver.solve(g, 1.0, want=9)}), 1)

    def test_a_rate_known_from_rounded_results(self):
        rng = random.Random(2)
        rows = [{"x": rng.randint(20, 90)} for _ in range(12)]
        solver = Solver(only={"in_proportion", "straight_line"})
        found = solver.solve(goal(rows, [half_up(r["x"] * 0.0737, 1) for r in rows], "dec"), 2.0, want=9)
        answers = {attempt(s.expr, {"x": 2000})[1].quantize(Decimal("0.1")) for s in found}
        self.assertGreater(len(answers), 1)                     # far from the examples the rules part
        self.assertTrue(min(answers) <= half_up(2000 * 0.0737, 1) <= max(answers), answers)

    def test_a_simple_number_in_a_narrow_range_settles_it(self):
        """Fifteen percent of enough amounts, to the cent. That 0.15 lies in so narrow a range is no accident, and no other rate is considered."""
        rng = random.Random(3)
        rows = [{"x": Decimal(rng.randint(100, 9999)) / 100} for _ in range(16)]
        solver = Solver(only={"in_proportion"})
        self.assertEqual([describe(s.expr) for s in solver.solve(goal(rows, [half_up(r["x"] * Decimal("0.15"), 2) for r in rows], "dec"), 1.0, want=9)], ["x * 0.15"])

    def test_a_larger_rule_keeps_what_its_parts_leave_open(self):
        part = Solution(C(4), 5, ("graded",), also=[Solution(C(3), 6)])
        whole = part.within(lambda e: ("add", V("x"), e), 7)
        self.assertEqual([(s.expr, s.bits) for s in (whole, *whole.also)], [(("add", V("x"), C(4)), 12), (("add", V("x"), C(3)), 13)])


class Price(unittest.TestCase):
    def setUp(self):
        self.goal = goal([{"x": x} for x in range(3, 15)], [x * 2 for x in range(3, 15)], "int")
        self.solver = Solver()
        self.node, self.solver.depth = self.solver.node(self.goal), 1

    def test_the_cheaper_way_to_a_rule_sets_its_price_and_brings_its_rivals(self):
        rule, other = ("mul", V("x"), C(2)), ("add", V("x"), V("x"))
        self.solver.accept(self.node, Solution(rule, 22), "one")
        self.assertFalse(self.solver.accept(self.node, Solution(rule, 15, also=[Solution(other, 16)]), "two"))
        self.assertEqual({s.expr: s.bits for s in self.node.solutions}, {rule: 15, other: 16})
        self.solver.accept(self.node, Solution(rule, 30), "three")
        self.assertEqual(self.node.solutions[0].bits, 15)

    def test_a_low_price_for_unknown_constants_is_no_discount_on_the_rest(self):
        """The part of this rule that changes nothing goes. What stays has to cost what it costs elsewhere, however little the whole was said to cost."""
        extra = ("choose", ("less", V("x"), C(987654321)), ("mul", V("x"), C(2)), C(123456789))
        self.solver.accept(self.node, Solution(extra, 30), "one")
        (kept,) = self.node.solutions
        self.assertEqual(kept.expr, ("mul", V("x"), C(2)))
        self.assertGreaterEqual(kept.bits, 0.85 * bits(kept.expr))

    def test_the_weaker_or_longer_the_rule_the_longer_the_search_for_others(self):
        asked = []

        class Slow:
            def solve(self, goal, seconds, want):
                asked.append((seconds, want))
                return []
        plain = 0.5 * LONG
        for size, evidence in ((plain, 90), (plain, plain + 10), (plain, plain - 5), (LONG + 80, 900), (9 * LONG, 9000)):
            rule = [Solution(C(1), size)]
            self.assertIs(rivals(Slow(), Mock(evidence=lambda known=evidence: known), rule, 9.0), rule)
        sure, less, least, long, longest = asked
        self.assertEqual(sure, (0.25, 3))
        self.assertTrue(sure[0] < less[0] < least[0] <= 2.5 and sure[1] < less[1] < least[1], asked)
        self.assertTrue(sure[0] < long[0] < longest[0] <= 3.5, asked)                  # well supported, but perhaps a roundabout way of saying something short


class Unsettled(unittest.TestCase):
    """What passes in silence when a rule is right about everything known."""

    def test_an_amount_further_from_the_limit_than_any_so_far(self):
        rule = ("choose", ("less", V("t"), C(9)), C("severe"), C("moderate"))
        known = [{"t": x} for x in (3, 5, 8, 9, 11, 12)]
        self.assertEqual([cover.support(rule, {"t": x}, known) >= cover.ENOUGH for x in (2, 3, 4, 8, 9, 12, 13, 15)], [False, True, True, True, True, True, False, False])

    def test_equals_that_no_example_put_in_order(self):
        pairs, by_second = V("xs"), ("fn", ("x",), ("two", V("x")))
        winner, value = ("one", ("most", by_second, pairs)), ("two", ("most", by_second, pairs))
        tie, clear = {"xs": (("a", 4), ("b", 4))}, {"xs": (("a", 4), ("b", 3), ("c", 3))}
        known = [{"xs": (("a", 1), ("b", 5))}, {"xs": (("a", 7), ("b", 5))}, {"xs": (("c", 7), ("b", 9), ("d", 2))}]
        self.assertEqual([cover.support(winner, r, known) for r in (tie, clear)], [0, cover.ENOUGH])
        self.assertEqual(cover.support(value, tie, known), cover.ENOUGH)                # whoever wins, the height is the same
        known += [{"xs": (("a", 7), ("b", 7))}, {"xs": (("a", 7), ("b", 5), ("c", 7))}]
        self.assertEqual(cover.support(winner, tie, known), cover.ENOUGH)               # the first of equals won twice

    def test_equals_in_a_list_ordered_by_another(self):
        rule = ("order", ("fn", ("x", "i"), ("at", V("hours"), V("i"))), V("names"))
        known = [{"names": ("a", "b", "c"), "hours": (3, 1, 2)}, {"names": ("c", "b"), "hours": (9, 8)}, {"names": ("b", "a"), "hours": (4, 6)}]
        self.assertEqual([cover.support(rule, {"names": ("a", "b", "c"), "hours": h}, known) for h in ((3, 1, 3), (3, 1, 5))], [0, cover.ENOUGH])


class ThroughThePathway(Office):
    def settled(self, view):
        """The best answer there is, if EIC would rather ask than answer."""
        if view["status"] == "waiting":
            self.mind.settle_for(view["id"], wait=0)
            self.rounds(lambda: self.state.get("request", view["id"])["status"] != "open")
        return self.mind.view(view["id"])

    def test_an_answer_the_examples_do_not_settle_is_not_called_tested(self):
        """Cards up to 20 g, letters up to 50 g, large ones up to 500 g. The examples have nothing heavier than 400 g, nor anything between 45 g and 90 g."""
        say = "A letter of {} g, sent today. Which stamp?".format
        stamp = lambda g: "green" if g <= 20 else "blue" if g <= 50 else "red" if g <= 500 else "gold"
        weights = [5, 8, 10, 13, 15, 18, 20, 21, 24, 27, 30, 33, 36, 40, 43, 45, *range(90, 401, 14)]
        first = self.ask(say(28), [(say(w), stamp(w)) for w in weights], seconds=30)
        self.assertEqual((first["answer"], first["verified"]), ("blue", True), first["note"])
        for grams, settled in ((34, True), (235, True), (60, False), (700, False)):
            view = self.settled(self.ask(say(grams)))
            self.assertEqual(view["verified"], settled, (grams, view["answer"], view["confidence"], view["note"]))
            self.assertTrue(view["answer"] == stamp(grams) or not settled, (grams, view["answer"]))


if __name__ == "__main__":
    unittest.main()
