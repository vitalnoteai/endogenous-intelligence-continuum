"""Treating to a target: what the results are measured by, whether the instrument can be trusted, and what its reading does to the work.

The voice is a stand-in again. The instruments and the work are real programs that run in their sealed rooms.
"""
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.eic import courses as K, experience, program as P, projects as J, target as G  # noqa: E402
from bridge.eic.state import unfinished  # noqa: E402
from tests import test_eic_projects as works  # noqa: E402
from tests import test_eic_thinking as base  # noqa: E402

GOOD = '''Measured is how far the fitted forces lie from the measured ones.
```python
import json
import pandas as pd

def guess():
    seen = pd.read_csv("data/spring.csv")
    seen.assign(force=seen.force.mean())[["x", "force"]].to_csv("fit.csv", index=False)
    json.dump({"stiffness": 1.0}, open("answer.json", "w"))

def measure():
    seen, made = pd.read_csv("data/spring.csv"), pd.read_csv("fit.csv")
    return float(((seen.force - made.force) ** 2).mean() ** 0.5)
```'''
BLIND = '''Measured is how sure the work is of itself.
```python
def guess():
    open("fit.csv", "w").write("x,force\\n")

def measure():
    return 0.3
```'''
WRONG, HALF, RIGHT = works.program(k="1.0"), works.program(k="2.0"), works.program()


class Instrument(unittest.TestCase):
    """The reading itself, without anybody who writes."""

    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.room = Path(home.name) / "versions" / "1"
        (Path(home.name) / "data").mkdir()
        (Path(home.name) / "data" / "spring.csv").write_text(works.ROWS)
        self.room.mkdir(parents=True)
        (self.room / "data").symlink_to(Path(home.name) / "data", target_is_directory=True)

    def finished(self, said):
        source = J.T.code_in(said)
        self.assertTrue(P.run(source, folder=self.room, seconds=30)["ok"])
        return source

    def test_a_better_result_reads_lower(self):
        read = [G.reading(self.room, {"source": J.T.code_in(GOOD)}, self.finished(x))[0] for x in (WRONG, HALF, RIGHT)]
        self.assertGreater(read[0], read[1])
        self.assertAlmostEqual(read[2], 0)

    def test_an_instrument_has_to_notice_spoiled_results(self):
        source = self.finished(HALF)
        for said, blind in ((GOOD, False), (BLIND, True)):
            measure = {"source": J.T.code_in(said)}
            others = G.spoiled(self.room, measure, ["fit.csv", "answer.json", "picture.png"], source)
            self.assertEqual(set(others), {"fit.csv", "answer.json"})
            self.assertEqual(bool(G.blind(G.reading(self.room, measure, source)[0], others)), blind)
        self.assertEqual(G.sees(0.2, {"fit.csv": 1.4, "answer.json": 0.2, "other.csv": None}), ["fit.csv", "other.csv"])

    def test_what_is_tried_out_does_not_touch_the_work(self):
        source = self.finished(RIGHT)
        before = {p.name: p.read_bytes() for p in (self.room / "work").iterdir() if p.is_file()}
        G.spoiled(self.room, {"source": J.T.code_in(GOOD)}, ["fit.csv", "answer.json"], source)
        self.assertEqual({p.name: p.read_bytes() for p in (self.room / "work").iterdir() if p.is_file()}, before)
        self.assertFalse((self.room / "spoiled").exists())

    def test_a_function_that_was_asked_for_is_tried_out_and_spoiled_as_well(self):
        source, measure = self.finished(RIGHT), "import pandas as pd\n\ndef measure():\n    t = pd.read_csv('data/spring.csv')\n    return abs(float(fit(t)) * t.x - t.force).mean()"
        self.assertEqual(G.called(measure, source), ["fit"])
        self.assertAlmostEqual(G.reading(self.room, {"source": measure}, source)[0], 0)
        self.assertIn("fit()", G.sees(0.0, G.spoiled(self.room, {"source": measure}, [], source)))

    def bare(self):
        room = self.room.parent / f"bare{len(list(self.room.parent.iterdir()))}"
        (room / "work").mkdir(parents=True)
        (room / "data").symlink_to(self.room.parents[1] / "data", target_is_directory=True)
        return room

    def test_every_reading_is_a_share_of_what_a_plain_guess_gets(self):
        """The baseline is taken before anybody has worked, by an instrument that never saw a result."""
        source = J.T.code_in(GOOD)
        base, why = G.baseline(self.bare(), source)
        self.assertGreater(base, 0)
        self.assertIsNone(why)
        aim, plain = {"source": source, "base": base}, self.bare()
        self.assertTrue(P.run(f"{source}\nguess()", folder=plain, seconds=30)["ok"])
        self.assertAlmostEqual(G.reading(plain, aim)[0], 1)
        self.finished(HALF)
        self.assertLess(G.reading(self.room, aim)[0], 0.5)

    def test_an_instrument_that_stops_is_mended_before_the_work_begins(self):
        """The words of whoever builds it, with one fault after the other. Each one is found on the plain guess."""
        source = J.T.code_in(GOOD)
        heard, replies = [], [GOOD.replace("def guess", "def other"), GOOD.replace("seen.force - made.force", "seen.force - made.strength"), GOOD.replace("return float(((seen", "return 0 * float(((seen"), GOOD.replace("Measured is how far", "The cause was a zero. Now it says how far")]

        class Builder:
            def say(self, talk, *_, **__):
                heard.append(talk[-1]["content"])
                return replies.pop(0)
        out = G.proposed(Builder(), [{"role": "user", "content": "Propose a measure."}], self.bare, threading.Event())
        self.assertEqual((out["source"], out["base"] > 0), (source, True))
        self.assertEqual(out["what"], "Measured is how far the fitted forces lie from the measured ones.")       # and not what was wrong with the program
        for said, why in zip(heard[1:], ("there is no function guess()", "AttributeError", "it gave 0 for a plain guess")):
            self.assertIn(f"It was tried out on a plain guess, and it stopped: {why}", said)

    def test_a_measure_that_stays_useless_after_it_was_put_right_is_given_up_for_another_one(self):
        """In practice the model explained three times why its sum always came to nothing, and wrote the same sum again each time. That cost ten minutes."""
        heard, zero = [], GOOD.replace("return float(((seen", "return 0 * float(((seen").replace("Measured is how far", "Measured is a sum that always comes out, not how far")
        replies = [zero, zero, GOOD]

        class Builder:
            def say(self, talk, *_, **__):
                heard.append([m["content"] for m in talk])
                return replies.pop(0)
        out = G.proposed(Builder(), [{"role": "user", "content": "Propose a measure."}], self.bare, threading.Event())
        self.assertEqual((out["what"], len(heard[2])), ("Measured is how far the fitted forces lie from the measured ones.", 2))
        self.assertIn("still does not work: Measured is a sum that always comes out", heard[2][-1])
        replies.extend([zero] * 4)
        out = G.proposed(Builder(), [{"role": "user", "content": "Propose a measure."}], self.bare, threading.Event())
        self.assertEqual((out, len(heard)), ({"none": "The measure that was tried does not work: it gave 0 for a plain guess, as if nothing could be better."}, 6))

    def test_functions_that_were_asked_for_need_no_plain_guess(self):
        self.assertEqual(G.baseline(self.bare(), "def measure():\n    return f(2)", True), (None, None))
        self.assertEqual(G.baseline(self.bare(), "def measure():\n    return 1.0")[1], "there is no function guess()")

    def test_why_there_is_no_reading_is_said(self):
        self.finished(RIGHT)
        for body, why in (("1 / 0", "ZeroDivisionError"), ("float('nan')", "nan instead of a number"), ("-3.0", "cannot be below 0")):
            value, error = G.reading(self.room, {"source": f"def measure():\n    return {body}"})
            self.assertIsNone(value)
            self.assertIn(why, error)


    def test_two_versions_are_held_against_each_other_column_by_column(self):
        other = self.room.parent / "2"
        shutil.copytree(self.room, other, symlinks=True)
        first, self.room = self.room, other
        self.finished(HALF)
        self.room = first
        self.finished(RIGHT)
        said = G.agreement(first, other, ["fit.csv", "answer.json", "picture.png"])
        self.assertIsNone(said["fit.csv: x"])
        self.assertEqual(said["answer.json: stiffness"], "typically 0.5 apart, where the values are around 2.25")
        self.assertEqual(set(G.agreement(first, first, ["fit.csv", "answer.json"]).values()), {None})
        self.assertFalse((first / "beside").exists())


class Treating(base.Talk):
    """A whole piece of work whose results are measured."""

    def speak(self, **says):
        super().speak(**{**({} if hasattr(self, "voice") else {"plan": works.PLANNED, "write": works.writer(works.program()), "review": works.judged(), "report": "The spring has a stiffness of 2.5.", "measure": GOOD}), **says})

    def work(self, wait=110, **more):
        return self.mind.ask(works.BRIEF, wait=wait, files=(("spring.csv", works.ROWS.encode()),), **more)

    def stiffness(self, view):
        return json.loads(self.mind.thinking.piece(view["id"], "answer.json").read_text())["stiffness"]

    def told(self, part):
        return [t for p, t, _ in self.voice.heard if p == part]

    def test_the_target_is_settled_before_there_are_results_and_stands_in_the_state(self):
        view = self.work()
        ways = [s["how"] for s in view["steps"]]
        self.assertEqual([w for w in ways if w in ("target", "version")], ["target", "version", "version", "target"])       # settled, the plain guess, the work, and then tried out on spoiled copies of that work
        self.assertIn("a measure that was settled before there were any results: Measured is how far the fitted forces lie from the measured ones.", view["success"]["judged by"])
        self.assertIn("With results spoiled on purpose it reads", [s.get("result") for s in view["steps"] if s["how"] == "target"][-1])
        self.assertEqual([s["result"].split(". ")[0] for s in view["steps"] if s["how"] == "version"], ["The measure reads 1", "The measure reads 0"])

    def test_the_writer_hears_the_reading_and_goes_on_until_it_is_low(self):
        self.speak(write=works.writer(WRONG, HALF, RIGHT))
        view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 2.5))
        heard = "\n".join(self.told("write"))
        self.assertRegex(heard, r"1 is what a plain guess gets\. Now it reads 1\.\d+\.")
        self.assertRegex(heard, r"Now it reads 0\.4\d*, and 1\.\d+ before this change\.")
        after = [t.split("Somebody else measures the results")[-1] for t in self.told("write")[1:]]          # what is worse than a guess is called a mistake, and what is better is not
        self.assertEqual([J.WORSE in t for t in after[:2]], [True, False])
        self.assertRegex(after[1], r"So 4\d% of the error of a plain guess is still in them\.")

    def test_what_has_helped_in_one_piece_of_work_is_told_in_the_next(self):
        """Nobody says how it went. The measure does."""
        self.speak(write=works.writer(WRONG, "The stiffness was set to 1 by hand, and now it is fitted.\n" + RIGHT))
        self.work()
        lesson, = self.mind.state.find("insight")
        self.assertRegex(lesson["text"], r"It fell from 1\.\d to 0 with this change: The stiffness was set to 1 by hand, and now it is fitted\.")
        before = len(self.told("write"))
        self.speak(plan={**works.PLANNED, "deliver": works.PLANNED["deliver"][:1]})             # not the same files are wanted, so the program itself does not serve
        self.another(asks=works.BRIEF.split(", and `answer.json`")[0] + ".")
        self.assertIn(lesson["text"], self.told("write")[before])

    def another(self, k=3.75, asks=works.BRIEF):
        """The same work with another spring."""
        rows = "x,force\n" + "\n".join(f"{x},{k * x}" for x in range(2, 9)) + "\n"
        return self.mind.ask(f"{asks} This one is another spring.", wait=110, files=(("spring.csv", rows.encode()),))

    def test_a_program_that_did_the_same_work_before_is_tried_first(self):
        """The spring is another one, so its stiffness is as well. Nobody writes anything new, and nobody settles anew how the results are measured."""
        self.speak(write=works.writer(RIGHT))
        self.mind.report(self.work()["id"], True)
        heard = len(self.voice.heard)
        view = self.another()
        self.assertEqual({p for p, *_ in self.voice.heard[heard:]}, {"plan", "report"})
        self.assertAlmostEqual(self.stiffness(view), 3.75)
        self.assertRegex(view["basis"]["method"], r"^The program that did the same kind of work before was run on your files, as it stands\. .* They read 0, .* The person has said that its results were right in earlier work of the same kind\.$")
        self.assertIn("it did the same work before", view["basis"]["ground"])

    def test_a_program_that_somebody_called_wrong_is_not_used_again(self):
        self.speak(write=works.writer(RIGHT))
        rid = self.work()["id"]
        self.mind.report(rid, False, None, "The spring does not follow this law.")
        self.mind.follow(rid, 110)
        heard = len(self.voice.heard)
        self.another()
        self.assertIn("write", {p for p, *_ in self.voice.heard[heard:]})

    def test_a_program_that_stops_with_the_new_data_is_handed_to_whoever_writes_the_next(self):
        self.speak(write=works.writer(RIGHT.replace("def fit(t):\n", "def fit(t):\n    assert len(t) == 8, 'eight rows were expected'\n")))
        self.mind.report(self.work()["id"], True)
        before = len(self.told("write"))
        self.speak(write=works.writer(RIGHT))
        self.assertAlmostEqual(self.stiffness(self.another()), 3.75)
        heard = self.told("write")[before]
        self.assertRegex(heard, r"This program did the same work before with other data, and did it well there\. With these data it stopped: AssertionError: eight rows were expected")
        self.assertNotIn("Choose a simpler way", heard)

    def test_two_programs_that_have_nothing_in_common_are_both_shown_without_the_words_of_their_writers(self):
        """What a program says about itself is often not what it does."""
        one = '"""Fits the law."""\nimport json\n\ndef fit(t):\n    """Least squares over all points."""\n    return 1.0      # fitted to the data\n\nprint(fit(None))'
        two = "from numpy import polyfit\nrows = [line.split(',') for line in open('data/spring.csv')][1:]\nx, y = zip(*[(float(a), float(b)) for a, b in rows])\nprint(polyfit(x, y, 1)[0])"
        self.speak(apart=["I am not sure.", "WHY: It returns a fixed number.\nLESSON: Look at the data."])
        for expected in (None, {"why": "It returns a fixed number.", "lesson": "Look at the data."}):
            try:
                out = experience.told_apart(self.voice, {"text": "Find the stiffness."}, {"better": [0.01, two], "worse": [1.2, one]}, threading.Event())
            except ValueError:
                out = None
            self.assertEqual(out, expected)
        heard = self.told("apart")[0]
        self.assertIn("The <better> one reads 0.01, and the <worse> one 1.2.", heard)
        self.assertIn("<worse>\nimport json\n\ndef fit(t):\n    return 1.0\nprint(fit(None))\n</worse>", heard)

    def test_what_made_the_difference_is_worked_out_from_the_two_programs(self):
        """Whoever writes a program tells what it is meant to do, and that mostly fits the one that failed as well. So the two are laid side by side once nobody waits, and the lesson says what decided it."""
        self.speak(write=works.writer(WRONG, "I have looked at everything again.\n" + RIGHT), apart="WHY: The worse one sets the stiffness by hand and never looks at the data.\n\n**Lessons:** Fit every constant to the data,\nand never set one by hand.")
        self.work()
        self.assertEqual(self.told("apart"), [])                # whoever waits comes first
        self.assertIn(self.project, unfinished())               # and should EIC be switched off now, it is not forgotten
        self.mind.idle = 60.0
        self.mind.awaken()
        self.settle(lambda: "What decided" in self.mind.state.find("insight")[0]["text"], 20)
        lesson, = self.mind.state.find("insight")
        head, decided = lesson["text"].split("\n")              # and it takes the place of "I have looked at everything again."
        self.assertRegex(decided, r"^What decided whether it read 0 or 1\.\d: Fit every constant to the data, and never set one by hand\.$")
        self.assertEqual((lesson["body"]["why"], lesson["body"]["apart"]), ("The worse one sets the stiffness by hand and never looks at the data.", []))
        self.assertNotIn(self.project, unfinished())
        heard, = self.told("apart")
        self.assertRegex(heard, r"(?s)<changed>\s+def fit\(t\):\n-    return 1\.0\n\+    return \(t\.force \* t\.x\)\.sum\(\) / \(t\.x \*\* 2\)\.sum\(\)\n")       # one was made from the other, so a program picks out what is new
        self.assertRegex(heard, r"Before, it read 1\.\d+, and now it reads 0\.")
        before = len(self.told("write"))
        self.mind.idle = 0.0
        self.speak(plan={**works.PLANNED, "deliver": works.PLANNED["deliver"][:1]})             # not the same files are wanted, so the program itself does not serve
        self.another(asks=works.BRIEF.split(", and `answer.json`")[0] + ".")
        self.assertIn(decided, self.told("write")[before])

    WARD = "The data directory holds measurements of 24 springs. Find for each of them how stiff it is and where it rests.\n\nHand over `found.csv` with the columns `spring`, `k`, `rest`, one row per spring."
    SPRINGS = "spring,x,force\n" + "\n".join(f"s{i},{x},{round((2 + i % 7 / 7) * (x - (i > 11)), 6)}" for i in range(24) for x in range(2, 8)) + "\n"
    ONE = """```python
import pandas as pd

def main():
    t = pd.read_csv("data/springs.csv")
    t["x"] = t.x - REST
    k = (t.force * t.x).groupby(t.spring, sort=False).sum() / (t.x ** 2).groupby(t.spring, sort=False).sum()
    pd.DataFrame({"spring": k.index, "k": k.values, "rest": REST}).to_csv("found.csv", index=False)

if __name__ == "__main__":
    main()
```"""
    EACH = """Measured is how far the forces lie from those that the results imply, for every spring.
```python
import pandas as pd

def guess():
    pd.DataFrame({"spring": pd.read_csv("data/springs.csv").spring.unique(), "k": 1.0, "rest": 0.0}).to_csv("found.csv", index=False)

def measure():
    t = pd.read_csv("data/springs.csv").merge(pd.read_csv("found.csv"), on="spring")
    return list(((t.force - t.k * (t.x - t.rest)) ** 2).groupby(t.spring, sort=False).mean() ** 0.5)
```"""

    def test_every_case_keeps_the_best_result_it_has_had(self):
        """One way gets the first half of the springs right and another one the other half. Together they get all of them right, and nobody has to write that."""
        first, then = (self.ONE.replace("REST", rest) for rest in ("0.0", "1.0"))
        self.speak(plan={**works.PLANNED, "deliver": [{"file": "found.csv", "holds": "stiffness and rest of every spring", "names": ["spring", "k", "rest"], "rows": ""}]}, measure=self.EACH, how="Every spring is held to rest at the same place.",
                   write=lambda told, stop=None: "FINISHED" if "\nIt printed:\n" in told else then if "Somebody has already done this work" in told else first)
        view = self.mind.ask(self.WARD, wait=110, files=(("springs.csv", self.SPRINGS.encode()),))
        self.assertEqual(view["status"], "delivered")
        found = [x.split(",") for x in self.mind.thinking.piece(view["id"], "found.csv").read_text().split()[1:]]
        self.assertEqual([(s, round(float(k), 5), float(rest)) for s, k, rest in found], [(f"s{i}", round(2 + i % 7 / 7, 5), float(i > 11)) for i in range(24)])
        made = [f["body"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"]
        self.assertEqual([(bool(b.get("plain")), len(b.get("of") or ()), len(b["each"]) if b.get("each") else 0) for b in made], [(True, 0, 0), (False, 0, 24), (False, 0, 24), (False, 2, 24)])
        self.assertLess(made[3]["reading"], 1e-6)
        told = next(t for t in self.told("write") if "Somebody has already done this work" in t)
        for part in ("in this way: Every spring is held to rest at the same place.", "12 have responded", "12 have not: ", "This goes with not having responded, worked out from the data of all cases:\n- the mean of force in springs.csv", "Every case keeps the better of its results, so yours count where those have not responded."):
            self.assertIn(part, told)
        self.assertIn("2 ways of doing it, and every case keeps the result that fits its data best.", self.mind.state.find("insight")[0]["text"])
        self.assertIn("way_2", self.mind.thinking.piece(view["id"], "analysis.py").read_text())

    def test_a_good_average_does_not_hide_the_cases_that_have_not_responded(self):
        """Two springs of 24 rest somewhere else. The average reads as good as can be wished for, and the two of them are still wrong."""
        few = "spring,x,force\n" + "\n".join(f"s{i},{x},{round((2 + i % 7 / 7) * (x - 0.3 * (i > 21)), 6)}" for i in range(24) for x in range(2, 8)) + "\n"
        first, then = (self.ONE.replace("REST", rest) for rest in ("0.0", "0.3"))
        self.speak(plan={**works.PLANNED, "deliver": [{"file": "found.csv", "holds": "stiffness and rest of every spring", "names": ["spring", "k", "rest"], "rows": ""}]}, measure=self.EACH, how="Every spring is held to rest at the same place.",
                   write=works.writer(first, titrate=f"Some rest somewhere else.\n{then}", went="FINISHED"))
        view = self.mind.ask(self.WARD, wait=110, files=(("springs.csv", few.encode()),))
        made = [f["body"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version" and not f["body"].get("plain")]
        self.assertTrue(1e-6 < made[0]["reading"] <= J.GOOD, made[0]["reading"])
        self.assertIn("the average hides those cases that have not responded", next(t for t in self.told("write") if "There is time left, and the measure" in t))
        found = [x.split(",") for x in self.mind.thinking.piece(view["id"], "found.csv").read_text().split()[1:]]
        self.assertEqual([float(rest) for *_, rest in found], [0.3 * (i > 21) for i in range(24)])

    def test_a_change_that_helps_some_cases_and_harms_others_is_not_lost(self):
        """Taken back as a whole, it would have cost the twelve springs that it had got right."""
        first, then = (self.ONE.replace("REST", rest) for rest in ("0.0", "1.0"))
        self.speak(plan={**works.PLANNED, "deliver": [{"file": "found.csv", "holds": "stiffness and rest of every spring", "names": ["spring", "k", "rest"], "rows": ""}]}, measure=self.EACH, how="Every spring is held to rest at the same place.",
                   write=works.writer(first, f"They all rest at one.\n{then}"))
        view = self.mind.ask(self.WARD, wait=110, files=(("springs.csv", self.SPRINGS.encode()),))
        found = [x.split(",") for x in self.mind.thinking.piece(view["id"], "found.csv").read_text().split()[1:]]
        self.assertEqual([float(rest) for *_, rest in found], [float(i > 11) for i in range(24)])
        made = [f for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"]
        self.assertEqual([(f["status"], len(f["body"].get("of") or ())) for f in made], [("found", 0), ("found", 0), ("worse", 0), ("found", 2)])
        heard = self.told("write")[-1]
        for part in ("so the program from before is put back. It has helped 12 cases: 12, 13, 14, 15, 16, 17, 18, 19 and others. It has harmed 12: 0, 1, 2,", "Every case keeps the better of its two results, and so nothing is lost: together they read"):
            self.assertIn(part, heard)
        self.assertEqual({k: x[:2] for k, x in self.mind.state.memo("what helps").items()}, {K.CHANGE: [1, K.MOST]})          # and what such a change has brought is known the next time

    def test_a_line_that_cannot_be_read_is_mended_without_writing_the_program_again(self):
        line = 'print("stiffness", k)'
        self.speak(write=works.writer(RIGHT.replace(line, line[:-1])), stitch=f"```python\n{line}\n```")
        view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 2.5))
        self.assertEqual(len(self.told("stitch")), 1)
        self.assertFalse(any("It stopped" in t for t in self.told("write")))

    def test_a_program_that_nobody_can_read_is_replaced_and_not_kept(self):
        """It once stayed where it was, with every correction behind it, so that none of them could ever run."""
        line = 'print("stiffness", k)'
        self.speak(write=works.writer(RIGHT.replace(line, line[:-1]), unreadable=RIGHT), stitch="```python\nprint(\n```")
        view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 2.5))
        self.assertEqual(sum("Python cannot read that program: SyntaxError: '(' was never closed" in t[-400:] for t in self.told("write")), 1)

    def test_a_perfect_reading_needs_no_second_opinion(self):
        view = self.work()
        self.assertEqual([(f["what"], bool(f["body"].get("plain"))) for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"], [("the plainest way that came to mind", True), (None, False)])

    def test_the_plain_guess_is_handed_over_if_nothing_reads_better(self):
        """The usual treatment is what a new one has to be better than. Here the plain guess is nearly right, and two programs are far off."""
        near = GOOD.replace("force=seen.force.mean()", "force=2.0 * seen.x").replace('{"stiffness": 1.0}', '{"stiffness": 2.0}')
        self.speak(measure=near, write=works.writer(WRONG))
        view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 2.0))
        self.assertEqual(view["basis"]["doubts"][0], "Nothing that I tried was better than the plainest way that came to mind, so the files come from that one.")
        self.assertLess(view["confidence"], 0.2)
        heard = self.told("write")
        self.assertTrue(any("force=2.0 * seen.x" in t and "Do better than that." in t for t in heard))          # whoever works to an order is shown it, and whoever works without direction is left alone
        self.assertNotIn("Do better than that.", heard[0])
        self.assertIn("guess()", self.mind.thinking.piece(view["id"], "analysis.py").read_text())

    def test_work_with_given_formulas_is_taken_apart_if_the_first_program_does_not_get_it_right(self):
        """What the writer does without any direction is measured first. Taking the work apart costs much more, and is there for what that leaves open."""
        with patch.object(J, "STATED", 1):
            self.speak(**{**works.parted(works.program()), "write": works.writer(HALF)})
            view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 2.5))
        ways = [s["how"] for s in view["steps"]]
        self.assertGreater(ways.index("part"), ways.index("version", ways.index("version") + 1))         # after the plain guess and the first program
        self.assertEqual(self.mind.state.memo("beginnings with formulas"), {J.FREE: [0, 1], J.PARTS: [1, 1]})

    def test_the_guess_is_all_there_is_if_nothing_runs(self):
        self.speak(**{**works.parted(works.program()), "outline": {"method": "", "parts": []}, "write": "```python\n1 / 0\n```", "review": works.judged("It does nothing.", sound=False)})
        view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 1.0))
        self.assertIn("Nothing that I tried was better than the plainest way that came to mind", view["basis"]["doubts"][0])

    def test_another_measure_measures_everything_again(self):
        """The first one does not see spoiled results. The second one has another plain guess, so its scale is another one."""
        other = GOOD.replace("seen.force.mean()", "0.0")
        self.speak(measure=lambda told, stop=None: other if "it should have given clearly more" in told else BLIND.replace('open("fit.csv", "w").write("x,force\\n")', "import pandas as pd\n    t = pd.read_csv('data/spring.csv')\n    t.assign(force=t.force.mean())[['x', 'force']].to_csv('fit.csv', index=False)\n    open('answer.json', 'w').write('{\"stiffness\": 1.0}')"), write=works.writer(HALF))
        view = self.work()
        read = [f["body"]["reading"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"]
        self.assertAlmostEqual(read[0], (5.25 / 25.5) ** 0.5, 3)             # how much the forces 2.5, 5 ... 20 vary, as a share of how far they lie from 0
        self.assertAlmostEqual(read[1], 0.2, 3)

    def test_a_better_program_takes_its_place_and_an_unfinished_one_does_as_well(self):
        """A guess of nothing but averages is complete, and real work with a gap in it is still worth more."""
        some = [{"id": i, "seq": i, "status": "found", "body": {"ok": True, "lacking": lacking, "reading": reading, "plain": i == 0}} for i, (lacking, reading) in enumerate((([], 1.0), (["fit.csv is missing"], None), ([], 0.7), ([], 1.2)))]
        best = lambda *n: J.Projects.best([some[i] for i in n])["id"]
        self.assertEqual([best(0), best(0, 1), best(0, 2), best(0, 3), best(0, 1, 3), best(0, 2, 3)], [0, 1, 2, 0, 0, 2])

    def test_what_makes_the_reading_worse_is_taken_back(self):
        self.speak(write=works.writer(RIGHT, WRONG))
        view = self.work()
        self.assertEqual(self.stiffness(view), 2.5)
        self.assertTrue(any("so that version is put back" in t for t in self.told("write")))

    def test_a_change_that_reaches_nothing_is_called_that_and_the_blocked_way_is_shown(self):
        """A drug that does nothing at all has not reached the patient. In one real run three programs in a row threw away every result they had found, and nobody was told."""
        blocked = lambda steps: works.program(k="2.0", extra=f"for step in range({steps}):\n        found = step % 3\n        if found < 10:\n            continue\n        k = 2.5\n        print(step)")
        self.speak(write=works.writer(blocked(30), blocked(60), RIGHT))
        view = self.work()
        self.assertEqual(self.stiffness(view), 2.5)
        first, second = [t for t in self.told("write") if "Somebody else measures the results" in t][:2]
        self.assertRegex(first, r"Line \d+, `if found < 10:`, was true every time \(30 times; found was between 0 and 2\)\. So lines \d+ to \d+ never ran: `k = 2\.5` and what follows\.")
        self.assertIn("nothing of what you changed reaches the results", second.split("Somebody else measures the results")[-1])

    def test_who_wants_to_stop_early_is_asked_for_one_more_change(self):
        self.speak(write=works.writer(works.program(k="2.0", extra="spare = 3"), titrate=RIGHT))
        view = self.work()
        self.assertEqual(self.stiffness(view), 2.5)
        asked = next(t for t in self.told("write") if "There is time left, and the measure still reads 0.4" in t)
        self.assertIn("never used: spare", asked.split("There is time left")[1])         # in the same breath, and not in a round of its own before it
        self.assertFalse(any("Look at this once more" in t for t in self.told("write")))

    def test_as_long_as_changes_help_nobody_is_let_off(self):
        """Whoever writes it says after every change that it is finished. Two changes help, the third brings nothing, and that is the end of it."""
        better = [works.program(k="2.2"), works.program(k="2.4"), works.program(k="2.4", extra="k = float(k)")]
        self.speak(write=works.writer(HALF, titrate=lambda told, stop=None: better[min(told.count("There is time left, and the measure") - 1, 2)], went="FINISHED"))
        view = self.work()
        self.assertEqual(self.stiffness(view), 2.4)
        self.assertEqual(max(t.count("There is time left, and the measure") for t in self.told("write")), 3)

    def test_a_blind_instrument_is_sent_back_and_then_laid_aside(self):
        self.speak(measure=BLIND)
        view = self.work()
        self.assertEqual(view["status"], "delivered")
        asked = [t for t in self.told("measure") if "it should have given clearly more" in t]
        self.assertEqual(len(asked), G.MEND)
        self.assertIn("The measure that was tried could not be trusted: it does not notice when the results are spoiled.", [s.get("result") for s in view["steps"] if s["how"] == "target"][-1])

    def test_an_instrument_that_was_laid_aside_is_not_used_again(self):
        """Neither for the second version nor for choosing between the two."""
        self.speak(measure=BLIND, write=works.writer(HALF, RIGHT))
        view = self.work()
        after = [t for t in self.told("write") if "Do it by another method" in t]
        self.assertTrue(after)
        self.assertFalse([t for t in after if "Now it reads" in t])
        self.assertEqual([f["body"].get("reading") for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"], [None, None, None])

    def test_what_cannot_be_tried_out_is_not_trusted(self):
        self.assertIn("no file of results", G.blind(0.3, {}))

    def test_a_second_way_is_tried_and_the_better_reading_wins(self):
        self.speak(how=lambda told: "Fitted by least squares." if "t.force * t.x" in told else "Set by hand.", write=lambda told, stop=None: (RIGHT if "Do it by another method" in told else HALF) if not any(x in told for x in works.TURNS.values()) else "FINISHED")
        view = self.work()
        self.assertEqual(self.stiffness(view), 2.5)
        other = next(t for t in self.told("write") if "Do it by another method" in t)
        self.assertRegex(other, r"Its results read 0\.4\d*, where 0 would be perfect")
        self.assertRegex(self.mind.state.find("insight")[0]["text"], r"This way got to 0: Fitted by least squares\.\nThis one only got to 0\.4\d*: Set by hand\.")
        self.assertNotIn("agreement", [s["how"] for s in view["steps"]])          # what has failed is no second opinion
        self.assertIn("it measures well", view["basis"]["ground"])
        for part in ("Measured is how far the fitted forces lie from the measured ones. The reading is a share and has no unit: 0 would be perfect, and 1 is what a plain guess gets. These results read 0.", "<program>\nimport json\nimport pandas as pd\n"):
            self.assertIn(part, self.told("report")[-1])
        self.assertGreater(view["confidence"], 0.7)

    def test_where_two_methods_differ_the_reader_and_the_person_hear_it(self):
        self.speak(measure="NONE\nNothing.", write=lambda told, stop=None: (HALF if "Do it by another method" in told else RIGHT) if not any(x in told for x in works.TURNS.values()) else "FINISHED")
        view = self.work()
        self.assertIn("agreement", [s["how"] for s in view["steps"]])
        self.assertIn("answer.json: stiffness (typically 0.5 apart, where the values are around 2.25)", self.told("review")[0])
        self.assertIn("I did the work a second time by another method. They say the same about: fit.csv: x.", view["basis"]["method"])
        self.assertTrue(any(d.startswith("Another method gave something else for") for d in view["basis"]["doubts"]))

    def test_two_methods_that_agree_make_eic_surer(self):
        """A version alone, two that differ, and two that agree."""
        sure = []
        for first, second in ((RIGHT, HALF), (RIGHT, RIGHT)):
            self.speak(measure="NONE\nNothing.", write=lambda told, stop=None: (second if "Do it by another method" in told else first) if not any(x in told for x in works.TURNS.values()) else "FINISHED")
            view = self.mind.ask(f"{works.BRIEF} This is attempt {len(sure)}.", wait=110, files=(("spring.csv", works.ROWS.encode()),))
            sure.append(view["confidence"])
        self.assertLess(sure[0], sure[1])
        self.assertIn("another method agrees", view["basis"]["ground"])

    def test_without_a_measure_the_work_is_judged_as_before(self):
        self.speak(measure="NONE\nThese data hold nothing to measure by.")
        view = self.work()
        self.assertEqual((view["status"], self.stiffness(view)), ("delivered", 2.5))
        self.assertEqual([s.get("result") for s in view["steps"] if s["how"] == "target"], ["These data hold nothing to measure by."])


if __name__ == "__main__":
    unittest.main()
