"""The guided setup: answers are kept as given, fit their questions, and change what EIC does where it says so."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import re
import tempfile
import time
import unittest

from eic.foundation import EIC
from eic.understanding import BASE, Refused, Setup, accept, allow, begin, report
from eic.understanding.questions import BY_ID, FIELDS, NOW, QUESTIONS, READY, SAVED, SECTIONS
from eic.understanding.store import UNSURE
from eic.understanding.work import WORK, shaped
from test_foundation import shared

LAMP = dict(name="lamp", kinds=dict(lamp=2), stores=[dict(name="lit", index=["lamp"], value="bool", held=0)],
            moves=[dict(name="light", params=dict(a="lamp"), by=["a"], needs=["not lit[a]"], sets={"lit[a]": "True"}),
                   dict(name="put out", params=dict(a="lamp"), by=["a"], needs=["lit[a]"], sets={"lit[a]": "False"})],
            limits=[dict(name="nothing odd", params=dict(a="lamp"), holds="lit[a] or not lit[a]")],
            purposes=[dict(name="it can be lit", each=dict(a="lamp"), reach="lit[a]")])


def torn():
    """Both must be able to switch on alone, never both at once, and it has to be known when something is on."""
    d = deepcopy(LAMP) | dict(name="two switches")
    d["limits"] = [dict(name="never both", params=dict(a="lamp", b="lamp"), holds="a == b or not lit[a] or not lit[b]")]
    d["purposes"] = [dict(name="each alone", each=dict(a="lamp"), reach="lit[a]", alone=["a"]),
                     dict(name="each in the end", each=dict(a="lamp"), reach="lit[a]")]
    return d


class Case(unittest.TestCase):
    def setUp(self):
        self.eic = EIC()
        self.setup = Setup(self.eic.record, name="test")
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.ledger = Path(self.folder.name) / "ledger.jsonl"

    def run_with(self, description=None, **answers):
        self.setup.attach(description or LAMP)
        self.setup.state(answers)
        return begin(self.eic, self.setup, self.ledger)


class Questions(unittest.TestCase):
    def test_every_claim_of_use_names_a_test_that_exists(self):
        source = "".join(p.read_text(encoding="utf-8") for p in Path(__file__).parent.glob("test_*.py"))
        for q in QUESTIONS:
            with self.subTest(q.id):
                self.assertIn(q.effect, (NOW, READY, SAVED))
                self.assertEqual(bool(q.test), q.effect != SAVED)
                if q.test:
                    self.assertIn(f"def {q.test}(", source)
                    self.assertTrue(q.changes)

    def test_the_bank_is_whole(self):
        self.assertEqual(len(BY_ID), len(QUESTIONS))
        self.assertEqual({q.section for q in QUESTIONS} | {"history"}, {s[0] for s in SECTIONS})      # history is learned, not asked
        for q in QUESTIONS:
            if q.kind in ("choice", "many"):
                self.assertGreater(len(q.options), 1)
                self.assertEqual(len(dict(q.options)), len(q.options))
        names = [x for group in FIELDS.values() for x in group]
        self.assertEqual(len(names), len(set(names)))

    def test_a_question_hangs_only_on_questions_that_exist(self):
        source = (Path(__file__).parents[1] / "eic/understanding/questions.py").read_text(encoding="utf-8")
        for id, values in re.findall(r'(?:when\(|picked\(a, )"(\w+)", ([^)]*)\)', source):
            options = dict(BY_ID[id].options)
            for v in re.findall(r'"(\w+)"', values):
                self.assertIn(v, options, f"{id} has no {v}")


class Answers(Case):
    def test_answers_are_kept_as_given_and_older_ones_stay_in_the_history(self):
        words = "Share the machine, but never twice at once. Ünïcödé ✓"
        self.setup.state(dict(want=words, outcome="make"))
        self.setup.state(dict(outcome=dict(other="a treaty between ants")))
        self.assertEqual(self.setup.own(), dict(want=words, outcome=dict(other="a treaty between ants")))
        kept = self.eic.record.db.execute("SELECT value FROM claims WHERE name='stated:outcome' AND stands=0").fetchall()
        self.assertEqual([json.loads(r[0]) for r in kept], ["make"])

    def test_not_sure_is_an_answer_and_never_a_default(self):
        self.setup.state(dict(worst=UNSURE, act=UNSURE))
        b = self.setup.brief()
        self.assertEqual(sorted(b["unsure"]), ["act", "worst"])
        self.assertEqual(b["stated"], [])
        self.assertNotIn("act", b["open"])
        self.assertIn("clash", b["open"])
        self.assertEqual(allow(self.eic, self.setup, ["x"], approved=True), [])

    def test_every_answer_of_every_question_is_taken_and_can_be_read_back(self):
        self.setup.attach(torn())
        for q in QUESTIONS:
            grouped = [x for _, group in q.options for x in group] if q.kind == "pick" else ()
            tries = {"text": ["x"], "scale": range(1, len(q.options) + 1), "number": [q.low, q.high], "date": ["2031-02-28", dict(other="each spring")],
                     "choice": [o[0] for o in q.options], "many": [[o[0] for o in q.options]], "pick": [grouped], "purposes": [[dict(text="each alone", weight="could")]],
                     "moves": [["light"]], "counts": [dict(lamp=40)]}.get(q.kind)
            if q.kind == "items":
                tries = [[dict(text="x", **{n: (o[0][0] if o else "y") for n, _, o, _ in q.columns})], [dict(text="only this")]]
            if q.kind in ("choice", "many") and q.other:
                tries = [*tries, dict(other="mine") if q.kind == "choice" else [dict(other="mine")]]
            for value in [*tries, UNSURE]:
                with self.subTest(q.id, value=value):
                    self.setup.state({q.id: value})
                    self.assertEqual(self.setup.own()[q.id], value)
                    self.setup.brief()

    def test_an_answer_that_does_not_fit_changes_nothing(self):
        self.setup.state(dict(want="a"))
        bad = [dict(want=""), dict(want=3), dict(outcome="nope"), dict(new=6), dict(new=True), dict(steps=0), dict(steps=1.5), dict(deadline="soon"),
               dict(events=[]), dict(events=["rush", "rush"]), dict(goals=[dict(text="x"), dict(text="x")]), dict(goals=[dict(text="x", weight="z")]),
               dict(goals=[dict(text="x", secret=1)]), dict(clash=dict(other="flip a coin")), dict(keep=["light"]), dict(nothing="x"),
               dict(goals=[dict(text=str(i)) for i in range(21)]), dict(want="x" * 4001), dict(field=["Alchemy"]), dict(outcome=["make"]), dict(events="rush")]
        for b in bad:
            with self.subTest(b), self.assertRaises(Refused):
                self.setup.state(dict(why="should not be saved") | b)
        self.assertEqual(self.setup.own(), dict(want="a"))

    def test_a_follow_up_comes_and_goes_with_the_answer_it_hangs_on(self):
        ids = lambda: {q.id for q in self.setup.asked()}
        self.assertFalse(ids() & {"wrong", "since", "steps", "undo", "purposes", "counts"})
        self.setup.state(dict(outcome="fix", wrong="It stalls", act="allowed", worst="injury"))
        self.assertTrue({"wrong", "since", "steps", "undo", "fragile", "safe"} <= ids())
        self.setup.state(dict(outcome="plan"))
        self.assertNotIn("wrong", ids())
        self.assertNotIn("wrong", self.setup.answers())
        self.assertIn("wrong", self.setup.own())            # not lost, in case the owner turns back

    def test_a_project_uses_the_answers_for_all_work_until_it_has_its_own(self):
        base = Setup(EIC().record, name=BASE)
        here = Setup(self.eic.record, base, "clinic")
        base.state(dict(detail="short", effort=4))
        here.state(dict(effort=1))
        self.assertEqual(here.answers(), dict(detail="short", effort=1))
        self.assertEqual({r["id"]: r["whose"] for r in here.brief()["stated"]}, dict(detail=BASE, effort="this"))
        here.state(dict(effort=None))
        self.assertEqual(here.answers()["effort"], 4)

    def test_answers_survive_a_restart(self):
        path = str(Path(self.folder.name) / "r.sqlite")
        eic = EIC(path)
        Setup(eic.record, name="p").state(dict(goals=[dict(text="b", weight="must"), dict(text="a")]))
        eic.record.close()
        again = EIC(path)
        self.assertEqual([g["text"] for g in Setup(again.record).answers()["goals"]], ["b", "a"])
        again.record.close()

    def test_answers_that_do_not_fit_together_are_named(self):
        says = lambda **a: (self.setup.state(a), {tuple(c["ids"]) for c in self.setup.clashes(date(2026, 12, 22))})[1]
        self.assertEqual(says(), set())
        self.assertIn(("act", "worst"), says(act="allowed", worst="many"))
        self.assertIn(("outcome", "act"), says(act="nothing", outcome="run"))
        self.assertIn(("clash", "goals"), says(clash="least", goals=[dict(text="x", weight="must")]))
        self.assertIn(("done",), says())
        self.assertIn(("done",), says(done=[dict(text="fewer", by="measure")]))
        self.assertNotIn(("done",), says(done=[dict(text="fewer", by="measure", target="0")]))
        self.assertIn(("worst", "accept"), says(accept="eic"))
        self.assertIn(("judge",), says(accept="person"))
        self.assertIn(("deadline",), says(deadline="2026-12-21"))
        self.assertNotIn(("deadline",), says(deadline="2026-12-22"))

    def test_a_broken_description_is_refused_in_words(self):
        for d in ({}, [], dict(LAMP, moves=[{}]), dict(LAMP, kinds={}), dict(LAMP, kinds=dict(lamp="two")), "text", dict(LAMP, stores=None)):
            with self.subTest(d), self.assertRaises(Refused):
                self.setup.attach(d)
        self.assertIsNone(self.setup.description())

    def test_an_answer_about_a_part_that_is_gone_is_left_out(self):
        self.setup.attach(torn())
        self.setup.state(dict(purposes=[dict(text="each alone", weight="could")]))
        self.setup.attach(LAMP)
        self.assertNotIn("purposes", self.setup.answers())


class Guesses(Case):
    """Where a mechanism that works out the intent connects."""

    def test_a_guess_is_offered_and_never_counts_as_known(self):
        self.setup.propose("trigger", "risk", "The request speaks of what could go wrong.", "intent mechanism")
        self.assertEqual(self.setup.answers(), {})
        self.assertEqual([p["value"] for p in self.setup.brief()["suggested"]], ["risk"])
        self.setup.settle("trigger", "intent mechanism", True)
        self.assertEqual(self.setup.answers(), dict(trigger="risk"))
        self.assertEqual(self.setup.proposals(), [])

    def test_the_users_own_answer_stands_above_a_guess(self):
        self.setup.state(dict(trigger="dream"))
        self.setup.propose("trigger", "risk", "why", "intent mechanism")
        self.assertEqual(self.setup.answers(), dict(trigger="dream"))
        self.assertEqual(self.setup.proposals(), [])
        self.setup.state(dict(trigger=None))
        self.assertEqual(len(self.setup.proposals()), 1)

    def test_a_guess_turned_down_does_not_return_but_a_new_one_may(self):
        self.setup.propose("trigger", "risk", "why", "m")
        self.setup.settle("trigger", "m", False)
        self.setup.propose("trigger", "risk", "why again", "m")
        self.assertEqual(self.setup.proposals(), [])
        self.setup.propose("trigger", "chance", "new evidence", "m")
        self.assertEqual(len(self.setup.proposals()), 1)

    def test_nobody_can_guess_in_the_users_name_or_out_of_range(self):
        for args in (("trigger", "risk", "w", "owner"), ("trigger", "risk", "w", ""), ("trigger", "never heard of", "w", "m")):
            with self.assertRaises(Refused):
                self.setup.propose(*args)


class Steers(Case):
    """Each answer marked as used changes what EIC does."""

    def test_the_least_important_purpose_gives_way_only_when_the_owner_allows_it(self):
        ranks = lambda *w: [dict(text="each in the end", weight=w[0]), dict(text="each alone", weight=w[1])]
        r = self.run_with(torn(), purposes=ranks("must", "could"), clash="ask", accept="eic")
        self.assertEqual((r["state"], r["gone"]), ("impossible", []))
        r = self.run_with(torn(), clash="least")
        self.assertEqual((r["state"], r["gone"]), ("finished", ["each alone"]))
        r = self.run_with(torn(), purposes=ranks("must", "must"))
        self.assertEqual((r["state"], r["gone"]), ("impossible", []))

    def test_what_must_stay_possible_reaches_the_design(self):
        r = self.run_with(keep=["put out"], accept="eic")
        self.assertEqual(r["state"], "finished")
        self.assertEqual(self.eic.record.open(WORK).value("design")["system"]["keep"], ["put out"])
        self.assertEqual(shaped(LAMP, {})[0].get("keep"), None)

    def test_the_real_numbers_decide_what_is_checked_and_what_is_said(self):
        r = self.run_with(counts=dict(lamp=3), accept="eic", detail="full")
        self.assertEqual([c["sizes"] for c in r["checked"]], [dict(lamp=3)])
        self.assertEqual(r["beyond"], {})
        r = self.run_with(counts=dict(lamp=4000))
        self.assertEqual(r["beyond"], dict(lamp=4000))

    def test_an_answer_that_fails_in_the_stated_real_use_is_not_called_finished(self):
        d = shared("telescope", "site", "observing", "point", "finish")
        r = self.run_with(d, accept="eic", events=["rush"])
        self.assertEqual(r["state"], "finished")
        self.assertTrue(r["only_if"])
        self.setup.state(dict(events=["rush", "copies"]))
        r = report(self.eic, self.setup)
        self.assertEqual(r["state"], "fails in use")
        self.assertEqual(r["fails"][0]["breaks"], ["one at a time"])
        with self.assertRaises(Refused):
            accept(self.eic, self.setup, True)
        r = begin(self.eic, self.setup, self.ledger)            # asked to stand it, EIC proves that no design can
        self.assertEqual(r["state"], "fails in use")
        self.assertTrue(r["cannot"]["proven"])

    def test_the_separate_check_runs_when_it_is_asked_for(self):
        r = self.run_with(accept="eic", sure="own", detail="full")
        self.assertIsNone(r["judged"])
        self.assertFalse(self.ledger.exists())
        self.setup.state(dict(sure="separate"))
        self.assertEqual(report(self.eic, self.setup)["state"], "unchecked")
        r = begin(self.eic, self.setup, self.ledger)
        self.assertEqual((r["state"], r["judged"]["judged"]), ("finished", "holds"))
        case = self.eic.record.open(WORK)
        case.learn("judged", dict(judged="does not hold", larger=dict(broken=[])), "measured", "separate checker", ["answer"])
        self.assertEqual(report(self.eic, self.setup)["state"], "fails the check")

    def test_a_dangerous_mistake_always_brings_in_the_separate_check(self):
        r = self.run_with(accept="eic", sure="own", worst="injury", detail="full")
        self.assertEqual(r["judged"]["judged"], "holds")

    def test_the_owner_has_the_last_word_when_asked_for(self):
        r = self.run_with(accept="me")
        self.assertEqual(r["state"], "waiting")
        self.assertEqual(accept(self.eic, self.setup, False)["state"], "turned down")
        self.assertEqual(accept(self.eic, self.setup, True)["state"], "finished")
        self.setup.state(dict(keep=["light"]))
        self.assertEqual(report(self.eic, self.setup)["state"], "changed")
        self.assertEqual(begin(self.eic, self.setup, self.ledger)["state"], "waiting")      # the yes was for the older work

    def test_who_accepts_is_not_assumed(self):
        self.assertEqual(self.run_with()["state"], "waiting")

    def test_after_the_deadline_nothing_starts(self):
        with self.assertRaises(Refused):
            self.run_with(deadline="2020-01-01")
        self.assertEqual(report(self.eic, self.setup)["state"], "not started")
        self.setup.state(dict(deadline="2999-01-01", accept="eic"))
        self.assertEqual(begin(self.eic, self.setup, self.ledger)["state"], "finished")

    def test_the_working_time_is_what_the_owner_set(self):
        seen, real = [], self.eic.pursue
        self.eic.pursue = lambda *a, **k: (seen.append(k["seconds"]), real(*a, **k))[1]
        self.run_with(effort=1)
        self.run_with(effort=5, keep=["light"])
        self.assertAlmostEqual(seen[0], 30, delta=1)
        self.assertAlmostEqual(seen[1], 3600, delta=1)

    def test_it_learns_only_when_allowed(self):
        d = shared("telescope", "site", "observing", "point", "finish")
        self.run_with(d)
        self.assertFalse([c for c in self.eic.own.claims() if c.name.startswith("kept:")])
        self.run_with(d, memory="yes", counts=dict(site=2, telescope=2))
        self.assertTrue([c for c in self.eic.own.claims() if c.name.startswith("kept:")])

    def test_the_report_is_as_long_as_the_owner_wants(self):
        short = self.run_with(detail="short")
        self.setup.state(dict(detail="full"))
        full = report(self.eic, self.setup)
        self.assertNotIn("changes", short)
        self.assertIn("module", full)
        self.setup.state(dict(detail=UNSURE))
        self.assertEqual(set(full) - set(report(self.eic, self.setup)), {"checked", "judged", "effort", "module"})

    def test_nothing_is_allowed_outside_unless_the_owner_said_so(self):
        may = lambda: self.eic.outside.permits("move", "light")
        self.assertEqual(allow(self.eic, self.setup, ["light"], approved=True), [])
        self.setup.state(dict(act="nothing"))
        self.assertEqual(allow(self.eic, self.setup, ["light"], approved=True), [])
        self.assertFalse(may())
        self.setup.state(dict(act="ask"))
        self.assertEqual(allow(self.eic, self.setup, ["light"]), [])
        self.assertEqual(allow(self.eic, self.setup, ["light"], approved=True), ["light"])
        self.assertTrue(may())
        self.setup.state(dict(act="allowed", steps=7, minutes=3))
        self.assertEqual(allow(self.eic, self.setup, ["light"]), ["light"])
        uses, until = self.eic.record.db.execute("SELECT uses, until FROM grants WHERE target='light'").fetchone()
        self.assertEqual(uses, 7)
        self.assertAlmostEqual(until, time.time() + 180, delta=5)
        self.setup.state(dict(worst="injury"))
        self.assertEqual(allow(self.eic, self.setup, ["light"]), [])

    def test_an_answer_only_kept_does_not_undo_finished_work(self):
        self.run_with(accept="me")
        accept(self.eic, self.setup, True)
        self.setup.state(dict(money="$20", know="Emergency nursing"))
        self.assertEqual(report(self.eic, self.setup)["state"], "finished")

    def test_work_needs_a_system(self):
        self.setup.state(dict(want="Something good"))
        with self.assertRaises(Refused):
            begin(self.eic, self.setup, self.ledger)


if __name__ == "__main__":
    unittest.main()
