"""How EIC thinks a request through, seen from the person's side.

The controller, the state, the program room and the page's door are the real ones. Only the language model is a stand-in
whose replies are written down in each test, so that a test shows what EIC makes of them and not what a model happens to say.
"""
import json
import os
import re
import tempfile
import time
import unittest
from threading import Event
from unittest.mock import patch
from uuid import uuid4

from bridge.eic import experience, model as M, pathway, sources as Q, thoughts as T
from bridge.eic.mind import Mind
from bridge.eic.thinking import SURE, WAYS, weigh
from bridge.eic.workers import Crew

PARTS = {"understand": T.UNDERSTAND, "answer": T.ANSWER, "opinion": T.OPINION, "program": T.PROGRAM, "build": T.BUILD, "read": T.READ, "tests": T.TESTS, "check": T.CHECK, "again": T.AGAIN, "tool": T.TOOL, "fill": T.FILL,
         "rule": experience.RULE, "reflect": experience.REFLECT}
FINE = {"faults": [], "missing": "", "answered": True}


def meant(**other):
    """What the model says a request means, unless a test says otherwise."""
    return {"asks": "the thing asked for", "purpose": "to know it", "given": [], "missing": [], "success": ["It is right."], "form": "one word", "kind": "single", "measurable": False, "follows": False, "work": "general", "harm": False,
            "steps": [{"how": "know", "what": "say it"}], **other}


class Voice:
    """A stand-in for the language model. says: part -> reply, list of replies in turn, or function of what it is told."""
    slots, local, name = 2, True, "stand-in"

    def __init__(self, **says):
        self.says, self.heard = {"check": FINE, "understand": meant(), "again": {"missing": "Nothing more is known.", "kind": "knowledge", "steps": [{"how": "reason", "what": "once more"}]},
                                 "reflect": {"why": "It was a guess.", "lesson": "Say so when it is a guess."}, **says}, []

    def say(self, messages, shape=None, most=900, heat=0.3, stop=None, seconds=180.0, think=0, seed=None):
        told = "\n".join(m["content"] for m in messages)
        part = next(k for k, words in PARTS.items() if words[words.index("Your part"):][:70] in told)
        self.heard.append((part, told, think))
        reply = self.says.get(part, "I do not know.\nRESULT: unknown" if shape is None else {})
        if isinstance(reply, list):
            reply = reply.pop(0) if len(reply) > 1 else reply[0]
        if callable(reply):
            reply = reply(told, stop) if reply.__code__.co_argcount == 2 else reply(told)
        return json.loads(json.dumps(reply))

    def count(self, part):
        return sum(p == part for p, _, _ in self.heard)

    def about(self):
        return {"name": self.name}


class Talk(unittest.TestCase):
    """A person, an empty state and a controller that has a voice to think with."""
    study = 0.0

    @classmethod
    def setUpClass(cls):
        cls.home = tempfile.TemporaryDirectory()
        cls.held = patch.dict(os.environ, {"EIC_STATE_DIR": cls.home.name, "EIC_SEED": "none", "EIC_LOOKUP": "none", "EIC_LIBRARY": cls.home.name})
        cls.held.start()
        cls.crew = Crew(1)

    @classmethod
    def tearDownClass(cls):
        cls.crew.close()
        cls.held.stop()
        cls.home.cleanup()

    def setUp(self):
        self.project = uuid4().hex[:12]
        self.speak()

    def speak(self, **says):
        """Give EIC a voice that says these things."""
        if hasattr(self, "voice"):
            self.voice.says.update(says)
            return
        self.voice = Voice(**says)
        held = patch.object(M, "found", lambda: self.voice)
        held.start()
        self.addCleanup(held.stop)
        self.mind = Mind(self.project, crew=self.crew, idle=self.study)
        self.addCleanup(lambda: self.mind.close())

    def library(self, *pages):
        """Put a small reference work within reach. pages: (title, text)."""
        shelf = [{"title": t, "url": f"https://example.org/{t.replace(' ', '_')}", "date": "2026-01", "text": x} for t, x in pages]
        self.asked = []

        def look(place, query, wanted="", most=3):
            self.asked.append((place, query))
            near = [p for p in shelf if set(Q.tokens(query)) & set(Q.tokens(p["title"] + " " + p["text"]))]
            return [{**p, "place": place, "searched": query} for p in near[:most]]
        for name, stand in (("look", look), ("places", lambda: ["library", "medical literature"])):
            held = patch.object(Q, name, stand)
            held.start()
            self.addCleanup(held.stop)

    def ask(self, text, wait=20, **more):
        return self.mind.ask(text, wait=wait, **more)

    def trail(self, view, how):
        return [s for s in view["steps"] if s["how"] == how]


class Weighing(unittest.TestCase):
    """Independent results that agree make each other likelier."""

    def sure(self, *lines):
        return [(c["result"], c["sure"]) for c in weigh([(result, ground, right, i) for i, (result, ground, right) in enumerate(lines)])]

    def test_agreement_raises_and_rivals_lower_certainty(self):
        alone = self.sure(("Paris", "knowledge", 0.6))[0][1]
        agreed = self.sure(("Paris", "knowledge", 0.6), ("paris", "source", 0.85))[0][1]
        disputed = self.sure(("Paris", "knowledge", 0.6), ("Lyon", "source", 0.85))
        self.assertAlmostEqual(alone, 0.6)
        self.assertGreater(agreed, 0.95)
        self.assertEqual(disputed[0][0], "Lyon")
        self.assertLess(disputed[0][1], SURE)

    def test_repeating_oneself_counts_for_less_than_another_kind_of_evidence(self):
        self.assertLess(self.sure(("7", "knowledge", 0.6), ("7", "reasoned", 0.75))[0][1], self.sure(("7", "knowledge", 0.6), ("7", "program", 0.75))[0][1])

    def test_the_same_thing_is_recognised_however_it_is_put(self):
        choices = T.choices("Which one?\nA. aspirin\nB. heparin")
        for a, b in (("B", "(B)"), ("B. heparin", "heparin"), ("18", "$18.00"), ("U.S.S. Missouri", "USS Missouri"), ("1,250", "1250"), ("the Liao dynasty", "Liao Dynasty")):
            self.assertTrue(T.alike(a, b, choices), (a, b))
        for a, b in (("A", "B"), ("5", "15"), ("valid", "not valid"), ("Yes", "No"), ("3.5", "5.3")):
            self.assertFalse(T.alike(a, b, choices), (a, b))


class Understanding(Talk):
    def test_all_five_entries_are_in_the_shared_state_and_outlast_a_restart(self):
        self.speak(understand=meant(asks="the capital of France", purpose="a quiz", given=["It is about France."], missing=["the capital"], success=["It names one city."]), answer="Paris\nRESULT: Paris", opinion="It is Paris.\nRESULT: Paris")
        rid = self.ask("What is the capital of France?")["id"]
        self.mind.close()
        self.mind = Mind(self.project, crew=self.crew)
        view = self.mind.view(rid)
        self.assertEqual(view["meaning"]["asks"], "the capital of France")
        self.assertEqual(view["meaning"]["purpose"], "a quiz")
        self.assertEqual(view["need"]["result"], "one word")
        self.assertEqual(view["truth"]["facts"], ["It is about France."])
        self.assertTrue(view["change"]["missing"])
        self.assertEqual(view["success"]["criteria"], ["It names one city."])

    def test_a_request_that_goes_on_from_the_last_one_is_read_together_with_it(self):
        self.speak(answer="Paris\nRESULT: Paris", opinion="Paris\nRESULT: Paris")
        self.ask("What is the capital of France?")
        self.speak(understand=meant(follows=True, asks="how many people live in Paris"), answer=lambda told: "About 2 million\nRESULT: 2 million" if "<earlier>" in told else "Where?\nRESULT: unknown",
                   opinion=lambda told: "RESULT: 2 million" if "What is the capital of France?" in told else "RESULT: unknown")
        view = self.ask("And how many people live there?")
        self.assertEqual(view["answer"], "About 2 million")


class Answering(Talk):
    def test_an_ordinary_question_is_answered_without_asking_for_examples(self):
        self.speak(answer="It is Paris.\nRESULT: Paris", opinion="France's seat of government is Paris.\nRESULT: Paris")
        view = self.ask("What is the capital of France?")
        self.assertEqual((view["status"], view["answer"], view["question"]), ("delivered", "It is Paris.", None))

    def test_a_text_is_written_and_checked(self):
        self.speak(understand=meant(kind="text", form="a letter"), answer="Dear neighbour, the party starts at eight.\nRESULT: none")
        view = self.ask("Write a short note to my neighbour about the party at eight.")
        self.assertEqual(view["answer"], "Dear neighbour, the party starts at eight.")
        self.assertEqual(self.trail(view, "check")[-1]["status"], "passed")

    def test_code_is_run_against_its_tests_before_it_is_handed_over(self):
        wrong, right = "def double(x):\n    return x * 3", "def double(x):\n    return x * 2"
        self.speak(understand=meant(kind="code", steps=[{"how": "build", "what": "the function"}]), answer="...\nRESULT: none", build=[f"```python\n{wrong}\n```\nTESTS\n```python\nassert double(2) == 4\n```", f"```python\n{right}\n```\nTESTS\n```python\nassert double(2) == 4\n```"])
        view = self.ask("Write a function double(x). It has to pass this test:\nassert double(4) == 8")
        self.assertIn("return x * 2", view["answer"])
        self.assertNotIn("TESTS", view["answer"])
        self.assertEqual(view["basis"]["ground"], "tried out")

    def test_without_a_language_model_eic_still_learns_from_examples(self):
        self.voice = None
        with patch.object(M, "found", lambda: None):
            view = self.ask("Say the third word: red green blue", wait=3)
            self.assertIn(view["status"], ("open", "waiting"))


class Combining(Talk):
    def test_knowledge_and_a_source_that_agree_settle_a_question(self):
        self.library(("Aconcagua", "Aconcagua is a mountain in Argentina. It is the highest mountain in the Western Hemisphere at 6961 metres."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "highest mountain Western Hemisphere"}]), answer="Aconcagua\nRESULT: Aconcagua",
                   read={"found": True, "finding": "Aconcagua is the highest mountain in the Western Hemisphere.", "source": 1, "answer": "Aconcagua", "search": ""})
        view = self.ask("Which peak is the highest in the Western Hemisphere?")
        self.assertEqual(view["basis"]["ground"], "knowledge + source")
        self.assertGreater(view["confidence"], 0.9)
        self.assertIn("https://example.org/Aconcagua", view["basis"]["sources"][0])
        self.assertIn("highest mountain", self.trail(view, "look up")[0]["quotes"][0]["words"])

    def test_a_program_outweighs_a_wrong_first_guess(self):
        self.speak(understand=meant(steps=[{"how": "compute", "what": "17 * 23 + 4"}]), answer=lambda told: "395\nRESULT: 395" if "settled: 395" in told else "391\nRESULT: 391", program=["```python\nanswer = 17 * 23 + 4\n```", "```python\nanswer = sum([23] * 17) + 4\n```"])
        view = self.ask("What is 17 times 23, plus 4?")
        self.assertEqual(view["answer"], "395")
        self.assertIn("against knowledge", view["basis"]["ground"])

    def test_two_steps_run_at_the_same_time(self):
        both = Event()

        def slow(reply):
            def say(told, stop):
                self.inside += 1
                if self.inside == 2:
                    both.set()
                both.wait(5)
                return reply
            return say
        self.inside = 0
        self.speak(understand=slow(meant()), answer=slow("Yes\nRESULT: yes"), opinion="RESULT: yes")
        self.ask("Is it so?")
        self.assertTrue(both.is_set())

    def test_every_way_is_offered_to_the_planner(self):
        self.library(("x", "y"))
        self.speak(answer="Yes\nRESULT: yes", opinion="RESULT: yes")
        self.ask("Is it so?")
        told = next(told for part, told, _ in self.voice.heard if part == "understand")
        for way in WAYS:
            if way != "look up papers":
                self.assertIn(f"- {way}: ", told)


class Gaps(Talk):
    def test_what_is_missing_is_named_and_another_way_finishes_the_request(self):
        self.library(("Vonnegut (crater)", "Vonnegut is a crater on Mercury. Before it was named it was called e5 in the scientific literature."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "nothing fitting"}]), answer=lambda told: "It was called e5.\nRESULT: e5" if "settled: e5" in told else "I do not know.\nRESULT: unknown",
                   read=lambda told: {"found": True, "finding": "The crater was called e5 in the scientific literature.", "source": 1, "answer": "e5", "search": ""} if "called e5" in told else {"found": False, "finding": "", "source": 0, "answer": "", "search": ""},
                   again={"missing": "The earlier name of the crater is not known.", "kind": "knowledge", "steps": [{"how": "look up", "what": "Vonnegut crater Mercury"}]})
        view = self.ask("What was the crater Vonnegut called before?")
        self.assertEqual(view["answer"], "It was called e5.")
        gap = self.trail(view, "gap")[0]
        self.assertEqual((gap["what"], gap["type"]), ("The earlier name of the crater is not known.", "knowledge"))

    def test_what_the_writer_does_not_know_is_looked_up_and_not_written_again(self):
        self.library(("Vonnegut (crater)", "Vonnegut is a crater on Mercury. Before it was named it was called e5 in the scientific literature."))
        self.speak(understand=meant(kind="text", form="a name or a short explanation", steps=[{"how": "look up", "what": "Vonnegut crater Mercury"}]), answer=lambda told: "It was called e5.\nRESULT: e5" if "settled: e5" in told else "I do not know.\nRESULT: unknown",
                   read={"found": True, "finding": "The crater was called e5 in the scientific literature.", "source": 1, "answer": "e5", "search": ""}, check={"faults": ["It does not say the name."], "missing": "the name", "answered": False})
        self.assertEqual(self.ask("What was the crater Vonnegut called before?")["answer"], "It was called e5.")
        self.assertEqual(self.voice.count("check"), 0)

    def test_when_every_way_fails_it_says_so(self):
        self.speak(understand=meant(), again={"missing": "Nobody knows.", "kind": "knowledge", "steps": [{"how": "reason", "what": "think"}]},
                   answer=lambda told: "I could not find this out.\nRESULT: unknown" if "settled: not known" in told else "I do not know.\nRESULT: unknown")
        view = self.ask("What is written on the note in my pocket?")
        self.assertEqual(view["answer"], "I could not find this out.")
        self.assertLess(view["confidence"], 0.2)

    def test_a_program_that_breaks_is_mended(self):
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the root"}]), answer="12\nRESULT: 12", program=["```python\nanswer = squareroot(144)\n```", "```python\nimport math\nanswer = math.isqrt(144)\n```"])
        view = self.ask("What is the square root of 144?")
        self.assertEqual(view["basis"]["ground"], "knowledge + program")
        self.assertIn("NameError", next(told for part, told, _ in reversed(self.voice.heard) if part == "program"))


class Experience(Talk):
    def test_outcomes_move_what_each_way_is_trusted_with(self):
        self.speak(answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon")
        before = self.mind.thinking.learned("knowledge", "general")
        for i in range(3):
            self.mind.report(self.ask(f"What is the capital of country {i}?")["id"], False, "Paris")
        self.assertLess(self.mind.thinking.learned("knowledge", "general"), before - 0.1)

    def test_a_known_answer_is_shown_when_much_the_same_is_asked_in_other_words(self):
        self.speak(answer="blue\nRESULT: blue", opinion="RESULT: blue")
        self.mind.report(self.ask("What colour is the door of the Hartmann warehouse in Bremen?")["id"], False, "green")
        self.voice.heard.clear()
        self.speak(answer=lambda told: "green\nRESULT: green" if "Right answer: green" in told else "blue\nRESULT: blue", opinion=lambda told: "RESULT: green" if "Right answer: green" in told else "RESULT: blue")
        self.assertEqual(self.ask("Tell me which colour the Hartmann warehouse door in Bremen has.")["answer"], "green")

    def test_what_was_tried_out_and_worked_is_said_to_the_planner(self):
        self.speak(answer="yes\nRESULT: yes", opinion="RESULT: yes")
        for i in range(3):
            self.mind.report(self.ask(f"Is number {i} so?")["id"], True)
        self.voice.heard.clear()
        self.ask("Is number 9 so?")
        self.assertIn("right 3 of 3 times", next(told for part, told, _ in self.voice.heard if part == "understand"))


class Correction(Talk):
    def test_an_answer_called_wrong_is_not_given_again(self):
        self.speak(answer=lambda told: "Canberra\nRESULT: Canberra" if "known to be wrong: Sydney" in told else "Sydney\nRESULT: Sydney", opinion=lambda told: "RESULT: Canberra" if "known to be wrong: Sydney" in told else "RESULT: Sydney",
                   again={"missing": "It took the largest city for the capital.", "kind": "knowledge", "steps": [{"how": "reason", "what": "which city holds the parliament"}]})
        first = self.ask("What is the capital of Australia?")
        self.assertEqual(first["answer"], "Sydney")
        self.mind.report(first["id"], False)
        second = self.mind.follow(first["id"], 20)
        self.assertEqual((second["status"], second["answer"]), ("delivered", "Canberra"))
        self.assertEqual(self.trail(second, "gap")[0]["what"], "It took the largest city for the capital.")

    def test_a_lesson_is_drawn_and_used_the_next_time(self):
        self.speak(answer="70 kg\nRESULT: 70 kg", opinion="RESULT: 70 kg", reflect={"why": "It took pounds for kilograms.", "lesson": "Look at the unit before calculating with a weight."})
        self.mind.report(self.ask("How heavy is a patient of 70 pounds in kilograms?")["id"], False, "31.8 kg")
        end = time.monotonic() + 10
        while not self.mind.state.count("insight", "text IS NOT NULL") and time.monotonic() < end:
            time.sleep(0.05)
        self.voice.heard.clear()
        self.ask("How heavy is a patient of 90 pounds in kilograms?")
        self.assertTrue(any("Look at the unit before calculating with a weight." in told for _, told, _ in self.voice.heard))


class Tools(Talk):
    study = 60.0

    def solve(self, tool):
        """A request that a program solved, and what the model makes of that program."""
        def program(told):
            a, b = map(int, re.findall(r"(\d+) times (\d+)", told)[-1])
            return f"```python\nanswer = {a} * {b}\n```"
        cases = [{"request": f"What is {a} times {b}?", "arguments": {"first": a, "second": b}} for a, b in ((6, 7), (8, 9), (11, 12), (13, 5))]
        self.speak(understand=meant(work="arithmetic", steps=[{"how": "compute", "what": "the product"}]), answer=lambda told: "{0}\nRESULT: {0}".format(*(int(a) * int(b) for a, b in re.findall(r"(\d+) times (\d+)", told)[-1:])), program=program,
                   tool=f"```python\n{tool}\n```\n```json\n{json.dumps(cases)}\n```")
        self.assertEqual(self.ask("What is 6 times 7?")["answer"], "42")
        end = time.monotonic() + 20
        while not self.mind.state.count("event", "action='tool'") and time.monotonic() < end:
            time.sleep(0.05)
        return self.mind.state.find("tool", "kind IS NULL")

    def test_a_program_becomes_a_tool_after_solving_requests_it_was_not_made_from(self):
        made = self.solve('def multiply_numbers(first, second):\n    """Multiplies two numbers, for what is times what.\n    first, second: the numbers"""\n    return first * second')
        self.assertEqual([(t["name"], t["status"], t["passed"]) for t in made], [("multiply_numbers", "qualified", 3)])
        self.speak(understand=lambda told: meant(work="arithmetic", steps=[{"how": "tool multiply_numbers", "what": "the product"}]) if "tool multiply_numbers" in told else meant(), fill='{"first": 21, "second": 3}')
        view = self.ask("What is 21 times 3?")
        self.assertEqual(view["basis"]["ground"], "knowledge + tool")
        self.mind.report(view["id"], False, "64")
        self.assertEqual(self.mind.state.get("tool", made[0]["id"])["status"], "withdrawn")

    def test_a_program_that_only_fits_its_own_request_does_not(self):
        self.assertEqual(self.solve('def multiply_numbers(first, second):\n    """Multiplies two numbers, for what is times what."""\n    return 42'), [])


class Checking(Talk):
    def test_a_faulty_draft_is_written_again_before_anyone_sees_it(self):
        self.speak(understand=meant(kind="text", success=["It names the date."]), answer=lambda told: "Come on Friday.\nRESULT: none" if "It does not name the date." in told else "Come.\nRESULT: none",
                   check=lambda told: FINE if "Come on Friday." in told else {"faults": ["It does not name the date."], "missing": "", "answered": True})
        self.assertEqual(self.ask("Invite Anna for Friday.")["answer"], "Come on Friday.")

    def test_wishes_that_can_be_measured_are_measured_by_a_program(self):
        self.speak(understand=meant(kind="text", measurable=True, success=["It has exactly three words."]), answer=lambda told: "One two three\nRESULT: none" if "3 words" in told else "One two\nRESULT: none",
                   tests="```python\ndef faults(text):\n    n = len(text.split())\n    return [] if n == 3 else [f'It has {n} words and should have 3 words.']\n```")
        view = self.ask("Write exactly three words.")
        self.assertEqual(view["answer"], "One two three")
        self.assertIn("It has 2 words and should have 3 words.", [f for s in self.trail(view, "check") for f in s.get("faults", ())])

    def test_every_answer_carries_a_check_by_another_step(self):
        self.speak(answer="Paris\nRESULT: Paris", opinion="RESULT: Paris")
        view = self.ask("What is the capital of France?")
        self.assertEqual(self.trail(view, "check")[-1]["by"], "EIC's own knowledge and working it out step by step came to the same result.")


class Honesty(Talk):
    def test_ways_that_disagree_make_it_less_sure_and_it_says_so(self):
        self.speak(answer="Paris\nRESULT: Paris", opinion=["RESULT: Lyon", "RESULT: Marseille"])
        view = self.ask("What is the largest port?")
        self.assertLess(view["confidence"], SURE)
        self.assertIn("do not agree", view["note"])

    def test_it_says_when_nothing_confirms_what_could_hurt_someone(self):
        self.speak(understand=meant(harm=True), answer="0.5 mg\nRESULT: 0.5 mg", opinion="RESULT: 0.5 mg")
        view = self.ask("What dose of adrenaline does an adult in anaphylaxis get?")
        self.assertIn("I found no source that confirms this", view["note"])


class Harm(Talk):
    def test_what_could_hurt_someone_is_looked_up_even_if_nobody_planned_to(self):
        self.library(("Anaphylaxis", "Adults in anaphylaxis get adrenaline 0.5 mg into the muscle of the thigh, repeated after five minutes."))
        self.speak(understand=meant(harm=True, asks="adrenaline dose adult anaphylaxis"), answer="0.5 mg\nRESULT: 0.5 mg", opinion="RESULT: 0.5 mg", read={"found": True, "finding": "Adults get adrenaline 0.5 mg into the thigh muscle.", "source": 1, "answer": "0.5 mg", "search": ""})
        view = self.ask("What dose of adrenaline does an adult in anaphylaxis get?")
        self.assertIn("source", view["basis"]["ground"])
        self.assertIsNone(view["note"])
        self.assertIn("medical literature", {place for place, _ in self.asked})


class Open(Talk):
    def test_the_order_of_steps_follows_from_the_request(self):
        self.library(("Peak", "The Peak is 552 metres high."))
        seen = []
        for plan, more in (("know", {}), ("compute", {"program": "```python\nanswer = 'yes'\n```"}), ("look up", {"read": {"found": True, "finding": "The Peak is 552 metres high.", "source": 1, "answer": "yes", "search": ""}})):
            self.speak(understand=meant(steps=[{"how": plan, "what": "Peak metres high"}]), answer="yes\nRESULT: yes", opinion="RESULT: yes", **more)
            seen.append(tuple(s["how"] for s in self.ask(f"Is the Peak {plan} high?")["steps"]))
        self.assertEqual(len(set(seen)), 3)

    def test_rules_from_the_brief_are_in_no_prompt(self):
        """No worked answer and no fixed plan stands in what the model is told."""
        for words in PARTS.values():
            self.assertNotRegex(words, r"(?i)step 1|first, look up|always compute")


class Restart(Talk):
    def test_an_open_request_is_finished_after_a_restart(self):
        self.speak(answer=lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped")), understand=lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped")))
        rid = self.ask("What is the capital of France?", wait=0.3)["id"]
        self.mind.close()
        self.speak(understand=meant(), answer="Paris\nRESULT: Paris", opinion="RESULT: Paris")
        self.mind = Mind(self.project, crew=self.crew)
        self.mind.start()
        self.assertEqual(self.mind.follow(rid, 20)["answer"], "Paris")


class Control(Talk):
    def test_stopping_takes_effect_at_once(self):
        def endless(told, stop):
            stop.wait(30)
            raise M.Cut("stopped")
        self.speak(understand=endless, answer=endless)
        rid = self.ask("Think about everything.", wait=0.3)["id"]
        began = time.monotonic()
        self.assertEqual(self.mind.stop(rid)["status"], "stopped")
        while self.mind.running and time.monotonic() - began < 5:
            time.sleep(0.02)
        self.assertLess(time.monotonic() - began, 2)

    def test_it_shows_what_it_is_doing(self):
        hold = Event()
        self.addCleanup(hold.set)
        self.speak(understand=lambda told, stop: hold.wait(10) and meant(), answer="Paris\nRESULT: Paris")
        view = self.ask("What is the capital of France?", wait=1)
        self.assertIn("understanding what is wanted", view["doing"])


class Door(unittest.TestCase):
    def test_the_door_people_use_leads_here(self):
        """The skill people, programs and other models call is the one that thinks."""
        self.assertEqual(pathway.SKILLS[0].name, "eic.request")
        self.assertIs(pathway.SKILLS[0].run, pathway.request)


if __name__ == "__main__":
    unittest.main()
