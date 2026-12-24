"""What comes next with measured work: the kind of step that has brought most for its time, and nothing that has stopped helping."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.eic import cases as C, courses as K  # noqa: E402

AFRESH = "the work begun again"
KINDS = [AFRESH, K.CHANGE]


class Courses(unittest.TestCase):
    def next(self, here=(), record=None, kinds=KINDS, **more):
        return K.choice(kinds, record or {}, here, 8.0, **more)

    def test_what_costs_less_is_tried_first_and_gives_way_when_it_brings_nothing(self):
        self.assertEqual(self.next(), K.CHANGE)
        self.assertEqual(self.next([(K.CHANGE, 0.0)]), K.CHANGE)
        self.assertEqual(self.next([(K.CHANGE, 0.0)] * 2), AFRESH)

    def test_when_nothing_helps_whatever_is_tried_it_is_enough(self):
        """Each step that brings nothing also speaks against the others, since the data may not allow any more."""
        self.assertIsNone(self.next([(K.CHANGE, 0.0)] * 2 + [(AFRESH, 0.0)]))
        self.assertEqual(self.next([(K.CHANGE, 0.0)] * 2 + [(AFRESH, 0.4)]), AFRESH)
        self.assertEqual(self.next([(K.CHANGE, 0.0)] * 2 + [(AFRESH, 0.0)], kinds=[*KINDS, "in another way"]), "in another way")
        self.assertIsNone(self.next([(K.CHANGE, 0.0)] * 2 + [(AFRESH, 0.0), ("in another way", 0.0)], kinds=[*KINDS, "in another way"]))
        self.assertAlmostEqual(K.hope([]), 1.0)
        self.assertAlmostEqual(K.hope([(AFRESH, 0.0), (AFRESH, 0.1)]), 1.0)

    def test_what_responds_is_not_broken_off(self):
        self.assertEqual(self.next([(K.CHANGE, 0.5), (K.CHANGE, 0.6), (K.CHANGE, 0.0), (K.CHANGE, 0.0)]), K.CHANGE)

    def test_earlier_work_decides_what_is_tried_first(self):
        """Changes have never helped, and beginning again has."""
        record = K.counted({}, [(K.CHANGE, 0.0, 400.0)] * 5 + [(AFRESH, 0.5, 1000.0)] * 3)
        self.assertEqual(record[AFRESH], [3, 1.5, 3000.0])
        self.assertEqual(self.next(record=record), AFRESH)
        self.assertEqual(self.next(record=record, here=[(AFRESH, 0.0)] * 2), AFRESH)         # and it has more patience with what has proved itself
        self.assertIsNone(self.next(record=record, here=[(AFRESH, 0.0)] * 4))

    def test_what_there_is_no_time_for_is_not_begun(self):
        self.assertEqual(self.next([(K.CHANGE, 0.0)] * 2, left=lambda seconds: seconds < 500), None)
        self.assertEqual(self.next(left=lambda seconds: seconds < 500), K.CHANGE)

    def test_half_as_much_error_counts_the_same_wherever_it_began(self):
        self.assertAlmostEqual(K.gain(0.8, 0.4), K.gain(0.2, 0.1))
        self.assertEqual((K.gain(0.2, 0.3), K.gain(None, 0.3), K.gain(0.004, 0.0)), (0.0, 0.0, 0.0))
        self.assertEqual(K.gain(1.0, 0.0), K.MOST)
        self.assertGreater(K.gain(0.0008, 0.0004, C.allowed([0.0002] * 40 + [0.003] * 10, K.FLOOR)), 0.6)          # where the others show that more is possible, small numbers count as well


if __name__ == "__main__":
    unittest.main()
