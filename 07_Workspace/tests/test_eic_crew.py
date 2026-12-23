"""How the workers are shared: who gets the next free one, and whether a search goes on where it was left. No processes and no waiting: the clock is simulated."""
import re
import time
from collections import Counter
from pathlib import Path
from queue import Queue
from unittest import TestCase, main
from unittest.mock import patch

from at_once import Desk
from bridge.eic import mind, workers
from bridge.eic.mind import AHEAD
from bridge.eic.workers import Crew, Worker

from tests import test_eic_evidence as hand


class Still(Worker):
    """A worker without a process. The test says when it has finished."""

    def __init__(self, index, memory, freed):
        with patch.object(workers, "Thread"):
            super().__init__(index, memory, freed)
        self.queue = Queue()

    def finish(self, seconds):
        key, future, seconds = self.key, self.future, max(0.0, seconds)
        outcome = {"seconds": seconds, "worked": self.keys.get(key, 0.0) + seconds, "cut": False}
        self.freed(self, outcome)
        future.set_result(outcome)

    def hasten(self, future):
        self.told = True
        return True


class Project:
    """The part of a controller that hands out work, for searches that never end."""

    def __init__(self, crew, name, searches=2, seconds=6.0):
        self.crew, self.name, self.keys, self.seconds, self.running, self.called = crew, name, [f"{name}{i}" for i in range(searches)], seconds, set(), 0
        self.turn, self.repeated = Counter(), 0.0

    def tell(self):
        self.called += 1

    def cycle(self):
        uses = {}
        for key in sorted(self.keys, key=self.turn.__getitem__):
            if key in self.running:
                continue
            place = self.crew.place(self.name, key)
            if place is None:
                for index, again in self.crew.lacks(key).items():
                    uses[index] = min(uses.get(index, 1e9), again)
                continue
            self.turn[key] += 1
            self.repeated += place[1]
            self.running.add(key)
            self.crew.submit({"do": "investigate", "seconds": self.seconds + place[1]}, key, owner=self.name).add_done_callback(lambda _, key=key: self.running.discard(key))
        self.crew.claim(self.name, uses, self.tell)


class StandIn(TestCase):
    def test_it_has_everything_the_controller_asks_of_the_workers(self):
        asked = set(re.findall(r"crew\.(\w+)", Path(mind.__file__).read_text()))
        self.assertGreater(len(asked), 8)
        self.assertEqual([[n for n in sorted(asked) if not hasattr(one, n)] for one in (Desk(), Crew(2, worker=Still))], [[], []])


class Shares(TestCase):
    def setUp(self):
        self.now = 1000.0
        clock = patch.object(workers, "monotonic", lambda: self.now)
        clock.start()
        self.addCleanup(clock.stop)

    def run_for(self, crew, projects, seconds, step=0.1):
        """Time passes. Whoever finishes looks for more to do before anyone else, which is the unkindest order there is."""
        had, end = Counter(), self.now + seconds
        while self.now < end:
            for w in crew.workers[1:]:
                if w.busy and self.now >= w.began + w.charge:
                    owner = w.owner
                    had[owner] += self.now - w.began
                    w.finish(self.now - w.began)
                    next(p for p in projects if p.name == owner).cycle()
                    for p in projects:
                        if p.called:
                            p.called = 0
                            p.cycle()
            if round((self.now * 10)) % 4 == 0:             # and everybody looks again now and then
                for p in projects:
                    p.cycle()
            self.now += step
        return had

    def test_everybody_gets_an_equal_share_whoever_came_first(self):
        """Two searches of one project held two of three workers for as long as they liked, and another project waited in vain."""
        for size, names in ((4, "abc"), (2, "ab"), (3, "abcde"), (4, "ab")):
            crew = Crew(size, worker=Still)
            projects = [Project(crew, n) for n in names]
            had = self.run_for(crew, projects, 600)
            self.assertLess(max(had.values()), 1.15 * min(had[n] for n in names), (size, had))
            self.assertGreater(sum(had.values()), 0.9 * 600 * min(size - 1, 2 * len(names)))        # and hardly any worker stands idle
            self.assertLess(sum(p.repeated for p in projects), 0.05 * sum(had.values()), (size, names))

    def test_a_search_goes_on_where_it_was_left(self):
        crew = Crew(4, worker=Still)
        alone = Project(crew, "a", searches=6)
        self.run_for(crew, [alone], 300)
        self.assertLess(alone.repeated, 20)
        homes = {key: [w.index for w in crew.workers if key in w.keys] for key in alone.keys}
        self.assertTrue(all(len(at) <= 2 for at in homes.values()), homes)

    def test_whoever_comes_later_starts_level_and_saves_up_nothing(self):
        crew = Crew(3, worker=Still)
        first, second = Project(crew, "a"), Project(crew, "b")
        self.run_for(crew, [first], 500)
        had = self.run_for(crew, [first, second], 100)
        self.assertLess(abs(had["a"] - had["b"]), 25, had)
        second.keys = []
        self.run_for(crew, [first, second], 300)                # the second has nothing to do for a while
        second.keys = ["b0", "b1"]
        had = self.run_for(crew, [first, second], 100)
        self.assertLess(abs(had["a"] - had["b"]), 25, had)

    def test_what_was_done_while_nobody_else_wanted_anything_is_held_against_no_one(self):
        """A project had worked alone for an hour and rested. A new one began meanwhile, and the first came back to wait until the other had had an hour as well."""
        for alone in (60, 3600):
            crew = Crew(4, worker=Still)
            old, new = Project(crew, "old", searches=4), Project(crew, "new", searches=4)
            self.run_for(crew, [old], alone)
            old.keys = []
            self.run_for(crew, [old], 60)
            self.run_for(crew, [old, new], 30)
            old.keys = [f"again{i}" for i in range(4)]
            had = self.run_for(crew, [old, new], 60)
            self.assertLess(abs(had["old"] - had["new"]), 25, (alone, had))

    def test_a_worker_that_gave_up_what_it_held_is_not_counted_on(self):
        crew = Crew(3, worker=Still)
        future = crew.submit({"seconds": 5.0}, "riddle", owner="a")
        home = future.worker
        self.now += 5
        home.freed(home, {"seconds": 5.0, "worked": 5.0, "cut": False, "holds": ["riddle"]})
        future.set_result({})
        self.assertEqual(home.keys, {"riddle": 5.0})
        crew.submit({"seconds": 5.0}, "riddle", owner="a")
        home.freed(home, {"seconds": 5.0, "worked": 5.0, "cut": False, "holds": []})        # it had to make room, and this was the largest
        self.assertEqual(dict(home.keys), {})

    def test_a_worker_that_was_started_anew_remembers_nothing(self):
        crew = Crew(3, worker=Still)
        future = crew.submit({"seconds": 5.0}, "riddle", owner="a")
        home = future.worker
        self.now += 5
        home.finish(5.0)
        self.assertEqual((crew.place("a", "riddle"), crew.lacks("riddle")[3 - home.index]), ((home, 0.0), 5.0))
        home._stop()
        self.assertEqual(crew.lacks("riddle"), {1: 0.0, 2: 0.0})

    def test_a_search_waits_for_its_worker_unless_that_takes_longer_than_catching_up(self):
        for rest, moves in ((2.0, False), (9.0, True)):
            crew = Crew(3, worker=Still)
            home = crew.submit({"seconds": 5.0}, "riddle", owner="a").worker
            self.now += 5
            home.finish(5.0)
            other = crew.submit({"seconds": 1.0}, "other", owner="a").worker         # the one that has rested longer
            self.assertIsNot(other, home)
            crew.submit({"seconds": rest}, "third", owner="a")
            self.assertTrue(home.busy)
            other.finish(1.0)
            self.assertEqual(crew.place("a", "riddle"), (other, 5.0) if moves else None)

    def test_an_answer_goes_ahead_of_other_peoples_searches_but_not_without_end(self):
        crew = Crew(2, worker=Still)
        crew.claim("b", {1: 0.0})
        crew.had.update(a=AHEAD - 1, b=0.0)
        crew.active.add("a")
        self.assertIsNone(crew.place("a"))                      # b has had less, so its search comes first
        self.assertIsNotNone(crew.place("a", ahead=AHEAD))
        crew.had["a"] = AHEAD + 1
        self.assertIsNone(crew.place("a", ahead=AHEAD))
        self.assertIsNotNone(crew.place("a", short=True))       # the worker for short work serves whoever comes
        self.now += 2                                           # b has not been heard of since
        self.assertIsNotNone(crew.place("a"))

    def test_a_search_of_another_project_pauses_for_an_answer(self):
        crew = Crew(3, worker=Still)
        theirs = [crew.submit({"seconds": 10.0}, f"b{i}", owner="b") for i in range(2)]
        self.assertIsNone(crew.place("a", ahead=AHEAD))
        self.assertIs(crew.make_way("a", AHEAD), theirs[0])
        self.assertIs(crew.make_way("a", AHEAD), theirs[1])     # never the same one twice
        self.assertIsNone(crew.make_way("a", AHEAD))


class Moving(hand.ByHand):
    """What the controller makes of it."""

    def setUp(self):
        super().setUp()
        self.mind.crew = self.crew = Crew(3, worker=Still)
        kid = self.state.add("kind", title="a riddle", words=["brine"], gap=[], spent=0.0)
        self.mind.learn_examples(kid, self.shown(lambda a, b: (a * b + 7 * a) % 11), "worked example")
        self.request = self.asked(kid, hand.SAY(3, 5), deadline=time.time() + 60)
        self.turn("reading")

    def under_way(self):
        return {w.action: (w, f.worker) for f, w in self.mind.running.items()}

    def finish(self, action, seconds):
        work, worker = self.under_way()[action]
        out = {"found": [], "guesses": [], "nearly": [], "lessons": [], "done": False, "partial": 0, "effort": {}, "faults": [], "goals": 1, "lacking": None, "cut": False,
               "seconds": seconds, "worked": worker.keys.get(worker.key, 0.0) + seconds}
        future = worker.future
        worker.freed(worker, out)
        future.set_result(out)
        return work, worker

    def take(self):
        """Somebody else, who has had nothing so far, takes the worker that has just been left."""
        self.crew.submit({"seconds": 20.0}, "theirs", owner="someone")

    def test_a_search_moves_with_time_to_catch_up_and_only_new_work_counts(self):
        self.mind.cycle()
        self.assertEqual(sorted(self.under_way()), ["attempt", "explore"])
        attempt, home = self.finish("attempt", 1.0)
        self.take()
        self.assertTrue(home.busy)
        _, other = self.finish("explore", 1.5)
        self.mind.cycle()                                       # to catch up with one second is worth it for the more promising search
        (action, (moved, worker)), = self.under_way().items()
        self.assertEqual((action, worker, moved.again, moved.task["seconds"]), ("attempt", other, 1.0, 4.0))
        self.assertEqual(self.crew.claims[self.mind.owner][1], {other.index: 0.0, home.index: 1.5})
        before = attempt.brief.spent
        self.finish("attempt", 4.0)
        self.mind.cycle()
        self.assertEqual(attempt.brief.spent - before, 3.0)

    def test_a_search_far_ahead_is_left_to_its_own_worker(self):
        self.mind.cycle()
        _, home = self.finish("attempt", 9.0)
        self.take()
        _, other = self.finish("explore", 1.5)
        self.mind.cycle()
        (action, (work, worker)), = self.under_way().items()
        self.assertEqual((action, worker, work.again), ("explore", other, 0.0))
        self.assertEqual(self.crew.claims[self.mind.owner][1], {home.index: 0.0, other.index: 9.0})
        self.state.set("request", self.request, deadline=time.time() + 10)
        self.mind.cycle()                                       # there is no time left to catch up, so only its own worker will do
        self.assertEqual(self.crew.claims[self.mind.owner][1], {home.index: 0.0})


if __name__ == "__main__":
    main()
