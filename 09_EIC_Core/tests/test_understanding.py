"""The understanding behind every request: what is said stands, what is guessed is marked, and what is learned moves it."""
import csv
from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest

from eic.foundation import EIC
from eic.foundation.rules import CONFLICT, TRUE, UNKNOWN
from eic.understanding import Mind, Picture, Refused, Setup
from eic.understanding.application import NEEDS, USUAL, Rehearsal
from eic.understanding.questions import BY_ID
from eic.understanding.reader import Found, Grammar, act
from eic.understanding.reality import supplied
from eic.understanding.shared import AUTHORITY, FOUND, IMPLIED, OBJECTIVE, STATED
from eic.understanding.store import OWNER, UNSURE
from test_setup import LAMP

TODAY = date(2026, 12, 22)
CLINICS = "Find a way for two clinics to share one ultrasound machine without double bookings, even when the network is down."


class Case(unittest.TestCase):
    def setUp(self):
        self.base = EIC()
        self.mind = Mind(EIC(), self.base.record, "test", TODAY)
        self.permanent, self.project = self.mind.setup.base, self.mind.setup

    def parts(self, id):
        return {p["id"]: p["at_stake"] for p in self.mind.view(id)["parts"]}

    def stakes(self, id):
        """What every part is worth, also those left out because others matter more."""
        v = self.mind.view(id)
        return {p["id"]: p["at_stake"] for p in v["parts"] + v["considered"]}

    def understood(self, id):
        return {e["id"]: e for e in self.mind.view(id)["understood"]}


class Shared(Case):
    """The contract every stage relies on."""

    def setUp(self):
        super().setUp()
        self.picture = Picture(self.mind.eic.record.open("request:1", "x"), self.project, TODAY)

    def test_the_nearest_and_most_direct_word_counts(self):
        p, order = self.picture, []
        self.permanent.state(dict(level="new"))
        order.append(p.value("level"))
        p.say("level", "some", "a stage", FOUND, "seen", .9)
        order.append(p.value("level"))                          # a finding does not move a permanent setting
        self.project.state(dict(level="expert"))
        order.append(p.value("level"))
        p.say("level", "some", "reader:grammar", STATED, "words", .6)
        order.append(p.value("level"))
        p.say("level", "new", OWNER, "direct")
        order.append(p.value("level"))
        p.take_back("level")
        order.append(p.value("level"))
        self.assertEqual(order, ["new", "new", "expert", "some", "new", "some"])

    def test_only_the_user_can_give_permission(self):
        for id in AUTHORITY:
            for by, how in (("a stage", FOUND), ("reader:grammar", STATED), ("a stage", "direct"), (OWNER, STATED)):
                with self.subTest(id, by=by), self.assertRaises(Refused):
                    self.picture.say(id, "allowed", by, how)

    def test_a_change_of_the_objective_is_only_offered(self):
        p = self.picture
        self.assertEqual(p.say("outcome", "invent", "stage 07", FOUND, "a better route", .9), "offered")
        self.assertIsNone(p.value("outcome"))
        p.settle("outcome", "stage 07", False)
        self.assertEqual((p.offers(), p.value("outcome")), ([], None))
        p.say("outcome", "fix", "stage 05", FOUND, "the cause is a fault", .9)
        p.settle("outcome", "stage 05", True)
        self.assertEqual(p.best("outcome").how, "direct")
        self.assertTrue({"want", "outcome", "goals", "why"} <= OBJECTIVE)

    def test_every_entry_says_where_it_comes_from_and_how_far_it_holds(self):
        self.picture.say("scale", "tens", "stage 03", FOUND, "two clinics", .7, until="2027-01-01")
        e = self.picture.best("scale")
        self.assertEqual((e.value, e.by, e.basis, e.confidence, e.applies, e.until), ("tens", "stage 03", "two clinics", .7, "this request", "2027-01-01"))
        later = Picture(self.picture.case, self.project, date(2027, 1, 2))
        self.assertIsNone(later.value("scale"))

    def test_nothing_is_overwritten_without_a_trace(self):
        self.picture.say("scale", "tens", "stage 03", FOUND, "first")
        self.picture.say("scale", "thousands", "stage 03", FOUND, "second")
        self.assertEqual([(h["value"], h["stands"]) for h in self.picture.history("scale")], [("tens", False), ("thousands", True)])

    def test_a_stage_can_see_what_changed_since_it_looked(self):
        seen = self.picture.case.rev
        self.picture.say("scale", "tens", "stage 03")
        self.picture.say("operator", "anyone", "stage 03")
        self.assertEqual(self.picture.since(seen), ["operator", "scale"])
        self.assertEqual(self.picture.since(self.picture.case.rev), [])

    def test_its_state_can_be_reasoned_about_as_ubsrl_does(self):
        p = self.picture
        self.assertEqual(p.status("scale"), UNKNOWN)
        p.say("scale", "tens", "a", IMPLIED)
        self.assertEqual(p.status("scale"), UNKNOWN)             # an assumption is not knowledge
        p.say("scale", "tens", "a", FOUND)
        self.assertEqual(p.status("scale"), TRUE)
        p.say("scale", "all", "b", FOUND)
        self.assertEqual(p.status("scale"), CONFLICT)

    def test_an_entry_falls_with_what_it_rested_on(self):
        case = self.picture.case
        case.learn("measured load", 40, "measured", "a live system")
        self.picture.say("scale", "tens", "stage 04", FOUND, "from the load", .8, upon=["measured load"])
        case.withdraw("measured load", "the meter was broken")
        self.assertIsNone(self.picture.value("scale"))

    def test_the_search_and_the_evaluator_never_read_it(self):
        root = Path(__file__).parents[1] / "eic/foundation"
        for name in ("search.py", "evaluate.py", "proof.py"):
            self.assertNotIn("understanding", (root / name).read_text(encoding="utf-8"), name)


class Reading(unittest.TestCase):
    def read(self, text):
        return {f.setting: f for f in Grammar().read(text, None, TODAY)}

    def test_what_a_message_does_is_told_apart(self):
        for text, kind in (("Write a poem.", "instruct"), ("Why is the sky blue?", "ask"), ("What if roads were made of glass?", "propose"),
                           ("Let's think about the harbour.", "explore"), ("No, I meant Tuesday.", "correct"), ("FYI the pump arrived.", "inform"),
                           ("Yes, go ahead.", "approve")):
            self.assertEqual(act(text), kind, text)

    def test_reason_receiver_date_and_rules_come_with_the_words_they_rest_on(self):
        text = "Write a leaflet for my patients by March 3 because half of them skip the last dose. It must not use medical words."
        f = self.read(text)
        self.assertEqual((f["outcome"].value, f["receiver"].value, f["deadline"].value), ("make", "my patients", "2027-03-03"))
        self.assertIn("skip the last dose", f["why"].value)
        self.assertEqual(f["rules"].value[0]["strength"], "never")
        for x in f.values():
            for piece in x.basis.split("; "):
                self.assertIn(piece.strip(), text)

    def test_a_date_that_does_not_exist_is_not_made_up(self):
        self.assertNotIn("2027-02-30", str(self.read("Send it by February 30.").values()))

    def test_empty_and_odd_messages_do_not_break_it(self):
        for text in ("?", "...", "ß", "1", "a" * 5000, "\n\n", "Привет, как дела?", "🙂", "SELECT * FROM x; --"):
            self.read(text)


class Hearing(Case):
    def test_a_message_is_enough_and_its_words_stay_exact(self):
        id = self.mind.hear(CLINICS)
        got = self.understood(id)
        self.assertEqual(self.mind.view(id)["messages"][0]["text"], CLINICS)
        self.assertEqual((got["outcome"]["value"], got["events"]["value"]), ("invent", ["offline"]))
        self.assertIn("offline", self.parts(id))
        self.assertTrue(all(e["how"] and e["by"] and 0 <= e["confidence"] <= 1 for e in got.values()))

    def test_a_correction_changes_the_open_request(self):
        id = self.mind.hear("Write a letter to my landlord by Friday.")
        self.assertEqual(self.mind.hear("No, I meant by January 9."), id)
        self.assertEqual(self.understood(id)["deadline"]["value"], "2027-01-09")
        self.mind.hear("No, don't mention the rent.")
        self.assertIn("mention the rent", self.mind.view(id)["rules"][-1]["text"])
        self.assertEqual(len(self.mind.view(id)["messages"]), 3)
        self.assertNotEqual(self.mind.hear("Write a poem about snow."), id)

    def test_a_correction_it_cannot_place_leads_to_a_question(self):
        id = self.mind.hear("Write a letter to my landlord.")
        self.mind.hear("No, the other one.")
        self.assertEqual(self.mind.view(id)["question"]["setting"], "about")
        self.mind.correct(id, "about", "the letter to the bank")
        self.assertNotEqual((self.mind.view(id)["question"] or {}).get("setting"), "about")

    def test_the_users_word_stands_over_a_reading_and_teaches_it(self):
        id = self.mind.hear("Write a letter to my landlord.")
        before = self.mind.experience.trust("outcome from the verb")
        self.mind.correct(id, "outcome", "plan")
        self.assertEqual((self.understood(id)["outcome"]["value"], self.understood(id)["outcome"]["how"]), ("plan", "direct"))
        self.assertLess(self.mind.experience.trust("outcome from the verb"), before)
        self.mind.hear("Write a poem.")
        self.mind.correct(id, "outcome", None)
        self.assertEqual(self.understood(id)["outcome"]["value"], "make")

    def test_a_reader_can_be_added_and_a_broken_finding_does_no_harm(self):
        class Other:
            name = "other"

            def read(self, message, before, today):
                return [Found("scale", "millions", "implied", "size", message), Found("scale", "nonsense", "implied", "size", message),
                        Found("act", "allowed", "stated", "permission", message)]
        self.mind.readers.append(Other())
        got = self.understood(self.mind.hear(CLINICS))
        self.assertEqual(got["scale"]["by"], "reader:other")
        self.assertNotIn("act", got)

    def test_what_the_user_knows_sets_the_wording(self):
        text = "Explain how blood pressure medicine and kidney disease affect each other."
        self.assertIn("everyday words", self.stakes(self.mind.hear(text)))
        self.permanent.state(dict(expert=["Clinical medicine"]))
        id = self.mind.hear(text)
        self.assertEqual(self.understood(id)["level"]["value"], "expert")
        self.assertNotIn("everyday words", self.stakes(id))
        self.assertNotIn("level", self.understood(self.mind.hear("Explain how sailing ships tack against the wind.")))

    def test_what_is_forbidden_holds_for_every_request(self):
        self.permanent.state(dict(forbid=[dict(text="Send messages to my family")]))
        id = self.mind.hear("Write a poem about snow.")
        self.assertIn("Never: Send messages to my family", [r["text"] for r in self.mind.view(id)["rules"]])
        self.assertIn("Never: Send messages to my family", self.mind.brief(id))
        self.assertEqual(self.mind.view(id)["clashes"], [])
        id = self.mind.hear("Send messages to my family about the party.")
        self.assertEqual(self.mind.view(id)["question"]["setting"], "forbid")
        with self.assertRaises(Refused):
            self.mind.work(id, None)


class Rehearsing(Case):
    def test_each_setting_that_shapes_the_result_does(self):
        text, start = "Make a booking tool for the clinic.", None
        cases = dict(receiver=("the night team", "stands alone"), level=("expert", "expert detail"), tools=("Excel", "connections"), fits=("Excel", "connections"),
                     proof=("repeat", "recipe"), language=("Welsh", "language"), use=("know", "-ready to use"), operator=("anyone", "+instructions"),
                     lasts=("decades", "+upkeep"), access=(["sight"], "access"), risk=(1, "second look"), form=(["document"], "-connections"))
        for setting, (value, part) in cases.items():
            with self.subTest(setting):
                mind = Mind(EIC(), EIC().record, "t", TODAY)
                id = mind.hear(text)
                weigh = lambda: {p["id"]: p["at_stake"] for p in mind.view(id)["parts"]}
                before = weigh()
                mind.correct(id, setting, value)
                after, name = weigh(), part.lstrip("+-")
                if part[0] == "-":
                    self.assertLess(after.get(name, 0), before.get(name, 0) or 1)
                else:
                    self.assertGreaterEqual(after[name], before.get(name, 0))
                    self.assertNotEqual(after, before)

    def test_a_need_that_cannot_arise_takes_no_place(self):
        id = self.mind.hear("Make a booking tool for the clinic.")
        self.mind.correct(id, "events", ["rush"])
        got = self.parts(id)
        self.assertIn("rush", got)
        self.assertFalse(set(got) & {"offline", "weather", "attack", "copies"})

    def test_it_asks_only_when_the_answer_could_change_the_result(self):
        id = self.mind.hear("What is the boiling point of water on Everest?")
        self.assertIsNone(self.mind.view(id)["question"])
        id = self.mind.hear("Build a pump that gives insulin to children at night.")
        q = self.mind.view(id)["question"]
        self.assertGreater(q["saves"], 0)
        before = self.parts(id)
        self.mind.answer(id, UNSURE)
        self.assertNotEqual((self.mind.view(id)["question"] or {}).get("setting"), q["setting"])
        self.assertEqual(self.parts(id), before)                # not knowing changes nothing by itself

    def test_how_often_it_asks_is_up_to_the_user(self):
        id = self.mind.hear("Build a pump that gives insulin to children at night.")
        self.permanent.state(dict(asking="never"))
        self.assertIsNone(self.mind.view(id)["question"])
        asked = {}
        for word in ("matters", "often"):
            self.permanent.state(dict(asking=word))
            id, asked[word] = self.mind.hear("Build a pump that gives insulin to children at night."), 0
            while self.mind.view(id)["question"] and asked[word] < 9:
                self.mind.answer(id, UNSURE)
                asked[word] += 1
        self.assertGreater(asked["often"], asked["matters"])

    def test_a_draft_is_held_against_what_was_asked(self):
        id = self.mind.hear("Write a leaflet for my patients because many of them skip the last dose. It must not mention prices.")
        self.mind.correct(id, "goals", [dict(text="They finish the whole box of pills")])
        good = self.mind.rehearse(id, "Take every pill until the box is empty, even when you feel well. If you skip the last dose, the illness can come back.")
        bad = self.mind.rehearse(id, "Our car park closes at nine. Bring coins for the machine.")
        met = lambda r: {x["kind"]: x["met"] for x in r["lines"]}
        for k in ("goals", "why"):
            self.assertGreater(met(good)[k], met(bad)[k])
        self.assertTrue(any("Speak to" in b["do"] for b in bad["back"]))
        self.assertIn("rules", met(good))

    def test_every_starting_chance_is_a_chance_and_every_need_can_be_reached(self):
        for name, table in USUAL.items():
            self.assertAlmostEqual(sum(table.values()), 1, msg=name)
        self.assertEqual(len({n.id for n in NEEDS}), len(NEEDS))
        for n in NEEDS:
            self.assertTrue(0 < n.price < 1 and 1 <= n.step <= 9, n.id)
            for s in n.on:
                self.assertTrue(s.startswith("event:") and s[6:] in dict(BY_ID["events"].options) or s in USUAL, s)


class Reality(Case):
    def test_it_picks_what_the_words_point_to_and_names_the_rest(self):
        v = self.mind.view(self.mind.hear("Can my neighbour legally cut down the old oak tree on our shared border?"))["reality"]
        self.assertIn("Legal and regulatory", [d["name"] for d in v["looked"]])
        self.assertEqual(len(v["looked"]) + len(v["rest"]), len(supplied()))
        self.assertLessEqual(len(v["looked"]), 5)

    def test_the_user_can_add_and_remove_and_it_remembers(self):
        id = self.mind.hear("Plan a street party.")
        first = self.mind.view(id)["reality"]["looked"][0]["name"]
        self.mind.dimension(id, first, False)
        self.mind.dimension(id, "Neighbourly peace", True)
        names = [d["name"] for d in self.mind.view(id)["reality"]["looked"]]
        self.assertNotIn(first, names)
        self.assertEqual(names[0], "Neighbourly peace")
        self.assertIn("Neighbourly peace", [d["name"] for d in self.mind.reality.dimensions()])

    def test_failures_nobody_foresaw_become_a_dimension_of_their_own(self):
        made = None
        for note in ("The smell of it kept everyone away", "It smelled bad and people left", "The perfume gave a bad odor"):
            made = made or self.mind.reality.discover(note)
        self.assertEqual(made["by"], "EIC")
        self.assertIn("smell", made["near"])


class Learning(Case):
    def test_what_failed_in_use_is_weighed_more_and_what_was_spared_less(self):
        id = self.mind.hear("Make a booking tool for the clinic.")
        before = self.stakes(id)["instructions"]
        self.mind.outcome(id, "no", need="instructions")
        self.assertGreater(self.stakes(id)["instructions"], before)
        for _ in range(4):
            self.mind.spare(id, "instructions")
        self.assertLess(self.stakes(id).get("instructions", 0), before)

    def test_a_failure_nobody_had_a_need_for_becomes_one(self):
        id = self.mind.hear("Make a booking tool for the clinic.")
        self.mind.outcome(id, "no", "Night staff wear gloves and the buttons were too small")
        like = self.mind.hear("Make a booking tool for the second clinic.")
        self.assertTrue(any("gloves" in p for p in self.parts(like)))
        self.assertFalse(any("gloves" in p for p in self.parts(self.mind.hear("Write a poem about snow."))))

    def test_what_was_seen_teaches_more_than_what_was_believed(self):
        """The user saw the connection drop and believed that instructions were missing. Both are kept, and what was seen weighs more."""
        id = self.mind.hear("Make a booking tool for the clinic.")
        self.mind.outcome(id, "no", "The wifi went down and nobody could book", need="instructions", think="People had no instructions")
        v = self.mind.view(id)
        self.assertEqual((v["outcome"]["rival"], v["believed"]), ("offline", "People had no instructions"))
        self.assertEqual(self.mind.case(id).claims("believed cause")[0].kind, "proposed")
        self.assertGreater(self.mind.experience.factor("offline"), self.mind.experience.factor("instructions"))
        self.assertGreater(self.mind.experience.factor("instructions"), 1)

    def test_it_asks_what_happened_once_the_result_may_have_been_used(self):
        from datetime import timedelta
        id = self.mind.hear("Make a booking tool for the clinic.")
        self.assertEqual(self.mind.waiting(), [])
        self.mind.today += timedelta(3)
        self.assertEqual(self.mind.waiting(), [id])
        self.mind.outcome(id, "yes")
        self.assertEqual(self.mind.waiting(), [])

    def test_what_was_confirmed_before_is_used_again_and_marked_as_such(self):
        id = self.mind.hear("Write a discharge letter for a patient with asthma.")
        self.mind.correct(id, "level", "new")
        got = self.understood(self.mind.hear("Write a discharge letter for a patient with diabetes."))
        self.assertEqual((got["level"]["value"], got["level"]["how"]), ("new", IMPLIED))
        self.assertNotIn("level", self.understood(self.mind.hear("Fix the brakes on my bicycle.")))

    def test_the_purpose_of_one_request_is_never_carried_into_another(self):
        id = self.mind.hear("Write a discharge letter for a patient with asthma.")
        self.mind.correct(id, "why", "They come back within a week")
        self.assertNotIn("why", self.understood(self.mind.hear("Write a discharge letter for a patient with diabetes.")))

    def test_a_repeated_answer_is_offered_as_permanent_and_only_the_user_makes_it_so(self):
        for subject in ("asthma", "a broken arm", "the flu"):
            self.mind.correct(self.mind.hear(f"Write a letter about {subject}."), "tone", "warm")
        self.assertEqual([(p["id"], p["value"]) for p in self.permanent.proposals()], [("tone", "warm")])
        self.assertNotIn("tone", self.permanent.own())
        self.permanent.settle("tone", "experience", True)
        self.assertEqual(self.permanent.own()["tone"], "warm")

    def test_nothing_is_remembered_when_the_user_does_not_allow_it(self):
        self.permanent.state(dict(memory="no"))
        self.mind.correct(self.mind.hear("Write a discharge letter for a patient with asthma."), "level", "new")
        picture = self.mind.picture(self.mind.hear("Write a discharge letter for a patient with diabetes."))
        self.assertNotIn("earlier requests", {e.by for e in picture.entries("level")})


class Working(Case):
    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ledger = Path(folder.name) / "ledger.jsonl"
        self.project.attach(LAMP)

    def test_a_request_reaches_eics_own_work_with_what_was_said(self):
        id = self.mind.hear("Make the lamps work by January 9.")
        self.mind.correct(id, "keep", ["put out"])
        self.assertEqual(self.mind.work(id, self.ledger)["state"], "waiting")
        case = self.mind.eic.record.open(id)
        self.assertEqual(case.value("design")["system"]["keep"], ["put out"])
        self.assertIn("Make the lamps work", case.value("brief"))
        self.assertEqual(self.mind.accept(id, True)["state"], "finished")
        self.mind.correct(id, "keep", ["light"])
        self.assertEqual(self.mind.report(id)["state"], "changed")

    def test_an_assumption_never_steers_the_work(self):
        id = self.mind.hear("Make the lamps work.")
        self.mind.picture(id).say("keep", ["light"], "a stage", IMPLIED, "a hunch", .9)
        self.mind.work(id, self.ledger)
        self.assertNotIn("keep", {k for k, v in self.mind.eic.record.open(id).value("design")["system"].items() if v})

    def test_a_date_in_the_words_that_has_passed_stops_the_start(self):
        id = self.mind.hear("Make the lamps work by 2026-12-01.")
        with self.assertRaises(Refused):
            self.mind.work(id, self.ledger)


class Traced(unittest.TestCase):
    def test_every_requirement_points_at_code_and_tests_that_exist(self):
        root = Path(__file__).parents[1]
        sys.path.insert(0, str(root / "assurance"))
        from build_understanding_matrix import rows
        for r in rows():
            with self.subTest(r["id"]):
                self.assertEqual(bool(r["code"]), r["state"] != "planned")
                self.assertTrue(r["test"] or r["state"] != "built")
                self.assertTrue(r["check"] or r["state"] != "planned")
                if r["code"]:
                    path, name = r["code"].split(":")
                    self.assertRegex((root / path).read_text(encoding="utf-8"), rf"(?m)^\s*(def|class|function|async function) {name.split('.')[-1]}\b|^{name}\b.*=|^[A-Z, ]*\b{name}\b.* = ")
                if r["test"]:
                    path, name = r["test"].split("::")
                    self.assertIn(f"def {name}(", (root / path).read_text(encoding="utf-8"))
        with (root / "assurance/UNDERSTANDING_MATRIX.csv").open(encoding="utf-8") as f:
            self.assertEqual(list(csv.DictReader(f)), rows())


if __name__ == "__main__":
    unittest.main()
