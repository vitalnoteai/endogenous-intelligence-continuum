"""Stages 01 and 02 and page 4 of Cody's architecture of 22 December 2026: the living chart, tasks, stopping, and when EIC asks.
A test here shows that the step is there. It does not show that it helps."""
from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1]))
from eic.foundation import EIC  # noqa: E402
from eic.understanding import Mind  # noqa: E402
from eic.understanding.chart import ROWS  # noqa: E402
from eic.understanding.questions import BY_ID, QUESTIONS  # noqa: E402
from eic.understanding.store import Refused  # noqa: E402
from eic.understanding.tasks import barred, halt, split  # noqa: E402

DAY = date(2026, 12, 22)


class Case(unittest.TestCase):
    def setUp(self):
        self.base = EIC().record
        self.mind = Mind(EIC(), self.base, "t", DAY)

    def chart(self, id):
        return {d["name"]: d for d in self.mind.view(id)["chart"]}


class Input(Case):
    def test_a_word_stops_pauses_and_takes_up_work(self):
        for text, state in (("Stop working on this.", "stopped"), ("Never mind.", "stopped"), ("Hold off for now.", "paused"), ("Go on.", "open"), ("Please continue with it", "open"),
                            ("Stop the leak in the kitchen.", None), ("Cancel my gym membership.", None), ("Wait for the plumber and then paint the wall.", None)):
            with self.subTest(text):
                self.assertEqual(halt(text), state)

    def test_stopped_work_does_not_start_and_keeps_what_was_made(self):
        id = self.mind.hear("Make a booking tool for the clinic.")
        self.mind.rehearse(id, "Open the page and press book.")
        self.mind.eic.outside.grant("setup:open", "owner", "move", "open", 600, 5)
        self.assertEqual(self.mind.hear("Hold off for now."), id)
        self.assertEqual((self.mind.view(id)["state"], self.mind.view(id)["question"]), ("paused", None))
        self.assertIsNotNone(self.mind.view(id)["review"])
        self.assertFalse(self.mind.eic.outside.permits("move", "open"))
        for call in (lambda: self.mind.work(id, None), lambda: self.mind.allow(id, ["open"], True)):
            self.assertRaises(Refused, call)
        self.mind.hear("Go on.")
        self.assertEqual(self.mind.view(id)["state"], "open")
        self.assertFalse(self.mind.eic.outside.permits("move", "open"))      # going on does not bring a permission back

    def test_words_take_a_permission_back_and_never_give_one(self):
        id = self.mind.hear("Make a booking tool for the clinic.")
        self.mind.correct(id, "act", "ask")
        self.mind.hear("You may do everything outside now.", id)
        self.assertEqual(self.mind.picture(id).value("act"), "ask")
        self.mind.hear("Don't change anything in the live system.")
        self.assertEqual(self.mind.picture(id).value("act"), "nothing")
        self.assertFalse(barred("Don't change the heading."))

    def test_a_change_reopens_only_what_it_touches(self):
        id = self.mind.hear("Write a leaflet about flu for the parents.")
        self.mind.rehearse(id, "Flu comes back every winter.")
        self.mind.correct(id, "trigger", BY_ID["trigger"].options[0][0])
        kept = self.mind.view(id)
        if not kept["changed"]["touched"]:
            self.assertIsNotNone(kept["review"])
        self.mind.hear("No, it is for the doctors, and it must not mention names.")
        v = self.mind.view(id)
        self.assertTrue(v["changed"]["touched"])
        self.assertIn("receiver", v["changed"]["settings"])
        self.assertIsNone(v["review"])
        self.assertEqual(self.mind.requests(), [id])


class Understanding(Case):
    def test_a_request_is_split_into_connected_tasks(self):
        self.assertEqual([(t["does"], t["needs"]) for t in split("Write a leaflet about flu and translate it into Spanish, then send it to the clinic by Friday.")],
                         [("write", []), ("translate", [1]), ("send", [2])])
        self.assertEqual([(t["does"], t["needs"]) for t in split("Make a survey for the parents. Print the survey and hang up a poster.")], [("make", []), ("print", [1]), ("hang", [])])
        self.assertEqual([t["do"] for t in split("Design a logo and a flyer for the bake sale.")], ["Design a logo for the bake sale", "Design a flyer for the bake sale"])
        for one in ("Write a story about a dog and a cat.", "Explain how vaccines work and why some need boosters.", "Build an app that tells nurses which patient to see first."):
            self.assertEqual(len(split(one)), 1, one)

    def test_what_all_tasks_share_is_kept_once(self):
        got = self.mind.view(self.mind.hear("Write a note for the parents and print it by Friday. It must not mention names."))["tasks"]
        self.assertEqual(len(got["tasks"]), 2)
        self.assertEqual(len(got["shared"]), 2)

    def test_how_it_is_now_is_read_and_forbids_nothing(self):
        got = self.mind.picture(self.mind.hear("We currently use a paper list. We tried a phone tree, but nobody answers. Find a better way to reach the volunteers.")).answers()
        self.assertIn("paper list", got["now"])
        self.assertEqual(got["tried"][0]["text"], "a phone tree")
        self.assertNotIn("rules", got)


class Chart(Case):
    def test_it_has_the_28_dimensions_and_every_setting_has_a_place(self):
        self.assertEqual(len(ROWS), 28)
        placed = {s for _, _, settings in ROWS for s in settings}
        self.assertEqual({q.id for q in QUESTIONS} - placed, set())
        self.assertEqual(placed - set(BY_ID), set())

    def test_only_what_the_request_touches_is_looked_at(self):
        d = self.chart(self.mind.hear("Write a note for the parents by Friday, because many of them miss the bus."))
        for name in ("Intent", "Purpose", "Desired state", "Time"):
            self.assertEqual(d[name]["state"], "known", name)
        for name in ("Authority", "Outcome verification", "Constraints"):
            self.assertEqual(d[name]["state"], "not touched", name)

    def test_a_guess_is_never_shown_as_known(self):
        for text in ("Make something for the garden.", "Fix the pump in the basement."):
            id = self.mind.hear(text)
            held = self.mind.picture(id).held()
            for d in self.mind.view(id)["chart"]:
                if d["state"] == "known" and d["settings"]:
                    self.assertTrue(any(held[k].how not in ("implied", "found") for k in d["settings"]) or d["name"] in ("Input meaning", "Opportunity"), d)


class Asking(Case):
    def test_it_carries_on_when_one_result_serves_both_readings(self):
        """Whether it is used once or for some weeks, the same result will do. One text cannot serve a beginner and an expert."""
        r = self.mind._parts(self.mind.hear("Make something for the garden."))[2]
        r.chances["lasts"] = dict(once=.5, weeks=.5, years=0, decades=0, centuries=0)
        both, _ = r.split("lasts")
        r.chances["level"] = dict(new=.5, some=0, expert=.5)
        apart, _ = r.split("level")
        self.assertLess(both, .2)
        self.assertGreater(apart, .2)

    def test_it_names_the_readings_that_do_not_fit(self):
        v = self.mind.view(self.mind.hear("Make something for the garden."))
        self.assertEqual({d["name"]: d["state"] for d in v["chart"]}["Interpretations"], "open")
        self.assertIsNotNone(v["question"])


if __name__ == "__main__":
    unittest.main()
