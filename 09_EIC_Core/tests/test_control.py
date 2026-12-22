"""Two ways of thinking about one case, one choice, and one place that sends: nothing twice, nothing stale, nothing made up."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
import os
import random
import re
import sys
import tempfile
import unittest

HERE = Path(__file__).parents[1]
sys.path[:0] = [str(HERE), str(HERE / "practice")]
from eic.foundation import coordinate, shadow
from eic.foundation.coordinate import CANCELLED, CHOSEN, Coordinator
from eic.foundation.effects import DONE, REFUSED, UNCLEAR, WAITING, Outside
from eic.foundation.elapsed import Pace, deadline
from eic.foundation.events import MISSING, Log, event
from eic.foundation.proposals import COST, UNMET, Judged, Need, Proposal, Rival, Rules, Step, choose
from eic.foundation.record import Record
from eic.foundation.rules import TRUE
from eic.foundation.shadow import FINISHED, STARTED, Numeric, Same, Symbolic, readings
from eic.foundation.systems import load

ZERO = datetime(2030, 1, 1, tzinfo=timezone.utc)


def at(seconds):
    return ZERO + timedelta(seconds=seconds)


def said(n, when, value, entity="x", field="level", source="a", **more):
    return event(**{**dict(case="c", revision=0, event_id=f"{source}{n}", source=source, sequence=n, entity=entity, field=field, value=value, unit="",
                           event_time_utc=at(when).isoformat(), received_utc=at(when).isoformat(), clock_error=0.0,
                           valid_interval=(at(when).isoformat(), None), quality="good" if value is not None else MISSING, evidence_id="e"), **more})


def step(name="s1", target="valve", start=(0, 50), lasts=(1, 1), **more):
    return Step(**{**dict(occurrence=name, action="move", target=target, body={"with": {}}, start=tuple(at(t).isoformat() for t in start),
                          lasts=lasts, fallback="close it", expects=[4, 6], watch=("x", "level", 0, 10)), **more})


def course(rev, *steps, model="one", expires=100, **more):
    return Proposal("c", rev, model, steps, {}, {}, "close it", at(expires).isoformat(), **more)


class Way:
    """A way of thinking that proposes what it is told to, and expects of each target what it is told to."""

    def __init__(self, name, steps, expects):
        self.name, self.steps, self.expects = name, steps, expects

    def propose(self, revision, at):
        return [course(revision, *s, model=self.name) for s in self.steps]

    def rivals(self):
        return [Rival(self.name, "only", 1.0, lambda p: Judged(self.expects.get(p.first.target if p.steps else None)))]


class Died(BaseException):
    """The process ends here."""


class World:
    """An outside that keeps what it did. A reply can get lost, or the process can die, before or after it acts."""
    sure = False

    def __init__(self):
        self.did, self.held, self.calls, self.trouble, self.on_send = [], {}, 0, None, None

    def send(self, key, target, body):
        self.calls += 1
        if self.on_send:
            self.on_send(key)
        trouble, self.trouble = self.trouble, None
        if trouble in ("lost before", "dies before"):
            raise TimeoutError("no reply") if trouble == "lost before" else Died
        if trouble == "no":
            raise PermissionError("not now")
        self.did.append((key, target, body))
        self.held[key] = body
        if trouble in ("lost after", "dies after"):
            raise TimeoutError("no reply") if trouble == "lost after" else Died
        return dict(ok=key)

    def look(self, key, target):
        return self.held.get(key)


class Base(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.time, self.world, self.record = ZERO.timestamp(), World(), None
        self.ways, self.rules = [Way("one", [[step()]], {"valve": 0.1, None: 0.9})], Rules()
        self.start()
        self.leave()

    def start(self):
        """As after a restart: everything read again from disk."""
        if self.record:
            self.record.close()
        self.record = Record(os.path.join(self.folder.name, "case.db"))
        self.addCleanup(self.record.close)
        self.case = self.record.open("c")
        self.log = Log(self.case, ("a", "b"))
        self.outside = Outside(self.record, {"move": self.world}, clock=lambda: self.time)
        self.one = Coordinator(self.case, self.log, self.outside, self.rules, self.ways)

    def leave(self, target="valve", uses=9, seconds=900):
        self.outside.grant(f"g {target}", "owner", "move", target, seconds, uses)


class Sending(Base):
    def test_asked_many_times_it_is_made_once(self):
        id, _ = self.one.consider()
        self.assertEqual([self.one.send(id).state for _ in range(4)], [DONE] * 4)
        self.start()
        self.assertEqual((self.one.send(id).state, len(self.world.did)), (DONE, 1))

    def test_the_same_occurrence_chosen_again_is_not_made_again(self):
        self.one.send(self.one.consider()[0])
        self.log.take(said(1, 1, 5))
        id, _ = self.one.consider()
        self.assertEqual((self.one.send(id).state, len(self.world.did)), (CANCELLED, 1))
        self.ways[0].steps = [[step("s2")]]                       # wanted a second time, it is another action
        self.assertEqual((self.one.send(self.one.consider()[0]).state, len(self.world.did)), (DONE, 2))

    def test_news_cancels_what_was_not_sent(self):
        id, _ = self.one.consider()
        self.log.take(said(1, 0, 3))
        self.assertEqual((self.one.send(id).state, self.world.calls), (CANCELLED, 0))
        self.assertEqual(self.one.send(id).state, CANCELLED)

    def test_the_same_word_said_twice_is_no_news(self):
        self.log.take(said(1, 0, 3))
        id, _ = self.one.consider()
        self.log.take(said(1, 0, 3))
        self.assertEqual(self.one.send(id).state, DONE)

    def test_news_between_the_last_look_and_the_intention_still_stops_it(self):
        id, _ = self.one.consider()
        make = coordinate.Once.make

        def late(way, case, wish):
            self.log.take(said(1, 0, 3))
            return make(way, case, wish)
        with mock.patch.object(coordinate.Once, "make", late):
            self.assertEqual(self.one.send(id).state, CANCELLED)
        self.assertEqual((self.world.calls, self.one.duties.open()), (0, []))

    def test_one_worker_giving_up_a_choice_stops_another_about_to_send_it(self):
        id, _ = self.one.consider()
        other, make = Coordinator(self.case, self.log, self.outside, self.rules, self.ways), coordinate.Once.make

        def meanwhile(way, case, wish):
            other.resume()
            return make(way, case, wish)
        with mock.patch.object(coordinate.Once, "make", meanwhile):
            self.assertEqual(self.one.send(id).state, CANCELLED)
        self.assertEqual(self.world.calls, 0)

    def test_a_lost_reply_is_looked_up_and_blocks_new_plans_until_known(self):
        id, _ = self.one.consider()
        self.world.trouble = "lost before"
        self.assertEqual(self.one.send(id).state, UNCLEAR)
        for _ in range(3):
            self.start()
            self.assertEqual(self.one.send(id).state, UNCLEAR)
            self.assertIsNone(self.one.consider()[0])
        self.assertEqual((self.world.calls, len(self.one.duties.open())), (1, 1))

    def test_an_outside_that_can_prove_absence_gets_a_new_choice_and_not_the_old_one(self):
        self.world.sure = True
        id, _ = self.one.consider()
        self.world.trouble = "lost before"
        self.assertEqual(self.one.send(id).state, CANCELLED)
        self.assertEqual((self.world.calls, self.one.duties.open()), (1, []))
        self.assertEqual((self.one.send(self.one.consider()[0]).state, len(self.world.did)), (DONE, 1))

    def test_a_crash_on_either_side_of_the_act_is_found_out_and_never_repeated(self):
        for trouble, state in (("dies after", DONE), ("dies before", UNCLEAR)):
            with self.subTest(trouble):
                self.setUp()
                id, _ = self.one.consider()
                self.world.trouble = trouble
                with self.assertRaises(Died):
                    self.one.send(id)
                self.start()
                self.one.resume()
                self.assertEqual((self.one.row(id)["state"], self.world.calls, len(self.one.duties.open())), (state, 1, 1))

    def test_without_leave_or_when_refused_nothing_is_done(self):
        self.outside.revoke("g valve")
        id, _ = self.one.consider()
        found = self.one.send(id)
        self.assertEqual((found.state, self.world.calls), (WAITING, 0))
        self.assertIn("authority", found.why)
        self.leave()                                              # leave does not change the case, so the choice still holds
        self.world.trouble = "no"
        self.assertEqual((self.one.send(id).state, self.world.did, self.one.duties.open()), (REFUSED, [], []))

    def test_too_early_paused_too_late_and_stopped(self):
        self.ways[0].steps = [[step(start=(10, 20))]]
        id, _ = self.one.consider()
        self.assertEqual(self.one.send(id).state, CHOSEN)
        self.time += 21
        self.assertEqual(self.one.send(id).state, CANCELLED)
        self.ways[0].steps = [[step(start=(0, 900))]]
        self.time = ZERO.timestamp()
        id, _ = self.one.consider()
        self.case.set("paused")
        self.assertEqual((self.one.send(id).state, self.world.calls), (CANCELLED, 0))

    def test_only_the_first_step_is_made_and_the_rest_is_chosen_anew(self):
        self.leave("pump")
        self.ways[0].steps = [[step("s1"), step("s2", "pump", start=(60, 70))]]
        id, choice = self.one.consider()
        self.assertEqual(len(choice.chosen.steps), 2)
        self.one.send(id)
        self.assertEqual([t for _, t, _ in self.world.did], ["valve"])

    def test_messages_that_repeat_stop_short_and_come_late(self):
        """Many orders of trouble. Whatever happens: each occurrence at most once, no send for a case that has moved on,
        nothing sent from anywhere but the one way out, and no outcome that nobody read."""
        whole = make = Outside.make
        tried = 0
        for seed in range(80):
            rng = random.Random(seed)
            self.setUp()
            self.world.sure = bool(seed % 2)
            inside, chosen, wrong = [], {}, []

            def through(way, case, wish):
                inside.append(1)
                try:
                    return whole(way, case, wish)
                finally:
                    inside.pop()

            def check(key):
                nonlocal tried
                tried += 1
                revs = [r["rev"] for r in self.record.db.execute("SELECT rev FROM choices WHERE key=? AND state='going'", (key,))]
                if not inside or revs != [self.case.rev]:           # raised here it would pass for a lost reply
                    wrong.append((key, self.case.rev, revs))
            self.world.on_send = check
            count, heard = 0, 0
            with mock.patch.object(Outside, "make", through):
                for turn in range(40):
                    do = rng.choice(("consider", "send", "send", "again", "news", "twice", "late", "restart", "look", "trouble"))
                    self.time += rng.random()
                    now = self.time - ZERO.timestamp()
                    try:
                        if do == "consider":
                            count += rng.random() < 0.5
                            self.ways[0].steps = [[step(f"s{count}", start=(0, 900))]]
                            id, _ = self.one.consider()
                            if id:
                                chosen[id] = True
                        elif do in ("send", "again") and chosen:
                            self.one.send(rng.choice(list(chosen)) if do == "again" else list(chosen)[-1])
                        elif do in ("news", "late"):
                            heard += 1
                            when = now * (rng.random() if do == "late" else 1)
                            self.log.take(said(heard, when, rng.choice((5, 7, None)), received_utc=at(now).isoformat()))
                        elif do == "twice" and heard:
                            self.log.take(self.log.events()[-1][1])
                        elif do == "restart":
                            self.start()
                        elif do == "look":
                            self.one.follow_up()
                        elif do == "trouble":
                            self.world.trouble = rng.choice(("lost before", "lost after", "dies before", "dies after", "no"))
                    except Died:
                        self.start()
            self.assertEqual(wrong, [], seed)
            made = [b["occurrence"] for _, _, b in self.world.did]
            self.assertEqual(len(made), len(set(made)), seed)
            values = {e.value for _, e in self.log.events()}
            for r in self.record.db.execute("SELECT * FROM effects"):
                if r["outcome"] is not None:
                    self.assertIn(self.case.value(f"outcome:{r['key']}"), values - {None})
        self.assertIs(Outside.make, make)
        self.assertGreater(tried, 100)


class Afterwards(Base):
    def test_only_a_reading_becomes_an_outcome(self):
        self.one.send(self.one.consider()[0])
        key = self.world.did[0][0]
        self.time += 5
        self.log.take(said(1, 5, None))
        self.time += 20
        self.assertFalse(self.one.follow_up()[key].met)
        self.assertIsNone(self.outside.row(key)["outcome"])
        self.assertEqual(self.case.claims(f"outcome:{key}"), [])
        self.log.take(said(2, 6, 9, received_utc=at(26).isoformat()))
        self.case.set("stopped")
        self.assertTrue(self.one.follow_up()[key].met)
        review = self.case.value(f"review:{key}")
        self.assertEqual((review["found"], review["as_expected"], review["reopen"]), (9, False, True))

    def test_a_reading_within_what_was_foretold_fits(self):
        self.one.send(self.one.consider()[0])
        self.log.take(said(1, 4, 5.5))
        self.time += 25
        self.one.follow_up()
        self.assertTrue(self.case.value(f"review:{self.world.did[0][0]}")["as_expected"])


class Later(Base):
    """What was right when it was chosen or settled, and is not any more."""

    def sent(self):
        self.one.send(self.one.consider()[0])
        return self.world.did[0][0]

    def test_a_reading_that_got_too_old_or_a_deadline_too_near_stops_a_choice(self):
        short = (at(0).isoformat(), at(5).isoformat())
        for needs, rules, why in (((Need("x", "level", low=1),), Rules(), "not known"), ((), Rules(deadline=deadline(at(10).isoformat())), "too late")):
            with self.subTest(why):
                self.setUp()
                self.rules, self.ways[0].steps = rules, [[step(needs=needs)]]
                self.start()
                self.log.take(said(1, 0, 3, valid_interval=short))
                id, choice = self.one.consider()
                self.assertTrue(choice.chosen.steps)
                self.time += 30                                      # nothing new was heard, so the case is the same
                found = self.one.send(id)
                self.assertEqual((found.state, self.world.calls), (CANCELLED, 0))
                self.assertIn(why, found.why)

    def test_a_silence_after_a_contradiction_does_not_settle_it(self):
        key = self.sent()
        for one in (said(1, 4, 5), said(1, 4, 9, source="b"), said(2, 6, None)):
            self.log.take(one)
        self.time += 70
        found = self.one.follow_up()[key]
        self.assertEqual((found.met, self.outside.row(key)["outcome"]), (False, None))
        self.assertIn("contradict", found.why)

    def test_a_later_correction_changes_the_outcome_and_a_contradiction_takes_it_away(self):
        key = self.sent()
        self.log.take(said(1, 4, 5))
        self.time += 70
        self.assertTrue(self.one.follow_up()[key].met)
        rev = self.case.rev
        self.assertEqual((self.one.follow_up(), self.case.rev), ({}, rev))      # nothing new, nothing done
        self.log.take(said(2, 4, 99, received_utc=at(70).isoformat()))
        self.one.follow_up()
        review = self.case.value(f"review:{key}")
        self.assertEqual((review["found"], review["as_expected"], self.outside.row(key)["outcome"]), (99, False, "99"))
        self.log.take(said(1, 4, 5, source="b", received_utc=at(70).isoformat()))
        self.start()
        self.assertFalse(self.one.follow_up()[key].met)
        self.assertEqual((self.outside.row(key)["outcome"], self.case.claims(f"outcome:{key}"), len(self.one.duties.open())), (None, [], 1))

    def test_a_crash_between_settling_and_reviewing_loses_neither(self):
        key = self.sent()
        self.log.take(said(1, 4, 5))
        self.time += 70
        with mock.patch.object(Coordinator, "_review", side_effect=Died), self.assertRaises(Died):
            self.one.follow_up()
        self.start()
        self.assertTrue(self.one.follow_up()[key].met)
        self.assertEqual(self.case.value(f"outcome:{key}"), 5)

    def test_an_action_that_was_refused_is_no_rival_cause(self):
        self.world.trouble = "no"
        self.one.send(self.one.consider()[0])
        self.ways[0].steps = [[step("s2")]]
        self.one.send(self.one.consider()[0])
        self.log.take(said(1, 4, 5))
        self.time += 70
        self.assertTrue(self.one.follow_up()[self.world.did[0][0]].met)

    def test_a_forecast_of_several_values_is_read_as_the_way_out_reads_it(self):
        for may, fits in (((4, 5), True), ((6, 7), False)):
            with self.subTest(may):
                self.setUp()
                self.ways[0].steps = [[step(expects=dict(may_be={"x.level": list(may)}))]]
                key = self.sent()
                self.log.take(said(1, 4, 5))
                self.time += 70
                self.one.follow_up()
                self.assertIs(self.case.value(f"review:{key}")["as_expected"], fits)

    def test_a_disputed_word_on_a_clock_leaves_its_readings_doubted(self):
        for ahead in (100.0, 0.0):
            self.log.take(said(1, 4, ahead, entity="a", field="clock offset", source="b", unit="s"))
        self.log.take(said(1, 200, 5))
        self.assertFalse(self.log.see("x", "level").known)

    def test_a_way_that_stops_still_says_what_is_ruled_out(self):
        class Stops(Way):
            def propose(self, revision, at):
                raise RuntimeError("limit crossed")

            def rivals(self):
                return [Rival(self.name, "the limits", 1.0, lambda p: Judged(veto="limit crossed" if p.steps else ""))]
        self.ways.append(Stops("two", [], {}))
        self.assertEqual(self.one.consider()[1].chosen.steps, ())


class Choosing(Base):
    def pick(self, *proposals, rules=Rules(), rivals=(), reserved=()):
        return choose(proposals, rivals, rules, self.log, self.case.rev, at(0), reserved)

    def expects(self, name, odds=1.0, way="w", **loss):
        return Rival(way, name, odds, lambda p: Judged(loss.get(p.first.target if p.steps else "nothing")))

    def test_what_is_forbidden_or_cannot_be_done_is_out_however_good_it_looks(self):
        good = self.expects("g", valve=0.0, nothing=1.0)
        late = deadline(at(0.5).isoformat())
        unclear = deadline("2029-10-28T02:30:00", "Europe/Berlin")
        cases = [(step(), Rules(forbidden=(("move", None),)), "forbidden"),
                 (step(uses=(("power", 3),)), Rules(capacity=dict(power=2)), "more power"),
                 (step(uses=(("power", 1),)), Rules(), "nobody has said"),
                 (step(), Rules(deadline=late), "too late"),
                 (step(needs=(Need("x", "level", low=1),)), Rules(), "not known"),
                 (step(start=(-9, -5)), Rules(), "has passed"),
                 (step(fallback="x", start=(5, 2)), Rules(), "no possible time")]
        for s, rules, why in cases:
            with self.subTest(why):
                p = course(self.case.rev, s)
                got = self.pick(p, rules=rules, rivals=[good])
                self.assertEqual(got.chosen.steps, ())
                self.assertIn(why, " ".join(got.refused[p.id]))
        self.assertIsNone(unclear.kept(datetime(2029, 10, 28, 1, 0, tzinfo=timezone.utc)))
        there = replace(step(), start=("2029-10-28T00:45:00+00:00",) * 2)
        soon = choose([replace(course(self.case.rev, there), expires="2029-10-29T00:00:00+00:00")], [good], Rules(deadline=unclear), self.log,
                      self.case.rev, datetime(2029, 10, 28, 0, 45, tzinfo=timezone.utc))
        self.assertIn("comes twice", str(soon.refused))

    def test_two_uses_that_each_fit_do_not_fit_together(self):
        power = Rules(capacity=dict(power=3))
        good = self.expects("g", valve=0.0, nothing=1.0)
        one = course(self.case.rev, step(uses=(("power", 2),), start=(0, 1)))
        self.assertTrue(self.pick(one, rules=power, rivals=[good]).chosen.steps)
        self.assertFalse(self.pick(one, rules=power, rivals=[good], reserved=[("power", at(1), at(9), 2)]).chosen.steps)
        self.assertTrue(self.pick(one, rules=power, rivals=[good], reserved=[("power", at(5), at(9), 2)]).chosen.steps)

    def test_capacity_taken_by_what_is_under_way_is_not_given_out_again(self):
        self.rules = Rules(capacity=dict(power=3))
        self.ways = [Way("one", [[step(uses=(("power", 2),), lasts=(5, 9))]], {"valve": 0.1, "pump": 0.0, None: 0.9})]
        self.start()
        self.leave("pump")
        self.assertEqual(self.one.send(self.one.consider()[0]).state, DONE)
        self.ways[0].steps = [[step("s2", "pump", uses=(("power", 2),))]]
        self.assertEqual(self.one.consider()[1].chosen.steps, ())
        self.time += 10
        self.assertEqual(self.one.consider()[1].chosen.first.target, "pump")

    def test_the_owner_s_order_decides_a_trade_and_never_a_limit(self):
        dear, cheap = course(self.case.rev, step(), cost=9), course(self.case.rev, step("s2", "pump"), cost=1)
        rivals = [self.expects("g", valve=0.1, pump=0.2, nothing=0.9)]
        first = lambda rules: self.pick(dear, cheap, replace(cheap, says="x", steps=(step("s3", "drain"),), cost=0), rules=rules, rivals=rivals).chosen
        no = dict(forbidden=(("move", "drain"),))
        self.assertEqual(first(Rules(priorities=(UNMET, COST), **no)).first.target, "valve")
        self.assertEqual(first(Rules(priorities=(COST, UNMET), **no)).steps, ())             # nothing costs least of all
        self.assertEqual(first(Rules(priorities=(COST, UNMET), alike={COST: 1}, **no)).first.target, "pump")

    def test_within_a_way_by_odds_and_between_ways_by_the_worse(self):
        a, b = course(self.case.rev, step()), course(self.case.rev, step("s2", "pump"))
        rivals = [self.expects("p", 0.9, valve=0.0, pump=0.3, nothing=1.0), self.expects("q", 0.1, valve=1.0, pump=0.3, nothing=1.0)]
        got = self.pick(a, b, rivals=rivals)
        self.assertEqual(got.chosen.first.target, "valve")
        self.assertEqual([(d["prefers"]["does"], d["who"][0]["account"]) for d in got.disagreements], [([["move", "pump", {"with": {}}]], "q")])
        got = self.pick(a, b, rivals=[*rivals, self.expects("r", way="other", valve=0.8, pump=0.4, nothing=0.9)])
        self.assertEqual(got.chosen.first.target, "pump")

    def test_one_action_costs_the_same_whoever_proposes_it(self):
        dear, unsaid = course(self.case.rev, step(), cost=5), course(self.case.rev, step("s2"), model="two")
        got = self.pick(dear, unsaid, rivals=[self.expects("g", valve=0.1, nothing=0.9)])
        self.assertEqual([got.losses[p.id][COST] for p in (dear, unsaid)], [5, 5])

    def test_two_ways_at_one_revision_make_one_choice_and_their_disagreement_is_kept(self):
        self.leave("pump")
        self.ways += [Way("two", [[step("t1", "pump")]], {"valve": 0.5, "pump": 0.0, None: 0.9})]
        id, choice = self.one.consider()
        self.assertEqual((choice.chosen.first.target, choice.losses[choice.chosen.id][UNMET]), ("valve", 0.5))      # of pump, one expects the worst
        kept = [c.value for c in self.case.claims() if c.name.startswith("disagreement:")]
        self.assertTrue(kept and all(k["because"] and k["prefers"] and k["chosen"] for k in kept))
        self.one.send(id)
        self.assertEqual(len(self.world.did), 1)

    def test_a_way_that_fails_has_no_say_and_that_is_on_record(self):
        self.ways[0].propose = lambda *a: 1 / 0
        id, choice = self.one.consider()
        self.assertEqual(choice.chosen.steps, ())
        self.assertIn("ZeroDivisionError", self.case.value(f"choice:{id}")["silent"]["one"])


GATE = dict(name="gate", kinds=dict(g=1), exact=["g"],
            stores=[dict(name="hot", index=["g"], value="0..9", held="nobody", runs="up"), dict(name="shut", index=["g"], value="bool", held="nobody", start="all")],
            moves=[dict(name="open", params=dict(g="g"), by=["g"], sets={"shut[g]": "False"})],
            limits=[dict(name="not too hot while shut", params=dict(g="g"), holds="not (shut[g] and hot[g] >= 3)")])


class Described(Base):
    def side(self, **more):
        return Symbolic(load(GATE), self.log, {("shut", (0,)): ("gate", "shut")}, [dict(reach="not shut[g]", **{"with": dict(g=0)})], (1, 1), **more)

    def test_it_proposes_a_step_with_what_it_should_show_and_doing_nothing(self):
        self.log.take(said(1, 0, True, entity="gate", field="shut"))
        side = self.side()
        idle, opened = side.propose(self.case.rev, at(0))
        self.assertEqual((idle.steps, opened.first.target, opened.first.expects), ((), "open", False))
        self.assertGreater(opened.uncertainty["situations"], 1)                  # how hot it is has not been seen
        judge = side.rivals()[0].judge
        self.assertEqual((judge(idle).loss, judge(opened).loss), (1, 0))
        self.assertIsNone(judge(course(self.case.rev, step(target="unheard of"))).loss)

    def test_time_gone_by_leaves_every_situation_it_can_have_led_to(self):
        side = self.side(pace=Pace(2))
        side.since = (at(0), [side.model.engine.start])
        self.log.take(said(1, 5, True, entity="gate", field="shut"))
        self.assertEqual({s[0] for s in side.situations(at(5))}, {2})
        side.since = ((at(-1.1), at(0.2)), [side.model.engine.start])            # it began at a moment not known exactly
        self.assertEqual({s[0] for s in side.situations(at(6))}, {2, 3})

    def test_what_was_not_seen_stays_open(self):
        self.log.take(said(1, 0, None, entity="gate", field="shut"))
        self.assertEqual(self.side().view(at(0)), {})
        self.assertEqual({s[1] for s in self.side().situations(at(0))}, {True, False})


class Ticks(Base):
    def test_events_become_ticks_and_what_is_missing_stays_missing(self):
        for n, (when, value, off) in enumerate(((2.5, 1.0, 0), (4.1, 2.0, 0), (8.0, 4.0, 0.5), (10.9, None, 0), (13, 6.0, 0)), 1):
            self.log.take(said(n, when, value, clock_error=float(off)))
        move = dict(move="open", arguments={})
        self.log.take(said(20, 4.2, move, entity="moves", field=STARTED, operation_id="o"))
        self.log.take(said(21, 9, {**move, "done": True}, entity="moves", field=FINISHED, operation_id="o"))
        seen = readings(self.log, dict(s=("x", "level")), at(0), 2, at(13), "moves")
        self.assertEqual([(r.tick, r.signals["s"]) for r in seen], [(1, 1.0), (2, 2.0), (3, None), (4, None), (5, None), (6, 6.0)])
        self.assertEqual([(r.busy, bool(r.asked), len(r.results)) for r in seen], [(False, False, 0), (False, True, 0), (True, False, 0), (False, False, 1)] + [(False, False, 0)] * 2)


class Joined(Base):
    """The real numeric controller and a description of the same system, on one case."""

    @classmethod
    def setUpClass(cls):
        from develop import STAKE, practice
        cls.stake, cls.practice = STAKE, practice(12)

    def case_of(self, seed, cause, ticks):
        """The events of an artificial system in which nobody acts."""
        from synthetic import SyntheticWorld
        from eic.cases import Blinded
        port = Blinded(SyntheticWorld(seed=seed, cause=cause), seed=seed, stake=self.stake)
        for _ in range(ticks):
            port._world.step()
            port.read()
        n = 0
        for r in port.readings:
            for name, value in r.signals.items():
                n += 1
                self.log.take(said(n, r.tick, value, "system", name))
        return port

    def test_both_advise_neither_sends_and_one_choice_is_made(self):
        from eic import act
        from eic.controller import Controller, NOTES
        from eic.ontology import load as links
        port = self.case_of(62000, "beta", 20)
        self.log.take(said(1, 20, 0, "site", "at fault", source="b"))
        self.time = at(20).timestamp()
        asked = []
        controller = Controller(links(), self.stake, self.practice, asked.append, ask_llm=lambda *a: asked.append(a))
        before = {k: repr(getattr(controller, k)) for k in NOTES}
        repair = [Same("mend", (("site", s),), "move", "mend", {"with": {"s": n}}) for n, s in enumerate(("alpha", "beta"))]
        numeric = Numeric(controller, self.log, {s: ("system", s) for s in port.brief()["signals"]}, at(0), port.brief(),
                          [*repair, Same("support", (), "move", "support", {"with": {}})])
        described = load(dict(name="sites", kinds=dict(s=2), exact=["s"], limits=[],
                              stores=[dict(name="fault", index=["s"], value="bool", held="nobody", start="at:0")],
                              moves=[dict(name="mend", params=dict(s="s"), by=["s"], sets={"fault[s]": "False"})]))
        symbolic = Symbolic(described, self.log, {}, [dict(reach="not fault[a] and not fault[b]", **{"with": dict(a=0, b=1)})], (2, 2))
        self.ways = [numeric, symbolic]
        self.start_with(numeric, symbolic)
        for t in ("mend", "support"):
            self.leave(t)
        with mock.patch.object(act, "begin", side_effect=AssertionError("the controller tried to act")), \
                mock.patch.object(type(port), "request", side_effect=AssertionError("the controller reached the system")):
            numeric.propose(self.case.rev, self.one.now())
            self.assertEqual({k: repr(getattr(controller, k)) for k in NOTES}, before)
            id, choice = self.one.consider()
        self.assertEqual((asked, self.world.calls, controller.steps, controller.actions), ([], 0, [], []))
        self.assertTrue(controller._seen)                          # it goes on from what it thought once a choice was made
        kept = self.case.value(f"choice:{id}")
        self.assertEqual(kept["silent"], {})
        self.assertGreater(len(numeric.models), 1)
        proposals = [*numeric.propose(self.case.rev, self.one.now()), *symbolic.propose(self.case.rev, self.one.now())]
        self.assertEqual({p.model.split()[0] for p in proposals if p.steps}, {"numeric", "symbolic"})
        self.assertTrue(all(p.expires and p.fallback and p.revision == self.case.rev for p in proposals))
        self.assertTrue(choice.disagreements and all(d["because"] for d in choice.disagreements))
        if choice.chosen.steps:
            self.assertEqual(self.one.send(id).state, DONE)
            self.assertEqual(len(self.world.did), 1)
        controller.stake = replace(self.stake, permissions={**self.stake.permissions, "mend": "never"})
        numeric.models = ()                                        # it has no account, and yet the person's rule holds
        mend = next(p for p in proposals if p.steps and p.first.action == "move" and p.first.target == "mend")
        self.assertTrue(all(r.judge(mend).veto for r in numeric.rivals()))
        controller.stake, controller.regulator = self.stake, type(controller.regulator)(dict(max_ticks=5))
        choice = self.one.consider()[1]
        self.assertEqual(choice.chosen.steps, ())
        self.assertIn("max_ticks", str(choice.refused))

    def start_with(self, *ways):
        self.one = Coordinator(self.case, self.log, self.outside, self.rules, ways)


class Limits(unittest.TestCase):
    def eic(self, **guards):
        from develop import STAKE
        from eic.controller import Controller
        return Controller(None, replace(STAKE, guards=guards), (), lambda plan: True)

    def test_a_hard_limit_is_read_while_a_move_is_under_way(self):
        from types import SimpleNamespace
        from eic.contracts import Reading
        told = []
        port = SimpleNamespace(readings=[Reading(4, {}, busy=True)], brief=lambda: dict(ticks=60, moves={}), tell=told.append)
        eic = self.eic(max_ticks=4)
        eic(port)
        self.assertFalse(eic.safe.stopped)
        port.readings.append(Reading(5, {}, busy=True))
        eic(port)
        self.assertTrue(eic.safe.stopped and "max_ticks" in told[0] and "still under way" in told[0])

    def test_what_is_only_imagined_does_not_count_against_a_limit(self):
        eic = self.eic(max_ticks=4)
        with eic._imagining():
            self.assertTrue(eic.regulator.adjust(dict(ticks=50, tries=0)).stop)
        self.assertIsNone(eic.regulator.adjust(dict(ticks=3, tries=0)).stop)


class Apart(unittest.TestCase):
    def test_no_adviser_names_a_way_to_send(self):
        for name in ("shadow", "proposals", "events", "duties", "elapsed"):
            text = (HERE / "eic" / "foundation" / f"{name}.py").read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\.(send|request|make|begin)\(|\bimport act\b|\bOutside\b", text), name)
        text = (HERE / "eic" / "foundation" / "coordinate.py").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"\.(send|request|begin|make)\(", text), ["make"])
        self.assertNotIn("def send(", (HERE / "eic" / "foundation" / "shadow.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
