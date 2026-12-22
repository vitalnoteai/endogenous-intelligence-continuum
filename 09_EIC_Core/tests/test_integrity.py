"""What EIC may read and keep, what counts as checked, and what counts as evidence.

The first three checks come from the engineering study of December 22, 2026 (its regression_checks.py). Each failed on
the version it studied.
"""
from collections import Counter
from types import SimpleNamespace
import os
import signal
import tempfile
import unittest
from unittest import mock

from eic.foundation import EIC, search as searching
from eic.foundation.discovered import keep, kept
from eic.foundation.keeping import Library, helped, judged
from eic.foundation.loop import Control
from eic.foundation.modes import Run, digest
from eic.foundation.probe import _late, probe, settled
from eic.foundation.procedure import make
from eic.foundation.search import Found, search
from eic.foundation.systems import Limit, Move, Purpose, Store, System, dump, load
from tests.test_foundation import shared

HARD = System("signal", (("node", 2),), (Store("lit", ("node",), "bool", 0),),
              (Move("light", (("i", "node"),), ("i",), (), (("lit[i]", "True"),)),),
              (Limit("must stay dark", (("i", "node"),), "not lit[i]"),))
RISES = lambda v: sum(v[i] > v[i - 1] for i in range(1, len(v)))


def rows(n, seed=4):
    import random
    rng = random.Random(seed)
    return [(dict(v=v), RISES(v)) for v in ([rng.randint(-5, 5) for _ in range(rng.randint(0, 8))] for _ in range(n))]


class Kept(unittest.TestCase):
    def test_a_run_that_may_not_learn_changes_nothing_whether_it_succeeds_or_fails(self):
        eic = EIC()
        for id, d in (("bad", dump(HARD)), ("tools", shared("tool", "worker", "taken", "take", "give back"))):
            eic.ask(id, d)
            for mode in ("clean", "read-only", "released"):
                before = digest(eic.own)
                eic.pursue(id, effort=3000, seconds=8, mode=mode)
                self.assertEqual(before, digest(eic.own), (id, mode))
        before = digest(eic.own)
        eic.want("bad", "rises", dict(v="v"), rows(30))
        eic.record.open("bad").learn("v", [1, 2], "measured", "owner")
        self.assertTrue(eic.reach("bad", "rises", learn=False)["met"])
        self.assertEqual(before, digest(eic.own))

    def test_a_clean_run_reads_nothing_and_a_read_only_run_reads_what_there_was_when_it_began(self):
        eic = EIC()
        eic.own.learn("search habits", dict(need=[3, 4]), "measured", "past work")
        clean, fixed = Run(eic.own, "clean"), Run(eic.own, "read-only")
        eic.own.learn("search habits", dict(need=[9, 9]), "measured", "past work")
        self.assertEqual((Library(clean.own).habits(), Library(fixed.own).habits()), ({}, dict(need=[3, 4])))

    def test_only_what_the_owner_released_is_read_in_a_released_run(self):
        eic = EIC()
        for body in ("a", "b"):
            eic.own.learn("skill:" + body, dict(text=body), "simulated", "EIC")
        with self.assertRaises(ValueError):
            eic.release("skill:a", "EIC")
        eic.release("skill:a", "Cody")
        self.assertEqual([c.name for c in Run(eic.own, "released").own.claims()], ["skill:a"])
        eic.release("skill:a", "Cody", yes=False)
        self.assertEqual(Run(eic.own, "released").own.claims(), [])

    def test_failed_work_costs_without_earning_and_the_same_ending_counts_once(self):
        eic = EIC()
        lesson = [dict(sort="limit", ways=dict(plain=[3.0, 50]))]
        for verified in (False, True):
            run = Run(eic.own)
            Library(run.own, run=run).practise(Found(None, [], tried=Counter({"need e == x": 2}), lore=lesson), ("need",) * 0)
            self.assertEqual(Library(eic.own).lore().get("works", 0), int(verified))         # nothing before the ending
            run.finish(verified)
            events = Library(eic.own).lore()["ways"]["limit"]["plain"][0]
            self.assertEqual(events, 3.0 if verified else 0.0)
            before = digest(eic.own)
            run.finish(verified)
            self.assertEqual(before, digest(eic.own))

    def test_what_another_run_changed_meanwhile_is_not_overwritten(self):
        eic = EIC()
        eic.own.learn("skill:way1", dict(text="old"), "simulated", "EIC")
        first, second = Run(eic.own), Run(eic.own)
        first.own.learn("skill:way1", dict(text="first"), "simulated", "EIC")
        second.own.learn("skill:way1", dict(text="second"), "simulated", "EIC")
        self.assertEqual(first.finish(True).learned, ("skill:way1",))
        self.assertEqual(second.finish(True).conflicts, ("skill:way1",))
        self.assertEqual(eic.own.value("skill:way1")["text"], "first")

    def test_the_start_is_part_of_what_a_rule_is(self):
        eic = EIC()
        for init in ("0", "1"):
            keep(eic.own, SimpleNamespace(hidden=(("s + x[0]", init),)), case="start" + init)
        self.assertEqual({("s + x[@0]", "0"), ("s + x[@0]", "1")}, set(kept(eic.own)))


class Checked(unittest.TestCase):
    def late(self, sets, limits=(), start="at:0", needs=()):
        move = Move("change", (("a", "person"), ("b", "person")), ("a", "b"), needs, sets)
        return _late(System("pair", (("person", 2),), (Store("mark", ("person",), "bool", 0, start),), (move,), limits), "change", move)

    def test_a_delay_is_settled_only_when_both_orders_were_followed(self):
        swap = self.late((("mark[a]", "mark[b]"), ("mark[b]", "mark[a]")))
        self.assertIsNone(swap["keeps"])                    # a second swap can overtake the first: not settled, and it says why
        self.assertEqual((swap["required"], len(swap["orderings"])), (2, 2))
        self.assertTrue(swap["reason"])
        self.assertFalse(settled(swap))
        given = self.late((("mark[a]", "False"), ("mark[b]", "mark[a]")), needs=("mark[a]", "not mark[b]"))
        self.assertEqual((given["keeps"], given["completed_orderings"]), (True, 2), given)

    def test_a_delay_that_breaks_a_limit_is_found_with_what_was_sent_worked_out_when_it_was_sent(self):
        one = (Limit("somebody has it", (("p", "person"),), "mark[p] or not mark[p]"),)
        apart = (Limit("never both", (("p", "person"), ("q", "person")), "p == q or not mark[p] or not mark[q]"),)
        give = (("mark[a]", "False"), ("mark[b]", "mark[a]"))
        self.assertTrue(self.late(give, one, needs=("mark[a]", "not mark[b]"))["keeps"])
        found = self.late(give, apart, needs=("mark[a]", "not mark[b]"))        # the taker acts before the giver has let go
        self.assertEqual((found["keeps"], found["breaks"]), (False, "never both"))

    def test_a_question_that_does_not_arise_says_so(self):
        found = self.late((("mark[a]", "True"),))
        self.assertEqual((found["keeps"], found["applies"], settled(found)), (None, False, True))

    def test_every_report_says_how_much_was_followed(self):
        eic = EIC()
        eic.ask("t", shared("tool", "worker", "taken", "take", "give back"))
        self.assertTrue(eic.pursue("t", learn=False)["met"])
        for x in probe(load(eic.record.open("t").value("design")["system"])):
            self.assertIn("required", x)
            self.assertTrue(x["keeps"] is not True or x["completed"] == x["required"], x)
            self.assertTrue(x["keeps"] is not None or x["reason"], x)


class Evidence(unittest.TestCase):
    def test_a_method_that_did_not_reach_the_answer_earns_nothing(self):
        runs = lambda *pairs, times=6: judged(list(pairs) * times)
        self.assertFalse(helped([runs((False, 10, False, 100))]))
        self.assertFalse(helped([runs((True, 10, True, 100)), runs((False, 10, True, 100))]))
        self.assertFalse(helped([runs((True, 100, True, 100))]))
        self.assertTrue(helped([runs((True, 10, False, 100))]))
        self.assertTrue(helped([runs((True, 10, True, 100)), runs((False, 10, False, 100))]))

    def test_one_lucky_pair_earns_nothing(self):
        self.assertFalse(helped([judged([(True, 10, True, 100)])]))
        self.assertFalse(helped([judged([(True, 37, True, 48), (True, 49, True, 48), (True, 37, True, 26), (True, 30, True, 29), (True, 40, True, 44)] * 2)]))

    def test_a_move_may_have_a_name_that_python_keeps_for_itself(self):
        eic = EIC()
        eic.ask("t", shared("machine", "nurse", "using", "take", "return"))
        got = eic.pursue("t", learn=False)
        self.assertTrue(got["met"], got["why"])

    def test_cases_that_helped_to_choose_are_told_from_those_that_confirm(self):
        few, many = make(rows(10), Control(60000, 15), confirm=True), make(rows(40), Control(60000, 15), confirm=True)
        self.assertEqual(few.fresh, 0)
        self.assertEqual((many.fresh, many.held_back), (10, 10))

    def test_an_ability_is_provisional_until_other_cases_bear_it_out_and_falls_with_what_shows_it_wrong(self):
        eic = EIC()
        eic.record.open("x").learn("a", [1, 2], "measured", "owner")
        eic.want("x", "rises", dict(v="a"), rows(11))
        self.assertTrue(eic.reach("x", "rises")["met"])
        self.assertEqual(eic.own.value("skill:way1")["standing"], "provisional")
        eic.record.open("y").learn("a", [1, 2], "measured", "owner")
        eic.want("y", "climbs", dict(v="a"), rows(20, seed=9))
        self.assertTrue(eic.reach("y", "climbs")["met"])
        self.assertNotEqual(eic.own.value("skill:way1")["standing"], "provisional")
        eic.want("x", "rises", dict(v="a"), [(i, o + 1) for i, o in rows(20)])
        eic.reach("x", "rises", effort=100000, seconds=20)
        self.assertIsNone(eic.own.value("skill:way1"))
        self.assertTrue(eic.own.value("against:way1"))


class Endings(unittest.TestCase):
    def test_a_design_that_waits_for_something_nobody_does_is_not_refused(self):
        """The door may be opened only once the lock has released, and the lock releases by itself."""
        d = dict(name="lock", kinds=dict(door=1, person=2),
                 stores=[dict(name="free", index=["door"], value="bool", held="nobody", start="empty"),
                         dict(name="told", index=["person", "door"], value="bool", held=0),
                         dict(name="opened", index=["door"], value="bool", held="nobody")],
                 moves=[dict(name="releases", params=dict(p="person", d="door"), by=[], needs=[], sets={"free[d]": "True", "told[p,d]": "True"}, sure=True),
                        dict(name="open", params=dict(p="person", d="door"), by=["p"], needs=[], sets={"opened[d]": "True"})],
                 limits=[dict(name="not while locked", params=dict(d="door"), holds="free[d] or not opened[d]")],
                 purposes=[dict(name="it can be opened", each=dict(d="door"), reach="opened[d]")])
        eic = EIC()
        eic.ask("lock", d)
        r = eic.pursue("lock", seconds=30, learn=False)
        self.assertTrue(r["met"], (r["why"], r["question"], eic.record.open("lock").value("trial")))
        self.assertGreater(eic.record.open("lock").value("trial")["made"], 0)
        self.assertIn("Nobody makes this: it happens.", r["answer"]["module"])

    def test_it_says_when_effort_ran_out_and_not_that_nothing_is_left(self):
        eic = EIC()
        eic.ask("t", shared("tool", "worker", "taken", "take", "give back"))
        self.assertEqual(eic.pursue("t", effort=60, learn=False)["why"], "effort used up")

    def test_losing_every_search_process_loses_no_work_and_is_said(self):
        system, real = load(shared("tool", "worker", "taken", "take", "give back")), searching._Worker.run

        def dies(self, *a, **k):
            if os.getpid() != mine:
                os.kill(os.getpid(), signal.SIGKILL)
            return real(self, 5, **{x: y for x, y in k.items() if x == "seconds"})
        mine = os.getpid()
        with mock.patch.object(searching._Worker, "run", dies):
            found = search(system, None, Control(20000, 20), workers=2)
        self.assertFalse(found.course.met)
        self.assertEqual(found.course.why, searching.LOST)


if __name__ == "__main__":
    unittest.main()
