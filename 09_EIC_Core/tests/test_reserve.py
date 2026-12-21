"""The map's reserve rules, one test per rule."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic import reserve as r


def source(name="blood", amount=500.0, reach_s=300.0, allowed=True, shares="blood"):
    return r.Source(name, amount, reach_s, allowed, shares)


class Reserve(unittest.TestCase):
    def test_pool_changes_by_refill_minus_use_minus_loss(self):
        self.assertEqual(r.next_pool(10, refill=3, use=2, loss=4), 7)

    def test_capacity_is_the_smaller_limit(self):
        self.assertEqual(r.capacity(pool_supports=5, can_deliver=8), 5)
        self.assertEqual(r.capacity(pool_supports=9, can_deliver=8), 8)

    def test_reserve_can_go_below_zero(self):
        self.assertEqual(r.reserve(capacity=5, demand=8), -3)

    def test_unknown_stays_unknown(self):
        self.assertIsNone(r.next_pool(10, refill=None, use=2, loss=4))
        self.assertIsNone(r.capacity(pool_supports=5, can_deliver=None))
        self.assertIsNone(r.reserve(capacity=None, demand=1))
        self.assertIsNone(r.countable([source(amount=None)], threat="shock", window_s=600))
        self.assertIsNone(r.countable([source(allowed=None)], threat="shock", window_s=600))

    def test_threat_and_window_must_be_named(self):
        self.assertEqual(r.counts(source(), threat="shock", window_s=600), r.TRUE)
        self.assertEqual(r.counts(source(), threat="", window_s=600), r.FALSE)
        self.assertEqual(r.counts(source(), threat="shock", window_s=None), r.FALSE)

    def test_must_be_reached_in_time(self):
        for reach, amount in ((599, 500), (600, 500), (601, 0)):
            self.assertEqual(r.countable([source(reach_s=reach)], threat="shock", window_s=600), amount)

    def test_must_be_allowed(self):
        self.assertEqual(r.countable([source(allowed=False)], threat="shock", window_s=600), 0)

    def test_shared_capacity_counts_once(self):
        same = [source("ward"), source("theatre", amount=300.0)]
        self.assertEqual(r.countable(same, threat="shock", window_s=600), 500)
        apart = [source("ward"), source("theatre", amount=300.0, shares="other")]
        self.assertEqual(r.countable(apart, threat="shock", window_s=600), 800)


if __name__ == "__main__":
    unittest.main()
