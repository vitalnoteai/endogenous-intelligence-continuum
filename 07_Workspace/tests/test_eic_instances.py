"""Requests that show how something is done instead of saying it. The person writes a few cases and leaves the last one open."""
import re
import time
import unittest

from bridge.eic import thinking
from bridge.eic.instances import cases, controls, fits
from tests import test_eic_thinking as base

LISTS = "Find the rule and apply it.\nInput 1: [73, 98, 9, 33, 16]\nOutput 1: [16, 33, 9, 98, 73]\nInput 2: [98, 58, 61, 84]\nOutput 2: [84, 61, 58, 98]\nInput 3: [78, 98, 99, 1, 90]\nOutput 3: [90, 1, 99, 98, 78]\nInput 4: [41, 4, 3, 4]\nOutput 4: [4, 3, 4, 41]\n\n\nInput: [49, 88, 28]\nOutput:\n\n\nEnd with a line that holds only the answer."
NAMES = "Go on in the same way:\nDoe, John -> John Doe\nCurie, Marie -> Marie Curie\nLind, James -> James Lind\nSnow, John -> ?"
OPPOSITES = "What belongs here, in one word?\nhot -> cold\nbig -> small\nup -> down\nearly -> ?"
TURN = "```python\ndef solve(request):\n    last, first = request.split(', ')\n    return first + ' ' + last\n```"


def does(rule):
    """Whoever works out open cases by this rule, right or wrong."""
    return lambda told: {"rule": "This is how it goes.", "results": [rule(case) for case in re.findall(r"<open case[^>]*>\n(.*?)\n</open case>", told, re.S)]}


class Seeing(unittest.TestCase):
    """A program finds the examples by the way they are laid out, without knowing what they are about."""

    def test_examples_are_seen_in_whatever_way_they_are_written(self):
        for text, asked, first in (
                (LISTS, "[49, 88, 28]", ("[73, 98, 9, 33, 16]", "[16, 33, 9, 98, 73]")),
                (NAMES, "Snow, John", ("Doe, John", "John Doe")),
                ("1 -> 2, 2 -> 4, 3 -> 6, 5 -> ?", "5", ("1", "2")),
                ("[1, 2] → 3; [2, 5] → 7; [4, 4] →", "[4, 4]", ("[1, 2]", "3")),
                ("Q: What is 2+2? A: 4\nQ: What is 3+5? A: 8\nQ: What is 9+1? A:", "What is 9+1?", ("What is 2+2?", "4")),
                ("**Word:** cat\n**Plural:** cats\n\n**Word:** box\n**Plural:** boxes\n\n**Word:** baby\n**Plural:** ___", "baby", ("cat", "cats")),
                ("Find the rule.\n\nExample 1:\nInput:  0 2 2 0\nOutput: 2 2 0 0\n\nExample 2:\nInput:  0 0 5 0\nOutput: 0 5 0 0\n\nBelow is a test input. Predict the corresponding output by applying the rule you found.\n\nInput:\n0 7 0 0\n\nReply with it alone.", "0 7 0 0", ("0 2 2 0", "2 2 0 0")),
                ("Example 1:\nInput:\n1 2\n3 4\nOutput:\n4 3\n2 1\n\nExample 2:\nInput:\n5 6\n7 8\nOutput:\n8 7\n6 5\n\nTest:\nInput:\n1 1\n2 2\nOutput:\n", "1 1\n2 2", ("1 2\n3 4", "4 3\n2 1"))):
            with self.subTest(text[:40]):
                found = cases(text)
                self.assertEqual((found["asked"], found["examples"][0]), (asked, first))
                self.assertGreater(len(found["examples"]), 1)

    def test_what_the_person_says_about_the_examples_is_kept_apart_from_them(self):
        for text, said in ((OPPOSITES, "What belongs here, in one word?"), (NAMES, "Go on in the same way:"), (LISTS, "Find the rule and apply it.\nEnd with a line that holds only the answer."),
                           ("Give the plural in capitals.\n\n**Word:** cat\n**Plural:** CATS\n\n**Word:** box\n**Plural:** BOXES\n\n**Word:** baby\n**Plural:** ___\n\nNo other words, please.", "Give the plural in capitals.\nNo other words, please.")):
            with self.subTest(text[:40]):
                self.assertEqual(re.sub(r"[_ ]*\n[_\s]*", "\n", cases(text)["said"]), said)

    def test_with_every_turn_other_examples_run_along_as_controls(self):
        shown = {"examples": [(str(i), str(-i)) for i in range(9)], "asked": "9"}
        seen, first = controls(shown)
        self.assertEqual((len(seen), len(first)), (6, 3))
        self.assertFalse(set(first) & set(controls(shown, 1)[1]))
        self.assertEqual([len(controls({"examples": shown["examples"][:n]})[1]) for n in (2, 3, 4, 5, 8)], [1, 1, 1, 2, 2])

    def test_a_result_of_another_sort_than_every_example_is_none(self):
        lists, names = cases(LISTS)["examples"], cases(NAMES)["examples"]
        for result, examples, good in (("[28, 88, 49]", lists, True), ("sort ascending", lists, False), ("28, 88, 49", lists, False), ("[a, b]", lists, False), ("John Snow", names, True), ("(John)", names, True),
                                       ("12", [("a", "7"), ("b", "30")], True), ("twelve", [("a", "7"), ("b", "30")], False), ("-3", [("a", "7"), ("b", "30")], True), ("Perth", [], True)):
            with self.subTest(result):
                self.assertEqual(fits(result, examples), good)

    def test_what_only_looks_like_it_is_left_alone(self):
        for text in ("Patient: I have pain.\nDoctor: Where?\nPatient: In the chest.\nDoctor: Since when?\nPatient: An hour.", "Patient: Yes.\nNurse: Now?\nPatient: No.\nNurse: Later?\nPatient: Perhaps.\n\nWho speaks first?", "Name: Ada\nAge: 5\nName: Mary\nAge: 7\nWho is older?", "A) red\nB) green\nC) blue\nWhich one?",
                     "The reaction runs A -> B -> C. What limits it?", "x = 5\ny = 3\nx = 7\ny = ?", "How do I convert 5 mg to µg?"):
            with self.subTest(text[:40]):
                self.assertIsNone(cases(text))


class Shown(base.Talk):
    """What finds and tests rules goes to work on them, beside the language model and also without it."""

    def test_the_search_for_rules_answers_where_the_first_idea_is_wrong(self):
        self.speak(understand=base.meant(guess="sort ascending", odds={"guess": 0.23}), answer="I sort the list.\nRESULT: [28, 49, 88]", rule="No idea.\n```python\ndef solve(request):\n    return ''\n```", opinion="It is turned round.\nRESULT: [28, 88, 49]")
        view = self.ask(LISTS, wait=30)
        self.assertEqual((view["status"], view["basis"]["result"]), ("delivered", "[28, 88, 49]"))
        self.assertIn("a rule that EIC's own search found behind your examples and that explains all of them", view["basis"]["method"].lower().replace("eic", "EIC"))
        rule, = [s for s in self.trail(view, "rule") if s["status"] == "found"]
        self.assertEqual((rule["what"], rule["result"]), ("v1 in reverse", "[28, 88, 49]"))

    def test_a_program_written_from_the_examples_has_to_get_every_one_right(self):
        """Three examples are too few for the search, so the rule is written down and tried. One that misses an example says nothing."""
        self.speak(understand=base.meant(guess="Snow John", odds={"guess": 0.2}), answer="RESULT: Snow John", rule=["The words change places.\n```python\ndef solve(request):\n    return request\n```", "The words change places.\n" + TURN])
        view = self.ask(NAMES, wait=30)
        self.assertEqual((view["status"], view["basis"]["result"]), ("delivered", "John Snow"))
        self.assertIn("rule written", view["basis"]["ground"])
        told = [t for p, t, _ in self.voice.heard if p == "rule"]
        self.assertIn("Your program gave: Doe, John", told[1])
        self.assertNotIn("Snow", told[0])               # the open case is not shown to whoever writes the rule
        self.assertGreaterEqual(view["confidence"], thinking.SURE)

    def test_a_program_that_only_does_the_open_case_is_no_witness_against_the_examples(self):
        """The model had misread the request, two programs did what it had made of it, and together they outvoted the rule that explains all examples."""
        self.speak(understand=base.meant(guess="[28, 49, 88]", odds={"guess": 0.37}, steps=[{"how": "compute", "what": "sort the numbers in ascending order"}]), answer="They are sorted.\nRESULT: [28, 49, 88]", program="```python\nanswer = sorted([49, 88, 28])\n```",
                   opinion="RESULT: [28, 49, 88]", examples=does(lambda case: str(sorted(eval(case)))), rule="Each list is turned round.\n```python\nimport ast\n\ndef solve(request):\n    return str(ast.literal_eval(request)[::-1])\n```")
        view = self.ask(LISTS, wait=30)
        self.assertEqual((view["basis"]["result"], self.voice.count("program"), self.voice.count("opinion")), ("[28, 88, 49]", 0, 0))
        self.assertIn("rule written", view["basis"]["ground"])
        self.assertGreater(view["confidence"], 0.8)

    def test_a_reading_that_gets_right_what_it_was_not_told_is_believed(self):
        """No program can tell the opposite of a word. What shows that the request was understood is an example whose result stays hidden."""
        self.speak(understand=base.meant(guess="late", odds={"guess": 0.6}), answer="RESULT: late", rule="I cannot write that down.\n```python\ndef solve(request):\n    return ''\n```", examples=does({"hot": "cold", "big": "small", "up": "down", "early": "late"}.get))
        view = self.ask(OPPOSITES, wait=30)
        self.assertEqual((view["status"], view["basis"]["result"], self.voice.count("opinion"), self.voice.count("rule")), ("delivered", "late", 0, 0))
        self.assertIn("by example + untried", view["basis"]["ground"])
        self.assertGreaterEqual(view["confidence"], thinking.SURE)
        told, = [t for p, t, _ in self.voice.heard if p == "examples"]
        self.assertIn("What belongs here, in one word?", told)
        self.assertNotIn("down", told)                  # the known result stays hidden, and nothing says which of the two cases is the open one

    def test_a_reading_that_gets_an_example_wrong_counts_for_little(self):
        self.speak(understand=base.meant(guess="early early", odds={"guess": 0.9}), answer="It is said twice.\nRESULT: early early", rule="I cannot tell.\n```python\ndef solve(request):\n    return ''\n```", examples=does(lambda case: f"{case} {case}"))
        view = self.ask(OPPOSITES, wait=30)
        self.assertLess(view["confidence"], 0.35)
        self.assertEqual((view["answer"].split("\n")[0], view["note"]), ("Nothing that I tried confirms this. Take it as my best guess.", None))         # likelier wrong than right, and the answer says so first
        self.assertEqual([s["status"] for s in self.trail(view, "examples")][0], "failed")

    def test_what_was_read_wrong_in_a_hurry_is_thought_through_aloud(self):
        """The quick reading gets the known example wrong, and that says nothing against a slower one, which has to pass with other examples."""
        self.speak(understand=base.meant(guess="unknown"), answer="I do not know.\nRESULT: unknown", rule="I cannot tell.\n```python\ndef solve(request):\n    return ''\n```", examples=does(lambda case: f"{case} {case}"),
                   aloud=lambda told: does({"hot": "cold", "big": "small", "up": "down", "early": "late"}.get)(told) if "Reply in JSON" in told else "They are opposites.")
        view = self.ask(OPPOSITES, wait=30)
        self.assertEqual((view["basis"]["result"], [s["status"] for s in self.trail(view, "examples")]), ("late", ["failed", "found"]))
        quick, slow = next(t for p, t, _ in self.voice.heard if p == "examples"), next(t for p, t, _ in self.voice.heard if p == "aloud")
        self.assertNotIn("down", quick)
        self.assertNotIn("small", slow)

    def test_a_program_that_only_lists_the_examples_says_nothing(self):
        self.speak(understand=base.meant(guess="late", odds={"guess": 0.6}), answer="RESULT: late", rule="They are opposites.\n```python\ndef solve(request):\n    return {'hot': 'cold', 'big': 'small', 'up': 'down'}.get(request, request)\n```")
        view = self.ask(OPPOSITES, wait=30)
        self.assertNotEqual(view["basis"]["result"], "early")
        self.assertTrue(all(s["status"] == "failed" for s in self.trail(view, "rule") if "opposites" in (s["what"] or "")))

    def test_nobody_is_asked_about_this_work_and_nobody_sees_it_as_a_request(self):
        self.speak(understand=base.meant(), answer="RESULT: John Snow", rule="I cannot tell.\n```python\ndef solve(request):\n    return ''\n```", opinion="RESULT: John Snow")
        view = self.ask(NAMES, wait=30)
        self.assertEqual((view["status"], view["basis"]["result"], view["question"]), ("delivered", "John Snow", None))
        self.assertEqual([r["text"] for r in self.mind.recent()], [NAMES])
        self.assertEqual(self.mind.overview()["requests"], {"open": 0, "waiting": 0, "delivered": 1, "confirmed": 0, "refuted": 0, "recheck": 0, "stopped": 0})
        self.assertFalse(self.mind.state.count("question"))
        self.assertEqual(self.mind.state.count("request", "status IN ('open','waiting')"), 0)               # and nothing of it goes on when the answer is there

    def test_a_request_with_examples_of_its_own_does_not_go_on_from_the_last_one(self):
        """They say "in the same way", and mean the lines above and not what was talked about before."""
        self.speak(understand=base.meant(follows=True), answer="RESULT: John Snow", examples=does(lambda case: " ".join(reversed(case.split(", ")))))
        self.ask("What is the capital of Australia?")
        before = self.voice.count("answer")
        view = self.ask(NAMES, wait=30)
        self.assertEqual((view["basis"]["result"], self.voice.count("answer") - before), ("John Snow", 1))          # its first answer is kept

    def test_the_commonest_result_is_no_rule(self):
        self.speak(understand=base.meant(guess="7", odds={"guess": 0.3}), answer="RESULT: 7", rule="I cannot tell.\n```python\ndef solve(request):\n    return ''\n```")
        view = self.ask("k -> 3\nzz -> 3\nhh -> 3\nq -> 9\nmm -> 3\nab -> 4\nw -> ?", wait=40)
        self.assertFalse([s for s in self.trail(view, "rule") if s["status"] == "found"])

    def test_a_vague_first_thought_does_not_hold_up_a_rule_that_was_found(self):
        self.speak(understand=base.meant(guess="1.3", odds={"guess": 0.22}), answer=lambda told, stop: stop.wait(20) and "" if "settled" not in told else "It is 2.\nRESULT: 2")
        view = self.ask("HR 120, SBP 80 -> 1.5\nHR 90, SBP 120 -> 0.75\nHR 110, SBP 100 -> 1.1\nHR 96, SBP 128 -> 0.75\nHR 130, SBP 65 -> ?", wait=15)
        self.assertEqual((view["status"], view["answer"], self.voice.count("examples"), self.voice.count("rule")), ("delivered", "It is 2.", 0, 0))

    def test_what_became_of_the_answer_is_one_more_example_of_the_rule(self):
        self.speak(understand=base.meant(guess="sort ascending"), answer="RESULT: [28, 88, 49]")
        view = self.ask(LISTS, wait=30)
        self.mind.report(view["id"], True)
        inner = self.mind.state.get("request", self.mind.state.get("request", view["id"])["need"]["shown"]["request"])
        self.assertIn(("[49, 88, 28]", "[28, 88, 49]"), [(e["question"], e["answer"]) for e in self.mind.state.examples(inner["kind"])])


class Alone(base.Talk):
    """The same without a language model: the older parts of EIC answer what they can by themselves."""

    def speak(self, **says):
        held = base.patch.object(base.M, "found", lambda: None)
        held.start()
        self.addCleanup(held.stop)
        self.mind = base.Mind(self.project, crew=self.crew, idle=self.study)
        self.addCleanup(lambda: self.mind.close())

    def test_a_request_that_shows_its_rule_is_answered_by_the_search_alone(self):
        began = time.monotonic()
        view = self.ask(LISTS, wait=30)
        self.assertEqual((view["status"], view["answer"], view["basis"]["sources"]), ("delivered", "[28, 88, 49]", ["Your examples"]))
        self.assertLess(time.monotonic() - began, 20)
        self.assertGreater(view["confidence"], 0.8)
        self.assertIsNone(view["note"])
        view = self.ask(NAMES, wait=10)
        self.assertEqual((view["status"], view["answer"]), ("waiting", None))
        self.assertIn("Please show me", view["question"])


if __name__ == "__main__":
    unittest.main()
