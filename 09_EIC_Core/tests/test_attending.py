"""A case that is stayed with: what is owed is looked at though nobody asks, through a pause, a stop and a crash."""
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
import os
import sys
import tempfile
import unittest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice"), str(HERE / "tests")]
import test_control as control
from test_control import ZERO, at, step
from eic.foundation import EIC
from eic.foundation.effects import DONE, UNCLEAR, WAITING, reviewed
from eic.foundation.elapsed import instant
from eic.foundation.shadow import Numeric, Same


class Feed:
    """A source that says each thing when its moment comes, and anything again that is asked for."""

    def __init__(self, name="a"):
        self.name, self.says, self.fails, self.asked, self.now = name, [], None, [], lambda: ZERO

    def add(self, n, when, value, entity="x", field="level", heard=None, **more):
        self.says.append((at(when if heard is None else heard),
                          dict(event_id=f"{self.name}{n}", sequence=n, entity=entity, field=field, value=value, unit="",
                               event_time_utc=at(when).isoformat(), clock_error=0.0, valid_interval=(at(when).isoformat(), None),
                               quality="missing" if value is None else "good", evidence_id="e", **more)))

    def read(self, after, missing):
        self.asked.append((after, tuple(missing)))
        if self.fails:
            raise self.fails
        return [s for when, s in self.says if when <= self.now() and (s.get("sequence", after + 1) > after or s["sequence"] in missing)]


class Base(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.time, self.world, self.eic, self.naps = ZERO.timestamp(), control.World(), None, []
        self.way = control.Way("one", [[step()]], {"valve": 0.1, None: 0.9})
        self.feed, self.other = Feed(), Feed("b")
        for f in (self.feed, self.other):
            f.now = lambda: ZERO + timedelta(seconds=self.time - ZERO.timestamp())
        self.start()
        self.leave()

    def start(self, ways=True):
        """As after a restart: another process, which has only what is on disk."""
        if self.eic:
            self.eic.record.close()
        self.eic = EIC(os.path.join(self.folder.name, "case.db"), {"move": self.world}, clock=lambda: self.time)
        self.addCleanup(self.eic.record.close)
        self.there = self.eic.attend("c", [self.feed, self.other], [lambda log: self.way] if ways else ())
        self.case = self.there.case

    def leave(self):
        self.eic.outside.grant("g", "owner", "move", "valve", 9000, 9)

    def sleep(self, seconds):
        self.assertGreater(seconds, 0)
        self.naps.append(seconds)
        self.time += seconds

    def stay(self, seconds, **more):
        return self.there.run(seconds, sleep=self.sleep, **more)

    def key(self):
        return self.world.did[0][0]

    def once(self):
        """Wants its step only until it was made, like a way of thinking that sees that it is done."""
        def propose(revision, at):
            return [] if self.world.did else [control.course(revision, step(), model="one", expires=9000)]
        self.way.propose = propose


class Following(Base):
    def test_an_outcome_is_looked_at_when_it_is_due_though_nobody_asks(self):
        self.once()
        self.feed.add(1, 4, 5)
        self.stay(30, every=5)
        review = self.case.value(f"review:{self.key()}")
        self.assertEqual((len(self.world.did), review["found"], review["as_expected"], self.eic.owed()), (1, 5, True, []))

    def test_it_wakes_for_what_is_due_and_not_only_when_it_happens_to_look(self):
        self.once()
        self.stay(3600, every=3600)
        due = instant(self.eic.owed()[0]["due"])
        asked = [c for c in self.case.claims() if c.name.startswith("review due:")]
        self.assertEqual((len(asked), self.world.calls), (1, 1))
        self.assertLess(self.naps[0], (due - ZERO).total_seconds() + 1)

    def test_a_paused_or_stopped_case_makes_no_new_step_and_still_follows_up(self):
        for state in ("paused", "stopped", "done"):
            with self.subTest(state):
                self.setUp()
                self.there.turn()
                self.case.set(state)
                self.way.steps = [[step("s2")]]
                self.feed.add(1, 4, 5)
                self.stay(30, every=5)
                self.assertEqual((len(self.world.did), self.case.value(f"outcome:{self.key()}"), self.eic.owed()), (1, 5, []))

    def test_a_finished_case_is_over_only_when_nothing_is_owed(self):
        self.there.turn()
        self.case.set("done")
        self.assertFalse(self.there.over())
        self.feed.add(1, 4, 5)
        self.stay(9000, every=5)
        self.assertTrue(self.there.over())
        self.assertLess(self.time - ZERO.timestamp(), 100)          # it did not wait for the whole time it was given

    def test_another_process_goes_on_with_what_is_owed_without_any_way_of_thinking(self):
        self.there.turn()
        self.feed.add(1, 4, 5)
        self.time += 5
        self.start(ways=False)
        self.assertEqual([d["case"] for d in self.eic.owed()], ["c"])
        self.stay(100, every=5)
        self.assertEqual((len(self.world.did), self.case.value(f"outcome:{self.key()}")), (1, 5))

    def test_a_duty_held_by_a_worker_that_died_is_taken_over_when_its_lease_ends(self):
        self.there.turn()
        self.feed.add(1, 4, 5)
        self.time += 20
        self.assertTrue(self.there.one.duties.lease(self.key(), "the one that died", 60))
        self.start(ways=False)
        self.assertEqual(self.there.turn().followed, ())
        self.assertAlmostEqual(self.there.wake().timestamp(), self.time + 60, places=3)
        self.stay(200, every=3600)
        self.assertEqual((self.case.value(f"outcome:{self.key()}"), self.eic.owed()), (5, []))

    def test_a_crash_while_sending_is_found_out_before_anything_else_is_done(self):
        self.world.trouble = "dies before"
        with self.assertRaises(control.Died):
            self.there.turn()
        self.start()
        self.way.steps = [[step("s2")]]
        self.stay(5)
        self.assertEqual((self.world.calls, self.eic.outside.duties()[0]["phase"], len(self.eic.owed())), (1, UNCLEAR, 1))


class Hearing(Base):
    def test_a_source_that_fails_or_talks_nonsense_holds_up_no_other(self):
        self.way.steps = []
        self.feed.fails = TimeoutError("no line")
        self.other.add(1, 0, 7)
        self.other.says.append((ZERO, dict(event_id="odd", sequence=2)))
        self.there.turn()
        self.assertEqual((self.there.log.see("x", "level").value, self.case.value("silent:a")), (7, "TimeoutError: no line"))
        self.assertTrue(self.case.value("unreadable:b:odd"))
        rev = self.case.rev
        self.there._hear(self.feed), self.there._hear(self.other)
        self.assertEqual(self.case.rev, rev)                        # the same trouble again is no news
        self.feed.fails = None
        self.there.turn()
        self.assertEqual(self.case.claims("silent:a"), [])

    def test_a_number_that_was_skipped_is_asked_for_and_taken_when_it_comes(self):
        self.way.steps = []
        self.feed.add(1, 0, 1)
        self.feed.add(3, 2, 3)
        self.feed.add(2, 1, 2, heard=5)
        self.stay(8)
        self.assertIn((3, (2,)), self.feed.asked)
        self.assertEqual((self.there.log.gaps("a"), self.there.log.see("x", "level", at=at(1.5)).value), ([], 2))

    def test_what_a_source_repeats_is_neither_news_nor_a_contradiction(self):
        self.way.steps = []
        self.feed.read = lambda after, missing: [s for _, s in self.feed.says]
        self.feed.add(1, 0, 5)
        self.there.turn()
        self.feed.add(2, 0, 6, field="other")
        self.there.turn()
        rev = self.case.rev
        self.assertEqual((self.there.turn().heard, self.case.rev, self.there.log.see("x", "level").known), (0, rev, True))


class Acting(Base):
    def test_it_thinks_again_on_news_and_not_without(self):
        self.way.expects = {"valve": 0.9, None: 0.1}                # so nothing is done
        thought, propose = [], self.way.propose
        self.way.propose = lambda *a: thought.append(a) or propose(*a)
        self.feed.add(1, 20, 5)
        self.stay(40)
        self.assertEqual(len(thought), 2)

    def test_without_leave_it_waits_without_spinning_and_goes_on_when_leave_is_given(self):
        self.once()
        self.eic.outside.revoke("g")
        turns = self.stay(10)
        self.assertEqual((self.world.calls, turns[-1].sent.state), (0, WAITING))
        self.assertLess(len(self.naps), 13)
        self.leave()
        self.assertEqual(self.there.turn().sent.state, DONE)

    def test_a_step_with_a_later_start_is_made_at_its_time(self):
        self.way.steps = [[step(start=(7.5, 20))]]
        self.stay(8, every=5)
        self.assertEqual(len(self.world.did), 1)
        self.assertAlmostEqual(sum(self.naps[:2]), 7.5, places=3)

    def test_the_owner_can_end_it_at_any_look(self):
        self.stay(100, stopped=lambda: len(self.naps) >= 3)
        self.assertEqual(len(self.naps), 3)


class Tries(Base):
    """The limit on repairs that did not work counts what was read back, and a restart does not hand the tries out anew."""

    def failed(self):
        brief = dict(moves=dict(open=dict(kind="act"), look=dict(kind="test")))
        same = [Same("open", (), "move", "valve", {"with": {}}), Same("look", (), "move", "glass", {"with": {}})]
        return Numeric(None, self.there.log, {}, at(0), brief, same)._failed()

    def test_repairs_in_a_row_that_failed_are_counted_from_the_record(self):
        found = []
        for n, value in enumerate((9, 9, 5, 9)):                    # the forecast is 4 to 6
            begins = 100 * n
            self.time = at(begins).timestamp()
            self.way.propose = lambda rev, now, n=n, b=begins: [control.course(
                rev, step(f"s{n}", body={"with": {}, "occurrence": f"s{n}"}, start=(b, b + 50)), model="one", expires=b + 60)]
            self.there.turn()
            found.append(self.failed())                             # what came of it is not known yet
            self.feed.add(n + 1, begins + 4, value)
            self.case.set("paused")
            self.stay(50, every=10)
            self.case.set("open")
            self.start()
            found.append(self.failed())
        self.assertEqual([fits for *_, fits in reviewed(self.case)], [False, False, True, False])
        self.assertEqual(found, [0, 1, 1, 2, 2, 0, 0, 1])

    def test_the_limit_then_stops_the_controller(self):
        from develop import STAKE
        from eic.controller import Controller
        from eic.contracts import Reading
        eic, brief = Controller(None, STAKE, (), None), dict(ticks=60, moves={}, signals=[])
        for tries, stops in ((STAKE.max_tries, False), (STAKE.max_tries + 1, True)):
            eic.failed(tries)
            self.assertEqual(bool(eic._regulate(brief, (Reading(4, {}),)).stop), stops)


class Whole(unittest.TestCase):
    """The numeric controller on an artificial system that does not wait for it, with every move going out the one way."""

    @classmethod
    def setUpClass(cls):
        from develop import practice
        cls.practice = practice(30)

    def stay(self, seed, cause):
        from develop import STAKE
        from live import ACTION, Live
        from synthetic import SyntheticWorld
        from eic import cases
        from eic.controller import Controller
        from eic.ontology import load
        idle = cases.run(SyntheticWorld(seed=seed, cause=cause), seed=seed)[1]
        world = SyntheticWorld(seed=seed, cause=cause)
        live = Live(world, seed, ZERO.timestamp())
        eic = EIC(outside={ACTION: live}, clock=live.clock)
        self.addCleanup(eic.record.close)
        for move in world.moves:
            eic.outside.grant(f"g {move}", "owner", ACTION, move, 1000, 99)
        output = next(s for s, role in world.roles.items() if role == STAKE.protect)
        there = eic.attend("c", [live], [live.adviser(Controller(load(), STAKE, self.practice, None), live.port._names[output])])
        turns = there.run(75, sleep=live.sleep)
        return SimpleNamespace(world=world, live=live, eic=eic, case=there.case, turns=turns, idle=idle)

    def test_a_fault_is_put_right_and_every_move_is_followed_up(self):
        got = self.stay(61000, "alpha")
        self.assertIsNotNone(got.world.repaired_at)
        self.assertLess(got.world.harm, 0.5 * got.idle)
        effects = [dict(r) for r in got.eic.record.db.execute("SELECT key, phase, outcome FROM effects")]
        owed = {r["operation"]: dict(r) for r in got.eic.record.db.execute("SELECT * FROM owed")}
        self.assertEqual({e["key"] for e in effects}, set(got.live.made))
        for e in effects:
            self.assertEqual(e["phase"], DONE)
            with self.subTest(e["key"]):                            # settled, or a person was asked and told why
                settled = e["outcome"] is not None and got.case.value(f"review:{e['key']}") is not None
                self.assertTrue(settled or owed[e["key"]]["why"] and got.case.value(f"review due:{e['key']}"))
        self.assertTrue(any(e["outcome"] is not None for e in effects))
        silent = [c.value["silent"] for c in got.case.claims() if c.name.startswith("choice:")]
        self.assertEqual([s for s in silent if s], [])

    def test_a_healthy_system_is_left_as_it_is(self):
        got = self.stay(61001, "none")
        kinds = {got.world.moves[r["target"]].kind for r in got.eic.record.db.execute("SELECT target FROM effects")}
        self.assertEqual(got.world.harm, 0)
        self.assertLessEqual(kinds, {"test"})


if __name__ == "__main__":
    unittest.main()
