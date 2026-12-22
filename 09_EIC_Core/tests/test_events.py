"""Readings that come early, late, twice, wrong or not at all, elapsed time in steps, deadlines, and duties that last."""
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path
import os
import random
import tempfile
import unittest

from eic.foundation.duties import MET, Duties
from eic.foundation.elapsed import Pace, Unmeasured, deadline, instant, situations
from eic.foundation.events import (BAD, CLOCK, CONFLICT, CORRECTION, DISPUTED, DUPLICATE, GOOD, KNOWN, LATE, MISSING, NEW, STALE,
                                   SUSPECT, UNSEEN, Log, event)
from eic.foundation.explore import Engine
from eic.foundation.record import Record, Stale
from eic.foundation.systems import load

ZERO = datetime(2030, 1, 1, tzinfo=timezone.utc)


def at(seconds):
    return ZERO + timedelta(seconds=seconds)


def said(n, when, value, source="a", entity="x", field="level", heard=None, quality=GOOD, **more):
    """Reading number n of a source, taken at `when` seconds."""
    return event(**{**dict(case="c", revision=0, event_id=f"{source}{n}", source=source, sequence=n, entity=entity, field=field, value=value,
                           unit="cm", event_time_utc=at(when).isoformat(), received_utc=at(when if heard is None else heard).isoformat(),
                           clock_error=0.0, valid_interval=(at(when).isoformat(), None), quality=quality, evidence_id=f"file{n}"), **more})


class Readings(unittest.TestCase):
    def setUp(self):
        self.record = Record()
        self.case = self.record.open("c")
        self.log = Log(self.case, ("a", "b"), units=dict(cm=("m", "0.01"), m=("m", 1)))

    def test_the_value_and_unit_given_are_kept_and_compared_in_one_unit(self):
        self.log.take(said(1, 0, 250))
        seen = self.log.see("x", "level")
        self.assertEqual((seen.status, seen.value, seen.unit), (KNOWN, 2.5, "m"))
        self.assertEqual((self.log.events()[0][1].value, self.log.events()[0][1].unit), (250, "cm"))
        self.log.take(said(1, 0, 2.5, source="b", unit="m"))
        self.assertEqual(self.log.see("x", "level").status, KNOWN)
        self.log.take(said(2, 1, 250, source="b", unit="paces"))
        self.log.take(said(2, 1, 250))
        self.assertEqual(self.log.see("x", "level").status, CONFLICT)           # a unit nobody declared agrees with nothing

    def test_said_twice_counts_once_and_does_not_change_the_case(self):
        self.assertEqual(self.log.take(said(1, 0, 5)).sort, NEW)
        rev = self.case.rev
        self.assertEqual(self.log.take(said(1, 0, 5, heard=900)).sort, DUPLICATE)
        self.assertEqual((self.case.rev, len(self.log.events())), (rev, 1))

    def test_one_name_for_two_readings_makes_neither_believed(self):
        self.log.take(said(1, 0, 5))
        for other in (said(1, 0, 6), said(1, 0, 6)):
            took = self.log.take(other).sort
        self.assertEqual(took, DUPLICATE)
        self.assertFalse(self.log.see("x", "level").known)
        self.assertEqual(self.case.claims("now:x.level"), [])
        self.log.take(said(1, 0, 7, source="b"))
        self.assertEqual(self.log.take(said(1, 0, 8, source="b", event_id="another")).sort, DISPUTED)      # the same place in its count
        self.assertFalse(self.log.see("x", "level").known)

    def test_the_order_of_arrival_does_not_matter_to_the_picture(self):
        rows = [said(n, n * 10, n * n, heard=500) for n in range(1, 8)] + [said(9, 30, 77, heard=500), said(10, 45, None, heard=500, quality=MISSING)]
        looks = set()
        for seed in range(6):
            random.Random(seed).shuffle(rows)
            log = Log(Record().open("c"), ("a",), units=dict(cm=("m", "0.01")))
            for e in rows:
                log.take(e)
            looks.add(tuple((log.see("x", "level", at(t)).status, log.see("x", "level", at(t)).value) for t in range(0, 80, 5)))
        self.assertEqual(len(looks), 1)
        self.assertIn((KNOWN, 0.77), next(iter(looks)))

    def test_a_missing_or_doubted_reading_is_not_filled_in_from_the_one_before(self):
        self.log.take(said(1, 0, 5))
        for n, quality in ((2, MISSING), (3, SUSPECT), (4, BAD)):
            self.log.take(said(n, n, None if quality == MISSING else 9, quality=quality))
            self.assertIsNone(self.log.see("x", "level").value)
        self.assertEqual(self.log.see("x", "level", at(1)).value, 0.05)
        self.assertEqual(self.log.see("y", "level").status, UNSEEN)
        account = self.log.account()["a"]
        self.assertEqual((account["heard"], account["usable"]), (4, 1))

    def test_a_number_skipped_by_the_source_is_known_to_be_missing(self):
        for n in (1, 2, 5):
            self.log.take(said(n, n, n))
        self.assertEqual(self.log.gaps("a"), [3, 4])

    def test_a_reading_holds_only_as_long_as_its_source_says(self):
        self.log.take(said(1, 0, 5, valid_interval=(at(0).isoformat(), at(10).isoformat())))
        self.assertEqual([self.log.see("x", "level", at(t)).status for t in (10, 11)], [KNOWN, STALE])

    def test_sources_that_differ_are_a_conflict_unless_the_owner_calls_it_near(self):
        self.log.take(said(1, 0, 5))
        self.log.take(said(1, 0, 6, source="b"))
        self.assertEqual(self.log.see("x", "level").status, CONFLICT)
        self.assertEqual(Log(self.case, ("a", "b"), self.log.units, near=dict(level=0.02)).see("x", "level").status, KNOWN)

    def test_a_late_reading_changes_only_what_it_touches(self):
        self.log.take(said(1, 0, 5))
        self.log.take(said(2, 20, 8))
        self.log.take(said(3, 0, 1, entity="y"))
        self.case.learn("from now", 1, "inferred", "EIC", ["now:x.level"])
        self.case.learn("from the course", 1, "inferred", "EIC", ["series:x.level"])
        self.case.learn("elsewhere", 1, "inferred", "EIC", ["series:y.level", "now:y.level"])
        took = self.log.take(said(4, 10, 6, heard=30))
        self.assertEqual((took.sort, took.changed), (LATE, (("x", "level"),)))
        self.assertEqual([bool(self.case.claims(n)) for n in ("from now", "from the course", "elsewhere")], [True, False, True])
        self.log.take(said(5, 20, 9, heard=31))
        self.assertFalse(self.case.claims("from now"))
        self.assertTrue(self.case.claims("elsewhere"))

    def test_a_correction_leaves_what_was_known_at_a_choice_as_it_was(self):
        self.log.take(said(1, 0, 5))
        self.log.remember("first", [("x", "level")], at(5))
        cut = self.log.cutoff()
        took = self.log.take(said(2, 0, 50, heard=9))
        self.assertEqual((took.sort, took.revisit), (CORRECTION, ("first",)))
        self.assertEqual(self.case.value("knew:first")["knew"][0]["value"], 0.05)
        self.assertEqual((self.log.see("x", "level", at(5), cut).value, self.log.see("x", "level", at(5), at(5)).value), (0.05, 0.05))
        self.assertEqual(self.log.see("x", "level", at(5)).value, 0.5)
        self.assertEqual(self.case.value("revisit:first:x.level")["was"]["value"], 0.5)
        self.assertEqual(self.log.take(said(3, 100, 7)).revisit, ())             # what came after it is no reason to look again

    def test_a_clock_that_was_wrong_is_put_right_for_its_own_source_only(self):
        self.log.take(said(1, 100, 5, heard=70))
        self.assertFalse(self.log.see("x", "level").known)                       # heard of before it happened
        self.log.take(said(1, 60, 6, source="b"))
        self.log.take(said(9, 200, 40, source="b", entity="a", field=CLOCK, unit="s", valid_interval=(at(0).isoformat(), at(150).isoformat())))
        self.assertEqual(self.log.see("x", "level", at(60)).status, CONFLICT)     # both spoke of second 60
        self.log.take(said(2, 300, 5, heard=300))
        self.assertEqual(self.log.see("x", "level").when, at(300))               # outside the time it was said for

    def test_only_a_named_source_and_the_right_revision_get_in(self):
        for wrong in (said(1, 0, 1, source="stranger"), said(1, 0, 1, case="other")):
            with self.assertRaises(PermissionError):
                self.log.take(wrong)
        with self.assertRaises(ValueError):
            self.log.take(said(1, 0, 1, revision=99))
        with self.assertRaises(Stale):
            self.log.take(said(1, 0, 1), expected=self.case.rev + 1)
        self.assertEqual(self.case.rev, 0)

    def test_what_is_not_said_is_refused_and_not_filled_in(self):
        for change in (dict(value=None), dict(value=float("nan")), dict(quality="fine"), dict(clock_error=None), dict(unit=None), dict(evidence_id=""),
                       dict(event_time_utc="2030-01-01T00:00:00"), dict(value=3, quality=MISSING), dict(sequence=True)):
            with self.subTest(change), self.assertRaises(ValueError):
                said(1, 0, **{"value": 1, **change})
        e = said(1, 0, 1, event_time_utc="2030-01-01T02:00:00+02:00")
        self.assertEqual((instant(e.event_time_utc), e.offset), (ZERO, "+0200"))


class Elapsed(unittest.TestCase):
    def test_the_example_of_two_second_steps(self):
        pace = Pace(2)
        self.assertEqual([(p.ticks, p.left) for p in pace.passed(7)], [(3, (1, 1))])
        self.assertEqual([(p.ticks, p.left) for p in pace.passed(5.8, 7.1)],
                         [(2, (Fraction("1.8"), 2)), (3, (0, Fraction("1.1")))])

    def test_what_is_left_over_counts_in_the_next_wait(self):
        pace, total, left = Pace(2), 0, (0, 0)
        for _ in range(10):
            only, = pace.passed(0.7, into=left)
            total, left = total + only.ticks, only.left
        self.assertEqual((total, left), (3, (1, 1)))
        self.assertEqual([p.ticks for p in pace.passed(1, into=(0.5, 1.5))], [0, 1])

    def test_every_real_wait_is_among_the_answers(self):
        rng = random.Random(1)
        for _ in range(300):
            every, into, wait = Fraction(rng.randint(1, 50), 10), Fraction(rng.randint(0, 100), 100), Fraction(rng.randint(0, 900), 10)
            into *= every * Fraction(99, 100)
            off = Fraction(rng.randint(0, 30), 10)
            real = (wait + into) // every
            found = Pace(every).passed(max(0, wait - off), wait + off, into=(into, into))
            match = next(p for p in found if p.ticks == real)
            self.assertTrue(match.left[0] <= wait + into - real * every <= match.left[1])

    def test_outside_what_the_model_was_checked_for_it_says_so(self):
        with self.assertRaises(Unmeasured):
            Pace(2, most=60).passed(50, 61)
        with self.assertRaises(Unmeasured):
            Pace(2).passed(5, 4)
        self.assertEqual(Pace("0.1").round_trip(3), Fraction(3, 10))

    def test_a_hard_limit_is_judged_in_every_number_of_steps_that_fits(self):
        system = load(dict(name="kiln", kinds=dict(k=1), exact=["k"], stores=[dict(name="age", index=["k"], value="0..9", held="nobody", runs="up")],
                           moves=[], limits=[dict(name="not over", params=dict(k="k"), holds="age[k] < 3")]))
        engine = Engine(system)
        led = situations(engine, [engine.start], Pace(2).passed(5.8, 7.1))
        self.assertEqual({n: [engine.broken(s) >= 0 for s in b] for n, b in led.items()}, {2: [False], 3: [True]})


class Deadlines(unittest.TestCase):
    def test_a_local_time_that_comes_twice_is_used_only_where_it_makes_no_difference(self):
        twice = deadline("2026-10-25T02:30:00", "Europe/Berlin")
        self.assertEqual([i.hour for i in twice.instants], [0, 1])
        for hour, minute, kept in ((0, 10, True), (0, 45, None), (1, 45, False)):
            self.assertIs(twice.kept(datetime(2026, 10, 25, hour, minute, tzinfo=timezone.utc)), kept)

    def test_a_local_time_that_is_skipped_and_one_without_a_zone(self):
        self.assertIn("skipped", deadline("2026-03-29T02:30:00", "Europe/Berlin").why)
        self.assertEqual(len(deadline("2026-06-01T02:30:00", "Europe/Berlin").instants), 1)
        self.assertEqual(len(deadline("2026-10-25T02:30:00+01:00").instants), 1)
        for given, zone in (("2026-06-01T02:30:00", None), ("2026-06-01T02:30:00", "Nowhere/Town")):
            with self.assertRaises(Unmeasured):
                deadline(given, zone)

    def test_an_end_that_is_itself_uncertain_can_leave_it_open(self):
        self.assertIsNone(deadline("2026-06-01T00:00:10+00:00").kept("2026-06-01T00:00:05+00:00", "2026-06-01T00:00:15+00:00"))


class Owed(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "case.db")
        self.time = 0.0
        self.start()

    def start(self):
        """As after a restart: everything read again from disk."""
        if hasattr(self, "record"):
            self.record.close()
        self.record = Record(self.path)
        self.addCleanup(self.record.close)
        self.case = self.record.open("c")
        self.log = Log(self.case, ("a", "b"))
        self.duties = Duties(self.record, lambda: self.time)

    def owe(self, id="d", operation=None, window=(10, 20)):
        return self.duties.owe(self.case, id, "x", "level", at(window[0]), at(window[1]), at(25), "the owner", operation)

    def look(self, id="d", now=30):
        self.assertTrue(self.duties.lease(id, "me", 5))
        return self.duties.check(id, self.log, "me", at(now))

    def test_a_missing_reading_never_closes_it_and_restarts_ask_once(self):
        self.owe()
        self.log.take(said(1, 15, None, quality=MISSING))
        for _ in range(3):
            self.assertFalse(self.look().met)
            self.start()
        asked = [h for h in self.case.history() if h["what"] == "learned" and h["name"] == "review due:d"]
        self.assertEqual((len(asked), len(self.duties.open())), (1, 1))

    def test_pausing_stopping_and_finishing_the_case_leave_it_standing(self):
        self.owe()
        for state in ("paused", "stopped", "done"):
            self.case.set(state)
            self.start()
            self.owe()                                                           # asked for again, it is still the one duty
            self.assertEqual([d["id"] for d in self.duties.open(self.case, at(30))], ["d"])
        self.log.take(said(1, 15, 4))
        found = self.look()
        self.assertEqual((found.met, found.value, self.duties.row("d")["state"]), (True, 4, MET))

    def test_only_a_reading_surely_inside_the_window_counts(self):
        self.owe()
        for n, when, off in ((1, 5, 0), (2, 25, 0), (3, 19, 3.0)):
            self.log.take(said(n, when, 4, clock_error=off))
            self.assertFalse(self.look().met)
        self.log.take(said(9, 12, 4, clock_error=1.0))
        self.assertTrue(self.look().met)

    def test_sources_that_contradict_each_other_leave_it_open(self):
        self.owe()
        self.log.take(said(1, 15, 4))
        self.log.take(said(1, 15, 9, source="b"))
        self.assertFalse(self.look().met)

    def test_two_equal_actions_get_their_own_outcomes_whatever_order_they_come_in(self):
        self.owe("one", "op1")
        self.owe("two", "op2")
        self.log.take(said(1, 15, 4))
        self.assertIn("several", self.look("one").why)
        self.log.take(said(3, 18, 8, operation_id="op2"))
        self.log.take(said(2, 14, 6, operation_id="op1"))
        self.assertEqual([self.look(i).value for i in ("one", "two")], [6, 8])

    def test_a_lease_keeps_a_second_worker_out_until_it_runs_out(self):
        self.owe()
        self.assertTrue(self.duties.lease("d", "me", 5))
        self.assertFalse(self.duties.lease("d", "you", 5))
        self.assertFalse(self.duties.check("d", self.log, "you", at(30)).met)
        self.time = 6
        self.start()
        self.assertTrue(self.duties.lease("d", "you", 5))


if __name__ == "__main__":
    unittest.main()
