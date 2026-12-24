"""What belongs to one kind of request, and what must not leak from one kind, reading or person into another.

Most of these cases come from an independent review.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_kinds.py.
"""
import random
import unittest

from at_once import Office
from bridge.eic import cover, understand as U

ONE = "Blend {1} parts of brine with {2} parts of syrup and give the reading."
TANK = "Tank number {0}: blend {1} parts of brine with {2} parts of syrup and give the reading."


class ReadAfresh(Office):
    """The same requests, read in a new way because later ones say more."""

    def test_rules_kept_in_reserve_mean_the_same_after_a_new_reading(self):
        """The rule is a + b throughout. The first number is a tank number once requests carry one, and what stood in reserve must not add it."""
        for seed in range(1, 6):
            self.start(f"tank-{seed}")
            rng = random.Random(seed)
            three = lambda: (rng.randint(1, 9), rng.randint(2, 40), rng.randint(2, 40))
            say = lambda form, t: (form.format(*t), str(t[1] + t[2]))
            q, a = say(ONE, (0, 31, 6))
            self.assertEqual(self.ask(q, [say(ONE, three()) for _ in range(14)])["answer"], a)
            q, a = say(TANK, (3, 35, 7))
            self.assertEqual(self.ask(q, [say(TANK, three()) for _ in range(8)])["answer"], a)
            for i in range(10):
                q, a = say(TANK if i % 2 else ONE, three())
                view = self.ask(q)
                self.assertEqual(view["answer"], a, (seed, q, view["confidence"], view["note"]))


CAPITALS = "France Paris Spain Madrid Italy Rome Norway Oslo Poland Warsaw Greece Athens Portugal Lisbon Austria Vienna Hungary Budapest Ireland Dublin".split()


class Belonging(Office):
    """Which kind a request belongs to."""

    def setUp(self):
        super().setUp()
        self.rng = random.Random(3)

    def sums(self, say="What is {}?"):
        text = str(self.rng.randint(2, 40))
        for _ in range(self.rng.randint(1, 3)):
            text += self.rng.choice([" + ", " - ", " * "]) + str(self.rng.randint(2, 40))
        return say.format(text), str(eval(text))

    def right(self, make, count=5):
        for _ in range(count):
            q, a = make()
            view = self.ask(q)
            self.assertEqual((view["answer"], view["verified"]), (a, True), (q, view["basis"], view["note"], view["question"]))

    def kinds(self, *views):
        return len({self.state.get("request", v["id"])["kind"] for v in views})

    def test_what_is_alone_makes_no_kind(self):
        """'What is the capital of Denmark?' can be read like 'What is 5 + 3?', as 'What is' with something after it."""
        q, a = self.sums()
        first = self.ask(q, [self.sums() for _ in range(20)])
        self.assertEqual((first["answer"], first["verified"]), (a, True))
        alone = self.ask("What is the capital of Denmark?")
        self.assertEqual((alone["answer"], self.kinds(first, alone)), (None, 2))
        taught = self.ask("What is the capital of Finland?", [(f"What is the capital of {c}?", t) for c, t in zip(CAPITALS[::2], CAPITALS[1::2])], seconds=6)
        self.assertEqual((taught["answer"], self.kinds(first, taught)), (None, 2))
        self.right(self.sums)
        self.assertEqual(self.method(first)["status"], "qualified")

    def test_new_words_are_no_news_where_every_request_brings_one(self):
        words = "garden window basket pepper silver marble candle forest bridge anchor button castle".split()
        first = self.ask("What is the violin?", [(f"What is the {w}?", w[-1]) for w in words])
        self.assertEqual(first["answer"], "n")
        later = self.ask("What is the thunder?")
        self.assertEqual((later["answer"], self.kinds(first, later)), ("r", 1))

    def test_a_group_that_contradicts_a_proven_method_becomes_a_kind_of_its_own(self):
        """Both kinds begin with 'Work out', so the second is filed under the first. None of its examples agrees with the method, and all say 'plural'."""
        make = lambda: self.sums("Work out {}.")
        q, a = make()
        first = self.ask(q, [make() for _ in range(20)])
        self.assertEqual((first["answer"], first["verified"]), (a, True))
        plural = self.ask("Work out the plural of lamp.", [(f"Work out the plural of {w}.", w + "s") for w in "dog cat tree car book house river stone cloud table chair bird".split()])
        self.assertEqual((plural["answer"], self.kinds(first, plural)), ("lamps", 2), plural["question"])
        self.right(make)
        self.assertEqual(self.method(first)["status"], "qualified")
        self.assertEqual(self.ask("Work out the plural of boat.")["answer"], "boats")

    def test_what_others_teach_later_answers_a_request_that_waited(self):
        """The first request looked like nothing known. Then somebody else shows how such requests are answered."""
        first, other = self.ask("What is the plural of lamp?"), self.ask("What is the colour of the sea?")
        self.assertEqual((first["answer"], other["answer"]), (None, None))
        later = self.ask("What is the plural of boat?", [(f"What is the plural of {w}?", w + "s") for w in "dog cat tree car book house river stone cloud table chair bird".split()])
        self.assertEqual(later["answer"], "boats")
        self.rounds(most=8)
        view = self.mind.view(first["id"])
        self.assertEqual((view["answer"], view["status"], self.kinds(first, later)), ("lamps", "delivered", 1))
        self.assertEqual((self.mind.view(other["id"])["answer"], self.kinds(other, later)), (None, 2))

    def test_real_exceptions_stay_where_they_are(self):
        """Later examples of the same kind that contradict the method say something about the method."""
        say = "Blend {} parts of brine with {} parts of syrup and give the reading.".format
        low = [(say(a, b), str(a + b)) for a, b in ((self.rng.randint(2, 40), self.rng.randint(2, 40)) for _ in range(16))]
        first = self.ask(say(5, 6), low)
        self.assertEqual(first["answer"], "11")
        capped = self.ask(say(70, 45), [(say(a, b), "90") for a, b in ((60, 41), (77, 35), (52, 49), (88, 71), (95, 12), (64, 58))])
        self.assertEqual(self.kinds(first, capped), 1)
        self.assertEqual(capped["answer"], "90")


class Odd(Office):
    """What one person sends must not get in the way of the others."""

    def test_brackets_without_end_are_text_like_any_other(self):
        say = "Blend {} parts of brine with {} parts of syrup and give the reading.".format
        rows = [(say(a, b), str(a + b)) for a, b in ((random.Random(k).randint(2, 60), random.Random(k + 99).randint(2, 60)) for k in range(16))]
        first = self.ask(say(3, 4), rows)
        self.assertEqual(first["answer"], "7")
        for opening, closing in (("[", "]"), ("(", ")"), ('{"a": ', "}"), ("[1, ", "]")):
            odd = self.ask(say(opening * 4000 + "1" + closing * 4000, 7))
            self.assertIsNone(odd["answer"])
            self.assertEqual(self.ask(say(8, 9))["answer"], "17")
        self.assertEqual(self.mind.faults, {})
        nested = "[" * 40 + "1" + "]" * 40
        self.assertEqual(U.R.literal(nested)[2], 81)
        with self.assertRaises(U.R.Mismatch):
            U.R.literal("[" * 400 + "1" + "]" * 400)


class NewWords(Office):
    """A third word where the examples had only two."""

    def test_it_is_asked_about_instead_of_guessed_at(self):
        for say, worth in (("How many seconds are {} {}?", {"minutes": 60, "hours": 3600, "days": 86400}), ("Weight of {} bags of {} in kilos?", {"sand": 25, "gravel": 40, "cement": 50}),
                           ("Points for {} {} medals?", {"gold": 3, "bronze": 1, "silver": 2})):
            self.start(f"words-{len(say)}")
            rng, (*known, new) = random.Random(1), worth
            rows = list(dict.fromkeys((say.format(n, w), str(n * worth[w])) for n, w in ((rng.randint(2, 30), rng.choice(known)) for _ in range(24))))[:17]
            first = self.ask(*rows[0][:1], rows[1:])
            self.rounds(lambda: self.mind.view(first["id"])["status"] == "delivered", 600, 60)          # a shorter rule may have come up meanwhile, and a busy machine takes longer over it
            first = self.mind.view(first["id"])
            self.assertEqual((first["answer"], first["verified"]), (rows[0][1], True), first["note"])
            third = self.ask(say.format(7, new))
            self.assertEqual((third["answer"], third["status"]), (None, "waiting"), third["basis"])
            self.assertIn(new, third["question"])

    def test_words_that_shared_the_way_for_all_others_speak_for_it(self):
        word, number, fixed = ("var", "w"), ("var", "n"), lambda v: ("const", v)
        two = ("choose", ("same", word, fixed("minutes")), ("mul", number, fixed(60)), ("mul", number, fixed(3600)))
        known = [{"w": w, "n": n} for n in range(2, 8) for w in ("minutes", "hours")]
        for extra, support in (((), 0), (("shifts",), 1), (("shifts", "weeks"), 2)):
            self.assertEqual(cover.support(two, {"w": "days", "n": 5}, known + [{"w": w, "n": 1} for w in extra]), support)
        self.assertGreaterEqual(cover.support(two, {"w": "hours", "n": 99}, known), cover.ENOUGH)
        nought = ("choose", ("same", number, fixed(0)), fixed("none"), ("written", number))
        self.assertGreaterEqual(cover.support(nought, {"n": 77}, [{"n": n} for n in (0, 0, 3, 5, 9, 12)]), cover.ENOUGH)      # an open row of numbers


if __name__ == "__main__":
    unittest.main()
