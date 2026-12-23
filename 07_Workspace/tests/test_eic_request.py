"""A person's whole path through EIC: ask, be asked back, show, receive, report what happened, ask again.

The controller and its worker processes are the real ones. Nothing is stubbed.
Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_request.py.
"""
import os
import random
import tempfile
import time
import unittest
from uuid import uuid4

from bridge.eic.mind import Mind
from bridge.eic.workers import Crew
from bridge import registry


def dose(rng, rule, low=2, high=60):
    """A made-up instruction whose rule is known only to this test."""
    a, b = rng.randint(low, high), rng.randint(low, high)
    return f"Blend {a} parts of brine with {b} parts of syrup and give the reading.", str(rule(a, b))


class Asking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home, cls.before = tempfile.TemporaryDirectory(), os.environ.get("EIC_STATE_DIR")
        os.environ["EIC_STATE_DIR"] = cls.home.name
        cls.crew = Crew(3)

    @classmethod
    def tearDownClass(cls):
        cls.crew.close()
        os.environ.pop("EIC_STATE_DIR") if cls.before is None else os.environ.update(EIC_STATE_DIR=cls.before)
        cls.home.cleanup()

    def setUp(self):
        self.rng, self.project = random.Random(self.id()), uuid4().hex[:12]
        self.mind = self.open()

    def open(self):
        mind = Mind(self.project, crew=self.crew)
        self.addCleanup(mind.close)
        return mind

    def shown(self, rule, count=16, **limits):
        return list(dict(dose(self.rng, rule, **limits) for _ in range(count)).items())

    def test_learns_from_examples_and_returns_to_the_same_request(self):
        rule = lambda a, b: 3 * a + b
        text, right = dose(self.rng, rule)
        first = self.mind.ask(text, wait=20)
        self.assertEqual((first["status"], first["gap"]), ("waiting", ["knowledge"]))
        self.assertIsNone(first["answer"])
        then = self.mind.teach(first["id"], self.shown(rule), wait=40)
        self.assertEqual((then["id"], then["status"], then["answer"]), (first["id"], "delivered", right))
        self.assertTrue(then["verified"], then["note"])
        self.assertGreater(then["basis"]["examples withheld"], 0)
        self.assertTrue(then["basis"]["second interpreter agrees"])
        # Experience carries over: the next request of this kind needs no examples, even after a restart.
        self.mind.close()
        again = self.open()
        for text, right in self.shown(rule, 4):
            view = again.ask(text, wait=20)
            self.assertEqual((view["status"], view["answer"], view["question"]), ("delivered", right, None))

    def test_a_wrong_answer_withdraws_the_rule_and_everything_resting_on_it(self):
        rule = lambda a, b: min(a + b, 90)          # the ceiling never shows in the first examples
        view = self.mind.ask(dose(self.rng, rule, high=30)[0], self.shown(rule, 14, high=30), wait=40)
        self.assertEqual(view["status"], "delivered", view["question"])
        high = "Blend 80 parts of brine with 45 parts of syrup and give the reading."
        wrong = self.mind.ask(high, wait=20)
        self.assertEqual(wrong["answer"], "125")
        rule_used = self.mind.state.get("request", wrong["id"])["capability"]
        after = self.mind.report(wrong["id"], False, "90")
        self.assertEqual(after["status"], "refuted")
        self.assertEqual(self.mind.state.get("capability", rule_used)["status"], "withdrawn")
        # More of reality shows the ceiling, and the replacement explains both.
        more = [dose(self.rng, rule, low=40, high=80) for _ in range(12)]
        self.mind.learn_examples(self.mind.state.get("request", wrong["id"])["kind"], more, "outcome")
        self.mind.awaken()
        end, seen = time.monotonic() + 40, None
        while time.monotonic() < end and seen != "90":
            seen = self.mind.ask("Blend 70 parts of brine with 66 parts of syrup and give the reading.", wait=10)["answer"]
        self.assertEqual(seen, "90")
        self.assertEqual(self.mind.ask("Blend 9 parts of brine with 11 parts of syrup and give the reading.", wait=20)["answer"], "20")

    def test_names_the_fact_it_was_never_told(self):
        worth = {"ruma": 3, "teko": 8, "lifa": 5, "bono": 11, "sidi": 2}
        def case(names):
            some = self.rng.sample(names, self.rng.randint(1, 3))
            picks = [(self.rng.randint(1, 9), n) for n in some]
            return "Add up the tokens: " + ", ".join(f"{c} {n}" for c, n in picks) + ".", str(sum(c * worth[n] for c, n in picks))
        known = [n for n in worth if n != "sidi"]
        shown = list(dict(case(known) for _ in range(24)).items())
        view = self.mind.ask("Add up the tokens: 4 teko, 2 ruma.", shown, wait=40)
        self.assertEqual((view["status"], view["answer"]), ("delivered", "38"), view["question"])
        asked = self.mind.ask("Add up the tokens: 5 sidi, 1 ruma.", wait=20)
        self.assertEqual(asked["status"], "waiting")
        self.assertIn("sidi", asked["question"])
        # The method keeps its standing for everything it does know.
        self.assertEqual(self.mind.ask("Add up the tokens: 1 bono, 1 lifa.", wait=20)["answer"], "16")
        told = self.mind.teach(asked["id"], [(q, a) for q, a in (("Add up the tokens: 7 sidi, 2 teko.", "30"), ("Add up the tokens: 3 sidi.", "6"),
                                                                  ("Add up the tokens: 1 lifa, 4 sidi.", "13"), ("Add up the tokens: 2 sidi, 1 bono.", "15"))], wait=40)
        self.assertEqual((told["status"], told["answer"]), ("delivered", "13"), told["question"])

    def test_people_waiting_now_come_first(self):
        state = self.mind.state
        now = time.time()
        for text, deadline in (("abandoned long ago", now - 900), ("abandoned lately", now - 60), ("waiting a while", now + 30), ("waiting briefly", now + 5)):
            state.add("request", text=text, status="open", deadline=deadline)
        self.assertEqual([r["text"] for r in self.mind.queue()], ["waiting briefly", "waiting a while", "abandoned lately", "abandoned long ago"])

    def test_says_so_when_it_cannot_and_keeps_the_request(self):
        noise = [(f"What came of drum {i}?", str(self.rng.randint(0, 10 ** 6))) for i in self.rng.sample(range(1000), 12)]
        view = self.mind.ask("What came of drum 5000?", noise, wait=3)
        self.assertIsNone(view["answer"])
        self.assertIn(view["status"], ("open", "waiting"))
        end = time.monotonic() + 60
        while view["status"] != "waiting" and time.monotonic() < end:
            view = self.mind.follow(view["id"], 10)
        self.assertEqual(view["status"], "waiting")
        self.assertTrue(view["question"])


class Door(unittest.TestCase):
    """The same door for the page, HTTP clients and models: one registry entry."""

    def test_the_entry_checks_what_it_is_given(self):
        for bad in ({}, {"request": "  "}, {"regarding": "nope"}, {"request": "Add 1 and 2", "regarding": "0" * 32}, {"request": "x", "outcome": {"correct": True}}):
            with self.subTest(bad=bad), self.assertRaises(Exception) as caught:
                registry.execute("eic.request", bad)
            self.assertNotIsInstance(caught.exception, (AttributeError, TypeError, KeyError))

    def test_both_entries_are_offered_everywhere(self):
        self.assertEqual([s["name"] for s in registry.catalog()][:2], ["eic.request", "eic.state"])


if __name__ == "__main__":
    unittest.main()
