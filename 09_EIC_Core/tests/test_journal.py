"""One budget and one writer: what is promised, lost or used is counted once, and only what still holds is taken over."""
import time
import unittest
from types import SimpleNamespace

from eic.foundation.advance import HAND, Task, Told, improve
from eic.foundation.contest import Came
from eic.foundation.journal import Journal, trace
from eic.foundation.loop import Control
from eic.foundation.record import Barred, Record, Stale


class Budget(unittest.TestCase):
    def test_what_a_part_uses_is_counted_once_in_the_whole(self):
        whole = Control(1000, 60)
        part = whole.part(0.5)
        part.part(0.5).spend(10)
        self.assertEqual((whole.spent, part.spent), (10, 10))

    def test_what_is_promised_to_one_cannot_be_promised_again(self):
        whole = Control(1000, 60)
        whole.lend(["a", "b"])
        self.assertEqual(whole.left()[0], 0)
        self.assertEqual(whole.refuses(finishing=True), "effort used up")
        whole.settle("a", 100)
        whole.settle("a", 100)
        self.assertEqual(whole.spent, 100)
        whole.settle("b")                                                   # never came back: nobody knows, so all of it
        self.assertEqual((whole.spent, whole.left()[0]), (600, 400))

    def test_only_finishing_may_use_what_is_kept_back(self):
        c = Control(100, 60, reserve=0.1)
        c.spend(90)
        self.assertIsNotNone(c.refuses())
        self.assertIsNone(c.refuses(finishing=True))


class Writer(unittest.TestCase):
    def setUp(self):
        self.case = Record().open("x")
        self.case.learn("a", 1, "measured", "owner")
        self.case.learn("b", 1, "measured", "owner")

    def test_nothing_shows_before_it_is_taken_over_and_the_same_ending_counts_once(self):
        j = Journal(self.case, "adder", ("c",))
        j.case.learn("c", j.case.value("a") + 1, "inferred", "EIC", ["a"])
        self.assertIsNone(self.case.value("c"))
        self.assertTrue(j.commit("1", stage="07"))
        self.assertFalse(j.commit("1", stage="07"))
        self.assertEqual((self.case.value("c"), len(trace(self.case))), (2, 1))
        self.case.learn("a", 5, "measured", "owner")
        self.assertIsNone(self.case.value("c"))                              # it still rests on what it was made from

    def test_what_was_read_must_still_hold(self):
        old, other = Journal(self.case, "one", ("c",)), Journal(self.case, "two", ("d",))
        for j, n in ((old, "c"), (other, "d")):
            j.case.learn(n, j.case.value("a" if n == "c" else "b"), "inferred", "EIC")
        self.case.learn("a", 2, "measured", "owner")
        self.assertRaises(Stale, old.commit, "1")
        self.assertIsNone(self.case.value("c"))
        self.assertTrue(other.commit("2"))                                   # it never looked at what changed

    def test_nobody_writes_what_is_not_theirs_or_in_a_stopped_case(self):
        j = Journal(self.case, "one", ("c", "said:*"))
        j.case.learn("said:x", 1, "inferred", "EIC")
        j.case.learn("a", 9, "inferred", "EIC")
        self.assertRaises(Barred, j.commit, "1")
        self.assertEqual((self.case.value("a"), self.case.value("said:x")), (1, None))
        j = Journal(self.case, "one", ("c",))
        j.case.learn("c", 1, "inferred", "EIC")
        self.case.set("stopped")
        self.assertRaises(Stale, j.commit, "2")


class Slow(Task):
    """Work that costs what it says, so what a round used can be checked."""
    name, usual = "slow", 2.0

    def maker(self, rng, own=None):
        return SimpleNamespace(next=lambda good: f"way {rng.random()}", used=0.0, kept=())

    def fit(self, n, seconds, now):
        return n, "done", 1, 3.0, 5.0

    def compared(self, state, ways, seconds):
        return [Came(0.5, 0.5, 2.0, (True,)) for _ in ways], 2.0 * len(ways)


class Rounds(unittest.TestCase):
    def test_a_round_keeps_to_its_seconds_and_goes_through_several_generations(self):
        for seconds in (900, 1800, 4000):
            told = improve(Record().open("eic"), Slow(), seconds, seed=1)
            self.assertLessEqual(told.used, seconds * 1.02, told)
            self.assertGreaterEqual(len(told.line), 2)
            self.assertGreater(told.confirmed["done"][HAND][1], 10)


if __name__ == "__main__":
    unittest.main()
