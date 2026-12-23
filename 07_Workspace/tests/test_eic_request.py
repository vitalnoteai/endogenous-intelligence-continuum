"""A person's whole path through EIC: ask, be asked back, show, receive, report what happened, ask again.

The controller and its worker processes are the real ones. Nothing is stubbed.
Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_request.py.
"""
import os
import random
import tempfile
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from bridge import registry
from bridge.eic import pathway, understand as U
from bridge.eic.language import substitute
from bridge.eic.mind import Brief, Mind
from bridge.eic.values import unpack
from bridge.eic.workers import JOBS, Crew, apply
from bridge.server import app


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

    def test_a_wrong_answer_costs_the_rule_its_standing_and_puts_what_rested_on_it_in_doubt(self):
        rule = lambda a, b: min(a + b, 90)          # the ceiling never shows in the first examples
        view = self.mind.ask(dose(self.rng, rule, high=30)[0], self.shown(rule, 14, high=30), wait=40)
        self.assertEqual(view["status"], "delivered", view["question"])
        high = "Blend 80 parts of brine with 45 parts of syrup and give the reading."
        wrong = self.mind.ask(high, wait=20)
        self.assertEqual(wrong["answer"], "125")
        rule_used = self.mind.state.get("request", wrong["id"])["capability"]
        after = self.mind.report(wrong["id"], False, "90")
        self.assertEqual(after["status"], "refuted")
        self.assertNotIn(self.mind.state.get("capability", rule_used)["status"], ("qualified", "provisional"))
        self.assertFalse(self.mind.view(view["id"])["verified"] and self.mind.state.get("request", view["id"])["capability"] == rule_used)
        # More of reality shows the ceiling, and the replacement explains both.
        more = [dose(self.rng, rule, low=40, high=80) for _ in range(12)]
        self.mind.learn_examples(self.mind.state.get("request", wrong["id"])["kind"], more, "outcome")
        self.mind.awaken()
        end, seen = time.monotonic() + 40, None
        while time.monotonic() < end and seen != "90":
            seen = self.mind.ask("Blend 70 parts of brine with 66 parts of syrup and give the reading.", wait=10)["answer"]
        self.assertEqual(seen, "90")
        self.assertEqual(self.mind.ask("Blend 9 parts of brine with 11 parts of syrup and give the reading.", wait=20)["answer"], "20")

    def put(self, program, shown, status="qualified", **record):
        """Enter a method for these examples by hand, so that what follows depends on nothing but the evidence. The loop does not run."""
        state = self.mind.state
        kid = state.add("kind", title="brine and syrup", words=[], gap=[], spent=0.0)
        self.mind.learn_examples(kid, shown, "worked example", withheld=False)
        reading = U.Meaning.learn([q for q, _ in shown])
        form, goal = U.goals(reading, shown, [])[0]
        names = {n: ("var", v) for n, v in zip("ab", [n for n in goal.names if goal.kinds[n] == "int"])}
        body = substitute(program, names)
        cid = state.add("capability", kind=kid, status=status, program=body, form=U.freeze(form), reading=reading.state(), how=["compose"], bits=20, evidence=120, open=0, anew=0,
                        surprise=20, rivals=[], seen=Brief.mark(state, kid)[0], **{"passed": 6, "tested": 6, **record})
        return kid, cid

    def turn(self, *proposers):
        """Do what these functions of the controller propose now, one after another, in this process."""
        for name in proposers:
            for w in list(getattr(self.mind, name)()):
                w.finish(JOBS[w.task["do"]](w.task) if w.task else None)

    def test_a_rule_that_is_usually_right_keeps_serving_and_says_how_often_it_is_wrong(self):
        kid, cid = self.put(("add", ("var", "a"), ("var", "b")), self.shown(lambda a, b: a + b, 12, high=30))
        state = self.mind.state
        ask = lambda a, b: state.add("request", text=f"Blend {a} parts of brine with {b} parts of syrup and give the reading.", kind=kid, status="open", deadline=time.time() + 30, need={}, meaning={})
        early, late = ask(3, 4), ask(80, 45)
        self.turn("delivering")
        self.assertTrue(self.mind.view(early)["verified"])
        self.assertEqual(state.get("request", late)["answer"], "125")
        with patch.object(self.mind, "awaken"):
            self.mind.report(late, False, "90")
        held = state.get("capability", cid)
        self.assertEqual(held["status"], "fallible")
        self.assertAlmostEqual(self.mind.rate(held), 7 / 9)                         # six of seven, seen with caution
        self.assertEqual(state.get("request", early)["status"], "recheck")          # everything it had answered is in doubt
        self.assertIn(kid, self.mind.unsolved())                                    # and the search is open again
        third = ask(5, 6)
        self.turn("auditing", "delivering")
        self.assertEqual(state.get("request", third)["status"], "open")             # a better rule gets its chance first
        self.mind.met[third] -= 60
        self.turn("delivering")
        view = self.mind.view(third)
        self.assertEqual((view["status"], view["answer"], view["verified"]), ("delivered", "11", False))
        self.assertAlmostEqual(view["confidence"], 7 / 9, places=2)
        self.assertIn("6 of 7", view["note"])
        # A better rule takes over, and whatever the fallible one answered is worked out again.
        better = substitute(("lesser", ("add", ("var", "a"), ("var", "b")), ("const", 90)), {n: v for n, v in zip("ab", unpack(held["program"])[1:])})
        state.add("capability", kind=kid, status="candidate", program=better, form=held["form"], reading=held["reading"], how=["repair"], bits=30, evidence=130, passed=0, tested=0,
                  open=0, anew=0, seen=0)
        self.turn("testing")
        self.assertEqual(state.get("capability", cid)["status"], "replaced")
        self.assertEqual(state.get("request", third)["status"], "recheck")
        self.turn("rechecking")
        self.assertEqual([state.get("request", r)["status"] for r in (early, third)], ["delivered", "delivered"])
        self.assertEqual(self.mind.view(third)["answer"], "11")

    def test_a_rule_no_better_than_guessing_is_withdrawn(self):
        kid, cid = self.put(("add", ("var", "a"), ("var", "b")), self.shown(lambda a, b: a + b, 12, high=30), passed=2, tested=2)
        for a, b in ((40, 41), (42, 43), (44, 45), (46, 47), (48, 49), (50, 51), (52, 53), (54, 55), (56, 57), (58, 59)):
            self.mind.learn_examples(kid, [(f"Blend {a} parts of brine with {b} parts of syrup and give the reading.", str(a * b))], "worked example")
        self.turn("auditing")
        self.assertEqual(self.mind.state.get("capability", cid)["status"], "withdrawn")
        self.assertIsNone(self.mind.ability(kid))

    def test_a_rule_that_explains_most_cases_is_offered_as_a_guess(self):
        """Nothing explains the exceptions. The nearest rule is offered for what it is, and never called tested."""
        shown = self.shown(lambda a, b: a + b, 20)
        shown = [(q, str(int(a) + self.rng.randint(5, 400)) if i % 3 == 2 else a) for i, (q, a) in enumerate(shown)]
        text, right = dose(self.rng, lambda a, b: a + b)
        view = self.mind.ask(text, shown, wait=60)
        self.assertEqual(view["status"], "waiting", view["answer"])
        self.assertEqual(view["guess"], right)
        self.assertRegex(view["question"], r"got 14 of 20 known cases right")
        view = self.mind.settle_for(view["id"], wait=30)
        self.assertEqual((view["status"], view["answer"], view["verified"]), ("delivered", right, False))
        self.assertAlmostEqual(view["confidence"], 15 / 22, places=2)

    def test_later_examples_take_a_method_they_contradict_out_of_trust(self):
        """Nobody reports a wrong answer here. The new examples alone must be enough."""
        rule = lambda a, b: min(a + b, 90)
        view = self.mind.ask(dose(self.rng, rule, high=30)[0], self.shown(rule, 14, high=30), wait=40)
        first = self.mind.state.get("request", view["id"])["capability"]
        self.assertFalse(self.mind.behind(self.mind.state.get("capability", first)))
        view = self.mind.ask("Blend 70 parts of brine with 66 parts of syrup and give the reading.", self.shown(rule, 12, low=40, high=80), wait=40)
        self.assertEqual((view["status"], view["answer"]), ("delivered", "90"), view["question"])
        held = self.mind.state.get("capability", first)
        self.assertNotIn(held["status"], ("qualified", "provisional"))
        self.assertIn("newer examples", held["note"])

    def test_evidence_that_arrives_during_a_test_is_still_answered_for(self):
        """A verdict reached on yesterday's evidence may not put a method into service today."""
        rule = lambda a, b: a + b
        view = self.mind.ask(dose(self.rng, rule)[0], self.shown(rule), wait=40)
        self.assertEqual(view["status"], "delivered", view["question"])
        self.mind.stopping.set()
        self.mind.awaken()
        self.mind.thread.join(10)
        state, c = self.mind.state, self.mind.state.get("request", view["id"])["capability"]
        kid, before = state.get("capability", c)["kind"], Brief(state, state.get("kind", state.get("capability", c)["kind"]))
        state.set("capability", c, status="candidate")
        work = next(w for w in self.mind.testing() if w.subject == kid)
        self.mind.learn_examples(kid, [("Blend 50 parts of brine with 50 parts of syrup and give the reading.", "7")], "worked example")
        self.assertNotEqual(before.stamp, Brief.mark(state, kid))
        work.finish(apply(work.task))                                               # the verdict comes in after the evidence did
        held = state.get("capability", c)
        self.assertEqual(held["status"], "qualified")
        self.assertTrue(self.mind.behind(held))
        self.assertEqual(self.mind.ready(), [])                                     # so nothing is answered with it yet
        audit = next(w for w in self.mind.auditing() if w.subject == c)
        audit.finish(apply(audit.task))
        self.assertNotIn(state.get("capability", c)["status"], ("qualified", "provisional"))
        self.assertTrue(all(r["status"] != "delivered" for r in state.find("request", "kind=?", (kid,))))

    def test_a_corrected_example_counts_as_news(self):
        """Replacing an answer leaves as many examples as before, and must still be noticed."""
        state = self.mind.state
        kid = state.add("kind", title="t", words=[], gap=[], spent=0.0)
        self.mind.learn_examples(kid, [("q1", "1"), ("q2", "2"), ("q3", "3")], "worked example", withheld=False)
        before = Brief.mark(state, kid)
        self.mind.learn_examples(kid, [("q2", "5")], "outcome", withheld=False)
        after = Brief.mark(state, kid)
        self.assertEqual(before[1:], after[1:])
        self.assertNotEqual(before, after)
        self.assertEqual(dict(Brief(state, state.get("kind", kid)).train)["q2"], "5")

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

    def test_no_wait_ends_without_a_word_about_what_is_missing(self):
        state = self.mind.state
        kid = state.add("kind", title="t", words=[], gap=[], spent=0.0)
        self.mind.learn_examples(kid, [(f"What came of drum {i}?", str(self.rng.randint(0, 10 ** 6))) for i in range(1, 9)], "worked example", withheld=False)
        now = time.time()
        early, late = (state.add("request", text=f"What came of drum {n}?", kind=kid, status="open", deadline=now + left, need={}, meaning={}) for n, left in ((50, 30), (60, 2)))
        self.turn("reading")
        self.assertEqual([w.subject for w in self.mind.asking()], [late])
        self.turn("asking")
        self.assertTrue(self.mind.view(late)["question"])
        self.assertEqual(state.get("request", early)["status"], "open")

    def test_a_person_waiting_in_one_project_pauses_study_in_the_others(self):
        scholar = Mind(uuid4().hex[:12], crew=self.crew, idle=60)
        self.addCleanup(scholar.close)
        self.assertTrue([w for w in scholar.improving() if w.action == "practise"])
        self.mind.state.add("request", text="Is anyone there?", status="open", deadline=time.time() + 30, need={})
        self.mind.gates()
        self.assertEqual(list(scholar.improving()), [])
        self.assertIn("practise", scholar.gates())
        self.assertFalse(self.mind.yielding())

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

    def test_a_whole_exchange_over_http_survives_a_restart(self):
        rng, rule = random.Random(3), lambda a, b: abs(a - b) + 4
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"EIC_STATE_DIR": home, "EIC_WORKERS": "3", "EIC_STUDY_SECONDS": "0"}):
            pathway.close()
            client = TestClient(app, base_url="http://localhost")
            def send(**body):
                reply = client.post("/api/skills/eic.request", json={"project": "exchange", "wait_seconds": 30, **body})
                self.assertEqual(reply.status_code, 200, reply.text)
                return reply.json()["result"]["data"]
            try:
                text, right = dose(rng, rule)
                asked = send(request=text)
                self.assertEqual((asked["status"], asked["answer"]), ("waiting", None))
                self.assertTrue(asked["question"])
                shown = [{"request": q, "answer": a} for q, a in dict(dose(rng, rule) for _ in range(16)).items()]
                told = send(regarding=asked["id"], examples=shown)
                self.assertEqual((told["id"], told["status"], told["answer"], told["verified"]), (asked["id"], "delivered", right, True), told["question"])
                self.assertEqual(send(regarding=asked["id"], outcome={"correct": True})["status"], "confirmed")
                pathway.close()                                                     # the process ends and another takes over
                text, right = dose(rng, rule)
                self.assertEqual(send(request=text)["answer"], right)
                seen = client.post("/api/skills/eic.state", json={"project": "exchange"}).json()["result"]["data"]
                self.assertEqual(seen["capabilities"]["qualified"], 1)
                self.assertEqual(len(seen["functions"]), 17)
            finally:
                pathway.close()

    def test_a_person_can_settle_for_the_best_guess(self):
        """Too few examples to be sure of anything. Asked to answer anyway, it does, and says how unsure it is."""
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"EIC_STATE_DIR": home, "EIC_WORKERS": "3", "EIC_STUDY_SECONDS": "0"}):
            pathway.close()
            client = TestClient(app, base_url="http://localhost")
            send = lambda **body: client.post("/api/skills/eic.request", json={"project": "guess", "wait_seconds": 20, **body}).json()["result"]["data"]
            try:
                view = send(request="Does the lamp say yes for 7?", examples=[{"request": f"Does the lamp say yes for {n}?", "answer": a} for n, a in ((3, "yes"), (12, "no"), (5, "yes"), (20, "no"))])
                self.assertIsNone(view["answer"])
                self.assertTrue(view["question"])
                view = send(regarding=view["id"], settle=True)
                self.assertEqual(view["status"], "delivered")
                self.assertIn(view["answer"], ("yes", "no"))
                self.assertLess(view["confidence"], 0.9)
                self.assertFalse(view["verified"])
            finally:
                pathway.close()

    def test_the_entry_checks_what_it_is_given(self):
        for bad in ({}, {"request": "  "}, {"regarding": "nope"}, {"request": "Add 1 and 2", "regarding": "0" * 32}, {"request": "x", "outcome": {"correct": True}}):
            with self.subTest(bad=bad), self.assertRaises(Exception) as caught:
                registry.execute("eic.request", bad)
            self.assertNotIsInstance(caught.exception, (AttributeError, TypeError, KeyError))

    def test_both_entries_are_offered_everywhere(self):
        self.assertEqual([s["name"] for s in registry.catalog()][:2], ["eic.request", "eic.state"])


if __name__ == "__main__":
    unittest.main()
