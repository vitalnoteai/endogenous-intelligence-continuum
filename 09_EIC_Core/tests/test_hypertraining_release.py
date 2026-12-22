"""The four arms from one checkpoint, families that stay together, and release only with the owner's approval."""
import copy
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.hypertraining import arms, release  # noqa: E402


class Counts:
    """A learner that gets better with good lessons only."""
    def __init__(self):
        self.good = 0

    def learn(self, rows):
        self.good += sum(r["good"] for r in rows)

    def fork(self):
        return copy.copy(self)

    def saved(self):
        return dict(good=self.good)


POOLS = dict(good=[dict(good=1)] * 500, bad=[dict(good=0)] * 500, worse=[dict(good=-1)] * 500)
GAP = arms.Gap("counting", "none", arms.fingerprint(Counts().saved()), "good lessons", 1, 400, 20)
look = lambda c: c.good / 1000


class Arms(unittest.TestCase):
    def run_(self, arm, seed=0):
        return arms.practise(Counts, POOLS, arm, GAP, look, seed)

    def test_every_arm_starts_from_the_same_checkpoint(self):
        started = Counts()
        started.good = 3
        with self.assertRaises(ValueError):
            arms.practise(lambda: started, POOLS, "uniform", GAP, look)

    def test_no_arm_spends_more_than_the_others_and_discarded_branches_are_charged(self):
        for arm in ("single:bad", "uniform"):
            self.assertEqual(self.run_(arm)[1]["charged"], 400)
        r = self.run_("adaptive")[1]
        self.assertLessEqual(r["charged"], 400)
        self.assertEqual(r["charged"], sum(b["lessons"] for b in r["blocks"]))
        self.assertLess(r["lessons"], r["charged"])
        self.assertEqual(self.run_("unaided")[1]["lessons"], 0)

    def test_the_adaptive_arm_finds_the_source_that_helps_whatever_it_meets_first(self):
        for seed in range(5):
            r = self.run_("adaptive", seed)[1]
            self.assertEqual({b["source"] for b in r["blocks"] if b["kept"]}, {"good"})
            self.assertGreater(r["end"], self.run_("uniform", seed)[1]["end"])

    def test_it_changes_over_when_another_source_helps_more_later(self):
        class Two(Counts):                                         # the bad source helps once 150 good lessons are learned
            def learn(self, rows):
                self.good += sum(r["good"] if self.good < 150 else 1 - r["good"] for r in rows)
        pools = {k: POOLS[k] for k in ("good", "bad")}
        r = arms.practise(Two, pools, "adaptive", GAP, look)[1]
        self.assertEqual([b["source"] for b in r["blocks"] if b["kept"]][-1], "bad")

    def test_when_every_source_harms_it_stops_and_stays_as_it_was(self):
        r = arms.practise(Counts, {"worse": POOLS["worse"]}, "adaptive", GAP, look)[1]
        self.assertEqual((r["end"], r["blocks"][-1]["source"]), (0, "none"))

    def test_what_is_frozen_is_the_best_in_development_with_all_runs_beside_it(self):
        with tempfile.TemporaryDirectory() as d:
            runs = [self.run_("uniform", s) for s in range(3)] + [self.run_("unaided")]
            m = arms.freeze(Path(d) / "x", GAP, runs)
            self.assertEqual(len(m["runs"]), 4)
            kept = json.loads((Path(d) / "x" / m["frozen"]["uniform"]["file"]).read_text())
            self.assertEqual(kept["good"] / 1000, max(r["end"] for _, r in runs[:3]))
            self.assertEqual(arms.fingerprint(kept), m["frozen"]["uniform"]["state"])


class Families(unittest.TestCase):
    ROWS = [dict(group="a", text="I want a table for 4 at seven"), dict(group="b", text="I want a table for 6 at seven"), dict(group="b", text="yes please"),
            dict(group="c", text="yes please"), dict(group="d", text="Something else entirely is said here")]

    def test_the_same_saying_with_another_number_is_one_family_and_a_short_one_ties_nothing(self):
        f = arms.families(self.ROWS)
        self.assertEqual(f[0], f[1])
        self.assertEqual(f[1], f[2])
        self.assertEqual(len(set(f)), 3)

    def test_a_family_is_never_split(self):
        rng = random.Random(0)
        rows = [dict(group=f"g{rng.randrange(60)}", text=f"please give me number {rng.randrange(9)} of kind {'abcdefgh'[rng.randrange(8)] * 3}") for _ in range(300)]
        aside = arms.reserve(rows)
        of = arms.families(rows)
        self.assertTrue(all(len({a for a, g in zip(aside, of) if g == f}) == 1 for f in set(of)))


class Release(unittest.TestCase):
    good = dict(test="report.json", supported=True, unseen=True, older_skills=dict(reading=True))

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.addCleanup(self.d.cleanup)
        for n in (1, 2):
            (Path(self.d.name) / f"s{n}.json").write_text(json.dumps(dict(w=n)))
        self.yes = lambda n: dict(by="owner", message="m1", state=arms.fingerprint(dict(w=n)))

    def go(self, n, evidence=None, approval=None):
        return release.release("words", f"s{n}.json", evidence or self.good, approval or self.yes(n), "homes only", self.d.name)

    def test_nothing_is_used_before_it_is_released(self):
        with self.assertRaises(release.NotReleased):
            release.state("words", self.d.name)

    def test_each_missing_thing_stops_a_release(self):
        for e, a in ((dict(self.good, supported=False), None), (dict(self.good, unseen=False), None), (dict(self.good, older_skills=dict(reading=False)), None),
                     (dict(self.good, older_skills={}), None), (None, dict(self.yes(1), by="engineer")), (None, self.yes(2))):
            with self.assertRaises(release.NotReleased):
                self.go(1, e, a)

    def test_a_release_can_be_taken_back_and_a_changed_file_is_refused(self):
        self.go(1), self.go(2)
        self.assertEqual(release.state("words", self.d.name), dict(w=2))
        release.back("words", "worse in use", self.d.name)
        self.assertEqual(release.state("words", self.d.name), dict(w=1))
        (Path(self.d.name) / "s1.json").write_text(json.dumps(dict(w=9)))
        with self.assertRaises(release.NotReleased):
            release.state("words", self.d.name)
        self.assertIsNone(release.back("words", "changed", self.d.name))


if __name__ == "__main__":
    unittest.main()
