"""The examiner for the Artificial Analysis index. It grades EIC and the language model by itself alike, so a fault in it can make either look better than it is."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

spec = importlib.util.spec_from_file_location("index", Path(__file__).resolve().parents[1] / "evaluation" / "index.py")
I = importlib.util.module_from_spec(spec)
spec.loader.exec_module(I)

CARD = ('Before.\n\n```python\nOMNISCIENCE_ANSWER_PROMPT = """\nYou are answering questions about {domain}, and in particular {subtopic}.\nSay so if you do not know.\n"""\n```\n\nBetween.\n\n'
        '```python\nOMNISCIENCE_GRADER_TEMPLATE = """\nGrade it.\nQuestion: {question}\nGold target: {target}\nPredicted answer: {predicted_answer}\nJust return the letters "A", "B", "C", or "D".\n""".strip()\n```\n')
ROWS = "domain,subtopic,question_id,question,answer\n" + "".join(f'{field},{field} matters,{n},"What is {n}, exactly?",{n * 2}\n' for n, field in enumerate(["Law"] * 20 + ["Health"] * 10 + ["Finance"] * 10, 1))


class Index(unittest.TestCase):
    def setUp(self):
        self.held, self.post = I.held, I.post
        I.held = lambda file, cache=None: CARD if file.endswith(".md") else ROWS
        self.folder = Path(tempfile.mkdtemp())

    def tearDown(self):
        I.held, I.post = self.held, self.post

    def written(self, name, rows):
        (self.folder / name).write_text("".join(json.dumps(r) + "\n" for r in rows))
        return str(self.folder / name)

    def test_the_publishers_own_words_are_used(self):
        before, grader = I.worded(CARD)
        self.assertEqual(before, "You are answering questions about {domain}, and in particular {subtopic}.\nSay so if you do not know.")
        self.assertTrue(grader.startswith("Grade it.") and grader.endswith('or "D".'), grader)

    def test_a_part_of_the_questions_holds_every_field_in_its_share(self):
        part = I.draw(8, 3)
        self.assertEqual(Counter(r["set"] for r in part), {"Law": 4, "Health": 2, "Finance": 2})
        for r in part:
            self.assertEqual(r["question"], f"You are answering questions about {r['set']}, and in particular {r['set']} matters.\nSay so if you do not know.\n\n{r['asked']}")
            self.assertEqual(int(r["key"]), 2 * int(r["id"].split("-")[1]))
        self.assertEqual(part, I.draw(8, 3))
        self.assertNotEqual([r["id"] for r in part], [r["id"] for r in I.draw(8, 4)])
        self.assertEqual(len(I.draw(0, 3)), 40)
        self.assertNotEqual([r["set"] for r in I.draw(0, 3)], sorted(r["set"] for r in I.draw(0, 3)), "fields come mixed, so that a run that is broken off has seen all of them")

    def test_whoever_grades_cannot_know_whose_answer_it_is(self):
        asked = I.draw(8, 3)
        eic = [{"id": r["id"], "set": r["set"], "answer": f"EIC says {n}", "note": "Take it as my best guess." if n == 0 else None} for n, r in enumerate(asked)]
        alone = [{"id": r["id"], "set": r["set"], "answer": None if n == 1 else f"The model says {n}"} for n, r in enumerate(asked)]
        listed = self.written("sheet.jsonl", [])
        self.assertEqual(I.sheet(self.written("asked.jsonl", asked), [self.written("mended.jsonl", eic), self.written("alone.jsonl", alone)], listed, 5), 16)
        rows, names = [json.loads(line) for line in Path(listed).read_text().splitlines()], json.loads((self.folder / "sheet.names.json").read_text())
        self.assertEqual([set(r) for r in rows], [{"n", "question", "target", "answer"}] * 16)
        self.assertNotIn("omniscience-", Path(listed).read_text())
        self.assertEqual(Counter(who for who, _, _ in names.values()), {"mended": 8, "alone": 8})
        self.assertNotEqual([who for who, _, _ in names.values()], ["mended"] * 8 + ["alone"] * 8, "the two come mixed")
        by = {(names[str(r["n"])][0], names[str(r["n"])][1]): r for r in rows}
        self.assertEqual(by["mended", asked[0]["id"]]["answer"], "EIC says 0\nTake it as my best guess.", "what was added about how far to rely on it belongs to what the person reads")
        self.assertEqual(by["alone", asked[1]["id"]]["answer"], "", "no answer is an answer that was not given")
        self.assertEqual((by["alone", asked[2]["id"]]["question"], by["alone", asked[2]["id"]]["target"]), (asked[2]["asked"], asked[2]["key"]))

    def test_a_wrong_answer_costs_and_not_knowing_does_not(self):
        careful, rash = I.told({"correct": 3, "incorrect": 1, "partial": 1, "not attempted": 5}), I.told({"correct": 3, "incorrect": 5, "partial": 1, "not attempted": 1})
        self.assertEqual((careful["accuracy"], careful["hallucination rate"], careful["omniscience index"], careful["points of 15"]), (0.3, 0.1429, 20.0, 7.29))
        self.assertEqual((rash["accuracy"], rash["hallucination rate"], rash["omniscience index"], rash["points of 15"]), (0.3, 0.7143, -20.0, 4.43))
        self.assertEqual(I.told({"correct": 4})["points of 15"], 15.0)
        self.assertEqual(I.told({"not attempted": 4})["points of 15"], 5.0)
        self.assertEqual(I.told({"incorrect": 4})["points of 15"], 0.0)

    def test_the_grader_hears_the_publishers_instructions_and_is_asked_once_for_each_answer(self):
        heard, replies = [], iter(["B", 'The grade is "C".', "", "A"])

        def post(url, body, wait, key=None):
            heard.append((url, body, key))
            return {"choices": [{"message": {"content": next(replies)}}]}
        I.post = post
        listed, out = self.written("sheet.jsonl", [{"n": n, "question": f"What is {n}?", "target": str(n), "answer": f"It is {n}"} for n in range(3)]), self.folder / "grades.jsonl"
        args = type("Args", (), {"input": listed, "out": str(out), "judge": "http://grader/v1", "name": "a grader", "key": "k"})
        I.grade(args)
        self.assertEqual([json.loads(line) for line in out.read_text().splitlines()], [{"n": 0, "grade": "B"}, {"n": 1, "grade": "C"}, {"n": 2, "grade": ""}])
        self.assertEqual(heard[1][0], "http://grader/v1/chat/completions")
        self.assertEqual(heard[1][1]["messages"][0]["content"], 'Grade it.\nQuestion: What is 1?\nGold target: 1\nPredicted answer: It is 1\nJust return the letters "A", "B", "C", or "D".')
        I.grade(args)
        self.assertEqual(len(heard), 3, "what has a grade is not asked about again")

    def test_the_score_says_who_was_better_question_by_question(self):
        asked = I.draw(8, 3)
        listed = self.written("sheet.jsonl", [])
        I.sheet(self.written("asked.jsonl", asked), [self.written("eic.jsonl", [{"id": r["id"], "set": r["set"], "answer": "x"} for r in asked]), self.written("alone.jsonl", [{"id": r["id"], "set": r["set"], "answer": "y"} for r in asked])], listed, 5)
        names = json.loads((self.folder / "sheet.names.json").read_text())
        order = [r["id"] for r in asked]
        mine = dict(zip(order, "AAADDDDB"))             # EIC: three right, four times it says that it does not know, one wrong
        theirs = dict(zip(order, "AABBBBCB"))           # the model: two right, five wrong, one partly right
        grades = self.written("grades.jsonl", [{"n": int(n), "grade": (mine if who == "eic" else theirs)[question]} for n, (who, question, _) in names.items()])
        with contextlib.redirect_stdout(io.StringIO()):
            result = I.score(listed, grades, None)
        self.assertEqual(list(result["everyone"]), ["eic", "alone"] if names["0"][0] == "eic" else ["alone", "eic"])
        self.assertEqual((result["everyone"]["eic"]["omniscience index"], result["everyone"]["alone"]["omniscience index"]), (25.0, -37.5))
        first, other = list(result["everyone"])
        ahead = {"eic": 4, "alone": 0}              # EIC is better on the third question and wherever it said nothing and the model was wrong: 1 + 3. Nowhere is the model better
        self.assertEqual(result["against"][other], {"questions": 8, f"{first} better": ahead[first], f"{other} better": ahead[other], "p": result["against"][other]["p"]})
        self.assertEqual(sum(result["by field"]["eic"].values()) != 0, True)
        Path(grades).write_text(Path(grades).read_text().replace('"grade": "D"', '"grade": "E"', 1))
        with self.assertRaises(SystemExit):
            I.score(listed, grades, None)


if __name__ == "__main__":
    unittest.main()
