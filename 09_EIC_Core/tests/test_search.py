"""The search shares its effort between ways of judging, keeps some of them independent, and learns without fixing anything."""
import unittest
from unittest import mock

from eic.foundation import memory
from eic.foundation.growth import careful
from eic.foundation.keeping import Library
from eic.foundation.loop import Control
from eic.foundation.mechanics import blamed, likely, together
from eic.foundation.search import BCSO, FREE_SHARE, HABIT, START, Found, Pool, _own_claims, learned, search
from eic.foundation.systems import load
from eic.ontology import load as graph
from test_foundation import forks
from test_proof import tank


class Memory(unittest.TestCase):
    def test_a_search_that_has_no_memory_left_says_so_and_does_not_die(self):
        for workers in (1, 2):
            with mock.patch.object(memory, "free", lambda: 1.0):                  # one byte
                got = search(careful(load(forks())), None, Control(20000, 20), workers=workers)
            self.assertFalse(got.course.met)
            self.assertEqual(got.course.why, memory.FULL)

    def test_what_is_given_up_is_the_less_promising_and_an_answer_is_still_found(self):
        p, c = Pool(load(forks()), None, {}, 3, _own_claims(), []), Control(60000, 40)
        while p.met is None and not c.refuses():
            p.turn(c)
            open_ = sum(x is not None for x in p.items)
            if open_ > 3000:
                self.assertGreater(p.shed(), 0)
                self.assertLess(sum(x is not None for x in p.items), open_)
        self.assertIsNotNone(p.met)


class Sharing(unittest.TestCase):
    def test_free_ways_never_use_bcso_or_the_past_and_always_get_effort(self):
        for spec in START.values():
            if spec["free"]:
                self.assertFalse(spec["w"][BCSO] or spec["w"][HABIT])
        # a past that speaks for one other way as strongly as can be
        lore = dict(ways={"purpose": {"cause": [5000.0, 1.0]}, "limit, could not know": {"cause": [5000.0, 1.0]},
                          "limit, no way left": {"cause": [5000.0, 1.0]}, "limit, could not know, no way left": {"cause": [5000.0, 1.0]}})
        p, c = Pool(load(forks()), None, lore, 3, _own_claims(), []), Control(3000, 20)
        p.until = 10 ** 9
        while c.spent < 1500 and (p.turn(c) or not p.ways) and p.met is None:
            pass
        free = sum(w.here[1] for w in p.ways if w.free)
        self.assertGreater(free, 0.1 * FREE_SHARE * c.spent)

    def test_one_worker_gives_the_same_search_twice(self):
        got = [search(load(forks()), None, Control(5000, 30), workers=1) for _ in range(2)]
        self.assertEqual(got[0].course.steps, got[1].course.steps)

    def test_the_full_aim_is_preferred_and_a_lesser_one_said_to_be_lesser(self):
        s = load(forks())
        got = search([careful(s), s], None, Control(20000, 30))
        self.assertTrue(got.course.met)
        self.assertEqual(got.aim, 0)


class Learning(unittest.TestCase):
    def test_lessons_fade_and_mixes_come_and_go(self):
        lore, sort = {}, "limit"
        for n in range(20):
            found = Found(None, [], tried={"need e == x": 3}, lore=[dict(sort=sort, ways={"cause": [3.0 if n < 4 else 0.0, 10], "patient": [3.0, 10]})])
            lore = learned(lore, found, ())
            if n == 3:
                then = lore["ways"][sort]["cause"][0]
        self.assertLess(lore["ways"][sort]["cause"][0], then / 5)
        self.assertLessEqual(len(lore["mixes"]), 3)
        self.assertEqual(set(START) & set(lore["mixes"]), set())

    def test_what_eic_saw_outweighs_what_bcso_says(self):
        first = likely("limit", "BCSOR:019", {})
        self.assertLess(likely("limit", "BCSOR:019", dict(links={"limit|BCSOR:019": [40.0, 40.0]})), first - 0.5)
        self.assertGreater(likely("limit", "BCSOR:017", dict(links={"limit|BCSOR:017": [0.0, 40.0]})), likely("limit", "BCSOR:017", {}) + 0.5)
        self.assertNotEqual(together(graph()), together(graph().scrambled(1)))


class Causes(unittest.TestCase):
    def test_changing_the_facts_shows_which_of_them_mattered(self):
        from eic.foundation.growth import Design, Growth
        d = tank()
        d["stores"].append(dict(name="colour", index=["u"], value="bool", held=0))
        d["moves"][0] |= dict(by=["a"], sure=False)
        g, design = Growth(), Design(load(d))
        self.assertEqual(blamed(design.engine, g.problem(design, g.picture(design, Control()))), {"l"})


if __name__ == "__main__":
    unittest.main()
