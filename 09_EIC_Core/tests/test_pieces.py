"""Taking a problem apart, and never trusting the pieces without looking at the whole."""
import unittest

from eic.foundation.exercises import together
from eic.foundation.explore import Engine
from eic.foundation.growth import Design, Growth, build, careful
from eic.foundation.loop import Control
from eic.foundation.pieces import PARTS, STAGES, WHOLE, joined
from eic.foundation.recheck import _recheck, _separate, recheck
from eic.foundation.search import search
from eic.foundation.split import pieces
from eic.foundation.systems import load
from test_foundation import forks
from test_time import valve

TWO = (300081, 300165)               # each is solved by itself within a second


class Split(unittest.TestCase):
    def test_pieces_share_nothing_and_leave_nothing_out(self):
        s = load(together(TWO))
        parts = pieces(s)
        self.assertGreater(len(parts), 1)
        for what in ("stores", "moves", "limits", "purposes"):
            names = [x.name for p in parts for x in getattr(p, what)]
            self.assertEqual(sorted(names), sorted(x.name for x in getattr(s, what)))

    def test_a_tie_between_two_pieces_keeps_them_together(self):
        self.assertLess(len(pieces(load(together(TWO, tie=1)))), len(pieces(load(together(TWO)))))

    def test_time_that_waits_for_one_piece_keeps_all_together(self):
        self.assertEqual(len(pieces(load(valve()))), 1)

    def test_pieces_say_the_same_as_the_whole(self):
        compared = 0
        for seeds in (TWO, (300085, 300267), (300017, 300099), (300212, 300321), (5, 9), (12, 31)):
            s = load(together(seeds))
            e, parts = Engine(s), [Engine(p) for p in pieces(s)]
            self.assertEqual(e.breach() is None, all(p.breach() is None for p in parts), seeds)
            self.assertEqual({n for n, _ in e.lost()}, {n for p in parts for n, _ in p.lost()}, seeds)
            whole, each = _recheck(s), [_recheck(p) for p in _separate(s)]
            if not whole["complete"]:
                continue
            compared += 1
            self.assertEqual(whole["broken"], sorted({b for x in each for b in x["broken"]}), seeds)
            self.assertEqual(whole["lost"], sorted({b for x in each for b in x["lost"]}), seeds)
        self.assertGreater(compared, 1)


class Working(unittest.TestCase):
    def test_what_is_missed_whole_is_solved_in_pieces_and_holds_as_a_whole(self):
        s = load(together(TWO))
        for frame in (PARTS, STAGES):
            got = search([careful(s), s], None, Control(10 ** 6, 40), workers=1, frame=frame)
            self.assertTrue(got.course.met, frame)
            look = recheck(got.course.state.system)
            self.assertTrue(look["complete"] and not look["broken"] and not look["lost"], look)

    def test_one_piece_is_worked_on_as_before(self):
        s = careful(load(forks()))
        one, other = (search(s, None, Control(20000, 40), workers=1, frame=f) for f in (WHOLE, PARTS))
        self.assertEqual(one.course.state.edits, other.course.state.edits)

    def test_names_made_in_two_pieces_do_not_meet(self):
        s = load(together((300081, 300165)))
        answers = []
        for p in pieces(s):
            got = search(p, None, Control(10 ** 6, 20), workers=1)
            if got.course.met and got.course.state.edits:
                answers.append((p, got.course.state.edits))
        twice = joined(s, answers)
        made = build(s, twice).made
        self.assertEqual(len(made), len(set(made)))
        g, d = Growth(), Design(build(s, twice))
        self.assertIsNone(g.problem(d, g.picture(d, Control())))

    def test_a_system_too_large_to_follow_is_followed_in_its_parts(self):
        import eic.foundation.explore as explore
        s = load(together((300085, 300267, 300081)))
        most = explore.Engine.breach.__defaults__
        explore.Engine.breach.__defaults__ = (60, False)
        try:
            pic = Growth().picture(Design(s), Control())
        finally:
            explore.Engine.breach.__defaults__ = most
        self.assertNotIsInstance(pic.broken, str)


if __name__ == "__main__":
    unittest.main()
