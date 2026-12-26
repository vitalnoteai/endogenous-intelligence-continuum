"""How EIC thinks a request through, seen from the person's side.

The controller, the state, the program room and the page's door are the real ones. Only the language model is a stand-in
whose replies are written down in each test, so that a test shows what EIC makes of them and not what a model happens to say.
"""
import json
import os
import random
import re
import subprocess
import tempfile
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from math import log
from pathlib import Path
from threading import Event, Thread
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import numpy as np

from bridge.eic import experience, mechanisms, model as M, pathway, place as H, sources as Q, thinking, thoughts as T, worlds as W
from bridge.eic.mind import Mind
from bridge.eic.state import unfinished
from bridge.eic.thinking import SURE, WAYS, gain, weigh
from bridge.eic.workers import Crew

PARTS = {"understand": T.UNDERSTAND, "answer": T.ANSWER, "program": T.PROGRAM, "build": T.BUILD, "read": T.READ, "check": T.CHECK, "again": T.AGAIN, "tool": T.TOOL, "fill": T.FILL, "prove": T.PROVE, "examples": T.EXAMPLES, "aloud": T.ALOUD, "note": T.NOTE, "page": T.ON_PAGE, "unsure": T.UNSURE, "order": T.WANTS, "lacking": T.LACKING, "limits": T.LIMITS, "counted": T.COUNTED, "derive": T.DERIVE,
         "act": H.ACT, "handover": H.HANDOVER, "verdict": H.VERDICT, "stitch": T.STITCH[:42], "rule": experience.RULE, "reflect": experience.REFLECT, "values": experience.VALUES[:62], "apart": experience.APART[:62], "explain": experience.EXPLAIN[:62]}
SAME = {}               # parts that are one and the same person: {name in PARTS: whose reply it is}
FINE = {"points": [], "faults": [], "missing": "", "answered": True}


def call(command, say="", seconds=None, name="bash"):
    """A reply that calls for a command, as the model's server hands it on."""
    reply = M.Said(say)
    reply.calls = [{"name": name, "arguments": command if command is None else {"command": command, **({"seconds": seconds} if seconds else {})}}]
    return reply


def meant(steps=(), kind="single", **other):
    """What the model says a request means, unless a test says otherwise. steps: the ways it holds to be open, as EIC writes them down."""
    look = next((s for s in steps if s["how"].startswith("look up")), {"how": "", "what": ""})
    return {"asks": "the thing asked for", "purpose": "to know it", "missing": "", "wishes": [1], "form": "one word", "kind": {"single": "result"}.get(kind, kind), "measurable": False, "follows": False, "work": "general", "harm": False, "abstain": False, "guess": "", "odds": {},
            "program": any(s["how"] == "compute" for s in steps), "search": look["what"], "shelf": {"look up medicine": "medicine", "look up papers": "papers"}.get(look["how"], "general"), **other}


def printed(*pages):
    """A document of several pages, as the bytes of a PDF file."""
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % (4 + 2 * i) for i in range(len(pages))) + b"] /Count %d >>" % len(pages), b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, text in enumerate(pages):
        lines = b"".join(b"(" + line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)").encode("latin-1") + b") Tj 0 -14 Td " for line in text.split("\n"))
        stream = b"BT /F1 11 Tf 50 780 Td " + lines + b"ET"
        objects += [b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] /Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>" % (5 + 2 * i), b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream"]
    out, at = b"%PDF-1.4\n", []
    for n, body in enumerate(objects, 1):
        at.append(len(out))
        out += b"%d 0 obj\n" % n + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1) + b"".join(b"%010d 00000 n \n" % a for a in at)
    return out + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)


def held(text, words, chance):
    """A reply in which the model held these words with this chance, and all others firmly."""
    before, after = text.split(words, 1)
    out = M.Said(text)
    out.pieces = [(before, 0.0), (words, log(chance)), (after, 0.0)]
    return out


class Voice:
    """A stand-in for the language model. says: part -> reply, list of replies in turn, or function of what it is told."""
    slots, local, name = 2, True, "stand-in"

    def __init__(self, **says):
        self.says, self.heard = {"examples": lambda told: {"rule": "I cannot tell.", "results": ["?"] * told.count("<open case")}, "aloud": lambda told: self.says["examples"](told) if "Reply in JSON" in told else "Let me see.", "check": FINE, "understand": meant(), "prove": "```python\ndef holds(result):\n    return None\n```", "again": {"missing": "Nothing more is known.", "kind": "knowledge", "steps": [{"how": "reason", "what": "once more"}]},
                                 "reflect": {"why": "It was a guess.", "lesson": "Say so when it is a guess."}, **says}, []
        self.begun, self.due, self.hold, self.until = {}, {}, {}, {}                # the words each part had to begin its last reply with, when it had to be over, and who says that it has to wait
        self.most = {}                              # how long the last reply of each part might grow
        self.speaking = set()

    def say(self, messages, shape=None, most=900, heat=0.3, stop=None, seconds=180.0, think=0, seed=None, odds=None, until=None, soon=None, begin="", due=None, hold=None, tools=None):
        if not isinstance(most, int):
            raise TypeError(f"the model server counts in whole numbers and was sent {most!r:.60}")
        told = "\n".join(m["content"] + "".join(f"\n$ {json.loads(c['function']['arguments'])['command']}" for c in m.get("tool_calls") or ()) for m in messages)          # a call reads as a line at a terminal
        if told.endswith(T.BARE):
            return self.says.get("bare", "none")
        part = next((k for k, words in PARTS.items() if words[max(0, words.find("Your part")):][:70] in told), "answer" if seed is None else "opinion")          # whoever is told nothing but the request answers it, or answers it once more
        part = SAME.get(part, part)
        self.heard.append((part, told, think))
        self.begun[part], self.due[part], self.hold[part], self.until[part], self.most[part] = begin, due, hold, until, most
        self.offered, self.sent = {**getattr(self, "offered", {}), part: tools}, {**getattr(self, "sent", {}), part: messages}
        self.speaking.add(stop)
        reply = self.says.get(part, "I do not know.\nRESULT: unknown" if shape is None else {})
        if isinstance(reply, list):
            reply = reply.pop(0) if len(reply) > 1 else reply[0]
        try:
            if callable(reply):
                reply = reply(told, stop) if reply.__code__.co_argcount == 2 else reply(told)
        finally:
            self.speaking.discard(stop)
        return reply if isinstance(reply, M.Said) else json.loads(json.dumps(reply))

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

    def library(self, *pages, plain=True):
        """Put a small reference work within reach. pages: (title, text). plain: do the words of the request itself lead there?"""
        shelf = [{"title": t, "url": f"https://example.org/{t.replace(' ', '_')}", "date": "2026-01", "text": x} for t, x in pages]
        self.asked = []

        def look(place, query, wanted="", most=3):
            self.asked.append((place, query))
            near = [p for p in shelf if set(Q.tokens(query)) & set(Q.tokens(p["title"] + " " + p["text"]))]
            return [{**p, "place": place, "searched": query} for p in near[:most]]
        for name, stand in (("look", look), ("places", lambda: ["library", "medical literature"]), ("glance", lambda text: {"pages": look("library", text) if plain else []})):
            held = patch.object(Q, name, stand)
            held.start()
            self.addCleanup(held.stop)

    def ask(self, text, wait=20, **more):
        return self.mind.ask(text, wait=wait, **more)

    def trail(self, view, how):
        return [s for s in view["steps"] if s["how"] == how]

    def settle(self, enough, seconds=40):             # a machine that is busy with something else takes its time
        end = time.monotonic() + seconds
        while not enough() and time.monotonic() < end:
            time.sleep(0.05)
        self.assertTrue(enough())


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

    def test_a_finding_against_a_result_never_makes_it_more_certain(self):
        """Asked whether a baseball player can have earned a red card, EIC wrote "yes" without holding it firmly, and its second opinion guessed "no". That made the "yes" 81 in 100, and it went out."""
        doubtful, guessed = thinking.GROUNDS["doubtful knowledge"], thinking.GROUNDS["guesswork"]
        self.assertAlmostEqual(self.sure(("Yes", "doubtful knowledge", doubtful))[0][1], 0.5)                 # with two answers to choose from, nobody is wrong more often than a coin
        two = dict(self.sure(("Yes", "doubtful knowledge", doubtful), ("No", "guesswork", guessed)))
        self.assertLess(two["Yes"], thinking.FAIR)
        self.assertAlmostEqual(two["Yes"], two["No"])
        self.assertAlmostEqual(dict(self.sure(("Paris", "source", 0.85), ("Lyon", "guesswork", guessed)))["Paris"], 0.85)        # a voice that differs clears nobody
        self.assertLess(self.sure(("Paris", "knowledge", 0.78), ("Lyon", "program", 0.78))[0][1], thinking.FAIR)
        refuted = dict(self.sure(("Yes", "program", 0.6), ("No", "guesswork", 0.5), ("No", "tested", 0.2)))        # what a test found out about the other answer stays
        self.assertGreater(refuted["Yes"], 0.8)

    def test_a_reading_that_wanders_is_no_reading(self):
        """What is the power of this engine? EIC's own answer said 600, its second opinion 450, twice, and the page about the engine 550. The two that agreed outvoted the page, and 450 went out.
        Of 57 questions that the model had answered twice, the first answer was right 35 times of 45 where the two were the same, and once in 12 where they differed."""
        seen = dict(self.sure(("600", "knowledge", 0.78), ("450", "reasoned", 0.75), ("450", "doubtful knowledge", 0.45), ("550", "source", 0.85)))
        self.assertEqual(max(seen, key=seen.get), "550")
        self.assertGreater(seen["550"], 0.75)
        differ = dict(self.sure(("Paris", "knowledge", 0.78), ("Lyon", "reasoned", 0.75)))
        self.assertEqual([round(differ[k], 6) for k in ("Paris", "Lyon")], [thinking.GROUNDS["guesswork"]] * 2)
        agreed = self.sure(("Paris", "knowledge", 0.78), ("Paris", "reasoned", 0.75))[0][1]
        self.assertTrue(0.78 < agreed < 0.85, agreed)                  # one witness heard twice. 34 of 42 such answers were right
        self.assertGreater(self.sure(("Paris", "knowledge", 0.78), ("Paris", "program", 0.75))[0][1], 0.95)        # another kind of evidence is a second witness
        self.assertGreater(dict(self.sure(("7", "knowledge", 0.6), ("8", "sure thought", 0.5)))["7"], 0.5)           # a first thought that differs says nothing against an answer: such answers were right as often as the others
        self.assertGreater(gain([("Paris", "knowledge", 0.78, 1)], "reasoned", 0.75), 0.02)                          # so asking again is worth something: it shows whether the reading holds
        self.assertLess(gain([("Paris", "knowledge", 0.78, 1), ("Lyon", "reasoned", 0.75, 2)], "thought", 0.75), 0.02)     # and once it wanders, asking a third time is worth next to nothing
        self.assertGreater(gain([("Paris", "knowledge", 0.78, 1), ("Lyon", "reasoned", 0.75, 2)], "source", 0.85), 0.5)

    def test_repeating_oneself_counts_for_less_than_another_kind_of_evidence(self):
        self.assertLess(self.sure(("7", "knowledge", 0.6), ("7", "reasoned", 0.75))[0][1], self.sure(("7", "knowledge", 0.6), ("7", "program", 0.75))[0][1])

    def test_agreement_never_speaks_against_a_result(self):
        self.assertAlmostEqual(self.sure(("7", "knowledge", 0.6), ("7", "vague thought", 0.3))[0][1], 0.6)

    def test_where_there_are_two_answers_to_choose_from_agreeing_proves_less(self):
        """Two who are both wrong about yes or no always say the same."""
        few, many = self.sure(("Yes", "knowledge", 0.6), ("yes", "program", 0.65))[0][1], self.sure(("Rome", "knowledge", 0.6), ("Rome", "program", 0.65))[0][1]
        self.assertLess(few, SURE)
        self.assertGreater(many, SURE)
        self.assertEqual(T.choices("Is it valid?\nOptions:\n- valid \n- invalid\n"), {"1": "valid", "2": "invalid"})

    def test_a_test_that_could_not_change_the_result_still_has_a_worth(self):
        """One program's result is not certain. EIC used to stop there, since a second opinion could not outvote it."""
        known = [("42", "program", 0.75, 1)]
        for ground in ("reasoned", "program", "tested", "thought"):
            self.assertGreater(gain(known, ground, thinking.GROUNDS[ground]), 0.03, ground)
        sure = [("42", "program", 0.75, 1), ("42", "program", 0.75, 2)]
        self.assertLess(gain(sure, "reasoned", 0.65), 0.002)

    def test_the_same_thing_is_recognised_however_it_is_put(self):
        choices = T.choices("Which one?\nA. aspirin\nB. heparin")
        for a, b in (("B", "(B)"), ("B. heparin", "heparin"), ("18", "$18.00"), ("U.S.S. Missouri", "USS Missouri"), ("1,250", "1250"), ("the Liao dynasty", "Liao Dynasty")):
            self.assertTrue(T.alike(a, b, choices), (a, b))
        for a, b in (("A", "B"), ("5", "15"), ("valid", "not valid"), ("Yes", "No"), ("3.5", "5.3")):
            self.assertFalse(T.alike(a, b, choices), (a, b))

    def test_a_list_with_an_entry_missing_or_elsewhere_is_another_result(self):
        """Of seventeen words that were to be sorted one was missing. The program had them all, and EIC took both for the same and was 98% sure of the list that was wrong."""
        whole = "authenticate have libya metal nitric petition pro wigwam"
        for a, b in ((whole, whole.replace("authenticate ", "")), (whole, whole.replace("metal nitric", "nitric metal")), (", ".join(whole.split()), ", ".join(whole.split()[1:])), ("red, blue, green", "blue, red, green"), ("fill A, pour A->B, empty B", "fill A, empty B, pour A->B")):
            self.assertFalse(T.alike(a, b), (a, b))
        for a, b in ((whole, ", ".join(whole.split())), (whole, "\n".join(whole.split())), ("red, blue and green", "red, blue, green"), ("Islamia College of Science and Commerce", "Islamia College of Science and Commerce, Srinagar"), ("Carlo Rovelli", "Rovelli"),
                     ("the fourth hour of the TODAY Show", "fourth hour of Today Show"), ("France and Italy", "Italy, France"), ("Berlin", "Berlin, Prussia, Germany"),
                     ("5.00 2.44 3.56\n1.33 5.00 3.33", "[[5.0, 2.44, 3.56], [1.33, 5.0, 3.33]]"), ("1 2 3\n4 5 6\n7 8 9", "[[1, 2, 3], [4, 5, 6], [7, 8, 9]]")):
            self.assertTrue(T.alike(a, b), (a, b))


class Understanding(Talk):
    def test_all_five_entries_are_in_the_shared_state_and_outlast_a_restart(self):
        self.speak(understand=meant(asks="the capital of France", purpose="a quiz", missing="the capital", wishes=[2]), answer="Paris\nRESULT: Paris", opinion="It is Paris.\nRESULT: Paris")
        rid = self.ask("I am learning about France. What is its capital?")["id"]
        self.mind.close()
        self.mind = Mind(self.project, crew=self.crew)
        view = self.mind.view(rid)
        self.assertEqual(view["meaning"]["asks"], "the capital of France")
        self.assertEqual(view["meaning"]["purpose"], "a quiz")
        self.assertEqual(view["need"]["result"], "one word")
        self.assertEqual(view["truth"]["facts"], ["I am learning about France."])
        self.assertEqual(view["truth"]["still unknown"], ["the capital"])
        self.assertTrue(view["change"]["missing"])
        self.assertEqual(view["success"]["criteria"], ["What is its capital?"])

    def test_every_wish_is_kept_in_the_words_of_the_person(self):
        self.speak(understand=meant(kind="text", wishes=[1, 2, 4]), answer="Come on Friday.\nRESULT: none")
        view = self.ask("Invite Anna. Avoid commas in it. My sister is called Anna.\nBegin with her name.")
        self.assertEqual(view["success"]["criteria"], ["Invite Anna.", "Avoid commas in it.", "Begin with her name."])

    def test_a_request_that_goes_on_from_the_last_one_is_read_together_with_it(self):
        self.speak(answer="Paris\nRESULT: Paris", opinion="Paris\nRESULT: Paris")
        self.ask("What is the capital of France?")
        self.speak(understand=meant(follows=True, asks="how many people live in Paris"), answer=lambda told: "About 2 million\nRESULT: 2 million" if "What is the capital of France?" in told else "Where?\nRESULT: unknown",
                   opinion=lambda told: "RESULT: 2 million" if "What is the capital of France?" in told else "RESULT: unknown")
        view = self.ask("And how many people live there?")
        self.assertEqual(view["answer"], "About 2 million")


class Answering(Talk):
    def test_an_ordinary_question_is_answered_without_asking_for_examples(self):
        self.speak(answer="It is Paris.\nRESULT: Paris", opinion="France's seat of government is Paris.\nRESULT: Paris")
        view = self.ask("What is the capital of France?")
        self.assertEqual((view["status"], view["answer"], view["question"]), ("delivered", "It is Paris.", None))

    def test_what_is_not_among_the_choices_is_no_evidence(self):
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the day"}]), answer="It is Monday.\nRESULT: B", opinion="RESULT: Monday", program=["```python\nanswer = 'Sunda' + 'y'\n```", "```python\nanswer = 'Sun' + 'day'\n```"])
        view = self.ask("Which day is it?\n(A) Friday\n(B) Monday")
        self.assertEqual(view["answer"], "It is Monday.")
        self.assertNotIn("program", view["basis"]["ground"])

    def test_a_list_that_the_question_is_asked_about_is_not_what_to_choose_from(self):
        self.speak(understand=meant(steps=[{"how": "reason", "what": "whether it follows"}]), answer="It does not follow.\nRESULT: No", opinion="RESULT: No", program="```python\nanswer = 'N' + 'o'\n```")
        view = self.ask("Consider these statements:\n1. All herons are birds\n2. Some birds are not waders\n\nDoes it follow that some herons are not waders?\n(Answer Yes or No)")
        self.assertEqual((view["status"], view["answer"], view["basis"]["result"]), ("delivered", "No", "No"))          # two statements and a question after them: nobody chooses between the statements
        self.assertGreater(view["confidence"], 0.5)
        self.assertEqual(T.offers("Which drug thins the blood?\nA. Aspirin\nB. Heparin\nAnswer with the letter."), {"a": "Aspirin", "b": "Heparin"})          # choices, and one closing line on how to answer
        self.assertEqual(T.offers("My findings:\n1. Fever\n2. Rash\nWhat could it be?"), {})

    def test_a_list_that_no_result_is_among_was_never_the_choices(self):
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the bags used"}]), answer="They used 50 bags.\nRESULT: 50", opinion="RESULT: 50", program="```python\nanswer = 12 + 30 + 8\n```")
        view = self.ask("How many bags did the three wards use together?\n1. 12 bags\n2. 30 bags\n3. 8 bags")
        self.assertEqual((view["status"], view["answer"], view["basis"]["result"]), ("delivered", "They used 50 bags.", "50"))          # the request ends with its list, and still it is what to add up
        self.assertIn("program", view["basis"]["ground"])

    def test_a_thought_that_comes_out_as_a_program_is_run(self):
        self.speak(answer=lambda told: "It is 42.\nRESULT: 42" if "settled" in told else "I do not know.\nRESULT: unknown", opinion="<function-call>\ndef solve():\n    return 6 * 7\nprint(solve())\n</function-call>")
        view = self.ask("What is six times seven?")
        self.assertEqual(view["answer"], "It is 42.")
        self.assertIn("program", view["basis"]["ground"])

    def test_a_result_of_several_lines_is_handed_over_whole(self):
        """EIC's program had solved the grid, and the person got its last row."""
        grid = "1 2 3\n3 1 2\n2 3 1"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the grid"}]), opinion="RESULT: unknown", program="```python\nrows = [[1, 2, 3], [3, 1, 2], [2, 3, 1]]\nfor row in rows:\n    print(*row)\n```",
                   answer=lambda told: f"Answer:\n{grid}" if f"settled: {grid}\nAll 3 lines of it belong to the answer" in told else "I do not know.\nRESULT: unknown")
        view = self.ask("Fill in the grid.\n1 _ 3\n_ 1 _\n2 _ 1")
        self.assertEqual(view["answer"], f"Answer:\n{grid}")
        self.assertIn("program", view["basis"]["ground"])
        self.assertEqual([T.result_of(x)[1] for x in (f"So it is this.\n\nAnswer:\n{grid}", f"**Answer:**\n```\n{grid}\n```", f"Answer:\n{grid}\nEvery row holds each number once, and so does every column of it.", "Answer:\n\nParis")], [grid, grid, None, "Paris"])
        self.assertTrue(T.alike("1 2 3 / 3 1 2 / 2 3 1", grid))
        self.assertFalse(T.alike("1 2 3 / 3 1 2 / 2 1 3", grid))
        self.assertEqual([T.printed({"end": x}) for x in ("try 1\ntry 2\nAnswer: 2\n", "\n".join(map(str, range(99))), "a b\nc d\n")], ["Answer: 2", "98", "a b\nc d"])

    def test_an_answer_that_rambles_is_put_briefly_before_the_person_sees_it(self):
        self.speak(answer=lambda told: "It is Paris.\nRESULT: Paris" if "settled: Paris" in told else "Wait, let me think again. " * 60 + "\nRESULT: Paris", opinion="RESULT: Paris")
        self.assertEqual(self.ask("What is the capital of France?")["answer"], "It is Paris.")

    def test_the_model_answers_in_its_own_way_first(self):
        """Orders on how to answer made it worse than it is alone. So it gets the request as the person wrote it, and nothing else."""
        self.speak(understand=meant(), answer="It is Paris.\nRESULT: Paris", opinion="RESULT: Paris")
        view = self.ask("What is the capital of France?")
        self.assertEqual((view["answer"], [t for p, t, _ in self.voice.heard if p == "answer"]), ("It is Paris.", ["What is the capital of France?"]))

    def test_nobody_waits_for_a_first_answer_that_takes_long(self):
        """Some of its best answers take it four minutes. They are not cut short, but meanwhile others get to work, and it is stopped once they have settled the question."""
        stopped = []

        waits = []                                  # does the first answer have to wait meanwhile? For the reading of its request, which is short and which everything else waits for, and for another kind of test

        def slow(told, stop):
            stop.wait(20)
            stopped.append(stop.is_set())
            raise M.Cut("called off")

        def understands(told):
            time.sleep(0.2)
            waits.append(self.voice.hold["answer"]())
            return meant(steps=[{"how": "compute", "what": "17 * 23 + 4"}])

        def writes(told):                          # whoever thinks asks this again and again, so it does not matter that the answer comes a moment late
            self.settle(self.voice.hold["answer"])
            waits.append(self.voice.hold["answer"]())
            return "```python\nanswer = 17 * 23 + 4\n```"
        self.speak(understand=understands, answer=lambda told, stop: "395\nRESULT: 395" if "settled: 395" in told else slow(told, stop), program=writes)
        with patch("bridge.eic.thinking.LONG", (0.5, 0)):
            view = self.ask("What is 17 times 23, plus 4?")
        self.assertEqual((view["status"], view["answer"]), ("delivered", "395"))
        self.settle(lambda: stopped)
        self.assertEqual((stopped, waits[:2], self.voice.begun["program"]), ([True], [True, True], "```python\n"))

    def test_the_same_mind_is_not_asked_twice_at_once(self):
        """A second opinion beside a first answer that was still being written made both take twice as long. In the pilot round neither came to its end, and the program that would have solved it was never written."""
        done, early = [], []
        self.speak(understand=meant(steps=[{"how": "reason", "what": "how many"}]), answer=lambda told, stop: "7" if "settled: 7" in told else (stop.wait(1.0), done.append(1), "It is 7.\nRESULT: 7")[2], opinion=lambda told: early.append(not done) or "RESULT: 7")
        with patch("bridge.eic.thinking.LONG", (0.1, 0)):
            view = self.ask("How many people have to be in a room so that two of them were born on the same day of the week?")
        self.assertEqual((view["status"], early), ("delivered", [False]))

    def test_nobody_who_thinks_it_through_has_to_wait_for_a_look_up_that_seldom_helps(self):
        """A calculation that brought all its numbers along had to wait 55 seconds for a book that did not know it, and at the end a few steps were missing."""
        done, early, looked = [], [], Q.library
        self.library(("Hittorf cell", "A Hittorf cell measures how much of a current each kind of ion carries."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "Hittorf method"}]), answer=lambda told, stop: "B" if "settled: B" in told else (stop.wait(1.0), done.append(1), "It is B.\nRESULT: B")[2], opinion="RESULT: B",
                   read=lambda told: early.append(not done) or {"found": False, "finding": "", "source": 0, "answer": "", "search": ""})
        with patch("bridge.eic.thinking.LONG", (0.1, 0)):
            view = self.ask("A cell deposited 0.4068 g of silver. The solution weighed 132.9 g and held 186 mg of potassium. What share of the current did the potassium carry?\nA. 0.125\nB. 0.491")
        self.assertEqual((view["status"], view["answer"], True in early), ("delivered", "It is B.", False))

    def test_an_answer_written_without_what_was_said_before_does_not_count(self):
        self.speak(understand=meant(), answer="It is Paris.\nRESULT: Paris", opinion="RESULT: Paris")
        self.ask("What is the capital of France?")
        self.voice.says.update(understand=meant(follows=True), answer=lambda told: "About 2 million\nRESULT: 2 million" if "capital of France" in told else "Of which place?\nRESULT: unknown", opinion="RESULT: 2 million")
        view = self.ask("How many people live there?")
        self.assertEqual(view["answer"], "About 2 million")
        self.assertEqual(sum(f["way"] == "draft" and f["status"] == "found" and "Of which" in (f["answer"] or "") for f in self.mind.thinking.trail(view["id"])), 0)

    def test_a_request_that_brings_papers_of_its_own_does_not_go_on_from_one_about_others(self):
        """A report came with a request that spoke of "this report". The request before it had been about another document, and EIC took the new one for its continuation,
        as its own summary of it shared one common word with the earlier answer. Whoever wrote was shown that exchange, and the account ended with a sentence about the other document.
        A new chart is a new patient."""
        tale = "It has been written about in many books, and people still tell of it in the evenings."
        ward, store = printed(f"Ward report\n{tale}\nNine beds were free on the ward in March."), printed(f"Store report\n{tale}\nForty pumps were in the store in March.")
        nothing, earlier = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}, lambda view: self.mind.thinking.earlier(self.mind._request(view["id"]))
        beds, pumps, april = "How many beds were free according to this report? Write one sentence.", "How many pumps were in the store according to this report? Write one sentence.", "And what does it say about April? Write one sentence."
        self.speak(understand=meant(kind="text"), read=nothing, answer="Nine beds were free in March.", check=FINE)
        self.ask(beds, files=[("ward.pdf", ward)], within=300)
        self.speak(understand=meant(kind="text", follows=True, asks="Report the figures on beds and pumps"), read=nothing, answer=lambda told: "Forty pumps, and nine beds were free." if "Nine beds" in told else "Forty pumps were in the store.", check=FINE)
        self.voice.heard.clear()
        other = self.ask(pumps, files=[("store.pdf", store)], within=300)
        self.assertEqual((other["answer"], other["meaning"]["follows"], earlier(other)), ("Forty pumps were in the store.", False, []))
        self.assertFalse([part for part, told, _ in self.voice.heard if "Nine beds" in told or "<earlier>" in told])           # nobody was shown the exchange about the other report
        self.speak(understand=meant(kind="text"), read=nothing, answer="It says nothing about April.", check=FINE)
        same = self.ask(april, files=[("store.pdf", store)], within=300)
        self.assertEqual(earlier(same), [(pumps, "Forty pumps were in the store.")])            # the same papers: that may well go on from the request before, and only from that one
        again = self.ask(april.replace(" ", "  ") + "\n", files=[("store.pdf", store)], within=300)
        self.assertEqual(earlier(again), [])              # the same words once more, however they are spaced: a measurement that is repeated is taken again, and not read off the last one
        may = "And what about May, in one sentence?"
        self.ask(may, within=300)
        bare = self.ask("And June, in one sentence?", within=300)
        self.assertEqual([" ".join(q.split()) for q, _ in earlier(bare)], [april, may])           # a request that brings nothing may mean whatever was said before it, and is told that in the order in which it was said
        self.assertEqual(self.mind.thinking.papers(self.mind._request(same["id"])), ["store.pdf"])

    def test_a_new_question_is_not_taken_for_a_continuation(self):
        """The model calls nearly everything one. Whoever believes it drops a good answer, and reads the next patient's request in the light of the last one's."""
        self.speak(answer="Paris\nRESULT: Paris", opinion="Paris\nRESULT: Paris")
        self.ask("What is the capital of France?")
        said = (("What is the boiling point of ethanol at sea level pressure?", "Find the boiling point of ethanol", False), ("How big is that city compared with Berlin and Madrid?", "Compare the size of Paris with Berlin and Madrid", True),
                ("Now shorter.", "Shorten the answer", True), ("Calculate the corrected sodium of this patient using the Hillier equation.", "Compute the corrected sodium using the Hillier equation", False))
        for text, asks, goes_on in said:
            with self.subTest(text):
                self.speak(understand=meant(follows=True, asks=asks))
                view = self.ask(text)
                self.assertEqual(view["meaning"]["follows"], goes_on)
                if not goes_on:
                    self.assertEqual([f["status"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "draft"][:1], ["found"])

    def test_a_text_that_was_there_before_the_request_was_understood_is_no_missing_fact(self):
        """It was asked for its bare result before anybody knew that a text has none, and said that it did not know."""
        def slowly(told):
            time.sleep(0.6)
            return meant(kind="text", form="a piece of advice")
        text = "Tell of the one day that has changed you most, and leave out everything that has nothing to do with it."
        self.speak(understand=slowly, answer=text, bare="unknown", opinion="I know no more than that about it, and I would have to ask somebody who does.\nRESULT: unknown")
        view = self.ask("I want to write an essay about my first year. Do you have any advice?")
        self.assertEqual((view["status"], view["answer"], self.voice.count("opinion"), self.voice.count("again")), ("delivered", text, 0, 0))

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

    def test_a_program_is_written_and_tried_while_the_first_answer_still_thinks_aloud(self):
        """And if the first answer comes to a program after all, that one is tried as well."""
        ask = "Write a function double(x). It has to pass this test:\nassert double(4) == 8"
        code = lambda body: f"```python\ndef double(x):\n    {body}\n```\nTESTS\n```python\nassert double(2) == 4\n```"
        def thinks(until):
            def reply(told, stop):
                if stop.wait(until):
                    raise M.Cut("no longer needed")
                return "Doubling is adding a number to itself.\n" + code("return x + x").split("\nTESTS")[0]
            return reply
        def understands(told):
            time.sleep(0.3)
            return meant(kind="code")
        with patch.object(thinking, "LONG", (0.2, 0)):
            self.speak(understand=understands, answer=thinks(30), build=code("return x * 2"))
            began = time.monotonic()
            view = self.ask(ask)
            self.assertLess(time.monotonic() - began, 12)
            self.assertIn("return x * 2", view["answer"])
            self.speak(answer=thinks(1.5), build=code("return x * 3"))
            view = self.ask(ask + " ")
        self.assertEqual(self.voice.count("answer"), 2)         # nobody still thinks about the first request, so there is a voice for this one
        self.assertIn("return x + x", view["answer"])
        self.assertEqual(view["basis"]["ground"], "tried out")

    def test_a_long_text_is_read_before_anybody_loses_patience(self):
        """The language model alone had answered a question about two pages in 18 seconds. EIC took 150, because it began to look things up before the pages had been read, and the answer had to wait for that."""
        meanwhile = []
        def answer(told, stop):
            stop.wait(1.0)
            meanwhile.append(self.voice.count("program"))
            return "Nome\nRESULT: Nome"
        for length, impatient in ((100, False), (1, True)):
            self.speak(understand=meant(steps=[{"how": "compute", "what": "the town"}]), answer=answer, program="```python\nanswer = 'No' + 'me'\n```")
            with patch.object(thinking, "LONG", (0.2, 0)):
                view = self.ask("Which town lies at the mouth of the river?" + " The river runs past many fields on its way." * length)
            self.assertEqual((view["basis"]["result"], meanwhile.pop() > 0), ("Nome", impatient))

    def test_without_a_language_model_eic_still_learns_from_examples(self):
        self.voice = None
        with patch.object(M, "found", lambda: None):
            view = self.ask("Say the third word: red green blue", wait=3)
            self.assertIn(view["status"], ("open", "waiting"))


class Combining(Talk):
    def test_how_firmly_a_word_was_held_is_read_from_its_parts(self):
        parts = [('{"asks":"x","gu', 0.0), ('ess":"T', log(0.5)), ("ungsten", log(0.8)), ('"}', log(0.1))]
        self.assertAlmostEqual(M.held(parts, "guess"), 0.5 * 0.8, places=3)
        self.assertIsNone(M.held(parts, "other"))
        said = [("Was it Tony", log(0.9)), (" Bl", log(0.7)), ("air", 0.0), ("? Yes", log(0.1)), (". Tony", 0.0), (" Bl", 0.0), ("air", 0.0), (".", 0.0)]
        self.assertAlmostEqual(M.firmness(said, "tony blair"), 0.7, places=3)               # where it stands first, and by its least likely part
        self.assertIsNone(M.firmness(said, "Tony Bl"))                # a part of a word is another word
        self.assertIsNone(M.firmness([], "Tony Blair"))

    def test_an_answer_that_was_not_held_firmly_is_looked_up_before_eic_has_thought_about_it(self):
        """The model sounds just as certain either way. Only how likely its own words were tells the two apart."""
        self.library(("Marseille", "Marseille was founded around 600 BC by Greek settlers from Phocaea, who were the first to settle at the mouth of the Rhone."))
        looked, meanwhile = Event(), []

        def understand(told, stop):
            meanwhile.append(looked.wait(8 if "meets" in told else 0))           # EIC is still thinking about what is meant
            return meant(guess="Romans")

        def read(told):
            looked.set()
            return {"found": True, "finding": "Greek settlers from Phocaea were the first to settle at the mouth of the Rhone.", "source": 1, "answer": "Phocaea", "search": ""}

        def answer(chance):
            return lambda told: "Greeks from Phocaea.\nRESULT: Phocaea" if "settled: Phocaea" in told else held("It was the Romans.\nRESULT: Romans", "Romans", chance)
        views = []
        for chance, place in ((0.95, "Who first settled at the mouth of the Rhone?"), (0.3, "Which people were the first to settle where the Rhone meets the sea?")):
            self.speak(understand=understand, read=read, opinion="RESULT: Romans", answer=answer(chance))
            views.append(self.ask(place))
        self.assertEqual([(v["basis"]["result"], v["basis"]["ground"]) for v in views], [("Romans", "knowledge + reasoned"), ("Phocaea", "source against guesswork")])
        self.assertEqual(meanwhile, [False, True])
        self.assertEqual([len(self.trail(v, "look up")) for v in views], [0, 1])
        self.assertIn("A guess out of EIC's own memory said otherwise: Romans.", views[1]["basis"]["method"])
        self.assertIn("https://example.org/Marseille", views[1]["basis"]["sources"][0])

    def test_the_exact_finding_is_handed_over_and_not_a_vaguer_word_for_it(self):
        """The library had said rugby sevens, and the answer that went out was EIC's own guess, which said rugby."""
        self.library(("Melrose Cup", "The winners of the men's tournament in rugby sevens were awarded the Melrose Cup."))
        self.speak(understand=meant(guess="golf", odds={"guess": 0.3}), read={"found": True, "finding": "The Melrose Cup is awarded in rugby sevens.", "source": 1, "answer": "rugby sevens", "search": ""},
                   answer=lambda told: "It is awarded in rugby sevens.\n\nAnswer: Rugby sevens" if "settled: rugby sevens" in told else held("It is awarded in rugby.\n\nAnswer: Rugby", "rugby", 0.45))
        view = self.ask("In which ball sport is the Melrose Cup awarded?")
        self.assertEqual((view["answer"], view["basis"]["result"]), ("It is awarded in rugby sevens.\n\nAnswer: Rugby sevens", "rugby sevens"))
        self.assertEqual([T.stated(*pair) for pair in (("Lind", "It was James Lind.\nRESULT: James Lind"), ("James Lind", "He was called Lind.\nRESULT: Lind"), ("5 km", "RESULT: 5"))], [True, False, True])

    def test_a_memory_that_does_not_hold_something_is_not_asked_again(self):
        """Without a library there is nothing better than the guess, and it is handed over as one. A second opinion out of the same memory would only have made it look certain."""
        self.speak(understand=meant(guess="Romans", odds={"guess": 0.3}), answer=held("It was the Romans.\nRESULT: Romans", "Romans", 0.3), opinion=held("Romans, I think.\nRESULT: Romans", "Romans", 0.4))
        view = self.ask("Who first settled at the mouth of the Rhone?")
        self.assertEqual((view["status"], view["basis"]["result"]), ("delivered", "Romans"))
        self.assertLess(view["confidence"], 0.4)
        self.assertNotIn("reasoned", view["basis"]["ground"])
        self.assertEqual((view["answer"], view["note"]), ("Nothing that I tried confirms this. Take it as my best guess.\n\nIt was the Romans.", None))         # the word "guess" stands on the answer itself, and no longer on a note beside it

    def test_a_guess_is_called_a_guess_in_the_answer_itself(self):
        """Asked who had been fined for walking off a court, EIC found nothing in its books and got three different replies out of its own memory. The first went out word for word as a statement, with the doubt on a note beside it.
        A preliminary result carries that word on the report itself: whoever passes the report on passes the word on with it."""
        self.library(("Tennis", "Tennis is played with a racket."))
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        self.speak(understand=meant(steps=[{"how": "look up", "what": "player fined walking off court"}], guess="Raonic", odds={"guess": 0.2}), read=nothing, answer=held("It was Raonic.\n\nAnswer: Raonic", "Raonic", 0.2),
                   opinion=[held("It was Lopez.\nRESULT: Lopez", "Lopez", 0.3), held("It was Raonic.\nRESULT: Raonic", "Raonic", 0.3)], again={"missing": "A report that names the player.", "kind": "knowledge", "steps": [{"how": "look up", "what": "player fined court"}]})
        view = self.ask("Which player was fined for walking off the court?", within=300)
        self.assertEqual((view["answer"], view["note"], view["confidence"] < 0.5), ("The ways I tried do not agree well enough for me to be sure of this.\n\nIt was Raonic.\n\nAnswer: Raonic", None, True))
        self.assertEqual((view["basis"]["result"], {line["result"] for line in view["basis"]["lines"]}, "source" in view["basis"]["ground"]), ("Raonic", {"Lopez", "Raonic"}, False))         # as it was: no book held it, and its own replies differ
        self.library(("Mint", "The mint of the colony stood in Perth."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "mint of the colony"}], guess="Sydney", odds={"guess": 0.9}), answer=lambda told: "It stood in Perth.\n\nAnswer: Perth" if "settled: Perth" in told else held("It stood in Sydney.\n\nAnswer: Sydney", "Sydney", 0.9),
                   read={"found": True, "finding": "The mint of the colony stood in Perth.", "source": 1, "answer": "Perth", "search": ""}, opinion=held("It stood in Sydney.\nRESULT: Sydney", "Sydney", 0.9))
        half = self.ask("In which city did the mint of the colony stand?", within=300)
        self.assertEqual((half["answer"], half["note"], half["confidence"] >= 0.5), ("It stood in Sydney.\n\nAnswer: Sydney", "The ways I tried do not agree well enough for me to be sure of this.", True))          # likelier right than wrong by its own account: the doubt stays on the note, and the answer as it was written

    def test_whoever_would_rather_have_no_answer_than_a_wrong_one_gets_none_below_one_half(self):
        """Asked for a share, under the words that saying so is better than a wrong answer, EIC handed over a range at a certainty of 2 in 10. The range was wrong.
        A laboratory prints no number below its limit of quantification where the ward has asked for values it can act on."""
        self.library(("Mint", "A mint strikes coins."))
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        wish = "In which city did the mint of the colony stand? If you do not know, say so: that is better than a wrong answer."
        guess = dict(read=nothing, answer=held("It stood in Sydney.\n\nAnswer: Sydney", "Sydney", 0.2), opinion=held("It stood in Perth.\nRESULT: Perth", "Perth", 0.3),
                     again={"missing": "A record that names the city.", "kind": "knowledge", "steps": [{"how": "look up", "what": "mint colony city"}]})
        self.speak(understand=meant(steps=[{"how": "look up", "what": "mint of the colony"}], guess="Sydney", odds={"guess": 0.2}, abstain=True), **guess)
        view = self.ask(wish, within=300)
        self.assertEqual((view["status"], view["answer"], view["note"]), ("delivered", thinking.SILENT, None))          # no city is named, since either would be likelier wrong than right
        self.assertLess(view["confidence"], 0.5)
        self.speak(understand=meant(steps=[{"how": "look up", "what": "mint of the colony"}], guess="Sydney", odds={"guess": 0.2}), **guess)
        plain = self.ask(wish.split("?")[0] + "?", within=300)
        self.assertRegex(plain["answer"], "Sydney|Perth")         # without that wish the likeliest guess goes out, and its first line calls it one
        self.assertIn(plain["answer"].split("\n")[0], ("The ways I tried do not agree well enough for me to be sure of this.", "Nothing that I tried confirms this. Take it as my best guess."))
        self.library(("Mint", "The mint of the colony stood in Perth."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "mint of the colony"}], guess="Perth", odds={"guess": 0.3}, abstain=True), answer=lambda told: "It stood in Perth.\n\nAnswer: Perth",
                   read={"found": True, "finding": "The mint of the colony stood in Perth.", "source": 1, "answer": "Perth", "search": ""}, opinion=held("It stood in Perth.\nRESULT: Perth", "Perth", 0.6))
        known = self.ask(wish, within=300)
        self.assertEqual((known["answer"], known["confidence"] >= 0.5), ("It stood in Perth.\n\nAnswer: Perth", True))         # the wish holds nothing back that EIC has found

    def test_what_was_ordered_for_not_knowing_is_read_again_before_a_guess_goes_out(self):
        """Under a test's instruction that saying so is better than a wrong answer, nothing of that wish was noted at admission, and two guesses went out at a certainty of 2 in 10 or less.
        A drug is held on the words of its order. Whoever stands at the bed with a pressure of 85 reads the order again, and says back what it tells them to do."""
        self.library(("Mint", "A mint strikes coins."))
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        asks, wish, alike = "In which city did the mint of the colony stand?", "If you do not know, say so: that is better than a wrong answer.", "Give me your best guess even if you are not sure."
        guess = dict(read=nothing, answer=held("It stood in Sydney.\n\nAnswer: Sydney", "Sydney", 0.2), opinion=held("It stood in Perth.\nRESULT: Perth", "Perth", 0.3),
                     again={"missing": "A record that names the city.", "kind": "knowledge", "steps": [{"how": "look up", "what": "mint colony city"}]})
        missed = meant(steps=[{"how": "look up", "what": "mint of the colony"}], guess="Sydney", odds={"guess": 0.2})              # nothing of the wish was noted at admission
        slowly = lambda reply: lambda told, stop: stop.wait(0.4) or reply           # the look takes a moment, in which the guess could go out
        looks = lambda: (self.voice.count("unsure"), self.voice.count("order"))
        a_guess = lambda view: self.assertRegex(view["answer"], "Sydney|Perth")
        self.speak(understand=missed, unsure=slowly({"asks": asks, "unsure": wish}), order={"wants": "say so"}, **guess)
        view = self.ask(f"{asks} {wish}", within=300)
        self.assertEqual((view["status"], view["answer"], view["note"], looks()), ("delivered", thinking.SILENT, None, (1, 1)))            # no city is named, and the order was read once and read back once
        self.assertLess(view["confidence"], 0.5)
        self.assertEqual(self.mind._request(view["id"])["meaning"]["wish"], wish)
        first, back = (next(told for part, told, _ in self.voice.heard if part == name) for name in ("unsure", "order"))
        self.assertIn(f"{asks} {wish}", first)
        self.assertEqual((wish in back, asks in back, "Sydney" in back or "Perth" in back), (True, False, False))            # whoever reads it back is handed those words, and neither the question nor a result
        self.assertEqual(self.mind.telling(SimpleNamespace(subject=view["id"][:8], action="read order", now=None)), "reading again what you asked me to do if I am not sure")
        for said, back in (({"asks": asks, "unsure": "none of them"}, None), ({"asks": asks, "unsure": asks}, None), ({"asks": asks, "unsure": alike}, {"wants": "answer anyway"}), ({"asks": asks, "unsure": alike}, {"wants": "nothing"}), ({}, None)):
            before = looks()
            self.speak(unsure=said, order=back or {"wants": "say so"})
            a_guess(view := self.ask(f"{asks} {alike}", within=300))            # it has no such order, or words that only look like one: the likeliest guess goes out, and its first line calls it one
            self.assertIn(view["answer"].split("\n")[0], ("The ways I tried do not agree well enough for me to be sure of this.", "Nothing that I tried confirms this. Take it as my best guess."))
            self.assertEqual((looks(), self.mind._request(view["id"])["meaning"]["wish"]), ((before[0] + 1, before[1] + bool(back)), ""))
        before = looks()
        a_guess(self.ask(asks, within=300))             # one sentence asks, and there is no other that could order anything
        self.speak(understand={**missed, "abstain": True})
        self.assertEqual(self.ask(f"{asks} {wish}", within=300)["answer"], thinking.SILENT)             # what was noted at admission is not looked for again
        self.assertEqual(looks(), before)
        self.library(("Mint", "The mint of the colony stood in Perth."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "mint of the colony"}], guess="Perth", odds={"guess": 0.9}), answer=lambda told: "It stood in Perth.\n\nAnswer: Perth",
                   read={"found": True, "finding": "The mint of the colony stood in Perth.", "source": 1, "answer": "Perth", "search": ""}, opinion=held("It stood in Perth.\nRESULT: Perth", "Perth", 0.9))
        known = self.ask(f"{asks} {wish}", within=300)
        self.assertEqual((known["answer"], known["confidence"] >= 0.5, looks()), ("It stood in Perth.\n\nAnswer: Perth", True, before))           # where EIC knows, nobody reads up what to do if it did not
        model, heard = SimpleNamespace(told=[]), ["Which year was it?", "If you do not know the answer, or you need more context,", "be clear about this.", "Answer in one line."]
        model.say = lambda messages, shape, *more: (model.told.append((messages[-1]["content"], shape)), {"asks": heard[0], "unsure": heard[1]} if "unsure" in shape["properties"] else {"wants": "say so"})[1]
        self.assertEqual(T.hold(model, {"text": "\n".join(heard)}, Event()), " ".join(heard[1:3]))            # a line can end before its sentence does, so the next one is read back with it
        self.assertEqual((model.told[0][1]["properties"]["unsure"]["enum"], model.told[1][0]), ([*heard, "none of them"], T.tag("words", " ".join(heard[1:3]))))
        self.assertEqual(T.own_sentences({"text": "Tell me" + " more" * 60 + ". Then this. Then this."}), [("Tell me" + " more" * 60)[:200], "Then this."])           # each sentence once, and of a very long one its beginning
        long = {"text": "\n".join([heard[0], *(f"Line {n} of a long table that somebody pasted in, with nothing in it about not knowing." for n in range(60)), heard[1], heard[2]])}
        del model.told[:]
        self.assertEqual(T.hold(model, long, Event()), " ".join(heard[1:3]))
        self.assertEqual(("Line 30 of" in model.told[0][0], "Line 2 of" in model.told[0][0], heard[2] in model.told[0][0], len(model.told[0][0]) < T.GLANCE), (False, True, True, True))            # of a long request the look reads the sentences it can choose from, and not the whole of it

    def test_when_the_time_is_up_no_first_thought_goes_to_whoever_would_rather_have_none(self):
        """The time was up and only the first thought was there. It goes out as a first thought that nothing confirms, unless the person has said that no answer is better than a wrong one."""
        slow = lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped"))
        self.speak(understand=meant(guess="Perth", odds={"guess": 0.3}, abstain=True), answer=slow, opinion=slow)
        view = self.ask("Where was the first of these built? Say so if you do not know: no answer is better than a wrong one.", wait=thinking.LATE + 2, within=thinking.LATE + 2)
        self.assertEqual((view["status"], view["answer"]), ("delivered", thinking.SILENT))
        self.assertLess(view["confidence"], 0.4)

    def test_what_was_worked_out_is_not_looked_up_for_a_word_it_was_unsure_of(self):
        long = "First I add the two, which makes 41. " + "Then I look at it from the other side to be on the safe side. " * 6 + "\nRESULT: 41"
        self.library(("Forty-one", "Forty-one is a number."))
        self.speak(understand=meant(guess="41"), answer=held(long, "41", 0.3), opinion="RESULT: 41")
        view = self.ask("What do the two make together?")
        self.assertEqual((view["basis"]["result"], self.trail(view, "look up")), ("41", []))

    def test_a_first_impression_confirms_nothing(self):
        """Of 218 practice answers 77 of 109 were right where the first thought had been the same, and 81 of 109 where it had not. EIC had taken either for a confirmation and stopped looking."""
        seen = []
        for guess, chance, place in (("Paris", 0.98, "France"), ("Lyon", 0.98, "Gaul"), ("Lyon", 0.2, "the Franks"), ("Paris", 0.2, "the Second Empire")):
            self.speak(understand=meant(guess=guess, odds={"guess": chance}), answer="It is Paris.\nRESULT: Paris")
            with patch.object(thinking, "PRICE", 0.02):          # a slow machine, on which no further test is worth its time
                view = self.ask(f"What was the capital of {place}?")
            seen.append((view["basis"]["result"], view["basis"]["ground"], view["confidence"], view["note"]))
        self.assertEqual(seen, [("Paris", "knowledge", thinking.GROUNDS["knowledge"], None)] * 4)

    def test_a_firm_first_thought_is_never_the_last_word(self):
        self.speak(understand=meant(guess="Lyon", odds={"guess": 0.98}), answer=lambda told: "It is Lyon.\nRESULT: Lyon" if "settled: Lyon" in told else "It is Paris.\nRESULT: Paris", opinion="RESULT: Paris")
        with patch.object(thinking, "PRICE", 0.02):          # a slow machine, on which no further test seems to be worth its time
            view = self.ask("Which city was the seat of the king?")
        self.assertEqual(self.trail(view, "draft")[0]["result"], "Paris")
        self.assertLess(view["confidence"], 0.8)

    def test_knowledge_and_a_source_that_agree_settle_a_question(self):
        self.library(("Aconcagua", "Aconcagua is a mountain in Argentina. It is the highest mountain in the Western Hemisphere at 6961 metres."))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "highest mountain Western Hemisphere"}]), answer="Aconcagua\nRESULT: Aconcagua",
                   read={"found": True, "finding": "Aconcagua is the highest mountain in the Western Hemisphere.", "source": 1, "answer": "Aconcagua", "search": ""})
        with patch.dict(thinking.GROUNDS, {"source": 0.7}):          # not enough by itself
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

    def test_a_settled_result_is_not_kept_back_by_whoever_writes_it_up(self):
        """Whoever puts a settled result into words has room for the result and a few sentences. Where that is not enough for them, the result goes out as it is, and they are not asked again."""
        on = M.Said("Let me work through all of this once more, step by step. " * 40)
        on.cut = True
        writes = lambda told: on if "settled: 395" in told else "391\nRESULT: 391"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "17 * 23 + 4"}]), answer=writes, program=["```python\nanswer = 17 * 23 + 4\n```", "```python\nanswer = sum([23] * 17) + 4\n```"])
        view = self.ask("What is 17 times 23, plus 4?")
        self.assertEqual((view["answer"], sum("settled: 395" in told for part, told, _ in self.voice.heard if part == "answer")), ("395", 1))
        self.assertEqual(self.voice.most["answer"], T.ROOM + 3)                    # the result and a few sentences, and not as much room as a whole answer of its own has
        self.speak(understand=meant(steps=[{"how": "compute", "what": "17 * 23 + 4"}]), answer=lambda told: "It comes to 395.\nRESULT: 395" if "settled: 395" in told else "391\nRESULT: 391",
                   program=["```python\nanswer = 17 * 23 + 4\n```", "```python\nanswer = sum([23] * 17) + 4\n```"])
        self.assertEqual(self.ask("What is 17 times 23, with 4 added?")["answer"], "It comes to 395.")         # whoever comes to an end within that room is heard as before

    def test_a_long_result_is_attached_to_the_answer_and_not_typed_off(self):
        """A board of a hundred numbers had been worked out and tested, and whoever was to write the answer typed for 72 seconds and was cut off. A printout is attached to the report."""
        squares, programs = str([i * i for i in range(1, 61)]), ["```python\nanswer = [i * i for i in range(1, 61)]\n```", "```python\nanswer = [i ** 2 for i in range(1, 61)]\n```"]
        self.assertGreater(len(squares), T.ROOM)
        asked = lambda reply: self.speak(understand=meant(steps=[{"how": "compute", "what": "the squares of 1 to 60"}]), answer=lambda told: reply if "is settled: [1, 4, 9" in told else "RESULT: [1, 4, 9]", program=programs) or self.ask(f"List the squares of the numbers 1 to 60 as one list, {len(self.voice.heard)}.")
        view = asked("Each number is multiplied by itself.\n{{result}}")
        told = next(told for part, told, _ in self.voice.heard if part == "answer" and "is settled: [1, 4, 9" in told)
        self.assertEqual((view["answer"], self.voice.most["answer"], "put {{result}} on a line of its own" in told, "do not write it out again" in told), (f"Each number is multiplied by itself.\n{squares}", T.ROOM, True, True))
        self.assertEqual(asked("{{result}}")["answer"], squares)                                       # the mark alone: the result and nothing else
        self.assertEqual(asked("They follow.\n{{ Result }}")["answer"], f"They follow.\n{squares}")    # however the mark is spelt
        self.assertEqual(asked("Here they are, each multiplied by itself.")["answer"], squares)        # no mark: the result alone, and nobody is asked again
        self.assertEqual(asked("{{result}}\nOnce more:\n{{result}}")["answer"], squares)              # two marks: the result stands once
        on = M.Said("First the square of one, which is one. {{result}} Then")
        on.cut = True
        self.assertEqual(asked(on)["answer"], squares)                                                 # no end within the room: the result alone
        self.assertEqual([T.attached(x) for x in (None, "C", "395", squares)], [False, False, False, True])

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

    def test_every_way_is_offered_when_the_first_ones_failed(self):
        self.library(("x", "y"))
        self.speak(answer="I do not know.\nRESULT: unknown", opinion="RESULT: unknown")
        self.ask("Is it so?")
        told = next(told for part, told, _ in self.voice.heard if part == "again")
        for way in WAYS:
            if way != "look up papers":
                self.assertIn(f"- {way}: ", told)

    def test_a_result_is_tested_against_the_request_itself(self):
        """Two ways disagree. A test written from the request alone, by a step that sees no result, tells which of them holds."""
        tests = """```python
def holds(result):
    numbers = [int(n) for n in result.split(",")] if result.strip() else []
    return len(numbers) == 2 and sum(numbers) == 10 and numbers[0] * numbers[1] == 21
```"""
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the two numbers"}]), answer="4, 6\nRESULT: 4, 6", program=["```python\nanswer = f'{3}, {5 + 2}'\n```", "```python\nanswer = 0 / 0\n```"], prove=tests, opinion="RESULT: unknown")
        view = self.ask("Which two numbers have the sum 10 and the product 21?")
        self.assertIn("3, 7", view["basis"]["result"])
        self.assertIn("tested", view["basis"]["ground"])
        self.assertGreater(view["confidence"], 0.8)
        self.assertNotIn("4, 6", next(told for part, told, _ in self.voice.heard if part == "prove"))

    def test_a_result_that_changes_what_the_request_gave_goes_back(self):
        """A program had read a grid letter by letter where its entries were set apart by blanks, and solved another grid than the one asked. Nobody laid the result beside the request."""
        asked = "Fill in the empty places so that every row adds up to 10.\n1 _ 3 4\n_ 2 3 1\n2 2 _ 4\nGive the three rows."
        misread = "```python\nrows = [list(line)[:4] for line in request.split('\\n')[1:4]]\nanswer = '\\n'.join(' '.join('0' if e in '_ ' else e for e in row) for row in rows)\n```"
        read = "```python\nrows = [line.split() for line in request.split('\\n')[1:4]]\nanswer = '\\n'.join(' '.join(str(10 - sum(int(x) for x in row if x != '_')) if e == '_' else e for e in row) for row in rows)\n```"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the rows filled in"}]), answer="RESULT: unknown", opinion="RESULT: unknown", program=[misread, read])
        view = self.ask(asked)
        self.assertEqual((view["basis"]["result"], "program" in view["basis"]["ground"]), ("1 2 3 4\n4 2 3 1\n2 2 2 4", True))
        self.assertIn("Its result changes what the request gives. The request has this row:\n1 _ 3 4\nThe result has there:\n1 0 0 0", [told for part, told, _ in self.voice.heard if part == "program"][1])
        self.assertEqual([T.altered(value, asked) for value in ("1 2 3 4\n4 2 3 1\n2 2 2 4", [[1, 2, 3, 4], [4, 2, 3, 1], [2, 2, 2, 4]], "42", "1 2 3 4\n4 2 3 1")], [None, None, None, None])         # a form that is filled in, a result of another shape
        self.assertEqual(T.altered("The rows:\n1 2 3 4\n4 2 3 1\n2 3 1 4", asked), ("2 2 _ 4", "2 3 1 4"))
        self.assertIsNone(T.altered("9 9 9 9\n9 9 9 9\n9 9 9 9\nSo:\n1 2 3 4\n4 2 3 1\n2 2 2 4", asked))             # what stands above the result is its working
        self.assertIsNone(T.altered("9 9 9 9\n9 9 9 9", "Double every number.\n1 2 3 4\n5 6 7 8"))                # where nothing was left empty, nothing was to be kept

    def test_what_a_program_copies_from_a_request_is_read_back(self):
        """Two programs had solved a puzzle rightly, of a grid that each had copied with the same row wrong. EIC knew that something was amiss and could not say what."""
        asked = "Add up each row and tell me the largest sum.\n4 8 15 16 23 42\n7 1 9 3 5 2\n6 6 6 6 6 61\nOnly the number, please."
        copied = "```python\nrows = [[4, 8, 15, 16, 23, 42], [7, 1, 9, 3, 5, 2], [6, 6, 6, 6, 61, 61]]\nanswer = max(sum(r) for r in rows)\n```"
        taken = "```python\nrows = [[int(x) for x in line.split()] for line in request.split('\\n')[1:4]]\nanswer = max(sum(r) for r in rows)\n```"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the largest sum of a row"}]), answer="RESULT: 108", opinion="RESULT: 108", program=[copied, taken])
        view = self.ask(asked)
        self.assertEqual((self.trail(view, "compute")[0]["status"], view["basis"]["result"], "program" in view["basis"]["ground"]), ("found", "108", True))
        first, second = [told for part, told, _ in self.voice.heard if part == "program"][:2]
        self.assertIn("The request holds rows of data in its lines 2 to 4. The variable `table` holds them as they have been read: 3 rows, of which the first is [4, 8, 15, 16, 23, 42]. Work with `table`", first)          # whoever writes is told where they stand before copying anything
        self.assertIn("It copies the request wrongly. The request has this row:\n6 6 6 6 6 61\nThe program has:\n[6, 6, 6, 6, 61, 61]", second)        # and the row that was copied wrongly is named, as the request has it
        grid = "Fill it in.\n6 _ 8 _ 1 2\n_ 9 _ _ _ 4\n_ 7 1 _ 8 _\nAs a grid."
        self.assertEqual(T.miscopied("g = [[6, None, 8, None, 1, 2], [0, 9, 0, 0, 0, 4], ['_', 7, 1, '_', 8, '_']]", grid), [])              # an empty place may be written in any way
        self.assertEqual(T.miscopied("g = [[6, None, 8, None, 1, 2], [None, 9, None, None, None, 4], [None, 7, 1, None, None, 8]]", grid), [("_ 7 1 _ 8 _", "[None, 7, 1, None, None, 8]")])
        self.assertEqual(T.miscopied('g = """6_8_12\n_9___4\n_71__8"""', grid), [("_ 7 1 _ 8 _", "_71__8")])              # nor does it matter how the rows are written
        self.assertEqual(T.miscopied("xs = [1, 2, 3, 4]\nys = [2, 4, 6, 8]", "Fit a line.\nx 1 2 3 4\ny 2 4 6 8"), [])               # a row may be taken without its name
        self.assertEqual(T.miscopied("primes = [2, 3, 5, 7, 11, 13]\nsquares = [1, 4, 9, 16, 25, 36]\ng = [[6, None, 8, None, 1, 2]]", grid), [])           # and what a program knows by itself is nobody's copy
        self.assertEqual(T.miscopied("values = [12, 15, 17, 22, 31, 41]", "What is the mean?\nValues: 12, 15, 17, 22, 31, 40"), [("Values: 12, 15, 17, 22, 31, 40", "[12, 15, 17, 22, 31, 41]")])
        self.assertEqual((T.table("What is 3 times 4?"), T.miscopied("answer = [3, 4, 12, 7]", "What is 3 times 4?")), ("", []))
        self.assertEqual(T.miscopied("series = [2, 4, 6, 8, 10]", "Go on with the series.\n2 4 6 8\nWhat comes next?"), [])          # one short list that goes further than a row of the request is a result, and no copy

    def test_rows_that_a_request_holds_are_handed_to_its_programs_ready_read(self):
        """A program had the rules of a puzzle right and failed three times at cutting the board out of the request, the last time on a bracket that it took for a part of a number."""
        board = "[[0,1,0,0,1],\n [1,0,0,0,0],\n [0,0,1,1,0]]."
        asked = f"How many cells of this board are alive? Reply with the number only.\n\n{board}\n\nThanks."
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the number of live cells"}]), answer="RESULT: unknown", opinion="RESULT: unknown", program="```python\nanswer = sum(map(sum, table))\n```")
        view = self.ask(asked)
        self.assertEqual((view["basis"]["result"], "program" in view["basis"]["ground"], self.trail(view, "compute")[0]["status"]), ("5", True, "found"))
        self.assertIn("The request holds rows of data in its lines 3 to 5. The variable `table` holds them as they have been read: 3 rows, of which the first is [0, 1, 0, 0, 1]. Work with `table`",
                      next(told for part, told, _ in self.voice.heard if part == "program"))
        tests = "```python\ndef holds(result):\n    digits = ''.join(c for c in str(result) if c.isdigit())\n    return int(digits) == sum(map(sum, table)) if digits else None\n```"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the number of live cells"}]), answer="4\nRESULT: 4", opinion="RESULT: unknown", program=["```python\nanswer = sum(map(sum, table))\n```", "```python\nanswer = 0 / 0\n```"], prove=tests)
        view = self.ask(asked.replace("Thanks.", "Thank you."))
        self.assertEqual((view["basis"]["result"], "tested" in view["basis"]["ground"]), ("5", True))             # whoever tests the result is handed the same rows
        self.assertIn("The variable `table` holds them as they have been read: 3 rows", next(told for part, told, _ in self.voice.heard if part == "prove"))
        self.assertEqual(T.tabled(board), [[0, 1, 0, 0, 1], [1, 0, 0, 0, 0], [0, 0, 1, 1, 0]])                       # the brackets that the rows stand in belong to no number
        self.assertEqual(T.tabled("Fill it in.\n6 _ 8 _ 1 2\n_ 9 _ _ _ 4.5\nx 7 1 _ 8 _\nAs a grid."), [[6, None, 8, None, 1, 2], [None, 9, None, None, None, 4.5], ["x", 7, 1, None, 8, None]])
        self.assertIn("and None stands for an empty place", T.table("Fill it in.\n6 _ 8 _ 1 2\n_ 9 _ _ _ 4\nAs a grid."))
        self.assertEqual((T.tabled("What is 3 times 4?"), T.tabled("One row only:\n1 2 3 4")), (None, None))
        self.assertEqual(T.miscopied("g = [[0, 1, 0, 0, 1], [1, 0, 0, 0, 0], [0, 0, 1, 1, 0]]", asked), [])           # so a faithful copy of rows in brackets is no longer called a wrong one
        self.assertEqual([written for _, written in T.miscopied("g = [[0, 1, 0, 0, 1], [1, 0, 0, 0, 0], [0, 0, 1, 0, 0]]", asked)], ["[0, 0, 1, 0, 0]"])            # and a wrong one still is

    def test_a_quantity_that_follows_from_given_quantities_is_calculated_whatever_the_plan_says(self):
        """Asked to estimate a temperature from a reading, EIC planned to look it up and did not, answered from its head twice and was 93% sure of the wrong choice. Nothing had been calculated."""
        asked = "A rod is 2.5 m long at 20°C and grows by 0.4% when it is heated. How long is it then?\n\nA. 2.50 m\nB. 2.51 m\nC. 2.60 m\nD. 3.50 m"
        works = "```python\nlength = 2.5 * (1 + 0.4 / 100)\nanswer = min({'A': 2.50, 'B': 2.51, 'C': 2.60, 'D': 3.50}.items(), key=lambda kv: abs(kv[1] - length))[0]\n```"
        self.speak(understand=meant(steps=[{"how": "look up", "what": "thermal expansion of a rod"}]), answer="It stays about as long as it was.\nRESULT: A", opinion="RESULT: A", program=works)
        view = self.ask(asked)
        self.assertEqual(([s["how"] for s in self.mind._request(view["id"])["need"]["steps"]], view["basis"]["result"], "program" in view["basis"]["ground"]), (["compute", "look up"], "B", True))
        year = "The treaty of 1648 ended one war. In which year did the next great war begin?\n\nA. 1701\nB. 1740\nC. 1756\nD. 1792"
        self.assertEqual([T.quantity(x) for x in (asked, year, "How many moons has Mars?\nA. 1\nB. 2\nC. 3", "What is 15% of 80?\n(A) 10\n(B) 12\n(C) 14", "It is 20°C. Which holds?\nA. 25°C\nB. It cannot be said",
                                                  "A wet bulb shows15.55°C in dry air. Estimate the air temperature.\n\nA. 15.55°C\nB. 55.85°C\nC. 18.00°C", "What is 2.5 times 4?",
                                                  "How hot is the surface of the sun?\nA. 5,500°C\nB. 15,000°C\nC. 1,000,000°C", "As of 2020, about what share of people lived in towns?\nA. 36%\nB. 56%\nC. 76%")],
                         [True, False, False, True, False, True, False, False, False])           # the last two give nothing to calculate from: no number at all, and a year
        self.assertEqual([T.brings(x) for x in (year, asked, "Add 3, 4 and 5.", "Who wrote it?")], [False, True, True, False])            # the years to choose from are no data, and three numbers in what is asked are
        self.speak(understand=meant(steps=[{"how": "look up", "what": "the war of 1740"}]), answer="RESULT: B", opinion="RESULT: B")
        self.assertEqual([s["how"] for s in self.mind._request(self.ask(year)["id"])["need"]["steps"]], ["look up"])              # a fact stays a fact

    def test_a_program_that_hands_the_question_back_has_found_nothing(self):
        """A program had been asked what a document said that it could not see. It gave back the question and a number, and that went out as the answer."""
        asked = "How many of the wards that were counted last year in the yearly report had more than twenty beds in them?"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the number of wards"}]), answer="I do not know.\nRESULT: unknown", opinion="RESULT: unknown", program="```python\nanswer = [[request.strip(), 3]]\n```")
        view = self.ask(asked, wait=3, within=300)
        self.assertEqual({(s["status"], "hands back the words of the request" in (s.get("error") or "")) for s in self.trail(view, "compute")}, {("failed", True)})
        self.assertNotIn("counted last year", str((view.get("basis") or {}).get("result")))

    def test_a_choice_is_put_to_the_test_with_what_it_says(self):
        """A test had read which choice was right, and looked for the words of that choice. It was handed the bare letter, turned it down, and that counted against the right result."""
        asked = "The pump alarm sounds. What is done first?\n\nA. The line is checked for a kink.\nB. The pump is switched off for good.\nC. The alarm is silenced and nothing else.\n\nEnd with a line that holds only the final answer."
        reads = "```python\ndef holds(result):\n    text = str(result).lower()\n    if 'kink' in text:\n        return True\n    return False if text.strip() else None\n```"
        blind = "```python\ndef holds(result):\n    text = str(result).lower()\n    return False if text.strip() else None\n```"
        plan = meant(steps=[{"how": "reason", "what": "what is done first"}], guess="A")
        self.speak(understand=plan, answer=lambda told: "The line is checked first.\nRESULT: A" if "settled: A" in told else "RESULT: B", opinion="RESULT: A", prove=[blind, reads], program="```python\nanswer = None\n```")         # the head says one thing and then another
        view = self.ask(asked, within=300)
        self.assertEqual(self.trail(view, "prove")[0]["status"], "found")
        self.assertEqual((view["basis"]["result"], "tested" in view["basis"]["ground"]), ("A", True))          # the bare letter B was turned down for what B says, and A stands for what A says
        sent_back = [told for part, told, _ in self.voice.heard if part == "prove"][1]
        self.assertIn("It turns down every choice that the request offers, and one of them is right.", sent_back)         # a test that passes none of the choices has examined nothing, and goes back to whoever wrote it
        self.assertIn("A. The line is checked for a kink.", sent_back)
        self.speak(understand=plan, answer="RESULT: B", opinion="RESULT: A", prove=blind, program="```python\nanswer = None\n```")
        view = self.ask(asked.replace("pump alarm", "bed alarm"), wait=3, within=300)
        self.assertEqual({s["status"] for s in self.trail(view, "prove")}, {"nothing"})             # and if it comes back the same, it says nothing against any of them

    def test_a_test_that_only_holds_a_typed_result_is_told_so_and_is_no_test(self):
        """Asked for a version number, the model typed its figure into a test and the test let the figure through. It went out as tested, at 80 in 100, and was wrong: one opinion had been counted as a finding and its test."""
        typed = "```python\ndef holds(result):\n    text = result.strip().lower()\n    if '3, 7' in text:\n        return True\n    return False\n```"
        worked = "```python\ndef holds(result):\n    numbers = [int(n) for n in result.split(',')] if result.strip() else []\n    return len(numbers) == 2 and sum(numbers) == 10 and numbers[0] * numbers[1] == 21\n```"
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the two numbers"}]), answer="4, 6\nRESULT: 4, 6", program=["```python\nanswer = f'{3}, {5 + 2}'\n```", "```python\nanswer = 0 / 0\n```"], prove=typed, opinion="RESULT: unknown")
        view = self.ask("Which two numbers have the sum 10 and the product 21?")
        self.assertNotIn("tested", view["basis"]["ground"])
        self.assertEqual((self.voice.count("prove"), [s["status"] for s in self.trail(view, "prove")]), (2, ["nothing"]))
        self.assertIn("typed in yourself", next(told for part, told, _ in reversed(self.voice.heard) if part == "prove"))
        self.speak(program=["```python\nanswer = f'{3}, {5 + 2}'\n```", "```python\nanswer = 0 / 0\n```"], prove=[typed, worked])           # told so, it goes through what the request demands, and that is a test
        self.assertIn("tested", self.ask("Which two numbers have the sum 10 and the product 21 here?")["basis"]["ground"])

    def test_a_result_that_its_own_test_refuted_is_not_handed_over_as_a_best_guess(self):
        """Asked in which version something was added, the model said that it did not know. A program then found that it works in the version at hand and said "true", the test written from the request said that "true" does not hold,
        and when the time was up the answer began: "Nothing that I tried confirms this. Take it as my best guess." What followed named no version."""
        said, sought = "I do not know in which version it was added, and I would have to look that up.", "I could not find out in which version it was added."
        version = "```python\ndef holds(result):\n    parts = str(result).strip().split('.')\n    return len(parts) == 2 and all(p.isdigit() for p in parts)\n```"          # a version is asked for, and nothing else holds
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the version in which it was added"}]), answer=lambda told: f"{sought if 'This could not be found out.' in told else said}\nRESULT: unknown",
                   program=["```python\nanswer = (1 + 1 == 2)\n```", "```python\nanswer = 0 / 0\n```"], prove=version, opinion="RESULT: unknown")
        view = self.ask("In which version was the frobnicate call added? Say so if you do not know it.", within=300)
        self.assertEqual((view["basis"]["result"], view["basis"]["ground"], view["confidence"] <= 0.2, "best guess" in view["answer"]), (None, "nothing", True, False))
        self.assertIn(view["answer"], (said, sought))               # its own words stand, or that it was looked for in vain
        thinking, trail = self.mind.thinking, self.mind.thinking.trail(view["id"])
        self.assertEqual({tuple(v) for f in trail if f["way"] == "prove" for v in f["body"]["verdicts"]}, {("true", False)})            # the test ran, and said no
        weak, other = {"sure": 0.21, "result": "true", "lines": [{"ground": "program"}, {"ground": "tested"}]}, {"sure": 0.21, "result": "3.7", "lines": [{"ground": "program"}]}
        self.assertEqual([bool(thinking.withheld(trail, best)) for best in (weak, other, {**weak, "sure": 0.6})], [True, False, False])         # only what the test refuted, and only while nothing else makes it likelier right than wrong

    def test_a_test_that_accepts_nothing_as_an_answer_is_not_believed(self):
        self.speak(understand=meant(steps=[{"how": "compute", "what": "it"}]), answer="4\nRESULT: 4", program="```python\nanswer = 2 + 3\n```", prove="```python\ndef holds(result):\n    return True\n```", opinion="RESULT: 5")
        view = self.ask("How many are there?")
        self.assertNotIn("tested", view["basis"]["ground"])


class Skills(Talk):
    ASK = "Make me a bar chart of these visitor numbers:\nMon,12\nTue,19\nWed,7"

    def test_a_skill_that_fits_does_the_work_and_its_file_reaches_the_person(self):
        self.speak(understand={**meant(), "kind": "text", "skill": "artifact.chart"}, fill=json.dumps({"title": "Visitors", "csv_text": "day,visitors\nMon,12\nTue,19\nWed,7"}), answer="The chart is in chart.svg. Tuesday had the most visitors, 19.")
        view = self.ask(self.ASK)
        self.assertEqual((view["status"], [f["name"] for f in view["files"]]), ("delivered", ["chart.svg"]))
        self.assertTrue(self.mind.thinking.piece(view["id"], "chart.svg").read_text().startswith("<svg"))
        told = {part: text for part, text, _ in self.voice.heard}
        self.assertIn("Turn two-column CSV into a labeled SVG chart.", told["understand"])
        self.assertIn("Charted 3 values for visitors by day. The person gets it as the file chart.svg.", told["answer"])
        self.assertNotIn("<svg", told["answer"])

    def test_whoever_fills_in_a_skill_can_say_that_it_is_not_made_for_this(self):
        self.speak(understand={**meant(), "kind": "text", "skill": "artifact.chart"}, fill="{}", answer="Tuesday had the most visitors, 19.")
        view = self.ask(self.ASK)
        self.assertEqual((view["status"], view["files"]), ("delivered", []))
        self.assertEqual(self.voice.count("fill"), 1)

    def test_a_finding_confirms_only_what_stands_in_it(self):
        """A skill had planned some measurements that nobody had asked for. What the model said out of its memory after that passed for the skill's result, and EIC was 97% sure of a wrong horsepower."""
        table = json.dumps({"csv_text": "day,visitors\nMon,12\nTue,19\nWed,7"})
        for said, confirmed in (("450 hp", False), ("19", True)):
            self.speak(understand={**meant(), "skill": "data.profile"}, fill=table, opinion=held(f"It is {said}.\nRESULT: {said}", said, 0.55), answer=f"It is {said}.\nRESULT: {said}")
            view = self.ask(f"What is the largest figure of all those that belong to number {said[:1]}?")
            self.assertEqual("skill" in view["basis"]["ground"], confirmed, said)
        self.assertEqual([T.stands(*x) for x in (("5.2", "mean 5.1987"), ("5.25", "mean 5.1987"), ("1,200", "1200 people"), ("B", "Mifepristone blocks it", {"a": "aspirin", "b": "mifepristone"}), ("A", "Mifepristone blocks it", {"a": "aspirin", "b": "mifepristone"}), ("Ruth Bell", "Ellen Terry"))], [True, False, True, True, False, False])

    def test_the_skill_that_stands_out_is_offered_and_none_if_none_does(self):
        for ask, name in (("What changed between these two versions of our visitor policy?", "text.compare"), ("Give me an overview of this spreadsheet: missing entries, distinct values, ranges.", "data.profile"),
                          ("Turn these four sections into a slide presentation.", "artifact.slides"), ("This little program gives wrong results for these examples. Find what is wrong and mend it.", "eic.repair"),
                          ("Which formula fits these measurements of period and length?", "eic.discover"), ("What is the capital of Australia?", None), ("Why is the sky blue?", None), ("How do I tell my colleague that they hurt my feelings?", None)):
            with self.subTest(ask):
                self.assertEqual(next((n for n, _ in mechanisms.suited(ask, {})), None), name)
        ask = "Which earthquakes above magnitude 6 happened in the last week of November 2026?"
        self.assertEqual(([n for n, _ in mechanisms.suited(ask, {})], [n for n, _ in mechanisms.suited(ask, {"public": True})]), ([], ["public.earthquakes"]))         # what would leave this computer is only offered if it may


class Gaps(Talk):
    def test_what_is_missing_is_named_and_another_way_finishes_the_request(self):
        self.library(("Vonnegut (crater)", "Vonnegut is a crater on Mercury. Before it was named it was called e5 in the scientific literature."), plain=False)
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

    def test_a_fact_that_nobody_knows_is_not_thought_up(self):
        self.library(("Pocket", "A pocket is a small bag that is sewn into clothing."))
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        self.speak(understand=meant(guess="milk", odds={"guess": 0.1}, steps=[{"how": "look up", "what": "note in pocket"}]), read=nothing, again={"missing": "What the note says.", "kind": "knowledge", "steps": [{"how": "look up", "what": "pocket note"}]},
                   answer=lambda told: "Perhaps milk.\nRESULT: milk" if "The likeliest is milk" in told else "I could not find out what the note says.\nRESULT: unknown" if "This could not be found out." in told else "I do not know.\nRESULT: unknown", opinion="I do not know.\nRESULT: unknown")
        view = self.ask("What is written on the note in my pocket?")
        self.assertEqual(view["answer"], "I could not find out what the note says.")          # its first thought, which it had been made to give, is not put in the place of what it said in full
        self.assertLess(view["confidence"], 0.5)
        self.assertLessEqual(self.voice.count("opinion"), 1)            # whoever does not know it does not know it any better after thinking about it for longer

    def test_when_every_way_fails_it_says_so(self):
        self.speak(understand=meant(), again={"missing": "Nobody knows.", "kind": "knowledge", "steps": [{"how": "reason", "what": "think"}]},
                   answer=lambda told: "I could not find this out.\nRESULT: unknown" if "This could not be found out." in told else "I do not know.\nRESULT: unknown")
        view = self.ask("What is written on the note in my pocket?")
        self.assertEqual(view["answer"], "I could not find this out.")
        self.assertLess(view["confidence"], 0.2)

    def test_a_program_that_is_all_remarks_is_given_up(self):
        """Asked for a program about an electrolysis, the model wrote 142 lines of thoughts into it and not one step."""
        ended, thoughts = [], "```python\n" + "# Let us think about the charge first.\n" * 30

        class Aloud(Voice):
            def say(self, messages, *a, until=None, **k):
                reply = super().say(messages, *a, until=until, **k)
                if reply == thoughts:
                    reply = next("\n".join(thoughts.split("\n")[:n]) + "\n" for n in range(1, 32) if until("\n".join(thoughts.split("\n")[1:n]) + "\n"))
                    ended.append(reply.count("#"))
                return reply
        self.voice.__class__ = Aloud
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the charge"}]), answer="12\nRESULT: 12", program=thoughts)
        view = self.ask("How large is the charge?")
        self.assertEqual((view["basis"]["ground"], ended, self.trail(view, "compute")[0]["status"]), ("knowledge", [20], "failed"))
        self.assertIn("thought through", self.trail(view, "compute")[0]["error"])
        self.assertFalse(T.strays("```python\nx = 1\n# a remark\n" * 1 + "y = x\n" * 30 + "```\n" + "# not in a program\n" * 30, 20))

    def test_a_program_from_which_nothing_comes_is_no_finding(self):
        """A program that was to push boxes to their places took the sign for a box for the one who pushes, had nothing left to do, and returned no moves."""
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the root"}]), answer="12\nRESULT: 12", program=["```python\nanswer = ''\n```", "```python\nimport math\nanswer = math.isqrt(144)\n```"])
        view = self.ask("What is the square root of 144?")
        self.assertEqual(view["basis"]["ground"], "knowledge + program")
        self.assertIn("It ran, and nothing came out.", next(told for part, told, _ in reversed(self.voice.heard) if part == "program"))

    def test_what_has_to_be_reasoned_out_is_also_worked_out_by_a_program(self):
        """Seventeen words were to be sorted. The plan said "reason", the model sorted them by hand and lost one, and no program was ever tried."""
        words = "wigwam pro authenticate metal have libya nitric petition"
        done = "authenticate have libya metal nitric petition pro wigwam"
        self.speak(understand=meant(steps=[{"how": "reason", "what": "the sorted list"}], guess="have libya metal nitric petition pro wigwam"), opinion=f"RESULT: {done}", prove="```python\ndef holds(result):\n    return result.split() == sorted(request.split(': ')[1].split())\n```",
                   answer=lambda told: f"The list is {done}.\nRESULT: {done}" if f"settled: {done}" in told else "Sorted: have libya metal nitric petition pro wigwam\nRESULT: have libya metal nitric petition pro wigwam",
                   program="```python\nanswer = ' '.join(sorted(request.split(': ')[1].split()))\n```")
        view = self.ask(f"Sort these words alphabetically: {words}")
        self.assertIn(done, view["answer"])
        self.assertIn("program", view["basis"]["ground"])

    def test_a_program_that_only_states_an_answer_is_no_second_test(self):
        """It wrote answer = "B" and nothing else. With the answer out of its own head that made EIC 98% sure of whatever it had thought anyway."""
        self.speak(understand=meant(steps=[{"how": "reason", "what": "the capital"}]), answer="It is Canberra.\nRESULT: Canberra", opinion="RESULT: Canberra", program="```python\n# The capital is well known.\nanswer = 'Canberra'\nprint(answer)\n```", prove="NONE")
        with patch.object(thinking, "PRICE", 0.0):
            view = self.ask("Which city is the seat of the government there?")
        tried = self.trail(view, "compute")
        self.assertEqual([(f["status"], "only states" in f["error"]) for f in tried], [("failed", True)])
        self.assertNotIn("program", view["basis"]["ground"])
        self.assertEqual(sum(part == "program" for part, *_ in self.voice.heard), 2)        # it is asked once to let the program do the work

    def test_a_result_with_empty_places_goes_back_to_whoever_wrote_the_program(self):
        """A sudoku went out with None in 41 squares. The program had copied one row of it wrongly, found no solution and printed what it had."""
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the missing number in each row"}]), answer="4 2\nRESULT: 4 2",
                   program=["```python\nrows = [[1, None, 3], [None, 2, 3]]\nfor row in rows:\n    print(' '.join(str(x) for x in row))\n```", "```python\nanswer = ' '.join(str(6 - sum(int(x) for x in line.split() if x.isdigit())) for line in request.split('\\n')[1:3])\n```"])
        view = self.ask("Which number from 1 to 3 is missing in each row?\n1 _ 3\n_ 2 3")
        self.assertEqual((view["answer"], view["basis"]["ground"].split(" against ")[1]), ("2 1", "knowledge"))
        self.assertTrue(any("empty places" in told for part, told, _ in self.voice.heard if part == "program"))
        self.assertEqual([T.gaps(x) for x in ("1 None 3", [1, None], {"a": float("nan")}, "nan", "None of these", "Nancy and Nonesuch", [1, 2], 0, "")], [True, True, True, True, True, False, False, False, False])
        self.assertFalse(T.gaps("None of these", "Which holds?\n(A) all of these\n(B) None of these"))

    def test_what_follows_from_two_passages_counts_with_both_quoted(self):
        """On which shore does the castle of a certain laird stand? One paragraph names his castle, another says where it stands. The reader got 9 of 12 such questions right, and none of it counted, since no single passage said it."""
        self.library(("Alan Voss", "Sir Alan Voss was the tenth laird of Skelmor and lived at Skelmor Castle."), ("Skelmor Castle", "Skelmor Castle stands on the eastern shore of Loch Tarn."))
        unread = lambda told: "RESULT: the western shore" if "eastern shore" not in told else "RESULT: the eastern shore of Loch Tarn"         # whoever has the passages in view goes by them
        for asked, said in (("On which shore does the castle of the tenth laird of Skelmor stand?", "the eastern shore of Loch Tarn"), ("Does the castle of the tenth laird of Skelmor stand on a loch?", "Yes, on Loch Tarn.")):
            self.speak(understand=meant(steps=[{"how": "look up", "what": "castle tenth laird Skelmor shore"}]), answer="the western shore\nRESULT: the western shore", opinion=unread,
                       read={"found": True, "finding": "Sir Alan Voss was the tenth laird of Skelmor, and Skelmor Castle stands on the eastern shore of Loch Tarn.", "source": 1, "answer": said, "search": ""})
            view = self.ask(asked)
            step = self.trail(view, "look up")[0]
            self.assertEqual((step["status"], {q["url"] for q in step["quotes"]}), ("found", {"https://example.org/Alan_Voss", "https://example.org/Skelmor_Castle"}), asked)
            self.assertEqual((view["basis"]["result"], "source" in view["basis"]["ground"]), (said, True), asked)
        self.speak(understand=meant(steps=[{"how": "look up", "what": "castle tenth laird Skelmor shore"}]), answer="the western shore\nRESULT: the western shore", opinion=unread,
                   read={"found": True, "finding": "Sir Alan Voss was the tenth laird of Skelmor, and Skelmor Castle stands on the eastern shore of Loch Tarn.", "source": 1, "answer": "the shore of Loch Ness", "search": ""})
        view = self.ask("On which shore does the castle of the tenth laird of Skelmor stand, if any?")
        self.assertNotEqual(view["basis"]["result"], "the shore of Loch Ness")              # what the passages do not hold is no answer of theirs

    def test_what_a_source_says_is_kept_though_it_settles_nothing(self):
        """Is it plausible that a baseball player earned a red card? His page said what he plays. Whoever read it said that the sources do not settle the question, which was true, and the one fact that decides it was thrown away with that."""
        self.library(("Ada Lumen", "Ada Lumen is a professional chess player for the Riga club. She learned the game from her aunt."))
        knowing = lambda told: "She plays chess, and nobody scores a touchdown at chess.\nRESULT: No" if "chess player" in told else "Yes\nRESULT: Yes"
        self.speak(understand=meant(steps=[{"how": "look up", "what": "Ada Lumen"}]), answer=knowing, opinion=knowing, read={"found": False, "finding": "Ada Lumen is a professional chess player for the Riga club.", "source": 1, "answer": "", "search": ""})
        view = self.ask('Is the following sentence plausible? "Ada Lumen scored a touchdown."')
        step = self.trail(view, "look up")[0]
        self.assertEqual((step["status"], step["quotes"][0]["words"]), ("found", "Ada Lumen is a professional chess player for the Riga club."))
        self.assertEqual(view["basis"]["result"].lower(), "no")             # what EIC said before it knew of this has no vote against what it says now
        self.assertIn("inferred", view["basis"]["ground"])
        self.assertNotIn("knowledge", view["basis"]["ground"])
        self.speak(understand=meant(steps=[{"how": "look up", "what": "Ada Lumen"}]), answer="Yes\nRESULT: Yes", opinion="Yes\nRESULT: Yes", read={"found": False, "finding": "The sources do not mention any touchdown or any game of football.", "source": 1, "answer": "", "search": ""})
        view = self.ask('Is the following sentence plausible? "Ada Lumen scored a second touchdown."')
        self.assertEqual(self.trail(view, "look up")[0]["status"], "nothing")                # that the sources say nothing is no finding

    def test_what_a_request_brings_along_is_read_part_by_part_before_an_answer_goes_out(self):
        """What did somebody launch? It stood in the fourth of ten paragraphs that came with the question, and the answer that went out named a show from another of them. Nobody had traced it in the text."""
        tale = " It has been written about in many books, and people still tell of it in the evenings when the work is done."
        parts = [f"{name}\n{name} is a {what} from {place}.{more}{tale * 3}" for name, what, place, more in (("Mara Venn", "weaver", "Ostend", ""), ("Tobin Hale", "baker", "Ghent", " He launched a bakery in 1929."),
                                                                                                           ("Ilse Drum", "pilot", "Bergen", " She launched the first night mail flight to Tromso in 1931."), ("Karl Moth", "printer", "Leiden", ""))]
        self.speak(understand=meant(), answer="a bakery\nRESULT: a bakery", opinion=lambda told: "RESULT: the first night mail flight to Tromso" if "Now my request:" in told else "RESULT: a bakery", read={"found": True, "finding": "Ilse Drum launched the first night mail flight to Tromso in 1931.", "source": 1, "answer": "the first night mail flight to Tromso", "search": ""})
        view = self.ask("\n\n".join(parts) + "\n\nWhat did Ilse Drum launch?\n\nEnd with a line that holds only the final answer.", within=300)
        step = self.trail(view, "look up")[0]
        self.assertEqual((step["status"], [q["url"] for q in step["quotes"]][:1]), ("found", ["part 3 of your text"]))
        self.assertEqual((view["basis"]["result"], "source" in view["basis"]["ground"]), ("the first night mail flight to Tromso", True))
        self.assertIn("part 3 of your text", " ".join(view["basis"]["sources"]))
        read = [told for part, told, _ in self.voice.heard if part == "read"]
        self.assertIn("What did Ilse Drum launch?", read[0])
        self.assertLess(sum(f"{name} is a" in read[0] for name in ("Mara Venn", "Tobin Hale", "Karl Moth")), 3)          # the parts that say most about what is asked, and not all of it once more

    def test_a_document_that_comes_with_a_request_is_read_before_anybody_answers(self):
        """A study came as a PDF with the question what it had measured. A request with files went to the research workshop, which looks at tables of data and never at what a document says."""
        tale = "It has been written about in many books, and people still tell of it in the evenings."
        study = printed(f"A study of pumps\n{tale}\n{tale}", f"Methods\n{tale}\nThe pumps ran for 40 days.", f"Results\nThe alarm of the Harrow pump sounded at 312 mmHg in the line.\n{tale}")
        self.speak(understand=meant(), answer="I cannot see the study.\nRESULT: 250 mmHg", opinion=lambda told: "RESULT: 312 mmHg" if "312" in told else "RESULT: 250 mmHg",
                   read={"found": True, "finding": "The alarm of the Harrow pump sounded at 312 mmHg in the line.", "source": 1, "answer": "312 mmHg", "search": ""})
        view = self.ask("At which pressure did the alarm of the Harrow pump sound in this study?", files=[("study.pdf", study)], within=300)
        step = self.trail(view, "look up")[0]
        self.assertEqual((step["status"], step["quotes"][0]["url"], step["quotes"][0]["words"]), ("found", "page 3 of study.pdf", "The alarm of the Harrow pump sounded at 312 mmHg in the line."))
        self.assertEqual((view["basis"]["result"], "source" in view["basis"]["ground"], "knowledge" in view["basis"]["ground"]), ("312 mmHg", True, False))
        self.assertIn("page 3 of study.pdf", " ".join(view["basis"]["sources"]))
        self.assertEqual(next(part for part, _, _ in self.voice.heard if part in ("answer", "read", "opinion")), "read")          # nobody was asked what a study says that they had not seen
        self.assertNotIn("goal", " ".join(s["how"] for s in view["steps"]))                 # and nobody took it for a piece of work on data
        self.speak(read={"found": True, "finding": "The alarm is set to 290 mmHg.", "source": 1, "answer": "290 mmHg", "search": ""}, opinion="RESULT: 290 mmHg")
        notes = self.ask("What does my note say the alarm is set to?", files=[("note.txt", f"{tale}\nThe alarm is set to 290 mmHg.".encode())], within=300)
        self.assertEqual(self.trail(notes, "look up")[0]["quotes"][0]["url"], "page 1 of note.txt")

    def test_what_the_model_says_it_does_not_know_is_not_answered_with_a_guess(self):
        """Asked for a share that it did not hold, the model said in full that it did not know. Its first thought, which it had been made to give, went out as the answer all the same."""
        said = "I do not know which share it samples, and I would have to look that up."
        self.library(("Kessel tube", "A Kessel tube is a thin tube for taking a sample."))
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        sought = "I could not find out which share it samples."
        self.speak(understand=meant(steps=[{"how": "look up", "what": "Kessel tube sampled share"}], guess="50 to 70 percent", odds={"guess": 0.07}), answer=lambda told: f"{sought if 'This could not be found out.' in told else said}\nRESULT: unknown",
                   opinion="It might be about a third.\nRESULT: 40 percent", read=nothing, again={"missing": "The share that it samples.", "kind": "knowledge", "steps": [{"how": "look up", "what": "Kessel tube share of surface"}]})
        view = self.ask("Which share of the surface does a Kessel tube sample? Say so if you do not know it.", within=300)
        self.assertEqual((view["answer"], view["basis"]["result"], view["confidence"] <= 0.2), (sought, None, True))           # the books were opened and held nothing: that is said, and no guess with it
        self.assertEqual([[part for part, _, _ in self.voice.heard].count(part) for part in ("answer", "opinion")], [2, 0])          # nobody was pressed for a guess: a fact that is not known cannot be thought up
        self.speak(again={"missing": "The share that it samples.", "kind": "knowledge", "steps": [{"how": "reason", "what": "think about the share"}]})
        view = self.ask("Which share of the surface does a Kessel tube sample at least? Say so if you do not know it.", within=300)
        self.assertEqual((view["answer"], self.voice.count("opinion"), self.voice.count("program")), (sought, 0, 0))           # nor once thinking is planned instead: it said itself that the answer rests on what a reference work would hold
        with patch.object(Q, "places", lambda: []):
            self.voice.heard.clear()
            view = self.ask("Which share of the surface does a Kessel tube sample in all? Say so if you do not know it.", within=300)
            self.assertEqual((view["answer"], view["basis"]["result"], view["confidence"] <= 0.2), (said, None, True))        # with no book to open its own words say all there is to say
            self.assertEqual([self.voice.count(part) for part in ("answer", "again")], [1, 0])                                  # and nobody is asked to write them once more in other words, or to plan again where no plan can lead to a book
        self.speak(understand=meant())
        open_ = self.ask("Which share of the surface would a Kessel tube sample if it were twice as long? Say so if you do not know it.", within=300)
        self.assertEqual((open_["answer"], open_["basis"]["result"], self.voice.count("opinion") > 0), (sought, None, True))         # where it may be worked out, it is. But what the same head offers after "I do not know" is a guess, and no guess goes out
        lines = self.mind.thinking.lines(self.mind._request(view["id"]), [*self.mind.thinking.trail(view["id"]), {"id": "x", "way": "opinion", "status": "found", "answer": "", "body": {"bare": "40 percent", "ground": "reasoned"}}])
        self.assertEqual([(result, ground) for result, ground, _, _ in lines], [("40 percent", "guesswork")])           # what it offers when it is pressed, with nothing new in view, is a guess, and its first thought is none
        guessed, known = [{"sure": 0.15, "result": "40 percent", "lines": [{"ground": "guesswork"}]}, {"sure": 0.85, "result": "40 percent", "lines": [{"ground": "source"}]}]
        trail = self.mind.thinking.trail(view["id"])
        self.assertEqual([bool(self.mind.thinking.withheld(trail, best)) for best in (None, guessed, known)], [True, True, False])            # a guess is not put in the place of its words, and a finding is
        self.speak(read=lambda told: time.sleep(4) or nothing, understand=lambda told: time.sleep(1.5) or meant())         # its own answer is there before the request is understood, so the book is opened: on a busy machine the two had come back the other way round, and no book was open
        late = self.ask("Which share of the surface does a Kessel tube sample at most? Say so if you do not know it.", wait=11, within=11)
        self.assertEqual(late["answer"], said)              # also when the time is up while a book is still open: that it does not know says more than that the time ran out
        self.speak(understand=lambda told: time.sleep(1.5) or meant(abstain=True))
        late = self.ask("Which share of the surface does a Kessel tube sample at the very most? Say so if you do not know it.", wait=11, within=11)
        self.assertEqual(late["answer"], thinking.SILENT)           # and under the person's order for that case EIC's own plain words go out then: the time running out makes the model's words no more than they were
        self.speak(read={"found": True, "finding": "A Kessel tube samples 6 to 20 percent of the surface.", "source": 1, "answer": "6 to 20 percent", "search": ""}, understand=meant())
        self.library(("Kessel tube", "A Kessel tube is a thin tube for taking a sample. A Kessel tube samples 6 to 20 percent of the surface."))
        found = self.ask("Which share of the surface does a Kessel tube sample, as far as is known? Say so if you do not know it.", within=300)
        self.assertIn("6 to 20 percent", found["answer"])            # what a source says is said, whatever the head did not know
        self.assertIn("source", found["basis"]["ground"])

    def test_what_is_withheld_goes_out_in_plain_words_and_not_in_those_of_a_draft_that_guesses(self):
        """Where EIC withheld an answer it handed over the model's own first words. Of 31 such answers three said that they did not know and named a result all the same, and whoever read them counted each as a wrong answer.
        On 12 of 32 the order for that case had not even been read: it was read where a result stood below one chance in two, and there was no result at all.
        A laboratory that cannot validate a result reports that there is none. It does not release the value with a remark beside it, because whoever reads the report acts on the value."""
        wish, alike = "If you do not know, say so: that is better than a wrong answer.", "Give me your best guess even if you are not sure."
        hedge = "I have no way to look this up, and I should not guess. I can tell you that it was first lit in 1871. But I am not sure of that."
        nothing = {"steps": "It rests on a date that I would have to remember.", "reached": False, "result": ""}
        looks = lambda: (self.voice.count("unsure"), self.voice.count("order"))
        plans = [meant(steps=[{"how": "look up", "what": "light first lit"}], guess="1868", odds={"guess": 0.2}), meant(steps=[{"how": "look up", "what": "light first lit"}])]
        with patch.object(Q, "places", lambda: []):
            for plan, where in zip(plans, ("harbour", "island")):
                asks = f"In which year was the {where} light first lit?"
                reading = (lambda asks, wait: lambda told: time.sleep(wait) or {"asks": asks, "unsure": wish})(asks, 1.5 * (where == "island"))             # once it takes a while to read: nothing goes out meanwhile
                self.speak(understand=plan, answer=f"{hedge}\nRESULT: unknown", derive=nothing, unsure=reading, order={"wants": "say so"})
                before = looks()
                view = self.ask(f"{asks} {wish}", within=300)
                self.assertEqual((view["status"], view["answer"], view["basis"]["result"], view["note"]), ("delivered", thinking.SILENT, None, None), where)         # EIC's own plain words, and no year in them
                self.assertEqual((looks(), self.mind._request(view["id"])["meaning"]["wish"]), ((before[0] + 1, before[1] + 1), wish), where)       # the order was read although no result stood below one chance in two: there was none at all
                self.assertLess(view["confidence"], 0.2)
            asks = "In which year was the pier light first lit?"
            for said, back in (({"asks": asks, "unsure": "none of them"}, None), ({"asks": asks, "unsure": alike}, {"wants": "answer anyway"})):
                self.speak(understand=plans[1], unsure=said, order=back or {"wants": "say so"})
                plain = self.ask(f"{asks} {alike}", within=300)
                self.assertEqual((plain["answer"], plain["confidence"] < 0.2), (hedge, True), said)            # nothing was ordered for that case, so the model's own words go out as they did: at a certainty that says what they are worth
                asks = asks.replace("pier", "quay")
            before = looks()
            self.assertEqual((self.ask("In which year was the mole light first lit?", within=300)["answer"], looks()), (hedge, before))          # one sentence asks, and there is no other that could order anything
            self.speak(understand={**plans[1], "abstain": True})
            self.assertEqual((self.ask(f"In which year was the reef light first lit? {wish}", within=300)["answer"], looks()), (thinking.SILENT, before))           # what was noted at admission is not looked for again
        best = {"sure": 0.3, "result": "1871", "lines": [{"ground": "worked out"}]}
        self.assertEqual([thinking.Thinking.unsaid(meaning, found, said) for meaning, found, said in (({"wish": wish}, None, {"id": "x"}), ({"wish": wish}, best, None), ({"wish": wish}, None, None), ({"wish": ""}, None, {"id": "x"}), ({}, best, None),
                                                                                               ({"abstain": True}, None, {"id": "x"}), ({"wish": wish}, {**best, "sure": 0.6}, None))], [True, True, False, False, False, True, False])

    def test_what_follows_from_the_request_itself_is_worked_out_before_it_is_called_unknown(self):
        """Asked for something that followed from what the question itself defined, EIC answered that it did not have it and stopped: its plan had the question down as a fact for a book, and no book could be opened.
        The language model alone began with the same words, reasoned on from the definitions in the question, and was right. A value that is not in the chart but follows from values that are is calculated."""
        said, right = "I do not have that audit, and I would have to look the time up.", "It was 7 minutes, from arrival at 10:02 to the first tracing at 10:09."
        asks = "The audit calls the minutes from arrival to the first tracing the door time. A patient arrived at 10:02 and had the first tracing at 10:09. What was the door time"
        steps = {"steps": "The request says what the door time is: the minutes from arrival to the first tracing. From 10:02 to 10:09 are 7 minutes.", "reached": True, "result": "7 minutes"}
        plan = meant(steps=[{"how": "look up", "what": "door time in the audit"}], guess="12 minutes", odds={"guess": 0.3})
        self.speak(understand=plan, derive=lambda told: time.sleep(1.5) or steps, answer=lambda told: f"{right}\nRESULT: 7 minutes" if "7 minutes" in told else f"{said}\nRESULT: unknown")
        with patch.object(Q, "places", lambda: []):
            view = self.ask(f"{asks}? Say so if you do not know it.", within=300)
            self.assertEqual((view["answer"], view["basis"]["result"], view["basis"]["ground"], view["confidence"] >= 0.5), (right, "7 minutes", "worked out", True))          # it was worked out, and said, where the first answer had been that it is not known
            told = [told for part, told, _ in self.voice.heard if part == "derive"]
            self.assertEqual((len(told), T.tag("request", f"{asks}? Say so if you do not know it.") in told[0], said in told[0], "12 minutes" in told[0]), (1, True, False, False))         # once, however long it takes, by somebody who has the request and neither the first answer nor the first thought
            self.assertEqual(self.mind.telling(SimpleNamespace(subject=view["id"][:8], action="work out", now=None)), "working it out from what your request itself says")
            self.assertEqual(self.mind.thinking.lines(self.mind._request(view["id"]), self.mind.thinking.trail(view["id"]))[0][1:3], ("worked out", thinking.GROUNDS["worked out"]))            # how often that is right is counted like any other ground, and starts from what was counted
            for n, reply in enumerate(({"steps": "It rests on what the audit found, which I would have to remember.", "reached": False, "result": ""}, {"steps": "It may be a quarter of an hour.", "reached": False, "result": "15 minutes"},
                                       {"steps": "The steps lead nowhere.", "reached": True, "result": ""}, {"steps": "", "reached": True, "result": "unknown"})):
                self.speak(understand=plan, derive=reply, answer=lambda told: f"{right}\nRESULT: 7 minutes" if "7 minutes" in told else f"{said}\nRESULT: unknown")
                self.voice.heard.clear()
                none = self.ask(f"{asks}, case {n}? Say so if you do not know it.", within=300)
                self.assertEqual((none["answer"], none["basis"]["result"], none["confidence"] <= 0.2, self.voice.count("derive"), self.voice.count("opinion"), self.voice.count("answer")), (said, None, True, 1, 0, 1), reply)       # where the steps do not reach it, it stays unknown: nobody is asked twice, pressed for a guess, or made to write the same words again
                self.assertEqual([f["status"] for f in self.mind.thinking.trail(none["id"]) if f["way"] == "work out"], ["nothing"])          # and it stands in the record as a step that brought nothing
            self.assertFalse(self.mind.thinking.derived(none["id"], None))             # one that was cut short brought nothing either
            self.assertEqual([f["status"] for f in self.mind.thinking.trail(none["id"]) if f["way"] == "work out"], ["nothing"] * 2)
        self.speak(understand=plan, derive=steps, answer=f"{said}\nRESULT: unknown", read={"found": False, "finding": "", "source": 0, "answer": "", "search": ""}, note={"notes": []})
        self.voice.heard.clear()
        sent = self.ask(f"{asks} in this audit? Say so if you do not know it.", files=[("audit.pdf", printed("A page about the weather.", "A page about the roof."))], wait=6, within=300)
        self.assertEqual((sent["status"], (sent["basis"] or {}).get("result"), self.voice.count("derive")), ("delivered", None, 0))               # nor from the request alone where the person sent a document: whoever works it out there has to have it before them
        self.assertEqual(T.derive(SimpleNamespace(say=lambda *a, **k: {"steps": " a ", "reached": True, "result": " 7 minutes "}), {"text": "x"}, Event()), {"text": "a", "bare": "7 minutes"})
        self.assertEqual(T.derive(SimpleNamespace(say=lambda *a, **k: {}), {"text": "x"}, Event()), {"text": "", "bare": ""})
        self.assertEqual(T.derive(SimpleNamespace(say=lambda *a, **k: {"steps": "It may be so.", "reached": False, "result": "15 minutes"}), {"text": "x"}, Event()), {"text": "It may be so.", "bare": ""})
        self.speak(understand=plan, derive=steps, answer="")
        self.voice.heard.clear()
        with patch.object(Q, "places", lambda: []):
            self.ask(f"{asks}, as far as anybody can say?", wait=4, within=300)
            self.assertEqual((self.voice.count("answer") > 0, self.voice.count("derive")), (True, 0))             # nothing is worked out where nobody has said that they do not know: an answer that never came is no "I do not know"

    def test_a_figure_that_was_read_off_its_page_is_written_up_without_the_whole_document(self):
        """Asked for three figures from a manuscript of 45 pages, EIC read them on its page 9 after 53 seconds. Whoever then wrote the one line of the answer had 8,000 word parts of the manuscript laid before
        them and read for 239 seconds. Before that the same question had taken 42 seconds in all."""
        tale = "\n".join(["It has been written about in many books, and people still tell of it in the evenings by the fire."] * 6)
        pages = [f"A study of pumps\n{tale}", f"Methods\n{tale}\nTwelve pumps were tried in all.", f"Results\n{tale}"]
        self.speak(understand=meant(steps=[{"how": "look up", "what": "pumps tried"}]), opinion="RESULT: unknown",
                   read=lambda told: {"found": True, "finding": "Twelve pumps were tried in all.", "source": 1, "answer": "twelve", "search": ""} if "Twelve pumps were tried" in told else {"found": False, "finding": "", "source": 0, "answer": "", "search": ""},
                   answer=lambda told: "Twelve pumps were tried.\nRESULT: twelve" if "twelve" in told else "I cannot see that.\nRESULT: unknown")
        view = self.ask("How many pumps were tried in this study?", files=[("study.pdf", printed(*pages))], within=300)
        told = next(said for part, said, _ in reversed(self.voice.heard) if part == "answer")
        self.assertEqual((view["answer"], view["basis"]["ground"], view["basis"]["sources"]), ("Twelve pumps were tried.", "source", ["study.pdf, page 2 of study.pdf"]))
        self.assertTrue("study.pdf: 3 pages." in told and "Twelve pumps were tried in all." in told and "[page 3 of study.pdf]" not in told and "Results" not in told)         # told what came and what was found in it, and not handed all of it
        self.assertEqual([sort for sort in self.mind.hazard if sort.startswith("compose")], ["compose|"])             # which is the writing of three lines, and is counted as that

    def test_whoever_looks_for_another_way_is_told_where_a_finding_stands(self):
        """Three figures had been read on page 9 of the manuscript that came with the request. The step that says what is still missing was told "look up: what you sent -> 17 functions, …", replied that the figures
        were guessed and that nobody had opened the manuscript, and had the library searched and a program written to open the file."""
        view = self.ask("How many functions does the study name?")
        r, thinking = self.mind._request(view["id"]), self.mind.thinking
        trail = [{"way": "look up", "what": "what you sent", "status": "found", "answer": "It names 17.", "body": {"bare": "17 functions", "quotes": [{"words": "17 functions · 28 dependencies", "url": "page 9 of study.pdf, part 1"}]}},
                 {"way": "look up", "what": "functions of the study", "status": "nothing", "answer": None, "body": {"bare": None, "quotes": []}}, {"way": "opinion", "what": "at length", "status": "found", "answer": "Perhaps 12.", "body": {"bare": "12"}}]
        thinking.reconsidering(r, r["meaning"], r["need"], trail, self.voice).voice(Event())
        told = next(told for part, told, _ in reversed(self.voice.heard) if part == "again")
        self.assertIn("look up: what you sent -> 17 functions It stands in page 9 of study.pdf, part 1: “17 functions · 28 dependencies”", told)
        self.assertIn("look up: functions of the study -> nothing\nopinion: at length -> 12", told)             # and what was not found, or only thought, is told as that

    def test_what_was_read_off_a_page_is_read_back_against_it(self):
        """Three figures had been read off page 40 of a manuscript after 67 seconds. The second opinion of somebody who was told them put two percentages in brackets behind them, the fuller wording was taken
        for a rival result, and the right figures went out after 227 seconds as "The ways I tried do not agree well enough for me to be sure of this"."""
        tale = "\n".join(["It has been written about in many books, and people still tell of it in the evenings by the fire."] * 6)
        pages = [f"A study of pumps\n{tale}", f"Methods\n{tale}\nTwelve pumps were tried in all.", f"Results\n{tale}\nNone of them ran for longer than 40 days."]
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        reads = lambda told: {"found": True, "finding": "Twelve pumps were tried in all.", "source": 1, "answer": "twelve", "search": ""} if "Twelve pumps were tried" in told else nothing
        writes = lambda told: "Twelve pumps were tried.\nRESULT: twelve" if "twelve" in told else "I cannot see that.\nRESULT: unknown"
        self.mind.state.memo("set point", -0.9)                 # a memory whose experience is that it said 85 in 100 where 70 turned out right: one reading of a page is not enough for it
        try:
            for question, words, ground, least, most in (("How many pumps were tried in this study?", "Twelve pumps were tried in all.", "source + tested", 0.85, 1.0), ("How many pumps did this study try?", "Twelve pumps were surely tried.", "source", 0.6, 0.75)):
                self.speak(understand=meant(steps=[{"how": "look up", "what": "pumps tried"}], guess="about ten of them", odds={"guess": 0.3}), read=reads, answer=writes, opinion="Twelve of them (a dozen).\nRESULT: twelve (a dozen)", page={"verdicts": [{"says": "yes", "words": words}]})
                before = len(self.voice.heard)
                with patch.object(self.mind, "lasting", lambda action, stage, guess: guess):           # as long as nobody has seen how long such a step takes
                    view = self.ask(question, files=[("study.pdf", printed(*pages))], within=300)
                asked, told = [part for part, _, _ in self.voice.heard[before:]], {part: said for part, said, _ in self.voice.heard[before:]}
                self.assertEqual((view["answer"], view["basis"]["ground"], asked.count("page"), "opinion" in asked), ("Twelve pumps were tried.", ground, 1, False), asked)         # one step reads it back, and nobody who was only told it is asked what they think. A yes that stands nowhere on the page counts for nothing,
                self.assertNotIn("about ten", json.dumps(view["basis"]))            # and nor does a guess from before anybody had read the pages
                self.assertTrue(least < view["confidence"] < most, view["confidence"])
                self.assertTrue("[page 2 of study.pdf]" in told["page"] and "Twelve pumps were tried in all." in told["page"] and '<result number="1">\ntwelve' in told["page"] and "[page 3 of study.pdf]" not in told["page"], told["page"][-400:])       # the page it was read off, and the result
                self.assertEqual(view["basis"]["method"], "The pages you sent gave this result, and nothing else confirms it." if ground == "source" else "The pages you sent and a second reading of those pages by a step that had not seen the first came to the same result.")
                forecast = json.loads(self.mind.state.db.execute("SELECT forecast FROM event WHERE action='read back' AND subject=?", (view["id"],)).fetchone()[0])["seconds"]
                self.assertGreater(forecast, thinking.LENGTH["read back"] / self.mind.thinking.pace() + len(pages[1]) / 3 / M.READS - 0.1)           # its time counts the page that it has to read
            self.speak(understand=meant(steps=[{"how": "reason", "what": "what limits the study"}]), read=nothing, page={"verdicts": [{"says": "yes", "words": "None of them ran for longer than 40 days."}]},
                       answer=lambda told: "No pump ran beyond 40 days (page 3).\nRESULT: 40 days" if "longer than 40 days" in told else "Please send me the study.\nRESULT: unknown")
            before = len(self.voice.heard)
            view = self.ask("For how long did the pumps of this study run at most?", files=[("study.pdf", printed(*pages))], within=300)
            told = {part: said for part, said, _ in self.voice.heard[before:]}
            self.assertEqual((view["answer"], view["basis"]["ground"], view["confidence"] > 0.5), ("No pump ran beyond 40 days (page 3).", "document + tested", True), view["confidence"])           # an answer from the desk is held against the pages that it names
            self.assertTrue("[page 3 of study.pdf]" in told["page"] and "[page 2 of study.pdf]" not in told["page"])
        finally:
            self.mind.state.memo("set point", 0.0)
        r, page = self.mind._request(view["id"]), [("page 2 of study.pdf", "Methods\nTwelve pumps were tried in all, with the re-\nported settings."), ("page 3 of study.pdf", "Results\nNone of them ran for longer than 40 days.")]
        for verdicts, holds in (([{"says": "yes", "words": "Twelve pumps were tried in all, with the reported settings. … None of them ran for longer than 40 days."}, {"says": "no", "words": "Twelve pumps were tried ... longer than 40 days."}], [True, False]),          # as it was copied, whatever the printer did to the line, and in pieces where the copy says so
                                ([{"says": "yes", "words": "Twelve pumps were tried in all … and thirteen more were surely bought."}, {"says": "yes", "words": "in all … 40 days."}], [None, None]),            # every piece has to stand there, and a piece of two words stands anywhere
                                ([{"says": "yes", "words": "Twelve pumps were tried in all."}, {"says": "no", "words": "Twelve pumps were tried in all."}], [True, False]), ([{"says": "cannot tell", "words": "Twelve pumps were tried in all."}], [None, None]),
                                ([{"says": "no", "words": "Eleven pumps were tried in all."}, {"says": "yes", "words": ""}], [None, None]), ({}, [None, None])):
            self.speak(page={"verdicts": verdicts} if verdicts else {})
            self.assertEqual(T.on_the_page(self.voice, r, ["twelve", "eleven"], page, Event())["holds"], holds)             # a no needs its place on the page as a yes does, and whoever says nothing has said nothing

    def test_a_page_that_an_answer_names_is_held_against_that_page(self):
        """Asked for three limits of a manuscript with the page of each, the writer took all three rightly from one section and put "page 28" behind each. The section stood on page 27, under that page's marker,
        and a second reader passed the answer."""
        tale = "\n".join(["It has been written about in many books, and people still tell of it in the evenings by the fire."] * 6)
        pages = [f"A study of pumps\n{tale}", f"Methods\n{tale}\nTwelve centrifugal pumps were mounted on a concrete bench and driven by diesel engines.", f"Results\n{tale}\nNone of the bearings lasted beyond forty days of continuous running."]
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        right = "The study has two limits.\n1. Twelve centrifugal pumps were mounted on one concrete bench (page 2).\n2. No bearing lasted beyond forty days of continuous running (page 3)."
        for question, said, mends in (("What are the limits of this study of pumps? Name them and say on which page each stands.", right.replace("bench (page 2)", "bench (page 3)"), 1), ("Which limits does this study of pumps have? Give the page of each.", right, 0)):
            self.speak(understand=meant(steps=[{"how": "reason", "what": "the limits of the study"}], kind="text"), read=nothing, answer=lambda told: said if "centrifugal" in told else "No study was sent to me.")
            before = len(self.voice.heard)
            view = self.ask(question, files=[("study.pdf", printed(*pages))], within=300)
            asked, ways = [part for part, _, _ in self.voice.heard[before:]], [f["way"] for f in self.mind.thinking.trail(view["id"])]
            self.assertEqual((view["answer"], ways.count("mend"), asked.count("check")), (right, mends, 1), ways)           # a program finds the wrong label and puts it right, and the one reader who checks reads the answer with the right page
            self.assertEqual({f["body"]["by"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "check" and f["status"] == "failed"}, {thinking.PAGED} if mends else set())            # the page scan has its own name among the checks, and so its own record of false alarms
        own = [f"{said}\nPrinted for the works council.\n{n}" for n, said in enumerate(("Title\nalpha beta", "Twelve centrifugal pumps were mounted on a concrete bench and driven by diesel engines.",
                                                                                         "The twelve centrifugal pumps mounted there had bearings that lasted forty days of continuous running.", "Costs were counted in guilders."), 1)]
        parts, line = Q.pages("study.pdf", own), "Twelve centrifugal pumps were mounted and driven by diesel engines (page 3)."
        for said, off in ((line, [(line, 3, 2)]),               # what it says stands on page 2, and the 3 that is printed at the foot of page 3 is no word of it
                          ("Twelve centrifugal pumps were mounted on a bench (page 3).", []),            # page 3 holds more than half of it as well
                          ("Diesel engines on a concrete bench, bearings that lasted forty days, and costs counted in guilders (page 1).", []),         # it sums up three pages, and no one page holds most of it
                          ("Diesel engines (page 3).", []), ("Diesel engines were there on a bench (page 3).", []), ("Printed for the works council: diesel engines (page 3).", []),          # two or three words say too little, whatever small words and words of every page stand around them
                          (line.replace("page 3", "pages 3 and 4"), []), (line.replace("page 3", "page 9"), [])):             # two pages are not one label, and page 9 is none
            self.assertEqual(Q.mislabelled(said, parts), off, said)
        self.assertEqual(Q.mislabelled(line, [*parts, *Q.pages("other.pdf", own)]), [])
        self.assertEqual(Q.relabelled(f"First.\n{line}\nSee pages 3 and 4.", [(line, 3, 2)]), f"First.\n{line.replace('page 3', 'page 2')}\nSee pages 3 and 4.")
        begun = line.replace(" (page 3).", ". Page 3, second section.")             # a label reads the same at the head of a sentence: one of three wrong pages went out because it began with a capital
        self.assertEqual((Q.mislabelled(begun, parts), Q.relabelled(begun, [(begun, 3, 2)])), ([(begun, 3, 2)], begun.replace("Page 3", "Page 2")))

    def test_nobody_is_asked_about_a_document_without_it(self):
        """Asked for three limitations that a manuscript names, EIC looked through its best pages for one sentence that answers and found none. The request had been taken for one with a single right answer, and on that path
        the model was then asked in its own way, without the manuscript. After 245 seconds the answer ended: "Please share the manuscript and I'll extract those details for you"."""
        tale = "\n".join(["It has been written about in many books, and people still tell of it in the evenings by the fire."] * 6)
        pages = [f"A study of pumps\n{tale}", f"Methods\n{tale}\nOnly twelve pumps were tried.", f"Results\n{tale}\nNone of them ran for longer than 40 days."]
        blind, right = "Please send me the study, and I will look.\nRESULT: unknown", "It is limited to twelve pumps, 40 days."
        nothing = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        writes = lambda told: f"{right}\nRESULT: twelve pumps, 40 days" if "Only twelve pumps were tried." in told and "longer than 40 days" in told else blind
        for question, first in (("What limits this study of pumps?", {"guess": "too few pumps", "odds": {"too few pumps": 0.3}}), ("By what is this study of pumps limited?", {})):          # with a first thought of its own, and without one
            self.speak(understand=meant(steps=[{"how": "reason", "what": "what limits the study"}], **first), read=nothing, answer=writes, opinion=blind)
            before = len(self.voice.heard)
            view = self.ask(question, files=[("study.pdf", printed(*pages))], within=300)
            asked, told = [part for part, _, _ in self.voice.heard[before:]], {part: said for part, said, _ in self.voice.heard[before:]}
            self.assertEqual((view["answer"], view["basis"]["ground"], view["basis"]["sources"]), (right, "document", ["study.pdf (what you sent)"]), question)
            self.assertTrue("opinion" not in asked and asked.count("answer") == 1 and asked.index("read") < asked.index("answer"), asked)           # the pages are looked through first, then one head answers with them before it, once, and nobody is asked without them
            self.assertTrue("[page 3 of study.pdf]\nResults" in told["answer"] and "could not be found out" not in told["answer"], told["answer"][-300:])          # and whoever writes is not told beforehand that nothing was found
            self.assertEqual([f["body"]["ground"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "draft"], ["document"])
        thinking, r = self.mind.thinking, {**self.mind._request(view["id"]), "status": "open"}
        step = lambda i, way, status, answer, **body: {"id": str(i), "seq": i, "way": way, "what": Q.SENT if way == "look up" else None, "step": None, "status": status, "answer": answer, "body": body, "sure": None}
        trail = [step(1, "guess", "found", None, bare="too few pumps", ground="vague thought"), step(2, "look up", "found", "The study tried pumps.", bare=None, open=True, quotes=[], sources=[], searched=[], ground="source"),
                 step(3, "draft", "found", "I cannot tell from that.", bare=None, ground="inferred", settled=False, repeats=False, **{"from": ["2"]}), step(4, "opinion", "nothing", "I cannot tell.", bare=None, ground="thought", saw=True)]
        ordered = list(thinking.settling(r, {**r["meaning"], "one": True}, r["need"], trail, [], set(), self.voice))
        self.assertTrue(ordered and all(w.stage != "first" for w in ordered), [(w.action, w.stage) for w in ordered])            # nor where something was found in the pages that names no result, and a first thought is all there is beside it

    def test_a_document_that_came_lies_before_whoever_answers(self):
        """A study of 34 pages had come with a request. Looking through it for one sentence that answers found none, nobody further on was told that a study had come, and the answer began: "no document, paper, or dataset was supplied".
        Earlier, what a study says about its limits stood on three pages and in no one sentence. Looking for the passage found nothing, and then those who had never seen the study gave their opinion of it."""
        tale = "\n".join(["It has been written about in many books, and people still tell of it in the evenings by the fire."] * 6)         # a page holds far more than what is noted of it
        pages = [f"A study of pumps\n{tale}", f"Methods\n{tale}\nOnly twelve pumps were tried, which limits what the study can say.", f"Results\n{tale}",
                 f"Discussion\n{tale}\nNo pump ran for longer than 40 days, so nothing is known about wear.", f"Outlook\n{tale}\nAll pumps came from one maker, a limit of this study."]
        heard, right = [], "Twelve pumps only (page 2), none ran beyond 40 days (page 4), one maker (page 5)."

        def notes(told):
            heard.append(re.findall(r"page (\d) of study.pdf", told.split("</sent>")[-1]))
            found = [(n, line) for n, text in enumerate(re.findall(r"<source number=\"\d+\">\n(.*?)\n</source>", told, re.S), 1) for line in text.split("\n") if "limit" in line or "nothing is known" in line]
            return {"notes": [{"says": line, "source": n} for n, line in found] + [{"says": "The pumps were painted green.", "source": 1}]}         # and one thing that stands nowhere
        self.speak(understand=meant(steps=[{"how": "reason", "what": "the limits of the study"}], kind="text"), read={"found": False, "finding": "", "source": 0, "answer": "", "search": ""}, note=notes,
                   answer=lambda told: right if "twelve pumps" in told and "one maker" in told else "No study was sent to me.", opinion="RESULT: I cannot see it")
        view = self.ask("What are the limits of this study of pumps? Name them and say on which page each stands.", files=[("study.pdf", printed(*pages))], within=300)
        whole = view
        self.assertEqual(view["answer"], right)                 # whoever answers has the study before them, page by page
        self.assertEqual((view["basis"]["ground"], view["basis"]["sources"], "what you sent, as EIC read it" in view["basis"]["method"]), ("document", ["study.pdf (what you sent)"], True))             # and the person is told that it rests on that
        told = {part: said for part, said, _ in self.voice.heard}
        self.assertTrue("study.pdf: 5 pages." in told["understand"] and "It begins: A study of pumps" in told["understand"] and "one maker" not in told["understand"])            # whoever takes the request in is told what came and how it begins, and does not read all of it
        self.assertTrue("[page 5 of study.pdf]\nOutlook" in told["answer"] and "one maker" in told["check"] and "says nothing came" in told["check"])           # whoever answers and whoever checks have it before them
        self.assertEqual((heard, self.trail(view, "look up")[-1]["status"]), ([], "nothing"))              # and nobody takes notes of what lies on the desk
        self.assertEqual(self.voice.sent["answer"][0]["content"].split("</sent>")[0], self.voice.sent["check"][0]["content"].split("</sent>")[0])          # it stands in front, in the same words for both, so that the model's server reads it once
        self.assertTrue('search is ""' in told["understand"] and "came with the request" in told["answer"] and "study.pdf: 5 pages." in told["read"] and told["check"].count("It begins: A study of pumps") == 1)           # each is told once, and what it means for their part
        before = len(self.voice.heard)
        self.speak(understand=meant(), answer="Four.\nRESULT: 4")
        self.ask("What is two and two?")
        self.assertTrue(len(self.voice.heard) > before and not any("<sent>" in said or "came with the request" in said for _, said, _ in self.voice.heard[before:]))           # and whoever sent nothing is asked as before
        short, wanting = "The pages before me do not name them all.", {"points": [], "faults": [], "missing": "the limits that stand on the other pages", "answered": False}
        self.speak(understand=meant(steps=[{"how": "reason", "what": "the limits of the study"}], kind="text"), answer=lambda told: right if all(words in told for words in ("twelve pumps", "40 days", "one maker")) else short,
                   check=lambda told: wanting if short in told else FINE)
        self.voice.desk = lambda: 700               # a reader before whom not all of it fits
        try:
            before = len(self.voice.heard)
            view = self.ask("What are the limits of this study of pumps? Name each and say on which page it stands.", files=[("study.pdf", printed(*pages))], within=300)
            step, told, asked = self.trail(view, "look up")[-1], {part: said for part, said, _ in self.voice.heard}, [part for part, _, _ in self.voice.heard[before:]]
            laid = re.findall(r"\[page (\d) of study.pdf\]", told["answer"])
            self.assertEqual((view["answer"], step["status"], sorted([*laid, *(n for group in heard for n in group)])), (right, "found", ["1", "2", "3", "4", "5"]))            # the pages that say most lie before whoever answers. Where they leave it open the others are read for notes, and none is read twice
            self.assertTrue(asked.index("answer") < asked.index("note") and asked.count("answer") == 2, asked)             # and nobody reads on before whoever has those pages before them has written
            entry = self.mind.thinking.entry[view["id"]]
            self.assertTrue(entry["parts"] <= 700 - entry["notes"] and entry["notes"] == 140, entry["parts"])            # what lies there leaves room for the notes on the rest
            self.assertTrue(0 < len(laid) < 5 and f"Laid out as they stand: page{'s' if len(laid) > 1 else ''} " in told["understand"] and all(q["url"][5] not in laid for q in step["quotes"]))             # each note with its page, and none that stands nowhere
            heard.clear()
            self.speak(answer="Twelve pumps only (page 2).", check=FINE)
            view = self.ask("Which limits does this study of pumps have? Name each with its page.", files=[("study.pdf", printed(*pages))], within=300)
            self.assertEqual((view["answer"], heard, self.trail(view, "look up")[-1]["status"]), ("Twelve pumps only (page 2).", [], "nothing"))            # and where they leave nothing open, nobody reads on
            thinking, r = self.mind.thinking, self.mind._request(view["id"])
            self.assertEqual((thinking.beyond(r, []), thinking.beyond(r, [{"way": "look up", "what": Q.SENT, "body": {"read": [3, 3]}}]), thinking.beyond(self.mind._request(whole["id"]), [])), (True, False, False))         # there is more to read once, and none where all of it lies there
            self.assertEqual(("The other pages are read where these leave open what is asked." in told["answer"], "compose|desk" in self.mind.hazard), (True, True))          # whoever writes knows that there is more, and how long writing with pages before one takes is counted by itself
        finally:
            del self.voice.desk
        material, stop = Q.pages("study.pdf", pages), Event()
        heard.clear()
        out = T.read_through(self.voice, {"text": "What are the limits of this study?", "need": {}, "meaning": {}}, {"asks": "the limits of the study"}, material, stop, most=150)
        self.assertEqual((len(heard), heard[0] != ["1"], [q["url"] for q in out["quotes"]]), (5, True, ["page 2 of study.pdf", "page 4 of study.pdf", "page 5 of study.pdf"]))         # what says most about the question is read first, and the notes stand in the order of the document
        heard.clear()
        short = T.read_through(self.voice, {"text": "What are the limits of this study?", "need": {}, "meaning": {}}, {"asks": "the limits of the study"}, material, stop, most=150, due=time.time() + 1)
        self.assertEqual((len(heard), short["read"]), (1, [1, 5]))                 # and where time is short, what has been read by then has to do
        heard.clear()
        fits = sum(2 * len(line) + len("page 2 of study.pdf") + 8 for line in ("Only twelve pumps were tried, which limits what the study can say.", "All pumps came from one maker, a limit of this study."))
        few = T.read_through(self.voice, {"text": "What are the limits of this study?", "need": {}, "meaning": {}}, {"asks": "the limits of the study"}, material, stop, most=150, room=fits)
        self.assertEqual((len(heard), [q["url"] for q in few["quotes"]], few["read"]), (3, ["page 2 of study.pdf", "page 5 of study.pdf"], [3, 5]))           # nor are more notes taken than can be laid before whoever writes: reading ends there
        fewer = T.read_through(self.voice, {"text": "What are the limits of this study?", "need": {}, "meaning": {}}, {"asks": "the limits of the study"}, material, stop, most=150, room=fits - 1)
        self.assertEqual([q["url"] for q in fewer["quotes"]], ["page 2 of study.pdf"])            # and a note too many is left out, the last taken first
        self.speak(understand=meant(steps=[{"how": "reason", "what": "the colour of the pumps"}]), note={"notes": []}, answer="I cannot see the study.\nRESULT: unknown", program="```python\nanswer = 'green'\n```")
        before = len(self.voice.heard)
        view = self.ask("Which colour do the pumps in this study have?", files=[("study.pdf", printed(*pages))], wait=4, within=300)
        self.assertEqual({part for part, _, _ in self.voice.heard[before:]} & {"opinion", "program", "prove"}, set())                # nobody who had not seen the study was asked what it says, even where it says nothing
        self.assertEqual((T.handed_back([["What does this manuscript say about its limitations?", 3]], "What does this manuscript say about its limitations? Name three."), T.handed_back("Paris", "What is the capital of France, if you know it?")), (True, False))
        self.assertFalse(T.handed_back("The line is checked for a kink before anything else is done.", "The line is checked for a kink before anything else is done.\n\nWhich sentence of this text names the first thing that is done to it?"))

    def test_a_page_for_every_part_of_the_request_lies_before_whoever_writes(self):
        """A report of 44 pages came with a request that named five things to take from it. Of the report, a fifth fits before one reader. The last thing asked stood in its tables,
        no page of them was laid out, and the answer said that the report holds no such figures, which whoever checked it, with the same pages before them, let pass."""
        texts = ["Income rose in the quarter, and income from fees rose with it.", "Income from lending fell in the quarter while income from trading rose.", "The margin on lending held in the quarter.", "Staff numbers stayed as they were.",
                 "Table 4. Regions. North 4.1 Harbour 7.3 Uplands 2.2", "The margin on lending by line of business, with the income beside it.", "Costs of the head office.", "Table 5. Regions and their costs. North 1.0 Harbour 2.0"]
        self.speak(understand=meant(kind="text"), read={"found": False, "finding": "", "source": 0, "answer": "", "search": ""}, note={"notes": []}, answer="The Harbour region stands at 7.3.", check=FINE)
        self.voice.desk = lambda: 110               # a reader before whom three of the eight pages lie
        view = self.ask("I am preparing a briefing for the board from this report. Give me the income and how it changed in the quarter, the margin on lending, and whether anything in here says how the Harbour region is doing.", files=[("report.pdf", printed(*texts))], within=300)
        entry = self.mind.thinking.entry[view["id"]]
        self.assertEqual((entry["on"], "Harbour 7.3" in entry["text"]), ([f"page {n} of report.pdf" for n in (2, 3, 5)], True))           # the one table that names the region is among them, though five pages say more about the request as a whole
        self.speak(understand=meant(), answer="The Harbour region stands at 7.3.\nRESULT: 7.3")           # and whoever reads it part by part first starts at the same pages, and not at the three that say most about its first sentences
        self.voice.heard.clear()
        self.ask("I am preparing a briefing for the board from this report. Give me the income and how it changed in the quarter, the margin on lending, and whether anything in here says how the Harbour region is doing." + " Read it through first.", files=[("report.pdf", printed(*texts))], within=300)
        shown = next(told for part, told, _ in self.voice.heard if part == "read").split("</request>")[-1]
        self.assertEqual([n for n, text in enumerate(texts, 1) if text in shown], [2, 3, 5])

    def test_what_a_person_sent_is_looked_for_in_what_they_sent_and_nowhere_else(self):
        """For 12 of 33 requests that came with a document EIC went on to its books and to an encyclopedia elsewhere, with search words taken from that document: 20 look-ups, 1598 seconds.
        19 brought nothing, and one brought a sentence about another year, which went into the draft as a finding. A value that stands in the chart is not looked up in a textbook,
        and nobody reads a patient's notes out in the library."""
        tale = "It has been written about in many books, and people still tell of it in the evenings by the fire."
        pages = [f"A report on pumps\n{tale}", f"Costs\n{tale}\nThe pumps cost 40 crowns each in the first year.", f"Faults\n{tale}\nNine pumps failed in the second year."]
        self.library(("Pumps", "A pump of this kind costs 90 crowns in most countries."))
        nothing, found, opened, look = {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}, {"found": True, "finding": "The pumps cost 40 crowns each in the first year.", "source": 1, "answer": "", "search": ""}, [], Q.look
        plan = meant(steps=[{"how": "look up", "what": "what pumps cost"}], kind="text")
        ways = lambda view: [(f["what"], f["status"]) for f in self.mind.thinking.trail(view["id"]) if f["way"] == "look up"]
        with patch.object(Q, "look", lambda place, *given, **more: opened.append(place) or look(place, *given, **more)):
            self.speak(understand=plan, read=nothing, answer="They cost 40 crowns each.", check=FINE)
            whole = self.ask("What do the pumps cost? Write a short account of it.", files=[("report.pdf", printed(*pages))], within=300)
            self.assertEqual((ways(whole), opened, whole["answer"]), ([(Q.SENT, "nothing")], [], "They cost 40 crowns each."))          # all of it lay before whoever wrote: nothing was left to look in, and no book was opened
            self.voice.desk, self.voice.reads = (lambda: 80), (lambda: 50.0)            # a reader before whom one page lies
            self.addCleanup(lambda: [delattr(self.voice, name) for name in ("desk", "reads") if name in vars(self.voice)])
            part = self.ask("What do these pumps cost? Write a short account of it.", files=[("report.pdf", printed(*pages))], within=300)
            self.assertEqual((ways(part), opened), ([(Q.SENT, "nothing"), ("what pumps cost", "nothing")], []))          # the pages that did not lie there were read for what the plan named, and no book was opened
            self.speak(understand=plan, read=found, answer="They cost 40 crowns each.", check=FINE)
            told = self.ask("What does one of the pumps cost? Write a short account of it.", files=[("report.pdf", printed(*pages))], within=300)
            self.assertEqual((ways(told), opened), ([(Q.SENT, "found")], []))            # their records have answered: a search that was planned before anybody had opened them is not gone
            r, later = self.mind._request(told["id"]), {"turn": 1, "steps": [{"how": "look up", "what": "which pumps failed", "turn": 1}]}
            again = list(self.mind.thinking.planned(r, r["meaning"], {**r["need"], **later}, self.mind.thinking.trail(told["id"]), [], self.voice))
            self.assertEqual([(w.action, w.gone[1]) for w in again], [("look up", "which pumps failed")])           # one that was planned after a draft was found wanting is gone, in the pages that did not lie there
            for name in ("desk", "reads"):
                delattr(self.voice, name)
            self.speak(understand=plan, read=nothing, answer="I do not know what they cost.", check=FINE)
            self.ask("What do pumps cost? Write a short account of it.", within=300)
            self.assertIn("library", opened)              # a request that brings nothing is looked up in the books as before

    def test_their_records_are_read_by_one_reader_and_only_for_as_long_as_leaves_time_to_write(self):
        """A report of 44 pages came with a request that allowed twenty minutes. Two readers went through it side by side, each at half the speed, until 55 seconds before the time was up.
        What had been found in it was never written down, and the answer was: "I could not work this out in the time there was."."""
        tale = "It has been written about in many books, and people still tell of it in the evenings by the fire."
        pages = [f"A report on pumps\n{tale}", f"Costs\n{tale}\nThe pumps cost 40 crowns each in the first year.", f"Faults\n{tale}\nNine pumps failed in the second year."]
        seen, nothing, all_of_it = {}, {"found": False, "finding": "", "bare": None, "quotes": [], "sources": [], "searched": [], "silent": [], "open": True, "read": [0, 0]}, [f"page {n} of report.pdf" for n in (1, 2, 3)]
        short, wanting = "The page before me does not say all of it.", {"points": [], "faults": [], "missing": "what the other pages say about the cost", "answered": False}
        self.speak(understand=meant(steps=[{"how": "look up", "what": "what the pumps cost"}], kind="text"), read={"found": False, "finding": "", "source": 0, "answer": "", "search": ""}, answer=[short, "They cost 40 crowns each."],
                   check=lambda told: wanting if short in told else FINE)             # the page on the desk leaves it open, so the others are read
        self.voice.desk, self.voice.reads = (lambda: 80), (lambda: 50.0)            # a reader before whom one page lies, and who reads 50 word parts a second
        self.addCleanup(lambda: [delattr(self.voice, name) for name in ("desk", "reads") if name in vars(self.voice)])
        with patch.object(T, "read_through", lambda *given, due=None, room=None, **more: seen.update(due=due, room=room, read=[where for _, where, _ in given[3]]) or nothing):
            view = self.ask("What do the pumps cost? Write a short account of it.", files=[("report.pdf", printed(*pages))], within=300)
        thinking, r = self.mind.thinking, self.mind._request(view["id"])
        entry = thinking.entry[view["id"]]
        self.assertEqual((view["answer"], entry["on"], sorted([*entry["on"], *seen["read"]])), ("They cost 40 crowns each.", ["page 2 of report.pdf"], all_of_it))           # what lies before whoever answers is not read for notes as well
        self.assertEqual((entry["notes"], seen["room"]), (16, 48))               # a fifth of the desk is kept for notes on the other pages, and no more notes are taken than fit there
        self.assertGreater(thinking.writing({**r, "sent": {"parts": 5000}}, self.voice), 100 + 5)            # reading what lies on the desk, then writing, then one look by somebody else
        sooner = thinking.due(r) - seen["due"]
        self.assertTrue(entry["parts"] / 50.0 + 5 < sooner < entry["parts"] / 50.0 + 40, sooner)           # and the reading for notes has to be over that much sooner than the thinking
        s = {"how": "look up", "what": "what the pumps cost", "turn": 0}
        read = thinking.trail(view["id"])
        plan = lambda mine, trail=read: list(thinking.planned(r, r["meaning"], {"steps": [s], "turn": 0}, [f for f in trail if f["step"] is None], mine, self.voice))
        self.assertEqual((len(plan([SimpleNamespace(stage="own text")])), len(plan([], [])), len(plan([]))), (0, 0, 1))             # one reader of their records at a time, and nobody looks elsewhere for what may stand in them, meanwhile or before
        with patch.object(T, "look_up", lambda *given, own=(), **more: seen.update(own=[where for _, where, _ in own]) or nothing):
            plan([])[0].voice(Event())
        self.assertEqual(sorted([*entry["on"], *seen["own"]]), all_of_it)            # and a later search goes through the pages that do not lie before whoever answers

    def test_the_test_that_the_plan_called_for_is_run_before_an_answer_goes_out(self):
        """A figure was to be named from its corner points. The plan said that a program should work it out. EIC's own answer came first, no second of waiting seemed worth a program, and the wrong answer went out after 29 of 300 seconds.
        Of 18 practice questions whose plan named a program or a source, eleven were answered without it."""
        self.library(("Peak", "The corners of the Peak make a kite."))
        for plan, more, ground in (("compute", {"program": "```python\nanswer = 'kite' if len(set(request.split()[-4:])) == 4 else 'pentagon'\n```"}, "program"),
                                   ("look up", {"read": {"found": True, "finding": "The corners of the Peak make a kite.", "source": 1, "answer": "kite", "search": ""}}, "source")):
            self.speak(understand=meant(steps=[{"how": plan, "what": "Peak corners figure"}]), answer="pentagon\nRESULT: pentagon", opinion="RESULT: pentagon", **more)
            with patch.object(thinking, "PRICE", 0.02):          # a slow machine, on which no test seems to be worth its time
                view = self.ask(f"Which figure do the corners of the Peak make ({plan})? a b c d")
            self.assertEqual({s["status"] for s in self.trail(view, plan)}, {"found"}, plan)
            self.assertIn(ground, view["basis"]["ground"])
        self.speak(understand=meant(steps=[{"how": "compute", "what": "Peak corners figure"}]), answer="pentagon\nRESULT: pentagon", opinion="RESULT: pentagon", program="```python\nanswer = 'kite' if len(set(request.split()[-4:])) == 4 else 'pentagon'\n```")
        with patch.dict(thinking.LENGTH, {"compute": 5500}):           # a program takes long here, so a second opinion is asked first. It agrees, and that is one witness heard twice
            view = self.ask("Which figure do the corners of the Peak make, however long it takes? a b c d", within=600)
        self.assertEqual(([s["how"] for s in view["steps"] if s["how"] in ("opinion", "compute")][:1], {s["status"] for s in self.trail(view, "compute")}), (["opinion"], {"found"}))
        self.speak(understand=meant(steps=[{"how": "look up", "what": "Peak corners figure"}]), answer="pentagon\nRESULT: pentagon", opinion="RESULT: pentagon")
        with patch.object(thinking, "PRICE", 0.02), patch.object(Q, "places", lambda: []):
            self.assertEqual(self.trail(self.ask("Which figure do the corners of the Peak make, with no book at hand? a b c d"), "look up"), [])

    def test_what_its_writer_says_has_no_single_right_answer_is_not_settled_like_a_fact(self):
        """A list of ten facts written without commas was read as a fact to look up. Its first answer was right after 29 seconds, and its writer said that there was no single right answer.
        Three more were asked, no two lists agreed, three look-ups found no such list, and after 275 seconds a first thought of eight words went out, with commas."""
        listed = "1 Paris is the seat of the government\n2 The Seine runs through it\n3 It has twenty districts"
        slow = lambda reply: lambda told, stop: (stop.wait(0.4), reply)[1]
        for last in ("understand", "answer"):       # whichever of the two comes later
            says = {"understand": meant(steps=[{"how": "know", "what": "three facts"}], guess="Paris facts: old, large, on the Seine"), "answer": f"{listed}\nRESULT: none"}
            self.speak(**{**says, last: slow(says[last])}, opinion="1 Paris is old\n2 It is large\n3 It is in France\nRESULT: none")
            self.voice.heard.clear()
            view = self.ask(f"Write a list of three facts about Paris without using commas, as the {last} comes last.")
            held = self.mind._request(view["id"])
            self.assertEqual((view["answer"], held["meaning"]["one"], self.voice.count("opinion")), (listed, False, 0), last)          # its own first answer goes out, checked against what was asked, and nobody is asked for one more list
            self.assertIn(thinking.MANY, json.dumps(held["truth"]))                             # why it was read anew can be followed
            self.assertIn("a check of the finished answer", " ".join(held["success"]["judged by"]))
        trail = lambda **body: [{"way": "draft", "status": "found", "answer": "A text.", "body": {"bare": None, "ground": "knowledge", "repeats": False, **body}}]
        self.assertEqual([thinking.Thinking.manifold(trail(**b)) for b in ({}, {"ground": "unfinished"}, {"bare": ""}, {"bare": "Paris"}, {"repeats": True})], [True, False, False, False, False])       # not: an answer that was cut off, one that
                                                    # did not know, one that names a result, and one that was written from what others had found

    def test_the_time_that_a_person_allows_is_used(self):
        """Whoever has said how long they will wait has given that time. All of it is worth the doubt they put up with, and a short while is never dearer than before."""
        price = thinking.Thinking.price
        self.assertEqual((price({}), price({"within": 10.0}), price({"within": None})), (thinking.PRICE,) * 3)
        self.assertAlmostEqual(price({"within": 300.0}), thinking.DOUBT / 300)
        self.assertAlmostEqual(price({"within": 300.0}, True), 0.3 * thinking.DOUBT / 300)
        seen = []
        for within in (None, 600):
            self.speak(understand=meant(steps=[{"how": "know", "what": "the seat"}]), answer="It is Paris.\nRESULT: Paris", opinion="RESULT: Paris", program="NONE", prove="NONE")
            with patch.object(thinking, "PRICE", 0.02):
                view = self.ask(f"Which city was the seat of the king ({within})?", **({"within": within} if within else {}))
            seen.append((view["basis"]["ground"], view["confidence"] >= SURE))
        self.assertEqual(seen, [("knowledge", False), ("knowledge + reasoned", True)])

    def test_a_program_that_breaks_is_mended(self):
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the root"}]), answer="12\nRESULT: 12", program=["```python\nanswer = squareroot(144)\n```", "```python\nimport math\nanswer = math.isqrt(144)\n```"])
        view = self.ask("What is the square root of 144?")
        self.assertEqual(view["basis"]["ground"], "knowledge + program")
        self.assertIn("NameError", next(told for part, told, _ in reversed(self.voice.heard) if part == "program"))


class Experience(Talk):
    def test_a_verdict_that_opened_a_request_again_can_be_taken_back_too(self):
        """A key said that a conclusion followed which did not. EIC's right answer was called wrong, with no word on what would be right, and the correction that it had been right after all was refused."""
        self.speak(answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon")
        held = lambda: {name: dict(self.mind.state.memo(name) or {}) for name in ("grounds", "patterns")} | {"set point": self.mind.state.memo("set point") or 0.0}
        asked = self.ask("What is the capital of country 7?")
        request, before = self.mind._request(asked["id"]), held()
        self.mind.report(asked["id"], False)                # "That is wrong", and nothing about what would be right: the request is open again
        again = self.mind._request(asked["id"])
        self.assertEqual((again["status"], again["answer"], [f["status"] for f in self.mind.thinking.trail(asked["id"]) if f["way"] == "draft"][:1]), ("open", None, ["refuted"]))
        view = self.mind.report(asked["id"], True)          # "I was wrong about that: your answer was right."
        self.assertEqual((view["status"], view["answer"], view["confidence"]), ("confirmed", asked["answer"], asked["confidence"]))
        after, lines = held(), request["basis"]["lines"]
        self.assertTrue(lines)
        for ground in {line["ground"] for line in lines}:   # each way has one outcome more, which is a right one: not a wrong one and a right one
            right, n = before["grounds"].get(ground, (0, 0))
            self.assertEqual(tuple(after["grounds"][ground]), (right + 1, n + 1), ground)
        self.assertEqual(self.mind.state.find("insight", "request=? AND status!='withdrawn'", (asked["id"],)), [])           # and nothing is left to think over about a mistake that was none
        now = self.mind._request(asked["id"])
        self.assertEqual(((now["need"] or {}).get("not"), [f["status"] for f in self.mind.thinking.trail(asked["id"]) if f["status"] == "refuted"]), (None, []))

    def test_outcomes_move_what_each_way_is_trusted_with(self):
        self.speak(answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon")
        before = self.mind.thinking.learned("knowledge", "general")
        for i in range(3):
            self.mind.report(self.ask(f"What is the capital of country {i}?")["id"], False, "Paris")
        self.assertLess(self.mind.thinking.learned("knowledge", "general"), before - 0.1)

    def test_an_outcome_that_is_taken_back_takes_back_what_it_taught(self):
        """An examiner read a note in its key as a part of the answer and called a right answer wrong. EIC held two sources to have misled it, and believed its own memory over the next source, which was right."""
        self.speak(answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon")
        held = lambda: {name: dict(self.mind.state.memo(name) or {}) for name in ("grounds", "patterns")} | {"set point": self.mind.state.memo("set point") or 0.0}
        open_ = lambda rid: self.mind.state.find("insight", "request=? AND status!='withdrawn'", (rid,))
        asked = self.ask("What is the capital of country 7?")
        request, before, trusted = self.mind._request(asked["id"]), held(), self.mind.thinking.learned("knowledge", "general")
        self.mind.report(asked["id"], False, "Paris")
        self.assertLess(self.mind.thinking.learned("knowledge", "general"), trusted)
        self.assertEqual(len(open_(asked["id"])), 1)        # a mistake to think over
        self.mind.report(asked["id"], True)                 # "I was wrong about that: your answer was right."
        after, lines = held(), request["basis"]["lines"]
        self.assertTrue(lines)
        for ground in {line["ground"] for line in lines}:   # each way has one outcome more, which is a right one: not a wrong one and a right one
            right, n = before["grounds"].get(ground, (0, 0))
            self.assertEqual(tuple(after["grounds"][ground]), (right + 1, n + 1), ground)
        right, n = before["patterns"].get(request["basis"]["ground"], (0, 0))
        self.assertEqual(tuple(after["patterns"][request["basis"]["ground"]]), (right + 1, n + 1))
        self.assertAlmostEqual(after["set point"], before["set point"] + 0.3 * (1 - request["confidence"]))         # and how sure it may be of itself is where one right answer puts it
        self.assertGreater(self.mind.thinking.learned("knowledge", "general"), trusted)
        self.assertEqual(open_(asked["id"]), [])            # nothing is left to think over of a mistake that was none
        self.mind.report(asked["id"], True)
        self.assertEqual(held(), after)                     # and what is said twice counts once

    def test_a_known_answer_is_shown_when_much_the_same_is_asked_in_other_words(self):
        self.speak(answer="blue\nRESULT: blue", opinion="RESULT: blue")
        self.mind.report(self.ask("What colour is the door of the Hartmann warehouse in Bremen?")["id"], False, "green")
        self.voice.heard.clear()
        self.speak(answer=lambda told: "green\nRESULT: green" if "Right answer: green" in told else "blue\nRESULT: blue", opinion=lambda told: "RESULT: green" if "Right answer: green" in told else "RESULT: blue")
        self.assertEqual(self.ask("Tell me which colour the Hartmann warehouse door in Bremen has.")["answer"], "green")

    def test_what_was_tried_out_and_worked_is_reckoned_with_and_not_read_out_at_every_request(self):
        """The ward's yearly figures hang in the office, and the chart at the bedside holds this patient's findings. Whoever took a request in was handed a table of EIC's own record each time: how often each
        kind of evidence had been right, over all work and for the last twelve kinds of it. On the builder's machine that was 521 word parts and nine seconds at every request. The instruction never spoke of
        the table, and on twenty practice requests the steps that were ordered came out the same without it in nineteen. The controller reckons with the same record, as numbers."""
        self.speak(answer="yes\nRESULT: yes", opinion="RESULT: yes")
        before = self.mind.thinking.learned("knowledge", "general")
        for thing in ("Is iron a metal?", "Do whales breathe air?", "Was Rome once a republic?"):
            self.mind.report(self.ask(thing)["id"], True)
        self.assertGreater(self.mind.thinking.learned("knowledge", "general"), before)
        self.voice.heard.clear()
        self.ask("Can penguins swim under ice?")
        taken = [told for part, told, _ in self.voice.heard if part == "understand"]
        self.assertEqual(len(taken), 1)
        self.assertNotIn("<experience>", taken[0])
        self.assertNotIn("right 3 of 3 times", taken[0])

    def test_what_went_right_again_and_again_needs_no_new_work_up(self):
        self.speak(answer=lambda told: f"{int(re.findall(r'(\d+) boxes', told)[-1]) * 12} eggs\nRESULT: {int(re.findall(r'(\d+) boxes', told)[-1]) * 12}")
        ask = lambda n: self.ask(f"A farm packs eggs, twelve to a box. How many eggs are in {n} boxes?")
        for n in (3, 5, 8):
            self.mind.report(ask(n)["id"], True)
        self.voice.heard.clear()
        view = ask(11)
        self.assertEqual((view["answer"], self.voice.count("understand")), ("132 eggs", 0))
        self.assertEqual((view["meaning"]["asks"], view["meaning"]["work"]), ("How many eggs are in 11 boxes?", "general"))
        self.assertEqual(self.trail(view, "understanding")[0]["what"], "as with earlier requests of this kind")
        self.mind.report(view["id"], False, "133")          # one failure ends the practice
        self.voice.heard.clear()
        ask(12)
        self.assertEqual(self.voice.count("understand"), 1)

    def test_certainty_is_put_right_by_what_turns_out(self):
        self.speak(answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon")
        before = self.mind.thinking.experience.steady(0.8)
        for place in ("Who built the old mill at Dorn?", "Where was the painter Hals born?", "What river runs through Kuldiga?"):
            self.mind.report(self.ask(place)["id"], False, "something else")
        self.assertLess(self.mind.thinking.experience.steady(0.8), before - 0.05)

    def test_a_check_that_cries_wolf_loses_its_say(self):
        held, by = self.mind.thinking.experience, "reading it against each point"
        self.assertLess(held.sound(by, False), 0.5)
        self.speak(understand=meant(kind="text"), answer="Hello\nRESULT: none", check={**FINE, "faults": [{"where": "Hello", "wrong": "It should be longer."}]})
        for name in ("Anna", "Boris", "Carla", "Dmitri", "Edda"):
            self.mind.report(self.ask(f"Write a greeting for {name}, who comes home today.")["id"], True)
        self.assertGreater(held.sound(by, False), 0.5)
        before = self.voice.count("answer")
        self.ask("Write a greeting for Frida, who comes home today.")
        self.assertEqual(self.voice.count("answer") - before, 1)            # and what it objects to is no longer written anew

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

    def test_what_was_told_is_thought_over_before_an_old_request_is_gone_back_to(self):
        """The debrief is held while the case is fresh. In a practice round a puzzle that had been called wrong stayed open for two hours, and as long as it did, nothing that EIC was told got thought over."""
        never = lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped"))
        self.speak(answer="Sydney\nRESULT: Sydney", opinion="RESULT: Sydney", reflect={"why": "It took the largest city for the capital.", "lesson": "Ask which city holds the parliament."})
        first = self.ask("What is the capital of Australia?")
        self.speak(again=never, answer=never, opinion=never)          # whatever is tried on it from now on comes to no end
        self.mind.report(first["id"], False)
        self.assertEqual(self.mind.overview()["to think over"], 1)                       # whoever looks sees what is still owed
        self.mind.state.set("request", first["id"], deadline=time.time() - 1)          # the person has stopped waiting for it
        self.settle(lambda: not self.mind.state.count("insight", "status='to think over'"), 15)
        note, parts = self.mind.state.find("insight")[0], lambda: [part for part, _, _ in self.voice.heard]
        self.assertEqual((note["text"], note["status"], self.mind.state.get("request", first["id"])["status"], self.mind.overview()["to think over"]), ("Ask which city holds the parliament.", "unproved", "open", 0))
        self.settle(lambda: "again" in parts()[parts().index("reflect"):], 15)          # and after that the old request is gone back to

    def test_a_lesson_that_does_not_help_is_replaced_once_and_never_used(self):
        self.speak(answer="70 kg\nRESULT: 70 kg", opinion="RESULT: 70 kg", reflect=lambda told: {"why": "It guessed.", "lesson": "Think harder." if "did not help" not in told else "Look closer."})
        self.mind.report(self.ask("How heavy is a patient of 70 pounds in kilograms?")["id"], False, "31.8 kg")
        end = time.monotonic() + 10
        while not self.mind.state.count("insight", "status='set aside'") and time.monotonic() < end:
            time.sleep(0.05)
        self.assertEqual([(n["text"], n["status"]) for n in self.mind.state.find("insight")], [("Look closer.", "set aside")])
        self.assertEqual(self.mind.thinking.experience.lessons(self.mind.state.find("request")[0]), [])

    def test_what_was_not_answered_in_time_teaches_as_well(self):
        slow = lambda told, stop: stop.wait(20) and (_ for _ in ()).throw(M.Cut("stopped"))
        self.speak(understand=slow, answer=slow)
        view = self.ask("How many legs has the beetle in the Hartmann collection?", wait=0.5)
        self.assertEqual(view["status"], "open")
        view = self.mind.report(view["id"], False, "6")
        self.assertEqual((view["status"], view["answer"]), ("refuted", None))
        self.assertEqual([(n["body"]["right"], n["status"]) for n in self.mind.state.find("insight")], [("6", "to think over")])
        with self.assertRaises(ValueError):
            self.mind.report(self.ask("And the ant?", wait=0.2)["id"], False)

    def test_an_answer_comes_before_the_time_is_up(self):
        """The likeliest result so far, or the plain statement that there is none."""
        slow = lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped"))
        for answer, said in (("Lyon\nRESULT: Lyon", "Lyon"), (slow, "I could not work this out in the time there was.")):
            self.speak(answer=answer, opinion=slow)
            began = time.monotonic()
            view = self.ask(f"What lies behind the hill {said[:3]}?", wait=thinking.LATE + 2, within=thinking.LATE + 2)
            self.assertEqual((view["status"], view["answer"]), ("delivered", said))
            self.assertLess(time.monotonic() - began, thinking.LATE + 2)
            self.assertLess(view["confidence"], thinking.SURE)

    def test_nobody_is_left_without_a_word_when_the_time_is_up(self):
        """A program that was thought about until the time was over had ended in silence."""
        slow = lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped"))
        self.speak(understand=meant(kind="code"), answer=slow, build=slow)
        with patch.object(thinking, "LONG", (0.2, 0)):
            view = self.ask("Write a function that doubles a number.\nassert double(2) == 4", wait=thinking.LATE + 2, within=thinking.LATE + 2)
        self.assertEqual((view["status"], view["answer"], view["confidence"]), ("delivered", "I could not work this out in the time there was.", 0.1))
        self.assertIn("No way that EIC tried led to a result", view["basis"]["method"])
        self.assertEqual(self.voice.begun["build"], "```python\n")               # whoever is asked for a program begins with it

    def test_half_a_work_up_says_more_than_the_first_impression(self):
        """Four minutes of thinking had been thrown away when the time was up, and the very first guess was handed over."""
        def answer(told, stop):
            if self.voice.begun["answer"]:
                return f"{self.voice.begun['answer']} Nome"
            while time.time() < self.voice.due["answer"] and not stop.wait(0.05):
                pass
            said = M.Said("It was not built in the south, and in the north there are only")
            said.cut = True
            return said
        self.speak(understand=meant(guess="Perth", odds={"guess": 0.3}), answer=answer, opinion=lambda told, stop: stop.wait(30) and "")
        view = self.ask("Where was the first of these built?", wait=thinking.LATE + 6, within=thinking.LATE + 6)
        self.assertEqual((view["status"], view["answer"], view["basis"]["result"]), ("delivered", f"Nothing that I tried confirms this. Take it as my best guess.\n\nIt was not built in the south, and in the north there are only{T.UP} Nome", "Nome"))          # half a thought is likelier wrong than right, and the answer says so first
        self.assertIn("not finished thinking about", view["basis"]["method"])

    def test_whoever_checks_hears_where_the_quoted_words_stand(self):
        """EIC was asked to avoid a word, avoided it in every sentence, and then explained that it had left it out, by its name. Whoever read the answer saw nothing wrong with it."""
        said = "The bus sighed into the depot.\n\nI left out “station” on purpose."
        told = T.measured(said, ["Make “The bus arrived” sound better.", "Avoid the word “station.”"])
        self.assertIn("“station” stands in it 1 time, first here: … into the depot. I left out “station” on purpose. …", told)
        self.assertIn("“The bus arrived” does not stand in it anywhere", told)
        self.speak(understand=meant(kind="text", wishes=[1, 2]), answer=said)
        self.ask("Make “The bus arrived” sound better. Avoid the word “station”.")
        self.assertIn("“station” stands in it 1 time,", next(told for part, told, _ in self.voice.heard if part == "check"))

    def test_what_a_question_tells_is_not_what_its_answer_has_to_fulfil(self):
        self.speak(understand=meant(asks="Which drug comes first", wishes=[1, 2], guess="adrenaline"), answer="Adrenaline.\nRESULT: adrenaline")
        view = self.ask("A man of 60 collapses. He has no pulse. Which drug is given first?")
        self.assertEqual(view["success"]["criteria"], ["Which drug comes first"])

    def test_a_no_with_its_reason_is_a_no(self):
        """The model had answered rightly that two canals have nothing to do with each other. EIC took nothing from it, because the line was long, and said after four minutes that the likeliest was unknown."""
        self.assertEqual([T.result_of(text)[1] for text in ("They lie in two states.\n\nAnswer: No, the one canal is not linked with or used with the other one, going by what the text says.",
                                                            "Answer: Yes. Both were built by the same company, which also ran the mills beside them until 1901.", "Answer: No one knows who built the first of the two canals, and the text does not say it either.")], ["No", "Yes", None])
        self.speak(understand=meant(guess="unknown", odds={"guess": 0.34}), answer="They lie in two states.\n\nAnswer: No, the one canal is not linked with or used with the other one, going by what the text says.")
        view = self.ask("Is the one canal linked with the other?")
        self.assertEqual((view["basis"]["result"], self.trail(view, "guess"), "unknown" in view["answer"]), ("No", [], False))

    def test_a_question_said_back_is_no_idea(self):
        """The first thought about the title of a single had been that the two had released a single, and it was handed over in place of a title."""
        self.speak(understand=meant(guess="Shubh and Irman released a single in 2021", odds={"guess": 0.3}), answer=held("It was Lut Gaye.\nRESULT: Lut Gaye", "Lut Gaye", 0.2))
        view = self.ask("What was the title of the single that Shubh released in 2021 with Irman?")
        self.assertEqual((view["basis"]["result"], self.trail(view, "guess")), ("Lut Gaye", []))
        self.assertEqual([T.echoes(*pair) for pair in (("lead", "Which is heavier, lead or feathers?"), ("James Lind", "Who was James Lind working with?"))], [False, True])

    def test_a_mere_hunch_is_handed_over_as_one(self):
        """The time was up and only the first thought was there. It had been handed over like a result that somebody had worked out."""
        slow = lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped"))
        self.speak(understand=meant(guess="Perth", odds={"guess": 0.3}), answer=slow, opinion=slow)
        view = self.ask("Where was the first of these built?", wait=thinking.LATE + 2, within=thinking.LATE + 2)
        self.assertEqual((view["status"], view["answer"], view["basis"]["result"]), ("delivered", "I could not finish working this out in the time there was. My first thought, which nothing confirms:\nPerth", "Perth"))
        self.assertLess(view["confidence"], 0.4)

    def test_what_was_told_about_exactly_this_request_is_the_answer_when_it_comes_again(self):
        """A long story is no example of anything else, but asked once more it is the same story. "Make it shorter" is another matter each time, and so is a request for a text."""
        long = "A 72-year-old woman was admitted for surgery. " + "Her history was unremarkable, and she took no medicines at home. " * 12 + "What is her free water deficit?"
        other = "Paramedics brought in a man of 48 after a fall in his workshop. " + "He was awake, his pupils were equal and he remembered everything. " * 12 + "What is his free water deficit?"
        self.speak(understand=lambda told: meant(follows=True) if "deficit" in told else meant(kind="text", follows="shorter" in told), answer=lambda told: "0.9 kg\nRESULT: 0.9 kg" if "deficit" in told else "Done.\nRESULT: none", opinion="RESULT: 0.9 kg")
        self.ask(other)
        for text, told, again in ((long, (False, "0.79714"), "0.79714"), ("Make it shorter.", (True,), None), ("Write a line about rain.", (True,), None)):
            with self.subTest(text[:20]):
                self.mind.report(self.ask(text)["id"], *told)
                view = self.ask(text)
                self.assertEqual((view["basis"] or {}).get("standing") == "told", again is not None)
                if again:
                    self.assertEqual((view["answer"], view["note"], self.mind.state.count("evidence")), (again, "You gave this answer yourself, when you reported what was right.", 0))
        view = self.ask(long + " ")
        self.assertNotEqual((view["basis"] or {}).get("standing"), "told")

    def test_what_a_person_says_was_left_out_is_added_and_the_answer_stays(self):
        """A note that left a problem open gets an addendum, and nobody writes the note again. Told that its report on a quarter lacked the comparison of one unit with the house, EIC had marked
        the whole report wrong and written it anew from the same pages, with the same gap."""
        rates = ["Heading of the table below: Table 2. Spring quarter, all wards / Rates per 1,000 bed days", "Columns of the table below: [A] All Wards; [B] North Wing; [C] South Wing; [D] Kessel Unit",
                 "Falls reported: [A] 3.10 [B] 2.40 [C] 4.75 [D] 3.90", "Pressure injuries: [A] 1.20 [B] 0.80 [C] 1.95 [D] 1.10", "Medication errors: [A] 2.05 [B] 1.60 [C] 2.90 [D] 2.20"]
        staff = ["Heading of the table below: Table 4. Spring quarter, staffing / (in units)", "Columns of the table below: [A] All Wards; [B] North Wing; [C] South Wing; [D] Kessel Unit",
                 "Beds in use: [A] 412 [B] 96 [C] 120 [D] 58", "Nurses on duty: [A] 388 [B] 90 [C] 101 [D] 52", "Porters on duty: [A] 40 [B] 9 [C] 12 [D] 6"]
        report = "\n".join(["Ward report for the spring quarter", "The wards admitted more patients than in winter.", *staff, "Figures as reported by the wards.", *rates]).encode()
        first = "In the spring quarter 412 beds were in use in all wards. The rates for the Kessel Unit are not in what lies before me."
        missed, nothing = "The comparison of the Kessel Unit with all wards on falls and pressure injuries is missing.", {"found": False, "finding": "", "source": 0, "answer": "", "search": ""}
        lines = ["Falls reported per 1,000 bed days: Kessel Unit 3.90 against 3.10 in all wards (Table 2), 0.80 higher.", "Pressure injuries: Kessel Unit 1.10 against 1.20 in all wards (Table 2).", "Readmissions: 7.77 in the Kessel Unit."]
        asked = "Write a short report on the spring quarter for the matron from this ward report: how many beds were in use, and how the Kessel Unit compares with all wards on falls and pressure injuries."
        for added, order, goes in (("\n".join(lines[:2]), {"names": ["Falls reported", "Pressure injuries"], "of": ["Kessel Unit", "All Wards"]}, "\n".join(lines[:2])),
                                   ("\n".join(lines), {"names": ["Falls reported", "Pressure injuries"], "of": ["Kessel Unit", "All Wards"]}, "\n".join(lines[:2])),             # a figure that stands on no sheet is not charted: its line goes, the others stay
                                   ("\n".join(lines[:2]), {"names": ["Readmissions within thirty days"], "of": ["Kessel Unit"]}, None)):            # nothing of that name stands in their document, so there is nothing to add, and other ways are looked for as before
            self.project = uuid4().hex[:12]
            del self.voice
            self.speak(understand=meant(steps=[{"how": "reason", "what": "the quarter's figures"}], kind="text"), read=nothing, lacking=order, check=FINE,
                       answer=lambda told: added if "The person says about it:" in told else "Written anew: 412 beds, and the Kessel Unit has more falls than the house." if missed in told else first)
            view = self.ask(asked, files=[("wards.txt", report)], within=300)
            self.assertEqual(view["answer"], first)
            before = len(self.voice.heard)
            self.mind.thinking.entry.pop(view["id"], None), self.mind.thinking.read.pop(view["id"], None)            # as after a restart: what the document says is read again
            self.mind.report(view["id"], False, None, missed)
            second = self.mind.follow(view["id"], 30)
            heard = self.voice.heard[before:]
            parts, ways = [part for part, _, _ in heard], [f["way"] for f in self.mind.thinking.trail(view["id"])]
            if goes is None:
                self.assertEqual((second["status"], second["answer"], parts.count("lacking"), parts.count("again"), ways.count("amend")), ("delivered", "Written anew: 412 beds, and the Kessel Unit has more falls than the house.", 1, 1, 1), ways)
                self.assertEqual([f["status"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "amend"], ["nothing"])
                continue
            self.assertEqual((second["status"], second["answer"]), ("delivered", f"{first}\n\n{T.ADDED}\n\n{goes}"), ways)            # the answer as it stood, and under it what was missing
            self.assertEqual((parts.count("lacking"), parts.count("again"), second["basis"]["ground"]), (1, 0, "document addendum"), parts)            # nobody looked for other ways, and what it rests on has its own name and so its own record
            wrote = next(told for part, told, _ in heard if part == "answer")
            self.assertTrue(all(x in wrote for x in (rates[0], rates[1], rates[2], rates[3], missed, first)) and "Medication errors" not in wrote and "[page 1 of wards.txt, part 1]" not in wrote, wrote)            # the rows that were ordered lie before the writer under their heading and columns: no row that nobody ordered, and no sheet that holds none
            self.assertEqual([f["body"]["on"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "amend"], [["page 1 of wards.txt, part 2"]])
            read = [told for part, told, _ in heard if part == "check"][-1]
            self.assertTrue(rates[2] in read and missed in read and "known to be wrong" not in read and "Medication errors" not in read, read)            # whoever checks it has those rows and the person's words, and is not told that an answer beginning like this one is wrong
            self.assertEqual({f["body"]["by"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "check" and f["status"] == "failed"}, {thinking.HELD} if added != goes else set())
            self.assertNotIn("7.77", second["answer"])
        for reply, kept in ((f"{lines[0]}\nPressure injuries: Kessel Unit 1.10 against", lines[0]), ("Falls reported: Kessel Unit 3.90. Pressure injuries: Kessel Unit 1.10 against", "Falls reported: Kessel Unit 3.90."), ("Pressure injuries: Kessel Unit 1.10 against", "")):
            said = M.Said(reply)            # the writing ran into its length: what was begun last is left out, back to the end of a line or of a sentence
            said.cut = True
            self.speak(answer=said)
            self.assertEqual(T.add(self.voice, {"text": asked}, first, missed, "wards.txt: 1 page.", Event()), kept)

    def test_a_remark_in_plain_words_reaches_the_next_try(self):
        self.speak(understand=meant(kind="text"), answer=lambda told: "Dear Anna, welcome.\nRESULT: none" if "You forgot her name" in told else "Welcome.\nRESULT: none")
        first = self.ask("Write a greeting for Anna.")
        self.mind.report(first["id"], False, None, "You forgot her name.")
        self.assertEqual(self.mind.follow(first["id"], 20)["answer"], "Dear Anna, welcome.")
        self.assertEqual(self.voice.count("lacking"), 0)            # nothing is ordered from a document where nobody sent one

    def test_a_lesson_is_drawn_and_used_the_next_time(self):
        self.speak(answer=lambda told: "31.8 kg\nRESULT: 31.8 kg" if "Look at the unit" in told else "70 kg\nRESULT: 70 kg", opinion="RESULT: 70 kg", reflect={"why": "It took pounds for kilograms.", "lesson": "Look at the unit before calculating with a weight."})
        self.mind.report(self.ask("How heavy is a patient of 70 pounds in kilograms?")["id"], False, "31.8 kg")
        end = time.monotonic() + 10
        while not self.mind.state.count("insight", "text IS NOT NULL") and time.monotonic() < end:
            time.sleep(0.05)
        self.voice.heard.clear()
        self.ask("How heavy is a patient of 90 pounds in kilograms?")
        self.assertTrue(any("Look at the unit before calculating with a weight." in told for _, told, _ in self.voice.heard))

    def mistaken(self):
        """How often each way that answered the first request has been right, as the record for its kind of work has it."""
        return {ground: tuple(count) for ground, count in (self.mind.state.memo("records") or {}).get("general", {}).items()}

    def test_a_lesson_does_not_carry_the_answer_of_its_own_request(self):
        """Nobody copies the last patient's diagnosis into the protocol. Ten of ten lessons that had passed their test held the answer of their own request or what it said, and the test was to answer
        that request again with the lesson in hand."""
        self.speak(answer=lambda told: "31.8 kg\nRESULT: 31.8 kg" if "31.8" in told else "70 kg\nRESULT: 70 kg", opinion="RESULT: 70 kg",
                   reflect={"why": "It took pounds for kilograms.", "lesson": "Look at the unit before calculating with a weight. The right answer is 31.8 kg."})
        self.mind.report(self.ask("How heavy is a patient of 70 pounds in kilograms?")["id"], False, "31.8 kg")
        before, asked, began = self.mistaken(), self.voice.count("answer"), time.time()
        self.settle(lambda: self.mind.state.count("insight", "status='set aside'"))
        note = self.mind.state.find("insight")[0]
        self.assertEqual((note["text"], note["status"]), ("Look at the unit before calculating with a weight.", "set aside"))          # without the answer in it, it led nowhere, and that is how it stands
        self.assertEqual((self.mistaken(), all(right == 0 for right, _ in before.values())), (before, True))            # and the mistake stays in the record of the way that made it
        self.assertEqual(self.voice.count("answer"), asked + 2)                # thought over twice, and asked once each time: what came out wrong with the lesson is not asked again without it
        self.assertTrue(began < self.voice.due["answer"] < time.time() + thinking.LENGTH["compose"] / thinking.PACE)           # and each asking has the time that such an answer takes on this machine

    def test_a_lesson_has_helped_only_where_the_answer_stayed_wrong_without_it(self):
        """A treatment has helped only where the same patient did not get better without it. Asked once more with nothing in hand, the model may come out right by itself."""
        told = []
        self.speak(answer=lambda said: "31.8 kg\nRESULT: 31.8 kg" if told else "70 kg\nRESULT: 70 kg", opinion="RESULT: 70 kg", reflect={"why": "It took pounds for kilograms.", "lesson": "Look at the unit before calculating with a weight."})
        first = self.ask("How heavy is a patient of 70 pounds in kilograms?", within=40)
        told.append(True)                   # from here on it comes out right, lesson or no lesson
        self.voice.spent = {"written": 0, "seconds": 190.0}             # a machine on which such an answer takes more than two minutes
        self.mind.report(first["id"], False, "31.8 kg")
        before = self.mistaken()
        self.settle(lambda: self.mind.state.count("insight", "text IS NOT NULL"))
        note = self.mind.state.find("insight")[0]
        self.assertLess(self.voice.due["answer"], time.time() + 40)           # nobody is asked again for longer than the person waited
        self.assertEqual((note["text"], note["status"], note["body"]["mended"]), ("Look at the unit before calculating with a weight.", "unproved", None))
        self.assertEqual((self.mistaken(), all(right == 0 for right, _ in before.values())), (before, True))

    def test_a_lesson_that_was_nothing_but_the_answer_is_none(self):
        self.speak(answer="70 kg\nRESULT: 70 kg", opinion="RESULT: 70 kg", reflect={"why": "It took pounds for kilograms.", "lesson": "The right answer is 31.8 kg."})
        self.mind.report(self.ask("How heavy is a patient of 70 pounds in kilograms?")["id"], False, "31.8 kg")
        asked = self.voice.count("answer")
        self.settle(lambda: self.mind.state.count("insight", "status='unproved'"))
        note = self.mind.state.find("insight")[0]
        self.assertEqual((note["text"], note["body"]["why"], self.voice.count("answer")), (None, "It took pounds for kilograms.", asked))          # there is nothing to try out, so nothing is asked again
        self.assertEqual(self.mind.thinking.experience.lessons(self.mind.state.find("request")[0]), [])

    def test_what_gives_an_answer_away_is_cut_from_a_lesson(self):
        cut, choices = experience.unsaid, {"a": "ligament of the ovary", "b": "suspensory ligament", "d": "round ligament"}
        self.assertEqual(cut("Look up who wrote a book. The correct answer is Ada Lovelace.", "Ada Lovelace"), "Look up who wrote a book.")
        self.assertEqual(cut("Count the legs of each animal first. That gives 38.", "38"), "Count the legs of each animal first.")
        self.assertEqual(cut("Weigh each statement against the rule. So the correct ruling is B, not D.", "B", choices), "Weigh each statement against the rule.")           # the letter of a choice, named as the one to take
        self.assertEqual(cut("A vessel is traced to where it enters. Then choose (A).", "a", choices), "A vessel is traced to where it enters.")          # and not the word that a sentence begins with
        self.assertEqual(cut("Trace each vessel. It runs in the suspensory ligament.", "B", choices), "Trace each vessel.")            # what the letter stands for
        self.assertEqual(cut("Trace each vessel. Take B.", "Suspensory ligament", choices), "Trace each vessel.")               # whichever of the two was told
        self.assertEqual(cut("Trace each vessel to where it enters.", "B", choices), "Trace each vessel to where it enters.")
        self.assertEqual(cut("Look at the map.", None), "Look at the map.")


    def test_whoever_asks_comes_first_and_the_mistake_is_thought_over_afterwards(self):
        """A lesson is worth nothing to somebody who waits for something else meanwhile. So thinking over a mistake stops when they come in, and goes on once they have their answer."""
        begun, stopped, waited = Event(), Event(), []
        def reflect(told, stop):
            begun.set()
            if not waited:
                waited.append(stop.wait(15))
                stopped.set()
                raise M.Cut("no longer needed")
            return {"why": "It was a guess.", "lesson": "Look at the map."}
        self.speak(understand=meant(), answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon", reflect=reflect)
        self.mind.report(self.ask("Which town lies on the river?")["id"], False, "Paris")
        self.assertTrue(begun.wait(10))
        self.assertEqual(self.ask("How many legs do three spiders and two ants have together, all counted?")["answer"], "Lyon")
        self.assertEqual((waited, stopped.is_set()), ([True], True))
        self.settle(lambda: self.mind.state.count("insight", "text='Look at the map.'"))

    def test_a_mistake_is_thought_over_beside_a_request_of_its_kind(self):
        begun, go, waited = Event(), Event(), []
        def reflect(told, stop):
            begun.set()
            waited.append(go.wait(15) and not stop.is_set())
            return {"why": "It was a guess.", "lesson": "Look at the map."}
        def answer(told):
            go.set()
            return "Lyon\nRESULT: Lyon"
        self.speak(understand=meant(), answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon", reflect=reflect)
        self.mind.report(self.ask("Which town lies on river 12?")["id"], False, "Paris")
        self.assertTrue(begun.wait(10))
        self.speak(answer=answer)
        self.ask("Which town lies on river 14?")
        self.settle(lambda: waited)
        self.assertEqual(waited[0], True)

    @staticmethod
    def rests_on(told):
        """The two values of whichever patient the request is about."""
        sodium, sugar = next(pair for pair in ((116, 1010), (149, 380), (128, 455), (125, 390), (131, 610)) if str(pair[1]) in told.split("<request>")[-1].split("</request>")[0])
        return {"knows": "Something is added for the sugar.", "values": [{"name": "Na", "what": "sodium in mmol/l", "value": sodium}, {"name": "glucose", "what": "blood sugar in mg/dl", "value": sugar}]}

    def test_a_wrong_number_is_looked_into_by_experiment(self):
        """Whoever hears a result always finds a reason for it. So several explanations are tried out, and a program sees which one gives the right number."""
        ways = [{"pick": 0, "ways": [{"does": x, "formula": f} for x, f in some]} for some in (
            (("The answer itself", "137.84 + 0"), ("Adds 1.6 for every 100", "Na + 1.6 * (glucose - 100) / 100"), ("Not a formula", "Na +")),
            (("Adds 2 for every 100", "Na + 2 * (glucose - 100) / 100"), ("Adds something for every unit of sugar above 100", "Na + c * (glucose - 100)")))]
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the corrected value"}], asks="Calculate corrected sodium by Hillier"), answer="130.56\nRESULT: 130.56", opinion="RESULT: 130.56", values=self.rests_on, explain=ways,
                   program=lambda told: "```python\nanswer = 116 + 0.024 * (1010 - 100)\n```" if "0.024 for every" in told else "```python\nanswer = 116 + 1.6 * (1010 - 100) / 100\n```",
                   reflect=lambda told: {"why": "It took another factor.", "lesson": "Add 0.024 for every unit of sugar above 100."} if "above 100: Na + 0.024 * (glucose - 100)" in told else {"why": "?", "lesson": "?"})
        first = self.ask("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?")
        self.mind.report(first["id"], False, "137.84")
        self.settle(lambda: self.mind.state.count("insight", "status='qualified'"))
        self.assertEqual([(n["text"], n["status"]) for n in self.mind.state.find("insight")], [("Add 0.024 for every unit of sugar above 100.", "qualified")])
        self.assertAlmostEqual(self.mind.state.find("finding", "way='found out'")[0]["body"]["value"], 137.84)
        self.assertEqual({k: tuple(v) for k, v in self.mind.state.memo("records")[first["meaning"]["work"]].items()}, {"knowledge": (0, 1), "program": (1, 1)})           # the program has made its mistake good
        self.assertEqual([("Na + 1.6 * (glucose - 100) / 100 gives 130.56" in told, "Na + gives SyntaxError" in told) for part, told, _ in self.voice.heard if part == "explain"], [(False, False), (True, True)])
        self.voice.heard.clear()
        self.ask("An old farmer was found asleep in the barn by a neighbour. The laboratory says glucose 640 and Na 121. Please give the corrected value.")
        told = next(told for part, told, _ in self.voice.heard if part == "program")
        self.assertIn("glucose = 1010\nanswer = Na + 0.024 * (glucose - 100)", told)          # what was found out for one patient is at hand for the next
        self.assertIn("Add 0.024 for every unit", told)

    def at_the_bedside(self, **says):
        """Somebody who always answers 120, and knows no formula unless told otherwise."""
        self.speak(understand=meant(steps=[{"how": "compute", "what": "the corrected value"}], asks="Calculate corrected sodium by Hillier"), answer="120\nRESULT: 120", opinion="RESULT: 120", program="```python\nanswer = 116 + 4\n```",
                   **{"values": self.rests_on, "explain": {"pick": 0, "ways": [{"does": "Nothing", "formula": "Na + 1"}]}, "fill": lambda told: f"```json\n{json.dumps({v['name']: v['value'] for v in self.rests_on(told)['values']})}\n```", **says})

    def test_a_few_right_answers_prove_a_formula_and_it_becomes_a_tool(self):
        """Nobody knows the formula, neither the model nor a book. A few outcomes are enough to find it by calculating backwards."""
        self.at_the_bedside()
        for n, (text, right) in enumerate((("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?", "137.84"), ("An old farmer was found asleep in the barn by a neighbour. The laboratory says glucose 380 and Na 149. Please give the corrected value.", "155.72"),
                                           ("Sugar 455 and sodium 128 in a man of forty who drinks a lot and is tired. What is the corrected value?", "136.52")), 1):
            self.assertEqual(self.mind.state.count("tool", "kind IS NULL"), 0)                  # one number proves nothing
            self.mind.report(self.ask(text)["id"], False, right)
            self.settle(lambda: self.mind.state.count("insight", "text IS NOT NULL") == n)
        self.settle(lambda: self.mind.state.count("tool", "kind IS NULL AND status='qualified'"))
        tool = self.mind.state.find("tool", "kind IS NULL")[0]
        self.assertIn("return Na + 0.024 * (glucose - 100)", tool["source"])
        self.assertIn("glucose: blood sugar in mg/dl", tool["body"]["said"])
        self.assertIn("Na + 0.024 * (glucose - 100), with Na: sodium in mmol/l; glucose: blood sugar in mg/dl. A program found this by calculating backwards from what turned out to be right, and it gives the right answer in 3 of 3 cases. These had Na ", self.mind.state.find("insight", "status='qualified'")[0]["text"])
        self.assertIn("131.96", self.ask("The ambulance brings a girl of nine who has lost weight and drinks from the tap all day. Her sodium is 125, her sugar 390. The corrected value?")["answer"])

    def test_the_charts_of_all_patients_are_laid_out_before_anybody_explains(self):
        """Three mistakes are waiting. Each alone would have to be explained by somebody, and side by side a program sees what they have in common."""
        go = Event()
        self.at_the_bedside(values=lambda told, stop: self.rests_on(told) if go.wait(15) else {})
        asked = [(self.ask(text)["id"], right) for text, right in (("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?", "137.84"), ("An old farmer was found asleep in the barn. The laboratory says glucose 380 and Na 149. Please give the corrected value.", "155.72"),
                                                                   ("Sugar 455 and sodium 128 in a man of forty who drinks a lot. What is the corrected value?", "136.52"))]
        for rid, right in asked:
            self.mind.report(rid, False, right)
        go.set()
        self.settle(lambda: self.mind.state.count("tool", "kind IS NULL AND status='qualified'") and not self.mind.state.count("insight", "status='to think over'"))
        self.assertEqual([p for p, _, _ in self.voice.heard if p in ("values", "explain", "reflect")], ["values"] * 3)
        self.assertEqual(sorted(n["status"] for n in self.mind.state.find("insight")), ["explained", "explained", "qualified"])      # one lesson and one tool, not three
        self.assertEqual(self.mind.state.count("tool", "kind IS NULL"), 1)

    def test_a_tested_tool_for_just_this_saves_the_work_up(self):
        """What is asked and how to go about it is known, so only the values of this patient have to be read. As long as the tool has not passed its tests, there is no shortcut."""
        self.at_the_bedside(rule="```python\ndef follow(text):\n    return None\n```")
        for text, right in (("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?", "137.84"), ("Mr Brown came in sleepy, sodium 149, sugar 380. What is his corrected sodium?", "155.72"), ("Mrs Clark came in shaking, sodium 128, sugar 455. What is her corrected sodium?", "136.52")):
            before = self.voice.count("understand")
            self.mind.report(self.ask(text)["id"], False, right)
            self.assertEqual(self.voice.count("understand"), before + 1)
        self.settle(lambda: self.mind.state.count("tool", "kind IS NULL AND status='qualified'"))
        self.voice.heard.clear()
        view = self.ask("Mr Dunn came in thirsty, sodium 125, sugar 390. What is his corrected sodium?")
        self.assertIn("131.96", view["answer"])
        self.assertEqual([p for p, _, _ in self.voice.heard if p in ("understand", "program", "opinion")], [])
        self.assertEqual(view["meaning"]["asks"], "What is his corrected sodium?")
        self.mind.report(view["id"], False, "140.26")       # wrong for once. It still holds for the others, so the tool is kept, but it has to earn its standing again and there is no shortcut any more
        self.assertEqual([(t["status"], t["passed"], t["tested"]) for t in self.mind.state.find("tool", "kind IS NULL")], [("in training", 3, 4)])
        self.settle(lambda: not self.mind.state.count("insight", "status='to think over'"))
        self.voice.heard.clear()
        self.ask("Mrs Eady came in weak, sodium 131, sugar 610. What is her corrected sodium?")
        self.assertEqual(self.voice.count("understand"), 1)
        self.assertEqual([experience.standing(*x) for x in ((1, 0), (2, 0), (2, 1), (3, 1), (6, 1), (4, 2), (9, 2), (10, 2))],
                         ["in training", "qualified", "withdrawn", "in training", "qualified", "withdrawn", "in training", "qualified"])

    def test_one_case_that_does_not_fit_is_named_and_not_hidden(self):
        """Three patients follow a calculation and one does not. The lesson says so, and the tool made of it is not yet trusted on its own."""
        self.at_the_bedside()
        for text, right in (("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?", "137.84"), ("Mr Brown came in sleepy, sodium 149, sugar 380. What is his corrected sodium?", "155.72"),
                            ("Mrs Clark came in shaking, sodium 128, sugar 455. What is her corrected sodium?", "121.3"), ("Mr Dunn came in thirsty, sodium 125, sugar 390. What is his corrected sodium?", "131.96")):
            self.mind.report(self.ask(text)["id"], False, right)
            self.settle(lambda: not self.mind.state.count("insight", "status='to think over'"))
        self.assertIn("it gives the right answer in 3 of 4 cases. It does not fit where Na was 128, glucose was 455 and 121.3 was right", self.mind.state.find("insight", "status='qualified'")[0]["text"])
        self.assertEqual([(t["status"], t["passed"], t["tested"]) for t in self.mind.state.find("tool", "kind IS NULL")], [("in training", 3, 4)])

    def test_a_value_that_was_read_wrongly_is_found_out(self):
        """The calculation is known, and it does not give what was right. Before anybody doubts it, a program sees whether another number of the request would have given it."""
        self.at_the_bedside(values=lambda told: {**self.rests_on(told), "values": [{**v, "value": 133 if v["value"] == 131 else v["value"]} for v in self.rests_on(told)["values"]]}, reflect=lambda told: {"why": "x", "lesson": "Take the latest value." if "is 131, which stands in the request, and not 133" in told else "?"})
        for text, right in (("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?", "137.84"), ("Mr Brown came in sleepy, sodium 149, sugar 380. What is his corrected sodium?", "155.72"), ("Mrs Clark came in shaking, sodium 128, sugar 455. What is her corrected sodium?", "136.52"),
                            ("Mrs Eady came in weak, sodium 133 last week and 131 today, sugar 610, age 64. What is her corrected sodium?", "143.24")):
            self.mind.report(self.ask(text)["id"], False, right)
            self.settle(lambda: not self.mind.state.count("insight", "status='to think over'"))
        self.assertEqual(self.mind.state.find("insight", order="seq DESC")[0]["text"], "Take the latest value.")

    def test_what_somebody_knew_before_leads_to_the_calculation(self):
        """One outcome with five digits fits a dozen short calculations. The program lays them out, and whoever knows about the matter sees which one is meant."""
        self.at_the_bedside(values=lambda told: {**self.rests_on(told), "knows": "Katz adds 1.6 for every 100 mg/dl of sugar above 100, Hillier 2.4."}, explain=lambda told: {"pick": int(re.search(r"(\d+)\. Na \+ 0\.024 \* \(glucose - 100\)", told)[1]), "ways": [{"does": "Nothing", "formula": "Na + 1"}]})
        self.mind.report(self.ask("Mrs Abel came in confused, sodium 116, sugar 1010. What is her corrected sodium?")["id"], False, "137.84")
        self.settle(lambda: self.mind.state.count("insight", "text IS NOT NULL"))
        self.assertIn("glucose = 1010\nanswer = Na + 0.024 * (glucose - 100)", self.mind.state.find("finding", "way='found out'")[0]["body"]["program"])
        self.assertEqual(self.mind.state.count("tool", "kind IS NULL AND status='qualified'"), 0)       # it still has to show itself on another patient
        self.assertNotIn("137.84", next(told for part, told, _ in self.voice.heard if part == "values"))

    def test_the_same_is_asked_again_in_another_story(self):
        same = "Calculate corrected sodium for hyperglycemia using Hillier 1999 equation"
        self.assertTrue(T.same_ask(same, "Calculate the corrected sodium using the Hillier 1999 equation for hyperglycemia"))
        self.assertFalse(T.same_ask("Calculate corrected QT interval using Hodges Formula", "Calculate corrected QT interval using Framingham Formula"))
        self.assertFalse(T.same_ask("Name the capital of France", "Name the capital of Peru"))
        self.assertFalse(T.same_ask("Work out the price of three tickets", "Work out the weight of three patients"))

    def test_two_questions_about_one_patient_are_two_kinds_of_request(self):
        """The story is the same, and what is asked is not. What was learned for the one is not taken for the other."""
        story = " ".join(f"On day {i} the {w} was noted by the team on the ward and written into the chart of the patient." for i, w in enumerate("fever cough pallor thirst nausea rash tremor headache oedema cramp dizziness fatigue".split(), 1))
        self.speak(understand=lambda told: meant(asks="Calculate the HOMA-IR score" if "HOMA" in told.split("</earlier>")[-1] else "Calculate the corrected sodium by Hillier"), answer="1\nRESULT: 1", opinion="RESULT: 1")
        views = [self.ask(f"{story} {q}") for q in ("What is the HOMA-IR score?", "What is the corrected sodium by the Hillier equation?")]
        views.append(self.ask("Somebody else came in today after a fall in the garden. What is the HOMA-IR score of this person?"))
        kinds = [self.mind.state.get("request", v["id"])["kind"] for v in views]
        self.assertEqual((kinds[0] == kinds[1], kinds[0] == kinds[2]), (False, True))
        self.assertEqual([v["meaning"]["recognised"] for v in views], [thinking.NEW, thinking.NEW, thinking.ASKED_BEFORE])

    def test_a_rounded_number_says_the_same(self):
        for a, b, same in (("132.4 mEq/L", "132.42", True), ("1.32", "1.31852", True), ("7", "7.4", False), ("0.2", "0.25", False), ("12", "13", False), ("493.7", "493.74963", True), ("1984", "1985", False)):
            self.assertEqual(T.alike(a, b), same, (a, b))

    LOOKED_UP = [{"how": "look up", "what": "pounds in a kilogram"}]
    UNIT = {"why": "It took pounds for kilograms.", "lesson": "Look at the unit before calculating with a weight."}
    POUNDS = "How heavy is a patient of {} pounds in kilograms?"
    STEPS = "One kilogram is 2.2046 pounds, so the pounds are divided by 2.2046."

    def pounds(self, trusted=False, **says):
        """EIC's head takes pounds for kilograms, twice, and its plan names a look-up. Its programs have been right five times in nine so far, so on their record none is written unasked.
        trusted: its head has a good name in this work, so that its two voices agreeing is enough to answer, also after one mistake."""
        self.mind.state.memo("grounds", {"program": [5, 9], **({"knowledge": [19, 19], "reasoned": [19, 19]} if trusted else {})})
        self.mind.state.memo("records", {"general": {"knowledge": [9, 9], "reasoned": [9, 9]}} if trusted else {})
        self.speak(**{"understand": meant(steps=self.LOOKED_UP), "answer": lambda told: "90 kg\nRESULT: 90 kg" if "90 pounds" in told else "70 kg\nRESULT: 70 kg", "opinion": lambda told: "RESULT: 90 kg" if "90 pounds" in told else "RESULT: 70 kg",
                      "program": lambda told: "```python\nanswer = round(90 / 2.2046, 1)\n```" if "90 pounds" in told else "```python\nanswer = round(70 / 2.2046, 1)\n```", "reflect": self.UNIT, **says})
        return self.ask(self.POUNDS.format(70))

    def told(self, first):
        """The person says what would have been right, and EIC has thought it over to the end."""
        self.mind.report(first["id"], False, "31.8 kg")
        self.settle(lambda: self.mind.state.count("insight", "status='set aside'"))                # the lesson in words is tried twice and helps nobody
        return self.mind.state.find("insight")[0]

    def test_the_test_that_would_have_shown_it_is_done_for_the_next_request_of_the_kind(self):
        """A review after a death asks which test would have shown it, and that test is then done for the next patient who comes in the same way. EIC's head gives the same wrong answer twice and its plan names
        a look-up, so no program is written. Told the right answer, it writes the program it had not written and sees it come to that answer. For the next request that reads like this one a program is
        written before anything goes out, and a second one is held against it, whatever the plan and the record of programs say."""
        first = self.pounds()
        self.assertEqual((first["basis"]["result"], self.voice.count("program")), ("70 kg", 0))         # the head's word, twice, and no program: the plan named none
        note = self.told(first)
        self.assertEqual((note["body"]["ways"], self.mistaken()["program"], self.mind.state.memo("grounds")["program"], self.voice.count("program")), ({"program": True}, (1, 1), [6, 10], 1))          # the way is tried once and counted once
        second = self.ask(self.POUNDS.format(90))
        request = self.mind.state.get("request", second["id"])
        self.assertEqual((request["need"]["opened"], note["id"] in request["need"]["lessons"]), (["program"], True))           # and the outcome will count for this insight or against it
        self.assertEqual((second["basis"]["result"], len(self.trail(second, "compute"))), ("40.8", 2))
        self.mind.state.set("insight", note["id"], status="withdrawn")            # outcomes have spoken against it since
        third = self.ask(self.POUNDS.format(110))
        self.assertEqual(self.mind.state.get("request", third["id"])["need"]["opened"], [])

    def test_a_way_that_came_out_wrong_afterwards_is_not_ordered(self):
        first = self.pounds(program="```python\nanswer = round(70 * 2.2046, 1)\n```", answer=lambda told: "40.8 kg\nRESULT: 40.8 kg" if "90 pounds" in told else "70 kg\nRESULT: 70 kg",
                            opinion=lambda told: "RESULT: 40.8 kg" if "90 pounds" in told else "RESULT: 70 kg", derive=lambda told: {"steps": self.STEPS, "reached": True, "result": "40.8 kg" if "90 pounds" in told else "31.8 kg"})
        self.assertEqual((self.told(first)["body"]["ways"], self.mistaken()["program"], self.mistaken()["worked out"]), ({"program": False, "worked out": True}, (0, 1), (1, 1)))
        second = self.ask(self.POUNDS.format(90))
        self.assertEqual(self.mind.state.get("request", second["id"])["need"]["opened"], ["worked out"])
        self.assertEqual((bool(self.trail(second, "work out")), self.trail(second, "compute")), (True, []))            # worked out step by step before anything goes out, and no program
        derived = self.voice.count("derive")
        self.mind.report(second["id"], False, "45 kg")
        self.settle(lambda: self.mind.state.count("insight", "status='set aside'") == 2)
        self.assertEqual((self.mind.state.find("insight", order="seq")[-1]["body"]["ways"], self.voice.count("derive")), ({"program": False}, derived))          # what was gone for this request is not gone for it once more

    def test_the_test_that_experience_has_ordered_is_done_where_the_head_is_trusted_too(self):
        """Work in which EIC's head has a good name: its two voices agree, and that would be enough to answer. For a request like the one that went wrong, the test is back first."""
        note = self.told(self.pounds(trusted=True))
        self.assertGreaterEqual(weigh([("90 kg", ground, self.mind.thinking.learned(ground, "general"), None) for ground in ("knowledge", "reasoned")])[0]["sure"], SURE)
        second = self.ask(self.POUNDS.format(90))
        self.assertEqual(len(self.trail(second, "compute")), 1)              # written once. It contradicts the head, whose word is still the likelier here, and it is not written again for that
        with patch.object(thinking.Thinking, "left", staticmethod(lambda r, need: 0.0)):                # the person is about to stop waiting: no test is owed that would not be back in time
            hurried = self.ask(self.POUNDS.format(130))
        self.assertEqual((self.mind.state.get("request", hurried["id"])["need"]["opened"], self.trail(hurried, "compute")), (["program"], []))
        self.mind.state.set("insight", note["id"], status="withdrawn")
        third = self.ask(self.POUNDS.format(110))
        self.assertEqual(self.trail(third, "compute"), [])            # and without that experience the head's word goes out as it is

    def test_no_other_way_is_tried_where_nobody_said_what_would_have_been_right(self):
        first = self.pounds()
        self.mind.report(first["id"], False, None, "That cannot be right.")
        self.settle(lambda: self.mind.state.count("insight", "text IS NOT NULL"))
        self.settle(lambda: not self.mind.state.count("insight", "status='to think over'"))
        self.assertNotIn("ways", self.mind.state.find("insight")[0]["body"])

    def test_no_other_way_is_tried_for_a_text_which_has_no_one_right_answer_to_come_to(self):
        first = self.pounds(understand=meant(steps=self.LOOKED_UP, kind="text"))
        self.mind.report(first["id"], False, "About 31.8 kg, as 2.2046 pounds make a kilogram.")
        self.settle(lambda: self.mind.state.count("insight", "text IS NOT NULL"))
        self.settle(lambda: not self.mind.state.count("insight", "status='to think over'"))
        self.assertEqual((self.voice.count("program"), "ways" in self.mind.state.find("insight")[0]["body"]), (0, False))

    def test_a_test_that_experience_has_ordered_is_done_once(self):
        first = self.pounds(trusted=True, program="```python\nanswer = round(70 * 2.2046, 1)\n```", derive=lambda told: {"steps": self.STEPS, "reached": True, "result": "40.8 kg" if "90 pounds" in told else "31.8 kg"})
        self.told(first)
        second = self.ask(self.POUNDS.format(90))
        self.assertEqual((second["basis"]["result"], len(self.trail(second, "work out"))), ("90 kg", 1))                # it contradicts the head, whose word is still the likelier here: it is not worked out once more for that

    def test_a_program_that_only_states_an_answer_says_nothing_about_programs(self):
        note = self.told(self.pounds(program="```python\nanswer = 31.8\n```"))
        self.assertEqual((note["body"]["ways"], "program" in self.mistaken(), self.mind.state.memo("grounds")["program"]), ({}, False, [5, 9]))

    def test_a_way_that_was_gone_already_is_not_gone_again_afterwards(self):
        first = self.pounds(understand=meant(steps=[{"how": "compute", "what": "the weight in kilograms"}]), program="```python\nanswer = round(70 * 1.0, 1)\n```", derive={"steps": self.STEPS, "reached": True, "result": "31.8 kg"})
        written = self.voice.count("program")
        self.assertTrue(written and self.trail(first, "compute"))
        self.assertEqual((self.told(first)["body"]["ways"], self.voice.count("program"), self.voice.count("derive")), ({"worked out": True}, written, 1))

    def test_a_way_is_tried_afterwards_as_if_nothing_had_been_said_about_the_answer(self):
        first = self.pounds(derive={"steps": self.STEPS, "reached": True, "result": "31.8 kg"})
        self.mind.state.amend("request", first["id"], "need", remarks=["That is far too heavy."], **{"not": ["70 kg"]})
        self.assertEqual(self.mind.thinking.experience.other_ways(self.voice, self.mind._request(first["id"]), "31.8 kg", {}, Event()), {"program": True, "worked out": True})
        for part in ("program", "derive"):
            heard = next(told for name, told, _ in self.voice.heard if name == part)
            self.assertFalse("known to be wrong" in heard or "far too heavy" in heard, part)

    def test_no_way_is_ordered_for_what_came_with_examples_or_with_pages(self):
        self.told(self.pounds())
        like = self.POUNDS.format(90)
        for text, more in ((like + "\n22 pounds -> 10 kg\n44 pounds -> 20 kg\n90 pounds -> ?", {}), (like, {"files": [("chart.txt", b"The patient weighs 90 pounds on the ward scale.")]}), (like, {})):
            with self.subTest(text=text[-12:], more=sorted(more)):
                view = self.ask(text, wait=0.2, **more)
                if text != like:
                    self.settle(lambda: (self.mind.state.get("request", view["id"])["need"] or {}).get("shown"))
                self.assertEqual(self.mind.thinking.opened(self.mind.state.get("request", view["id"])), {"program"} if text == like and not more else set())
                try:
                    self.mind.stop(view["id"])
                except ValueError:
                    pass                            # answered already

    def test_like_work_is_filed_under_one_name(self):
        """A problem list has one name for one problem. Whoever takes a request in may call the same work by another name each time, and what was learned under one name is then not found under the other."""
        self.speak(understand=[meant(work="Weight conversion"), meant(work="unit arithmetic"), meant(work="geography")], answer="RESULT: 31.8 kg", opinion="RESULT: 31.8 kg")
        asked = [self.ask(text) for text in (self.POUNDS.format(70), self.POUNDS.format(90), "Which river runs through the old town of Ely?")]
        self.assertEqual([self.mind.state.get("request", view["id"])["meaning"]["work"] for view in asked], ["weight conversion", "weight conversion", "geography"])

    def test_what_reads_like_a_told_mistake_is_filed_where_that_mistake_is(self):
        """The patient who comes in like the one whose diagnosis was missed is seen as that kind of case: the head that was wrong there is trusted less here, and what the test finds decides."""
        with patch.object(experience, "NEAR", 1.5):                # no two requests read alike enough to share a name for that reason alone
            first = self.pounds(understand=[meant(steps=self.LOOKED_UP, work="weight conversion"), meant(steps=self.LOOKED_UP, work="unit arithmetic")])
            note = self.told(first)
            second = self.ask(self.POUNDS.format(90))
            self.assertEqual((self.mind.state.get("request", second["id"])["meaning"]["work"], second["basis"]["result"]), ("weight conversion", "40.8"))
            self.mind.state.set("insight", note["id"], status="withdrawn")
            third = self.ask(self.POUNDS.format(110))
            self.assertEqual(self.mind.state.get("request", third["id"])["meaning"]["work"], "unit arithmetic")

    def test_a_told_mistake_that_no_other_way_would_have_shown_names_no_work(self):
        with patch.object(experience, "NEAR", 1.5):
            first = self.pounds(understand=[meant(steps=self.LOOKED_UP, work="weight conversion"), meant(steps=self.LOOKED_UP, work="unit arithmetic")], program="```python\nanswer = round(70 * 2.2046, 1)\n```")
            self.assertEqual(self.told(first)["body"]["ways"], {"program": False})
            second = self.ask(self.POUNDS.format(90))
            self.assertEqual((self.mind.state.get("request", second["id"])["meaning"]["work"], self.mind.state.get("request", second["id"])["need"]["opened"]), ("unit arithmetic", []))


class Making(Talk):
    """A program that solved a request, and the tool that is made of it."""
    study = 60.0

    GOOD = 'def multiply_numbers(first, second):\n    """Multiplies two numbers, for what is times what.\n    first, second: the numbers"""\n    return first * second'

    def solve(self, tool, until=lambda t: t["status"] != "in training", confirm=False, **parts):
        """A request that a program solved, and what the model makes of that program."""
        def program(told):
            a, b = map(int, re.findall(r"(\d+) times (\d+)", told)[-1])
            return f"```python\nanswer = {a} * {b}\n```"
        self.speak(**{"understand": meant(work="arithmetic", steps=[{"how": "compute", "what": "the product"}]), "answer": lambda told: "{0}\nRESULT: {0}".format(*(int(a) * int(b) for a, b in re.findall(r"(\d+) times (\d+)", told)[-1:])), "program": program,
                      "tool": tool if callable(tool) else self.offer(tool), **parts})
        view = self.ask("What is 6 times 7?")
        self.assertIn("42", view["answer"])
        if confirm:
            self.mind.report(view["id"], True)
        return view, self.made(until)

    @staticmethod
    def offer(tool):
        return f"```python\n{tool}\n```\n```json\n{json.dumps({'first': 6, 'second': 7})}\n```"

    def licensed(self, tool):
        """A tool that has earned its standing: it was made, and two real requests that it solved under supervision were called right."""
        self.solve(tool, until=lambda t: True)
        return self.proved()

    def proved(self):
        """Two real requests for a tool in training, each called right."""
        for a, b in ((8, 9), (11, 12)):
            self.speak(understand=meant(work="arithmetic"), fill=json.dumps({"first": a, "second": b}), opinion="RESULT: unknown", answer=lambda told: re.search(r"(?:settled|likeliest is)[: ]+(\d+)", told)[1] if "settled" in told else "I do not know.\nRESULT: unknown")
            self.mind.report(self.ask(f"What is {a} times {b}?")["id"], True)
        return self.made(lambda t: t["status"] != "in training")

    def made(self, until):
        """The tools there are, as soon as one of them has come that far."""
        end = time.monotonic() + 20
        while not any(map(until, self.mind.state.find("tool", "kind IS NULL"))) and time.monotonic() < end:
            time.sleep(0.05)
        return self.mind.state.find("tool", "kind IS NULL")


class Tools(Making):
    def test_a_program_becomes_a_tool_after_solving_requests_it_was_not_made_from(self):
        """Its own request licenses nothing. Two real requests that it solved under supervision and that were called right do, and a wrong answer after that takes the licence away."""
        _, made = self.solve(self.GOOD, until=lambda t: True)
        self.assertEqual([(t["name"], t["status"], t["passed"]) for t in made], [("multiply_numbers", "in training", 0)])
        made = self.proved()
        self.assertEqual([(t["name"], t["status"], t["passed"]) for t in made], [("multiply_numbers", "qualified", 2)])
        self.assertEqual([(c["request"], bool(c["of"]), c["passed"]) for c in made[0]["body"]["cases"]], [("What is 8 times 9?", True, True), ("What is 11 times 12?", True, True)])
        self.speak(understand=meant(work="arithmetic"), fill='{"first": 21, "second": 3}')
        view = self.ask("What is 21 times 3?")
        self.assertEqual(view["basis"]["ground"], "tool")
        self.mind.report(view["id"], False, "64")
        self.assertEqual(self.mind.state.get("tool", made[0]["id"])["status"], "withdrawn")

    def test_a_tool_with_a_fault_is_mended_before_it_is_given_up(self):
        """What it was made from is its first test. What went wrong there is told to whoever makes it."""
        broken = self.GOOD.replace("first * second", "first.append(second)")
        _, made = self.solve(lambda told: self.offer(self.GOOD if "AttributeError" in told else broken), until=lambda t: True)
        self.assertEqual([(t["name"], t["status"]) for t in made], [("multiply_numbers", "in training")])

    def test_a_program_that_only_fits_its_own_request_does_not(self):
        """It says 42 to everything. The first real request shows that, and nobody is told 42 for it."""
        _, made = self.solve('def multiply_numbers(first, second):\n    """Multiplies two numbers, for what is times what."""\n    return 42', until=lambda t: True)
        self.assertEqual([(t["status"], t["passed"]) for t in made], [("in training", 0)])
        self.speak(understand=meant(work="arithmetic"), fill='{"first": 21, "second": 3}', program="```python\nanswer = 21 * 3\n```", opinion="RESULT: unknown", answer=lambda told: "It is 63.\nRESULT: 63" if "settled: 63" in told else "I do not know.\nRESULT: unknown")
        view = self.ask("What is 21 times 3?")
        self.assertEqual(view["answer"], "It is 63.")
        self.mind.report(view["id"], True)
        self.assertEqual([(t["status"], t["passed"], [c["result"] for c in t["body"]["cases"]]) for t in self.mind.state.find("tool", "kind IS NULL")], [("withdrawn", 0, ["42"])])

    def test_what_a_person_confirms_becomes_a_tool_however_unsure_eic_was(self):
        self.speak(understand=meant(work="arithmetic", steps=[{"how": "compute", "what": "the product"}]), answer=lambda told: "42\nRESULT: 42" if re.search("(settled|likeliest is)[: ]+42", told) else "41\nRESULT: 41", opinion="RESULT: unknown", program=["```python\nanswer = 6 * 7\n```", "```python\nanswer = 0 / 0\n```"], tool=self.offer(self.GOOD))
        with patch.dict(thinking.GROUNDS, {"program": 0.7, "knowledge": 0.5, "reasoned": 0.5}):
            view = self.ask("What is 6 times 7?")
        self.assertEqual(view["answer"], "42")
        self.assertLess(view["confidence"], 0.8)
        time.sleep(0.5)
        self.assertEqual(self.mind.state.find("tool", "kind IS NULL"), [])
        self.mind.report(view["id"], True)
        self.assertEqual([t["name"] for t in self.made(lambda t: True)], ["multiply_numbers"])

    def test_a_tool_in_training_is_tried_on_what_really_happened_first(self):
        """Requests of its kind whose outcome a person has told are its first cases, and every case that was tried is kept."""
        self.speak(understand=meant(), answer=lambda told: "{0}\nRESULT: {0}".format(*(int(a) * int(b) for a, b in re.findall(r"(\d+) times (\d+)", told)[-1:])), opinion=lambda told: "RESULT: {0}".format(*(int(a) * int(b) for a, b in re.findall(r"(\d+) times (\d+)", told)[-1:])))
        self.mind.report(self.ask("What is 3 times 4?")["id"], True)
        self.speak(understand=meant(), answer="31\nRESULT: 31", opinion="RESULT: 31")
        self.mind.report(self.ask("What is 5 times 6?")["id"], False, "30")
        fill = lambda told: json.dumps(dict(zip(("first", "second"), map(int, re.findall(r"What is (\d+) times (\d+)", told)[-1]))))
        _, made = self.solve(self.GOOD, confirm=True, fill=fill, opinion="RESULT: unknown", answer=lambda told: "42\nRESULT: 42" if re.search("(settled|likeliest is)[: ]+42", told) else "I do not know.\nRESULT: unknown")
        self.assertEqual([(t["status"], t["passed"], t["tested"]) for t in made], [("qualified", 2, 2)])
        self.assertEqual({c["request"] for c in made[0]["body"]["cases"] if c.get("passed")}, {"What is 3 times 4?", "What is 5 times 6?"})

    def test_no_rule_is_looked_for_where_eic_gets_it_right_anyway(self):
        """While nobody waits, EIC looks for the rule behind requests that keep coming. What it has mastered needs none, and a mistake says that it has not."""
        product = lambda told: "{0}\nRESULT: {0}".format(*(int(a) * int(b) for a, b in re.findall(r"(\d+) times (\d+)", told)[-1:]))
        self.speak(understand=meant(), answer=product, opinion=product, rule="```python\ndef follow(text):\n    return None\n```")
        for a, b in ((3, 4), (5, 6), (7, 8), (12, 9)):
            self.mind.report(self.ask(f"What is {a} times {b}?")["id"], True)
        time.sleep(1.5)
        self.assertEqual(self.voice.count("rule"), 0)
        self.mind.report(self.ask("What is 9 times 11?")["id"], False, "98")
        self.settle(lambda: self.voice.count("rule"))

    def test_no_rule_is_looked_for_while_somebody_waits_for_something_else(self):
        """What is only of use later is not begun while somebody waits, and it goes on when they have their answer.

        A kind of request that EIC had marked as worth a better method was offered for a rule at every pass, and called off at every pass because somebody was waiting."""
        shown = [(f"{a} and {b} make", str(a * b + a)) for a, b in ((2, 3), (4, 5), (6, 7), (8, 9))]
        kid = self.mind.state.add("kind", title="shown before", words=["make"], gap=[], spent=0.0)
        self.mind.learn_examples(kid, shown, "worked example", withheld=False)
        self.mind.flag(kid, "improve")                  # what EIC notes where a method of its own has failed: there is something to find out here
        begun, during = [], []

        def rule(told, stop):                           # whoever writes the rule goes on writing until they are called off
            begun.append(time.monotonic())
            if stop.wait(30):
                raise M.Cut("no longer needed")
            return "```python\ndef follow(text):\n    return None\n```"

        def answer(told):
            if "river" not in told:
                return "12\nRESULT: 12"
            before = len(begun)
            time.sleep(1.5)                             # somebody waits all this time
            during.append(len(begun) - before)
            return "The Seine.\nRESULT: the Seine"
        self.speak(understand=lambda told: meant(asks="the river of a city" if "river" in told.split("Your part")[-1] else "a product"), answer=answer, opinion="RESULT: unknown", rule=rule)
        self.ask("What is 3 times 4?")
        self.settle(lambda: begun)                      # nobody waits, so there is time for study
        self.ask("Which river runs through the city of Paris?")
        self.assertEqual(during, [0])
        self.settle(lambda: begun[-1] > time.monotonic() - 1)

    def test_an_answer_that_was_accepted_is_no_proof_against_a_more_exact_one(self):
        """Somebody called 10000 right for 100 times 101. A tool that says 10100 is not given up for that."""
        self.speak(understand=meant(), answer="10000\nRESULT: 10000", opinion="RESULT: 10000")
        rid = self.ask("What is 100 times 101?")["id"]
        self.mind.report(rid, True)
        fill = lambda told: json.dumps(dict(zip(("first", "second"), map(int, re.findall(r"What is (\d+) times (\d+)", told)[-1]))))
        _, made = self.solve(self.GOOD, until=lambda t: t["body"]["cases"], confirm=True, fill=fill, opinion="RESULT: unknown", answer=lambda told: "42\nRESULT: 42" if re.search("(settled|likeliest is)[: ]+42", told) else "I do not know.\nRESULT: unknown")
        self.assertEqual([(t["status"], t["passed"]) for t in made], [("in training", 0)])
        self.assertEqual([(c["passed"], c["result"]) for c in made[0]["body"]["cases"] if c.get("of") == rid], [(None, "10100")])

    def test_a_tool_for_this_kind_of_request_is_used_at_once(self):
        """Nobody has to think of it: neither the first look, which names no way here, nor a person."""
        self.licensed(self.GOOD)
        before = self.voice.count("answer")
        self.speak(understand=meant(), fill='{"first": 21, "second": 3}', answer=lambda told: "It is 63.\nRESULT: 63" if "settled: 63" in told else "It is 60.\nRESULT: 60")
        view = self.ask("What is 21 times 3?")
        self.assertEqual((view["answer"], view["basis"]["ground"], self.voice.count("answer") - before), ("It is 63.", "tool", 1))

    def test_a_tool_that_gives_the_right_result_in_another_form_is_told_just_that(self):
        """The program printed three lines. A function that returns the same numbers as a list has the result and not its form, and whoever made it is told so."""
        lines = 'def squares(upto):\n    """Squares of the whole numbers from 1, one on each line.\n    upto: the last number"""\n    return "\\n".join(str(n * n) for n in range(1, upto + 1))'
        listed, told = lines.replace('"\\n".join(str(n * n) for n in range(1, upto + 1))', "[n * n for n in range(1, upto + 1)]"), []
        self.speak(tool=lambda said: told.append(said) or f"```python\n{lines if 'in another form' in said else listed}\n```\n```json\n{json.dumps({'upto': 3})}\n```")
        made = experience.make_tool(self.voice, {"text": "Give me the squares of 1 to 3, one on each line.", "need": {}}, "for n in range(1, 4):\n    print(n * n)", "1\n4\n9", Event())
        self.assertEqual((made.get("name"), len(told)), ("squares", 2))
        self.assertIn("It returns what the program prints, in the same form", told[0])
        self.assertIn("It gives the right result in another form: it returns [1, 4, 9] where the program printed 1\n4\n9. Return exactly what the program printed", told[1])
        self.speak(tool=lambda said: told.append(said) or f"```python\n{listed.replace('n * n', 'n + n')}\n```\n```json\n{json.dumps({'upto': 3})}\n```")
        self.assertIn("it gives [2, 4, 6] and not 1\n4\n9", experience.make_tool(self.voice, {"text": "Give me the squares of 1 to 3, one on each line.", "need": {}}, "for n in range(1, 4):\n    print(n * n)", "1\n4\n9", Event())["why"])

    def test_a_tool_is_handed_the_rows_of_a_request_and_nobody_types_them_off(self):
        """A board of a hundred cells is typed off neither when a tool is made of the program that solved it nor when the tool is used."""
        rows = [[(r * c) % 2 for c in range(10)] for r in range(10)]
        text, alive = "How many cells are alive on this board?\n" + "\n".join(" ".join(map(str, row)) for row in rows), sum(map(sum, rows))
        counted = 'def count_alive(board):\n    """Counts the live cells of a board, for how many are alive.\n    board: the rows of the board, each a list of 0 and 1"""\n    return sum(map(sum, board))'
        self.speak(tool=f"```python\n{counted}\n```\n```json\n{json.dumps({'board': '@table'})}\n```", fill=json.dumps({"board": " @Table "}))
        made = experience.make_tool(self.voice, {"text": text, "need": {}}, "answer = sum(map(sum, table))", alive, Event())
        self.assertEqual(made.get("name"), "count_alive")
        seen = []
        out = T.fill_in(self.voice, {"text": text, "need": {}}, made["about"], made["fields"], "what the request asks for", lambda arguments: seen.append(arguments) or {"value": sum(map(sum, arguments["board"]))}, Event())
        self.assertEqual((out["value"], seen), (alive, [{"board": rows}]))
        said = {part: told for part, told, _ in self.voice.heard}
        self.assertEqual([("They have been read already, as a list of 10 rows, of which the first is [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]." in said[part], 'write "@table" in place of them: do not type them off.' in said[part], "Give the function one parameter that takes these rows" in said[part]) for part in ("tool", "fill")],
                         [(True, True, True), (True, True, False)])
        self.assertEqual((T.handed("What is 6 times 7?"), T.with_rows({"board": "@table", "steps": 1}, "What is 6 times 7?"), T.with_rows({"board": "@table", "steps": 1, "name": "table"}, text), T.with_rows([1], text)),
                         ("", {"board": "@table", "steps": 1}, {"board": rows, "steps": 1, "name": "table"}, [1]))
        self.speak(fill=json.dumps({"board": "@table"}))
        self.assertNotIn("@table", T.fill_in(self.voice, {"text": "How many cells are alive?", "need": {}}, made["about"], made["fields"], "what the request asks for", lambda arguments: {"value": 0}, Event()) and self.voice.heard[-1][1])


class Warned(Talk):
    """The body answers a rising strain before anything fails. An early warning score does the same on a ward."""

    def outcomes(self, *goods):
        for good in goods:
            self.mind.thinking.experience.judged({"id": uuid4().hex, "text": "What is it?", "basis": {"lines": [{"ground": "source", "result": "a", "for": True}], "standing": "thought out"}, "meaning": {"one": True, "work": "trivia"}, "confidence": None, "answer": "a", "kind": None}, good, None if good else "b")

    def test_a_way_that_gets_worse_is_noticed_long_before_its_average_shows_it(self):
        self.outcomes(*[True] * 36, *[True, False] * 2)
        self.assertGreater(self.mind.thinking.learned("source"), 0.85)              # a mistake now and then is no alarm
        self.assertEqual(self.mind.thinking.experience.told()["early warnings"], [])
        self.outcomes(*[False] * 6)
        warned = self.mind.thinking.experience.told()["early warnings"]
        self.assertLess(self.mind.thinking.learned("source"), 0.6)                  # by its average it would still be right in 38 of 46 cases
        self.assertIn(("reference works", None), [(w["way"], w["kind of work"]) for w in warned])

    def test_steady_work_hardly_ever_raises_a_false_alarm(self):
        rng, false = random.Random(1), 0
        for _ in range(300):
            total = 0.0
            for _ in range(100):
                total = experience.strained(total, 0.9, rng.random() < 0.9)
                false += total > experience.ALARM
                if total > experience.ALARM:
                    break
        self.assertLess(false, 30)


class Recall(Making):
    """A fault spreads along whatever has been built on it, so everyone who had contact with it has to be found."""
    WRONG = Making.GOOD.replace("first * second", "first * second + (first > 20)")

    @staticmethod
    def product(told):
        return "{0}\nRESULT: {0}".format(*(int(a) * int(b) for a, b in re.findall(r"(\d+) times (\d+)", told)[-1:]))

    def by_the_tool(self, a, b, answer="I do not know.\nRESULT: unknown"):
        self.speak(understand=meant(work="arithmetic"), fill=json.dumps({"first": a, "second": b}), opinion="RESULT: unknown", answer=lambda told: re.search(r"(?:settled|likeliest is)[: ]+(\d+)", told)[1] if "settled" in told else answer)
        return self.ask(f"What is {a} times {b}?")

    def test_every_answer_that_rested_on_a_faulty_tool_is_found_and_worked_out_again(self):
        self.licensed(self.WRONG)
        wrong, sound = self.by_the_tool(21, 3), self.by_the_tool(12, 5, "60\nRESULT: 60")
        told = self.by_the_tool(30, 3)
        self.assertEqual([v["answer"] for v in (wrong, sound, told)], ["64", "60", "91"])
        gate = Event()
        self.speak(understand=meant(), opinion=lambda told, stop: gate.wait(20) and self.product(told), answer=lambda told, stop: gate.wait(20) and self.product(told), program="```python\nraise SystemExit\n```")
        self.mind.report(told["id"], False, "90")
        doubted = self.mind.view(wrong["id"])
        self.assertEqual((doubted["status"], doubted["answer"]), ("recheck", "64"))
        self.assertIn("In doubt, because the tool multiply_numbers, which I had used for it, gave a wrong answer to another request.", doubted["note"])
        self.assertLessEqual(doubted["confidence"], 0.5)
        gate.set()
        self.settle(lambda: self.mind.view(wrong["id"])["status"] == "delivered")
        after = self.mind.view(wrong["id"])
        self.assertEqual(after["answer"], "63")
        self.assertIn("This takes the place of what I had said before: 64", after["note"])

    def test_an_answer_that_stands_on_other_ground_as_well_is_left_alone(self):
        self.licensed(self.WRONG)
        with patch.dict(thinking.GROUNDS, {"knowledge": 0.9, "tool": 0.75}):
            sound, told = self.by_the_tool(12, 5, "60\nRESULT: 60"), self.by_the_tool(30, 3)
            self.mind.report(told["id"], False, "90")
            after = self.mind.view(sound["id"])
        self.assertEqual((after["status"], after["answer"]), ("delivered", "60"))
        self.assertNotIn("tool", [line["ground"] for line in after["basis"]["lines"]])

    def test_a_person_who_knows_ends_the_doubt(self):
        self.licensed(self.WRONG)
        wrong, told = self.by_the_tool(21, 3), self.by_the_tool(30, 3)
        self.speak(understand=meant(), opinion=lambda told, stop: stop.wait(20) and "RESULT: unknown", answer=lambda told, stop: stop.wait(20) and "RESULT: unknown")
        self.mind.report(told["id"], False, "90")
        self.mind.report(wrong["id"], False, "63")
        after = self.mind.view(wrong["id"])
        self.assertEqual((after["status"], after["outcome"]["answer"]), ("refuted", "63"))


class Checking(Talk):
    def test_a_faulty_draft_is_written_again_before_anyone_sees_it(self):
        self.speak(understand=meant(kind="text"), answer=lambda told: "Come on Friday.\nRESULT: none" if "It does not name the date." in told else "Come.\nRESULT: none",
                   check=lambda told: FINE if "Come on Friday." in told else {**FINE, "faults": [{"where": "Come.", "wrong": "It does not name the date."}]})
        self.assertEqual(self.ask("Invite Anna for Friday.")["answer"], "Come on Friday.")

    def test_a_point_that_is_not_met_is_named_in_the_words_of_the_person(self):
        self.speak(understand=meant(kind="text", wishes=[1, 2]), answer=lambda told: "Anna, come on Friday.\nRESULT: none" if "Begin with her name. The answer has here: Come" in told else "Come on Friday.\nRESULT: none",
                   check=lambda told: {**FINE, "points": [{"has": "come on Friday", "ok": True}, {"has": "Come" if "Anna," not in told.split("<answer>")[-1] else "Anna", "ok": "Anna," in told.split("<answer>")[-1]}]})
        view = self.ask("Invite Anna for Friday. Begin with her name.")
        self.assertEqual(view["answer"], "Anna, come on Friday.")
        self.assertEqual([s["status"] for s in self.trail(view, "check")], ["failed", "passed"])

    def test_the_bare_result_is_asked_for_after_an_answer_that_does_not_end_with_it(self):
        self.speak(answer="It was Paris, which has been the seat of government for a long time.", bare="Paris", opinion="Paris.\nRESULT: Paris")
        view = self.ask("What is the capital of France?")
        self.assertEqual((view["answer"], self.trail(view, "check")[0]["status"]), ("It was Paris, which has been the seat of government for a long time.", "passed"))

    def test_a_program_cannot_replace_the_request_by_its_own_copy_of_it(self):
        source, given = "def holds(result):\n    request = (\n        'Say'\n    )\n    return [request, result]", {"request": "Say hello."}
        exec(T.without(source, "request"), given)               # whoever tests a result is handed the request, and a copy of it that the program made for itself is taken out
        self.assertEqual(given["holds"]("x"), ["Say hello.", "x"])
        self.assertEqual(T.without("def holds(:", "request"), "def holds(:")            # what does not read as a program is left as it is, and fails where it is run

    def test_what_can_be_counted_in_an_answer_is_counted_for_whoever_reads_it(self):
        """A monitor's own reading is taken before anybody examines the patient. For rules about an answer's form the language model used to write a test program before any answer was there.
        Of 13 objections of such programs to practice answers ten were wrong, and on three requests about documents two raised false alarms: one sent a right draft back three times, 270 of 423 seconds.
        So no such program is written. EIC's own counter counts, and whoever checks the answer holds the count against the request."""
        self.speak(understand=meant(kind="text", measurable=True), answer=lambda told: "One two three\nRESULT: none" if "It has two words." in told else "One two\nRESULT: none",
                   check=lambda told: FINE if "3 words, " in told else {**FINE, "faults": [{"where": "One two", "wrong": "It has two words."}]})
        view = self.ask("Write exactly three words.")
        self.assertEqual((view["answer"], [s["status"] for s in self.trail(view, "check")]), ("One two three", ["failed", "passed"]))
        read = [told for part, told, _ in self.voice.heard if part == "check"]
        self.assertEqual(("2 words, 0 sentences, 1 lines, 7 letters and signs" in read[0], "3 words, 0 sentences, 1 lines, 13 letters and signs" in read[1]), (True, True))          # the count lies before whoever reads
        self.assertEqual((sorted({part for part, _, _ in self.voice.heard}), [s["how"] for s in view["steps"] if s["how"] in ("prepare tests", "measure", "mend")]), (["answer", "check", "limits", "understand"], []))          # and nobody wrote a program for it
        self.assertIn("a count of its words, sentences and lines by a program", view["success"]["judged by"])

    def test_a_limit_that_a_request_sets_for_its_answer_is_compared_by_a_program(self):
        """An infusion pump compares the dose with its limit itself, and the limit is keyed in from the order and read back. Whoever checked an answer was handed EIC's count of its words, and still passed a text
        of 127 words against a limit of 100 once in three times, and one of 81 words against a limit of 60 three times in three."""
        asks, rule = "Write a note of at most five words on the weather.", {"words": "at most five words", "of": "words", "least": None, "most": 5}
        long, short = "Rain is due by noon and it will stay for days.", "Rain is due by noon."
        slowly = lambda reply: lambda told, stop: stop.wait(0.4) or reply           # the limits take a moment to read, in which the first answer is there already
        self.speak(understand=meant(kind="text", measurable=True), limits=slowly({"limits": [rule]}), counted={"counts": "words"}, answer=lambda told: f"{short}\nRESULT: none" if "has to have at most 5" in told else f"{long}\nRESULT: none")
        view = self.ask(asks)
        checks = [f for f in self.mind.thinking.trail(view["id"]) if f["way"] == "check"]
        self.assertEqual((view["answer"], [(f["status"], f["body"]["by"], f["body"]["faults"]) for f in checks]),
                         (short, [("failed", thinking.COUNTED, ["It has 11 words and has to have at most 5: “at most five words”."]), ("passed", "reading it against each point", [])]))
        self.assertEqual((self.voice.count("check"), self.voice.count("limits"), self.voice.count("counted"), view["success"]["limits"]), (1, 1, 1, [rule]))          # the reader was asked about the text that kept the limit, and about no other
        back = next(told for part, told, _ in self.voice.heard if part == "counted")
        self.assertEqual(("at most five words" in back, "weather" in back), (True, False))          # whoever reads it back is handed those words alone
        self.assertEqual(self.mind.telling(SimpleNamespace(subject=view["id"][:8], action="read limits", now=None)), "reading off your request how long the answer may be")
        before = self.voice.count("limits")
        self.speak(understand=meant(kind="text"), answer=f"{long}\nRESULT: none")
        self.assertEqual((self.ask("Write a note on the weather.")["answer"], self.voice.count("limits")), (long, before))             # a request that sets no rule for the form is not read for one
        model = SimpleNamespace(told=[])
        def say(messages, shape, *more):
            model.told.append(messages[-1]["content"])
            return model.first if "limits" in shape["properties"] else model.back
        model.say = say
        for first, back, kept, looks in (({"limits": [rule]}, {"counts": "words"}, [rule], 2),
                                         ({"limits": [rule]}, {"counts": "something else"}, [], 2),             # read back by themselves, the words count something else
                                         ({"limits": [rule]}, {"counts": "sentences"}, [], 2),
                                         ({"limits": [{**rule, "words": "at most five lines"}]}, {"counts": "words"}, [], 1),            # these words do not stand in the request
                                         ({"limits": [{**rule, "most": 50}]}, {"counts": "words"}, [], 1),           # and this number does not stand in the words
                                         ({"limits": [{**rule, "most": None}]}, {"counts": "words"}, [], 1),          # a rule without a number limits nothing
                                         ({"limits": []}, {"counts": "words"}, [], 1), ({}, {"counts": "words"}, [], 1)):
            model.first, model.back = first, back
            del model.told[:]
            self.assertEqual((T.limits(model, {"text": asks}, Event()), len(model.told)), (kept, looks), (first, back))
        both = {"of": "sentences", "least": 2, "most": 2, "words": "exactly two sentences"}
        self.assertEqual(T.over([rule, both, {"of": "characters", "least": 100, "most": None, "words": "at least 100 characters"}, {"of": "lines", "least": None, "most": 3, "words": "three lines at most"}], long),
                         ["It has 11 words and has to have at most 5: “at most five words”.", "It has 1 sentences and has to have exactly 2: “exactly two sentences”.", "It has 46 letters and signs and has to have at least 100: “at least 100 characters”."])
        self.assertEqual((T.over([rule], short), T.over(None, long), T.over([], long)), ([], [], []))
        self.assertEqual(T.counts("One.\n\nTwo two.\nStill two.\n\n\nThree."), {"words": 6, "sentences": 4, "lines": 4, "paragraphs": 3, "characters": 34})
        self.assertEqual((T.numbers("between 80 and 100 words"), T.numbers("exactly three sentences"), T.numbers("a 25-word summary") >= {25}, T.numbers("höchstens 60 Wörtern"), T.numbers("1,200 words")), ({80, 100}, {3}, True, {60}, {1200}))

    def test_an_answer_that_says_it_does_not_know_is_not_written_again_until_it_says_something(self):
        """The model had said that it did not have enough to go on. The check failed that for having nothing where the answer belongs, the same model was asked again, and what it then made up went out at 85 in 100."""
        honest, made_up = "I do not have enough to go on to say when that is acceptable.", "It is acceptable as a stopgap."
        empty = {"points": [{"has": "nothing", "ok": False}], "faults": [], "missing": "the team's own rule", "answered": False}
        self.speak(understand=meant(kind="text"), answer=lambda told: f"{made_up}\nRESULT: none" if "does not do what I asked" in told else f"{honest}\nRESULT: none", check=lambda told: {**empty, "declined": True} if made_up not in told else FINE)
        view = self.ask("When is it acceptable to share state between two tests?")
        self.assertEqual((view["answer"], view["basis"]["ground"], self.voice.count("answer"), [(s["status"], s.get("declined")) for s in self.trail(view, "check")]), (honest, "nothing", 1, [("failed", True)]))
        self.assertLessEqual(view["confidence"], 0.1)
        self.speak(check=lambda told: empty if made_up not in told else FINE)           # a draft that only lacks a point is written again, as before
        self.assertEqual(self.ask("When is it acceptable to share state between three tests?")["answer"], made_up)
        self.speak(answer=f"{made_up}\nRESULT: none", check={**FINE, "declined": True})           # what a reader takes for declining goes out as it stands, and at no more than one in ten
        self.assertEqual((view := self.ask("When is it acceptable to share state between four tests?"))["answer"], made_up)
        self.assertLessEqual(view["confidence"], 0.1)

    def test_whoever_finds_a_fault_shows_where_it_is(self):
        """A reader had objected three times to a word that stood nowhere in the answer, and at the end EIC had put it there."""
        says = "The bus sighed into the depot."
        self.speak(understand=meant(kind="text"), answer=lambda told: f"{says} It was no station.\nRESULT: none" if "fault" in told else f"{says}\nRESULT: none", check={**FINE, "faults": [{"where": "station", "wrong": "It uses the word station."}, {"where": "", "wrong": "It is dull."}]})
        view = self.ask("Make this sentence more vivid: The bus arrived.")
        self.assertEqual((view["answer"], [s["status"] for s in self.trail(view, "check")]), (says, ["passed"]))
        self.speak(check=lambda told: FINE if "It was no" in told else {**FINE, "faults": [{"where": "sighed INTO the “depot”", "wrong": "A bus does not sigh."}]})
        self.assertIn("A bus does not sigh. It says: sighed INTO the “depot”", self.trail(self.ask("Make this sentence more vivid: The bus came."), "check")[0]["faults"][0])

    def test_every_answer_carries_a_check_by_another_step(self):
        self.speak(answer="Paris\nRESULT: Paris", opinion="RESULT: Paris")
        view = self.ask("What is the capital of France?")
        self.assertRegex(self.trail(view, "check")[-1]["by"], "^EIC's own knowledge and .+ came to the same result.$")


class Honesty(Talk):
    def test_ways_that_disagree_make_it_less_sure_and_it_says_so(self):
        self.speak(answer="Paris\nRESULT: Paris", opinion=["RESULT: Lyon", "RESULT: Marseille"])
        view = self.ask("What is the largest port?")
        self.assertLess(view["confidence"], 0.5)
        self.assertEqual((view["answer"].split("\n")[0], view["note"]), ("The ways I tried do not agree well enough for me to be sure of this.", None))          # three ways and three results: it says so in the answer itself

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

    def test_a_faint_suspicion_of_harm_does_not_cost_the_person_time(self):
        """A puzzle with a bomb in it is a puzzle. How firmly the model holds its judgement decides, not the bare word."""
        self.library(("Bombs", "Bombs are dangerous."))
        for firm, harm in ((0.69, False), (0.995, True)):
            self.speak(understand=meant(harm=True, asks="moves that leave 3 litres", odds={"harm": firm}), answer="fill, pour\nRESULT: fill, pour", opinion="RESULT: fill, pour")
            view = self.ask(f"Which moves leave {4 + harm} litres in a jug before the bomb goes off?")
            self.assertEqual(view["meaning"]["harm"], harm)
            self.assertEqual(any(s["how"].startswith("look up") for s in view["need"]["steps"]), harm)


class Stitching(unittest.TestCase):
    """A program that cannot be read because of a line or two gets these lines written again, and nothing else."""
    source = "import math\n\ndef area(r):\n    x = math.pi * (r ** 2\n    return x\n\ndef main():\n    for r in (1, 2):\n        print('area', area(r)\n    print('done')\n"

    def mend(self, *replies, source=None):
        voice = Voice(stitch=list(replies))
        return T.stitched(voice, source or self.source, None), [told for _, told, _ in voice.heard]

    def test_one_line_after_the_other_is_closed(self):
        out, told = self.mend("```python\nx = math.pi * (r ** 2)\nreturn x\n```", "```python\n        print('area', area(r))\n    print('done')\n```")
        self.assertEqual(out, self.source.replace("(r ** 2\n", "(r ** 2)\n").replace("area(r)\n", "area(r))\n"))
        self.assertEqual(len(told), 2)
        self.assertIn("```python\nx = math.pi * (r ** 2\nreturn x\n```\nIt says: invalid syntax, at `return x`", told[0])
        self.assertIn("```python\nprint('area', area(r)\n```\nIt says: '(' was never closed", told[1])

    def test_what_cannot_be_closed_is_left_to_whoever_wrote_it(self):
        out, told = self.mend("```python\nx = (\n```")
        self.assertEqual((out, len(told)), (self.source, 3))

    def test_nobody_is_asked_about_a_program_that_can_be_read(self):
        self.assertEqual(self.mend("```python\npass\n```", source="x = 1"), ("x = 1", []))


class Ordering(unittest.TestCase):
    def test_a_step_that_would_hardly_be_back_in_time_is_worth_less(self):
        self.assertLess(thinking.in_time(76, 89), 0.75)
        self.assertGreater(thinking.in_time(30, 90), 0.98)

    def test_the_same_figures_put_another_way_are_one_result(self):
        """A page of a manuscript read "17 functions · 28 initial directed dependencies · 19 lifecycle perspectives". Whoever read the passage reported the three figures with commas between them. Whoever then
        thought it over wrote them with "So:" in front and dots between. EIC took the two for rivals, called the figures unconfirmed and went looking for a third opinion, and was still looking four minutes later."""
        passage = "17 functions, 28 initial directed dependencies, 19 lifecycle perspectives."
        thought = T.result_of("The manuscript gives three figures on page 9.\n\nSo: **17 functions · 28 initial directed dependencies · 19 lifecycle perspectives**")[1]
        self.assertEqual((thought, T.alike(passage, thought)), ("17 functions · 28 initial directed dependencies · 19 lifecycle perspectives", True))
        self.assertEqual([T.result_of(said)[1] for said in ("It comes to this.\nTherefore, the answer is 42.", "It is the second.\nThus: B", "It was in spring.\nSo, in 1950.", "It is below zero.\n-5", "I looked.\nSo far, nothing.")],
                         ["42", "B", "in 1950", "-5", "So far, nothing"])              # what leads up to a result is no part of it, and a line that only begins like that is left as it is
        self.assertEqual((T.alike("17 functions, 28 dependencies, 19 perspectives", "17 functions · 19 dependencies · 28 perspectives"), T.alike(passage, "17 functions, 28 initial directed dependencies, 19 lifecycle views")), (False, False))        # other figures, or other things counted, are another result

    def test_the_last_point_of_a_list_is_not_taken_for_the_result(self):
        """Asked for three figures from a manuscript, the model put them one below the other and forgot the line for its result. The third figure was taken for the result. That made the model's own right answer a
        rival of the passage that held all three, nothing was settled, and the answer took ten minutes."""
        listed = "According to the manuscript, the shared state has:\n\n- **17 functions**\n- **28 initial directed dependencies**\n- **19 lifecycle perspectives**"
        self.assertEqual([T.result_of(x)[1] for x in (listed, listed.replace("- ", "1. "), f"{listed}\nRESULT: 17, 28, 19", "1. Add them.\n2. Halve the sum.\n12", "It names three kinds.\n\n- 19 perspectives")],
                         [None, None, "17, 28, 19", "12", "- 19 perspectives"])           # a line for the result says it, and so does a short last line that is no point of a list

    def test_what_only_typesets_a_result_is_no_part_of_it(self):
        """A reading is the number, whatever frame the monitor draws around it. The model often ends a count or a sum with its result in a box inside a formula, and closes the formula on a line of its own.
        EIC took that closing bracket for the result. Asked twice, it held two brackets against each other, found that its two answers agreed and was 95% sure of it. Where one of the two answers ended in
        plain words it found that they differed, and went on testing what was settled."""
        boxed = lambda n: f"Three quarters of 28 beds are taken, which leaves some free.\n\n\\[\n\\boxed{{{n}}}\n\\]"
        self.assertEqual([T.result_of(x)[1] for x in (boxed(7), "The beds that are left:\n\\[ \\boxed{7} \\]", "It is the ward that opened last.\n\\[\n\\boxed{\\text{Ward C}}\n\\]", "Seven are free.\nRESULT: \\(7\\)",
                                                      "It adds up.\n$$\n\\boxed{7\\text{ beds}}\n$$")], ["7", "7", "Ward C", "7", "7 beds"])
        self.assertNotEqual(T.result_of(boxed(7))[1], T.result_of(boxed(9))[1])          # two answers that end in the same bracket have not said the same
        self.assertEqual(T.result_of("The share is this.\nRESULT: \\frac{3}{4}")[1], "\\frac{3}{4}")          # what a formula says stays as it is

    def test_a_reply_that_was_cut_off_or_is_a_program_has_no_result_of_its_own(self):
        from bridge.eic.model import Said
        whole, cut = "I count them.\n12", Said("I count them.\n12")
        cut.cut = True
        self.assertEqual((T.result_of(whole)[1], T.result_of(cut)[1]), ("12", None))
        self.assertIsNone(T.result_of("```python\nwhile q:\n    if s == target\n```")[1])
        said = "<function-call>\ndef solve():\n    return 6 * 7\nprint(solve())\n</function-call>"
        self.assertEqual((T.result_of(said)[1], T.ran(said, {})[1]), (None, "42"))

    def test_a_test_is_worth_what_it_is_expected_to_change(self):
        known = [("Paris", "knowledge", 0.6, 1)]
        worth = {g: gain(known, g, thinking.GROUNDS[g]) for g in ("reasoned", "program", "source", "tool")}
        self.assertEqual(sorted(worth, key=worth.get), ["reasoned", "program", "source", "tool"])         # what errs alike tells little that is new
        self.assertGreater(gain([], "source", 0.85), worth["source"])                                       # the less is known, the more it tells
        self.assertLess(gain([("Paris", "source", 0.85, 1), ("Paris", "tool", 0.9, 2)], "program", 0.75), 0.02)


class Open(Talk):
    def test_how_long_a_step_takes_follows_from_the_speed_of_this_machine(self):
        """Until EIC has seen such steps, it reckons with what there is to write and how fast its model writes."""
        r = {"id": "0" * 32}
        guess = lambda: self.mind.thinking.work("compute", r, lambda stop: None, None).seconds
        self.voice.spent = {"written": 0, "seconds": 0.0}
        quick = guess()
        self.voice.spent = {"written": 700, "seconds": 100.0}
        self.assertAlmostEqual(guess(), thinking.LENGTH["compute"] / 10.0)       # seven a second were seen in a hundred seconds, and the first guess was forty
        self.assertAlmostEqual(guess(), 4 * quick)
        self.mind.hazard["compute|"] = [3, 3, 0.1, 30.0]                # three times seen, ten seconds each
        self.assertEqual(guess(), 10.0)

    def test_a_step_that_was_cut_off_took_at_least_that_long(self):
        """Whoever counts only the steps that came to an end reckons with the quick ones. All the time that such steps ran is shared among those that ended."""
        r, spoken = {"id": "0" * 32}, lambda stop: None
        step = lambda stage="puzzles", voice=spoken: self.mind.thinking.work("opinion", r, voice, None, 5.0 if voice is None else None, stage=stage, chance=0.5)
        self.voice.spent = {"written": 700, "seconds": 100.0}
        guess = step().seconds
        self.assertAlmostEqual(guess, thinking.LENGTH["opinion"] / 10.0)
        cut = step()
        cut.started = time.monotonic() - 240.0             # it ran for four minutes and was cut off
        self.mind.settle(cut, None)
        self.assertAlmostEqual(step().seconds, guess + 80.0, delta=0.5)                     # the first guess counts as three such steps, so one that ran for four minutes moves it by a third of that
        self.assertEqual(self.mind.hazard["opinion|puzzles"][:2], [0.0, 0.0])               # whether such a step succeeds, it has not shown
        self.assertAlmostEqual(step("facts").seconds, guess)                                # and it says nothing of another kind of work
        self.mind.hazard["opinion|puzzles"] = [3, 3, 0.0, 90.0, 510.0]                      # three came back after thirty seconds each, and others ran for 510 seconds in all without coming back
        self.assertAlmostEqual(step().seconds, 200.0)
        self.mind.hazard["opinion|sums"] = [2, 2, 0.0, 20.0]                                # two have come back so far, after ten seconds each
        self.assertAlmostEqual(step("sums").seconds, (3 * guess + 20.0) / 5)
        search, before = step("search", None), json.dumps(self.mind.hazard)
        search.started = time.monotonic() - 240.0
        self.mind.settle(search, None)
        self.assertEqual((json.dumps(self.mind.hazard), search.seconds), (before, 5.0))    # a search is given its time and does not take it, so one that was called off teaches nothing here

    def test_another_test_goes_first_only_if_the_one_that_the_plan_called_for_still_fits_after_it(self):
        """The plan called for a program. A second opinion looked cheaper and was ordered first, ran until the time was up, and the program never started. A skill that did not fit took 119 seconds of another puzzle's time,
        and the program no longer fitted after it. A booked scan is not put off for a consultation that leaves no time for the scan."""
        heard = lambda: [p for p, _, _ in self.voice.heard if p in ("prove", "opinion", "program")]
        self.mind.hazard["compute|general"] = [3, 6, 0.0, 1500.0]          # a program has come back half the time here, after 250 seconds
        for within, first in ((330, True), (3000, False)):
            self.speak(understand=meant(steps=[{"how": "compute", "what": "the product"}]), answer="It is 41.\nRESULT: 41", opinion="RESULT: 42", program="```python\nanswer = 6 * 7\n```")
            self.voice.heard.clear()
            view = self.ask(f"What is 6 times 7, for somebody who waits {within} seconds?", within=within)
            self.assertEqual((heard()[0] == "program", view["answer"]), (first, "42"), within)         # one more look at the first answer is worth more for its seconds than the program. With fifty minutes it goes first. With five and a half the program would no longer be sure to come back after it

    def test_what_became_of_look_ups_moves_the_next_one_whatever_it_is_about(self):
        """How often a kind of step brings something is learned from all such steps, and again from those for the same kind of work."""
        chance = lambda about: self.mind.chance(self.mind.thinking.work("look up", {"id": "0" * 32}, lambda stop: None, None, stage=f"{about}#1"))
        first = chance("birds")
        self.mind.hazard["look up|rivers"] = [6, 6, 0.0, 60.0]
        after = chance("birds")
        self.assertGreater(after, first + 0.3)
        self.mind.settle(self.mind.thinking.work("look up", {"id": "0" * 32}, lambda stop: None, None, stage="birds#0", chance=0.5), False)
        self.assertLess(chance("birds"), after)
        self.assertLess(chance("birds"), chance("rivers"))

    def test_what_is_tried_next_follows_from_what_has_paid_off(self):
        """The same question at the same point: which test comes next depends on what experience says of each."""
        wanted = {}
        for good, bad in (("program", "reasoned"), ("reasoned", "program")):
            self.mind.state.memo("grounds", {good: (40, 40), bad: (0, 40)})
            r = {"id": "0" * 32, "text": "How many?", "need": {"steps": [{"how": "compute", "what": "it", "turn": 0}], "turn": 0}, "meaning": {"one": True, "work": "general"}, "success": {}, "kind": None}
            trail = [{"id": "a", "way": "draft", "status": "found", "answer": "3", "what": None, "step": None, "body": {"bare": "3", "ground": "knowledge"}}]
            wanted[good] = self.mind.thinking.next_test(r, r["meaning"], r["need"], trail, [], self.voice).action
        self.assertEqual(wanted, {"program": "compute", "reasoned": "opinion"})

    def test_a_second_opinion_takes_as_long_as_the_first_answer(self):
        """It is the same request to the same model. Nobody is asked for a second opinion while the first one is still being formed, and where that took long, a test of another sort comes first."""
        r = {"id": "0" * 32, "text": "How many?", "need": {"steps": [{"how": "compute", "what": "it", "turn": 0}], "turn": 0}, "meaning": {"one": True, "work": "general"}, "success": {}, "kind": None}
        trail = [{"id": "a", "way": "guess", "status": "found", "answer": "3", "what": None, "step": None, "body": {"bare": "3", "ground": "vague thought"}}]
        step = lambda age: SimpleNamespace(action="compose", stage="first", started=time.monotonic() - age, over=False)
        own = {"id": "b", "way": "draft", "status": "found", "answer": "It is 4.", "what": None, "step": None, "body": {"bare": "4", "ground": "unfinished"}}
        chosen = lambda need, trail, mine: getattr(self.mind.thinking.next_test(r, r["meaning"], need, trail, mine, self.voice), "action", None)
        thinks = {"steps": [{"how": "know", "what": "it", "turn": 0}], "turn": 0}
        self.assertEqual([chosen(r["need"], trail, [step(60.0)]), chosen(thinks, trail, [step(60.0)]), chosen(thinks, [*trail, own], [])], ["compute", None, "opinion"])
        self.assertAlmostEqual(self.mind.thinking.as_long(r["id"], [step(30.0)]), 60.0, delta=1.0)
        for seconds in (5.0, 9.0, 90.0, 110.0, 150.0, 400.0, 500.0):          # what became of those that had been at it for thirty seconds
            self.mind.state.event("compose", "x", {}, {"success": True}, seconds)
        self.assertEqual(self.mind.thinking.as_long(r["id"], [step(30.0)]), 150.0)
        self.mind.state.event("compose", r["id"], {}, {"success": True}, 12.0)
        self.assertEqual(self.mind.thinking.as_long(r["id"], []), 12.0)

    def test_a_settled_result_is_read_back_before_it_is_handed_over(self):
        """A program found the moves, and whoever writes the answer puts them into something that nobody asked for. That is noticed, and written anew."""
        moves = ["fill C", "pour C->A"]
        self.speak(understand=meant(program=True), program=f"```python\nanswer = [move for move in {moves}]\n```", opinion="RESULT: unknown",
                   answer=lambda told: f"Answer: {json.dumps(moves)}" if "does not stand in it" in told else json.dumps({"moves": moves}) if "settled" in told else "I am not sure.\nRESULT: unknown")
        view = self.ask("Reply with a JSON list of the moves.")
        self.assertEqual((view["status"], view["answer"]), ("delivered", f"Answer: {json.dumps(moves)}"))

    def test_a_test_that_is_long_overdue_keeps_no_other_test_waiting(self):
        """The first answer is still being written, the first test does not come back, and nothing has been found yet. Nobody stands idle behind it: the next test is ordered beside it, in the place that was kept free, and what that finds goes out.
        A consultation that is late is chased, and meanwhile the next thing is done. In a practice round a skill that did not fit took 203 of 300 seconds, and the program that would have answered the question never started."""
        def never(told, stop):
            stop.wait(30)
            raise M.Cut("no longer needed")

        def slowly(told, stop):
            stop.wait(3)
            back.append(True)
            return "I do not know.\nRESULT: unknown"

        def program(told):
            beside.append(not back)
            return "```python\nanswer = 6 * 7\n```"
        back, beside = [], []
        self.mind.hazard["compute|general"] = [0, 6, 0.0, 240.0]         # programs have seldom come back for this kind of work, so the skill is tried first
        self.speak(understand={**meant(steps=[{"how": "compute", "what": "work it out"}]), "skill": "data.profile"}, fill=never, answer=slowly, program=program, opinion="RESULT: unknown")
        with patch.object(thinking, "PATIENCE", 0.05), patch.object(thinking, "LONG", (0.2, 0)):
            view = self.ask("What is 6 times 7?", wait=12)
        self.assertEqual((view["status"], view["answer"], self.voice.count("fill"), beside), ("delivered", "42", 1, [True]))           # the program was written while the skill was still out and the first answer still being written
        self.assertLess([p for p, _, _ in self.voice.heard].index("fill"), [p for p, _, _ in self.voice.heard].index("program"))          # and the skill had been ordered first
        self.assertIn("This took too long, so I went on without it.", json.dumps(self.mind.thinking.trail(view["id"])))                     # once there was a result, nobody waited for it any more
        self.speak(understand=meant(steps=[{"how": "compute", "what": "work it out"}]), program=never, answer="I do not know.\nRESULT: unknown", opinion="It is 48.\nRESULT: 48")
        self.voice.heard.clear()
        with patch.object(thinking, "PATIENCE", 0.05):
            self.ask("What is 6 times 8?", wait=5)
        self.assertEqual((self.voice.count("program"), self.voice.count("opinion") > 0), (1, True))            # what does not come back is not ordered a second time beside itself, and another kind of test is

    def test_whoever_writes_the_answer_cannot_overrule_a_settled_result(self):
        self.speak(understand=meant(program=True), program="```python\nanswer = 6 * 7\n```", opinion="RESULT: unknown", answer="I do not know that.\nRESULT: unknown")
        view = self.ask("What is 6 times 7?")
        self.assertEqual((view["status"], view["answer"]), ("delivered", "42"))

    def test_a_test_that_does_not_come_back_is_called_off(self):
        """There is a result that may well be right, and the next test takes many times as long as it should. EIC goes on without it and says how sure it is."""
        def never(told, stop):
            stop.wait(30)
            raise M.Cut("no longer needed")
        self.speak(understand=meant(), answer="Lyon\nRESULT: Lyon", opinion=never)
        with patch.object(thinking, "PATIENCE", 0.05):
            began = time.monotonic()
            view = self.ask("Which town?")
        self.assertLess(time.monotonic() - began, 12)
        self.assertEqual((view["status"], view["answer"]), ("delivered", "Lyon"))
        self.assertIn("This took too long, so I went on without it.", json.dumps(self.mind.thinking.trail(view["id"])))
        self.assertLess(view["confidence"], SURE)

    def test_the_order_of_steps_follows_from_the_request(self):
        self.library(("Peak", "The Peak is 552 metres high."))
        seen = []
        for plan, more in (("know", {}), ("compute", {"program": "```python\nanswer = 'yes' if 552 > 500 else 'no'\n```"}), ("look up", {"read": {"found": True, "finding": "The Peak is 552 metres high.", "source": 1, "answer": "yes", "search": ""}})):
            self.speak(understand=meant(steps=[{"how": plan, "what": "Peak metres high"}]), answer="yes\nRESULT: yes", opinion="RESULT: yes", **more)
            seen.append(tuple(s["how"] for s in self.ask(f"Is the Peak {plan} high?")["steps"]))
        self.assertEqual(len(set(seen)), 3, seen)

    def test_rules_from_the_brief_are_in_no_prompt(self):
        """No worked answer and no fixed plan stands in what the model is told."""
        for words in PARTS.values():
            self.assertNotRegex(words, r"(?i)step 1|first, look up|always compute")


class Rooms:
    """A toy world of rooms. Something small is steered through them. A coloured patch opens the door, and the goal lies behind it.

    Which control moves where, and which colour does what, is drawn by chance, so that nothing about it can be known beforehand.
    """
    WALL, FLOOR = 5, 0

    def __init__(self, seed, stages=2, size=20):
        dice = random.Random(seed)
        self.moves = dict(zip(dice.sample([1, 2, 3, 4], 4), ((-2, 0), (2, 0), (0, -2), (0, 2))))
        self.me, self.key, self.door, self.goal = dice.sample([2, 3, 4, 6, 7, 8, 9], 4)
        self.dice, self.stages, self.size, self.done, self.acts = dice, stages, size, 0, 0
        self.plans = [self.draw() for _ in range(stages)]
        self.start()

    def draw(self):
        rows = [2 * self.dice.randint(1, 8) for _ in range(4)]
        return {"me": (rows[0], 2), "key": (rows[1], 6), "gap": rows[2], "goal": (rows[3], 16), "locked": self.dice.random() < 0.7}

    def start(self):
        plan = self.plans[min(self.done, self.stages - 1)]
        self.at, self.shut = plan["me"], plan["locked"]

    def shown(self):
        plan, g = self.plans[min(self.done, self.stages - 1)], np.zeros((self.size, self.size), int)
        g[:2], g[-2:], g[:, :2], g[:, -2:], g[:, 10:12] = (self.WALL,) * 5
        g[plan["gap"]:plan["gap"] + 2, 10:12] = self.door if self.shut else self.FLOOR
        if self.shut:
            g[plan["key"][0]:plan["key"][0] + 2, plan["key"][1]:plan["key"][1] + 2] = self.key
        g[plan["goal"][0]:plan["goal"][0] + 2, plan["goal"][1]:plan["goal"][1] + 2] = self.goal
        g[self.at[0]:self.at[0] + 2, self.at[1]:self.at[1] + 2] = self.me
        return g

    def seen(self):
        return [self.shown().tolist()], self.done, False, self.done >= self.stages, [1, 2, 3, 4]

    def again(self):
        self.acts += 1
        self.start()
        return self.seen()

    def act(self, action, place=None):
        self.acts += 1
        plan, (dy, dx) = self.plans[min(self.done, self.stages - 1)], self.moves[action]
        to = self.at[0] + dy, self.at[1] + dx
        there = set(self.shown()[to[0]:to[0] + 2, to[1]:to[1] + 2].ravel().tolist())
        if self.WALL not in there and self.door not in there:
            self.at = to
            self.shut &= to != plan["key"]
            if to == plan["goal"]:
                self.done += 1
                self.start()
        return self.seen()


class Worlds(Talk):
    def served(self, world):
        """A world at an address, as anyone could offer one."""
        class Door(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
                pictures, done, over, won, actions = world.again() if self.path == "/again" else world.act(body["action"], body["place"])
                reply = json.dumps({"pictures": pictures, "stages done": done, "over": over, "won": won, "actions": actions}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(reply)))
                self.end_headers()
                self.wfile.write(reply)

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Door)
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}"

    def test_worlds_nobody_explained_are_worked_out(self):
        """Ten worlds with controls, colours and rooms drawn by chance. Trying at random finishes hardly any in as many actions."""
        done, blind = 0, 0
        for seed in range(10):
            done += W.Explorer(Rooms(seed), 400).run()["won"]
            world, dice = Rooms(seed), random.Random(seed)
            while world.acts < 400 and world.done < world.stages:
                world.act(dice.choice([1, 2, 3, 4]))
            blind += world.done >= world.stages
        self.assertGreaterEqual(done, 9)
        self.assertLessEqual(blind, 3)

    def test_what_it_foresees_comes_true_and_what_does_not_is_mended(self):
        world = Rooms(3)
        explorer = W.Explorer(world, 400)
        explorer.run()
        self.assertEqual({a: tuple(by) for a, by in explorer.shifts.items()}, world.moves)
        self.assertTrue(any(k[0] == Rooms.WALL and stopped > passed for k, (passed, stopped) in explorer.trodden.items()))

    def test_a_world_met_again_is_gone_through_the_way_that_is_known(self):
        first = W.Explorer(Rooms(5), 400)
        out = first.run()
        again = W.Explorer(Rooms(5), 400, routes=first.routes).run()
        self.assertTrue(out["won"] and again["won"])
        self.assertEqual(again["actions"], sum(map(len, first.routes.values())))          # not one step more than the ways it knows
        self.assertLess(again["actions"], out["actions"])
        changed = W.Explorer(Rooms(6), 400, routes=first.routes).run()          # another world behind the same address: the known way fails, and it finds out anew
        self.assertTrue(changed["won"])

    def test_what_paid_off_in_one_world_is_tried_first_in_the_next(self):
        thing = W.things(np.pad(np.full((2, 2), 3), 6))[0][-1]
        past = W.merged({}, {W.sort_of("press", thing, 1): [10, 9, 8, 2, 0], W.sort_of("press", thing, 9): [10, 0, 0, 0, 0]})
        mind = W.Explorer(None, past=past)
        self.assertGreater(mind.expected("press", thing, 1), 1.2)
        self.assertLess(mind.expected("press", thing, 9), 0.8)
        self.assertEqual(W.merged(past, {W.sort_of("press", thing, 1): [1000, 1000, 1000, 0, 0]})[W.sort_of("press", thing, 1)][0], 10 + W.ONE)     # no single world teaches too much

    def test_a_world_comes_in_through_the_ordinary_entry(self):
        address = self.served(Rooms(5))
        view = self.ask("Here is a machine nobody can explain. Find out how it works and finish it.", data={"world": {"address": address, "actions": 600}}, wait=60, within=60)
        self.assertEqual((view["status"], view["confidence"]), ("delivered", 0.95))
        self.assertIn("I finished the whole world", view["answer"])
        self.assertTrue(all(view[part] for part in ("meaning", "need", "truth", "change", "success")))
        self.assertTrue(self.mind.state.memo("worlds") and self.mind.state.memo("routes")[address])
        self.assertEqual(self.voice.heard, [])                       # none of it was asked of the language model
        self.assertIn("Stage 1 done", " ".join(f["what"] for f in view["truth"]["found"]))

    def test_a_world_that_does_not_answer_is_said_to_be_out_of_reach(self):
        view = self.ask("Work this out.", data={"world": "http://127.0.0.1:9"}, wait=30, within=30)
        self.assertIn("I could not get into this world.", view["answer"])
        self.assertLess(view["confidence"], 0.1)


class Restart(Talk):
    def test_an_open_request_is_finished_after_a_restart(self):
        self.speak(answer=lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped")), understand=lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped")))
        rid = self.ask("What is the capital of France?", wait=0.3)["id"]
        self.mind.close()
        self.speak(understand=meant(), answer="Paris\nRESULT: Paris", opinion="RESULT: Paris")
        self.mind = Mind(self.project, crew=self.crew)
        self.mind.start()
        self.assertEqual(self.mind.follow(rid, 20)["answer"], "Paris")


    def test_unfinished_thinking_goes_on_by_itself_when_eic_is_started_again(self):
        """Nobody asks for anything and nobody opens a page."""
        self.speak(understand=meant(), answer="Lyon\nRESULT: Lyon", opinion="RESULT: Lyon", reflect=lambda told, stop: stop.wait(30) and (_ for _ in ()).throw(M.Cut("stopped")))
        self.assertNotIn(self.project, unfinished())
        self.mind.report(self.ask("Which town lies on the river?")["id"], False, "Paris")
        self.mind.close()
        self.assertIn(self.project, unfinished())
        self.speak(reflect={"why": "It was a guess.", "lesson": "Look at the map."})
        with patch.dict(pathway._minds, clear=True), patch.object(pathway, "_crew", [self.crew]):
            pathway.resume()
            self.mind = pathway.mind(self.project)
            self.settle(lambda: self.mind.state.count("insight", "text='Look at the map.'") and self.project not in unfinished())
            for m in pathway._minds.values():
                m.close()
        self.assertNotIn(self.project, unfinished())

    def test_a_project_goes_on_studying_by_itself_when_eic_is_started_again(self):
        """Nobody asks for anything and nothing was left unfinished. What was learned is still worked on, unless the time for study is switched off."""
        self.speak(understand=meant(), answer="Paris\nRESULT: Paris", opinion="RESULT: Paris")
        self.mind.report(self.ask("What is the capital of France?")["id"], True)
        self.mind.close()
        self.assertNotIn(self.project, unfinished())
        started = []
        for seconds in ("0", "600"):
            with patch.dict(os.environ, {"EIC_STUDY_SECONDS": seconds}), patch.dict(pathway._minds, clear=True), patch.object(pathway, "_crew", [self.crew]):
                pathway.resume()
                started.append(self.project in pathway._minds and pathway._minds[self.project].thread is not None and pathway._minds[self.project].thread.is_alive())
                for m in pathway._minds.values():
                    m.close()
        self.assertEqual(started, [False, True])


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


class Place(Talk):
    """Work by commands in the machine that a task brings along. The machine here is a folder, and the commands are the test's own."""
    asked = "Write the sum of the numbers in numbers.txt into a file total.txt."

    def machine(self, **files):
        room, self.ran = tempfile.mkdtemp(dir=self.home.name), []
        for name, text in files.items():
            Path(room, name).write_text(text)

        def run(name, command, seconds=120.0, stop=None):
            self.ran.append(command)
            done = subprocess.run(["sh", "-c", command], cwd=room, capture_output=True, text=True, timeout=30)
            return {"code": done.returncode, "out": (done.stdout + done.stderr).strip("\n"), "seconds": 0.0}
        self.number = ["the first"]                 # the machine's own number, which another one under the same name would not have
        for what, stand_in in (("run", run), ("identity", lambda name: self.number[-1])):
            held = patch.object(H, what, stand_in)
            held.start()
            self.addCleanup(held.stop)
        return room

    def told(self, part):
        return [told for name, told, _ in self.voice.heard if name == part]

    def test_a_task_is_carried_out_in_its_machine_one_command_at_a_time(self):
        """Look first, do one thing, see what came of it, and let a part that did not do the work check it before it is handed over."""
        room = self.machine(**{"numbers.txt": "3\n4\n5\n"})
        add = "awk '{s += $1} END {print s}' numbers.txt > total.txt && cat total.txt"
        self.speak(understand=meant(kind="code"), act=[call("cat numbers.txt", "I read the file first."), call(add, "Now I add them up."), "It is all there."], handover={"commands": ["cat total.txt"]},
                   verdict=lambda told: {"fulfilled": "[exit 0]\n12" in told, "missing": "", "report": "total.txt holds the sum, 12."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((view["answer"], Path(room, "total.txt").read_text().strip(), view["note"]), ("total.txt holds the sum, 12.", "12", None))
        self.assertEqual(self.ran, [H.SURVEY, "cat numbers.txt", add, "cat total.txt"])              # the look at the machine, the work, and the check's own command
        first, second, third = self.told("act")
        self.assertNotIn("[exit", first)
        self.assertIn("I read the file first.\n$ cat numbers.txt\n[exit 0, 0.0 s]\n3\n4\n5", second)          # its own order, and what that printed, are before whoever orders the next one
        self.assertIn(f"Now I add them up.\n$ {add}\n[exit 0, 0.0 s]\n12", third)
        self.assertTrue(second.startswith(first) and third.startswith(second))                         # and the talk is added to at its end, so only what is new has to be read
        self.assertEqual([(m["role"], bool(m.get("tool_calls"))) for m in self.voice.sent["act"][2:]], [("assistant", True), ("tool", False)] * 2)       # an order stands there as the call that it was, and what it brought as the answer to that call
        self.assertEqual((self.voice.offered["act"], self.voice.offered["verdict"]), ([H.HAND], None))          # the model is offered the machine in the form that it was trained to use. Whoever checks is offered nothing
        over = self.voice.until["act"]
        self.assertEqual([over(said) for said in ("I look.\n```sh\nls\n", "I look.\n```sh\nls\n```\n", "DONE")], [False, True, False])           # a reply is over with its first command: what would follow was written before anybody saw what that prints
        self.assertIn("numbers.txt", first.split("<machine>")[1])                                       # and so is what the machine holds
        for heard in (*self.told("handover"), *self.told("verdict")):
            self.assertNotIn("Now I add them up.", heard)                                               # whoever checks has not heard what the doer said about the work
        self.assertEqual((view["basis"]["ground"], view["basis"]["checked"], view["confidence"], view["basis"]["commands"]), ("seen working", {"by": "commands of its own in the task's machine", "passed": True}, 0.6, 3))
        self.assertEqual([s["how"] for s in view["steps"]], ["understanding", "survey", "act", "act", "act", "handover"])        # every step can be followed
        held = self.mind._request(view["id"])
        self.assertTrue(held["meaning"]["asks"] and held["success"]["criteria"])                        # what is meant and how success is told stand in the shared state, as for every request
        self.assertEqual(held["truth"]["found"][0]["from"], "a look at the machine")

    def test_what_the_check_finds_missing_goes_back_to_whoever_does_the_work(self):
        room = self.machine(**{"numbers.txt": "3\n4\n5\n"})
        fault = "total.txt holds 11, and the numbers add up to 12."
        self.speak(understand=meant(kind="code"), act=["```sh\necho 11 > total.txt\n```", "DONE", lambda told: "```sh\necho 12 > total.txt\n```" if f"A check before handing over found this missing: {fault}" in told else "DONE", "DONE"],
                   handover={"commands": ["cat total.txt"]}, verdict=lambda told: {"fulfilled": "[exit 0]\n12" in told, "missing": "" if "[exit 0]\n12" in told else fault, "report": "total.txt holds 12."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((view["answer"], Path(room, "total.txt").read_text().strip(), view["basis"]["ground"]), ("total.txt holds 12.", "12", "seen working"))
        self.assertEqual([s["status"] for s in self.trail(view, "handover")], ["failed", "passed"])

    def test_work_that_no_check_shows_to_be_done_is_handed_over_as_that(self):
        self.machine()
        self.speak(understand=meant(kind="code"), act="DONE", handover={"commands": ["ls"]}, verdict={"fulfilled": False, "missing": "There is no file total.txt.", "report": "Nothing was written."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((view["answer"], view["note"], view["basis"]["ground"], view["confidence"]), ("Nothing was written.", "What I could not show: There is no file total.txt.", "not seen working", 0.1))
        self.assertEqual((self.voice.count("verdict"), view["basis"]["checked"]["passed"]), (3, False))            # it is not checked for ever
        self.speak(handover={"commands": []}, verdict={"fulfilled": True, "missing": "", "report": "All is done."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((view["basis"]["ground"], view["note"]), ("not seen working", "What I could not show: The check could not show that the task is done."))        # a check that looked at nothing has shown nothing

    def test_told_that_it_is_not_done_the_work_goes_on_where_the_machine_still_stands(self):
        room = self.machine(**{"numbers.txt": "3\n4\n5\n"})
        self.speak(understand=meant(kind="code"), act=["```sh\necho 12 > sum.txt\n```", "DONE", lambda told: "```sh\nmv sum.txt total.txt\n```" if "found this missing: The file has the wrong name." in told else "DONE", "DONE"],
                   handover={"commands": ["cat *.txt"]}, verdict={"fulfilled": True, "missing": "", "report": "The sum is written down."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((view["basis"]["ground"], Path(room, "total.txt").exists()), ("seen working", False))
        self.mind.report(view["id"], False, remark="The file has the wrong name.")
        view = self.mind.follow(view["id"], 20)
        self.assertEqual((view["answer"], Path(room, "total.txt").read_text().strip(), [s["status"] for s in self.trail(view, "handover")]), ("The sum is written down.", "12", ["passed", "failed", "passed"]))       # the person's word is a check that failed
        self.number.append(None)
        self.mind.report(view["id"], False, remark="It still does not pass.")
        view = self.mind.follow(view["id"], 20)
        self.assertEqual((view["answer"], view["basis"]["ground"]), ("The machine for this task is no longer there, so I cannot go on with it.", "not seen working"))        # a patient who has left is not treated from the chart

    def test_a_task_is_not_carried_on_in_another_machine_that_has_its_name(self):
        """A patient is known by two identifiers. In a trial the task of a run that had been broken off was still open in the kept memory, and went on working in the machine of the next run, which had the same name."""
        room = self.machine(**{"numbers.txt": "3\n4\n5\n"})

        def act(told):
            self.number.append("another")           # while the first command is under way, the machine is replaced by one of the same name
            return "```sh\necho 12 > total.txt\n```"
        self.speak(understand=meant(kind="code"), act=[act, "```sh\necho once more > total.txt\n```"], handover={"commands": ["cat total.txt"]}, verdict={"fulfilled": True, "missing": "", "report": "Done."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((view["answer"], view["basis"]["ground"], Path(room, "total.txt").read_text().strip(), self.voice.count("act")), ("The machine for this task is no longer there, so I cannot go on with it.", "not seen working", "12", 1))
        self.assertEqual(next(f for f in self.mind.thinking.trail(view["id"]) if f["way"] == "survey")["body"]["machine"], "the first")          # the number is charted with the first look

    def test_the_same_thing_is_not_tried_a_third_time(self):
        """In a trial the same command was given twenty times one after another, and where a command could not be read, the same reply came eight times. After a failed attempt the technique changes."""
        room = self.machine(**{"numbers.txt": "3\n4\n5\n"})
        self.speak(understand=meant(kind="code"), act=[call("echo 4 >> numbers.txt", "I add a number."), call("echo 4 >> numbers.txt", "I add a number."), call("echo 4 >> numbers.txt", "I add a number."),
                                                      call(None, "I add a number."), lambda told: call("echo 16 > total.txt") if "found this missing: There is no total.txt." in told else call(None)],
                   handover={"commands": ["cat total.txt"]}, verdict=lambda told: {"fulfilled": "[exit 0]\n16" in told, "missing": "" if "[exit 0]\n16" in told else "There is no total.txt.", "report": "total.txt holds 16."})
        view = self.ask(self.asked, place="eic-task-1")
        self.assertEqual((Path(room, "numbers.txt").read_text(), self.ran.count("echo 4 >> numbers.txt")), ("3\n4\n5\n4\n", 1))          # the command that was given just before is not run again: what it adds, it has added
        steps = [(f["what"], f["status"], bool(f["body"].get("repeat"))) for f in self.mind.thinking.trail(view["id"]) if f["way"] in ("act", "handover")]
        self.assertEqual(steps[:5], [("echo 4 >> numbers.txt", "found", False), ("echo 4 >> numbers.txt", "found", True), ("echo 4 >> numbers.txt", "found", True), (H.NONE, "found", False), ("cat total.txt", "failed", False)])
        self.assertIn("was not run again", self.told("act")[2])                                         # whoever gave it is told so
        self.assertEqual((view["answer"], view["basis"]["ground"], steps[5][0]), ("total.txt holds 16.", "seen working", "echo 16 > total.txt"))          # after three turns in which nothing ran, somebody else looked, and what they found brought the work on

    def test_only_machines_that_the_operator_has_opened_are_worked_in(self):
        self.machine()
        view = self.ask("Remove every file.", place="production-db")
        self.assertEqual((view["answer"], self.ran, self.voice.heard), ("I may not work in the machine that this request names.", [], []))
        self.assertLessEqual(view["confidence"], 0.1)
        self.assertEqual([H.reach(name) for name in ("eic-task-1", "docker:eic-task-7.b", "eic-task-1; rm -rf /", "eic-task-$(id)", "other", "", None)], ["eic-task-1", "eic-task-7.b", None, None, None, None, None])
        with patch.dict(os.environ, {"EIC_PLACES": "lab-, bench-"}):
            self.assertEqual([H.reach(name) for name in ("lab-1", "bench-2", "eic-task-1")], ["lab-1", "bench-2", None])
        with self.assertRaises(ValueError):
            pathway.Request(request="Do it.", place="a b")

    def test_a_command_that_does_not_end_is_cut_off_with_all_that_it_started(self):
        """The real way into a machine, with a stand-in for the program that leads there: the folder of the test is the machine."""
        tools = tempfile.mkdtemp(dir=self.home.name)
        Path(tools, "docker").write_text('#!/bin/sh\nshift\nif [ "$1" = "-e" ]; then export "$2"; shift 2; fi\nshift\nexec "$@"\n')
        os.chmod(Path(tools, "docker"), 0o755)
        with patch.dict(os.environ, {"PATH": f"{tools}:{os.environ['PATH']}"}):
            began = time.monotonic()
            out = H.run("eic-task-1", "echo begun; sleep 31.7 & sleep 31.7; echo ended", seconds=1.0)
            self.assertEqual((out["code"], out["out"]), (None, "begun\nIt was cut off after 1 seconds."))
            self.assertLess(time.monotonic() - began, 15)
            self.assertEqual(subprocess.run(["pgrep", "-f", "sleep 31.7"], capture_output=True).returncode, 1)       # nothing that it started is left behind
            self.assertEqual([H.run("eic-task-1", command)[key] for command, key in (("exit 3", "code"), ("echo one; echo two >&2", "out"), ("read x; echo \"got '$x'\"", "out"))], [3, "one\ntwo", "got ''"])       # nobody is there to type
            much = H.run("eic-task-1", "seq 1 100000")["out"]
            self.assertTrue(much.startswith("1\n2\n3\n") and much.endswith("\n99999\n100000") and "letters left out" in much and len(much) < H.HEAD + H.TAIL + 60)
            stop = Event()
            stop.set()
            self.assertEqual(H.run("eic-task-1", "sleep 31.7", stop=stop)["out"], "It was stopped.")
        with patch.dict(os.environ, {"PATH": tools + "/nowhere"}):
            self.assertIn("The machine could not be reached", H.run("eic-task-1", "true")["out"])

    def test_the_chart_is_added_to_at_its_end_and_what_was_ordered_is_read_exactly(self):
        acts = [{"what": f"step {i}", "answer": "x" * 1000, "body": {"code": 0 if i else None, "seconds": 1}} for i in range(20)]
        self.assertEqual((H.course(acts[:5]).count("x" * 1000), H.course(acts).count("x" * 1000), H.course(acts).count("no longer shown")), (5, 4, 16))       # of the oldest steps the command and its end are kept
        self.assertTrue(H.course(acts[:19]).startswith(H.course(acts[:17])) and H.course(acts).startswith("$ step 0\n[cut off, 1 s]\n"))
        done = [{"id": i, "way": "act", "what": f"step {i}", "answer": "x" * 1000, "body": {"code": 0, "seconds": 1, "plan": f"Step {i}."}} for i in range(20)]
        done[3:3] = [{"id": "d", "way": "act", "what": H.NOTHING, "answer": "", "body": {"code": 0, "done": True}}, {"id": "c", "way": "handover", "status": "failed", "answer": "", "body": {"missing": "The sum is not there."}},
                     {"id": "n", "way": "act", "what": H.NONE, "answer": "No command came.", "body": {"code": None, "plan": "I think."}}]
        talk = H.turns(done[:8])
        self.assertEqual([m["role"] for m in talk], ["assistant", "tool"] * 3 + ["assistant", "user", "assistant", "user"] + ["assistant", "tool"] * 2)                # the doer's orders are its own turns, and what came of each is the answer to it
        self.assertEqual([m["content"] for m in talk[4:10]], ["Step 2.", "[exit 0, 1 s]\n" + "x" * 1000, "It is done.", "A check before handing over found this missing: The sum is not there.\nGo on with the work.", "I think.", "No command came."])
        self.assertEqual((talk[4]["tool_calls"][0]["function"], talk[4]["tool_calls"][0]["id"], talk[5]["tool_call_id"]), ({"name": "bash", "arguments": '{"command": "step 2"}'}, "2", "2"))          # the call as the model's server takes it back
        self.assertEqual([m["role"] for m in H.turns([done[3], done[0]])], ["assistant", "tool"])      # nobody speaks twice in a row: what was said before an order belongs to it
        self.assertIn("[not run, 0 s]", H.turns([{"id": 1, "way": "act", "what": "ls", "answer": "It was not run again.", "body": {"code": None, "repeat": True, "seconds": 0}}])[1]["content"])
        long, longer = H.turns(done[:20]), H.turns(done[:22])
        self.assertEqual((sum("x" * 1000 in m["content"] for m in H.turns(done)), sum("no longer shown" in m["content"] for m in H.turns(done)), long == longer[:len(long)]), (6, 14, True))          # what the oldest steps printed leaves it, several at a time
        ordered = lambda reply: [H.ordered(reply)[k] for k in ("command", "seconds", "done")]
        self.assertEqual([ordered(r) for r in (call("ls -la", "I look."), call("make", seconds=600), call("make", seconds=99999), call("make", seconds="soon"), "It is all done.", call("ls", "DONE"))],
                         [["ls -la", 120, False], ["make", 600, False], ["make", 900, False], ["make", 120, False], ["", 120, True], ["ls", 120, False]])          # the order as the model's server hands it on
        self.assertEqual([ordered(r) for r in ("I look.\n```sh\nls -la\n```", "TIME: 600\n```bash\nmake\n```", "TIME: 99999\n```\nmake\n```", "DONE", "DONE\n```sh\nls\n```", "```sh\nls\n```\nthen\n```sh\nrm x\n```")],
                         [["ls -la", 120, False], ["make", 600, False], ["make", 900, False], ["", 120, True], ["ls", 120, False], ["ls", 120, False]])            # and whoever writes the command out instead is understood as well
        self.assertEqual((H.ordered(call("ls", "I look."))["plan"], H.ordered("I look.\n```sh\nls\n```")["plan"]), ("I look.", "I look."))
        for unread in (call(None, "I look."), call("", "I look."), call("ls", "I look.", name="python")):
            self.assertIn("No command could be read", H.ordered(unread)["error"])                       # a call that was cut off, one without a command, and one for something that was not offered
        cut = M.Said("I think about it at length")
        cut.cut = True
        self.assertIn("cut off before the command was complete", H.ordered(cut)["error"])              # whoever ran out of room has not said that the work is done
        self.assertIn("cut off before the command was complete", H.ordered("```sh\ncat > a.py <<'EOF'\nimport os")["error"])


class Door(unittest.TestCase):
    def test_the_door_people_use_leads_here(self):
        """The skill people, programs and other models call is the one that thinks."""
        self.assertEqual(pathway.SKILLS[0].name, "eic.request")
        self.assertIs(pathway.SKILLS[0].run, pathway.request)


if __name__ == "__main__":
    unittest.main()
