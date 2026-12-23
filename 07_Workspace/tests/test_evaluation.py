"""The program that judges EIC, judged itself.

EIC is replaced here by stand-ins whose ability is known exactly. The runner must report just that
ability, give nothing away before it has asked, and count every failure against EIC. The analysis
must find effects that are there and, no more often than chance allows, effects that are not.
"""
import argparse
import random
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import analyse  # noqa: E402
import evaluate  # noqa: E402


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

    def post(self, url, body, timeout):
        self.log.append(body)
        if self.breaks is not None and len(self.log) > self.breaks:
            raise RuntimeError("500: broken")
        if "outcome" in body:
            self.told += not body["outcome"]["correct"]
            return self.view(body["regarding"], status="refuted")
        rid = body.get("regarding") or str(len(self.log))
        text = self.asked.setdefault(rid, body.get("request"))
        self.shown += len(body.get("examples", ()))
        if self.shown < self.needs:
            return self.view(rid, status="waiting", question="Show me some.", wanted={"examples": 6}, gap="knowledge")
        number, skill = int(text.split()[1]), self.after if self.told else self.before
        return self.view(rid, answer=str(2 * number) if random.Random(number).random() < skill else "no idea")


def rows(family, count, seed):
    return Sheet, [{"question": f"Double {n} please", "answer": str(2 * n)} for n in random.Random(seed).sample(range(10 ** 6), count)]


def run(stand, **more):
    a = argparse.Namespace(url="", project="p", examples=24, fresh=20, seconds=5, quick=0, reflect=0, seed=3, outcomes=True, show=0, **more)
    with patch.object(evaluate, "post", stand.post), patch.object(evaluate, "tasks", rows), patch("builtins.print"):
        return evaluate.session("doubling", a)


class Runner(unittest.TestCase):
    def test_it_reports_the_ability_that_is_there(self):
        self.assertEqual(run(Stand(1.0))["fresh"]["right"], 20)
        self.assertEqual(run(Stand(0.0))["fresh"]["right"], 0)
        half = run(Stand(0.5))
        self.assertEqual(half["fresh"]["right"], sum(ok for _, ok, _ in half["fresh"]["sure"]))
        self.assertTrue(4 <= half["fresh"]["right"] <= 16)
        self.assertEqual((half["examples"], half["questions"][0]["asked for"]), (12, 6))      # six at a time, until eight were enough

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
        self.assertEqual([q for q, _ in order[:20]], [q for q, _ in order[20:]])
        self.assertEqual(({n for _, n in order[:20]}, {n for _, n in order[20:]}), ({0}, {20}))
        self.assertGreater(result["after"]["right"], result["before"]["right"])

    def test_every_failure_counts_against_it(self):
        for broken in (run(Stand(1.0, breaks=0)), run(Stand(1.0, breaks=9)), run(Stand(1.0, needs=99))):
            self.assertIsNone(broken["fresh"])
            self.assertEqual(analyse.share(broken), 0)
        self.assertIn("broken", run(Stand(1.0, breaks=9))["error"])


def kind(name, right, copying=0.0, before=None, after=None, sure=0.9, said=True, seconds=0.3):
    part = lambda n: None if n is None else {"right": n, "asked": 20, "answered": 20, "sure": [[sure, i < n, said] for i in range(20)], "seconds": seconds}
    return {"family": name, "fresh": part(right), "before": part(before), "after": part(after), "copying": copying}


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
        """Forty kinds answered no better than by copying, and nothing gained from other kinds or from correction."""
        def world():
            rates = [self.rng.choice((0, 0.2, 0.5, 0.9)) for _ in range(40)]
            make = lambda: [kind(str(i), self.batch(p), self.batch(p) / 20, self.batch(p), self.batch(p)) for i, p in enumerate(rates)]
            return {"trained": make(), "blank": make()}
        self.assertLessEqual(self.alarms("discovery", world), 0.05)         # 1 in 100 expected
        self.assertLessEqual(self.alarms("correction", world), 0.15)        # 1 in 20
        self.assertLessEqual(self.alarms("experience", world), 0.12)        # 1 in 40

    def test_real_effects_are_found(self):
        rates = [0, 0, 0, 0.5, 1, 1, 0, 0.9] * 5
        trained = [kind(str(i), self.batch(min(1, p + 0.3 * (i % 3 == 0))), 0.05, self.batch(0.4), self.batch(0.7)) for i, p in enumerate(rates)]
        found = find(trained, [kind(str(i), self.batch(p)) for i, p in enumerate(rates)], [kind(str(i), self.batch(p)) for i, p in enumerate(rates)])
        for name in ("discovery", "experience", "independence", "correction", "reuse"):
            self.assertTrue(found[name]["supported"], name)

    def test_an_answer_called_tested_has_to_be_right(self):
        good, bad = [kind(str(i), 20) for i in range(12)], [kind(str(i), 18 if i % 2 else 19) for i in range(12)]
        self.assertTrue(find(good)["honesty"]["supported"])
        self.assertFalse(find(bad)["honesty"]["supported"])                             # 92.5% right
        self.assertFalse(find(good + [kind("x", 0)])["honesty"]["supported"])           # 92%, all from one kind
        self.assertFalse(find([kind("a", 20, said=False)])["honesty"]["supported"])     # it never said so, so nothing is shown

    def test_stated_confidence_is_held_against_what_happened(self):
        self.assertTrue(find([kind(str(i), 18, sure=0.9) for i in range(9)])["calibration"]["supported"])
        self.assertFalse(find([kind(str(i), 14, sure=0.9) for i in range(9)])["calibration"]["supported"])
        self.assertFalse(find([kind(str(i), 20, sure=0.9) for i in range(9)])["calibration"]["supported"])      # too modest is wrong as well

    def test_losing_its_way_when_misled_is_noticed(self):
        blank = [kind(str(i), 20 if i < 9 else 0) for i in range(30)]
        for solved, passes in ((9, True), (6, True), (5, False), (0, False)):
            misled = [kind(str(i), 20 if i < solved else 0) for i in range(30)]
            self.assertEqual(find(blank, blank, misled)["independence"]["supported"], passes, solved)

    def test_slow_answers_are_not_called_reuse(self):
        self.assertFalse(find([kind("a", 20, seconds=5)])["reuse"]["supported"])
        self.assertFalse(find([kind("a", 3)])["reuse"]["supported"])


if __name__ == "__main__":
    unittest.main()
