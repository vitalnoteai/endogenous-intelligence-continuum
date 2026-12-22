"""Box 11. Claims with a known truth go through the gate; nothing false may be accepted."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic import evidence_gate as gate
from eic.contracts import Claim, pack
from synthetic import CAUSES, SyntheticWorld


def claim(number=0, before=0.0):
    return Claim("rule", dict(name=f"claim {number}"), before)


def losses(gain, noise=0.5):
    """Uneven losses that differ a lot between cases. The claim multiplies the loss by (1 - gain)."""
    def trial(_, n, seed):
        rng = np.random.default_rng(seed)
        case = rng.lognormal(3, 1, n)
        a, b = case * rng.lognormal(0, noise, (2, n))
        return list(zip((a * (1 - gain)).tolist(), b.tolist()))
    return trial


def tally(trial, count, start=0):
    return Counter(gate.decide(claim(start + i), trial).state for i in range(count))


def repair_trial(site_for):
    """Paired cases on the practice world: repair the site named by `site_for`, against doing nothing."""
    def harm(seed, act):
        world = SyntheticWorld(seed=seed, ticks=40)
        while not world.over:
            world.step()
            if act and world.tick == 20:
                site = site_for(world)
                if site:
                    world.request("mend" if site in CAUSES[:2] else "rebuild", dict(site=site), approved=True)
        return world.harm

    def trial(_, n, seed):
        return [(harm(f"{seed}/{i}", True), harm(f"{seed}/{i}", False)) for i in range(n)]
    return trial


class Gate(unittest.TestCase):
    def test_no_false_belief_in_300_cases_with_nothing_to_find(self):
        self.assertEqual(tally(losses(0), 300, 50_000)["accepted"], 0)

    def test_the_bet_keeps_its_error_rate_under_repeated_looks(self):
        """At a loose 5% rate, so that a broken bound would show. A look after every case, skewed gains."""
        rng, paid = np.random.default_rng(50_001), 0
        for _ in range(2000):
            steps = np.where(rng.random(300) < 0.8, 0.2, -0.8)       # usually helps, average gain nothing
            logs = np.log1p(gate.STAKES * steps).cumsum(axis=1)
            paid += (np.logaddexp.reduce(logs) - np.log(len(gate.STAKES))).max() >= np.log(20)
        self.assertLess(paid / 2000, 0.05)

    def test_real_gains_are_found_and_harmful_claims_rejected(self):
        self.assertGreaterEqual(tally(losses(0.4), 40, 51_000)["accepted"], 38)
        self.assertEqual(tally(losses(-0.4), 40, 52_000)["rejected"], 40)

    def test_practice_world(self):
        right = gate.decide(claim(), repair_trial(lambda w: w.cause if w.cause in CAUSES else None), seed=53_000)
        self.assertEqual(right.state, "accepted")
        idle = gate.decide(claim(), repair_trial(lambda w: None), seed=53_000)
        self.assertEqual(idle.state, "rejected")

    def test_too_little_proof_is_held_as_unknown(self):
        verdict = gate.decide(claim(), losses(0.06), seed=1)
        self.assertEqual((verdict.state, verdict.recheck_after), ("unknown", None))
        self.assertEqual(verdict.limits["cases"], gate.MAX_CASES)

    def test_recall_discovery_and_not_looked_up(self):
        for before, novel in ((0.0, True), (0.9, False), (None, None), (float("nan"), None), (7, None)):
            if before != before:
                with self.assertRaises(ValueError):
                    gate.decide(claim(before=before), losses(0.5))
                continue
            verdict = gate.decide(claim(before=before), losses(0.5))
            self.assertEqual((verdict.state, verdict.novel), ("accepted", novel))

    def test_records_where_it_stops_working(self):
        def trial(_, n, seed):
            rng = np.random.default_rng(seed)
            size = rng.uniform(0, 100, n)
            a, b = rng.lognormal(3, 0.2, (2, n))
            return [(x * (0.5 if s < 50 else 1.0), y, dict(size=s))
                    for x, y, s in zip(a.tolist(), b.tolist(), size.tolist())]
        verdict = gate.decide(claim(), trial, seed=54_000)
        works = [band["works"] for band in verdict.limits["where"]["size"]]
        self.assertEqual(works[0], True)
        self.assertNotIn(True, works[2:])
        self.assertEqual(verdict.recheck_after, verdict.limits["cases"])
        self.assertTrue(pack(verdict))

    def test_better_in_most_cases_but_worse_in_total_is_not_believed(self):
        def trial(_, n, seed):
            rng = np.random.default_rng(seed)
            return [(1e6, 5e5) if x < 0.1 else (1.0, 3.0) for x in rng.random(n)]
        self.assertEqual(gate.decide(claim(), trial).state, "unknown")

    def test_gaps_only_ever_move_a_claim_towards_unknown(self):
        def gaps(trial, share, blank):
            def run(c, n, seed):
                rng = np.random.default_rng(seed)
                return [blank if rng.random() < share else p for p in trial(c, n, seed)]
            return run
        for blank in (None, (None, 1.0), (float("nan"), 1.0), (-1.0, 1.0)):
            self.assertEqual(gate.decide(claim(), gaps(losses(0.6), 1, blank)).state, "unknown")
        # A claim that fails exactly where it does harm: dropping those cases would make it look good.
        def hides(c, n, seed):
            return [None if a > b else (a, b) for a, b in losses(0)(c, n, seed)]
        self.assertNotEqual(gate.decide(claim(), hides).state, "accepted")
        self.assertEqual(gate.decide(claim(), lambda *_: []).state, "unknown")
        self.assertEqual(gate.decide(claim(), gaps(losses(0.6), 0.05, None)).state, "accepted")

    def test_broken_trials_are_refused(self):
        for bad in (lambda c, n, s: [(1.0, 2.0)] * (n + 1), lambda c, n, s: [5.0] * n):
            with self.assertRaises(ValueError):
                gate.decide(claim(), bad)

    def test_every_batch_is_fresh_and_the_run_repeats(self):
        seeds = []

        def watch(c, n, seed):
            seeds.append(seed)
            return losses(0)(c, n, seed)
        first = gate.decide(claim(), watch)
        self.assertEqual(len(seeds), len(set(seeds)))
        again = list(seeds)
        seeds.clear()
        self.assertEqual(gate.decide(claim(), watch), first)
        self.assertEqual(seeds, again)
        seeds.clear()
        gate.decide(claim(), watch, seed=1)
        self.assertFalse(set(seeds) & set(again))


if __name__ == "__main__":
    unittest.main()
