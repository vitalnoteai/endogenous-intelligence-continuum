"""The program that judges EIC, judged itself.

EIC is replaced here by stand-ins whose ability is known exactly. The runner must report just that
ability, give nothing away before it has asked, and count every failure against EIC. The analysis
must find effects that are there and, no more often than chance allows, effects that are not. Several
stand-ins look able without being so. An independent review of this evaluation supplied them.
"""
import argparse
import gzip
import json
import random
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import analyse  # noqa: E402
import evaluate  # noqa: E402
import seed as seeds  # noqa: E402
from bridge.registry import SKILLS  # noqa: E402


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
            return {"started from": "none", "requests": {"open": 0}, "examples": 0}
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
            self.assertEqual(made, first[6:])                       # only those that had not been begun
            self.assertEqual(sorted(s["family"] for s in whole["sessions"]), names)
            self.assertEqual([(s["family"], analyse.share(s)) for s in whole["sessions"] if s["error"]], [(first[5], 0)])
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
            self.assertTrue(all(s["start"] == {"started from": "none", "requests met": 0, "examples known": 0} for s in held["sessions"]))
        self.assertEqual([len(s) for s in seen], [6, 1])

    def test_a_project_that_is_refused_stops_the_evaluation_before_it_begins(self):
        """It once counted against EIC: every session of the blank condition would have failed, and experience would have looked like a wonder."""
        with TemporaryDirectory() as folder, patch.object(evaluate, "post", lambda *a, **k: Stand(1.0).post(*a, **k)), patch.object(evaluate, "tasks", rows), patch("builtins.print"), \
             patch.object(sys, "argv", ["evaluate.py", "--families", "a", "b", "--out", f"{folder}/x.json", "--project", "no such name", "--apart", "--commit", "x"]):
            with self.assertRaises(ValueError):
                evaluate.main()
            self.assertFalse(Path(f"{folder}/x.json").exists())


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

    def test_an_answer_called_tested_has_to_be_right(self):
        good, bad = [kind(str(i), 20) for i in range(12)], [kind(str(i), 18 if i % 2 else 19) for i in range(12)]
        self.assertTrue(find(good)["honesty"]["supported"])
        self.assertFalse(find(bad)["honesty"]["supported"])                             # 92.5% right
        self.assertFalse(find(good + [kind("x", 0)])["honesty"]["supported"])           # 92%, all from one kind
        self.assertFalse(find([kind("a", 20, said=False)])["honesty"]["supported"])     # it never said so, so nothing is shown

    def test_a_kind_with_mistakes_weighs_no_more_than_another(self):
        """It is asked four times as many questions. Only the first twenty count."""
        found = find([kind(str(i), 20) for i in range(30)] + [kind("odd", 10, before=10, alone=10, after=10)])["honesty"]
        self.assertEqual((found["right"], found["said"], found["kinds"], found["kinds without a wrong one"]), (610, 620, 31, 30))

    def test_stated_confidence_is_held_against_what_happened(self):
        self.assertTrue(find([kind(str(i), 18, sure=0.9) for i in range(9)])["calibration"]["supported"])
        self.assertFalse(find([kind(str(i), 14, sure=0.9) for i in range(9)])["calibration"]["supported"])
        self.assertFalse(find([kind(str(i), 20, sure=0.9) for i in range(9)])["calibration"]["supported"])      # too modest is wrong as well
        opposite = find([kind(f"a{i}", 12, sure=0.98) for i in range(10)] + [kind(f"b{i}", 18, sure=0.5) for i in range(10)])["calibration"]
        self.assertAlmostEqual(opposite["stated"], opposite["right"], delta=0.02)       # on average it looks fine
        self.assertFalse(opposite["supported"])

    def test_losing_its_way_when_misled_is_noticed(self):
        blank = [kind(str(i), 20 if i < 9 else 0) for i in range(30)]
        for solved, passes in ((9, True), (6, True), (5, False), (0, False)):
            misled = [kind(str(i), 20 if i < solved else 0) for i in range(30)]
            self.assertEqual(find(blank, blank, misled)["independence"]["supported"], passes, solved)

    def test_a_method_that_has_to_be_taught_again_is_not_reuse(self):
        self.assertTrue(find([kind("a", 3)])["reuse"]["supported"])                     # prompt, though wrong. Being right is asked elsewhere
        self.assertFalse(find([kind("a", 20, seconds=5)])["reuse"]["supported"])
        self.assertFalse(find([kind("a", 20, again=True)])["reuse"]["supported"])
        self.assertFalse(find([kind(str(i), 20) for i in range(3)] + [kind(f"slow{i}", 19, seconds=8) for i in range(40)])["reuse"]["supported"])
        self.assertFalse(find([kind("a", 20, pushed=True)])["reuse"]["supported"])      # it never claimed to have a method


if __name__ == "__main__":
    unittest.main()
