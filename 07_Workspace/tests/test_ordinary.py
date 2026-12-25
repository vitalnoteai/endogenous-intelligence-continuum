"""The examiner of the ordinary questions. It judges EIC and the language model by itself alike, so a fault in it can make either look better than it is."""
import importlib.util
import unittest
from pathlib import Path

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

    def test_choices_and_numbers(self):
        self.assertTrue(O.right({"how": "choice", "key": ["G", ".491"]}, "It comes to 0.49.\nAnswer: G"))
        self.assertFalse(O.right({"how": "choice", "key": ["G", ".491"]}, "Answer: B"))
        self.assertTrue(O.right({"how": "number", "key": ["1200"]}, "Answer: 1,200 dollars"))
        self.assertFalse(O.right({"how": "number", "key": ["1200"]}, "Answer: 120"))


if __name__ == "__main__":
    unittest.main()
