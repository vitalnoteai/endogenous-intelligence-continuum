"""Numbers as people write them: read, compared, worked out, rounded and written down again.

Most of these cases come from an independent review that found right rules giving wrong prices.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_numbers.py.
"""
import random
import unittest
from decimal import ROUND_HALF_UP, Decimal

from at_once import Office
from bridge.eic import reading as R, second, understand as U
from bridge.eic.language import attempt
from bridge.eic.values import near

D = Decimal
V = [("var", f"v{i}") for i in range(4)]


def cents(value):
    return str(D(value).quantize(D("0.01"), ROUND_HALF_UP))


def both(expr, **env):
    """What the two interpreters make of a program: a value, or None where it has none."""
    ok, first = attempt(expr, env)
    try:
        other = second.run(expr, env)
    except (second.Fault, ArithmeticError, ValueError, TypeError):
        other = None
    return first if ok else None, other


class Reading(unittest.TestCase):
    def test_commas_group_three_digits_and_otherwise_mark_decimals(self):
        for text, value, beside in (("12,5", "12.5", "12.5"), ("7,25", "7.25", "7.25"), ("0,125", "0.125", "0.125"), ("1.234,50", "1234.50", "1234.50"),
                                    ("1.234.567", "1234567", "1234567"), ("1,234,567.89", "1234567.89", "1234567.89"), ("-3,5", "-3.5", "-3.5"),
                                    ("1,200", "1200", "1.200"), ("1.200", "1.200", "1200"), ("+4", "4", "4"), ("2.5e-3", "0.0025", "0.0025")):
            self.assertEqual((str(R.amount(text)), str(R.amount(text, comma=True))), (value, beside), text)
        for text in ("1,23,456", "1..2", "1,2,3", ",", ""):
            with self.assertRaises(R.Mismatch, msg=text):
                R.amount(text)

    def test_a_whole_number_is_not_made_of_decimals(self):
        self.assertEqual(R.Whole("comma").parse("1,200"), 1200)
        for text in ("12,5", "12.5", "1,20"):
            with self.assertRaises(R.Mismatch):
                R.Whole("comma").parse(text)

    def test_two_numbers_with_a_bare_comma_between_them_may_still_be_a_pair(self):
        texts = [f"Go to {a},{b} on the map." for a, b in ((3, 5), (7, 2), (12, 4), (9, 31), (1, 8))]
        columns = {kind: column for _, kind, column, _ in R.Reading(texts).columns(texts)}
        self.assertEqual(columns[("list", "int")][:2], [(3, 5), (7, 2)])
        self.assertEqual(str(columns["dec"][2]), "12.4")

    def test_the_minus_and_the_spaces_of_typesetters(self):
        texts = [f"It is {a} degrees and falls by 4." for a in ("3", "12", "\u22125", "0", "-7")]
        self.assertEqual(R.Reading(texts).columns(texts)[0][2], [3, 12, -5, 0, -7])
        self.assertTrue(U.matches(R.Whole(), "\u22125", -5))


class Answers(unittest.TestCase):
    """How the numbers in answers are recognised and written."""

    def test_one_odd_number_does_not_turn_lists_of_numbers_into_text(self):
        """A single "-0.0" among 24 sorted lists was enough, and nothing could be learned about any of them."""
        texts = ["['-76.1', '-0.0', '4.1', '47.0']", "['1.5', '2.0']", "['3.25', '7.0', '9.1']"]
        form = R.answers(texts)[0]
        self.assertEqual(form.kind, ("list", "dec"))
        R.tune(form, [form.parse(t) for t in texts], texts)
        self.assertEqual(form.show((D("1.5"), D("-7"), D("22.75"))), "['1.5', '-7.0', '22.75']")
        self.assertTrue(U.matches(form, texts[0], (D("-76.1"), D(0), D("4.1"), D(47))))

    def test_numbers_as_programs_print_them(self):
        texts = ["7.810071716161079e-08", "274275532727716.8", "1.13382551327841e+23", "-5.5255143638834526e-21", "1.0"]
        form = R.answers(texts)[0]
        self.assertEqual(form.kind, "dec")
        R.tune(form, [form.parse(t) for t in texts], texts)
        self.assertEqual([form.show(form.parse(t)) for t in texts], texts)
        for power, text in ((-4, texts[0]), (7, "-2740512.0"), (2, "1.5")):
            self.assertEqual(U.matches(form, text, D("-59.8186") ** power), power == -4)

    def test_a_plus_that_is_written_is_written_again(self):
        """A fluid balance is given as +250 or -30. With the plus left out it would not be the same answer, and as text it could not be worked out."""
        for given, nought in ((["+250", "-30", "+1200", "+0"], "+0"), (["+250", "-30", "0", "+75"], "0")):
            form = R.answers(given)[0]
            self.assertEqual((form.kind, [form.parse(x) for x in given[:2]]), ("int", [250, -30]))
            self.assertEqual([form.show(v) for v in (5, -7, 0)], ["+5", "-7", nought])
        self.assertEqual(R.answers(["12", "-7", "30"])[0].show(5), "5")

    def test_only_the_numbers_may_be_written_differently(self):
        form = R.Record([R.Real(), " kg"])
        for text, fits in (("1.50 kg", True), ("-0.0 kg", True), ("2.5e-07 kg", True), ("1.5  kg", False), ("1.5 g", False)):
            self.assertEqual(R.exact(form, [text]), fits, text)
        self.assertEqual(form.fields[0].form, "given")


class Comparing(unittest.TestCase):
    def test_only_the_stated_number_may_be_the_rounded_one(self):
        self.assertTrue(near(D("33.634"), D("33.6")))
        self.assertFalse(near(D("33.6"), D("33.634")))              # a rule that ignores a small amount is wrong
        self.assertFalse(near(D("0.0"), D("0.04")))
        self.assertFalse(near(12, D("12.4")))
        self.assertTrue(near((D("0.333333"), 2), (D("0.33"), 2)))
        self.assertFalse(near(True, D(1)) or near("1", D(1)))

    def test_what_counts_is_what_the_person_would_read(self):
        form = R.Real("fix2")
        self.assertTrue(U.matches(form, "6.70", D("6.695")))
        self.assertFalse(U.matches(R.Real("fix2:even"), "6.71", D("6.705")))        # this would be written 6.70
        self.assertFalse(U.matches(form, "6.695", D("6.695")))                      # and this 6.70, which says less than was stated


class Calculating(unittest.TestCase):
    """Both interpreters, each in its own way."""

    def test_powers_that_are_not_whole(self):
        for text, value in (("16^0.5", 4), ("9**1.5", 27), ("4^2.5 + 1", 33), ("2^-1", D("0.5"))):
            for found in both(("worked_out_exactly", V[1]), v1=text):
                self.assertTrue(near(found, D(value)), (text, found))
        self.assertEqual(both(("worked_out", V[1]), v1="(0-4)^0.5"), (None, None))

    def test_numbers_in_a_text(self):
        for text, numbers in (("1,200 apples and 5 pears", (1200, 5)), ("10 and \u22125", (10, -5)), ("3,4 or 12", (3, 4, 12)), ("1,2345", (1, 2345)), ("7.0 kg", (7,))):
            self.assertEqual(both(("figures", V[1]), v1=text), (numbers, numbers), text)
        # Passing over 4.5 in silence and answering 5 would be worse than having no answer.
        self.assertEqual(both(("total", ("figures", V[1])), v1="3 and 4.5 and 2"), (None, None))

    def test_halves_are_rounded_away_from_nought(self):
        for value, places, result in (("6.695", 2, "6.70"), ("0.125", 2, "0.13"), ("-2.5", 0, "-3"), ("2.4999", 0, "2")):
            self.assertEqual([str(x) for x in both(("round_to", V[1], V[2]), v1=D(value), v2=places)], [result, result])

    def test_a_long_division_leaves_no_dust(self):
        expr = ("mul", ("div", V[1], V[2]), V[3])
        self.assertEqual([str(x) for x in both(expr, v1=500, v2=3, v3=6)], ["1000", "1000"])
        self.assertEqual([str(x) for x in both(expr, v1=1, v2=49, v3=49)], ["1", "1"])
        third = both(("div", V[1], V[2]), v1=1, v2=3)
        self.assertEqual(third[0], third[1])
        self.assertTrue(str(third[0]).startswith("0.33333333333333333333"))         # what never ends keeps its digits until it is written down


class Writing(unittest.TestCase):
    def written(self, texts, values, new):
        form = R.answers(tuple(texts))[0]
        R.tune(form, [D(v) for v in values], texts)
        self.assertEqual([U.wording(form, D(v)) for v in values], list(texts), form.form)
        again = U.thaw(U.freeze(form))
        self.assertEqual(U.freeze(again), U.freeze(form))
        return [U.wording(again, D(v)) for v in new]

    def test_new_numbers_look_like_the_examples(self):
        third = D(100) / 3
        for texts, values, new, expected in (
                (["6.70", "12.05", "3.00"], ["6.695", "12.045", "3"], ["0.005", "1234.5", "-0.001", third], ["0.01", "1234.50", "0.00", "33.33"]),
                (["6.5", "7", "8.25"], ["6.50", "7.00", "8.25"], ["5.00", third], ["5", "33.33"]),
                (["6.5", "7.0", "8.25"], ["6.5", "7", "8.25"], ["12", third], ["12.0", "33.33"]),
                (["1,200.50", "950.00", "12,000.25"], ["1200.5", "950", "12000.25"], ["1234567.891"], ["1,234,567.89"]),
                (["1.200,50", "950,00", "12.000,25"], ["1200.5", "950", "12000.25"], ["1234567.891"], ["1.234.567,89"]),
                (["12,5", "7", "3,25"], ["12.5", "7", "3.25"], ["9.10"], ["9,1"]),
                (["6.69", "12.04", "3.33"], ["6.699", "12.049", "3.339"], ["1.999"], ["1.99"]),
                (["1.25e-3", "3.40e+5"], ["0.00125", "340000"], ["0.000123456"], ["1.23e-4"])):
            self.assertEqual(self.written(texts, values, new), expected, texts)

    def test_one_example_written_differently_does_not_cost_the_others_their_style(self):
        texts = ["6.70", "12.05", "3.00", "4", "1.25"]
        form = R.answers(tuple(texts))[0]
        R.tune(form, [D(v) for v in ("6.695", "12.045", "3", "4", "1.25")], texts)
        self.assertEqual(U.wording(form, D("6.695")), "6.70")

    def test_a_number_as_short_as_possible_is_as_exact_as_the_others(self):
        form = R.answers(("6.5", "7", "8.25"))[0]
        self.assertFalse(near(D("7.4"), form.parse("7")))            # "7" stands beside "8.25", so it means 7.00
        self.assertTrue(near(D("7.004"), form.parse("7")))


class AskedByPeople(Office):
    """The same through the ordinary way of asking."""
    rng = random.Random(1)

    def kind(self, make, count=16, later=12):
        rows = [make() for _ in range(count + later)]
        first = self.ask(rows[0][0], rows[1:count + 1])
        self.assertEqual(first["answer"], rows[0][1], first["question"])
        doubted = [] if first["verified"] else [first["note"]]
        for text, answer in rows[count + 1:]:
            view = self.ask(text)
            self.assertEqual(view["answer"], answer, text)
            doubted += [] if view["verified"] else [view["note"]]
        self.assertLessEqual(len(doubted), 2, doubted)
        self.assertTrue(all("the examples go from" in note for note in doubted), doubted)          # the only reason for doubt is a number far from all of them
        return first

    def test_a_tip_is_right_to_the_cent(self):
        def tip():
            price = D(self.rng.randint(100, 9999)) / 100
            return f"The bill is {price:.2f} euros. How much is a tip of 15 percent?", cents(price * D("0.15"))
        self.kind(tip)

    def test_a_decimal_comma_is_never_read_as_nothing(self):
        def fee():
            price = D(self.rng.randint(100, 99999)) / 100
            return f"What is a fee of 20 percent on {price:.2f} euro?", cents(price * D("0.2"))
        self.kind(fee)
        for text, answer in (("12,5", "2.50"), ("7,25", "1.45"), ("1.234,50", "246.90")):
            self.assertEqual(self.ask(f"What is a fee of 20 percent on {text} euro?")["answer"], answer)

    def test_small_amounts_count(self):
        """33.6 kg and 17 labels of 2 g each are 33.634 kg. A rule that forgets the labels comes to 33.6, and that is not the same."""
        def crate():
            weight, labels = D(self.rng.randint(20, 400)) / 10, self.rng.randint(3, 24)
            return f"A crate weighs {weight:.1f} kg and gets {labels} labels of 2 g each. What does it weigh in kg with its labels?", f"{weight + labels * D('0.002'):.3f}"
        self.kind(crate)

    def test_a_recipe_for_more_people(self):
        def recipe():
            grams, people, more = self.rng.randint(5, 60) * 10, self.rng.randint(2, 9), self.rng.randint(2, 12)
            value = D(grams * more) / people
            return f"{grams} g of flour are enough for {people} people. How much is needed for {more}?", format(D(cents(value)).normalize(), "f")
        self.kind(recipe)


if __name__ == "__main__":
    unittest.main()
