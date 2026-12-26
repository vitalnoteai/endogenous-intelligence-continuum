"""A person's whole path through EIC: ask, be asked back, show, receive, report what happened, ask again.

The controller and its worker processes are the real ones. Nothing is stubbed.
Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_request.py.
"""
import json
import os
import random
import tempfile
import threading
import time
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from bridge import registry
from bridge.eic import mechanisms, pathway, understand as U
from bridge.eic.language import substitute
from bridge.eic import mind as M
from bridge.eic.mind import Brief, Mind
from bridge.eic.state import State
from bridge.eic.values import unpack
from bridge.eic.workers import JOBS, Crew, apply
from bridge.server import app


def dose(rng, rule, low=2, high=60):
    """A made-up instruction whose rule is known only to this test."""
    a, b = rng.randint(low, high), rng.randint(low, high)
    return f"Blend {a} parts of brine with {b} parts of syrup and give the reading.", str(rule(a, b))


class Session(unittest.TestCase):
    """A controller with real workers and an empty state."""

    @classmethod
    def setUpClass(cls):
        cls.home = tempfile.TemporaryDirectory()
        cls.held = patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": cls.home.name, "EIC_SEED": "none"})     # what experience adds is measured elsewhere
        cls.held.start()
        cls.crew = Crew(3)

    @classmethod
    def tearDownClass(cls):
        cls.crew.close()
        cls.held.stop()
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


class Upkeep(Session):
    """What finished work took from the machine goes back to it."""

    def test_the_room_is_turned_over_now_and_then_and_not_at_every_pass(self):
        with patch.object(M, "turn_over") as turned:
            self.mind.start()
            end = time.monotonic() + 10
            while not turned.call_count and time.monotonic() < end:
                time.sleep(0.05)
            time.sleep(1.5)                                     # several more passes of the loop
            self.assertEqual(turned.call_count, 1)              # at the first pass, and not again before its time has come
            with patch.object(M, "TURNOVER", 0.2):
                end = time.monotonic() + 10
                while turned.call_count < 3 and time.monotonic() < end:
                    time.sleep(0.05)
            self.assertGreaterEqual(turned.call_count, 3)       # and again whenever it has

    def test_what_was_given_up_goes_back_to_the_machine(self):
        def held():
            with open("/proc/self/status") as status:
                return next(int(line.split()[1]) for line in status if line.startswith("RssAnon")) // 1024
        if not os.path.exists("/proc/self/status") or not hasattr(M.ctypes.CDLL(None), "malloc_trim"):
            self.skipTest("this machine's library keeps nothing back in this way")
        pieces = [bytes(40_000) for _ in range(4000)]           # 160 MB in pieces small enough for the library to keep them in its own store
        last = pieces.pop()                                     # one stays in use at the far end, so nothing goes back by itself
        del pieces
        before = held()
        self.assertTrue(M.turn_over())
        self.assertLess(held(), before - 100, last[:0])         # in megabytes


class Faults(Session):
    """A part that fails on one thing must cost that thing its turn, and nothing else."""

    def setUp(self):
        super().setUp()
        self.rule = lambda a, b: a * b + a
        text, right = dose(self.rng, self.rule)
        self.assertEqual(self.mind.ask(text, self.shown(self.rule), wait=40)["answer"], right)

    def serves(self):
        text, right = dose(self.rng, self.rule)
        began, view = time.monotonic(), self.mind.ask(text, wait=20)
        self.assertEqual((view["status"], view["answer"]), ("delivered", right))
        self.assertLess(time.monotonic() - began, 8)

    def test_a_request_that_breaks_the_reader_is_set_aside_and_can_be_tried_again(self):
        real = U.Meaning.facts

        def facts(meaning, text):
            if "Decant" in text:
                raise RuntimeError("the reader broke")
            return real(meaning, text)

        with patch.object(U.Meaning, "facts", facts):
            bad = self.mind.ask("Decant 3 casks at 4 bar.", wait=10)
            self.assertEqual((bad["status"], bad["gap"]), ("waiting", ["fault"]))
            self.assertIn("the reader broke", bad["question"])
            for _ in range(3):
                self.serves()
        again = self.mind.follow(bad["id"], 10, within=10)
        self.assertEqual((again["id"], again["gap"]), (bad["id"], ["knowledge"]))      # read this time, and the question is now about the request

    def test_a_result_that_cannot_be_used_does_not_hold_up_the_next(self):
        real, broken = Mind.deliver, []

        def deliver(mind, request, *rest):
            if not broken or request["id"] in broken:
                broken.append(request["id"])
                raise ValueError("nothing came of it")
            return real(mind, request, *rest)

        with patch.object(Mind, "deliver", deliver):
            text, _ = dose(self.rng, self.rule)
            bad = self.mind.ask(text, wait=10)
            self.assertEqual((bad["status"], bad["gap"], broken), ("waiting", ["fault"], [bad["id"]]))
            self.serves()

    def test_a_function_that_always_fails_leaves_the_others_working(self):
        for name in ("rechecking", "measure", "gates"):
            def always(mind, *_):
                raise KeyError(name)
            always.__name__ = name
            with self.subTest(name), patch.object(Mind, name, always):
                self.mind.measured = (0.0, self.mind.measured[1])       # due for a fresh measurement, however fast the answers come
                for _ in range(2):
                    self.serves()
        faults = self.mind.state.find("event", "action='fault'")
        tried = Counter(e["subject"] for e in faults)
        self.assertEqual(set(tried), {"rechecking", "snapshot", "gates"}, [e["observed"] for e in faults if e["subject"] not in ("rechecking", "snapshot", "gates")])
        self.assertLess(max(tried.values()), 4)             # it waits longer each time instead of failing on every pass


class Asking(Session):
    def test_a_rule_that_differs_from_request_to_request_is_learned_inside_each(self):
        """No single rule fits all of these. Each request shows a few cases of its own, so learning is a step of the answer."""
        def machine():
            a, b, kind = self.rng.randint(2, 9), self.rng.randint(1, 20), self.rng.randrange(3)
            rule = (lambda x: a * x + b, lambda x: x * x + b, lambda x: 7 * b - a * x)[kind]
            *cases, x = self.rng.sample(range(2, 40), 6)
            return f"This gauge turns {', '.join(f'{c} into {rule(c)}' for c in cases)}. What will it make of {x}?", str(rule(x))

        (text, right), examples = machine(), [machine() for _ in range(14)]
        first = self.mind.ask(text, examples, wait=40)
        self.assertEqual((first["status"], first["answer"]), ("delivered", right), first["question"])
        self.assertFalse(first["verified"])                 # each rule rests on five cases only, and the answer says so
        later = [machine() for _ in range(6)]
        self.assertEqual([self.mind.ask(text, wait=20)["answer"] for text, _ in later], [right for _, right in later])
        riddle = self.mind.ask("This gauge turns 2 into 90817, 5 into 14, 9 into 70221, 11 into 3 and 12 into 4666. What will it make of 20?".replace(" and 12", ", 12"), wait=8)
        self.assertEqual((riddle["status"], riddle["gap"]), ("waiting", ["knowledge"]))
        self.assertIn("I find no rule in the cases it shows. If you can, ask again with more cases in the request.", riddle["question"])

    def test_requests_without_any_words_are_known_by_their_layout(self):
        def series():
            a, b = self.rng.randint(1, 30), self.rng.randint(2, 9)
            return ", ".join(str(a + b * i) for i in range(5)) + ", ?", str(a + 5 * b)

        (text, right), examples = series(), [series() for _ in range(12)]
        first = self.mind.ask(text, examples, wait=40)
        self.assertEqual((first["status"], first["answer"]), ("delivered", right), first["question"])
        later = [series() for _ in range(4)]
        for text, right in later:
            view = self.mind.ask(text, wait=20)
            self.assertEqual((view["answer"], view["meaning"]["recognised"]), (right, "same layout"))
        other = self.mind.ask("12 / 4 * 7 = ?", wait=1)
        self.assertEqual(other["meaning"]["recognised"], "new kind of request")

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

    def test_the_state_says_what_is_meant_needed_true_to_change_and_how_success_is_judged(self):
        rule = lambda a, b: a + 2 * b
        asked = self.mind.ask("Blend 7 parts of brine with 20 parts of syrup and give the reading.", wait=20)
        self.assertEqual(asked["change"]["type"], "knowledge")
        self.assertIsNone(asked["meaning"]["facts"] or None)                        # nothing to compare it with yet, so nothing is claimed
        done = self.mind.teach(asked["id"], self.shown(rule), wait=40)
        kept = State(self.project).get("request", asked["id"])                      # as another process would find it
        for view in (done, kept):
            self.assertEqual([f["value"] for f in view["meaning"]["facts"] if f["type"] == "whole number"], ["7", "20"])
            self.assertEqual(view["need"]["result"], "whole number")
            self.assertEqual(view["truth"]["examples known"], 16)
            self.assertEqual(view["truth"]["facts"], view["meaning"]["facts"])
            self.assertIn("ready to be judged", view["change"]["missing"])
            self.assertRegex(view["success"]["judged by"][0], r"agreement with \d+ worked examples kept out of the search")

    def test_each_kind_of_gap_is_called_what_it_is(self):
        """Knowledge, representation, reasoning and capability lead to different questions."""
        state, pairs = self.mind.state, [(self.rng.randint(1, 60), self.rng.randint(1, 60)) for _ in range(12)]
        text = lambda a, b: f"Blend {a} parts of brine with {b} parts of syrup and give the reading."
        def gap(shown, asked=text(3, 4), **found):
            kid = state.add("kind", title="t", words=[], gap=[], spent=20.0)
            self.mind.learn_examples(kid, shown, "worked example", withheld=False)
            rid = state.add("request", text=asked, kind=kid, status="open")
            self.turn("reading")
            state.memo(f"findings:{kid}", found)
            return self.mind.diagnose(state.get("request", rid), state.get("kind", kid), self.mind.brief(kid))["type"]
        self.assertEqual(gap([]), "knowledge")
        self.assertEqual(gap([(text(a, b), str(self.rng.randint(0, 10 ** 6))) for a, b in pairs], goals=40), "capability")
        self.assertEqual(gap([(text(a, b), str(a + b)) for a, b in pairs], partial=0.7), "reasoning")
        self.assertEqual(gap([(text(a, b), str(a + b)) for a, b in pairs], asked="What comes of brine and syrup, blended?"), "representation")
        self.assertEqual(gap([(text(a, b), str(a + b)) for a, b in pairs], fault="KeyError: 'x'"), "fault")
        # The answer depends on a doubled space, which this reader takes for uneven typing.
        self.assertEqual(gap([(text(a, b).replace(" with", space + "with"), str(a + b + more)) for a, b in pairs[:6] for space, more in ((" ", 0), ("  ", 5))]), "representation")

    def put(self, program, shown, status="qualified", **record):
        """Enter a method for these examples by hand, so that what follows depends on nothing but the evidence. The loop does not run."""
        state = self.mind.state
        kid = state.add("kind", title="brine and syrup", words=[], gap=[], spent=0.0)
        self.mind.learn_examples(kid, shown, "worked example", withheld=False)
        reading = U.Meaning.learn([q for q, _ in shown])
        form, goal = U.goals(reading, shown, [])[0]
        names = {n: ("var", v) for n, v in zip("ab", [n for n in goal.names if goal.kinds[n] == "int"])}
        body = substitute(program, names)
        cid = state.add("capability", kind=kid, status=status, program=body, form=U.freeze(form), reading=reading.state(), how=["compose"], bits=20, evidence=120, anew=0,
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
        early, late = ask(13, 14), ask(80, 45)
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
        third = ask(15, 16)
        self.turn("auditing", "delivering")
        self.assertEqual(state.get("request", third)["status"], "open")             # a better rule gets its chance first
        self.mind.met[third] -= 60
        self.turn("delivering")
        view = self.mind.view(third)
        self.assertEqual((view["status"], view["answer"], view["verified"]), ("delivered", "31", False))
        self.assertAlmostEqual(view["confidence"], 7 / 9, places=2)
        self.assertIn("6 of the 7 cases right", view["note"])
        # A better rule takes over, and whatever the fallible one answered is worked out again.
        better = substitute(("lesser", ("add", ("var", "a"), ("var", "b")), ("const", 90)), {n: v for n, v in zip("ab", unpack(held["program"])[1:])})
        state.add("capability", kind=kid, status="candidate", program=better, form=held["form"], reading=held["reading"], how=["repair"], bits=30, evidence=130, passed=0, tested=0,
                  anew=0, seen=0)
        self.turn("testing")
        self.assertEqual(state.get("capability", cid)["status"], "withdrawn")           # known to be wrong, so nothing it said may count as tested
        self.assertEqual(state.get("request", third)["status"], "recheck")
        self.turn("rechecking")
        self.assertEqual([state.get("request", r)["status"] for r in (early, third)], ["delivered", "delivered"])
        self.assertEqual(self.mind.view(third)["answer"], "31")

    def test_a_rule_that_explains_most_cases_is_offered_as_a_guess(self):
        """Nothing explains the exceptions. The nearest rule is offered for what it is, and never called tested."""
        shown = self.shown(lambda a, b: a + b, 20)
        shown = [(q, str(int(a) + self.rng.randint(5, 400)) if i % 3 == 2 else a) for i, (q, a) in enumerate(shown)]
        text, right = dose(self.rng, lambda a, b: a + b)
        view = self.mind.ask(text, shown, wait=60)
        self.assertEqual(view["status"], "waiting", view["answer"])
        self.assertEqual(view["guess"], right)
        c = self.mind.ability(self.mind.state.get("request", view["id"])["kind"])
        self.assertRegex(view["question"], fr"got {c['passed']} of the {c['tested']} cases right that it was tested on")
        self.assertLess(c["tested"], 20)                                            # those the search was given prove nothing
        view = self.mind.settle_for(view["id"], wait=30)
        self.assertEqual((view["status"], view["answer"], view["verified"]), ("delivered", right, False))
        self.assertAlmostEqual(view["confidence"], (c["passed"] + 1) / (c["tested"] + 2), places=2)

    def test_a_request_laid_out_like_no_example_is_read_afresh_and_nothing_in_it_is_ignored(self):
        def tally(count):
            loads = [self.rng.randint(2, 30) for _ in range(count)]
            return "Stack these crates and give the load: " + ", ".join(map(str, loads)), str(sum(loads))
        text, right = tally(2)
        self.assertEqual(self.mind.ask(text, list({tally(2) for _ in range(14)}), wait=40)["answer"], right)
        text, right = tally(3)                              # every example held two crates, this holds three
        view = self.mind.ask(text, wait=20)
        self.assertEqual((view["status"], view["answer"], view["verified"]), ("delivered", right, False))
        self.assertIn("3 items", view["note"])

    def test_a_method_claims_no_more_than_it_was_tested_on(self):
        rule = lambda a, b: 3 * a + b
        self.assertTrue(self.mind.ask(dose(self.rng, rule)[0], self.shown(rule), wait=40)["verified"])
        more = self.mind.ask("Blend 4 parts of brine with 6 parts of syrup and 5 parts of brine, give the reading.", wait=30)
        self.assertEqual((more["status"], more["answer"], more["guess"]), ("waiting", None, "18"))
        self.assertIn("5 parts of brine", more["question"])         # it says what it cannot place, rather than leaving it out in silence
        settled = self.mind.settle_for(more["id"], wait=30)
        self.assertEqual((settled["answer"], settled["verified"]), ("18", False))
        self.assertLess(settled["confidence"], 0.6)
        self.assertIn("5 parts of brine", settled["note"])
        vague = self.mind.ask("Blend some parts of brine with 3 parts of syrup and give the reading.", wait=30)
        self.assertEqual((vague["status"], vague["gap"]), ("waiting", ["knowledge"]))
        self.assertIn("'some'", vague["question"])
        text, right = dose(self.rng, rule)
        plain, until = self.mind.ask(text, wait=30), time.monotonic() + 30
        while "worked out again" in (plain["note"] or "") and time.monotonic() < until:          # a shorter rule was found just then, and takes the place of the first one
            time.sleep(0.2)
            plain = self.mind.view(plain["id"])
        self.assertEqual((plain["answer"], plain["verified"], plain["note"]), (right, True, None))
        self.mind.state.set("capability", self.mind.state.find("capability", "status='qualified'")[0]["id"], right=500)
        text, right = dose(self.rng, rule)                          # five hundred right answers to ordinary requests
        self.assertGreater(self.mind.ask(text, wait=30)["confidence"], 0.98)
        again = self.mind.ask("Blend 7 parts of brine with 2 parts of syrup and 9 parts of brine, give the reading.", wait=30)
        self.assertEqual((again["status"], again["guess"]), ("waiting", "23"))      # say nothing about one it cannot place

    def test_no_search_is_spent_on_a_request_that_fits_no_structure(self):
        state, (kid, _) = self.mind.state, self.put(("add", ("var", "a"), ("var", "b")), self.shown(lambda a, b: a + b))
        rid = state.add("request", text="Blend 4 parts of brine and give the reading.", kind=kid, status="open", need={}, deadline=time.time() + 60)
        self.assertTrue(list(self.mind.reading()))
        self.turn("reading")
        self.assertEqual([*self.mind.reading(), *self.mind.investigating()], [])
        self.turn("asking")
        self.assertEqual((state.get("request", rid)["status"], self.mind.view(rid)["gap"]), ("waiting", ["representation"]))

    def test_a_layout_met_later_gets_a_search_of_its_own(self):
        """What was spent on the kind before says nothing about a search with a new structure."""
        state, (kid, _) = self.mind.state, self.put(("add", ("var", "a"), ("var", "b")), self.shown(lambda a, b: a + b))
        self.turn("reading")
        state.set("kind", kid, spent=99.0)
        state.add("request", text="Blend 4 parts of brine with 6 parts of syrup and 5 parts of brine, give the reading.", kind=kid, status="open", need={}, deadline=time.time() + 60)
        self.mind.briefs.clear()
        self.turn("reading")
        self.assertEqual(state.get("kind", kid)["spent"], 0)
        self.assertEqual({w.action for w in self.mind.investigating()}, {"attempt", "explore"})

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
        self.mind.state.db.execute("UPDATE request SET status='delivered'")
        self.mind.gates()
        self.assertTrue(list(scholar.improving()))          # and it goes on as soon as nobody waits

    def test_a_person_can_stop_a_request_and_take_it_up_again(self):
        """Stopping ends the work on it. What it taught is kept, and later examples bring it back to life."""
        state, unknown = self.mind.state, lambda a, b: self.rng.randint(0, 10 ** 6)
        view = self.mind.ask(dose(self.rng, unknown)[0], self.shown(unknown), wait=2)
        self.assertIn(view["status"], ("open", "waiting"))
        self.assertEqual((self.mind.stop(view["id"])["status"], self.mind.stop(view["id"])["question"]), ("stopped", None))
        for _ in range(100):                                    # work already under way may finish, and must not bring the request back
            if not self.mind.running:
                break
            time.sleep(0.2)
        self.assertEqual((self.mind.unsolved(), dict(self.mind.running)), ([], {}))
        self.assertEqual(state.get("request", view["id"])["status"], "stopped")
        self.assertEqual(len(state.examples(state.get("request", view["id"])["kind"])), 16)
        again = self.mind.follow(view["id"], 1, within=5)
        self.assertIn(again["status"], ("open", "waiting"))
        state.set("request", view["id"], status="open", deadline=time.time() - 3600)           # nobody was there when its time was over, and now the person gives it another ten minutes
        self.mind.follow(view["id"], 0.1, within=600)
        self.assertAlmostEqual(state.get("request", view["id"])["deadline"], time.time() + 600, delta=30)
        self.mind.follow(view["id"], 0.1, within=1800)                                          # or asks for more while there still is some
        self.assertAlmostEqual(state.get("request", view["id"])["deadline"], time.time() + 1800, delta=30)
        load = lambda a, b: (f"Stack crates of {a} and {b} kilos. What is the load?", str(a + b))
        done = self.mind.ask(load(31, 8)[0], [load(self.rng.randint(2, 60), self.rng.randint(2, 60)) for _ in range(12)], wait=40)
        self.assertEqual(done["answer"], "39")
        self.assertRaises(ValueError, self.mind.stop, done["id"])       # answered, so there is nothing to stop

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


class Skills(Session):
    """The project's other skills, reached through the same request."""
    CSV = "month,sales\nJan,3\nFeb,5\nMar,4\n"

    def used(self):
        return [e["observed"]["success"] for e in self.mind.state.find("event", "action='use skill'")]

    def test_data_that_fits_a_skill_gets_that_skills_own_result(self):
        for text, data in (("Compare these two versions.", {"before": "Give 5 mg.\nRepeat once.", "after": "Give 10 mg.\nRepeat once."}), ("Profile this CSV.", {"csv_text": self.CSV}),
                           ('Draw it as a bar chart: {"title": "Sales", "csv_text": "month,sales\\nJan,3\\nFeb,5\\n"}', None)):
            view = self.mind.ask(text, wait=30, data=data)
            with self.subTest(text=text):
                self.assertEqual(view["status"], "delivered", view["question"])
                own = registry.execute(view["basis"]["skill"], data or {"title": "Sales", "csv_text": "month,sales\nJan,3\nFeb,5\n"})["result"]
                self.assertEqual((view["answer"], view["basis"]["data"]), (own["summary"], own["data"]))
                self.assertFalse(view["verified"])

    def test_plain_words_bring_up_the_skill_and_the_data_it_needs(self):
        view = self.mind.ask("Make a bar chart of our monthly sales", wait=20)
        self.assertEqual((view["status"], view["wanted"]["skill"]), ("waiting", "artifact.chart"))
        self.assertIn("title, csv_text", view["question"])
        view = self.mind.supply(view["id"], {"title": "Sales"}, wait=20)
        self.assertEqual(view["status"], "waiting")
        self.assertIn("its data: csv_text.", view["question"])
        view = self.mind.supply(view["id"], {"title": "Sales", "csv_text": self.CSV}, wait=20)
        self.assertEqual((view["status"], view["basis"]["skill"]), ("delivered", "artifact.chart"))

    def test_a_skill_that_fails_is_tried_once_and_its_reason_is_passed_on(self):
        view = self.mind.ask("Make a bar chart of our monthly sales", data={"title": "Sales", "csv_text": "month\nJan\n"}, wait=20)
        self.assertEqual(view["status"], "waiting")
        self.assertIn("needs two populated columns", view["question"])
        self.assertEqual(self.used(), [False])

    def test_a_refuted_skill_answer_is_not_given_again(self):
        view = self.mind.ask("Profile this CSV.", data={"csv_text": self.CSV}, wait=20)
        first = view["basis"]["skill"]
        self.mind.report(view["id"], False)
        view = self.mind.follow(view["id"], 20)
        self.assertTrue(view["status"] == "waiting" or view["basis"]["skill"] != first, view)
        self.assertEqual(self.mind.state.memo(f"skill:{first}")["wrong"], 1)

    def test_every_skill_is_the_first_choice_for_its_own_description(self):
        for name, skill in mechanisms.catalog().items():
            if not any(f.is_required() for f in skill.inputs.model_fields.values()):
                with self.subTest(skill=name):
                    self.assertEqual(mechanisms.offers(f"{skill.title}. {skill.description}", {"data": {}, "public": True}, self.mind.state)[0][0], name)


class Door(unittest.TestCase):
    """The same door for the page, HTTP clients and models: one registry entry."""

    def test_a_whole_exchange_over_http_survives_a_restart(self):
        rng, rule = random.Random(3), lambda a, b: abs(a - b) + 4
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_WORKERS": "3", "EIC_STUDY_SECONDS": "0"}):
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
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_WORKERS": "3", "EIC_STUDY_SECONDS": "0"}):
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

    def test_many_who_wait_do_not_hold_up_an_answer_that_is_ready(self):
        """Every call has a thread of its own while it waits. With 45 people waiting, a ready answer took 15 seconds."""
        there, open_, lock = threading.Event(), [], threading.Lock()

        def answer(name, body, allow_public=False):
            if body["request"] == "wait":
                with lock:
                    open_.append(1)
                there.wait(30)
            return {"result": {"data": body["request"]}}

        with patch("bridge.server.execute", answer), TestClient(app, base_url="http://localhost") as client, ThreadPoolExecutor(61) as pool:
            send = lambda text: client.post("/api/skills/eic.request", json={"request": text}).json()["result"]["data"]
            waiting, end = [pool.submit(send, "wait") for _ in range(60)], time.monotonic() + 20
            try:
                while len(open_) < 60 and time.monotonic() < end:
                    time.sleep(0.02)
                self.assertEqual(pool.submit(send, "ready").result(timeout=10), "ready")
                self.assertEqual(len(open_), 60)
            finally:
                there.set()
            self.assertEqual({w.result(timeout=20) for w in waiting}, {"wait"})

    def test_the_entry_checks_what_it_is_given(self):
        for bad in ({}, {"request": "  "}, {"regarding": "nope"}, {"request": "Add 1 and 2", "regarding": "0" * 32}, {"request": "x", "outcome": {"correct": True}},
                    {"request": "x", "stop": True}, {"regarding": "0" * 32, "stop": True, "settle": True}):
            with self.subTest(bad=bad), self.assertRaises(Exception) as caught:
                registry.execute("eic.request", bad)
            self.assertNotIsInstance(caught.exception, (AttributeError, TypeError, KeyError))

    def test_outside_services_need_consent_from_the_person_and_from_whoever_opened_the_connection(self):
        where = {"start": "2026-01-01", "end": "2026-01-02"}
        named = lambda need: {name for name, _, _ in mechanisms.offers("Find recent earthquakes", need, Mock(memo=lambda *a: None, project="p"))}
        self.assertNotIn("public.earthquakes", named({"data": where}))
        self.assertIn("public.earthquakes", named({"data": where, "public": True}))
        self.assertIn("permission to contact earthquake.usgs.gov", mechanisms.near("Find recent earthquakes", {"data": where})[2])
        with self.assertRaises(PermissionError):                                    # as for a model that was connected without outside access
            registry.execute("eic.request", {"request": "Find recent earthquakes", "data": where, "public_sources": True})

    def test_only_the_local_page_and_programs_on_this_machine_can_use_the_door(self):
        client, body = TestClient(app, base_url="http://localhost"), {"project": "door", "request": "x", "wait_seconds": 0}
        for headers, status in (({"Origin": "http://elsewhere.example"}, 403), ({"Host": "elsewhere.example"}, 400), ({"Content-Type": "text/plain"}, 415), ({"Content-Length": "41000000"}, 413)):
            with self.subTest(headers=headers):
                self.assertEqual(client.post("/api/skills/eic.request", content=json.dumps(body), headers={"Content-Type": "application/json", **headers}).status_code, status)
        self.assertEqual(client.post("/api/skills/eic.state", content="{}", headers={"Content-Type": "application/json", "Content-Length": "9000000"}).status_code, 413)      # only requests with files may be large

    def test_both_entries_are_offered_everywhere(self):
        self.assertEqual([s["name"] for s in registry.catalog()][:2], ["eic.request", "eic.state"])


if __name__ == "__main__":
    unittest.main()
