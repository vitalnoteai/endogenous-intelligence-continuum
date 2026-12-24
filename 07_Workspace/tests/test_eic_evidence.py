"""What the controller makes of evidence that arrives late, twice, in part, or against it.

The controller runs without its own thread and without workers here. Every step is taken by hand, so the order in which
things happen is the order written down, and nothing depends on timing. Most of these cases come from an independent review
that tried to make EIC say more than it knew.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_evidence.py.
"""
import json
import os
import random
import threading
import time
import unittest
from collections import Counter
from concurrent.futures import Future
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from bridge.eic import cover, pathway, reflect, search, second, trust, understand as U
from bridge.eic.language import attempt, substitute
from bridge.eic.mind import AWAITED, TESTED, Brief, Mind, Work
from bridge.eic.state import State
from bridge.eic.values import pack, unpack
from bridge.eic.workers import JOBS, Crew

SAY = "Blend {} parts of brine with {} parts of syrup and give the reading.".format
A, B = ("var", "a"), ("var", "b")
SUM = ("add", A, B)
CAPPED = ("lesser", SUM, ("const", 90))


class Quiet(Mind):
    def start(self):
        """No thread. The test takes the steps."""


class ByHand(unittest.TestCase):
    def setUp(self):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        held = patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home.name, "EIC_SEED": "none", "EIC_STUDY_SECONDS": "0"})
        held.start()
        self.addCleanup(held.stop)
        self.mind = self.open()
        self.state = self.mind.state

    def open(self):
        crew = Mock(size=2)
        crew.idle.return_value, crew.wanted.return_value, crew.restarts.return_value = [1], False, 0
        crew.place.return_value, crew.lacks.return_value, crew.make_way.return_value = (1, 0.0), {}, None
        mind = Quiet("evidence", crew=crew)
        self.addCleanup(mind.close)
        return mind

    def turn(self, *proposers):
        for name in proposers:
            for w in list(getattr(self.mind, name)()):
                w.finish(JOBS[w.task["do"]](w.task) if w.task else None)

    @staticmethod
    def shown(rule, count=12, high=30, say=SAY, seed=1):
        rng, out = random.Random(seed), {}
        while len(out) < count:
            a, b = rng.randint(2, high), rng.randint(2, high)
            out[say(a, b)] = str(rule(a, b))
        return list(out.items())

    def method(self, program, examples, status="qualified", kid=None, **record):
        """Enter a method by hand. a and b stand for the first and the second number in the request."""
        if kid is None:
            kid = self.state.add("kind", title="by hand", words=sorted(U.tally([q for q, _ in examples])), gap=[], spent=0.0)
            self.mind.learn_examples(kid, examples, "worked example", withheld=False)
            self.state.set("kind", kid, reading={**U.Meaning.learn([q for q, _ in examples]).state(), "from": len(examples)})
        reading = U.Meaning.learn([q for q, _ in examples])
        form, goal = U.goals(reading, examples, [])[0]
        self.names = {n: ("var", v) for n, v in zip("ab", [n for n in goal.names if goal.kinds[n] == "int"])}
        rivals = [[pack(substitute(p, self.names)), size] for p, size in record.pop("rivals", [])]
        return kid, self.state.add("capability", kind=kid, status=status, program=substitute(program, self.names), form=U.freeze(form), reading=reading.state(), rivals=rivals,
                                   **{"how": ["compose"], "bits": 20, "evidence": 120, "anew": 0, "surprise": 20, "seen": Brief.mark(self.state, kid)[0], "passed": 6, "tested": 6, **record})

    def asked(self, kid, text, **more):
        return self.state.add("request", text=text, kind=kid, status="open", **{"need": {}, "meaning": {}, "deadline": time.time() + 30, **more})

    def served(self, kid, text, **more):
        rid = self.asked(kid, text, **more)
        self.turn("delivering")
        return rid


class Wrong(ByHand):
    """Reality says an answer was wrong."""

    def setUp(self):
        super().setUp()
        self.examples = self.shown(lambda a, b: a + b)
        self.kid, self.cid = self.method(SUM, self.examples)

    def better(self, program=CAPPED, **record):
        cid = self.method(program, self.examples, kid=self.kid, **{"bits": 30, "evidence": 130, **record})[1]
        self.state.set("capability", self.cid, status="replaced")
        return cid

    def test_an_answer_reported_wrong_is_never_called_tested_again(self):
        early, late = self.served(self.kid, SAY(13, 14)), self.served(self.kid, SAY(80, 45))
        self.assertTrue(self.mind.view(early)["verified"])
        self.mind.report(late, False, "90")
        doubt = self.mind.view(early)
        self.assertEqual((doubt["status"], doubt["answer"], doubt["verified"]), ("recheck", "27", False))
        self.assertIn("In doubt", doubt["note"])
        self.assertLess(doubt["confidence"], TESTED)
        self.better(status="candidate", passed=0, tested=0, seen=0, surprise=0)
        self.turn("testing")
        self.assertNotIn(self.state.get("capability", self.cid)["status"], ("qualified", "provisional"))
        view = self.mind.view(late)
        self.assertEqual((view["status"], view["verified"]), ("refuted", False))
        self.assertIn("My answer was wrong. You told me the right one: 90", pathway.finish(view).summary)

    def test_an_answer_known_to_be_wrong_is_not_given_again(self):
        """The person only knows that it is wrong. EIC says that much, asks for the right one, and does not make a rule of a single "no"."""
        rid = self.served(self.kid, SAY(80, 45))
        self.assertEqual(self.mind.view(rid)["answer"], "125")
        self.mind.report(rid, False)
        self.assertEqual((self.mind.view(rid)["status"], self.mind.view(rid)["answer"]), ("open", None))
        self.assertEqual([(e["question"], e["answer"]) for e in self.state.denied(self.kid)], [(SAY(80, 45), "125")])
        # A rule that is the old one with a special case for this very request explains everything known, and nothing else speaks for the special case.
        contrived = ("choose", ("less", ("const", 100), SUM), ("const", 7), SUM)
        self.method(contrived, self.examples, kid=self.kid, status="candidate", passed=0, tested=0, seen=0, surprise=0, bits=45)
        self.turn("reading", "auditing", "testing", "delivering", "asking")
        view = self.mind.view(rid)
        self.assertEqual(view["status"], "waiting", view)
        self.assertRegex(view["question"], "'125' is wrong here, but not what is right")
        self.mind.settle_for(rid, wait=0)
        self.turn("delivering")
        guess = self.mind.view(rid)
        self.assertEqual((guess["status"], guess["answer"], guess["verified"]), ("delivered", "7", False))
        self.assertLess(guess["confidence"], 0.6)
        self.assertFalse(self.mind.view(self.served(self.kid, SAY(70, 66), need={"settle": True}))["verified"])

    def test_an_answer_worked_out_by_a_rule_that_fell_meanwhile_is_not_delivered(self):
        first, then = self.served(self.kid, SAY(80, 45)), self.asked(self.kid, SAY(70, 66))
        work = next(w for w in self.mind.delivering() if w.subject == then)
        out = JOBS["apply"](work.task)                          # a worker has the answer
        self.mind.report(first, False, "90")                    # and then the rule turns out to be wrong
        work.finish(out)
        self.assertEqual((self.mind.view(then)["status"], self.mind.view(then)["answer"]), ("open", None))

    def test_an_answer_in_doubt_stays_in_doubt_if_the_better_rule_says_nothing_about_it(self):
        rid, late = self.served(self.kid, SAY(12, 0)), self.served(self.kid, SAY(80, 45))
        self.mind.report(late, False, "1")
        self.better(("quot", ("mul", A, ("const", 60)), B))     # it has no value where b is 0
        self.turn("rechecking")
        view = self.mind.view(rid)
        self.assertEqual((view["answer"], view["verified"]), ("12", False))
        self.assertIn("In doubt", view["note"])
        self.assertLess(view["confidence"], TESTED)

    def test_every_answer_in_doubt_gets_its_turn(self):
        """Six that nothing can be done about must not keep a seventh from being worked out again."""
        for i in range(6):
            self.served(self.kid, SAY(3, 4 + i))
        self.mind.report(self.served(self.kid, SAY(80, 45)), False, "90")
        say = "Rent for {} days at {} crowns a day, please.".format
        examples = self.shown(lambda a, b: a * b, say=say, seed=3)
        kid, cid = self.method(("mul", A, B), examples)
        mine = self.served(kid, say(15, 16))
        self.mind.report(self.served(kid, say(29, 28)), False, "800")
        self.assertEqual(len(self.state.find("request", "status='recheck'")), 7)
        self.method(("lesser", ("mul", A, B), ("const", 800)), examples, kid=kid, bits=30, evidence=130)
        self.state.set("capability", cid, status="replaced")
        self.turn("rechecking")
        view = self.mind.view(mine)
        self.assertEqual((view["status"], view["answer"], view["verified"]), ("delivered", "240", True))

    def test_what_a_person_reports_outranks_a_check_under_way(self):
        """Both answers are being worked out again when the people who got them say what happened."""
        good, bad, late = (self.served(self.kid, SAY(a, b)) for a, b in ((3, 4), (60, 50), (80, 45)))
        self.mind.report(late, False, "90")
        self.better()
        works = list(self.mind.rechecking())
        self.assertEqual({w.subject for w in works}, {good, bad})
        self.mind.report(good, True)
        self.mind.report(bad, False, "91")
        for w in works:
            w.finish(JOBS["apply"](w.task))
        self.assertEqual([(v["status"], v["answer"], v["outcome"]["correct"]) for v in map(self.mind.view, (good, bad))], [("confirmed", "7", True), ("refuted", "110", False)])

    def test_one_outcome_counts_once_and_the_last_word_replaces_it(self):
        rid = self.served(self.kid, SAY(3, 4))
        record = lambda: tuple(self.state.get("capability", self.cid)[k] for k in ("right", "wrong"))
        for _ in range(10):
            self.mind.report(rid, True)
        self.assertEqual((record(), self.state.count("trial")), ((1, 0), 1))
        self.mind.report(rid, False, "9")
        self.assertEqual((record(), self.state.count("trial")), ((0, 1), 1))
        self.assertEqual([(e["answer"], e["valid"]) for e in self.state.find("evidence", "question=?", (SAY(3, 4),))], [("7", 0), ("9", 1)])

    def test_the_list_of_requests_says_the_same_as_each_request(self):
        """A rival that fits as well disagrees. Neither place may call the answer tested."""
        self.state.set("capability", self.cid, rivals=[[pack(substitute(("mul", A, B), self.names)), 20]])
        rid = self.served(self.kid, SAY(80, 45), need={"settle": True})
        listed = next(r for r in self.mind.recent() if r["id"] == rid)
        self.assertEqual((self.mind.view(rid)["verified"], listed["verified"]), (False, False))
        self.assertEqual(listed["confidence"], self.mind.view(rid)["confidence"])


class Examples(ByHand):
    """What people show, however it arrives."""

    def test_the_latest_word_on_a_request_counts(self):
        good = self.shown(lambda a, b: a + b)
        question, right = good[0]
        rid = self.mind.ask(SAY(5, 6), [(question, "999"), *good[1:]], wait=0)["id"]
        self.turn("recognising")
        record = lambda: [(e["answer"], e["valid"]) for e in self.state.find("evidence", "question=?", (question,))]
        self.assertEqual(record(), [("999", 1)])
        self.mind.teach(rid, [(question, right)], wait=0)
        self.assertEqual(record(), [("999", 0), (right, 1)])
        self.mind.teach(rid, [(question, "998"), (question, right)], wait=0)        # both in one message
        self.assertEqual(record(), [("999", 0), (right, 1)])

    def test_the_right_rule_returns_when_the_example_against_it_is_corrected(self):
        examples = self.shown(lambda a, b: a + b, 16)
        kid, cid = self.method(SUM, examples, status="candidate", passed=0, tested=0, seen=0, surprise=0)
        brief = self.mind.brief(kid)
        question, right = examples[5]
        self.mind.learn_examples(kid, [(question, "3")], "worked example")
        self.assertIsNot(self.mind.brief(kid), brief)
        self.turn("testing")
        self.assertNotIn(self.state.get("capability", cid)["status"], ("qualified", "provisional"))
        self.mind.learn_examples(kid, [(question, right)], "outcome")
        self.assertEqual(self.state.get("capability", cid)["status"], "candidate")
        self.turn("testing")
        self.assertIn(self.state.get("capability", cid)["status"], ("qualified", "provisional"))

    def test_repeating_an_example_adds_no_evidence(self):
        five = self.shown(lambda a, b: a + b, 5)
        self.mind.ask(SAY(5, 6), five * 8, wait=0)
        self.turn("recognising")
        self.assertEqual(self.state.count("evidence"), 5)
        self.assertEqual(self.state.count("evidence", "withheld=1"), len(U.aside([q for q, _ in five])))

    def test_examples_are_kept_when_something_fails_while_their_kind_is_worked_out(self):
        rid = self.mind.ask(SAY(5, 6), self.shown(lambda a, b: a + b), wait=0)["id"]
        with patch.object(U, "aside", side_effect=MemoryError("once")), self.assertRaises(MemoryError):
            self.turn("recognising")
        self.turn("recognising")
        self.assertTrue(self.state.get("request", rid)["kind"])
        self.assertEqual(self.state.count("evidence"), 12)

    def test_a_kind_buried_under_many_others_is_read_when_its_examples_come(self):
        say = "Convert {} gallons at {} degrees for the ledger.".format
        old = self.mind.ask(say(5, 9), wait=0)["id"]
        self.turn("recognising")
        rng = random.Random(4)
        for i in range(45):
            word = "".join(rng.choice("bcdfghjklmnpqrstvwz") + rng.choice("aeiou") for _ in range(4))
            self.mind.ask(f"{word}{i} {word[::-1]}{i} quota zeta{i} {i + 3}", wait=0)
        while self.state.count("request", "kind IS NULL"):
            self.turn("recognising")
        self.mind.teach(old, self.shown(lambda a, b: a * 4 + b, 16, say=say), wait=0)
        self.turn("reading")
        self.assertTrue(self.state.get("kind", self.state.get("request", old)["kind"])["reading"])

    def test_nothing_is_lost_or_undone_when_two_threads_meet(self):
        """Examples that arrive while the controller works out what the request is, and a stop while it words a question."""
        examples = self.shown(lambda a, b: a + b)
        def meet(work, person, delay):
            person = threading.Thread(target=lambda: (time.sleep(delay), person_does()))
            person.start()
            work.finish(None)
            person.join()
        for i in range(24):
            with self.subTest(i):
                self.mind = self.open()
                self.state = self.mind.state
                self.state.db.execute("DELETE FROM evidence")
                rid = self.mind.ask(SAY(5, 6 + i), wait=0)["id"]
                person_does = lambda: self.mind.teach(rid, examples, wait=0)
                meet(next(w for w in self.mind.recognising() if w.subject == rid), person_does, (i % 8) * 0.0005)
                self.turn("recognising")
                self.assertEqual(self.state.count("evidence"), 12)
                other = self.mind.ask(f"Weigh {i} sacks of barley and note it.", wait=0)["id"]
                self.turn("recognising")
                person_does = lambda: self.mind.stop(other)
                meet(next(w for w in self.mind.asking() if w.subject == other), person_does, (i % 8) * 0.0005)
                self.assertEqual(self.mind.view(other)["status"], "stopped")

    def test_whoever_waits_for_an_answer_never_holds_up_whoever_brings_news(self):
        """News is brought while the shared state is being changed. If a person who waits held the bell while looking at the state, both would stand still."""
        rid = self.mind.ask(SAY(5, 6), wait=0)["id"]
        waits = threading.Thread(target=self.mind.follow, args=(rid, 1.0))
        waits.start()
        time.sleep(0.05)
        with self.state.together():
            time.sleep(0.4)                                     # by now the one who waits wants to look
            rings = threading.Thread(target=self.mind.awaken, daemon=True)
            rings.start()
            rings.join(3)
            held = rings.is_alive()
        waits.join()
        self.assertFalse(held)

    def test_opening_a_project_a_second_time_leaves_those_who_wait_alone(self):
        rid = self.mind.ask(SAY(5, 6), self.shown(lambda a, b: a + b), wait=0, within=600)["id"]
        self.turn("recognising")
        before = self.state.get("request", rid)["deadline"]
        self.open()
        self.assertEqual(self.state.get("request", rid)["deadline"], before)
        self.assertGreater(before, time.time() + 500)

    def test_a_number_too_long_to_calculate_with_is_read_as_text(self):
        huge = "7" * 5000
        examples = self.shown(lambda a, b: a + b)
        kid, _ = self.method(SUM, examples)
        self.mind.learn_examples(kid, [(SAY(3, 5), huge)], "worked example", withheld=False)
        self.turn("reading")                                    # one such answer among the examples stops nothing
        self.assertEqual(self.state.count("event", "action IN ('fault','worker fault')"), 0)
        reading = U.Meaning.learn([q for q, _ in examples])
        self.assertEqual([k for _, k, v, _ in reading.facts(SAY(4, 5)) if k == "int"], ["int", "int"])
        self.assertIsNone(reading.facts(SAY(huge, 5)))          # it does not fit where a number belongs, and that is what the person hears
        rid = self.asked(kid, SAY(huge, 5))
        self.turn("reading", "asking")
        self.assertRegex(self.mind.view(rid)["question"], "needs a whole number for “blend”, and your request says '777")

    def test_other_data_for_an_answered_request_has_it_done_again(self):
        kid, _ = self.method(SUM, self.shown(lambda a, b: a + b))
        rid = self.served(kid, SAY(5, 6), need={"data": {"csv_text": "day,units\nMon,4"}})
        self.assertEqual(self.mind.view(rid)["status"], "delivered")
        view = self.mind.supply(rid, {"csv_text": "day,units\nTue,9"}, wait=0)
        self.assertEqual((view["status"], view["answer"], view["need"]["data"]["csv_text"]), ("open", None, "day,units\nTue,9"))


class Doubt(ByHand):
    """Reasons to be less sure of an answer than of its method."""

    def test_two_rules_that_explain_everything_and_disagree(self):
        examples = self.shown(lambda a, b: a + b)
        kid, _ = self.method(SUM, examples, rivals=[(("mul", A, B), 20)])
        self.turn("reading")
        waiting = self.mind.view(self.served(kid, SAY(6, 5)))
        self.assertEqual(waiting["status"], "waiting")
        self.assertEqual(set(waiting["wanted"]["choices"]), {"11", "30"})
        settled = self.mind.view(self.served(kid, SAY(6, 5), need={"settle": True}))
        self.assertFalse(settled["verified"])
        self.assertLess(settled["confidence"], 0.6)
        self.assertRegex(settled["note"], "Another rule that also fits every example would answer '(11|30)'")

    def test_the_second_interpreter_reaches_another_result(self):
        kid, _ = self.method(SUM, self.shown(lambda a, b: a + b))
        with patch.object(second, "run", return_value=-1):
            view = self.mind.view(self.served(kid, SAY(6, 5)))
        self.assertEqual((view["answer"], view["verified"]), ("11", False))
        self.assertIn("second interpreter did not reach the same result", view["note"])
        self.assertLess(view["confidence"], self.mind.view(self.served(kid, SAY(6, 7)))["confidence"])

    def test_the_part_of_a_rule_that_this_case_turns_on_was_never_tested(self):
        """All examples stay below the ceiling. The first answer that the ceiling decides is not one the tests speak for."""
        examples = self.shown(lambda a, b: a + b)
        kid, _ = self.method(CAPPED, examples)
        plain = self.mind.view(self.served(kid, SAY(6, 5)))
        self.assertEqual((plain["answer"], plain["verified"]), ("11", True), plain["note"])
        above = self.mind.view(self.served(kid, SAY(70, 45), need={"settle": True}))
        self.assertEqual((above["answer"], above["verified"]), ("90", False))
        self.assertIn("turns on a part of the method that no example has put to use", above["note"])
        for a, b, used in ((6, 5, 2), (70, 45, 0)):
            env = lambda x, y: {"a": x, "b": y}
            known = [(env(2 + i, 9), None) for i in range(12)]
            self.assertEqual(cover.support(CAPPED, env(a, b), [e for e, _ in known], {}), used)

    def test_what_no_example_brought_together_is_no_tested_answer(self):
        """To remove the larger ones, to keep the larger, to keep the smaller: all seen. Nobody has yet asked to remove the smaller."""
        word, size, limit, xs = (("var", n) for n in "wslx")
        those = lambda larger: ("keep", ("fn", ("y",), ("less", limit, ("var", "y")) if larger else ("less", ("var", "y"), limit)), xs)
        rule = ("choose", ("same", word, ("const", "remove")), those(False), ("choose", ("same", size, ("const", "larger")), those(True), those(False)))
        case = lambda w, s, n=5: {"w": w, "s": s, "l": n, "x": (1, 4, 8, 9)}
        known = [case(w, s, n) for w, s in (("remove", "larger"), ("keep", "larger"), ("keep", "smaller")) for n in (3, 5, 7)]
        for w, s, apart in (("remove", "larger", False), ("keep", "larger", False), ("keep", "smaller", False), ("remove", "smaller", True)):
            self.assertEqual(cover.support(rule, case(w, s), known), cover.ENOUGH)            # each way has been used often enough
            self.assertEqual(cover.apart(rule, case(w, s), known), apart, (w, s))

    def test_a_worker_that_keeps_failing_is_not_kept_from_the_person(self):
        kid, _ = self.method(SUM, self.shown(lambda a, b: a + b))
        rid, tried = self.asked(kid, SAY(6, 5)), []

        def submit(task, *_, **__):
            future = Future()
            tried.append(task["do"])
            future.set_exception(TimeoutError("this took too long"))
            return future
        self.mind.crew.submit = submit
        for _ in range(20):
            self.mind.cycle()
        view = self.mind.view(rid)
        self.assertEqual((view["status"], view["gap"]), ("waiting", ["fault"]))
        self.assertIn("this took too long", view["question"])
        self.assertLess(tried.count("apply"), 4)                # and it is not tried on every pass

    def test_a_request_with_no_result_is_told_so_and_the_rule_stands(self):
        say = "Share {} coins among {} heirs, how many does each get?".format
        rng = random.Random(2)
        examples = [(say(a, b), str(a // b)) for a, b in {(rng.randint(20, 400), rng.randint(2, 19)) for _ in range(20)}]
        kid, cid = self.method(("quot", A, B), examples)
        rid = self.served(kid, say(100, 0))
        self.turn("reading", "asking")
        view = self.mind.view(rid)
        self.assertNotEqual(view["status"], "delivered")
        self.assertEqual(self.state.get("capability", cid)["status"], "qualified")
        fine = self.mind.view(self.served(kid, say(90, 7)))
        self.assertEqual((fine["answer"], fine["verified"]), ("12", True))


class Time(ByHand):
    """Searching goes by the clock of the person who waits, and by what is known now."""

    @staticmethod
    def puzzle(count=12):
        """Examples in which nothing decides the answer."""
        return ByHand.shown(lambda a, b: random.Random(a * 1000 + b).randrange(10 ** 6), count=count)

    def waiting(self):
        """Someone waits for an answer that no rule gives."""
        kid = self.state.add("kind", title="a riddle", words=["brine"], gap=[], spent=0.0)
        self.mind.learn_examples(kid, self.puzzle(), "worked example")
        rid = self.asked(kid, SAY(3, 5), deadline=time.time() + 60)
        self.turn("reading")
        return kid, rid

    def result(self, **more):
        return {"found": [], "guesses": [], "nearly": [], "lessons": [], "done": False, "partial": 0, "effort": {}, "faults": [], "goals": 1, "lacking": None, "seconds": 1.5, "cut": False, **more}

    def test_passes_grow_while_the_evidence_stays_and_end_before_the_person_leaves(self):
        (kid, rid), lengths = self.waiting(), []
        for _ in range(4):
            work = next(iter(self.mind.investigating()))
            lengths.append(work.seconds)
            work.finish(self.result(seconds=work.seconds))
        self.assertEqual(lengths, [1.5, 3.0, 6.0, 10.0])
        self.state.set("request", rid, deadline=time.time() + 8)
        self.assertTrue(4 < next(iter(self.mind.investigating())).seconds < 5)          # there has to be time left to test and to tell
        self.mind.learn_examples(kid, self.puzzle(20), "worked example")
        self.turn("reading")
        self.state.set("request", rid, deadline=time.time() + 60)
        self.assertEqual(next(iter(self.mind.investigating())).seconds, 1.5)            # with more to go on, the search is a new one

    def under_way(self):
        """A search that has begun, and the list of what its worker is told."""
        kid, _ = self.waiting()
        work, told, future = next(iter(self.mind.investigating())), [], Future()
        work.started, work.chance = time.monotonic(), 0.3
        self.mind.running[future], self.mind.crew.hasten = work, lambda f: told.append(f) or True
        self.mind.hasten()
        self.assertEqual(told, [])
        return kid, work, future, told

    def test_a_search_goes_on_while_a_little_more_is_learned(self):
        """Examples that keep coming, one at a time, do not keep the search from ever getting anywhere."""
        kid, work, future, told = self.under_way()
        for q, a in self.puzzle(15)[12:]:
            self.mind.learn_examples(kid, [(q, a)], "worked example")
            self.mind.hasten()
            self.turn("reading")
            self.mind.hasten()
        self.assertEqual(told, [])
        self.mind.running.clear()
        work.finish(self.result(seconds=work.seconds))
        later = next(iter(self.mind.investigating()))
        self.assertEqual((later.key, later.seconds, work.brief.spent), (work.key, 3.0, work.seconds))      # the same search, where it was
        form = U.freeze(work.brief.goals[0][0])
        later.finish(self.result(found=[(0, ("add", ("var", "v1"), ("var", "v2")), 12, ("compose",), 1.0, form)]))
        test = next(iter(self.mind.testing()))
        self.assertEqual(len(test.task["cases"]), 15)                                   # what it found answers for everything known by then
        self.state.db.execute("UPDATE capability SET status='rejected' WHERE kind=?", (kid,))
        self.assertNotEqual(next(iter(self.mind.investigating())).key, work.key)        # refuted, so the next search begins with all of it

    def test_a_search_ends_when_what_it_rests_on_is_taken_back(self):
        kid, work, future, told = self.under_way()
        (question, answer), = work.brief.train[:1]
        self.mind.learn_examples(kid, [(question, answer + "1")], "worked example")     # the person corrects an example
        self.turn("reading")
        self.mind.hasten()
        self.assertEqual(told, [future])
        self.mind.running.clear()

    def test_searching_on_outdated_evidence_ends_and_does_not_count(self):
        (kid, work, future, told), count = self.under_way(), lambda: self.state.get("kind", kid)["spent"]
        self.mind.learn_examples(kid, self.puzzle(20), "worked example")                # much more is known now
        self.turn("reading")
        self.mind.hasten()
        self.mind.hasten()
        self.assertEqual(told, [future])                        # told once
        before = dict(self.mind.hazard)
        self.assertIsNone(work.finish(self.result(seconds=9.0)))
        self.mind.settle(work, None)
        self.assertEqual((count(), self.mind.hazard), (0.0, before))        # or it would soon seem that the new evidence had been searched
        self.mind.running.clear()

    def test_one_person_who_stops_ends_nothing_that_others_wait_for(self):
        kid, work, future, told = self.under_way()
        first, second = self.state.find("request", "kind=?", (kid,))[0]["id"], self.asked(kid, SAY(8, 9))
        test = Work("qualify", kid, lambda out: self.fail("a test that was called off was taken for a result"), {"do": "apply"})
        test.started, test.chance, running = time.monotonic(), 0.8, Future()
        self.mind.running[running] = test
        self.mind.stop(first)
        self.mind.hasten()
        self.assertEqual(told, [])
        self.mind.stop(second)
        self.mind.hasten()
        self.assertEqual(told, [future])                        # nobody waits any more, so the search ends. The test says something about the method and goes on
        running.set_result(None)
        self.mind.conclude(test, running)
        self.mind.running.clear()

    def test_a_test_that_is_called_off_gives_no_result(self):
        task = {"do": "apply", "programs": [("add", ("var", "p"), ("const", 1))], "cases": [{"p": n} for n in range(3)], "library": {}, "seconds": 5, "policy": None, "version": "none"}
        with patch.object(search, "ENOUGH", [True]):
            self.assertIsNone(JOBS["apply"](task))
        self.assertEqual([r[:3] for r in JOBS["apply"](task)[0]], [(True, n + 1, True) for n in range(3)])

    def test_a_rule_that_failed_its_test_does_not_hide_the_others(self):
        """The search goes by the examples it knows, and would find the same rule at once, again and again."""
        kid = self.state.add("kind", title="two rules", words=["brine"], gap=[], spent=0.0)
        self.mind.learn_examples(kid, [(SAY(a, a), str(2 * a)) for a in range(3, 15)], "worked example", withheld=False)       # a + b, 2a or 2b
        self.asked(kid, SAY(3, 5), deadline=time.time() + 60)
        self.turn("reading")
        found = []
        for _ in range(3):
            work = next(iter(self.mind.investigating()))
            out = JOBS["investigate"]({**work.task, "seconds": 10.0})
            found.append({repr(expr) for _, expr, *_ in out["found"]})
            self.assertTrue(found[-1])
            work.finish(out)
            self.state.db.execute("UPDATE capability SET status='rejected' WHERE kind=?", (kid,))
        self.assertFalse(found[0] & found[1] or (found[0] | found[1]) & found[2], found)

    def test_a_search_inside_a_request_never_takes_the_worker_kept_for_answers(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), status="provisional")
        self.state.set("capability", c, program=("like_these", (), *self.names.values()), anew=1)
        self.asked(kid, SAY(3, 4))
        self.assertEqual([w.short for w in self.mind.delivering()], [False])
        late = self.asked(kid, SAY(5, 6), answer="12", capability=c)
        self.state.set("request", late, status="recheck")
        self.assertEqual([(w.subject, w.short) for w in self.mind.rechecking()], [(late, False)])

    def test_an_answer_found_inside_a_request_does_not_get_lost_when_others_bring_news(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), status="provisional")
        self.state.set("capability", c, program=("like_these", (), *self.names.values()), anew=1)
        rid = self.asked(kid, SAY(3, 4))
        work, = self.mind.delivering()
        self.mind.learn_examples(kid, [(SAY(41, 42), "83")], "worked example")
        for audit in self.mind.auditing():
            audit.finish([[(True, 83, True, False, None, False, None)] * len(audit.task["cases"])])
        self.assertTrue(work.finish([[(True, 7, True, False, None, False, None)]]))
        self.assertEqual(self.mind.view(rid)["answer"], "7")

    def test_every_kind_with_a_rule_to_test_has_its_turn(self):
        """One kind had more candidates than were looked at, and could not be tested itself."""
        first, _ = self.method(SUM, self.shown(lambda a, b: a + b))
        for n in range(30):
            self.method(("add", SUM, ("const", n)), self.shown(lambda a, b: a + b), kid=first, status="candidate")
        second, _ = self.method(SUM, self.shown(lambda a, b: a + b, seed=2), status="candidate")
        self.mind.faults[first] = 1, time.monotonic() + 60
        self.assertEqual([w.subject for w in self.mind.testing()], [second])

    def test_what_a_person_sends_along_may_have_any_name(self):
        kid, _ = self.waiting()
        self.asked(kid, SAY(6, 7), need={"data": {"settle": 3}})
        self.assertFalse(self.mind.settling(kid))
        self.asked(kid, SAY(7, 7), need={"data": {"settle": 3}, "settle": time.time()})
        self.assertTrue(self.mind.settling(kid))

    def test_what_there_is_so_far_is_told_when_asked_for(self):
        for person in (lambda rid: self.mind.settle_for(rid, wait=0), lambda rid: self.mind.stop(rid)):
            (kid, rid), told = self.waiting(), []
            work = next(w for w in self.mind.investigating() if w.subject == kid)
            work.started, future = time.monotonic(), Future()
            self.mind.running[future], self.mind.crew.hasten = work, lambda f: told.append(f) or True
            time.sleep(0.02)
            person(rid)
            self.mind.hasten()
            self.assertEqual(told, [future])
            self.mind.running.clear()

    def test_a_worker_wraps_up_when_told_and_goes_on_where_it_was(self):
        form, goal = U.goals(U.Meaning.learn([q for q, _ in self.puzzle()]), self.puzzle(), [])[0]
        task = {"do": "investigate", "key": "riddle", "goals": [goal], "forms": [U.freeze(form)], "answers": [a for _, a in self.puzzle()], "seconds": 30, "explore": True, "words": [], "library": {}, "signatures": {}, "policy": None, "version": "none"}
        crew = Crew(2)
        self.addCleanup(crew.close)
        began, future = time.monotonic(), crew.submit(task, "riddle")
        time.sleep(2.5)                                         # it starts up and gets to work
        while not crew.hasten(future):
            time.sleep(0.01)
        out = future.result(timeout=8)
        self.assertLess(time.monotonic() - began, 8)
        self.assertTrue(out["cut"])
        self.assertLess(out["seconds"], 8)
        again = crew.submit({**task, "seconds": 1.0}, "riddle").result(timeout=20)
        self.assertEqual((again["cut"], again["seconds"]), (False, 1.0))        # being told concerns one piece of work only
        self.assertGreaterEqual(again["goals"], out["goals"])
        self.assertGreater(sum(again["effort"].values()), sum(out["effort"].values()))


    def test_the_controller_leaves_running_methods_to_the_workers(self):
        """Everyone waits while the controller runs something. A method that learns anew from every case takes a second for each."""
        kid, rid = self.waiting()
        slow = [w for w in self.mind.investigating()][0]
        rule = ("like_these", *A)
        with patch("bridge.eic.language.evaluate", side_effect=AssertionError("the controller ran a method")), patch("bridge.eic.understand.attempt", side_effect=AssertionError("the controller ran a method")):
            self.mind.settle_for(rid, wait=0)
            slow.finish(self.result(guesses=[(0, rule, 12.0, ("reflect",), 0.3, slow.task["forms"][0])], cut=True))
        self.assertEqual([c["program"] for c in self.state.find("capability", "kind=? AND status='candidate'", (kid,))], [pack(rule)])

    def test_an_answer_that_can_be_given_now_does_not_wait_until_a_search_has_ended(self):
        """One slow test held the worker kept for answers, the others were searching, and a finished answer reached nobody."""
        self.waiting()
        search, told, future = next(iter(self.mind.investigating())), [], Future()
        search.started, self.mind.running[future] = time.monotonic() - 2, search
        self.mind.crew.place.return_value, self.mind.crew.make_way = None, lambda *_: told.append(future) or future      # every worker is busy

        def later():
            self.mind.cycle()
            time.sleep(AWAITED + 0.05)
            self.mind.cycle()
            return told

        self.assertEqual(later(), [])                           # more searching is no reason to interrupt a search
        kid, _ = self.method(SUM, self.shown(lambda a, b: a + b))
        rid = self.asked(kid, SAY(3, 4), deadline=time.time() - 1)
        self.assertEqual(later(), [])                           # nor is an answer that nobody waits for any more
        self.state.set("request", rid, deadline=time.time() + 20)
        self.mind.cycle()
        self.assertEqual(told, [])                              # most work ends in a moment
        self.assertEqual(later(), [future])
        pause, = self.state.find("event", "action='pause'")
        self.assertEqual((pause["subject"], pause["observed"]["for"]), (search.subject, f"deliver {rid}"))

    def test_a_slow_method_leaves_the_others_their_share_of_the_time(self):
        slow, quick = ("like_these", (), ("var", "p"), ("var", "q")), ("add", ("var", "q"), ("const", 1))
        cases = [{"p": tuple((a, random.Random(a * 31 + i).randrange(10 ** 6)) for a in range(2, 12)), "q": 20 + i} for i in range(6)]
        out = JOBS["apply"]({"programs": [slow, quick], "cases": cases, "library": {}, "seconds": 2.5, "policy": None, "version": "none"})
        self.assertEqual([row[:3] for row in out[1]], [(True, 21 + i, True) for i in range(6)])
        self.assertEqual((out[0][0][0], out[0][-1][0]), (False, None))         # it found nothing in the first, and never came to the last

    def test_a_method_that_learns_afresh_is_tested_apart_and_gives_way_to_a_rule(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), status="provisional")
        self.mind.learn_examples(kid, self.shown(lambda a, b: a + b, count=20, seed=2), "worked example")
        self.turn("auditing")
        self.state.set("capability", c, status="fallible")          # only a kind with something left to find is read
        self.asked(kid, SAY(61, 62))
        self.turn("reading")
        self.state.set("capability", c, status="provisional")
        brief = self.mind.brief(kid)
        self.assertTrue(brief.test)
        form, afresh = U.freeze(brief.goals[0][0]), ("like_these", (), *self.names.values())
        self.mind.propose(brief, [(0, afresh, 24.0, ("own_examples",), 1.0, form), (0, substitute(CAPPED, self.names), 30.0, ("compose",), 1.0, form)], "candidate")
        first = next(iter(self.mind.testing()))
        self.assertEqual((first.short, len(first.task["programs"])), (True, 2))                     # the exact rules, old and new, side by side
        first.finish(JOBS["apply"](first.task))
        second_ = next(iter(self.mind.testing()))
        self.assertEqual((second_.short, second_.task["programs"], len(second_.task["cases"])), (False, [afresh], len(brief.test)))      # away from the worker kept for answers
        right = lambda: [[(True, int(a), True, False, None, False) for _, a in brief.test]]
        second_.finish(right())
        self.assertEqual([t["status"] for t in self.state.find("capability", "kind=? AND anew=1", (kid,))], ["rejected"])      # however often it was right
        self.assertEqual(self.mind.ability(kid)["id"], c)
        self.state.set("capability", c, status="withdrawn")
        again = self.state.find("capability", "kind=? AND anew=1", (kid,))[0]["id"]
        self.state.set("capability", again, status="candidate")
        next(w for w in self.mind.testing() if not w.short).finish(right())
        self.assertEqual(self.mind.ability(kid)["id"], again)                                       # with nothing better it serves

    def test_new_cases_do_not_hold_up_a_method_that_learns_afresh(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), status="provisional", passed=3, tested=4)
        self.state.set("capability", c, program=("like_these", (), *self.names.values()), anew=1)
        rid = self.asked(kid, SAY(3, 4))
        self.mind.learn_examples(kid, self.shown(lambda a, b: a + b, count=14, seed=2), "worked example")
        audit, = self.mind.auditing()
        self.assertEqual((audit.short, len(audit.task["cases"])), (False, 8))
        answer, = self.mind.delivering()                        # an exact rule would first have to stand up to the new cases
        self.assertEqual(answer.subject, rid)
        self.assertTrue(answer.finish([[(True, 7, True, False, None, False)]]))
        audit.finish([[(True, 1, True, False, None, False)] * 8])      # all wrong, and still only a record
        now = self.state.get("capability", c)
        self.assertEqual((now["status"], now["passed"], now["tested"]), ("provisional", 3, 12))
        late = self.asked(kid, SAY(5, 6))
        self.state.set("request", late, status="delivered", answer="12", capability=c, confidence=0.5, basis={"standing": "provisional"})
        self.mind.report(late, False, "11")
        for audit in self.mind.auditing():
            self.assertEqual((audit.short, audit.task["cases"]), (True, []))    # what was reported counts by itself

    def test_a_worker_that_has_only_given_answers_can_learn_inside_one(self):
        """The worker kept for answers never searches, so it had not loaded any way of searching, and every such method failed there."""
        crew = Crew(2)
        self.addCleanup(crew.close)
        task = {"do": "apply", "programs": [("like_these", (), ("var", "p"), ("var", "q"))], "cases": [{"p": tuple((a, 2 * a + 1) for a in range(2, 9)), "q": 20}],
                "library": {}, "seconds": 10, "policy": None, "version": "none"}
        self.assertEqual(crew.submit(task, short=True).result(timeout=30)[0][0][:3], (True, 41, True))

    def test_a_search_inside_a_case_that_was_called_off_has_shown_nothing(self):
        pairs = tuple((a, 3 * a - 1) for a in range(4, 13))
        with patch.dict(reflect.MEMORY, clear=True), patch.object(search, "ENOUGH", [True]):
            with self.assertRaises(reflect.NoRule):
                reflect.like_these((), (pairs, 40))
            search.ENOUGH[0] = False
            self.assertEqual(reflect.like_these((), (pairs, 40)), 119)

    def test_a_rule_inside_a_request_is_looked_for_as_long_as_the_person_can_wait(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), status="provisional")
        self.state.set("capability", c, program=("like_these", (), *self.names.values()), anew=1)
        for wait, inside in ((60, 5.0), (8, 4.0), (1, 1.5)):
            rid = self.asked(kid, SAY(3, wait), deadline=time.time() + wait)
            work, = self.mind.delivering()
            self.assertAlmostEqual(work.task["inside"], inside, delta=0.05)
            self.state.set("request", rid, status="stopped")
        looked, pairs = [], ((1, 2), (3, 4))
        with patch.dict(reflect.MEMORY, clear=True), patch.object(reflect, "SECONDS", [1.5]), patch.object(reflect, "investigate", lambda *a: looked.append(reflect.SECONDS[0])):
            for seconds in (1.5, 1.5, 4.0, 1.5):
                reflect.SECONDS[0] = seconds
                with self.assertRaises(reflect.NoRule):
                    reflect.like_these((), (pairs, 5))
        self.assertEqual(looked, [1.5, 4.0])                    # finding nothing in a short time says little, but as much as finding nothing in as short a time again

    def test_the_way_answers_are_written_comes_from_the_worker(self):
        say = "Halve {} metres of rope.".format
        examples = [(say(n), f"{n / 2:.1f}") for n in range(3, 40, 3)]
        kid = self.state.add("kind", title="halves", words=["rope"], gap=[], spent=0.0)
        self.mind.learn_examples(kid, examples, "worked example", withheld=False)
        rid = self.asked(kid, say(8))
        self.turn("reading")
        work = next(iter(self.mind.investigating()))
        work.finish(JOBS["investigate"]({**work.task, "seconds": 10}))
        self.turn("testing", "delivering")
        self.assertEqual(self.mind.view(rid)["answer"], "4.0")

class Drafts(ByHand):
    """What is wrong with a rule that came close is often one part of it."""

    def test_the_next_search_starts_from_the_rule_that_failed(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), status="withdrawn")
        self.asked(kid, SAY(61, 62))
        self.turn("reading")
        draft = ("int", substitute(SUM, self.names))
        own = {w.task["explore"]: w.task["own"] for w in self.mind.investigating()}
        self.assertEqual(own, {False: [draft], True: []})       # the independent search goes its own way
        for status, expected in (("fallible", [draft]), ("rejected", [draft]), ("replaced", []), ("candidate", [])):
            self.state.set("capability", c, status=status)
            self.assertEqual(self.mind.drafts(self.mind.brief(kid)), expected, status)

    def test_a_rule_that_failed_is_not_lost_when_its_kind_is_read_afresh(self):
        """The first orders all came from one town. Once others appear, the town is a quantity of its own and every later one gets another name."""
        order = "An order from {} holds {} crates and {} drums. How many pieces are that?".format
        first = self.shown(lambda a, b: a + b, 10, say=lambda a, b: order("Bristol", a, b))
        kid, c = self.method(SUM, first, status="fallible")
        old = dict(self.names)
        towns = ("Leeds", "York", "Bristol", "Exeter")
        later = [(order(towns[i % 4], a, b), str(a + b + (5 if i % 4 == 1 else 0))) for i, (a, b) in enumerate((i + 3, 2 * i + 4) for i in range(16))]
        self.mind.learn_examples(kid, later, "worked example")
        self.asked(kid, order("Leeds", 61, 62))
        self.turn("reading")
        brief = self.mind.brief(kid)
        self.assertNotEqual(brief.reading, self.state.get("capability", c)["reading"])
        (kind, program), = self.mind.drafts(brief)
        self.assertNotEqual(program, substitute(SUM, old))
        self.assertEqual(attempt(program, {n: v for n, _, v, _ in U.Meaning.load(brief.reading).facts(order("York", 40, 2))}), (True, 42))
        self.assertEqual([w.task["own"] for w in self.mind.investigating() if not w.task["explore"]], [[(kind, program)]])
        lost = U.Meaning.learn([order(t, 7, 7) for t in towns])                                # nothing in it says how many crates there are
        self.assertIsNone(U.carried(SUM, U.Meaning.load(brief.reading), lost, [q for q, _ in later]))


class Replaced(ByHand):
    """A shorter rule explains everything as well as the one in service, and takes its place."""

    def setUp(self):
        super().setUp()
        self.examples = self.shown(lambda a, b: a + b, high=28)
        square = ("mul", B, B)
        self.kid, self.old = self.method(("add", SUM, ("quot", A, ("mul", ("mul", square, square), B))), self.examples, bits=40, price=40)
        self.same, self.other = self.served(self.kid, SAY(4, 9)), self.served(self.kid, SAY(29, 1))         # more than the sum where the second is 1, which no example has shown
        self.assertEqual([self.mind.view(r)["answer"] for r in (self.same, self.other)], ["13", "59"])

    def replaced(self, **record):
        self.method(SUM, self.examples, kid=self.kid, status="candidate", bits=20, passed=0, tested=0, surprise=0)
        self.turn("testing")
        now = self.mind.ability(self.kid)
        self.assertEqual((self.state.get("capability", self.old)["status"], unpack(now["program"])), ("replaced", substitute(SUM, self.names)))
        return now

    def test_what_it_answered_is_worked_out_again(self):
        now = self.replaced()
        view = self.mind.view(self.other)
        self.assertEqual((view["status"], view["verified"]), ("recheck", False))
        self.assertIn("A shorter rule that explains every known case has taken the place", view["note"])
        self.state.set("capability", now["id"], status="qualified", surprise=20, passed=6, tested=6)
        self.turn("rechecking")
        same, other = self.mind.view(self.same), self.mind.view(self.other)
        self.assertEqual((same["status"], same["answer"], other["status"], other["answer"]), ("delivered", "13", "delivered", "30"))
        self.assertIn("that a shorter one has since replaced", other["note"])
        self.assertNotIn("wrong", (same["note"] or "") + other["note"])

    def test_an_answer_it_shares_with_the_shorter_rule_loses_nothing(self):
        before, now = self.mind.view(self.same), self.replaced()
        self.state.set("capability", now["id"], status="provisional", surprise=0, passed=1, tested=2, evidence=21)       # little speaks for the new one yet
        self.turn("rechecking")
        after = self.mind.view(self.same)
        self.assertEqual([after[k] for k in ("status", "answer", "confidence", "verified", "note")], [before[k] for k in ("status", "answer", "confidence", "verified", "note")])


class Weak(ByHand):
    """Nothing explains every case. A rule with exceptions, or the commonest answer, is still better than silence, as long as it is called what it is."""

    RULE = ("choose", ("less", ("const", 30), SUM), ("const", 7), ("const", 4))
    weigh = staticmethod(lambda a, b: 7 if a + b > 30 else 4)

    def told(self, kid, text, right, answer=None):
        rid = self.served(kid, text)
        if self.state.get("request", rid)["status"] != "delivered":
            self.state.amend("request", rid, "need", settle=time.time())
            self.state.set("request", rid, status="open")
            self.turn("delivering")
        self.mind.report(rid, right, answer)
        self.turn("auditing", "testing")
        return rid

    def test_the_order_of_the_reports_does_not_decide_whether_a_rule_stays(self):
        """Four bad reports come first in one case and last in the other. What is known in the end is the same."""
        ends = []
        for order, more in ((1, 3), (-1, 6)):       # other requests the second time, since one whose right answer has been told is answered from memory and says nothing about the rule
            kid, c = self.method(self.RULE, self.shown(self.weigh, 14), passed=2, tested=2, bits=40)
            reports = [(SAY(a, a + more), False, "4" if 2 * a + more > 30 else "7") for a in (5, 9, 21, 26)] + [(SAY(a, a + more + 1), True, None) for a in range(7, 23)]
            for report in reports[::order]:
                self.told(kid, *report)
            now = self.state.get("capability", c)
            ends.append((now["status"], self.mind.record_of(now), self.mind.ability(kid)["id"] == c))
        self.assertEqual(ends, [("fallible", (18, 22), True)] * 2)

    def test_a_rule_that_explains_less_than_the_commonest_answer_gives_way_to_it(self):
        shown = [(q, "4" if i % 6 else "7") for i, (q, _) in enumerate(self.shown(self.weigh, 30))]
        kid, c = self.method(self.RULE, shown, passed=1, tested=1, bits=40)
        self.told(kid, SAY(28, 29), False, "4")
        self.assertEqual(self.state.get("capability", c)["status"], "withdrawn")
        guess = self.mind.ability(kid)
        self.assertEqual((guess["status"], unpack(guess["program"]), self.mind.record_of(guess)), ("fallible", ("const", 4), (26, 31)))
        self.assertTrue(self.mind.blind(guess))
        rid = self.asked(kid, SAY(3, 11), deadline=time.time() + 1)     # however often it was right, it is not given out as an answer to this request
        self.turn("reading", "delivering")
        view = self.mind.view(rid)
        self.assertEqual((view["status"], view["answer"], view["guess"], view["verified"]), ("waiting", None, "4", False))
        self.assertIn("The commonest answer so far is '4'. Going by the commonest of the others, 26 of the 31 known cases would have been guessed right", view["question"])
        self.state.amend("request", rid, "need", settle=time.time())    # unless the person asks for it
        self.state.set("request", rid, status="open")
        self.turn("delivering")
        view = self.mind.view(rid)
        self.assertEqual((view["answer"], view["basis"]["standing"], view["confidence"], view["verified"]), ("4", "guess", round(27 / 33, 3), False))
        self.assertIn("Only a guess", view["note"])
        self.assertFalse([x for x in pathway.finish(view).limitations if "worked out from examples" in x])

    def test_a_guess_is_no_surer_than_guessing_has_been(self):
        """The commonest answer is taken from the cases it is then judged by, so each case has to be guessed from the others."""
        rng, stated, true = random.Random(5), 0.0, 0.0
        for trial in range(60):
            bays = ["north", "south", "east", "west", "upper", "lower"][:rng.choice((3, 4, 6))]
            shown = [(q, rng.choice(bays)) for q, _ in self.shown(self.weigh, 24, seed=trial)]
            answer = Counter(a for _, a in shown).most_common(1)[0][0]
            c = {"form": U.freeze(U.R.Text()), "program": pack(("const", answer)), "how": ["approximation"], "bits": 8, "evidence": 60}
            c.update(self.mind.examine(c, [(q, (), a, "shown") for q, a in shown], [[True, answer, True, False, None, False]] * 24, [a for _, a in shown]))
            stated, true = stated + self.mind.rate({**c, "right": 0, "wrong": 0}), true + 1 / len(bays)
        self.assertLess(abs(stated / true - 1), 0.2, (stated, true))

    def test_a_guess_gives_way_to_any_rule_that_explains_every_case(self):
        """Even to one of 90 bits, where the guess and its two exceptions come to fewer than 30: the guess explains nothing."""
        shown = [(q, "7" if i in (3, 17) else "4") for i, (q, _) in enumerate(self.shown(self.weigh, 30))]
        first, second = (tuple(map(int, U.R.re.findall(r"\d+", shown[i][0]))) for i in (3, 17))
        kid, guess = self.method(("const", 4), shown, status="fallible", how=["approximation"], bits=8)
        pair = lambda t: ("both", ("same", A, ("const", t[0])), ("same", B, ("const", t[1])))
        exact = ("choose", pair(first), ("const", 7), ("choose", pair(second), ("const", 7), ("const", 4)))
        exact = self.method(exact, shown, status="candidate", kid=kid, bits=90, passed=0, tested=0, seen=0)[1]
        self.turn("testing")
        self.assertEqual([self.state.get("capability", c)["status"] for c in (guess, exact)], ["withdrawn", "provisional"])

    def test_a_rule_that_is_hardly_ever_right_is_withdrawn(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b), passed=2, tested=2)
        for more, standing in ((8, "fallible"), (16, "fallible"), (12, "withdrawn")):
            self.mind.learn_examples(kid, self.shown(lambda a, b: a * b, more, high=90, seed=more), "worked example")
            self.turn("auditing")
            self.assertEqual(self.state.get("capability", c)["status"], standing, self.mind.record_of(self.state.get("capability", c)))
        self.assertIsNone(self.mind.ability(kid))

    def test_a_weak_rule_is_not_lost_to_a_run_of_bad_luck(self):
        """Right in one case of five is worth mentioning. A rule that good is often seen with three right of nineteen."""
        kid, c = self.method(SUM, self.shown(lambda a, b: a + b, 20), status="fallible", passed=4, tested=16)
        for _ in range(3):
            self.mind.demote(self.state.get("capability", c), "contradicted by a reported outcome")
            self.state.set("capability", c, wrong=self.state.get("capability", c)["wrong"] + 3)
        self.assertEqual(self.mind.record_of(self.state.get("capability", c)), (4, 25))
        self.mind.demote(self.state.get("capability", c), "contradicted by a reported outcome")
        self.assertEqual((self.state.get("capability", c)["status"], self.mind.ability(kid)["id"]), ("fallible", c))

    def test_a_better_near_miss_is_considered_at_once_unless_someone_would_rather_wait(self):
        kid, c = self.method(SUM, self.shown(lambda a, b: min(a + b, 40), high=50), status="fallible", passed=1, tested=4)
        rid = self.asked(kid, SAY(3, 4))
        self.turn("reading")
        brief = self.mind.brief(kid)
        near = (0, substitute(CAPPED, self.names), 30.0, ("approximation",), 0.9, U.freeze(brief.goals[0][0]))
        out = {"found": [], "guesses": [], "nearly": [near], "lessons": [], "faults": [], "lacking": None, "partial": 0.9, "effort": {}, "goals": 1, "done": False, "cut": False, "seconds": 1.5}
        entered = lambda: self.state.count("capability", "kind=? AND status='candidate'", (kid,))
        self.mind.investigated(brief, "attempt", out)
        self.assertEqual(entered(), 0)                      # someone has half a minute left, and an exact rule may still turn up
        self.state.set("request", rid, status="waiting", deadline=time.time() - 5)
        self.mind.investigated(brief, "attempt", out)
        self.assertEqual(entered(), 1)

    def test_a_near_miss_is_examined_again_once_more_is_known(self):
        kid, _ = self.method(SUM, self.shown(lambda a, b: a + b), status="replaced")
        self.asked(kid, SAY(3, 4))
        self.turn("reading")
        brief = self.mind.brief(kid)
        near = (0, substitute(CAPPED, self.names), 30.0, ("approximation",), 0.9, U.freeze(brief.goals[0][0]))
        entered = lambda: self.state.count("capability", "kind=? AND status='candidate'", (kid,))
        self.mind.propose(brief, [near], "candidate")
        self.mind.propose(brief, [near], "candidate")
        self.assertEqual(entered(), 1)
        self.state.db.execute("UPDATE capability SET status='rejected', seen=? WHERE status='candidate'", (brief.latest,))
        self.mind.propose(brief, [near], "candidate")
        self.assertEqual(entered(), 0)                      # nothing has changed since it was examined
        self.mind.learn_examples(kid, [(SAY(80, 81), "90")], "worked example")
        self.turn("reading")
        self.mind.propose(self.mind.brief(kid), [near], "candidate")
        self.assertEqual(entered(), 1)


class Experience(ByHand):
    """What outcomes teach about how far evidence can be trusted."""

    def test_a_method_is_one_finding_however_often_it_served(self):
        near, far = trust.facts(20, 100, 18), trust.facts(20, 100, 18, strange=1.0)
        found = trust.findings([("m1", near, 1)] * 30 + [("m1", far, 0)] * 5 + [("m2", near, 0)])
        self.assertEqual(sorted((round(right, 2), round(weight, 2)) for _, right, weight in found), [(0.0, 1.0), (0.0, 1.0), (1.0, 1.0)])

    def test_what_an_earlier_version_learned_about_evidence_is_kept_and_its_idea_of_distance_is_not(self):
        """It used to subtract from the log odds, so a long record of ordinary answers could drown any warning."""
        self.state.memo("trust", [-0.4, 0.5, 0.9, -0.8, -0.5, -3.9])
        self.assertEqual(self.open().weights, [-0.4, 0.5, 0.9, -0.8, -0.5, *trust.START[5:]])

    def test_the_guesses_give_way_once_enough_methods_were_judged(self):
        """One rule that fails twelve times says a lot about that rule and little about evidence in general."""
        x = trust.facts(20, 100, 18)
        for i in range(12):
            self.state.add("trial", facts=x, right=0, request=f"r{i}", method="m0")
        before = list(self.mind.weights)
        self.mind.learn_trust()
        self.assertEqual(self.mind.weights, before)
        for m in range(1, trust.FEW):
            self.state.add("trial", facts=x, right=1, request=f"s{m}", method=f"m{m}")
        self.mind.learn_trust()
        self.assertNotEqual(self.mind.weights, before)
        self.assertGreater(trust.chance(self.mind.weights, x), 0.6)

    def test_a_misspelt_seed_is_an_error_and_not_a_blank_start(self):
        with patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_SEED": "sead.json.gz"}):
            state = State("another")
            self.addCleanup(state.close)
            with self.assertRaises(FileNotFoundError):
                state.endow()


class Older(ByHand):
    """A project that was begun by an earlier version, and one with a long history."""

    def test_methods_that_an_earlier_version_was_given_still_serve(self):
        """It kept the layout of the answer instead of its kind. Every new kind of request failed on it."""
        held = [{"form": ["Sequence", " ", ["Whole", "plain"], None, None], "kinds": {"v1": ["list", "int"]}, "program": ["reverse", ["var", "v1"]], "words": ["back"]},
                {"gives": "int", "kinds": {"v1": "int"}, "program": ["add", ["var", "v1"], ["const", 2]]}]
        self.state.memo("inherited", held)
        self.assertEqual([(kinds, gives) for kinds, gives, _ in self.mind.precedents("new", ["words"])], [({"v1": ("list", "int")}, ("list", "int")), ({"v1": "int"}, "int")])

    def test_the_judgement_in_use_is_read_once_and_a_new_one_at_once(self):
        self.assertIsNone(self.state.policy())
        for version in (1, 2):
            self.state.add("policy", version=version, body={"made": version}, status="active")
            self.assertEqual(self.state.policy()["body"], {"made": version})
            self.assertIs(self.state.policy(), self.state.policy())
        self.state.set("policy", 2, status="previous")
        self.assertEqual((self.state.policy()["version"], self.state.policy(2)["status"]), (1, "previous"))


class First(ByHand):
    """Someone's question comes before what EIC looks into by itself."""

    def search(self, kid, began, brief=True):
        w = Work("explore", kid, lambda out: None, {"do": "investigate"}, 10.0, brief=object() if brief else None)
        w.started = began
        self.mind.running[Future()] = w
        return w

    def test_searches_that_nobody_waits_for_make_way_one_for_one(self):
        for kid, left in (("mine", 60), ("old", -5)):
            self.state.add("request", text=kid, kind=kid, status="open", need={}, deadline=time.time() + left)
        waited, older, younger, answer = self.search("mine", 1.0), self.search("old", 2.0), self.search("older still", 3.0), self.search("old", 0.5, brief=False)
        over = lambda: [w.over for w in (waited, older, younger, answer)]
        self.mind.spare(0)
        self.assertEqual(over(), [False] * 4)
        for _ in range(3):                                                          # one is needed, and one is on its way already
            self.mind.spare(1)
            self.assertEqual(over(), [False, True, False, False])
        self.mind.spare(5)
        self.assertEqual(over(), [False, True, True, False])

    def test_a_search_that_someone_waits_for_and_that_finds_no_worker_gets_one(self):
        """New kinds of request waited up to ten seconds in a project with old ones still unsolved."""
        self.state.add("kind", id="mine", title="mine", words=[], gap=[])
        self.mind.learn_examples("mine", self.shown(lambda a, b: a + b), "worked example", withheld=False)
        self.state.add("request", text="mine", kind="mine", status="open", need={}, deadline=time.time() + 60)
        idle, orders = self.search("old", 2.0), []
        make = lambda: orders.append(1) or {"do": "investigate", "seconds": 1.0}
        self.mind.crew.place.return_value = None
        with patch.object(self.mind, "investigating", lambda: [Work("attempt", "mine", lambda out: None, make, 1.0, key="k", brief=object())]):
            self.mind.cycle()
        self.assertTrue(idle.over and idle.told)
        self.assertEqual(orders, [])                                                # an order for a worker is written once there is one


class Study(ByHand):
    """What EIC does for itself while nobody waits."""

    def setUp(self):
        super().setUp()
        self.mind.idle = 600

    def learn(self, count, kind=None):
        self.mind.take_lessons([(["want:int", "sign"], ["add"], "calculate")] * count, kind)

    def plan(self):
        return {w.action: w for w in self.mind.improving()}

    def judged(self, before, after, moved=True):
        """Take a new judgement in, with these results of the old and the new prices on the same goals."""
        asked = []
        self.mind.crew.submit = lambda task, *_, **__: asked.append((task, Future())) or asked[-1][1]
        made = {"policy": {"operations": "new", "approaches": "learned"}, "present": {"operations": "old", "approaches": "learned"}, "approaches": {"kinds": 3}, "moved": moved, "goals": [None] * 12}
        self.mind.fitted_policy(made)
        self.assertEqual([task["policy"]["approaches"] for task, _ in asked], ["learned", "learned"])        # examined before, so the same on both sides
        for (_, future), solved in zip(asked, (before, after)):
            self.mind.running.pop(future).finish([(i < solved, 0.1) for i in range(12)])
        return {r["status"]: r["body"]["operations"] for r in self.state.find("policy", order="version")}

    def test_practice_ends_once_more_of_it_adds_nothing(self):
        """An idle machine rests. A request solved meanwhile is still learned from, and a new part is worth practising with."""
        with patch("bridge.eic.mind.PRACTICE", 700):
            self.learn(500)
            self.assertEqual(set(self.plan()), {"practise"})
            self.learn(300)
            plan = self.plan()
            self.assertEqual((set(plan), len(plan["tune"].task["lessons"]), self.state.count("lesson")), ({"tune"}, 700, 700))
            self.judged(8, 9)
            self.assertEqual(self.plan(), {})
            self.learn(1, "a kind of request")
            tune = self.plan()["tune"]
            self.assertEqual((len(tune.task["lessons"]), tune.task["lessons"][-1][3]), (701, "a kind of request"))
            self.judged(9, 9)
            self.mind.compressed([("part1", ("x",), ("add", ("var", "x"), ("const", 1)), 9.0, 2, (("int",), "int"))])
            self.assertEqual(set(self.plan()), {"practise"})

    def test_prices_are_adopted_only_when_they_win(self):
        self.assertEqual(self.judged(8, 7), {"active": "old"})                              # the choice of approach is new all the same
        self.assertEqual(self.judged(8, 7, moved=False), {"active": "old", "rejected": "new"})
        self.assertEqual(self.judged(8, 9), {"previous": "old", "rejected": "new", "active": "new"})
        self.assertEqual(self.state.policy()["report"]["solved after"], 9)

    def test_a_refit_gives_both_sides_the_same_new_choice_of_approach(self):
        lessons = [(json.dumps(["want:int", f"sign {i % 2}"]), json.dumps(["add"]), ("calculate", "undo")[i % 2], f"kind {i}") for i in range(12)]
        task = {"lessons": lessons, "seed": 1, "exam": 2, "library": {}, "signatures": {}, "memory": []}
        first = JOBS["fit"](task)
        self.assertEqual((first["moved"], first["approaches"]["from"], first["present"]["operations"]["names"]), (True, "requests solved here", []))
        again = JOBS["fit"]({**task, "policy": first["policy"]})
        self.assertEqual((again["moved"], again["present"]), (False, first["policy"]))


if __name__ == "__main__":
    unittest.main()
