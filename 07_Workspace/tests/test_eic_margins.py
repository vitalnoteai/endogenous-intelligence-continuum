"""What the examples leave open must never be called tested.

Seven ways in which EIC was sure of answers that its examples did not settle. An independent review found them. In each
case the rule explained every example, and the request turned on something that no example had shown.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_margins.py.
"""
import random
import unittest
from decimal import Decimal

from at_once import Office
from bridge.eic import cover, margins, trust
from bridge.eic.language import attempt, steps_in

from tests import test_eic_evidence as hand

X, Y = ("var", "x"), ("var", "y")
D = Decimal


def play(rule, cases, answers=None):
    """The play of a rule's numbers over cases that it explains."""
    given = answers or [attempt(rule, c)[1] for c in cases]
    return {rule_at(rule, path): ends for path, ends in margins.play(rule, cases, lambda i, v: v == given[i]).items()}


def rule_at(rule, path):
    for step in path:
        rule = rule[step]
    return rule


class Play(unittest.TestCase):
    """How far each number in a rule could be moved, whichever way the rule was found."""

    def test_a_limit_has_play_between_the_cases_on_either_side(self):
        cases = [{"x": v} for v in (60, 101, 130, 144, 160, 190)]
        for rule in (("less", ("const", 140), X), ("choose", ("less", X, ("const", 140)), ("const", "fine"), ("const", "high"))):
            (low, number, high), = play(rule, cases).values()
            self.assertEqual((round(low), number, round(high)), (130, 140, 144))
        inside = ("keep", ("fn", ("i",), ("less", ("const", 140), ("var", "i"))), X)
        (low, _, high), = play(inside, [{"x": (60, 130, 144, 190)}, {"x": (101, 160)}]).values()
        self.assertEqual((round(low), round(high)), (130, 144))

    def test_every_number_is_looked_at_wherever_it_stands(self):
        grade = lambda x, cuts, names: ("const", names[-1]) if not cuts else ("choose", ("less", x, ("const", cuts[0])), ("const", names[0]), grade(x, cuts[1:], names[1:]))
        rule = grade(X, (30, 60, 80), ("fail", "pass", "merit", "distinction"))
        self.assertEqual({k: (round(a), round(b)) for k, (a, _, b) in play(rule, [{"x": v} for v in (12, 25, 33, 52, 63, 75, 86, 97)]).items()}, {30: (25, 33), 60: (52, 63), 80: (75, 86)})
        table = ("mul", X, ("table", (("dollars", D("0.91")), ("pounds", D("1.17"))), Y))
        told = [{"x": n, "y": y} for n, y in ((3, "dollars"), (40, "dollars"), (7, "pounds"))]
        near = lambda i, v: round(v, 2) == round(attempt(table, told[i])[1], 2)
        self.assertEqual({rule_at(table, path) for path in margins.play(table, told, near)}, {D("0.91"), D("1.17")})

    def test_a_number_that_the_cases_settle_has_none(self):
        cases = [{"x": v} for v in (3, 10, 25, 7)]
        self.assertEqual(play(("add", ("mul", X, ("const", 3)), ("const", 5)), cases), {})
        self.assertEqual(play(("less", ("const", 7), X), [{"x": 7}, {"x": 8}]).keys(), {7})                 # between 7 and 8 there is no whole number to ask about
        rows = [{"x": (4, 4, 9)}, {"x": (1, 1, 5, 2)}]
        self.assertEqual(play(("at", X, ("const", 0)), rows), {0: (0, 0, 1)})                               # the first or the second: nobody can tell

    def test_a_simple_number_is_believed_and_one_among_many_is_not(self):
        self.assertGreater(margins.belief(D("1.18995"), D("1.19"), D("1.19005")), 0.95)
        self.assertLess(margins.belief(D("1.16832"), D("1.16837"), D("1.16842")), 0.2)
        self.assertTrue(0.2 < margins.belief(130, 140, 144) < 0.7)

    def test_what_it_would_be_with_other_numbers(self):
        high = ("choose", ("less", ("const", 140), X), ("const", "high"), ("const", "fine"))
        loose = margins.play(high, [{"x": v} for v in (60, 130, 144, 190)], lambda i, v: v == ("fine", "fine", "high", "high")[i])
        said = lambda x: margins.leaves(high, {"x": x}, attempt(high, {"x": x})[1], lambda ok, v: v if ok else None, loose)
        self.assertEqual([said(x) for x in (100, 129, 145, 170)], [None] * 4)
        chances, (low, number, top) = said(138)
        self.assertEqual((set(chances), number), ({"fine", "high"}, 140))
        self.assertAlmostEqual(sum(chances.values()), 1.0)
        self.assertGreater(said(132)[0]["fine"], said(138)[0]["fine"])
        self.assertEqual(margins.bounds(low, top), ["130", "144"])
        self.assertEqual(margins.bounds(D("1.168321"), D("1.168342")), ["1.16832", "1.16834"])

    def test_numbers_that_make_up_for_each_other(self):
        """2.35 for each and 3.40 in any case, rounded to whole amounts. Each number alone hardly moves, both together have a lot of room."""
        fare = ("add", ("mul", X, ("const", D("2.3513"))), ("const", D("3.3853")))
        rng = random.Random(1)
        cases = [{"x": rng.randrange(5, 40)} for _ in range(14)]
        whole = lambda v: v.quantize(D(1), "ROUND_HALF_UP") if isinstance(v, D) else D(v)
        given = [whole(attempt(fare, c)[1]) for c in cases]
        loose = margins.play(fare, cases, lambda i, v: whole(D(v)) == given[i])
        group, = loose.groups
        self.assertEqual(([x for _, x in group.spots], group.sure < 0.5), ([D("2.3513"), D("3.3853")], True))
        least, most = group.reach([300.0, 1.0])
        alone = max(float(high - low) * by for (low, _, high), by in zip(loose.values(), (300, 1))) if loose else 0.0
        self.assertGreater(most - least, 3 * alone)
        for change in (least, most):                                    # both ends are reached by numbers that explain every case
            self.assertLess(abs(change), 20)
        said = margins.leaves(fare, {"x": 300}, "709", lambda ok, v: str(whole(D(v))) if ok else None, loose)
        self.assertIsNone(said[1])
        self.assertTrue({"708", "709", "710"} <= set(said[0]), said)
        self.assertIsNone(margins.leaves(fare, {"x": 12}, str(whole(attempt(fare, {"x": 12})[1])), lambda ok, v: str(whole(D(v))) if ok else None, loose))
        apart = ("choose", ("same", Y, ("const", "a")), ("mul", X, ("const", D("0.9134"))), ("mul", X, ("const", D("1.0817"))))
        rows = [{"x": rng.randrange(5, 40), "y": rng.choice("ab")} for _ in range(14)]
        self.assertEqual(margins.play(apart, rows, lambda i, v: round(v, 1) == round(attempt(apart, rows[i])[1], 1)).groups, ())      # they never act on the same case

    def test_whatever_takes_the_first_of_several_has_to_have_met_several(self):
        """Who stands where the most hours stand? With the most hours in two places, the rule takes the first, and no example says so."""
        busiest = ("at", X, ("where", Y, ("largest", Y)))
        first = ("first", ("keep", ("fn", ("i",), ("less", ("const", 40), ("var", "i"))), Y))
        costs = ("lookup", ("beside", X, Y), ("const", "Ann"))
        plain, twice = {"x": ("Ann", "Ben", "Cleo"), "y": (31, 52, 24)}, {"x": ("Ann", "Ben", "Cleo"), "y": (55, 24, 55)}
        other, same = {"x": ("Ann", "Ben", "Ann"), "y": (55, 24, 48)}, {"x": ("Ann", "Ben", "Ann"), "y": (55, 24, 55)}
        for rule in (busiest, first, costs):
            self.assertEqual(len(cover.turned(rule)), 2 if rule is busiest else 1)
            self.assertEqual(cover.support(rule, plain, [plain] * 9), cover.ENOUGH, rule[0])
            self.assertEqual(cover.support(busiest, same, [plain] * 9), cover.ENOUGH)               # it is Ann either way
            self.assertEqual(cover.support(rule, twice if rule is busiest else other, [plain] * 9), 0, rule[0])
            self.assertEqual(cover.support(rule, twice if rule is busiest else other, [plain] * 9 + [twice if rule is busiest else other] * 2), cover.ENOUGH, rule[0])
        over, both = ("less", ("const", 40), ("var", "i")), {"x": plain["x"], "y": (31, 52, 47)}
        for rule in (("at", X, ("spot", ("fn", ("i",), over), Y)), ("pick", ("fn", ("i", "n"), over), Y), ("pick", ("fn", ("i", "n"), ("less", ("const", 40), ("at", Y, ("var", "n")))), X)):
            self.assertEqual(cover.support(rule, plain, [plain] * 9), cover.ENOUGH, rule)           # one is above 40
            self.assertEqual([cover.support(rule, both, [plain] * 9 + [both] * k) for k in range(3)], [0, 1, 2], rule)      # and now two are
        once, again = {"x": ("a", "b", "c")}, {"x": ("a", "b", "a")}
        self.assertEqual([cover.support(("distinct", X), case, [once] * 9) for case in (once, again)], [cover.ENOUGH, 0])           # "a, b" or "b, a"?
        self.assertEqual(cover.support(("count", ("distinct", X)), again, [once] * 9), cover.ENOUGH)

    def test_an_operation_that_goes_two_ways_by_itself_has_to_have_gone_the_one_it_goes_now(self):
        """The number of pieces a text falls into at a word is 2 if it holds the word and 1 if not, which is a condition in disguise."""
        rule = ("add", ("count", ("cut", X, Y)), ("const", 3))
        there, not_there = {"x": "3 sisters", "y": "sisters"}, {"x": "3 brothers", "y": "sisters"}
        self.assertEqual([cover.support(rule, there, [not_there] * 9 + [there] * k) for k in range(3)], [0, 1, 2])
        self.assertEqual(cover.support(rule, not_there, [not_there] * 9), cover.ENOUGH)

    def test_without_time_nothing_is_claimed(self):
        self.assertIsNone(margins.play(("less", X, ("const", 5)), [{"x": 1}, {"x": 9}], lambda i, v: True, seconds=-1))
        self.assertEqual(cover.support(("choose", ("less", X, ("const", 5)), X, ("const", 0)), {"x": 3}, [{"x": 1}, {"x": 9}], seconds=-1), cover.LATE)


class Unlike(unittest.TestCase):
    """How far out a number is, among those seen."""

    def test_a_little_further_out_is_nothing_new_and_much_further_is(self):
        rng, kilos = random.Random(3), trust.spread(list(range(10, 58, 3)))
        self.assertEqual([trust.outside(kilos, [v]) for v in (30, 9, 57)], [None] * 3)
        self.assertEqual([trust.outside(trust.spread(list(range(10, 58)) * 4), [v]) for v in (59, 66)], [None, (66, 0.5)])       # however many there were, 59 is hardly more than 57
        self.assertEqual([trust.outside(kilos, [v]) for v in (80, 570)], [(80, 0.5), (570, 0.75)])           # ten times as heavy is another matter altogether
        self.assertEqual(trust.outside(kilos, [-3]), (-3, 0.5))
        sizes = trust.spread([int(10 ** rng.uniform(0, 5)) + 1 for _ in range(30)])
        self.assertIsNone(trust.outside(sizes, [int(sizes[1] * 1.2)]))          # where sizes run from units to thousands, the next one up is no surprise

    def test_requests_drawn_alike_are_seldom_called_far_out(self):
        rng, called = random.Random(5), 0
        for draw in range(400):
            make = (lambda: rng.randrange(1, 100)) if draw % 3 == 0 else (lambda: int(10 ** rng.uniform(0, 4))) if draw % 3 == 1 else (lambda: rng.randrange(1, 40) * rng.randrange(1, 40))
            called += trust.outside(trust.spread([make() for _ in range(18)]), [make()]) is not None
        self.assertLess(called / 400, 0.03)


class Asked(Office):
    """The same through the ordinary entry: whatever the examples leave open is said to be open."""

    def taught(self, rows, news):
        """Teach, then ask. Returns {request: what came back}."""
        said = {}
        for i, text in enumerate(news):
            view = self.ask(text, rows if not i else ())
            said[text] = view if view["answer"] is not None else self.mind.view(view["id"])
        return said

    def test_a_limit_inside_a_larger_rule(self):
        rng = random.Random(1)
        pool = [v for v in range(60, 220) if not 131 <= v <= 143]
        rule = lambda xs: ", ".join(str(x) for x in xs if x > 137) or "none"
        text = lambda xs: f"Which of these readings are too high: {', '.join(map(str, xs))}?"
        rows = []
        while len(rows) < 24:
            xs = rng.sample(pool, rng.randint(3, 6))
            if max(xs) > 143:
                rows.append((text(xs), rule(xs)))
        said = self.taught(rows, [text(xs) for xs in ((90, 189, 155, 200), (138, 189, 155, 200), (139, 101, 202, 182), (70, 160, 80, 120))])
        self.assertEqual([v["verified"] for v in said.values()], [True, False, False, True])
        open_ = said[text((138, 189, 155, 200))]
        self.assertIn("the examples only show that it lies between", " ".join((open_["basis"] or {}).get("beyond") or [open_["question"] or ""]))

    def test_equals_among_names_and_numbers_written_as_two_lists(self):
        rng, names = random.Random(1), ("Ann", "Ben", "Cleo", "Dora", "Eli", "Finn", "Gita", "Hugo", "Ines", "Kim", "Mia", "Pia")
        text = lambda who, hours: f"Names: {', '.join(who)}. Hours: {', '.join(map(str, hours))}. Who worked most?"
        rows = []
        for _ in range(14):
            who, hours = rng.sample(names, rng.randint(3, 5)), rng.sample(range(20, 60), 5)
            rows.append((text(who, hours[:len(who)]), who[hours[:len(who)].index(max(hours[:len(who)]))]))
        tie = text(("Ann", "Mia", "Dora", "Kim"), (58, 37, 58, 57))
        said = self.taught(rows, [text(("Ann", "Mia", "Dora", "Kim"), (51, 37, 58, 57)), tie])
        self.assertEqual([(v["answer"], v["verified"]) for v in said.values()][0], ("Dora", True))
        self.assertFalse(said[tie]["verified"])

    def test_an_answer_unlike_every_known_one(self):
        """No example crosses the end of a month, so adding days to the day explains them all and makes a 34th of March."""
        rng, rows = random.Random(1), []
        while len(rows) < 16:
            month, day, days = rng.randrange(1, 13), rng.randrange(1, 28), rng.choice((7, 10, 14))
            if day + days <= 28:
                rows.append((f"Invoice of 2026-{month:02}-{day:02}, {days} days to pay. When is it due?", f"2026-{month:02}-{day + days:02}"))
        news = ["Invoice of 2026-03-06, 14 days to pay. When is it due?", "Invoice of 2026-03-20, 14 days to pay. When is it due?"]
        said = self.taught(rows, news)
        self.assertEqual((said[news[0]]["answer"], said[news[0]]["verified"], said[news[1]]["verified"]), ("2026-03-20", True, False))
        if said[news[1]]["answer"]:
            self.assertIn("those of the examples go from", said[news[1]]["note"])

    def test_a_dose_for_someone_ten_times_as_heavy(self):
        rng = random.Random(1)
        rows = [(f"A child of {kg} kg. How many mg?", f"{15 * kg} mg") for kg in rng.sample(range(10, 58), 16)]
        said = self.taught(rows, ["A child of 31 kg. How many mg?", "A child of 570 kg. How many mg?"])
        self.assertEqual([v["verified"] for v in said.values()], [True, False])

    def test_the_wording_of_the_answers_does_not_hide_a_simple_limit(self):
        """Long answers leave the search fewer examples to look at. A rule that one of the others contradicts was given up for good."""
        advice = ("No treatment is needed, just drink enough water.", "Take one tablet twice a day after a meal.", "See a doctor immediately, this can be dangerous!")
        right = lambda t: advice[(t > D("37.3")) + (t > D("38.7"))]
        for seed in range(3):
            rng = random.Random(seed)
            self.start(f"fever-{seed}")
            grades = [D(rng.randrange(360, 410)) / 10 for _ in range(40)]
            text = lambda t: f"Temperature is {t} degrees. What now?"
            view = self.ask(text(D("36.5")), [(text(t), right(t)) for t in grades])
            self.assertEqual(view["answer"], advice[0], seed)
            self.assertEqual([self.ask(text(t))["answer"] for t in (D("38.0"), D("40.2"))], list(advice[1:]), seed)

    def test_a_limit_is_open_up_to_the_example_that_refuted_the_likeliest(self):
        """One example that the search had not seen refuted the simplest limit. What went into service then began at the very edge, sure of itself."""
        rng = random.Random(1)
        price = lambda n: f"{D(n) * (D('0.9') if n > 150 else 1):.2f}"
        rows = [(f"The goods come to {n} euros. What is to be paid?", price(n)) for n in (127, 138, 139, 152, 154, 194, *rng.sample(range(20, 120), 9), *rng.sample(range(200, 400), 9))]
        said = self.taught(rows, [f"The goods come to {n} euros. What is to be paid?" for n in (60, 141, 149, 300)])
        self.assertEqual([v["verified"] for v in said.values()][1:3], [False, False])
        self.assertTrue(all(v["answer"] == price(int(q.split()[4])) for q, v in said.items() if v["verified"]))

    def test_yes_or_no_is_doubted_beyond_the_examples_like_any_other_answer(self):
        rng = random.Random(3)
        text = lambda cm: f"May someone who is {cm} cm tall go on the slide?"
        rows = [(text(cm), "yes" if 120 <= cm <= 195 else "no") for cm in (rng.randrange(80, 166) for _ in range(80))]
        met = {q for q, _ in rows}
        near = next(text(cm) for cm in range(140, 160) if text(cm) not in met)
        self.assertEqual([v["verified"] for v in self.taught(rows, [near, text(196), text(240)]).values()], [True, False, False])

    def test_a_rate_for_each_name_is_not_said_in_a_roundabout_way(self):
        """Letters counted in "dollars" and in "pounds" can stand for the two rates. That took four odd numbers, which were wrong together and called tested."""
        rng, rates = random.Random(3), {"dollars": D("0.87797"), "pounds": D("1.19709")}
        draw = lambda: (rng.choice((rng.randint(5, 100), rng.randint(100, 1000))), rng.choice(list(rates)))
        text = lambda n, name: f"How many euros are {n} {name}?"
        right = lambda n, name: str((n * rates[name]).quantize(D("0.01"), "ROUND_HALF_UP"))
        rows, news = [(text(*t), right(*t)) for t in [draw() for _ in range(20)]], [draw() for _ in range(24)]
        said = self.taught(rows, [text(*t) for t in news])
        tested = [(v["answer"], right(*t)) for t in news if (v := said[text(*t)])["verified"]]
        self.assertGreaterEqual(len(tested), 8)
        self.assertLessEqual(sum(a != b for a, b in tested), 1, tested)

    def test_the_third_limit_is_as_open_as_the_first(self):
        text = lambda n: f"What grade does a score of {n} get?"
        right = lambda n: ("fail", "pass", "merit", "distinction")[(n >= 28) + (n >= 57) + (n >= 83)]
        rng = random.Random(1)
        rows = [(text(n), right(n)) for n in (rng.choice([v for v in range(0, 101) if min(abs(v - c) for c in (28, 57, 83)) > 4]) for _ in range(40))]
        said = self.taught(rows, [text(n) for n in (10, 45, 95, 29, 56, 80, 81, 82)])
        self.assertEqual({q: v["answer"] for q, v in said.items() if v["verified"] and v["answer"] != right(int(q.split()[6]))}, {})
        self.assertFalse(any(v["verified"] for v in list(said.values())[-3:]))


class Lessons(hand.ByHand):
    def test_only_rules_that_stood_their_test_teach_anything(self):
        """What to try first was also learned from rules that explained the examples they were made from and failed on the others."""
        examples = self.shown(lambda a, b: a + b)
        for program, stands in ((("mul", ("var", "a"), ("var", "b")), False), (hand.SUM, True)):
            kid, _ = self.method(program, examples, status="candidate")
            self.state.db.execute("UPDATE evidence SET withheld=1 WHERE kind=? AND seq IN (SELECT seq FROM evidence WHERE kind=? ORDER BY seq DESC LIMIT 4)", (kid, kid))
            self.state.memo(f"taught:{kid}", [[["want:int"], ["add"], "calculate"]])
            self.turn("testing")
            self.assertEqual((self.state.count("lesson", "kind=?", (kid,)), self.state.memo(f"taught:{kid}")), (int(stands), []))


class Size(unittest.TestCase):
    def test_a_single_operation_is_told_from_a_method_that_was_put_together(self):
        self.assertEqual([steps_in(e) for e in (X, ("reverse", X), ("worked_out", X), ("add", X, ("const", 1)), ("map", ("fn", ("i",), ("add", ("var", "i"), ("const", 1))), X))], [0, 1, 1, 1, 2])


if __name__ == "__main__":
    unittest.main()
