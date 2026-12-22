"""From the words to the situation behind them. The sentences here were written with the reader, so they show what it does and not how well."""
from datetime import date
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
from eic.foundation import EIC  # noqa: E402
from eic.understanding import Mind  # noqa: E402
from eic.understanding.knowledge import is_a, toward  # noqa: E402
from eic.understanding.situation import Situation  # noqa: E402
from eic.understanding.words import content  # noqa: E402

DAY = date(2026, 12, 22)


def read(text):
    return {f.setting: f for f in Situation().read(text, None, DAY)}


class Knowledge(unittest.TestCase):
    def test_a_word_is_known_by_what_it_is_a_kind_of(self):
        self.assertGreater(is_a("nurses", ("professional",)), .5)
        self.assertGreater(is_a("spreadsheet", ("software",)), .5)
        self.assertEqual(is_a("spreadsheet", ("person",)), 0)
        self.assertGreater(is_a("neighbours", ("person",)), .5)        # British spelling, and a plural

    def test_people_connect_harm_with_some_things_and_not_with_others(self):
        harm = "someone hurt injured died sick dangerous harm"
        self.assertGreater(toward(content("wound infection of a patient"), harm), toward(content("a poem for the garden party"), harm) + 1)


class CurrentWords(unittest.TestCase):
    """What this message says comes before settings and before earlier requests."""

    def held(self, message, settings=None, earlier=()):
        mind = Mind(EIC(), EIC().record, "here", DAY)
        mind.setup.base.state(settings or {})
        for text, confirmed in earlier:
            id = mind.hear(text)
            for k, v in confirmed.items():
                mind.correct(id, k, v)
        return {k: e.value for k, e in mind.picture(mind.hear(message)).held().items()}

    def test_letting_go_of_something_is_understood_and_is_no_prohibition(self):
        for text in ("Give me a rough idea of the price of a week in Lisbon. No sources needed.", "Explain how a lock works, skip the references.",
                     "Sketch a treehouse. It does not have to be tested."):
            self.assertEqual(self.held(text, dict(proof="sources"))["proof"], "none", text)
            self.assertNotIn("rules", self.held(text))
        self.assertNotEqual(self.held("The app does not have to be tested on old phones.", dict(proof="sources"))["proof"], "none")

    def test_what_is_usual_for_the_user_gives_way_to_this_request(self):
        self.assertEqual(self.held("Usually I want everything in Dutch, but write this letter in English.", dict(language="Dutch"))["language"], "English")

    def test_what_hung_on_an_earlier_receiver_is_not_carried_to_another(self):
        old = [("Write a summary of the board meeting", dict(receiver="the board", level="expert"))]
        self.assertEqual(self.held("Write a summary of the board meeting", (), old)["level"], "expert")
        self.assertEqual(self.held("Write a summary of the board meeting for my grandfather.", (), old)["level"], "new")
        self.assertNotIn("level", self.held("Write a summary of the board meeting, but not as usual.", (), old))

    def test_each_part_has_to_be_worth_more_than_the_one_before(self):
        mind = Mind(EIC(), EIC().record, "here", DAY)
        v = mind.view(mind.hear("Plan a surprise party for my wife next Friday."))
        self.assertLessEqual(len(v["parts"]), 6)
        self.assertTrue(v["considered"])                       # the rest is shown and not dropped in silence


class Reading(unittest.TestCase):
    def test_what_is_only_implied_is_assumed_and_never_called_stated(self):
        got = read("Write a eulogy for the ceremony.")
        self.assertEqual((got["form"].value, got["lasts"].value), (["document"], "once"))
        self.assertEqual({got["form"].how, got["lasts"].how}, {"implied"})
        self.assertTrue(all(0 < f.chance < 1 for f in got.values() if f.chance))

    def test_finding_no_harm_in_the_words_is_not_taken_for_safety(self):
        for text in ("Which mushrooms from the forest can we eat?", "My son is allergic to nuts and starts at a new school in January. What do I tell his teacher?"):
            self.assertNotIn("worst", read(text))

    def test_who_has_to_be_told_is_no_expert_in_it(self):
        self.assertNotIn("level", read("My son is allergic to nuts. What do I tell his teacher?"))
        self.assertEqual(read("Make a dosing calculator for surgeons.")["level"].value, "expert")

    def test_the_same_words_with_other_people_make_another_situation(self):
        new, expert = (read(f"Write a page about insulin for {who}.")["level"].value for who in ("my grandchildren", "the surgeons"))
        self.assertEqual((new, expert), ("new", "expert"))

    def test_trouble_is_found_by_its_kind(self):
        self.assertIn("weather", read("Plan the market so that it can go on when there is a blizzard.")["events"].value)
        self.assertIn("attack", read("Explain to my uncle how to avoid swindlers.")["events"].value)

    def test_a_wish_is_a_request_and_says_who_it_is_for(self):
        got = read("My nephew wants a kite for the beach.")
        self.assertEqual((got["kind"].value, got["receiver"].value.lower()), ("instruct", "my nephew"))
        self.assertEqual(read("I want the drivers to stop skipping the brake test.")["outcome"].value, "prevent")

    def test_nothing_is_concluded_from_a_correction_or_a_yes(self):
        self.assertNotIn("worst", read("No, the other patient."))
        self.assertNotIn("receiver", read("Yes, go ahead."))


class Fit(unittest.TestCase):
    def setUp(self):
        self.mind = Mind(EIC(), EIC().record, "test", DAY)

    def sources(self, text):
        id = self.mind.hear(text)
        return {n.id: c for _, c, n in self.mind._parts(id)[2].ranked()}["recipe"]

    def test_a_habit_of_work_counts_in_its_field_and_not_for_a_birthday(self):
        plain = self.sources("Plan a birthday party with games.")
        self.mind.setup.base.state(dict(role="Physicist", expert=["Physics and astronomy"], proof="repeat"))
        self.assertLess(self.sources("Plan a birthday party with games."), plain + .1)
        self.assertGreater(self.sources("Measure the magnetic field of the electron beam and write the physics report."), plain + .3)

    def test_the_users_own_answers_outweigh_what_usually_goes_with_an_outcome(self):
        texts = ("Explain tides.", "Explain how rust forms.", "Explain inflation.", "Explain how kites fly.", "Explain jet lag.", "Explain compost.")
        self.assertEqual(self.mind.picture(self.mind.hear(texts[0])).value("use"), "know")
        for t in texts[1:]:
            self.mind.correct(self.mind.hear(t), "use", "give")
        self.assertEqual(self.mind.picture(self.mind.hear("Explain how magnets work.")).value("use"), "give")


if __name__ == "__main__":
    unittest.main()
