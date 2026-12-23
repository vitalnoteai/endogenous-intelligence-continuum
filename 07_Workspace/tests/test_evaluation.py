"""The program that judges EIC, judged itself.

EIC is replaced here by stand-ins whose ability is known exactly. The runner must report just that
ability, give nothing away before it has asked, and count every failure against EIC. The analysis
must find effects that are there and, no more often than chance allows, effects that are not. Several
stand-ins look able without being so. An independent review of this evaluation supplied them.
"""
import argparse
import gzip
import json
import os
import random
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import analyse  # noqa: E402
import assurance  # noqa: E402
import evaluate  # noqa: E402
import figure  # noqa: E402
import seed as seeds  # noqa: E402
from bridge.eic.values import pack  # noqa: E402
from bridge.registry import SKILLS  # noqa: E402

from tests import test_eic_evidence as hand  # noqa: E402

RUNNING = {"code": "the code", "workers": 3, "study seconds": 600}


class Sheet:
    """Tasks with known answers, scored the way reasoning-gym does it."""

    @staticmethod
    def score_answer(answer, row):
        return float(answer == row["answer"])


class Stand:
    """Something that talks like EIC and is right in a known share of cases, more often once it has been told of errors."""

    def __init__(self, before, after=None, needs=8, breaks=None):
        self.before, self.after, self.needs, self.breaks = before, before if after is None else after, needs, breaks
        self.shown, self.told, self.asked, self.log, self.first = 0, 0, {}, [], True

    def view(self, rid, **more):
        return {"id": rid, "status": "delivered", "answer": None, "question": None, "guess": None, "gap": None, "wanted": None, "confidence": 0.9, "verified": True,
                "basis": {"method": "known"}, **more}

    def skill(self, text):
        return self.after if self.told else self.before

    def post(self, url, body, timeout, skill="eic.request"):
        SKILLS[skill].inputs.model_validate(body)       # whatever EIC would refuse, its stand-ins refuse
        if skill == "eic.state":
            return {"started from": "none", "requests": {"open": 0}, "examples": 0, "running": RUNNING}
        self.log.append(body)
        if self.breaks is not None and len(self.log) > self.breaks:
            raise RuntimeError("500: broken")
        if "outcome" in body:
            self.told += not body["outcome"]["correct"]
            return self.view(body["regarding"], status="refuted")
        rid = body.get("regarding") or f"{len(self.log):032x}"
        text = self.asked.setdefault(rid, body.get("request"))
        self.shown += len(body.get("examples", ()))
        if self.shown < self.needs:
            return self.view(rid, status="waiting", question="Show me some.", wanted={"examples": 6}, gap="knowledge")
        number = int(text.split()[1])
        return self.view(rid, answer=str(2 * number) if random.Random(number).random() < self.skill(text) else "no idea")


class Slow(Stand):
    """It ignores what it is told and does better on any question it has met before, because it had time to think."""

    def __init__(self, before, later):
        super().__init__(before)
        self.later, self.met = later, {}

    def skill(self, text):
        self.met[text] = self.met.get(text, 0) + 1
        return self.later if self.met[text] > 1 else self.before


def rows(family, count, seed):
    return Sheet, [{"question": f"Double {n} please", "answer": str(2 * n)} for n in random.Random(seed).sample(range(10 ** 6), count)]


def run(stand, seed=3, **more):
    a = argparse.Namespace(url="", project="p", examples=24, fresh=20, seconds=5, quick=0, reflect=0, seed=seed, outcomes=True, show=0, **more)
    with patch.object(evaluate, "post", stand.post), patch.object(evaluate, "tasks", rows), patch("builtins.print"):
        return evaluate.session("doubling", a)


class Runner(unittest.TestCase):
    def test_it_reports_the_ability_that_is_there(self):
        self.assertEqual(run(Stand(1.0))["fresh"]["right"], 20)
        self.assertEqual(run(Stand(0.0))["fresh"]["right"], 0)
        half = run(Stand(0.5))
        self.assertEqual(half["fresh"]["right"], sum(r[0] for r in half["fresh"]["answers"]))
        self.assertTrue(4 <= half["fresh"]["right"] <= 16)
        self.assertEqual((half["examples"], half["questions"][0]["asked for"]), (12, 6))      # six at a time, until eight were enough
        self.assertFalse(half["pushed"])
        self.assertTrue(run(Stand(1.0, needs=99))["pushed"])

    def test_one_request_it_cannot_answer_does_not_cost_it_the_others(self):
        """It has a method, but not for the request it was first asked. The new ones are asked all the same. If it has nothing for them either, two are enough to know."""
        class Stumped(Stand):
            silent = 1

            def view(self, rid, **more):
                if "answer" in more and list(self.asked).index(rid) < self.silent:
                    more = {"status": "waiting", "question": "I find nothing that fits yours."}
                return super().view(rid, **more)
        stand = Stumped(1.0)
        once = run(stand)
        self.assertEqual((once["delivered"], once["fresh"]["right"], once["fresh"]["asked"], once["told"]), (False, 20, 20, 20))
        stand = Stumped(1.0)
        stand.silent = 99
        never = run(stand)
        self.assertEqual((never["delivered"], never["fresh"], never["told"], len(stand.asked)), (False, None, 0, 3))

    def test_what_is_still_to_be_judged_is_never_given_away(self):
        stand = Stand(0.4, 0.9)
        result = run(stand)
        _, tasks = rows("", 1 + 24 + 40 + 12, 3)
        first, second = ({r["question"] for r in tasks[a:b]} for a, b in ((25, 45), (45, 65)))
        shown, answered, order = set(), set(), []
        for body in stand.log:
            shown |= {e["request"] for e in body.get("examples", ())}
            if "outcome" in body:
                answered.add(stand.asked[body["regarding"]])
            elif body.get("request") in second:
                order.append((body["request"], len(answered)))
        self.assertFalse(shown & (first | second))                  # no example is ever a request it is judged on
        self.assertEqual(answered, first)                           # it is told about the first set, never about the second
        self.assertEqual([q for q, _ in order[:20]] * 3, [q for q, _ in order])
        self.assertEqual([{n for _, n in order[i:i + 20]} for i in (0, 20, 40)], [{0}, {0}, {20}])
        self.assertEqual(result["alone"]["right"], result["before"]["right"])
        self.assertGreater(result["after"]["right"], result["alone"]["right"])

    def test_being_told_is_compared_with_as_much_time_alone_after_a_run_in(self):
        """Work under way when the first answers were given would otherwise count as what time alone does, and hide what being told does."""
        stand, order = Stand(0.4, 0.9), []
        with patch.object(evaluate.time, "sleep", lambda s: stand.log.append({"slept": s})):
            run(stand)
        for body in stand.log[2:]:
            step = "alone" if "slept" in body else "told" if "outcome" in body else "asked"
            order += [step] if order[-1:] != [step] else []
        self.assertEqual(order, ["asked", "alone", "asked", "alone", "asked", "told", "alone", "asked"])

    def test_right_answers_are_reported_as_well_as_wrong_ones(self):
        """Told only of mistakes, EIC would learn to trust itself less than it deserves."""
        for skill in (1.0, 0.5):
            stand = Stand(skill)
            result = run(stand)
            told = [b["outcome"] for b in stand.log if "outcome" in b]
            self.assertEqual((len(told), result["told"], sum(o["correct"] for o in told)), (20, 20, result["fresh"]["right"]))

    def test_every_failure_counts_against_it(self):
        for broken in (run(Stand(1.0, breaks=0)), run(Stand(1.0, breaks=9)), run(Stand(1.0, needs=99))):
            self.assertIsNone(broken["fresh"])
            self.assertEqual(analyse.share(broken), 0)
        self.assertIn("broken", run(Stand(1.0, breaks=9))["error"])

    def test_a_session_that_breaks_off_has_a_yardstick_as_well(self):
        """Without one, copying would have scored nothing just where EIC failed, and the comparison would have gone easy on it."""
        same = lambda *_: (Sheet, [{"question": f"Is lamp {n} on?", "answer": "yes"} for n in range(77)])
        for breaks in (0, 1, None):
            with patch.object(evaluate, "post", Stand(0.0, breaks=breaks).post), patch.object(evaluate, "tasks", same), patch("builtins.print"):
                out = evaluate.session("lamps", argparse.Namespace(url="", project="p", examples=24, fresh=20, seconds=5, quick=0, reflect=0, seed=3, outcomes=False, show=0))
            self.assertEqual((bool(out["error"]), out["copying"], out["commonest"]), (True, 1.0, 1.0))

    def test_an_interrupted_evaluation_keeps_what_it_had_and_repeats_nothing(self):
        names, made, left = [f"k{i}" for i in range(8)], [], []
        with TemporaryDirectory() as folder:
            out = Path(folder) / "trained.json"

            def tasks(family, *rest):
                made.append(family)
                if len(made) == 6:
                    left.append(out.read_text())                    # what a power cut in the sixth session would leave
                return rows(family, *rest)

            def start(*more):
                with patch.object(evaluate, "post", lambda *a, **k: Stand(1.0, needs=0).post(*a, **k)), patch.object(evaluate, "tasks", tasks), patch("builtins.print"), \
                     patch.object(sys, "argv", ["evaluate.py", "--families", *names, "--out", str(out), "--together", "1", "--commit", "x", "--quick", "0", *more]):
                    evaluate.main()
            start()
            with self.assertRaises(SystemExit):
                start()                                             # it is finished, and nothing is run twice
            half = json.loads(left[0])
            self.assertEqual((len(half["sessions"]), len(half["begun"]), half["summary"]), (5, 6, None))
            out.write_text(left[0])
            first = made[:]
            made.clear()
            with self.assertRaises(SystemExit):
                start("--seconds", "5")                             # other settings are another evaluation
            start()
            whole = json.loads(out.read_text())
            self.assertEqual(made, [first[5], *first[6:]])          # only those that had not been begun, and the yardstick of the one that was cut off
            self.assertEqual(sorted(s["family"] for s in whole["sessions"]), names)
            self.assertEqual([(s["family"], analyse.share(s)) for s in whole["sessions"] if s["error"]], [(first[5], 0)])
            self.assertTrue(all("copying" in s for s in whole["sessions"]))
            self.assertEqual((whole["start"]["started from"], whole["start"]["requests met"], whole["summary"]["every fresh request right"], whole["cut off"]), ("none", 0, 7, 1))


    def test_kinds_kept_apart_share_nothing_and_the_place_says_nothing(self):
        """A blank start has to be blank for every kind. In one project it would be blank for the first only."""
        names, seen = [f"kind{i}" for i in range(6)], []
        for more in (["--apart"], []):
            places, sessions = {}, []

            def tasks(family, *rest):
                sessions.append(family)
                return rows(family, *rest)

            def post(url, body, *rest, stands={}, **more):
                if "request" in body or "regarding" in body:
                    places.setdefault(sessions[-1], set()).add(body["project"])
                return stands.setdefault(sessions[-1] if sessions else "", Stand(1.0, needs=6)).post(url, body, *rest, **more)
            with TemporaryDirectory() as folder, patch.object(evaluate, "post", post), patch.object(evaluate, "tasks", tasks), patch("builtins.print"), \
                 patch.object(sys, "argv", ["evaluate.py", "--families", *names, "--out", f"{folder}/x.json", "--together", "1", "--commit", "x", "--quick", "0", *more]):
                evaluate.main()
                held = json.loads(Path(f"{folder}/x.json").read_text())
            self.assertEqual((sorted(places), {len(p) for p in places.values()}, held["settings"]["apart"]), (names, {1}, bool(more)))
            seen.append({next(iter(p)) for p in places.values()})
            self.assertFalse(any(name in place for name in names for place in seen[-1]))
            self.assertTrue(all(s["start"] == {"running": RUNNING, "started from": "none", "requests met": 0, "examples known": 0} for s in held["sessions"]))
        self.assertEqual([len(s) for s in seen], [6, 1])

    def test_a_project_that_is_refused_stops_the_evaluation_before_it_begins(self):
        """It once counted against EIC: every session of the blank condition would have failed, and experience would have looked like a wonder."""
        with TemporaryDirectory() as folder, patch.object(evaluate, "post", lambda *a, **k: Stand(1.0).post(*a, **k)), patch.object(evaluate, "tasks", rows), patch("builtins.print"), \
             patch.object(sys, "argv", ["evaluate.py", "--families", "a", "b", "--out", f"{folder}/x.json", "--project", "no such name", "--apart", "--commit", "x"]):
            with self.assertRaises(ValueError):
                evaluate.main()
            self.assertFalse(Path(f"{folder}/x.json").exists())


    def test_the_results_themselves_are_no_change(self):
        """The first condition was recorded with one commit. Once its results were kept, the second one ran at another, and a run cut off could not go on."""
        with TemporaryDirectory() as folder:
            work = Path(folder) / "07_Workspace"
            (work / "evaluation/results").mkdir(parents=True)
            git = lambda *words: subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", *words], check=True, capture_output=True)
            keep = lambda message: (git("add", "-A"), git("commit", "-q", "-m", message))
            (work / "eic.py").write_text("eic = 1\n")
            (Path(folder) / "NEWS.md").write_text("Nothing yet\n")
            git("init", "-q")
            keep("Fix the protocol")
            with patch.object(evaluate, "HERE", work / "evaluation"):
                fixed = evaluate.commit()
                self.assertRegex(fixed, "^[0-9a-f]{40}$")
                (work / "evaluation/results/trained.json").write_text("{}")
                self.assertEqual(evaluate.commit(), fixed)
                keep("Keep the first results")
                (Path(folder) / "NEWS.md").write_text("Something beside the workspace\n")
                self.assertEqual(evaluate.commit(), fixed)
                (work / "eic.py").write_text("eic = 2\n")
                self.assertEqual(evaluate.commit(), fixed + " with changes")
                keep("Change EIC")
                self.assertNotIn(evaluate.commit(), (fixed, fixed + " with changes"))


class Exported(hand.ByHand):
    def test_nobody_is_recognised_in_the_experience_that_is_passed_on(self):
        """The drafts held the rules word for word: whom to ring, at what number, above which reading."""
        reading = ("var", "a")
        ring = ("choose", ("less", ("const", 140), reading), ("const", "Ring Dr Kovacs on 0154 220 731"), ("const", "Nothing to do"))
        examples = [(f"Mr Abernathy has {v} over {v // 2}. What now?", "Ring Dr Kovacs on 0154 220 731" if v > 140 else "Nothing to do") for v in range(100, 180, 7)]
        self.method(ring, examples)
        self.method(("add", ("mul", reading, ("const", 60)), ("const", 4711)), [(f"File {v} of drawer {v + 3} at Lindqvist's", str(60 * v + 4711)) for v in range(3, 15)])
        for name, body in (("part1", ("add", ("var", "x"), ("const", 1))), ("part2", ("glue", ("var", "x"), ("const", "Kovacs")))):
            self.state.add("operation", name=name, form=[["int"], "int"], body=[["x"], pack(body)], phrase="a part", uses=2, status="active")
        self.method(("part2", ("glue", ("alone", ("var", "b")), ("const", ""))), [(f"Call {v} for {v + 2}", f"{v + 2}Kovacs") for v in range(3, 15)])
        held = seeds.seed(next(Path(os.environ["EIC_STATE_DIR"]).rglob("state.sqlite3")))
        said = json.dumps(held, ensure_ascii=False).lower()
        for private in ("kovacs", "0154", "731", "abernathy", "lindqvist", "drawer", "140", "4711", "nothing to do"):
            self.assertNotIn(private, said)
        self.assertEqual([op["name"] for op in held["operations"]], ["part1"])
        self.assertEqual(len(held["precedents"]), 2)
        self.assertIn(["const", 60], held["precedents"][1]["program"][1])                      # sixty of something is a way of working it out


class Seeds(unittest.TestCase):
    def test_a_misled_start_differs_from_a_blank_one_in_its_judgement_only(self):
        """Trust, time estimates or named parts from training would help it, and hide how much a wrong judgement costs."""
        held = {"policy": {"operations": {"names": ["add"], "weights": [[1.0, -2.0], [3.0]]}, "approaches": {"names": ["lift"], "weights": [[0.5]]}}, "trust": [1], "hazard": {"attempt|2": [1, 2, 3, 4]}, "field": {"updates": 5},
                "operations": [{"name": "part"}], "precedents": [{"program": ["add"]}], "about": {"outcomes seen": 3}}
        turned = seeds.mislead(held)
        self.assertEqual(turned["policy"], {"operations": {"names": ["add"], "weights": [[-1.0, 2.0], [3.0]]}, "approaches": {"names": ["lift"], "weights": [[-0.5]]}})
        self.assertFalse(any(turned[k] for k in ("trust", "hazard", "field", "operations", "precedents")))

    def test_two_seeds_never_share_a_name_and_one_never_has_two(self):
        with TemporaryDirectory() as folder:
            paths = [Path(folder) / n for n in ("one.gz", "same.gz", "other.gz")]
            for path, body, level in zip(paths, ({"a": 1}, {"a": 1}, {"a": 2}), (1, 9, 9)):
                path.write_bytes(gzip.compress(json.dumps(body).encode(), level))
            one, same, other = map(seeds.name, paths)
            self.assertEqual(one, same)
            self.assertNotEqual(one, other)


def kind(name, right, copying=0.0, before=None, after=None, sure=0.9, said=True, seconds=0.3, alone=None, commonest=0.0, first=5.0, again=False, pushed=False, error=None):
    part = lambda n: None if n is None else {"right": n, "asked": 20, "answers": [[int(i < n), sure, int(said), seconds, int(again)] for i in range(20)]}
    return {"family": name, "fresh": part(right), "before": part(before), "alone": part(before if alone is None else alone), "after": part(after), "copying": copying, "commonest": commonest,
            "seconds": first, "pushed": pushed, "error": error}


def find(trained, blank=None, misled=None):
    with patch.object(analyse, "DRAWS", 1000):
        return analyse.analyse({k: {"sessions": v} for k, v in (("trained", trained), ("blank", blank), ("misled", misled)) if v})


class Analysis(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(4)

    def batch(self, p):
        return sum(self.rng.random() < p for _ in range(20))

    def alarms(self, name, world, runs=60):
        return sum(find(**world())[name]["supported"] for _ in range(runs)) / runs

    def test_no_ability_is_found_where_there_is_none(self):
        """Forty kinds answered no better than by copying, and nothing gained from other kinds, from time or from correction."""
        def world():
            rates = [self.rng.choice((0, 0.2, 0.5, 0.9)) for _ in range(40)]
            make = lambda: [kind(str(i), self.batch(p), self.batch(p) / 20, self.batch(p), self.batch(p), alone=self.batch(p), first=self.rng.uniform(2, 50)) for i, p in enumerate(rates)]
            return {"trained": make(), "blank": make()}
        self.assertLessEqual(self.alarms("discovery", world), 0.05)         # 1 in 100 expected
        self.assertLessEqual(self.alarms("correction", world), 0.15)        # 1 in 20
        self.assertLessEqual(self.alarms("experience", world), 0.12)        # 1 in 40
        solved = lambda: {k: [kind(str(i), 20, first=self.rng.uniform(2, 50)) for i in range(12)] for k in ("trained", "blank")}
        self.assertLessEqual(self.alarms("speed", solved), 0.15)            # 1 in 20

    def test_real_effects_are_found(self):
        rates = [0, 0, 0, 0.5, 1, 1, 0, 0.9] * 5
        trained = [kind(str(i), self.batch(min(1, p + 0.3 * (i % 3 == 0))), 0.05, self.batch(0.4), self.batch(0.7), alone=self.batch(0.4), first=self.rng.uniform(2, 20)) for i, p in enumerate(rates)]
        found = find(trained, [kind(str(i), self.batch(p), first=self.rng.uniform(6, 40)) for i, p in enumerate(rates)], [kind(str(i), self.batch(p)) for i, p in enumerate(rates)])
        for name in ("discovery", "experience", "speed", "independence", "correction", "reuse"):
            self.assertTrue(found[name]["supported"], name)

    def test_giving_the_commonest_answer_is_not_discovery(self):
        """Forty kinds it never answers, and twelve yes-or-no kinds where it always says what is said most often."""
        sessions = [kind(f"none{i}", 0) for i in range(40)]
        for i in range(12):
            right = self.batch(0.7)
            sessions.append(kind(f"yes{i}", right, self.batch(0.58) / 20, commonest=right / 20))
        self.assertFalse(find(sessions)["discovery"]["supported"])

    def test_what_eic_could_already_do_is_not_discovery(self):
        """Putting words in order or working out a written sum takes one operation that was there before the request."""
        ready = [{**kind(f"ready{i}", 20), "steps": 1} for i in range(12)]
        self.assertFalse(find(ready + [kind(f"none{i}", 0) for i in range(12)])["discovery"]["supported"])
        found = find(ready + [{**kind(f"made{i}", 20), "steps": 5} for i in range(12)])["discovery"]
        self.assertEqual((found["supported"], found["kinds with a method of one step"]), (True, 12))

    def test_the_figure_shows_every_kind_also_those_without_an_answer(self):
        run = {"sessions": [kind("well_known", 20), {**kind("half_known", 9), "copying": 0.6}, {**kind("beyond_it", 0), "fresh": None}]}
        rows = figure.shares(run)
        self.assertEqual([(name, right) for name, right, _ in rows], [("well_known", 1.0), ("half_known", 0.45), ("beyond_it", 0.0)])
        self.assertEqual(rows[1][2], 0.6)
        drawn = fromstring(figure.draw(rows, "Three <kinds>"))
        said = ["".join(e.itertext()) for e in drawn.iter() if e.tag.endswith("text")]
        self.assertTrue({"well known", "half known", "beyond it", "Three <kinds>"} <= set(said), said)

    def test_a_kind_that_was_never_asked_gets_no_dot(self):
        """The first held-out run had five of them. Drawn as nothing right, they would have looked like questions EIC got wrong."""
        never = {k: v for k, v in kind("unasked", 0, error="IndexError").items() if k not in ("copying", "commonest")} | {"fresh": None}
        rows = figure.shares({"sessions": [never, kind("well_known", 20), kind("beyond_it", 0)]})
        self.assertEqual(rows, [("well_known", 1.0, 0.0), ("beyond_it", 0.0, 0.0), ("unasked", None, None)])
        drawn = fromstring(figure.draw(rows, "Three kinds"))
        self.assertEqual(sum(e.tag.endswith("circle") for e in drawn.iter()), 2 + 2 * 2)       # two in the legend, two for each kind that was asked
        self.assertEqual(sum("".join(e.itertext()) == "never asked" for e in drawn.iter() if e.tag.endswith("text")), 1)

    def test_what_the_other_run_lost_is_no_gain(self):
        """Fifteen sessions of the blank run broke off. They counted as nothing right, and experience seemed to have helped in every one of them."""
        trained = [kind(str(i), 20 if i < 20 else 0, first=9.0) for i in range(40)]
        same = [kind(str(i), 20 if i < 20 else 0, first=9.5) for i in range(40)]
        broken = [{**s, "fresh": None, "seconds": None, "error": "RuntimeError: 500"} if 10 <= i < 25 else s for i, s in enumerate(same)]
        found = find(trained, broken, trained)
        self.assertEqual([found[q]["supported"] for q in ("experience", "speed", "independence")], [False, False, True])
        self.assertEqual((found["experience"]["difference"] <= 0, found["experience"]["sessions from blank that broke off"]), (True, 15))
        self.assertTrue(find(trained, same)["speed"]["supported"])                          # it was a little sooner in all twenty
        nothing = find(trained, [{**s, "fresh": None, "seconds": None, "error": "RuntimeError: 500"} for s in same])["speed"]
        self.assertEqual((nothing["supported"], nothing["median seconds from blank"]), (False, None))
        few = [kind(str(i), 20 if i < 14 else 0) for i in range(40)]
        self.assertTrue(find(trained, same, few)["independence"]["supported"])              # 14 of 20
        self.assertFalse(find(trained, broken, few)["independence"]["supported"])           # 14 of what may have been 25

    def test_doing_better_with_time_is_not_correction(self):
        sessions = [{**run(Slow(0.4, 0.8), seed=i), "family": str(i)} for i in range(14)]
        self.assertGreater(sum(analyse.share(s, "after") - analyse.share(s, "before") for s in sessions), 3)
        self.assertFalse(find(sessions)["correction"]["supported"])
        learns = [{**run(Stand(0.4, 0.8), seed=i), "family": str(i)} for i in range(14)]
        self.assertTrue(find(learns)["correction"]["supported"])

    def test_sessions_that_break_off_while_being_corrected_are_not_left_out(self):
        fine = [kind(f"ok{i}", 10, before=8, after=14) for i in range(6)]
        self.assertTrue(find(fine)["correction"]["supported"])
        broken = [{**run(Stand(0.5, breaks=60), seed=i), "family": f"broken{i}"} for i in range(20)]
        self.assertTrue(all(s["before"] and not s["after"] and s["error"] for s in broken))
        found = find(fine + broken)["correction"]
        self.assertEqual((found["supported"], found["kinds"], found["sessions that broke off"]), (False, 26, 20))
        early = [{**kind(f"early{i}", 12), "error": "RuntimeError: 500"} for i in range(8)]                         # broke off before the second set could be asked
        never = [{**kind(f"never{i}", 0), "fresh": None, "error": "RuntimeError: 500"} for i in range(8)]
        for lost in (early, never):
            found = find(fine + lost)["correction"]
            self.assertEqual((found["supported"], found["kinds"], found["sessions that broke off"]), (False, 14, 8))

    def test_an_answer_called_tested_has_to_be_right(self):
        good, bad = [kind(str(i), 20) for i in range(18)], [kind(str(i), 18 if i % 2 else 19) for i in range(18)]
        self.assertTrue(find(good)["honesty"]["supported"])
        self.assertTrue(find(good + [kind("x", 19)])["honesty"]["supported"])           # one slip in 380 answers
        self.assertFalse(find(bad)["honesty"]["supported"])                             # 92.5% right
        self.assertFalse(find(good + [kind("x", 0)])["honesty"]["supported"])           # 95%, but one kind in nineteen was wrong throughout
        self.assertFalse(find([kind("a", 20, said=False)])["honesty"]["supported"])     # it never said so, so nothing is shown

    def test_no_mistakes_in_a_few_kinds_prove_little(self):
        """The interval was drawn from the kinds themselves, so one right answer in one kind of fifty-three gave 100% to 100%, and a pass."""
        single = kind("one", 1)
        single["fresh"]["answers"][1:] = [[0, None, 0, 8.0, 1]] * 19
        nothing = [{**kind(f"none{i}", 0), "fresh": None} for i in range(52)]
        found = find([single, *nothing])
        self.assertEqual((found["honesty"]["right"], found["honesty"]["said"], found["honesty"]["supported"], found["calibration"]["supported"], found["reuse"]["supported"]), (1, 1, False, False, False))
        self.assertLess(found["honesty"]["lowest share not ruled out"], 0.05)
        for kinds, passes in ((1, False), (14, False), (16, False), (17, True), (30, True)):
            self.assertEqual(find([kind(str(i), 20) for i in range(kinds)])["honesty"]["supported"], passes, kinds)

    def test_what_is_ruled_out_is_seldom_true(self):
        """Whole kinds are wrong with a certain chance, or a part of each kind is. The true share may lie below what is ruled out once in forty times."""
        for draw, true in ((lambda: float(self.rng.random() < 0.8), 0.8), (lambda: self.rng.choice((0.4, 1.0, 1.0)), 0.8), (lambda: self.rng.random(), 0.5)):
            for kinds in (5, 17, 40):
                wrong = sum(analyse.floor([draw() for _ in range(kinds)]) > true for _ in range(400))
                self.assertLessEqual(wrong / 400, 0.05, (true, kinds))

    def test_breaking_off_never_makes_it_look_better(self):
        """Twenty fine kinds, and five in which the connection broke while the questions were asked. All five were missing from three of the answers."""
        fine = [kind(f"ok{i}", 20, sure=0.98) for i in range(20)]
        lost = [{**kind(f"broken{i}", 0, 0.6), "fresh": None, "error": "RuntimeError: 500"} for i in range(5)]
        whole, less = find(fine), find(fine + lost)
        for name in ("honesty", "calibration", "reuse"):
            self.assertEqual((whole[name]["supported"], less[name]["supported"], less[name]["kinds"]), (True, False, 25), name)
        self.assertEqual((less["honesty"]["right"], less["honesty"]["said"], less["discovery"]["copying or commonest"]), (400, 500, 0.12))
        without = [{k: v for k, v in s.items() if k not in ("copying", "commonest")} for s in lost]
        self.assertEqual(find(fine + without)["discovery"]["copying or commonest"], 0.2)       # no yardstick at all counts as a perfect one

    def test_a_gain_in_four_kinds_can_be_luck(self):
        """Four kinds better and none worse happens to one coin in sixteen. Drawn from the kinds themselves, the interval lay above zero."""
        blank = [kind(str(i), 0) for i in range(53)]
        for gained, passes in ((4, False), (8, True)):
            self.assertEqual(find([kind(str(i), 20 if i < gained else 0) for i in range(53)], blank)["experience"]["supported"], passes, gained)

    def test_a_kind_with_mistakes_weighs_no_more_than_another(self):
        """It is asked four times as many questions. Only the first twenty count."""
        found = find([kind(str(i), 20) for i in range(30)] + [kind("odd", 10, before=10, alone=10, after=10)])["honesty"]
        self.assertEqual((found["right"], found["said"], found["kinds"], found["kinds without a wrong one"]), (610, 620, 31, 30))

    def test_stated_confidence_is_held_against_what_happened(self):
        self.assertTrue(find([kind(str(i), 18, sure=0.9) for i in range(10)])["calibration"]["supported"])
        self.assertFalse(find([kind(str(i), 14, sure=0.9) for i in range(10)])["calibration"]["supported"])
        self.assertFalse(find([kind(str(i), 20, sure=0.9) for i in range(10)])["calibration"]["supported"])     # too modest is wrong as well
        opposite = find([kind(f"a{i}", 12, sure=0.98) for i in range(10)] + [kind(f"b{i}", 18, sure=0.5) for i in range(10)])["calibration"]
        self.assertAlmostEqual(opposite["stated"], opposite["right"], delta=0.02)       # on average it looks fine
        self.assertFalse(opposite["supported"])

    def test_losing_its_way_when_misled_is_noticed(self):
        blank = [kind(str(i), 20 if i < 9 else 0) for i in range(30)]
        for solved, passes in ((9, True), (6, True), (5, False), (0, False)):
            misled = [kind(str(i), 20 if i < solved else 0) for i in range(30)]
            self.assertEqual(find(blank, blank, misled)["independence"]["supported"], passes, solved)

    def test_a_method_that_has_to_be_taught_again_is_not_reuse(self):
        ten = lambda *a, **k: find([kind(str(i), *a, **k) for i in range(10)])["reuse"]["supported"]
        self.assertTrue(ten(3))                     # prompt, though wrong. Being right is asked elsewhere
        self.assertFalse(ten(20, seconds=5))
        self.assertFalse(ten(20, again=True))
        self.assertFalse(ten(20, pushed=True))      # it never claimed to have a method
        self.assertFalse(find([kind(str(i), 20) for i in range(3)] + [kind(f"slow{i}", 19, seconds=8) for i in range(40)])["reuse"]["supported"])


class Assured(unittest.TestCase):
    """Whether runs count is worked out from the runs and the history, never taken from what a file says of itself."""

    def setUp(self):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.root = Path(home.name)
        self.work = self.root / "07_Workspace"
        (self.work / "bridge/eic").mkdir(parents=True)
        (self.work / "evaluation").mkdir()
        for name in assurance.PROTOCOL:
            (self.work / "evaluation" / name).write_text((assurance.HERE / name).read_text(encoding="utf-8"), encoding="utf-8")
        self.held = json.loads((assurance.HERE / "split.json").read_text())["held_out"]
        (self.work / "bridge/eic/seed.json.gz").write_bytes(gzip.compress(json.dumps({"policy": {part: {"names": ["a"], "weights": [[1.0]]} for part in ("operations", "approaches")}}).encode()))
        (self.work / "bridge/eic/mind.py").write_text("mind = 1\n")
        (self.work / "translator").mkdir()
        (self.work / "translator/finite.py").write_text("finite = 1\n")
        for held in (patch.object(assurance, "HERE", self.work / "evaluation"), patch.object(assurance, "HOME", self.work), patch.object(analyse, "DRAWS", 400)):
            held.start()
            self.addCleanup(held.stop)
        self.git("init", "-q")
        self.commit = self.keep("Fix the protocol")
        self.results = self.work / "evaluation/results"
        self.results.mkdir()

    def git(self, *words):
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", *words], check=True, capture_output=True, text=True).stdout.strip()

    def keep(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def run_all(self, minutes=1, right=20, **settings):
        """Files such as three complete runs would leave."""
        seed = self.work / "bridge/eic/seed.json.gz"
        turned = assurance.hashlib.sha256(seeds.packed(seeds.mislead(json.loads(gzip.decompress(seed.read_bytes()))))).hexdigest()
        at = (datetime.now(timezone.utc) + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        for name, began in (("trained", seeds.name(seed)), ("blank", "none"), ("misled", turned)):
            start = {"running": {**RUNNING, "code": assurance.fingerprint(self.work)}, "started from": began, "requests met": 0, "examples known": 0}
            held = {"settings": {**assurance.prescribed(name), "url": "x", "commit": self.commit, **settings}, "start": {**start, "at": at}, "summary": {"kinds": len(self.held)},
                    "sessions": [{**kind(f, right if name == "trained" else 0), "start": start} for f in self.held]}
            (self.results / f"{name}.json").write_text(json.dumps(held))

    def test_every_check_the_report_names_exists(self):
        """Two lines rested on a test that had been renamed, and the report could no longer be made."""
        self.assertEqual(assurance.missing(assurance.listed()), [])
        with patch.object(assurance, "REQUIREMENTS", [("x", ["test_evaluation.Assured.test_no_such", "?luck", "!guessed", "?reuse", "#tests"])]), patch.object(assurance, "STANDARDS", {}):
            self.assertEqual(assurance.missing(assurance.listed()), ["!guessed", "?luck", "test_evaluation.Assured.test_no_such"])

    def test_complete_runs_made_as_the_protocol_says_count(self):
        self.assertEqual(assurance.measured(), {})
        self.assertIn("have not been run", assurance.standing())
        self.run_all()
        found = assurance.measured()
        self.assertEqual((tuple(sorted(found)), found["discovery"]["supported"], found["experience"]["supported"], found["independence"]["supported"]),
                         (tuple(sorted(assurance.QUESTIONS)), True, True, False))
        self.assertIn(self.commit[:7], assurance.standing())
        self.keep("Keep the results")
        self.assertEqual(assurance.measured(), found)

    def test_answers_without_runs_behind_them_count_for_nothing(self):
        claimed = {n: {"question": n, "bar": "-", "supported": True} for n in ("discovery", "honesty", "calibration", "experience", "speed", "independence", "correction", "reuse")}
        (self.results / "analysis.json").write_text(json.dumps(claimed))
        self.assertEqual(assurance.measured(), {})
        self.run_all(right=0)
        self.assertFalse(assurance.measured()["discovery"]["supported"])

    def test_runs_that_agree_with_each_other_but_not_with_the_protocol_do_not_count(self):
        for change in ({"seconds": 600}, {"fresh": 5}, {"seed": 7}, {"examples": 200}, {"families": ["a"]}, {"split": "development"}, {"reasoning-gym": "9.9"}, {"commit": "f" * 40}, {"commit": "with changes"}):
            with self.subTest(change=change):
                self.run_all(**change)
                self.assertEqual(assurance.measured(), {})
                self.assertIn("do not count", assurance.standing())
        self.run_all()
        self.assertTrue(assurance.measured())
        (self.results / "blank.json").unlink()
        self.assertEqual(assurance.measured(), {})

    def test_a_protocol_written_after_the_runs_does_not_count(self):
        self.run_all(minutes=-10)
        self.assertFalse(assurance.protocol_committed())
        self.run_all()
        self.assertTrue(assurance.protocol_committed())
        marks = self.work / "evaluation/analyse.py"
        text = marks.read_text(encoding="utf-8")
        self.assertIn("p < 0.01 and", text)
        marks.write_text(text.replace("p < 0.01 and", "p < 0.5 and"), encoding="utf-8")            # an easier pass mark, afterwards
        self.assertFalse(assurance.protocol_committed())
        self.commit = self.keep("Results and an easier mark in one commit")
        self.run_all()
        self.assertFalse(assurance.protocol_committed())                                            # that commit already held results

    def test_every_run_has_to_have_met_the_same_eic(self):
        """The commit was what the runner wrote down. The server may have been started from other code, or with fewer workers, for one of the runs."""
        for change in ({"code": "f" * 64}, {"workers": 1}, {"study seconds": 0}, None):
            self.run_all()
            self.assertTrue(assurance.measured())
            path = self.results / "blank.json"
            held = json.loads(path.read_text())
            held["start"]["running"] = {**held["start"]["running"], **change} if change else None
            path.write_text(json.dumps(held))
            self.assertEqual(assurance.measured(), {}, change)
        self.run_all()
        for path in self.results.glob("*.json"):                    # all alike, but made on other code than this
            held = json.loads(path.read_text())
            held["start"]["running"]["code"] = "f" * 64
            path.write_text(json.dumps(held))
        self.assertEqual(assurance.measured(), {})

    def test_a_later_version_of_eic_has_not_been_measured(self):
        self.run_all()
        self.assertTrue(assurance.measured())
        extra = self.work / "bridge/eic/more.py"
        extra.write_text("more = 1\n")
        self.assertEqual(assurance.measured(), {})
        extra.unlink()
        self.assertTrue(assurance.measured())
        for part in ("bridge/eic/mind.py", "translator/finite.py"):             # one approach to searching calls the translator
            before = (self.work / part).read_text()
            (self.work / part).write_text("other = 2\n")
            self.assertEqual(assurance.measured(), {}, part)
            self.assertIn("EIC has changed since", assurance.standing())
            (self.work / part).write_text(before)
        self.assertTrue(assurance.measured())
        (self.work / "bridge/eic/mind.py").write_text("mind = 2\n")
        self.keep("A change after the measurement")
        self.assertEqual(assurance.measured(), {})


if __name__ == "__main__":
    unittest.main()
