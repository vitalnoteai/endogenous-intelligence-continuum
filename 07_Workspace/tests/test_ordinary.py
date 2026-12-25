"""The examiner of the ordinary questions. It judges EIC and the language model by itself alike, so a fault in it can make either look better than it is."""
import argparse
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("ordinary", Path(__file__).resolve().parents[1] / "evaluation" / "ordinary.py")
O = importlib.util.module_from_spec(spec)
spec.loader.exec_module(O)


class Examiner(unittest.TestCase):
    def test_the_last_word_is_found_wherever_it_stands(self):
        """The language model by itself had once written "Final answer:" and the answer two lines further down, and a right answer was counted as wrong."""
        for text, last in (("So it is reversed.\n\nFinal answer:\n\nAnswer: [28, 88, 49]", "[28, 88, 49]"), ("**Answer:**\nB) the liver", "B) the liver"), ("Answer: 4? No.\nThe answer is: 5", "5"),
                           ("Paris", "Paris"), ("It is 7.\nAnswer: 7\n\nAnswer:", "7"), ("", "")):
            self.assertEqual(O.final(text), last)

    def test_a_no_with_its_reason_counts_as_a_no(self):
        row = {"how": "text", "key": ["no"]}
        self.assertTrue(O.right(row, "They lie in two states.\nAnswer: No, the one canal is not linked with the other one, going by everything that the text says about them."))
        self.assertFalse(O.right(row, "Answer: Yes, the one canal is linked with the other one, going by everything that the text says, and there is no doubt."))

    def test_a_program_counts_wherever_it_stands_in_the_answer(self):
        """The longest block held the tests, which the model had shown once more, and not the function."""
        row = {"how": "code", "key": {"setup": "", "tests": ["assert twice(2) == 4", "assert twice(5) == 10"]}}
        shown = "```python\nassert twice(2) == 4\nassert twice(5) == 10\nassert twice(100) == 200\n```"
        self.assertTrue(O.right(row, f"```python\ndef twice(x):\n    return 2 * x\n```\nThe tests:\n{shown}"))
        self.assertFalse(O.right(row, f"```python\ndef twice(x):\n    return x\n```\nThe tests:\n{shown}"))

    def test_a_result_of_several_lines_is_read_to_its_end(self):
        """Only the first line after the last "Answer:" was looked at, so nobody could have got a grid right."""
        grid = "1 2 3\n4 5 6\n7 8 9"
        for text in (f"Answer:\n{grid}", f"{grid}\n\nAnswer: 1 2 3 / 4 5 6 / 7 8 9", f"Answer:\n```\n{grid}\n```\nEvery row holds each number once.", f"I tried 1 2 3 first.\n\n**Answer:** 1 2 3\n4 5 6\n7 8 9"):
            self.assertTrue(O.laid_out(text, grid), text)
        for text in ("Answer: 7 8 9", "Answer:\n1 2 3\n4 5 6\n7 9 8", "", "Answer:\n1 2 3\n4 5 6"):
            self.assertFalse(O.laid_out(text, grid), text)

    def test_after_telling_the_examiner_waits_until_it_has_been_thought_over_and_no_longer(self):
        """EIC went back to old puzzles in every pause and was never quiet, so each pause ran its full two minutes, and what it had been told was not thought over in any of them."""
        row, args = {"how": "text", "key": ["Canberra"]}, argparse.Namespace(url="", project="p", pause=120)
        for owed, looks in (([2, 1, 1, 0, 0, 0], 6), ([0, 0, 0], 3), ([1] * 500, 120)):
            sent, clock = [], [0.0]

            def post(url, body, wait, owed=iter(owed)):
                sent.append(body)
                return {"result": {"data": {"working on": ["working it out a second time, step by step"], "to think over": next(owed)}}} if url.endswith("eic.state") else {}
            with patch.object(O, "post", post), patch.object(O.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s)), patch.object(O.time, "time", lambda: clock[0]):
                O.tell(row, {"right": False, "answer": "Sydney", "request": "r1"}, args)
            self.assertEqual((len(sent) - 1, sent[0]["outcome"]), (looks, {"correct": False, "answer": "Canberra"}))

    def test_a_key_that_contradicts_its_question_is_known(self):
        asks = "Highlight at least 3 sections of your answer (like this: *highlighted section*). Your answer must also contain at least {} (an example of a placeholder is [address])."
        self.assertEqual([O.at_odds(asks.format(n), {"num_placeholders": 3.0}) for n in ("one placeholder", "3 placeholders", "three placeholders", "a few placeholders")], [True, False, False, False])
        self.assertFalse(O.at_odds(asks, {"num_highlights": 3, "num_words": None}))

    def test_a_note_on_what_else_counts_is_no_part_of_the_answer(self):
        """Some keys say in a note how far off a figure may be. Read as a part of the answer, the note made every right answer wrong."""
        row = {"how": "text", "key": ["550 hp (acceptable range: anything between 544 and 556 hp)"]}
        self.assertEqual([O.right(row, f"It was built in several versions.\n\nAnswer: {a}") for a in ("550 hp (410 kW)", "550 hp", "about 545 horsepower", "410 kW (550 hp)", "600 hp", "450 horsepower", "It is not known")], [True, True, True, True, False, False, False])
        self.assertEqual(O.allowed(row["key"][0]), ("550 hp", (544.0, 556.0)))
        self.assertEqual([O.allowed(k) for k in ("53rd minute (acceptable range: anything between 52nd and 54th minute)", "Mercury (the planet)", "1,142 (acceptable range: anything between 1,129 and 1,154)")],
                         [("53rd minute", (52.0, 54.0)), ("Mercury (the planet)", None), ("1,142", (1129.0, 1154.0))])
        self.assertTrue(O.right({"how": "text", "key": ["Mercury (the planet)"]}, "Answer: Mercury (the planet)"))            # any other key is read as before
        self.assertFalse(O.right({"how": "text", "key": ["Mercury (the planet)"]}, "Answer: Venus, which is 12 100 km across"))
        told = []
        with patch.object(O, "post", lambda url, body, wait, key=None: told.append(body) or {"result": {"data": {"to think over": 0}}}), patch.object(O.time, "sleep", lambda s: None):
            O.tell(row, {"right": False, "answer": "600 hp", "request": "r1"}, argparse.Namespace(url="", project="p", pause=120))
        self.assertEqual(told[0]["outcome"], {"correct": False, "answer": "550 hp"})         # and EIC is told the answer, and not the note

    def test_choices_and_numbers(self):
        self.assertTrue(O.right({"how": "choice", "key": ["G", ".491"]}, "It comes to 0.49.\nAnswer: G"))
        self.assertFalse(O.right({"how": "choice", "key": ["G", ".491"]}, "Answer: B"))
        self.assertTrue(O.right({"how": "number", "key": ["1200"]}, "Answer: 1,200 dollars"))
        self.assertFalse(O.right({"how": "number", "key": ["1200"]}, "Answer: 120"))

    def test_the_first_of_several_choices_can_be_right(self):
        """The examiner leaves out articles before it compares, and "(A)" is one. So nobody could ever have been right where the first choice was."""
        row = lambda key: {"how": "text", "key": [key], "question": "Which fruit costs most?\nOptions:\n(A) The oranges are the most expensive\n(B) The apples are the most expensive\n"}
        for said in ("(A)", "A", "a", "Option A", "(A) The oranges are the most expensive", "A. The oranges", "A - the oranges", "The oranges are the most expensive"):
            self.assertTrue(O.right(row("(A)"), f"Answer: {said}"), said)
            self.assertFalse(O.right(row("(B)"), f"Answer: {said}"), said)
        for said in ("(B)", "B", "A and B", "The apples are the most expensive", "A fruit"):
            self.assertFalse(O.right(row("(A)"), f"Answer: {said}"), said)
        self.assertTrue(O.right(row("(B)"), "Answer: (B)"))


if __name__ == "__main__":
    unittest.main()
