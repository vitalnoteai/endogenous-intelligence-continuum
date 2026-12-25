"""Whole pieces of work, seen from the person's side: a goal and files come in, files and an account of them come back.

The controller, the state, the sealed room and the door are the real ones. Only the language model is a stand-in whose replies
are written down in each test.
"""
import ast
import base64
import csv
import json
import re
import sys
import time
import unittest
import unittest.mock
from pathlib import Path
from threading import Event

from bridge.eic import pathway, program as P, projects as J, thoughts as T
from tests import test_eic_thinking as base

base.PARTS.update({"sources": T.READ_FOR_WORK, "plan": J.PLAN, "outline": J.OUTLINE, "places": J.PLACES, "holes": J.HOLES, "formulas": J.READ[:52], "names": J.NAMES[:44], "call": "with one of these variables for every argument", "lean": "which: its letter", "which": "which: its number", "have": J.HAVE[:60], "need": "In which unit does the formula need", "full": J.FULL[:60], "range": J.RANGE, "part": J.PART[:31], "split": J.DIVIDE[:25], "decide": J.DECIDE[:34], "review": J.REVIEW, "report": J.REPORT, "write": J.WRITE, "measure": J.G.MEASURE, "how": J.HOW[:60], "free": "It is run once, alone, for at most"})
base.SAME["free"] = "write"         # whoever writes the program, whether somebody directs them or not
BRIEF = "The data directory holds measurements of a spring. Find the stiffness that explains them. The law is `force=stiffness*x`.\n\nHand over `fit.csv` with the columns `x`, `force`, one row per measurement, and `answer.json` with the key `stiffness`."
ROWS = "x,force\n" + "\n".join(f"{x},{2.5 * x}" for x in range(1, 9)) + "\n"
PLANNED = {"asks": "Find the stiffness of a spring", "purpose": "to describe the spring", "work": "fit a law", "deliver": [{"file": "fit.csv", "holds": "the fitted forces", "names": ["x", "force"], "rows": "data/spring.csv"}, {"file": "answer.json", "holds": "the stiffness", "names": ["stiffness"], "rows": ""}],
           "rules": ["one row per measurement"], "unknown": ["how stiff the spring is"], "look": [], "harm": False}
def program(k="(t.force * t.x).sum() / (t.x ** 2).sum()", rows="", extra=""):
    return f'''```python
import json
import pandas as pd

def fit(t):
    return {k}

def main():
    t = pd.read_csv("data/spring.csv"){rows}
    k = float(fit(t))
    {extra or "pass"}
    pd.DataFrame({{"x": t.x, "force": k * t.x}}).to_csv("fit.csv", index=False)
    json.dump({{"stiffness": k}}, open("answer.json", "w"))
    print("stiffness", k)

if __name__ == "__main__":
    main()
```'''


TURNS = {"unreadable": "\nPython cannot read that program: ", "went": "\nIt printed:\n", "broken": "\nIt stopped: ", "undone": "\nNot yet. ", "once": "Look at this once more", "nothing": "There was no piece of the program", "better": "The program ran through. Somebody", "titrate": "\nThere is time left, and"}


def writer(*first, **says):
    """A stand-in that writes pieces of a program one after the other, sees what comes of each, and says when it has finished. says: what it replies to a certain turn instead."""
    def reply(told, stop=None):
        turn = max(TURNS, key=lambda k: told.rfind(TURNS[k])) if any(x in told for x in TURNS.values()) else "first"
        done = told.count(TURNS["went"])
        given = says.get(turn, "FINISHED" if turn != "first" else first[0])
        if turn == "went" and "went" not in says and done < len(first):
            given = first[done]
        return given(told, stop) if callable(given) else given
    reply.first = first[0]
    return reply


def parts_of(text):
    """{name: function with the imports it needs}"""
    tree = ast.parse(T.code_in(text)).body
    return {n.name: "\n".join(ast.unparse(m) for m in tree if isinstance(m, ast.Import)) + "\n\n" + ast.unparse(n) for n in tree if isinstance(n, ast.FunctionDef)}


TRIAL = '```python\nimport pandas as pd\nprint("stiffness", fit(pd.read_csv("data/spring.csv")))\n```'


def parted(source, second=None, rules=((3,), (4,)), trial=TRIAL, stiffness=("stiffness of the spring", "word", "none")):
    """What it takes to have this program written function by function. second: what the second person writes, if that is something else. rules: the statements that each function has to follow. stiffness: what this name in the law stands for, where its value comes from, and what else has it."""
    calls = {n.name: ast.unparse(n.args) for n in ast.parse(T.code_in(source)).body if isinstance(n, ast.FunctionDef)}

    def part(told, stop=None):
        name = told.split("write the function `")[-1].split("`")[0]
        last = max(("write the function `", "\nIt gives:\n", "\nNow try it out.", "\nThat is not right yet", "\nIt stopped:"), key=told.rfind)
        if last in ("\nIt gives:\n", "\nNow try it out."):
            return "FINE" if "gives" in last else trial
        return f"No units here.\n```python\n{parts_of(second if second and 'Others call it already' in told else source)[name]}\n```"
    return {"outline": {"method": "A line through the origin.", "parts": [{"call": f"{name}({args})", "takes": "", "gives": "the result", "does": "its part", "rules": list(rules[min(i, len(rules) - 1)])} for i, (name, args) in enumerate(calls.items())]}, "call": {"call": "nothing"}, "holes": {"parts": []}, "lean": {"which": "A", "odds": {"which": 0.1}}, "formulas": {"1": "The force of the spring."}, "names": {"stiffness": dict(zip(("what", "comes", "same"), stiffness))}, "part": part,
            "full": lambda told: {n: {"what": f"the {n} of the spring", "unit": "N/m"} for n in re.findall(r"(?m)^- (\w+)$", told.split("would have to be measured:")[-1])}, "range": lambda told: {i: [0, 1000] for i in re.findall(r"(?m)^(\d+)\. ", told)}}


def turns(voice):
    """What whoever writes the program was told, turn by turn."""
    return [t for part, t, _ in voice.heard if part == "write"]


def judged(*faults, better="none", verdict="The line explains every measurement.", sound=True, helped=None):
    """What a reader says about the work."""
    return "FAULTS:\n" + "\n".join(f"- {f}" for f in faults or ("none",)) + f"\nBETTER: {better}\nVERDICT: {verdict}\nSOUND: {'yes' if sound else 'no'}" + ("" if helped is None else f"\nHELPED: {'yes' if helped else 'no'}")


class Works(base.Talk):
    """The person hands over a goal and files. Here one formula in a request is enough to take the work apart."""
    stated, begins, ways = 1, (J.PARTS, J.ORDERED, J.FREE), 1

    def setUp(self):
        held = unittest.mock.patch.multiple(J, STATED=self.stated, BEGINNINGS=self.begins, WAYS=self.ways)
        held.start()
        self.addCleanup(held.stop)
        super().setUp()

    def speak(self, **says):
        if first := getattr(says.get("write"), "first", None) or not hasattr(self, "voice") and program():
            says = {**parted(first), **says}
        super().speak(**{**({} if hasattr(self, "voice") else {"plan": PLANNED, "write": writer(program()), "review": judged(), "report": "The spring has a stiffness of 2.5.", "measure": "NONE\nThese data hold nothing to measure by."}), **says})

    def work(self, text=BRIEF, wait=60, files=(("spring.csv", ROWS.encode()),), **more):
        return self.mind.ask(text, wait=wait, files=files, **more)

    def made(self, view, name):
        return self.mind.thinking.piece(view["id"], name)

    def begun(self, **settings):
        """The work, begun in the ways that are in force and not in the one that a test is about."""
        held = unittest.mock.patch.multiple(J, **{"BEGINNINGS": (J.FREE, J.PARTS, J.ORDERED), "STATED": 3, "WAYS": 2, **settings})
        held.start()
        self.addCleanup(held.stop)

    def test_the_first_program_is_written_without_any_direction(self):
        """What the language model does by itself is what EIC has to be better than, so it comes first and in full: the request, the files, and nothing on how to work."""
        self.begun(WAYS=1)
        self.speak(how="A line through the origin, fitted by least squares.")
        view = self.work()
        self.assertEqual(view["status"], "delivered")
        first = turns(self.voice)[0]
        self.assertRegex(first, r"Reply with the complete analysis\.py in one ```python block, and after it one sentence that says how it comes to its results\. It is run once, alone, for at most \d+ seconds\.$")
        self.assertIn("Find the stiffness that explains them.", first)
        self.assertFalse([x for x in (T.SELF, "Your part", "one row per measurement\n", "at most 150 lines") if x in first])
        made, = [f["body"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"]
        self.assertEqual((made["began"], made["method"]), (J.FREE, "A line through the origin, fitted by least squares."))

    def test_whoever_gets_lost_in_thoughts_inside_the_program_goes_on_from_what_is_good(self):
        """One attempt filled 280 lines with thoughts for 24 minutes and never got to the end of its first function. Another one was asked to write it all anew, and copied its own thoughts."""
        head, rest = program().split("def main():\n")
        lost, good = f"{head}def check(k):\n    # nothing yet\n\n\n# first the reading\ndef main():\n" + "    # Actually, let us think about this once more.\n" * 60 + "    x =", []

        def write(told, stop=None):
            if any(x in told for x in TURNS.values()):
                return "FINISHED"
            if not (begin := self.voice.begun["write"]):
                return lost
            good.append(begin)
            return f"{begin}{rest}\nThe stiffness is fitted by least squares."
        self.speak(write=write)
        self.begun(WAYS=1)
        view = self.work()
        made = [f["body"] for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"]
        self.assertEqual((view["status"], made[0]["method"], made[0]["attempts"], self.voice.count("how")), ("delivered", "The stiffness is fitted by least squares.", 1, 0))         # what the program says of itself is not asked for again
        self.assertEqual(good, [f"{head}def check(k):\n    pass\n\n\ndef main():\n"])
        self.assertFalse(J.strays(program()))
        self.assertFalse(J.strays("I think aloud.\n" + "# not in a program\n" * 60))

    def test_whoever_gets_lost_twice_is_not_asked_a_third_time(self):
        """The work is taken apart then, although the request states too few formulas to hold the parts against."""
        lost = lambda told, stop=None: "FINISHED" if any(x in told for x in TURNS.values()) else (self.voice.begun["write"] or "```python\nimport json\n") + "    # Actually, let us think about this once more.\n" * 60
        self.speak(**{**parted(program()), "write": lost})
        self.begun(WAYS=1)
        view = self.work()
        made = [(f["status"], f["body"].get("began"), f["body"].get("error")) for f in self.mind.thinking.trail(view["id"]) if f["way"] == "version"]
        self.assertEqual((view["status"], [m[:2] for m in made], made[0][2]), ("delivered", [("failed", J.FREE), ("found", J.PARTS)], J.ASTRAY))
        self.assertEqual(sum("It is run once, alone" in t for t in turns(self.voice)), 2)

    def test_the_way_that_measured_best_comes_first_the_next_time(self):
        """Nobody writes into the code which way of working is the best one. It is counted, and the others keep their chance."""
        guess = "def guess():\n    import json, pandas as pd\n    t = pd.read_csv('data/spring.csv')\n    t.assign(force=t.force.mean())[['x', 'force']].to_csv('fit.csv', index=False)\n    json.dump({'stiffness': 1.0}, open('answer.json', 'w'))"
        measure = "def measure():\n    import pandas as pd\n    return float((pd.read_csv('fit.csv').force - pd.read_csv('data/spring.csv').force).abs().mean())"
        self.begun(GOOD=0.3)
        self.speak(measure=f"How far the fitted forces lie from the measured ones.\n```python\n{guess}\n\n{measure}\n```", how="Set by hand.",
                   write=lambda told, stop=None: "FINISHED" if any(x in told for x in TURNS.values()) else program(k="2.0") if "It is run once, alone" in told else program(k="2.4"))
        firsts = lambda: ["alone" if "It is run once, alone" in t else "ordered" for t in turns(self.voice) if not any(x in t for x in TURNS.values())]
        view = self.work(wait=110)
        self.assertEqual((view["status"], firsts()[0], firsts()[-1]), ("delivered", "alone", "ordered"))
        before = len(firsts())
        self.assertEqual(self.mind.state.memo("beginnings without formulas"), {J.FREE: [0, 1], J.ORDERED: [1, 1]})
        self.assertEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.4)
        self.speak(plan={**PLANNED, "deliver": PLANNED["deliver"][:1]})             # the same kind of work for another result, so that the earlier program cannot simply be run again
        self.work("This is another spring. " + BRIEF.split(", and `answer.json`")[0] + ".", wait=110)
        self.assertEqual(firsts()[before:], ["ordered"])                          # and as that was good enough, nothing else had to be tried
        self.assertEqual(self.mind.state.memo("beginnings without formulas"), {J.FREE: [0, 1], J.ORDERED: [1, 1]})             # a way is only counted where there was another to hold it against

    def test_whoever_wrote_a_function_is_only_asked_again_where_a_program_has_found_something(self):
        """Asked every time whether the numbers can be true, they take right ones for wrong."""
        view, asked = self.work(), lambda: [t for p, t, _ in self.voice.heard if p == "part" and "It gives:" in t]
        self.assertEqual((view["status"], asked()), ("delivered", []))
        says, empty = parted(program()), "```python\nimport pandas as pd\nprint('stiffness', fit(pd.read_csv('data/spring.csv')))\nprint('offset =', None)\n```"
        self.speak(**{**says, "part": lambda told, stop=None: empty if told.rfind("\nNow try it out.") > told.rfind("\nIt gives:") else says["part"](told)})
        self.work("Please do this once more. " + BRIEF)
        self.assertEqual(len(asked()), 1)
        self.assertIn("Nothing has come out here: `offset = None`. Find out why, unless it has to be so.\nCan these numbers be true?", asked()[0])

    def test_what_is_said_for_the_third_time_ends_the_dialogue(self):
        says, doubt = parted(program(), stiffness=("stiffness of the spring", "formula", "none")), "This cannot be true.\n```python\nimport pandas as pd\n\ndef fit(t):\n    return 1e6 * (t.force * t.x).sum() / (t.x ** 2).sum()\n```"
        self.speak(**{**says, "part": lambda told, stop=None: doubt if "write the function `fit`" in told and "Others call it already" not in told and "Now try it out." not in told[-900:] else says["part"](told)})
        self.work()
        said = [t for p, t, _ in self.voice.heard if p == "part" and "write the function `fit`" in t and "Others call it already" not in t]
        self.assertEqual(sum("That is far beyond" in t[-1500:] for t in said), 2)

    def test_a_long_step_says_what_it_is_at(self):
        """Eight minutes of "taking the work apart" tell nobody anything."""
        hold = Event()
        self.addCleanup(hold.set)
        usual = parted(program())
        self.speak(names=lambda told, stop: hold.wait(20) and {"stiffness": {"what": "stiffness of the spring", "comes": "word", "same": "none"}}, part=lambda told, stop: again.wait(20) and usual["part"](told))
        again, view = Event(), self.work(wait=0)
        self.addCleanup(again.set)

        def seen(words):
            until = time.time() + 20
            while time.time() < until and not any(words in x for x in self.mind.view(view["id"])["doing"]):
                time.sleep(0.05)
            return self.mind.view(view["id"])["doing"]
        self.assertEqual(seen("every name"), ["settling what every name in your formulas stands for"])
        hold.set()
        self.assertEqual(seen("writing `fit`"), ["writing `fit`, part 1 of 2, and trying it out on real values"])

    def test_a_goal_and_data_come_back_as_files_and_an_account(self):
        view = self.work()
        self.assertEqual((view["status"], view["answer"]), ("delivered", "The spring has a stiffness of 2.5."))
        self.assertEqual([f["name"] for f in view["files"]], ["analysis.py", "answer.json", "fit.csv"])
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)
        self.assertEqual(len(list(csv.reader(self.made(view, "fit.csv").open()))), 9)

    def test_what_the_files_hold_is_measured_before_anything_is_planned(self):
        view = self.work()
        self.assertEqual([s["how"] for s in view["steps"]], ["survey", "understanding", "target", "outline", "part", "part", "part", "version", "check", "draft"])
        told = next(t for part, t, _ in self.voice.heard if part == "plan")
        self.assertIn("table with 8 rows and 2 columns", told)
        self.assertIn("from 2.5 to 20", told)
        self.assertIn("table with 8 rows", view["truth"]["found"][0]["what"])

    def test_meaning_need_truth_change_and_success_stand_in_the_state(self):
        view = self.work()
        self.assertEqual(view["meaning"]["asks"], "Find the stiffness of a spring")
        self.assertEqual([d["file"] for d in view["need"]["deliver"]], ["fit.csv", "answer.json"])
        self.assertEqual(view["truth"]["still unknown"], ["how stiff the spring is"])
        self.assertIn("one row per measurement", view["success"]["criteria"])

    # ---- taken apart, and written by two people

    def told(self, part, nth=0):
        return [t for p, t, _ in self.voice.heard if p == part][nth]

    def test_every_function_gets_the_statements_it_has_to_follow_word_for_word(self):
        self.work()
        ruled = [t.split("word for word from the request:\n")[1].split("\nThe functions that are there")[0] for p, t, _ in self.voice.heard if p == "part"]
        self.assertEqual(ruled[0].splitlines()[0], "- The law is `force=stiffness*x`.")
        self.assertIn("- stiffness: stiffness of the spring", ruled[0])
        self.assertTrue(ruled[-1].startswith("- Hand over `fit.csv` with the columns `x`, `force`"))

    def test_a_rule_that_belongs_to_nobody_gets_an_owner(self):
        self.speak(**{**parted(program(), rules=((3,), (5,))), "places": {"places": [{"statement": 4, "function": "fit"}]}})
        self.work(BRIEF.replace("stiffness*x`.", "stiffness*x`. Never let the line start anywhere but at zero."))
        self.assertIn("[4] Never let the line start anywhere but at zero.", self.told("places"))
        self.assertIn("- Never let the line start anywhere but at zero.", self.told("part"))

    def test_a_formula_that_nobody_follows_is_taken_over_by_a_program(self):
        self.speak(**parted(program(), rules=((), (4,))))
        view = self.work()
        self.assertEqual((view["status"], [p for p, _, _ in self.voice.heard if p in ("holes", "places")]), ("delivered", []))              # so nobody has to be asked
        self.assertIn("def work_out_force(stiffness, x):", self.told("part"))           # and whoever writes the others can call it
        self.assertIn("force = stiffness * x", self.told("review"))

    def test_what_a_plan_leaves_out_is_named_and_added(self):
        text = BRIEF.replace("The law is `force=stiffness*x`.", "The law is `force=stiffness*x-loss`, where `loss=0.1*force` is lost on the way.")
        turns = {"name": "settle", "call": "settle(stiffness, x)", "takes": "stiffness: number; x: an array", "gives": "force and loss", "does": "goes round until nothing changes", "rules": [3]}
        self.speak(**{**parted(program(), rules=((), (4,))), "holes": {"parts": [turns]}})
        self.work(text)
        self.assertIn("`force`, `loss` depend on each other in a circle, and no function works them out together", self.told("holes"))
        self.assertIn("`settle(stiffness, x)`", next(t for p, t, _ in self.voice.heard if p == "part"))

    def test_what_works_for_one_case_is_written_before_what_goes_through_many(self):
        text = BRIEF.replace("The law is `force=stiffness*x`.", "The law is `force=stiffness*x-loss`, where `loss=0.1*force` is lost on the way.")
        turns = {"name": "settle", "call": "settle(stiffness, x, fit)", "takes": "stiffness: number; x: number; fit: function", "gives": "force and loss", "does": "goes round until nothing changes", "rules": [3]}
        says = parted(program(), rules=((), (4,)))
        says["outline"]["parts"][0] |= {"takes": "t: the whole table"}
        self.speak(**{**says, "holes": {"parts": [turns]}})
        self.work(text)
        first = next(t for p, t, _ in self.voice.heard if p == "part")
        self.assertIn("write the function `settle` of this program", first)
        self.assertIn("settle(stiffness, x)", first)
        self.assertNotIn("settle(stiffness, x, fit)", first)

    def test_the_second_person_is_not_shown_what_the_first_has_written_but_has_to_keep_the_call(self):
        self.speak(**parted(program(k="t.force.sum() / t.x.sum()")))
        self.work()
        second = next(t for p, t, _ in self.voice.heard if p == "part" and "the function `fit`" in t and "Others call it already" in t)
        self.assertNotIn("t.force.sum()", second)
        self.assertIn("exactly the parameters `fit(t)`", second)

    def test_where_two_people_do_not_get_the_same_it_is_decided_with_more_thought(self):
        self.speak(**parted(program(k="t.force.sum() / t.x.max()"), program()), decide="The first one divides by the largest value.\n```python\ndef fit(t):\n    return (t.force * t.x).sum() / (t.x ** 2).sum()\n```")
        view = self.work()
        self.assertEqual([s["how"] for s in view["steps"]].count("part"), 4)
        asked = self.told("decide")
        self.assertIn("gives 11.25", asked)
        self.assertIn("gives 2.5", asked)
        self.assertIn("table with 8 rows, first row {x: 1, force: 2.5}", asked)
        self.assertGreater(next(think for p, _, think in self.voice.heard if p == "decide"), 0)
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)
        self.assertIn("1 of them did not give the same", view["basis"]["method"])

    def test_two_who_agree_need_no_decision(self):
        self.work()
        self.assertEqual(self.voice.count("decide"), 0)

    def test_every_function_is_tried_out_on_real_values_before_the_next_one_is_written(self):
        self.work()
        seen = [t for p, t, _ in self.voice.heard if p == "part"]
        self.assertTrue(seen[1].split("Your part")[1].count("Now try it out."))
        self.assertEqual(sum(t.endswith("Everything under <written> and the function itself are there already.") for t in seen), 1)
        self.assertIn("nothing yet", seen[0].split("<written>")[1])
        self.assertIn("def fit(t):", next(t for t in seen if "the function `main`" in t).split("<written>")[1])

    def test_a_function_that_stops_is_put_right_before_anything_rests_on_it(self):
        good, wrong = parted(program()), parted(program(k="t.force.nothing()"))
        self.speak(**{**good, "part": lambda told, stop=None: wrong["part"](told) if "the function `fit`" in told and "It stopped:" not in told and "Others call it already" not in told else good["part"](told)})
        view = self.work()
        self.assertIn("has no attribute 'nothing'", next(t for p, t, _ in self.voice.heard if p == "part" and "It stopped:" in t))
        self.assertEqual((view["status"], self.voice.count("write")), ("delivered", 1))
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_a_function_that_is_too_large_is_taken_apart_further(self):
        lines = "\n".join(f"    a{i} = {i}" for i in range(80))
        huge, small = program().replace("def main():\n", f"def main():\n{lines}\n"), program(extra="ready()").replace("def main():", "def ready():\n    print('ready')\n\ndef main():")
        first, then = parted(huge), parted(small)
        self.speak(**{**first, "part": lambda told, stop=None: (then if "ready()" in told else first)["part"](told), "write": writer(small),
                      "split": {"parts": [{"call": "ready()", "takes": "", "gives": "nothing", "does": "says that it is ready", "rules": [99]}]}})
        view = self.work()
        self.assertIn("a79 = 79", self.told("split"))
        plans = [s for s in view["steps"] if s["how"] == "outline"]
        self.assertIn("main was too large to be checked at once. It gets ready first.", plans[-1]["result"])
        self.assertIn("def ready():", self.made(view, "analysis.py").read_text())
        self.assertEqual(view["status"], "delivered")

    def test_a_number_from_the_files_does_not_get_into_a_function(self):
        copied = parted(program(k="t.force.sum() / 11.25"))
        first = copied["part"]
        copied["part"] = lambda told, stop=None: first(told) if "That is not right yet" not in told else parted(program())["part"](told)
        self.speak(**copied)
        view = self.work()
        self.assertIn("copied into the program instead of being read: 11.25", next(t for p, t, _ in self.voice.heard if p == "part" and "That is not right yet" in t))
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_a_copied_number_is_named_with_the_place_it_stands_in(self):
        files = [["data/air.csv", "table with 9 rows and 2 columns:\n  o2: all 21176.9\n  hour: from 0 to 8", []]]
        _, signs = J.looked_over("def f(a):\n    return a / 21176.9\n", {"text": "Find it.", "files": files})
        self.assertIn("21176.9 (it is o2 in data/air.csv)", signs[0])

    def test_names_that_nothing_explains_are_found_by_a_program(self):
        text = "Use `rh=max(1-vpd/esat(T), 0.25)` and `rs=cf/gs` with `cf=p_atm/(R*T)`, `gs=5 Pa`, `V(t)=V25*2^((t-25)/10)`. Write `out.csv` with `rh`."
        files = [["data/air.csv", "table with 9 rows and 3 columns:\n  vpd: from 1 to 8\n  p_atm_pa: all 101325\n  v25: all 3", []]]
        self.assertEqual(J.undefined({"text": text, "files": files}), ["esat", "T", "R"])
        self.assertEqual(J.undefined({"text": "Tell me what is in `out.csv`, and use `mean`.", "files": files}), [])

    def test_missing_knowledge_is_named_looked_up_and_shown_with_its_source(self):
        page = {"title": "Hooke's law", "url": "https://en.wikipedia.org/wiki/Hooke's_law", "date": "2026-11", "text": "[Linear springs] F = k x, where k is about 2.503 for this spring", "place": "library"}
        self.speak(**parted(program(k="2.503 * t.x.count() / t.x.count()"), stiffness=("Hooke's law", "equation", "none")))
        with base.patch.object(J.Q, "equations", return_value=[page]) as asked:
            view = self.work()
        self.assertIn("\nstiffness\nColumns and parameters of the files: x, force\nWhat the formulas work out: force\n", self.told("names"))
        self.assertIn("Knowledge that the request takes for granted: Hooke's law (stiffness).", next(x["result"] for x in view["steps"] if x["how"] == "outline"))
        self.assertTrue(asked.call_args[0][0].startswith("Hooke's law equation"))
        first, second = (next(t for p, t, _ in self.voice.heard if p == "part" and "the function `fit`" in t and ("Others call it already" in t) == later) for later in (False, True))
        for told in (first, second):
            self.assertIn("F = k x, where k is about 2.503", told)
            self.assertIn("Take the equation from there instead of from memory", told)
        self.assertNotIn("<source number", next(t for p, t, _ in self.voice.heard if p == "part" and "the function `main`" in t))
        self.assertIn("Hooke's law (2026-11) https://en.wikipedia.org/wiki/Hooke's_law", view["basis"]["sources"])

    def test_a_source_that_was_not_used_is_not_named(self):
        page = {"title": "Hooke's law", "url": "https://en.wikipedia.org/wiki/Hooke's_law", "date": "2026-11", "text": "F = k x, where k is about 2.503", "place": "library"}
        self.speak(**parted(program(), stiffness=("Hooke's law", "equation", "none")))
        with base.patch.object(J.Q, "equations", return_value=[page]):
            view = self.work()
        self.assertEqual(view["basis"]["sources"], ["Project memory"])

    def test_what_is_only_another_name_is_not_looked_up(self):
        with base.patch.object(J.Q, "equations") as asked:
            self.work()
        self.assertEqual((self.voice.count("names"), asked.call_count), (2, 0))

    def test_a_function_that_comes_back_together_with_its_trial_is_tried_out(self):
        whole, tried = program(), []

        def part(told, stop=None):
            if told.rfind("\nNow try it out.") > max(told.rfind("\nIt gives:\n"), told.rfind("write the function `")):
                tried.append(told)
                name = told.split("write the function `")[-1].split("`")[0]
                return f"```python\n{parts_of(whole)[name]}\n\nfor name in ['spring.csv']:\n    print('stiffness', fit(pd.read_csv('data/' + name)))\n```"
            return usual(told)
        usual = parted(whole)["part"]
        self.speak(**{**parted(whole), "part": part})
        view = self.work()
        self.assertEqual((view["status"], len(tried)), ("delivered", 1), [t[-300:] for t in tried])
        self.assertIn("stiffness 2.5", next(s for s in view["steps"] if s["how"] == "part")["result"])

    def test_the_function_and_the_lines_that_try_it_out_are_told_apart(self):
        kept, tried = J.parted("import json\nSCALE = 3\n\ndef f(params):\n    return params['a'] * SCALE\n\nparams = json.load(open('data/p.json'))\nfor k in range(3):\n    print(k, f(params))")
        self.assertEqual(kept, "import json\nSCALE = 3\n\ndef f(params):\n    return params['a'] * SCALE")
        self.assertEqual(tried, "import json\nparams = json.load(open('data/p.json'))\nfor k in range(3):\n    print(k, f(params))")

    def test_whoever_goes_round_in_circles_is_told_to_write_the_function_now(self):
        whole, said = program(), []

        class Lost(str):
            cut = aimless = True

        def part(told, stop=None):
            if "`fit`" in told.split("write the function ")[-1] and not said:
                said.append(told)
                return "On the one hand the stiffness could be a parameter. On the other hand"
            return usual(told)
        usual = parted(whole)["part"]
        self.speak(**{**parted(whole), "part": part})
        real = self.voice.say
        self.voice.say = lambda *a, **k: Lost(x) if isinstance(x := real(*a, **k), str) and x.startswith("On the one hand") else x
        view = self.work()
        self.assertEqual(view["status"], "delivered")
        self.assertIn("That is enough thought. Whatever is still open becomes a parameter at the end.", self.told("part", 1))
        self.assertIn("On the other hand …", self.told("part", 1))

    # ---- zero and span

    def test_what_every_case_left_at_zero_is_tried_with_an_ordinary_value_by_a_program(self):
        """A gauge that reads zero correctly has not been checked yet."""
        known, room = {"flow": {"what": "flow of air", "unit": "mol/s", "low": 0, "high": 5}, "uptake": {"what": "uptake", "unit": "umol/s", "low": 0, "high": 100}}, Path(self.mind.state.root) / "span"
        (room / "work").mkdir(parents=True)
        gives, trial = "def flow(uptake, row):\n    out = 3 * uptake + float(row['sun']) * 0.001\n    return out", "for sun in ('0.0', '0.0'):\n    print('flow', flow(0.0, {'sun': sun, 'rain': 0.0, 'dust': 0}))"
        files = [["data/day.csv", "table with 9 rows and 3 columns:\n  sun: from 0 to 400, mean 100\n  rain: all 0\n  dust: text, 2 different, such as a, b", []]]
        values, narrow = J.spanned(room, [], gives, trial, "flow", known, files)
        self.assertEqual((values, narrow), ({"uptake": 10.0, "sun": 400.0}, "All cases are alike. dust is 0 in every case, so nothing that hangs on it has been tried. "))
        out = J.run(room, [gives, *J.widened("flow", gives, trial, values)], "trial.py", {"text": "", "files": []}, 20)
        self.assertEqual(out["last"].strip().split("\n")[-1], "One more case, as the first but with uptake = 10, sun = 400: out = 30.4")
        self.assertIn("out comes out as 300.4", J.strange(out["last"].replace("30.4", "300.4"), {"out": known["flow"]})[0])

    def test_lines_that_no_case_has_reached_are_named(self):
        room = Path(self.mind.state.root) / "reach"
        (room / "work").mkdir(parents=True)
        gives = "def f(kind, x):\n    if kind == 'a':\n        y = 2 * x\n    elif kind == 'b':\n        y = 3 * x\n        for i in range(3):\n            y += i\n    else:\n        raise ValueError(kind)\n    return y"
        self.assertEqual(J.spanned(room, [], gives, "print(f('a', 1.0), f('a', 2.0))", "f", {}, []), ({}, "No case has reached `y = 3 * x`. "))
        self.assertEqual(J.spanned(room, [], gives, "print(f('a', 1.0), f('b', 2.0))", "f", {}, []), ({}, ""))
        self.assertEqual(J.spanned(room, [], gives, "print(f('c', 1.0))", "f", {}, []), ({}, ""))              # it stops, and that is told anyway

    def test_whoever_tries_out_only_one_branch_is_asked_for_the_other(self):
        whole, asked = program(k="slope(t, 'all')").replace("def fit(t):", "def slope(t, how):\n    if how == 'all':\n        return (t.force * t.x).sum() / (t.x ** 2).sum()\n    k = t.force.iloc[0] / t.x.iloc[0]\n    if how == 'first':\n        k = k + 0 * t.x.iloc[0]\n    return k\n\ndef fit(t):"), []
        usual = parted(whole, rules=((3,), (), (4,)))["part"]

        def part(told, stop=None):
            name, last = told.split("write the function `")[-1].split("`")[0], max(("Now try it out.", "It gives:"), key=told.rfind)
            if name != "slope" or last not in told or "Others call it already" in told:
                return usual(told)
            if last == "It gives:":
                asked.append(told)
            how = "'first'" if last == "It gives:" and len(asked) == 1 else "'all'"
            return "FINE" if len(asked) > 1 else f"```python\nimport pandas as pd\nt = pd.read_csv('data/spring.csv')\nprint('stiffness', slope(t, {how}))\n```"
        self.speak(**{**parted(whole, rules=((3,), (), (4,))), "part": part})
        self.assertEqual(self.work()["status"], "delivered")
        self.assertIn("No case has reached `k = t.force.iloc[0] / t.x.iloc[0]`", asked[0])
        self.assertEqual(len(asked), 1)             # it is said once

    # ---- what is usual, and what sets off the alarm

    def test_well_below_zero_where_nothing_below_zero_is_usual_sets_off_the_alarm_and_a_little_does_not(self):
        known = {"uptake": {"what": "", "unit": "", "low": 0, "high": 50}, "change": {"what": "", "unit": "", "low": -5, "high": 5}}
        self.assertEqual(list(J.beyond("uptake = -1.6, change = -4", known)), [])
        self.assertEqual(list(J.beyond("uptake = -34, change = -4", known)), ["uptake"])

    def test_a_value_far_outside_of_what_is_usual_is_pointed_out_with_its_range(self):
        wrong, said, right = program(k="(t.force * t.x).sum() / (t.x ** 2).sum() * 1e6"), [], parts_of(program())["fit"]

        def part(told, stop=None):
            if "That is far beyond what is to be expected" in told.split("write the function ")[-1] and "`fit`" in told.split("write the function ")[-1][:8]:
                said.append(told)
                return f"The factor is wrong.\n```python\n{right}\n```"
            return usual(told)
        usual = parted(wrong, rules=((), (3, 4)))["part"]
        self.speak(**{**parted(wrong, rules=((), (3, 4))), "part": part})
        view = self.work()
        self.assertEqual((view["status"], len(said)), ("delivered", 1))
        self.assertIn("stiffness comes out as 2.5e+06, and the stiffness of the spring usually lies between 0 and 1000 N/m", said[0])
        self.assertEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_what_stays_far_outside_is_told_to_the_reader_and_to_the_person(self):
        self.speak(**parted(program(k="(t.force * t.x).sum() / (t.x ** 2).sum() * 1e6"), rules=((), (3, 4))))
        view = self.work()
        self.assertIn("That is far beyond what is to be expected: stiffness comes out as 2.5e+06", self.told("review"))
        self.assertIn("stiffness comes out as 2.5e+06, and the stiffness of the spring usually lies between 0 and 1000 N/m", view["note"])

    def test_the_range_is_asked_for_several_times_without_the_request_in_view(self):
        self.speak()
        self.work()
        asked = [t for p, t, _ in self.voice.heard if p == "range"]
        self.assertEqual(len(asked), 6)
        self.assertNotIn("data/spring.csv", asked[0])
        self.assertIn("1. the stiffness of the spring, in N/m", asked[0])

    def test_what_is_handed_over_gets_a_range_as_wide_as_the_answers_lie_apart(self):
        class Says:
            asked, turn = [], 0

            def say(self, told, form, *a, **k):
                if "1" in form["properties"]:
                    self.turn += 1
                    return {"1": [[0.5, 2], [1e-6, 1e-5]][self.turn % 2], "2": [[0, 50], [-5, 60]][self.turn % 2], "3": [1, 10 ** 9 if self.turn == 4 else 30]}
                self.asked += form["properties"]
                return {n: {"what": n, "unit": "mol"} for n in form["properties"]}
        says = Says()
        plan = {"deliver": [{"file": "out.csv", "holds": "", "names": ["time", "A_sun", "A_shade", "B", "steps"], "rows": ""}], "rules": []}
        out = J.limits(says, {"text": "The uptake is `A=min(a, b)-c`, with `c=d*e`, and the flux `B=A/d`.", "need": {}, "files": [["data/in.csv", "table with 3 rows and 1 columns:\n  time: from 0 to 2, mean 1", []]]}, plan, {}, None)
        self.assertEqual(says.asked[:3], ["A", "B", "steps"])
        self.assertEqual(says.turn, 6)
        self.assertEqual({n: (x["low"], x["high"]) for n, x in out.items()}, {"A": (1e-6, 2), "B": (-5, 60), "steps": (1, 30)})

    def test_an_experiment_finds_which_value_lies_behind_an_alarm(self):
        """Nobody thinks about it: one value after the other is taken a hundred, a thousand or a million times larger or smaller."""
        known, room = {"density": {"what": "density of air", "unit": "mol/m3", "low": 30, "high": 60}, "flow": {"what": "flow", "unit": "mol/s", "low": 0, "high": 5}}, Path(self.mind.state.root) / "room"
        (room / "work").mkdir(parents=True)
        held = "import csv\n\ndef constants():\n    return {'gas': 8.314e-3, 'pressure': 101325.0}"
        gives = "def density(t, c):\n    d = c['pressure'] / (c['gas'] * t)\n    return d"
        found = J.probed(room, [held, gives, "print('density', density(290.0, constants()), 'mol/m3')"], known, 10)
        self.assertEqual([(i, where, factor) for i, where, _, factor, _ in found], [(0, "`8.314e-3` in `return {'gas': 8.314e-3, 'pressure': 101325.0}`", 1e3), (0, "`101325.0` in `return {'gas': 8.314e-3, 'pressure': 101325.0}`", 1e-3), (1, "`d = c['pressure'] / (c['gas'] * t)`", 1e-3), (1, "`return d`", 1e-3), (2, "`290.0` in `print('density', density(290.0, constants()), 'mol/m3')`", 1e3)])
        said = J.suspects(found, ["`constants`", "this function", "the trial"])
        self.assertIn("in `constants`, which is 0.008314 here: 1000 times as much", said)
        self.assertEqual(J.probed(room, [held, gives, "print('density', 42.0)"], known, 10), [])

    def test_the_experiment_also_finds_kelvin_where_degrees_celsius_belong(self):
        known, room = {"rate": {"what": "rate", "unit": "umol", "low": 1, "high": 60}}, Path(self.mind.state.root) / "room"
        (room / "work").mkdir(parents=True)
        body = "import math\n\ndef rate(t_air, top):\n    warm = t_air\n    r = top * 2.4 ** ((warm - 25) / 10) / (1 + math.exp((-2.2e5 + 710 * (warm + 273.16)) / (8.314 * (warm + 273.16))))\n    return r"
        found = J.probed(room, [body, "print('rate', rate(289.4, 40.0))"], known, 10)
        self.assertIn([0, "`warm = t_air`", "289.4", "273.15 less, in degrees Celsius and not in kelvin", []], found)
        self.assertIn("- `warm = t_air` in this function, which is 289.4 here: 273.15 less, in degrees Celsius and not in kelvin\n", J.suspects(found, ["this function", "the trial"]) + "\n")
        found = J.probed(room, ["def rate(temp_c):\n    return 7e8 * 2.718 ** (-5000 / temp_c)", "print('rate', rate(temp_c=21.0), 'mol/m3')"], known, 10)
        self.assertEqual([x[3] for x in found if x[0] == 1], ["273.15 more, in kelvin and not in degrees Celsius"])

    def test_the_experiment_reads_the_tables_that_a_whole_program_writes_and_ends_in_time(self):
        known, room = {"rate": {"what": "rate", "unit": "1/s", "low": 1, "high": 9}}, Path(self.mind.state.root) / "room"
        (room / "work").mkdir(parents=True)
        source = "import pandas as pd\nstep = 4e-4\npd.DataFrame({'t': range(9), 'rate': [step * (i + 1) for i in range(9)]}).to_csv('out.csv', index=False)\nn = 12\nwhile n > 100:\n    n = n + 0.0\nprint('written')"
        began = time.time()
        (room / "work" / "out.csv").write_text("the results themselves")
        found = J.probed(room, [source], {**known}, 10, True)
        self.assertEqual((room / "work" / "out.csv").read_text(), "the results themselves")
        self.assertEqual(found, [[0, "`step = 4e-4`", "0.0004", 1e3, []]])
        self.assertLess(time.time() - began, 20)

    def with_a_factor(self, number, repaired=None):
        """The slip lies in a function that was finished before. repaired: how it is written anew when the alarm goes off."""
        whole = program(k="factor() * (t.force * t.x).sum() / (t.x ** 2).sum()").replace("def fit(t):", f"def factor():\n    return {number}\n\ndef fit(t):")
        says = parted(whole, rules=((), (3,), (4,)))
        usual = says["part"]

        def part(told, stop=None):
            name, asked = told.split("write the function `")[-1].split("`")[0], max(("Now try it out.", "That is far beyond what is to be expected"), key=told.rfind)
            if name == "factor" and told.rfind("Now try it out.") > told.rfind("That is not right yet"):
                return "```python\nprint(factor())\n```"
            if name == "fit" and "It gives:" in told and asked.startswith("That is far") and told.rfind("That is far") > told.rfind("it is no better") and "stiffness 2.5\n" not in told.split("It gives:")[-1]:
                return f"The factor is wrong.\n```python\n{repaired}\n```"
            return usual(told)
        self.speak(**{**says, "part": part})
        return self.work()

    def test_a_fault_in_an_earlier_function_is_put_right_there(self):
        view = self.with_a_factor("1e6", "def factor():\n    return 1.0")
        self.assertEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)
        self.assertIn("reply with that whole function corrected", next(t for p, t, _ in self.voice.heard if p == "part" and "That is far beyond" in t))
        self.assertIn("Put right, because fit came out far beyond what is to be expected", str(view["steps"]))

    def test_an_earlier_function_stays_as_it_is_if_the_change_puts_nothing_right(self):
        view = self.with_a_factor("1e6", "def factor():\n    return 2e6")
        self.assertEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5e6)
        self.assertIn("With this factor it is no better, so the old one stays.", "".join(t for p, t, _ in self.voice.heard if p == "part"))
        self.assertIn("stiffness comes out as 2.5e+06", view["note"])

    def test_only_what_is_far_outside_sets_off_the_alarm(self):
        known = {"gs": {"what": "conductance", "unit": "mol", "low": 0.01, "high": 0.5}, "A": {"what": "uptake", "unit": "umol", "low": -5, "high": 50}, "R": {"what": "gas constant", "unit": "J/K", "low": 8.3, "high": 8.32}}
        for text, names in (("gs=0.9 A=70", []), ("gs = 1358.1 mol", ["gs"]), ("R = 0.0083144598 kPa", ["R"]), ("gs = 0.0", []), ("  gs_sun: from 0 to 900, mean 300\n  A_sun: from -9 to 40, mean 12", ["gs_sun"]), ("gs: -0.05", []), ("gs: -0.2", ["gs"]), ("gs: -99", ["gs"]), ("gs=1e-5", ["gs"]), ("flags = 12345", []), ("gs 1358.1 mol", ["gs"]), ("the gas constant R is needed 3 times", [])):
            self.assertEqual([x.split()[0] for x in J.strange(text, known)], names, text)

    def test_whoever_says_fine_has_finished_even_if_the_program_is_shown_again(self):
        whole, asked = program(), []

        def part(told, stop=None):
            reply = usual(told)
            if reply == "FINE":
                asked.append(told)
                return f"All of them fit.\n\nFINE.\n\n```python\n{parts_of(whole)['fit']}\n```"
            return reply.replace("\n```", "\nprint('offset =', None)\n```") if reply == TRIAL else reply           # something to ask about
        usual = parted(whole)["part"]
        self.speak(**{**parted(whole), "part": part})
        self.assertEqual(self.work()["status"], "delivered")
        self.assertEqual(len(asked), 1)

    # ---- held against the formulas of the request

    LAW = BRIEF.replace("The law is `force=stiffness*x`.", "The stiffness of a pair follows `k=0.7*force*w/x`, with a weight `w` of 1.")

    def of_a_pair(self, line, better=None, second=None):
        """A function that has to follow a formula of the request. better: what the writer makes of it when the two are shown side by side."""
        whole = lambda k: program(k="pair(t.force.iloc[0], t.x.iloc[0], 1.0) / 0.7").replace("def fit(t):", f"def pair(force, x, w):\n    k = {k}\n    return k\n\ndef fit(t):")
        says = parted(whole(line), second=second and whole(second), rules=((3,), (), (4,)))
        usual, self.shown = says["part"], []

        def part(told, stop=None):
            name = told.split("write the function `")[-1].split("`")[0]
            if name == "pair" and told.rfind("These do not give the same") > max(told.rfind("Now try it out."), told.rfind("It gives:")):
                self.shown.append(told)
                return f"One was missing.\n```python\n{parts_of(whole(better or line))['pair']}\n```"
            if name == "pair" and told.rfind("Now try it out.") > told.rfind("It gives:"):
                return "```python\nprint('k', pair(2.5, 1.0, 1.0))\n```"
            return usual(told)
        self.speak(**{**says, "part": part, "names": {"w": {"what": "weight of a pair", "comes": "formula", "same": "none"}}})
        return self.work(self.LAW)

    def test_a_function_that_leaves_out_a_term_of_its_formula_is_shown_both_side_by_side(self):
        view = self.of_a_pair("0.7 * force * w / w", "0.7 * force * w / x")
        self.assertIn("- The request says `k=0.7*force*w/x`, and here stands `k = 0.7 * force * w / w`.", self.shown[0])
        self.assertEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_what_an_earlier_function_works_out_is_called_and_not_written_a_second_time(self):
        whole = program(k="stiff(t.force.iloc[0], t.x.iloc[0], 1.0) / 0.7").replace("def fit(t):", "def pair(force, x, w):\n    k = 0.7 * force * w / x\n    return k\n\ndef stiff(force, x, w):\n    return pair(force, x, w)\n\ndef fit(t):")
        says, told_ = parted(whole, rules=((3,), (3,), (), (4,))), []
        usual = says["part"]

        def part(told, stop=None):
            name, last = told.split("write the function `")[-1].split("`")[0], max(("Now try it out.", "It gives:", "works out `k=0.7*force*w/x` already"), key=told.rfind)
            if name in ("pair", "stiff") and last == "Now try it out." and last in told:
                return f"```python\nprint('k', {name}(2.5, 1.0, 1.0))\n```"
            if name == "stiff" and "works out `k=0.7*force*w/x` already" in told:
                told_.append(told)
            elif name == "stiff":
                return "```python\ndef stiff(force, x, w):\n    k = 0.7 * force * w / x\n    return k\n```"
            return usual(told) if last == "It gives:" or not told_ else f"```python\n{parts_of(whole)[name]}\n```"
        self.speak(**{**says, "part": part, "names": {"w": {"what": "weight of a pair", "comes": "formula", "same": "none"}}})
        view = self.work(self.LAW)
        self.assertIn("`pair` works out `k=0.7*force*w/x` already.", told_[0])
        self.assertEqual(self.made(view, "analysis.py").read_text().count("0.7 * force * w / x"), 1)

    def test_who_stays_with_it_is_asked_twice_and_then_the_reader_and_the_person_are_told(self):
        view = self.of_a_pair("0.7 * force * w / w")
        self.assertEqual(sum("These do not give the same" in t.split("write the function")[-1] for t in self.shown[:2]), 2)
        self.assertIn("A program has looked for the 1 formulas of the request in this program", self.told("review"))
        self.assertIn("The request says `k=0.7*force*w/x`, and here stands `k = 0.7 * force * w / w`.", view["note"])

    def test_a_program_decides_between_two_writers_if_only_one_follows_the_formula(self):
        made = {"parts": [{"name": "pair", "rules": [1], "call": "pair(force, x, w)", "takes": "", "gives": "", "does": ""}], "statements": {"1": "It follows `k=0.7*force*w/x`."}, "names": {}}
        one, two = ({"source": f"def pair(force, x, w):\n    k = {k}\n    return k", "sources": [], "passages": [], "differ": {"input": "", "one": "", "two": ""}} for k in ("0.7 * force / x", "0.7 * force * w / x"))
        out = J.decided(None, {}, {}, made, made["parts"][0], one, two, None)
        self.assertEqual(out["source"], two["source"])
        self.assertIn("does not follow a formula of the request", out["why"])

    # ---- what the names in the formulas stand for

    TEXT = "Take the relative humidity as `max(1-vpd/esat(T), 0.25)`. Close the chain with `gs=m*A_mol*h_s/cs*p+b0`."
    HELD = [["data/air.csv", "table with 9 rows and 6 columns:\n  t_air_K: from 280 to 290\n  vpd_Pa: from 1 to 8\n  slope: all 7\n  start: all 1\n  p_pa: all 9\n  uptake: from 1 to 9", []]]
    READ = {"1": "This is the relative humidity at the surface.", "2": "The conductance of the leaf."}

    def names(self, *replies, has={}, needs={}, calls={}, **goes):
        """calls: what is put in for a name when its formula is called, once for each of the two times."""
        class Says:
            heard, chosen, needed = [], {}, {}

            def say(self, told, form, *a, **k):
                if "1" in form["properties"]:
                    return Works.READ
                if "call" in form["properties"]:
                    function, arguments = re.search(r"def (\w+)\((.*)\):", told[0]["content"]).groups()
                    self.called = told[0]["content"]
                    return {"call": f"{function}({', '.join(f'{n}={calls.get(n, (n, n))[k['seed']]}' for n in arguments.split(', '))})"}
                if list(form["properties"]) == ["which"]:           # a choice between what is really there
                    name = told[0]["content"].split("which of these is `")[1].split("`")[0]
                    self.chosen[name] = told[0]["content"]
                    options = re.findall(r"(?m)^\d+\. (.*)$", told[0]["content"])
                    return {"which": next((i for i, x in enumerate(options, 1) if goes.get(name, ("something else",) * 3)[k["seed"]] in x), len(options))}
                if list(form["properties"]) == ["unit"]:
                    return {"unit": has.get(told[-1]["content"].split("in which unit `")[1].split("`")[0], "")}
                if "beside" in form["properties"]:                  # in which unit the formula needs it
                    name = told[0]["content"].split("formula need `")[1].split("`")[0]
                    self.needed[name] = [*self.needed.get(name, []), told[0]["content"]]
                    return {"beside": name, "unit": needs[name][len(self.needed[name]) - 1]}
                self.heard.append(told[-1]["content"])
                given = replies[min(len(self.heard), len(replies)) - 1] if replies else {}
                return {n: dict(zip(("what", "comes", "same"), given.get(n, ("a unit", "word", "none")))) for n in form["properties"]}
        self.asked = Says()
        return J.glossary(self.asked, {"text": self.TEXT, "need": {}, "files": self.HELD}, {"deliver": [], "rules": []}, None)

    def test_what_a_formula_is_called_with_says_what_its_names_stand_for(self):
        """Whoever hands somebody the instruments shows what they take each name of the list for. What has no name can be meant by its number or be written out."""
        out = self.names(calls={"T": ("t_air_K - 273.15",) * 2, "m": ("m", "row['slope']"), "h_s": ("max(1 - vpd_Pa / esat(t_air_K), 0.25)", "result_1"), "vpd": ("vpd_Pa",) * 2, "A_mol": ("slope", "start"), "b0": ("0.01", "0.01"), "cs": ("cs", "p_pa")})
        self.assertEqual({n: (x["comes"], x["same"], x["what"]) for n, x in out.items() if n in ("T", "m", "cs", "h_s")}, {"T": ("files", "t_air_K", ""), "m": ("files", "slope", ""), "cs": ("files", "p_pa", ""), "h_s": ("formula", "none", "what `max(1-vpd/esat(T), 0.25)` gives")})
        self.assertIn("- m: which is slope\n", J.explained(out))
        self.assertEqual({out[n]["comes"] for n in ("A_mol", "b0")}, {"unclear"})              # it came out in two ways, and a number is nobody's name
        self.assertIn("def work_out_gs(m, A_mol, h_s, cs, p, b0):\n    return m*A_mol*h_s/cs*p+b0\n", self.asked.called)
        self.assertIn("result_1, which is Take the relative humidity as `max(1-vpd/esat(T), 0.25)`", self.asked.called)
        self.assertIn("- Certain already: T is t_air_K; m is slope", self.asked.heard[0])

    def test_what_is_only_said_is_not_certain_unless_it_has_the_name_of_the_column(self):
        first = {"m": ("the slope of the line", "formula", "slope"), "b0": ("the first value", "formula", "start"), "A_mol": ("density of air", "formula", "p_pa"), "cs": ("surface pressure", "constant", "none")}
        out = self.names(first, {**first, "m": ("a slope", "files", "slope"), "A_mol": ("uptake of carbon", "formula", "h")})
        self.assertEqual({n: (x["comes"], x["same"]) for n, x in out.items() if n in first}, {"m": ("files", "slope"), "b0": ("unclear", "none"), "A_mol": ("unclear", "none"), "cs": ("unclear", "none")})
        said = lambda *whats: [{"what": x, "comes": "constant", "same": "none"} for x in whats]
        self.assertEqual([J.natural("cs", *said("surface pressure", "a constant")), J.natural("R", *said("gas", "gas")), J.natural("kB", *said("Boltzmann constant", "the constant of Boltzmann"))], [False, True, True])
        told = J.explained(out)
        self.assertIn("- m: the slope of the line, which is slope", told)
        self.assertIn("1. Take the relative humidity as `max(1-vpd/esat(T), 0.25)`\n2. p_pa\n3. h\n4. something else", self.asked.chosen["A_mol"])             # what is open becomes a choice between what is really there
        self.assertNotIn("m", self.asked.chosen)
        self.assertIn("- A_mol: density of air or uptake of carbon, which is not certain, so go by the words of the request. No other name stands for these yet: `t_air_K`, `start`, `p_pa`, `uptake`, what `max(1-vpd/esat(T), 0.25)` gives", told)
        self.assertIn("- `gs=m*A_mol*h_s/cs*p+b0`: The conductance of the leaf.", self.asked.heard[0])
        told = J.explained(self.names({"m": ("mass of air", "constant", "none"), "b0": ("resistance", "files", "vpd_Pa"), "A_mol": ("uptake of carbon", "formula", "h")}))
        self.assertIn("- m: which is not certain, so go by the words of the request. No other name stands for these yet: `t_air_K`, `slope`, `start`, `p_pa`, `uptake`", told)       # no table knows this constant
        self.assertIn("- b0: which is not certain", told)           # that column has another name in the formulas
        self.assertIn("- A_mol: uptake of carbon, which is not certain", told)
        self.assertEqual(self.names({"h_s": ("a word", "word", "none")})["h_s"]["comes"], "unclear")            # something is worked out with it, so it is no mere word

    def test_what_the_files_hold_in_another_unit_is_turned_into_what_the_formula_needs(self):
        first = {n: ("a slope or start", "word", "none") for n in "T"}
        out = self.names(first, calls={"T": ("t_air_K",) * 2, "m": ("slope",) * 2, "b0": ("start",) * 2, "A_mol": ("uptake",) * 2, "p": ("p_pa",) * 2}, has={"t_air_K": "K", "slope": "", "start": "mol m^-2 s^-1", "uptake": "umol CO2 m^-2 s^-1", "p_pa": "Pa"},
                         needs={"T": ("Celsius", "°C"), "b0": ("W/(m K)",), "A_mol": ("mol m-2 s-1", "mol/(m² s)"), "p": ("kPa", "Pa")})
        self.assertEqual({n: x["turned"] for n, x in out.items() if "turned" in x}, {"T": "T=t_air_K-273.15", "A_mol": "A_mol=uptake*1e-06"})           # a unit of something else and a reply that changes count for nothing
        self.assertIn("- A_mol: which is uptake, in another unit: `A_mol=uptake*1e-06`", J.explained(out))
        self.assertIn("`max(1-vpd/esat(T), 0.25)`\nIn which unit does the formula need `T`", self.asked.needed["T"][0])
        self.assertEqual({n: len(x) for n, x in self.asked.needed.items()}, {"T": 2, "b0": 1, "A_mol": 2, "p": 2})
        found = lambda line: J.unlike(f"def f(row, t_air_K, uptake, x):\n    {line}\n    return x", {"names": out}, self.TEXT)[0]
        self.assertEqual([found(x) for x in ("T = t_air_K", "T = row['t_air_K']", "A_mol = uptake")], [[("T=t_air_K-273.15", "T = t_air_K")], [("T=t_air_K-273.15", "T = row['t_air_K']")], [("A_mol=uptake*1e-06", "A_mol = uptake")]])
        self.assertEqual([found(x) for x in ("T = t_air_K - 273.15", "T = x", "p = row['p_pa']", "A_mol = uptake / 1e6")], [[]] * 4)

    def test_what_cancelling_the_units_settles_is_not_asked(self):
        text = "Use the density `cf=p/(R*T)`, close with `cs=ca-1.37*rb*A_mol/cf*p` and take `V=V25*2.4**((Tc-25)/10)/(1+exp(710*(Tc+273.16)/(R*(Tc+273.16))))`."
        held = [["data/air.csv", "table with 9 rows and 6 columns:\n  t_air_K: from 280 to 290\n  co2_pa: all 40\n  uptake: from 1 to 9\n  p_pa: all 9\n  rb_sm: all 1\n  V25: all 9", []]]
        with unittest.mock.patch.multiple(type(self), TEXT=text, HELD=held):
            out = self.names(calls={"T": ("t_air_K",) * 2, "Tc": ("t_air_K - 273.15", "t_air_K"), "ca": ("co2_pa",) * 2, "A_mol": ("uptake",) * 2, "p": ("p_pa",) * 2, "R": ("constants.R", "R")},
                             has={"t_air_K": "K", "co2_pa": "Pa", "uptake": "umol CO2 m^-2 s^-1", "p_pa": "Pa", "rb_sm": "s m^-1"}, needs={"p": ("Pa",)})
        self.assertEqual({n: x["turned"] for n, x in out.items() if "turned" in x}, {"Tc": "Tc=t_air_K-273.15", "A_mol": "A_mol=uptake*1e-06"})
        self.assertEqual(list(self.asked.needed), ["p"])            # it stands above and below the line, so nothing follows for it
        self.assertIn("- R: molar gas constant, 8.314462618 J mol^-1 K^-1, `scipy.constants.R`, a constant of nature", J.explained(out))
        self.assertFalse(J.granted(out["R"]))                       # what a program knows needs no looking up

    def test_a_result_without_a_name_goes_to_a_name_that_nobody_explains_if_most_say_so(self):
        first = {"h_s": ("a factor of the line", "formula", "none"), "m": ("slope", "formula", "slope"), "cs": ("surface pressure", "formula", "none")}
        out = self.names(first, h_s=("something else", "max(1", "max(1"), cs=("max(1", "something else", "something else"))
        self.assertIn("- h_s: what `max(1-vpd/esat(T), 0.25)` gives, the request says how it is worked out", J.explained(out))
        self.assertIn("Take the relative humidity as `max(1-vpd/esat(T), 0.25)`.\nClose the chain with", self.asked.chosen["h_s"])
        self.assertIn("In `gs=m*A_mol*h_s/cs*p+b0`, which of these is `h_s`?", self.asked.chosen["h_s"])
        self.assertNotIn("m", self.asked.chosen)                        # what is explained already is not up for it
        self.assertEqual((out["m"]["same"], out["cs"]["what"]), ("slope", "surface pressure"))
        both = self.names(first, h_s=("max(1",) * 3, cs=("max(1",) * 3)
        self.assertEqual((both["h_s"]["what"], both["cs"]["what"]), ("a factor of the line", "surface pressure"))          # what two names claim belongs to neither

    def test_only_the_function_that_is_there_for_it_looks_an_equation_up(self):
        part = lambda name, call, rules, does="": {"name": name, "call": call, "takes": "", "gives": "", "does": does, "rules": rules}
        names = {"esat": {"what": "Saturation vapour pressure over water", "comes": "equation", "same": "none"}, "R": {"what": "gas constant", "comes": "constant", "same": "none"}}
        made = {"parts": [part("esat", "esat(T)", []), part("close", "close(p, T)", [1, 2]), part("main", "main()", [1, 2])], "statements": {"1": "The humidity is `h=1-vpd/esat(T)`.", "2": "`cf=p/(R*T)`"}, "names": names}
        self.assertEqual([J.wanting(made, p) for p in made["parts"]], [["Saturation vapour pressure over water equation"], ["gas constant"], []])
        self.assertIn("- esat: Saturation vapour pressure over water, which `esat(T)` works out", J.ruled(made, made["parts"][1], {}))
        made["parts"][0] |= {"name": "saturation_vapor_pressure", "call": "saturation_vapor_pressure(T)"}
        self.assertEqual([len(J.wanting(made, p)) for p in made["parts"]], [1, 1, 0])
        del made["parts"][0]                        # nobody is there for it, so whoever needs it looks it up
        self.assertEqual(J.wanting(made, made["parts"][0]), ["Saturation vapour pressure over water equation", "gas constant"])


    def test_whoever_has_to_choose_hears_which_version_holds_when(self):
        """A dose table for adults and children is no use if nobody passes on the age."""
        files = [["data/ward.json", "json, 2 entries\n    weight: 70\n    patients: \"children\"", 60]]
        made = {"statements": {"1": "For adults: `dose=5*w`.", "2": "For children: `dose=0.1*w*k`."}, "names": {},
                "parts": [{"name": "dosing", "call": "dosing(w, k, patients)", "takes": "", "gives": "dose", "does": "", "rules": [1, 2]}, {"name": "main", "call": "main()", "takes": "", "gives": "", "does": "", "rules": [1, 2]}]}
        self.assertEqual(J.values(files), {"patients": '"children"'})
        told = J.ruled(made, made["parts"][0], {"files": files})
        self.assertIn("Only one of these versions holds at a time, and `patients` says which: the one for `adults`, the one for `children`.", told)
        self.assertNotIn("Only one of these versions", J.ruled(made, made["parts"][1], {"files": files}))

    def test_a_function_that_nobody_has_defined_is_an_equation_to_be_found(self):
        out = self.names({"esat": ("saturation vapour pressure", "files", "vpd_Pa")})
        self.assertEqual((out["esat"]["comes"], out["esat"]["same"]), ("equation", "none"))

    def test_what_is_open_is_a_choice_between_what_is_really_there(self):
        out = self.names({"m": ("intercept", "formula", "start"), "b0": ("intercept", "formula", "start")})
        self.assertEqual({out[n]["comes"] for n in ("m", "b0")}, {"unclear"})
        out = self.names({"m": ("start", "files", "start"), "b0": ("start of it", "files", "start"), "h_s": ("slope", "files", "slope")})
        self.assertEqual([out[n]["comes"] for n in ("m", "b0", "h_s")], ["unclear", "unclear", "files"])              # two names in one formula are never the same thing
        out = self.names({"b0": ("start of it", "files", "start")}, calls={"m": ("start",) * 2})
        self.assertEqual((out["m"]["same"], out["b0"]["comes"]), ("start", "unclear"))
        self.assertEqual(J.unused(["t_air_K", "vpd_Pa", "V25", "slope"], ["V=v25*2", "h=1-vpd/esat(t)"]), ["t_air_K", "slope"])
        out = self.names({"m": ("intercept", "formula", "start"), "b0": ("intercept", "formula", "start")}, b0=("start", "start", "something else"))
        self.assertEqual((out["b0"]["same"], out["m"]["comes"]), ("start", "unclear"))

    def test_every_piece_is_run_before_the_next_one_is_written(self):
        one = "I fit a line through the origin.\n```python\nimport json\nimport pandas as pd\nt = pd.read_csv('data/spring.csv')\nk = float((t.force * t.x).sum() / (t.x ** 2).sum())\nprint('stiffness', k)\n```"
        two = "Now the files.\n```python\npd.DataFrame({'x': t.x, 'force': k * t.x}).to_csv('fit.csv', index=False)\njson.dump({'stiffness': k}, open('answer.json', 'w'))\nprint('written', len(t))\n```"
        self.speak(write=writer(one, two))
        view = self.work()
        seen = turns(self.voice)
        self.assertEqual((view["status"], len(seen)), ("delivered", 3))
        self.assertIn("It printed:\nstiffness 2.5\nStill to be done: fit.csv is missing; answer.json is missing.", seen[1])
        self.assertTrue(seen[2].split("It printed:\n")[-1].startswith("written 8\nEvery file is there"))
        self.assertEqual(self.made(view, "analysis.py").read_text().count("print("), 2)

    def test_what_is_still_missing_is_said_when_it_wants_to_finish_too_early(self):
        half = program().replace('    json.dump({"stiffness": k}, open("answer.json", "w"))\n', "")
        self.speak(write=writer(half, undone="The key is written.\n```python\nt = pd.read_csv('data/spring.csv')\njson.dump({'stiffness': float(fit(t))}, open('answer.json', 'w'))\n```"))
        view = self.work()
        self.assertIn("Not yet. answer.json is missing.", "".join(turns(self.voice)))
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_what_a_look_at_the_program_shows_is_pointed_out_once(self):
        self.speak(write=writer(program(extra="spare = 3")))
        self.assertEqual(self.work()["status"], "delivered")
        self.assertEqual("".join(turns(self.voice)[-1]).count("never used: spare"), 1)

    def test_a_function_written_anew_takes_the_place_of_the_old_one(self):
        self.speak(write=writer(program(k="1.0"), "The slope was wrong.\n```python\ndef fit(t):\n    return (t.force * t.x).sum() / (t.x ** 2).sum()\n```"))
        view = self.work()
        kept = self.made(view, "analysis.py").read_text()
        self.assertEqual((kept.count("def fit"), "return 1.0" in kept), (1, False))
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_a_long_dialogue_goes_on_from_where_things_stand(self):
        self.speak(write=[program(), "More.\n```python\nprint('a' * 900)\n```", "More.\n```python\nprint('b' * 900)\n```", "FINISHED"])
        with base.patch.object(J, "LONGEST", 4500):
            view = self.work()
        self.assertEqual(view["status"], "delivered")
        self.assertIn("The program so far:", turns(self.voice)[-1])
        self.assertNotIn("aaaaaaaa", turns(self.voice)[-1])

    def test_the_reader_sees_the_program_the_results_and_what_a_look_at_the_program_shows(self):
        self.speak(write=writer(program(extra="spare = 3")))
        self.work()
        told = next(t for part, t, _ in self.voice.heard if part == "review")
        self.assertIn("def fit(t):", told)
        self.assertIn("answer.json: JSON", told)
        self.assertIn("These values are set but never used: spare", told)

    def test_a_program_that_stops_is_mended_with_its_own_error_in_view(self):
        self.speak(write=writer(program(k="t.force.nothing()"), broken="The method does not exist.\n" + program()))
        view = self.work()
        self.assertEqual(view["status"], "delivered")
        self.assertIn("has no attribute 'nothing'", turns(self.voice)[1])
        self.assertNotIn("nothing", self.made(view, "analysis.py").read_text())
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_what_put_a_library_mistake_right_is_told_to_the_next_writer(self):
        self.speak(write=writer(program(k="t.force.nothing()"), broken="```python\ndef fit(t):\n    return (t.force * t.x).sum() / (t.x ** 2).sum()\n```"))
        self.work()
        self.voice.heard.clear()
        self.work(BRIEF + " This is another spring.")
        first = self.told("part")
        self.assertIn("What worked:", first)
        self.assertIn("t.force.nothing()", first)

    def test_a_missing_file_or_column_is_noticed_by_measuring_and_put_right(self):
        poor = program().replace('{"x": t.x, "force": k * t.x}', '{"x": t.x}')
        self.speak(write=writer(poor, undone="The column was missing.\n" + program()))
        view = self.work(wait=90)
        self.assertEqual(view["status"], "delivered")
        self.assertIn("Not yet. fit.csv lacks the columns force.", "".join(turns(self.voice)))
        self.assertIn("force", self.made(view, "fit.csv").read_text().split("\n")[0])

    def test_a_change_that_makes_it_worse_is_taken_back(self):
        worse = "I change the law.\n```python\ndef fit(t):\n    return 7.0\n```"
        self.speak(write=writer(program(), better=worse, went="FINISHED"), review=lambda told: judged("only one law was tried", better="try another law", sound=False, helped=False if "<change>" in told else None))
        view = self.work(wait=90)
        self.assertEqual(view["status"], "delivered")
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)
        told = [t for part, t, _ in self.voice.heard if part == "review"]
        self.assertIn("+    return 7.0", told[1])
        self.assertIn("stiffness 2.5", told[1].split("<before>")[1])
        self.assertIn("try another law: the results were better before", told[2])

    def test_what_the_reader_doubts_and_the_writer_does_not_see_stands_in_the_answer(self):
        self.speak(write=writer(program(k="3.0")), review=judged(verdict="The line misses the measurements.", sound=False))
        view = self.work()
        self.assertEqual(view["status"], "delivered")
        self.assertIn("The line misses the measurements.", view["note"])
        self.assertEqual(self.voice.count("review"), 1)
        self.assertLess(view["confidence"], 0.5)

    def test_when_the_time_is_up_the_best_version_is_handed_over(self):
        self.speak(write=writer(program(), better=lambda told, stop: stop.wait(120) and program() or program()), review=judged("could be finer", better="make it finer", sound=False))
        with base.patch.object(J, "CLOSING", 6.0), base.patch.object(J, "LATE", 1.0):
            view = self.work(wait=5, within=40)
            view = self.mind.follow(view["id"], 60)
        self.assertEqual(view["status"], "delivered")
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)

    def test_it_says_so_when_no_program_ran(self):
        self.speak(write=writer(program(k="t.force.nothing()"), broken=program(k="t.force.nothing()")))
        view = self.work(wait=120)
        self.assertEqual((view["status"], view["files"] and [f["name"] for f in view["files"]]), ("delivered", ["analysis.py"]))
        self.assertIn("I could not do this", view["answer"])
        self.assertLess(view["confidence"], 0.1)

    def test_being_told_that_it_is_wrong_leads_to_another_version(self):
        view = self.work()
        self.speak(write=writer(program(), better=lambda told, stop: program(k="2.0 * (t.force * t.x).sum() / (t.x ** 2).sum()") if "twice as stiff" in told else "FINISHED"), report="It is 5.")
        view = self.mind.report(view["id"], False, remark="The spring is twice as stiff, since the scale showed half of the force.")
        view = self.mind.follow(view["id"], 60)
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 5.0)

    def test_looking_things_up_is_left_out_once_it_has_mostly_brought_nothing(self):
        self.library(("Something else", "Nothing about it."))
        self.speak(plan={**PLANNED, "look": ["Hooke's law", "linear regression"]}, sources={"found": False, "finding": "", "source": 0, "answer": "", "search": ""})
        tried = [len(self.trail(self.work(BRIEF + f" Spring number {i}."), "look up")) for i in range(4)]
        self.assertEqual((tried[0], tried[-1]), (2, 0))

    def test_what_the_sources_say_about_the_method_reaches_whoever_writes_the_program(self):
        self.library(("Hooke's law", "The force of a spring is proportional to its extension, and the factor between them is its stiffness."))
        self.speak(plan={**PLANNED, "look": ["Hooke's law"]}, sources={"found": True, "finding": "The force is proportional to the extension, and the factor is the stiffness.", "source": 1, "answer": "", "search": ""})
        view = self.work()
        self.assertEqual([f["status"] for f in self.trail(view, "look up")], ["found"])
        self.assertIn("“The force of a spring is proportional to its extension, and the factor between them is its stiffness.”", next(t for part, t, _ in self.voice.heard if part == "write"))

    def test_a_question_about_a_file_needs_no_file_in_return(self):
        self.speak(plan={**PLANNED, "deliver": []}, write=writer('```python\nimport pandas as pd\ndef main():\n    print("sum of forces", pd.read_csv("data/spring.csv").force.sum())\nmain()\n```'), report="The forces add up to 90.")
        view = self.work("What do the forces in this table add up to?")
        self.assertEqual((view["status"], view["answer"]), ("delivered", "The forces add up to 90."))
        self.assertIn("sum of forces 90.0", next(t for part, t, _ in self.voice.heard if part == "report"))
        self.assertEqual(self.voice.count("outline"), 0)

    def test_the_work_goes_on_after_a_restart(self):
        self.speak(review=lambda told, stop: stop.wait(60) or judged())
        view = self.work(wait=0, within=300)
        end = base.time.time() + 40
        while base.time.time() < end and "version" not in [s["how"] for s in self.mind.view(view["id"])["steps"]]:
            base.time.sleep(0.1)
        self.mind.close()
        self.speak(review=judged())
        self.mind = base.Mind(self.project, crew=self.crew, idle=self.study)
        again = self.mind.follow(view["id"], 60)
        self.assertEqual(again["status"], "delivered")
        self.assertEqual(len([s for s in again["steps"] if s["how"] == "version"]), 1)


class Door(base.Talk):
    """Files through eic.request."""

    def test_names_that_lead_out_of_the_folder_are_refused(self):
        for name in ("../x.csv", "/etc/passwd", "a/../../b.csv", ".hidden", "data/../../x"):
            with self.assertRaises(ValueError):
                pathway.File(name=name, base64="")
        self.assertEqual(pathway.File(name="data/day/a.csv", base64="").name, "day/a.csv")

    def test_what_is_no_base64_is_refused(self):
        with self.assertRaises(ValueError):
            pathway.File(name="a.csv", base64="not base64!")

    def test_two_files_with_one_name_are_refused(self):
        one = {"name": "a.csv", "base64": base64.b64encode(b"x").decode()}
        with self.assertRaises(ValueError):
            pathway.Request(request="Add this up.", files=[one, one])

    def test_only_what_was_made_can_be_fetched(self):
        self.mind.thinking.lay_out("0" * 32, [("a.csv", b"x\n1\n")])
        work = self.mind.thinking.projects.folder("0" * 32) / "work"
        work.mkdir()
        (work / "b.csv").write_text("y")
        for name in ("../data/a.csv", "../../../state.sqlite3", "data/a.csv", "missing.csv", "", "/etc/passwd"):
            self.assertIsNone(self.mind.thinking.piece("0" * 32, name))
        self.assertEqual(self.mind.thinking.piece("0" * 32, "b.csv").read_text(), "y")


class Rooms(unittest.TestCase):
    """A program that works with files gets one folder, and nothing else."""

    @classmethod
    def setUpClass(cls):
        cls.home = base.tempfile.TemporaryDirectory()
        cls.folder = Path(cls.home.name) / "one"
        (cls.folder / "data").mkdir(parents=True)
        (cls.folder / "data" / "a.csv").write_text("x,y\n1,2\n")
        (Path(cls.home.name) / "secret.txt").write_text("secret")

    @classmethod
    def tearDownClass(cls):
        cls.home.cleanup()

    def run_it(self, source, seconds=20):
        return P.run(source, folder=self.folder, seconds=seconds)

    def test_it_reads_its_data_and_writes_its_results(self):
        out = self.run_it("import os\nimport pandas as pd\nos.makedirs('results', exist_ok=True)\npd.read_csv('data/a.csv').to_csv('results/b.csv', index=False)\nprint(open('results/b.csv').read())")
        self.assertEqual((out["ok"], out["out"].split()), (True, ["x,y", "1,2"]))

    def test_it_can_draw(self):
        out = self.run_it("import os\nimport matplotlib.pyplot as plt\nplt.plot([1, 2], [3, 4])\nplt.title('a')\nplt.savefig('p.png')\nprint(os.path.getsize('p.png') > 1000)", 60)
        self.assertEqual((out["ok"], out["out"].strip()), (True, "True"), out)

    def test_everything_else_is_closed_to_it(self):
        for what in ("print(open('../../secret.txt').read())", "print(open('/etc/passwd').read())", "open('data/a.csv', 'w').write('x')", "open('../x', 'w').write('x')", "import os\nos.remove('data/a.csv')", "import os\nprint(os.listdir('..'))",
                     "import os\nos.symlink('/etc/passwd', 'p')", "import os\nprint(os.system('id'))", "import os\nprint(os.popen('id').read())", "import os\nos.kill(1, 9)", "__import__('socket').create_connection(('127.0.0.1', 80), 1)",
                     "__import__('ctypes').CDLL(None).system(b'id')", "import numpy as np\nprint(np.fromfile('/etc/passwd', dtype='u1'))"):
            with self.subTest(what=what):
                self.assertFalse(self.run_it(what)["ok"], what)
        self.assertEqual((self.folder / "data" / "a.csv").read_text(), "x,y\n1,2\n")

    @unittest.skipUnless(sys.platform.startswith("linux"), "Only Linux has this second fence")
    def test_the_kernel_holds_it_there_even_if_the_first_guard_were_gone(self):
        with base.patch.object(P, "INSIDE", P.INSIDE.replace("def guard(event, args):", "def guard(event, args):\n    return")):
            for what in ("print(open('../../secret.txt').read())", "print(open('/etc/passwd').read())", "open('data/a.csv', 'w').write('x')", "open('../x', 'w').write('x')"):
                with self.subTest(what=what):
                    self.assertFalse(self.run_it(what)["ok"], what)

    def test_a_program_without_files_still_has_none(self):
        self.assertFalse(P.run("print(open('a.csv').read())")["ok"])

    def test_it_is_told_the_line_where_it_stopped(self):
        out = self.run_it("import numpy as np\ndef f(a):\n    return a['nothing']\nprint('before')\nf({'b': 1})")
        self.assertEqual((out["ok"], out["out"]), (False, "before\n"))
        self.assertIn("line 3: return a['nothing']", out["error"])


class Pieces(unittest.TestCase):
    """The parts that need no model."""

    def look(self, source, text="Use 2.75 as the exponent."):
        return J.looked_over(source, {"text": text, "files": [["data/p.json", "JSON:\n  slope: 7.567\n  rows: 120\n  exponent: 2.75", []]]})

    def test_a_reply_is_over_when_a_program_hands_over_everything(self):
        """Whoever thinks aloud writes pieces before it, and after it would only say the same once more."""
        over = J.whole({"deliver": [{"file": "analysis.py"}, {"file": "fit.csv"}, {"file": "out/answer.json"}]}, "analysis.py")
        said = "It has to stand in one ```python block. A first try:\n```python\nimport json\n```\nNow the whole:\n```python\nimport json\nopen('fit.csv', 'w').write('')\njson.dump({}, open('out/answer.json', 'w'))\n"
        self.assertEqual([over(said[:said.index("Now the whole")]), over(said), over(said + "```")], [False, False, True])
        self.assertTrue(J.fenced(said + "```\nAnd so on.").endswith("open('out/answer.json', 'w'))"))
        self.assertFalse(over(said + "print(\n```"))

    def test_what_a_reader_says_is_taken_apart(self):
        self.assertEqual(J.opinion(judged("fit() divides by x, and has to divide by x ** 2", "answer.json holds text\n  instead of a number", better="Fit an offset as well.", verdict="Not far.", sound=False, helped=False)),
                         {"faults": ["fit() divides by x, and has to divide by x ** 2", "answer.json holds text instead of a number"], "change": "Fit an offset as well.", "verdict": "Not far.", "sound": False, "worse": True})
        self.assertEqual(J.opinion("**FAULTS:**\n- none\n**BETTER:** none.\n**VERDICT:** Good.\n**SOUND:** yes"), {"faults": [], "change": "", "verdict": "Good.", "sound": True, "worse": False})
        self.assertFalse(J.opinion("It looks good to me.")["sound"])

    def test_names_that_nobody_gave_a_value_are_found_without_running(self):
        self.assertEqual(self.look("def f(a):\n    return a + b + c\nprint(f(1))")[0], ["b (line 2)", "c (line 2)"])

    def test_signs_of_something_left_open_or_copied_are_seen(self):
        told = " ".join(self.look("k = 7.567\nunused = 2\nn = 120\ne = 2.75\nh = 1.0  # placeholder\nprint(k, n, e, h)")[1])
        self.assertIn("never used: unused", told)
        self.assertIn("instead of being read: 7.567", told)
        self.assertIn("line 5: h = 1.0  # placeholder", told)
        self.assertNotIn("120", told)
        self.assertNotIn("2.75", told)
        self.assertEqual(self.look("import json\nprint(json.dumps(3))"), ([], []))

    PIECES = ["import json\nLIMIT = 3\ndef a():\n    return 1", "def b():\n    return 2", "print(a() + b() * LIMIT)"]

    def said(self, *pieces):
        return P.run("\n".join(pieces))["out"].split()

    def test_a_function_written_anew_stands_where_the_old_one_stood(self):
        now = J.placed(self.PIECES, "def b():\n    return 5")
        self.assertEqual((len(now), self.said(*now)), (3, ["16"]))

    def test_what_is_new_comes_last(self):
        now = J.placed(self.PIECES, "def a():\n    return 2\nprint('more')")
        self.assertEqual((len(now), self.said(*now)), (4, ["8", "more"]))

    def test_a_piece_that_is_written_again_with_small_changes_takes_its_own_place(self):
        long = "x = 1\ny = 2\nz = 3\nprint(x + y + z)"
        self.assertEqual(J.placed([long, "print(z)"], long.replace("3", "4")), [long.replace("3", "4"), "print(z)"])

    OLD = "import json\nLIMIT = 3\n\ndef a():\n    return 1\n\ndef b():\n    return 2\n\ndef c():\n    return 0\n\ndef main():\n    print(a() + b() * LIMIT + c())\n\nif __name__ == '__main__':\n    main()"

    def test_new_functions_imports_and_constants_come_where_old_functions_can_use_them(self):
        now = J.placed([self.OLD], "import math\nLIMIT = 4\nMORE = 0.5\n\ndef d():\n    return math.floor(2 + MORE)\n\ndef a():\n    return d()\n\nif __name__ == '__main__':\n    main()")
        self.assertEqual((len(now), self.said(*now)), (1, ["10"]))

    def test_a_whole_program_takes_the_place_of_the_old_one(self):
        new = "def main():\n    print('new', a())\n\ndef a():\n    return 7\n\ndef b():\n    return 8\n\nmain()"
        self.assertEqual(J.placed([self.OLD], new), [new])

    def test_a_long_function_takes_its_own_place_and_not_that_of_the_whole_program(self):
        """It makes up most of the lines. Once the rest was gone with the old one, nothing called it any more, and the program printed nothing."""
        long = "def a(x):\n" + "\n".join(f"    x += {i}" for i in range(40)) + "\n    return x"
        rest = "\n\ndef main():\n    print(a(1))\n\nif __name__ == '__main__':\n    main()"
        now, = J.placed([long + rest], long.replace("x += 7", "x += 8"))
        self.assertEqual(now, long.replace("x += 7", "x += 8") + rest)
        self.assertEqual(J.placed([long + rest], long.replace("x += 7", "x += 8") + rest), [now])

    def test_a_piece_that_cannot_be_read_is_put_last_so_that_its_fault_is_reported(self):
        self.assertEqual(J.placed(["x = 1"], "y = ("), ["x = 1", "y = ("])
        self.assertEqual(J.placed(["x = 1", "y = ("], "y = 2"), ["x = 1", "y = 2"])        # what nobody can read does not stand in the way of its correction

    def test_the_files_asked_for_are_read_from_the_request(self):
        text = "Use data/a.csv and forcing.csv. Write `results/x.csv`, figures/p.png and analysis.py, but not https://example.org/y.csv."
        self.assertEqual(J.wanted(text, ["forcing.csv"]), ["results/x.csv", "figures/p.png"])
        self.assertEqual(J.called(text), "analysis.py")
        self.assertEqual(J.called("Keep the program as `src/solve.py`."), "src/solve.py")

    def test_long_findings_are_shortened_and_short_ones_kept(self):
        told = J.told([["a", "x" * 5000, []], ["b", "short", []]], 1000)
        self.assertIn("b: short", told)
        self.assertLess(len(told), 1100)

    def test_two_orders_in_one_line_are_two_statements_and_a_formula_stays_whole(self):
        text = "- apply `n` and `b` to the capacity, but do not scale the intercept by `b`; take the leaf as warm as the air and the humidity as `max(1-v/e, 0.25)`.\n- use `f(a; bcdefghijklmnopqrst; uvw)` as it stands, and nothing else (that is; not even the other)."
        self.assertEqual(list(J.statements(text)[1].values()), ["- apply `n` and `b` to the capacity, but do not scale the intercept by `b`;", "take the leaf as warm as the air and the humidity as `max(1-v/e, 0.25)`.", text.split("\n")[1]])

    def test_whoever_takes_the_work_apart_is_told_what_each_formula_needs_and_what_has_to_be_solved_together(self):
        told = J.ordered("Take `c=p/(8.3*T)` and the capacity `V=V25*2^T`.\n- With `A=V*C-r` close it as `C=c0-w*A_mol/c`.\n- The total is `t=A*area`, and the share `max(1-t/9, k)`.", {"A_mol": {"same": "A"}, "w": {"same": "none"}})
        self.assertIn("- [3] what `max(1-t/9, k)` gives, from t, k\n- [1] c, V, from p, T, V25\n- [3] t, from A, area\nThese depend on each other in a circle", told)
        self.assertTrue(told.endswith("- [2] A, C, from V, r, c0, w, A_mol, c\n</order>"), told)
        self.assertNotIn("circle", J.ordered("`k=spec[\"k\"]`, `n=spec[\"n\"]`, `a=k*n`, `b=a/k`, `c=b+1`.", {}))               # where something stands is no formula for it
        self.assertEqual(J.ordered("The law is `force=k*x`.", {}), "")

    def test_a_large_change_teaches_nothing_about_a_library(self):
        self.assertIsNone(J.changed("a\nb\nc\nd\ne", "1\n2\n3\n4\n5\n6\n7\n8"))
        self.assertEqual(J.changed("x = np.trapz(y)\nz = 1", "x = np.trapezoid(y)\nz = 1"), ("x = np.trapz(y)", "x = np.trapezoid(y)"))


if __name__ == "__main__":
    unittest.main()
