"""Every setting changes something, the three models speak against each other, and the stages have their connection.
A test here shows that an answer has its effect. It does not show that the effect is a good one."""
from datetime import date
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
from eic.foundation import EIC  # noqa: E402
from eic.understanding import Mind  # noqa: E402
from eic.understanding.clauses import roles  # noqa: E402
from eic.understanding.questions import BY_ID, LINES, MOVES, QUESTIONS, SAVED  # noqa: E402
from eic.understanding.store import Refused  # noqa: E402
from eic.understanding.terms import SPEAK  # noqa: E402

DAY = date(2026, 12, 22)
NEUTRAL = {("new", 3), ("speed", 3), ("price", 3), ("simple", 3), ("private", "open"), ("review", "never"), ("outcome", "make"), ("served", "me")}      # answers that ask for nothing out of the ordinary, or say what EIC takes for granted here


class Case(unittest.TestCase):
    def setUp(self):
        self.mind = Mind(EIC(), EIC().record, "t", DAY)

    def state(self, id):
        """All that an answer can move: the parts and their weight, the demands, the guesses and the sides of reality."""
        v = self.mind.view(id)
        return (sorted((p["id"], p["at_stake"]) for p in v["parts"] + v["considered"]), len(v["parts"]), sorted(t["part"] for t in v["terms"]),
                sorted((a["id"], a["value"], a["chance"]) for a in v["assumed"]), sorted(d["name"] for d in v["reality"]["looked"]))


class Settings(Case):
    def test_none_is_only_saved(self):
        self.assertEqual([q.id for q in QUESTIONS if q.effect == SAVED], [])

    def test_every_option_changes_something(self):
        special = {"about": ["the pump in the cellar"], "field": ["Clinical medicine", "Construction"], "asker": ["a nurse"], "swap": [], "want": []}
        for id in MOVES:
            q = BY_ID[id]
            answers = special.get(id) if id in special else [o[0] for o in q.options] if q.kind in ("choice", "many") else list(range(1, 6)) if q.kind == "scale" else []
            for answer in answers:
                if (id, answer) in NEUTRAL:
                    continue
                with self.subTest(id, answer=answer):
                    mind = self.mind = Mind(EIC(), EIC().record, "t", DAY)
                    a = mind.hear("Make a booking tool for the clinic." if (id, answer) in (("simple", 4), ("simple", 5)) else "Make something for the garden.")
                    before = self.state(a)
                    mind.correct(a, id, [answer] if q.kind in ("many", "pick") else answer)
                    self.assertNotEqual(self.state(a), before)

    def test_an_answer_in_words_is_a_line_the_result_is_held_against(self):
        self.assertEqual(set(LINES) | {"about", "asker"}, set(SPEAK))
        line = "the wooden bridge over the river"
        for id in LINES:
            with self.subTest(id):
                self.mind = Mind(EIC(), EIC().record, "t", DAY)
                a = self.mind.hear("Make something for the garden.")
                self.mind.correct(a, id, [dict(text=line)] if BY_ID[id].kind == "items" else line)
                self.assertIn(id, [t["setting"] for t in self.mind.view(a)["terms"]])
                self.assertIn(line, self.mind.brief(a))
                met = [next(x["met"] for x in self.mind.rehearse(a, d)["lines"] if x["kind"] == id) for d in ("It uses the wooden bridge over the river.", "Soup is best served hot.")]
                (self.assertLess if SPEAK[id] == "not" else self.assertGreater)(*met)

    def test_how_to_speak_to_the_user_is_not_put_on_other_people(self):
        self.mind.setup.base.state(dict(tone="direct"))
        mine, other = (self.mind.view(self.mind.hear(t))["terms"] for t in ("Explain to me how a lock works.", "Explain to my grandmother how a lock works."))
        self.assertEqual(([t["setting"] for t in mine], [t["setting"] for t in other]), (["tone"], []))

    def test_what_is_open_is_filled_with_a_guess_and_its_chance(self):
        v = self.mind.view(self.mind.hear("Make something for the garden."))
        got = {a["id"]: a for a in v["assumed"]}
        self.assertLessEqual({"use", "worst", "proof"} - {e["id"] for e in v["understood"]}, set(got))
        self.assertTrue(all(0 < a["chance"] < 1 for a in v["assumed"]))

    def test_starting_chances_move_to_what_this_user_confirms(self):
        def chance():
            return {a["id"]: a["chance"] for a in self.mind.view(self.mind.hear("Sort these photos."))["assumed"] if a["value"] == "tested"}.get("proof", 0)
        before = chance()
        for i in range(9):
            self.mind.correct(self.mind.hear(f"Plan trip number {i} to the mountains."), "proof", "tested")
        self.assertGreater(self.mind.experience.start("proof", dict(none=.75, sources=.15, tested=.07, repeat=.03))["tested"], .5)
        self.assertGreaterEqual(chance(), before)

    def test_fewer_extras_after_not_needed_and_more_after_something_was_missing(self):
        start = self.mind.experience.crowd(.6)
        for _ in range(6):
            self.mind.experience.spared("upkeep")
        tight = self.mind.experience.crowd(.6)
        for _ in range(14):
            self.mind.experience.outcome("x", False, "sources")
        self.assertGreater(tight, start)
        self.assertLess(self.mind.experience.crowd(.6), start)


class Models(Case):
    def test_reality_speaks_against_an_assumption_and_weakens_it(self):
        id = self.mind.hear("Write a poem for the party.")
        self.mind.picture(id).say("worst", "little", "reader:x", "implied", "a guess", .7)
        calm = dict(self.mind._parts(id)[2].chances["worst"])
        self.mind.correct(id, "touches", ["health"])
        found = [c for c in self.mind.view(id)["challenges"] if c["setting"] == "worst"]
        self.assertEqual((found[0]["by"], found[0]["open"]), ("reality", True))
        self.assertLess(self.mind._parts(id)[2].chances["worst"]["little"], calm["little"])

    def test_the_users_word_is_questioned_and_stands(self):
        id = self.mind.hear("Write a poem for the party.")
        self.mind.correct(id, "worst", "little")
        self.mind.correct(id, "touches", ["health"])
        v = self.mind.view(id)
        self.assertEqual([c["open"] for c in v["challenges"] if c["setting"] == "worst"], [False])
        self.assertEqual({e["id"]: e["value"] for e in v["understood"]}["worst"], "little")

    def test_what_cannot_both_hold_in_use_is_shown(self):
        id = self.mind.hear("Make a report on the bridge by tomorrow.")
        self.mind.correct(id, "proof", "repeat")
        self.assertTrue(any("no time" in c["why"] for c in self.mind.view(id)["challenges"]))

    def test_a_reason_that_is_trouble_names_another_route(self):
        id = self.mind.hear("Write a poster for the pool, because the children forget to shower.")
        offer = self.mind.view(id)["offers"]
        self.assertEqual([(o["id"], o["value"]) for o in offer], [("outcome", "prevent")])
        self.assertEqual({e["id"]: e["value"] for e in self.mind.view(id)["understood"]}["outcome"], "make")      # only named, never taken
        self.assertEqual(self.mind.view(self.mind.hear("Write a poster for the pool, because the summer party is on Sunday."))["offers"], [])
        self.mind.setup.base.state(dict(swap="no"))
        self.assertEqual(self.mind.view(self.mind.hear("Write a poster for the gym, because the members forget to pay."))["offers"], [])


class Words(Case):
    def test_the_order_of_words_says_who_acts(self):
        rows = [roles(t)[0] for t in ("The nurse calls the doctor.", "The doctor calls the nurse.", "The nurse was called by the doctor.", "My tenant does not pay the rent.")]
        self.assertEqual([(r["who"], r["what"], r["denied"]) for r in rows],
                         [("nurse", "doctor", False), ("doctor", "nurse", False), ("doctor", "nurse", False), ("tenant", "rent", True)])

    def test_words_quoted_from_someone_else_are_no_order(self):
        id = self.mind.hear('Summarize this email for my manager: "Never tell Bob about it. Send the full list by Friday."')
        got = {e["id"] for e in self.mind.view(id)["understood"]}
        self.assertFalse(got & {"rules", "deadline"})
        self.assertIn("Bob", self.mind.view(id)["messages"][0]["text"])
        id = self.mind.hear("Answer this for me.\n> You must pay by Friday.")
        self.assertFalse({e["id"] for e in self.mind.view(id)["understood"]} & {"rules", "deadline"})

    def test_a_few_words_change_what_they_name(self):
        id = self.mind.hear("Write a leaflet for the parents by January 8.")
        for text in ("Sorry, I meant January 15.", "No, for the teachers.", "On second thought, in Spanish."):
            self.assertEqual(self.mind.hear(text), id)
        got = {e["id"]: e["value"] for e in self.mind.view(id)["understood"]}
        self.assertEqual((got["deadline"], got["receiver"], got["language"]), ("2027-01-15", "the teachers", "Spanish"))
        self.assertNotEqual(self.mind.hear("Name my cat."), id)


class Stages(Case):
    def setUp(self):
        super().setUp()
        self.id = self.mind.hear("Write a leaflet for my patients by March 3, because many of them skip the last dose.")
        self.desk = self.mind.desk(self.id)

    def test_stage_03_learns_what_is_missing_and_brings_it_with_its_source(self):
        first = self.desk.missing()[0]
        self.assertTrue(first["saves"] > 0 and first["ask"])
        rev = self.mind.case(self.id).rev
        self.desk.found("level", "some", "clinic survey 2025, page 4", .8)
        self.assertEqual(self.desk.changed(rev), ["level"])
        for bad in (("outcome", "plan", "a book"), ("act", "allowed", "a book"), ("level", "new", " ")):
            with self.assertRaises(Refused):
                self.desk.found(*bad, .8)
        self.mind.correct(self.id, "level", "new")
        self.assertEqual(self.mind.picture(self.id).value("level"), "new")

    def test_stage_04_keeps_odds_and_never_a_fact(self):
        row = dict(candidates=[dict(id="BCSO:1", label="Reserve", odds=.3)], none=.5, others=.2)
        self.desk.bind(dict(parts=dict(tank=row), evidence=[], settled=False))
        self.assertEqual(self.desk.classes()["tank"]["none"], .5)
        self.assertNotIn("Reserve", str(self.mind.view(self.id)))
        with self.assertRaises(Refused):
            self.desk.bind(dict(parts=dict(tank=dict(row, none=.9)), evidence=[], settled=False))

    def test_stage_05_gets_how_it_is_and_how_it_should_be(self):
        gap = self.desk.gap()
        self.assertEqual((gap["now"][0]["does"], gap["now"][0]["what"], gap["now"][0]["by_person"]), ("skip", "last dose", True))
        self.assertTrue(gap["wanted"] and gap["between"])

    def test_stages_06_and_10_get_the_purpose_and_the_shape(self):
        self.mind.setup.base.state(dict(bound=["law"]))
        self.assertIn("skip", self.desk.purpose()["why"])
        self.assertTrue(self.desk.purpose()["must_hold"])
        shape = self.desk.shape()
        self.assertEqual(shape["terms"][0]["setting"], "bound")
        self.assertTrue(shape["about"]["deadline"]["said"])
        self.assertTrue(self.desk.held("Take every pill."))


if __name__ == "__main__":
    unittest.main()
