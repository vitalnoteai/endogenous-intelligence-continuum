"""Whole pieces of work, seen from the person's side: a goal and files come in, files and an account of them come back.

The controller, the state, the sealed room and the door are the real ones. Only the language model is a stand-in whose replies
are written down in each test.
"""
import ast
import base64
import csv
import json
import sys
import unittest
from pathlib import Path

from bridge.eic import pathway, program as P, projects as J, thoughts as T
from tests import test_eic_thinking as base

base.PARTS.update({"plan": J.PLAN, "outline": J.OUTLINE, "places": J.PLACES, "formulas": J.READ[:52], "names": J.NAMES[:44], "part": J.PART[:31], "split": J.DIVIDE[:25], "decide": J.DECIDE[:34], "review": J.REVIEW, "report": J.REPORT, "write": J.WRITE})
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


TURNS = {"went": "\nIt printed:\n", "broken": "\nIt stopped: ", "undone": "\nNot yet. ", "once": "Look at this once more", "nothing": "There was no piece of the program", "better": "The program ran through. Somebody"}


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
    return {"outline": {"method": "A line through the origin.", "parts": [{"call": f"{name}({args})", "takes": "", "gives": "the result", "does": "its part", "rules": list(rules[min(i, len(rules) - 1)])} for i, (name, args) in enumerate(calls.items())]}, "formulas": {"1": "The force of the spring."}, "names": {"stiffness": dict(zip(("what", "comes", "same"), stiffness))}, "part": part}


def turns(voice):
    """What whoever writes the program was told, turn by turn."""
    return [t for part, t, _ in voice.heard if part == "write"]


def judged(*faults, better="none", verdict="The line explains every measurement.", sound=True, helped=None):
    """What a reader says about the work."""
    return "FAULTS:\n" + "\n".join(f"- {f}" for f in faults or ("none",)) + f"\nBETTER: {better}\nVERDICT: {verdict}\nSOUND: {'yes' if sound else 'no'}" + ("" if helped is None else f"\nHELPED: {'yes' if helped else 'no'}")


class Works(base.Talk):
    """The person hands over a goal and files."""

    def speak(self, **says):
        if first := getattr(says.get("write"), "first", None) or not hasattr(self, "voice") and program():
            says = {**parted(first), **says}
        super().speak(**{**({} if hasattr(self, "voice") else {"plan": PLANNED, "write": writer(program()), "review": judged(), "report": "The spring has a stiffness of 2.5."}), **says})

    def work(self, text=BRIEF, wait=60, files=(("spring.csv", ROWS.encode()),), **more):
        return self.mind.ask(text, wait=wait, files=files, **more)

    def made(self, view, name):
        return self.mind.thinking.piece(view["id"], name)

    def test_a_goal_and_data_come_back_as_files_and_an_account(self):
        view = self.work()
        self.assertEqual((view["status"], view["answer"]), ("delivered", "The spring has a stiffness of 2.5."))
        self.assertEqual([f["name"] for f in view["files"]], ["analysis.py", "answer.json", "fit.csv"])
        self.assertAlmostEqual(json.loads(self.made(view, "answer.json").read_text())["stiffness"], 2.5)
        self.assertEqual(len(list(csv.reader(self.made(view, "fit.csv").open()))), 9)

    def test_what_the_files_hold_is_measured_before_anything_is_planned(self):
        view = self.work()
        self.assertEqual([s["how"] for s in view["steps"]], ["survey", "understanding", "outline", "part", "part", "part", "version", "check", "draft"])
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
        self.assertEqual(ruled[0], "- The law is `force=stiffness*x`.")
        self.assertTrue(ruled[-1].startswith("- Hand over `fit.csv` with the columns `x`, `force`"))

    def test_a_rule_that_belongs_to_nobody_gets_an_owner(self):
        self.speak(**{**parted(program(), rules=((), (4,))), "places": {"places": [{"statement": 3, "function": "fit"}]}})
        self.work()
        self.assertIn("[3] The law is `force=stiffness*x`.", self.told("places"))
        self.assertIn("word for word from the request:\n- The law is `force=stiffness*x`.", self.told("part"))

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
        self.assertIn("It gives:\nstiffness 2.5\nCan these numbers be true", seen[2])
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

    # ---- what the names in the formulas stand for

    TEXT = "Take the relative humidity as `max(1-vpd/esat(T), 0.25)`. Close the chain with `gs=m*A_mol*h_s/cs*p+b0`."
    HELD = [["data/air.csv", "table with 9 rows and 5 columns:\n  t_air_K: from 280 to 290\n  vpd_Pa: from 1 to 8\n  slope: all 7\n  start: all 1\n  p_pa: all 9", []]]
    READ = {"1": "This is the relative humidity at the surface.", "2": "The conductance of the leaf."}

    def names(self, *replies):
        class Says:
            heard = []

            def say(self, told, form, *a, **k):
                if "1" in form["properties"]:
                    return Works.READ
                self.heard.append(told[-1]["content"])
                given = replies[min(len(self.heard), len(replies)) - 1]
                return {n: dict(zip(("what", "comes", "same"), given.get(n, ("a unit", "word", "none")))) for n in form["properties"]}
        self.asked = Says()
        return J.glossary(self.asked, {"text": self.TEXT, "need": {}, "files": self.HELD}, {"deliver": [], "rules": []}, None)

    def test_only_what_comes_back_the_same_twice_is_certain(self):
        first = {"T": ("air temperature", "files", "t_air_K"), "m": ("slope", "formula", "slope"), "b0": ("start", "formula", "start"), "A_mol": ("density of air", "formula", "p_pa"), "cs": ("surface pressure", "formula", "none")}
        out = self.names(first, {**first, "A_mol": ("uptake of carbon", "formula", "h")})
        self.assertEqual({n: x["same"] for n, x in out.items() if n in first}, {"T": "t_air_K", "m": "slope", "b0": "start", "A_mol": "none", "cs": "none"})
        told = J.explained(out)
        self.assertIn("- m: slope, which is slope", told)
        self.assertIn("- A_mol: density of air or uptake of carbon, which is not certain, so go by the words of the request", told)
        self.assertIn("- `gs=m*A_mol*h_s/cs*p+b0`: The conductance of the leaf.", self.asked.heard[0])

    def test_a_result_without_a_name_goes_to_the_name_that_was_read_as_just_that(self):
        out = self.names({"h_s": ("Relative humidity at the surface", "formula", "vpd_Pa"), "m": ("slope", "formula", "slope")})
        self.assertIn("- h_s: Relative humidity at the surface, what `max(1-vpd/esat(T), 0.25)` gives, the request says how it is worked out", J.explained(out))
        self.assertEqual(out["m"]["same"], "slope")

    def test_only_the_function_that_is_there_for_it_looks_an_equation_up(self):
        part = lambda name, call, rules, does="": {"name": name, "call": call, "takes": "", "gives": "", "does": does, "rules": rules}
        names = {"esat": {"what": "Saturation vapour pressure over water", "comes": "equation", "same": "none"}, "R": {"what": "gas constant", "comes": "constant", "same": "none"}}
        made = {"parts": [part("esat", "esat(T)", []), part("close", "close(p, T)", [1, 2]), part("main", "main()", [1, 2])], "statements": {"1": "The humidity is `h=1-vpd/esat(T)`.", "2": "`cf=p/(R*T)`"}, "names": names}
        self.assertEqual([J.wanting(made, p) for p in made["parts"]], [["Saturation vapour pressure over water equation"], ["gas constant"], []])
        self.assertIn("- esat: Saturation vapour pressure over water, which `esat(T)` works out", J.ruled(made, made["parts"][1]))
        made["parts"][0] |= {"name": "saturation_vapor_pressure", "call": "saturation_vapor_pressure(T)"}
        self.assertEqual([len(J.wanting(made, p)) for p in made["parts"]], [1, 1, 0])
        del made["parts"][0]                        # nobody is there for it, so whoever needs it looks it up
        self.assertEqual(J.wanting(made, made["parts"][0]), ["Saturation vapour pressure over water equation", "gas constant"])

    def test_a_function_that_nobody_has_defined_is_an_equation_to_be_found(self):
        out = self.names({"esat": ("saturation vapour pressure", "files", "vpd_Pa")})
        self.assertEqual((out["esat"]["comes"], out["esat"]["same"]), ("equation", "none"))

    def test_two_names_in_one_formula_cannot_be_the_same_thing(self):
        out = self.names({"m": ("intercept", "formula", "start"), "b0": ("intercept", "formula", "start")})
        self.assertEqual({out[n]["comes"] for n in ("m", "b0")}, {"unclear"})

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
        self.speak(plan={**PLANNED, "look": ["Hooke's law", "linear regression"]}, read={"found": False, "finding": "", "source": 0, "answer": "", "search": ""})
        tried = [len(self.trail(self.work(BRIEF + f" Spring number {i}."), "look up")) for i in range(4)]
        self.assertEqual((tried[0], tried[-1]), (2, 0))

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

    def test_a_piece_that_cannot_be_read_is_put_last_so_that_its_fault_is_reported(self):
        self.assertEqual(J.placed(["x = 1"], "y = ("), ["x = 1", "y = ("])

    def test_the_files_asked_for_are_read_from_the_request(self):
        text = "Use data/a.csv and forcing.csv. Write `results/x.csv`, figures/p.png and analysis.py, but not https://example.org/y.csv."
        self.assertEqual(J.wanted(text, ["forcing.csv"]), ["results/x.csv", "figures/p.png"])
        self.assertEqual(J.called(text), "analysis.py")
        self.assertEqual(J.called("Keep the program as `src/solve.py`."), "src/solve.py")

    def test_long_findings_are_shortened_and_short_ones_kept(self):
        told = J.told([["a", "x" * 5000, []], ["b", "short", []]], 1000)
        self.assertIn("b: short", told)
        self.assertLess(len(told), 1100)

    def test_a_large_change_teaches_nothing_about_a_library(self):
        self.assertIsNone(J.changed("a\nb\nc\nd\ne", "1\n2\n3\n4\n5\n6\n7\n8"))
        self.assertEqual(J.changed("x = np.trapz(y)\nz = 1", "x = np.trapezoid(y)\nz = 1"), ("x = np.trapz(y)", "x = np.trapezoid(y)"))


if __name__ == "__main__":
    unittest.main()
