"""Calculating backwards from right answers to the calculation behind them."""
import random
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from bridge.eic import backwards as B

LAWS = {                            # made up for this test
    "a + 1.7 * (b - 40)": (lambda a, b: a + 1.7 * (b - 40), 2),
    "300 * a * b / (c * d)": (lambda a, b, c, d: 300 * a * b / (c * d), 4),
    "a * sqrt(b) / 55": (lambda a, b: a * b ** 0.5 / 55, 2),
    "3 * a + b / 14 - c / 2.2": (lambda a, b, c: 3 * a + b / 14 - c / 2.2, 3),
    "a - b - c - 0.4 * (d - 30)": (lambda a, b, c, d: a - b - c - 0.4 * (d - 30), 4),
}


def cases(law, n, many, seed=1, places=2):
    dice = random.Random(seed)
    rows = [{name: round(dice.uniform(20, 160), 1) for name in "abcd"[:n]} for _ in range(many)]
    return [(row, f"{law(**row):.{places}f}") for row in rows]


class Backwards(unittest.TestCase):
    def test_a_few_right_answers_give_the_calculation_away(self):
        for name, (law, n) in LAWS.items():
            with self.subTest(name):
                rows = cases(law, n, 8)
                bits, formula = B.best(rows[:4])[0]
                self.assertGreater(bits, B.PROVED)
                for row, right in rows[4:]:             # and it holds for those that it was not made from
                    self.assertAlmostEqual(B.worth(formula, [(row, right)])[1], float(right), delta=0.02)

    def test_answers_that_have_nothing_to_do_with_the_values_prove_nothing(self):
        dice, sure = random.Random(5), 0
        for turn in range(24):
            rows = [({name: round(dice.uniform(20, 160), 1) for name in "abc"}, f"{dice.uniform(10, 200):.2f}") for _ in range(1 + turn % 3)]
            sure += any(bits >= B.PROVED for bits, _ in B.best(rows))
        self.assertEqual(sure, 0)

    def test_one_value_that_was_read_wrongly_does_not_hide_the_calculation(self):
        rows = cases(LAWS["a + 1.7 * (b - 40)"][0], 2, 5)
        rows[2] = ({**rows[2][0], "a": rows[2][0]["a"] + 31}, rows[2][1])
        bits, formula = B.best(rows)[0]
        self.assertGreater(bits, B.PROVED)
        self.assertAlmostEqual(B.worth(formula, rows[4:])[1], float(rows[4][1]), delta=0.02)

    def test_a_group_with_a_constant_of_its_own_is_found(self):
        """The same calculation for all, and one number in it is another one for some of them: a factor, a summand, or something that only counts for them. Two of each group are enough, and three where there are three terms."""
        for name, n, law in (("factor", 4, lambda a, b, g: (0.6 if g else 0.5) * a * (b - 40)), ("summand", 4, lambda a, b, g: (31 if g else 24) + 1.7 * a), ("summand among three", 6, lambda a, b, g: (31 if g else 24) + 1.7 * a - b),
                             ("only for some", 4, lambda a, b, g: a * b / 7 * (1 if g else 0.85))):
            with self.subTest(name):
                rows = [({"a": x, "b": y, "g": float(g)}, f"{law(x, y, g):.3f}") for x, y, g in ((62.3, 118.1, 1), (97.4, 77.7, 0), (81.9, 141.6, 1), (45.2, 93.8, 0), (133.7, 64.9, 1), (71.6, 109.3, 0), (55.5, 101.3, 1), (88.8, 70.1, 0))]
                bits, formula = B.best(rows[:n])[0]
                self.assertGreater(bits, B.PROVED)
                self.assertIn("if g else", formula)
                for row, right in rows[n:]:
                    self.assertAlmostEqual(B.worth(formula, [(row, right)])[1], float(right), delta=0.05)

    def test_a_group_does_not_make_accidents_into_proofs(self):
        dice, sure = random.Random(8), 0
        for turn in range(16):
            rows = [({**{name: round(dice.uniform(20, 160), 1) for name in "abc"}, "g": float(i % 2)}, f"{dice.uniform(10, 200):.2f}") for i in range(2 + turn % 4)]
            sure += any(bits >= B.PROVED for bits, _ in B.best(rows))
        self.assertEqual(sure, 0)

    def test_a_constant_that_nobody_knows_is_worked_out(self):
        rows = cases(LAWS["a + 1.7 * (b - 40)"][0], 2, 1)
        self.assertEqual(B.solved("a + c * (b - 40)", rows), "a + 1.7 * (b - 40)")
        self.assertEqual(B.solved("a * b / c", [({"a": 6.0, "b": 89.0}, "1.31852")]), "a * b / 405")
        self.assertEqual(B.solved("a + b", rows), "a + b")

    def test_only_a_plain_calculation_is_worked_out(self):
        start = time.monotonic()
        for text in ("9**9**9**9**9", "().__class__", "__import__('os')", "a +", "a / (b - b)", "a.real", "[a]", "(0 - a) ** 0.5"):
            self.assertEqual(B.worth(text, [({"a": 2.0, "b": 3.0}, "5")])[0], float("-inf"), text)
        self.assertLess(time.monotonic() - start, 1)

    def test_a_number_is_known_as_closely_as_it_is_written(self):
        self.assertEqual([B.written(x) for x in ("137.84", "1,250", "−3.5", "6", "6.0", "12 mg", "")], [(137.84, 0.005), (1250.0, 0.5), (-3.5, 0.05), (6.0, 0.5), (6.0, 0.5), None, None])
        self.assertEqual([B.digits(x) for x in (0.024, 1000, 1.75, 140, 0.5)], [2, 1, 3, 2, 1])


if __name__ == "__main__":
    unittest.main()
