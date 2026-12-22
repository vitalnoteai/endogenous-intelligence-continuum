"""Public sources turned into lessons, trained states, the judge that keeps the answers, and practice on examples."""
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.hypertraining import corrections, foresight, grounded, judge, programs, wanted  # noqa: E402
from eic.hypertraining.amend import STATES, Amends  # noqa: E402
from eic.hypertraining.views import NONE, Sense, every_view, look  # noqa: E402


def talk(id, *turns, service="tea-1"):
    """turns: (speaker, text, {label: words})"""
    return dict(conversation_id=id, instruction_id=service, utterances=[
        dict(speaker=s, text=t, segments=[dict(text=w, annotations=[dict(name=k)]) for k, w in m.items()]) for s, t, m in turns])


TALK = talk("a", ("USER", "A large tea please", {"tea.size.accept": "large"}), ("ASSISTANT", "Where to?", {}), ("USER", "To the office", {"tea.place": "the office"}),
            ("ASSISTANT", "Large is sold out", {"tea.size.reject": "large"}), ("USER", "Then a small one", {"tea.size": "small"}))


class Lessons(unittest.TestCase):
    def test_the_message_is_tied_to_the_exchange_it_changes(self):
        (item, answer), = corrections.lessons(TALK, "TM-1")
        self.assertEqual((answer, item["message"], item["heard"]), (0, "Then a small one", "Large is sold out"))

    def test_a_learner_never_gets_labels_answers_or_the_scenario(self):
        with tempfile.TemporaryDirectory() as d:
            corrections.build([TALK, talk("b", *[(s, t + " now", m) for s, t, m in [(u["speaker"], u["text"], {}) for u in TALK["utterances"]]])], "TM-1", Path(d) / "x")
            for row in judge.lines(Path(d) / "x/items.jsonl"):
                self.assertEqual(set(row), {"id", "history", "heard", "message"})
                self.assertNotRegex(json.dumps(row), "tea\\.|tea-1|TM-1")

    def test_a_choice_named_twice_in_one_turn_is_no_change(self):
        self.assertEqual(corrections.marks(dict(segments=[dict(text=w, annotations=[dict(name="tea.size")]) for w in ("small", "large")])), {})


ITEM = dict(id="1", history=[["What size?", "A large one"], ["When?", "At 8:30"], ["Where to?", "The office"]], heard="8:30 is taken", message="Then 9:15 please")


class Views(unittest.TestCase):
    def test_every_view_reads_every_place_and_only_finite_amounts_come_out(self):
        for v in every_view():
            for i in (0, 1, 2, NONE):
                self.assertTrue(all(-1e3 < x < 1e3 for x in look(v, ITEM, i).values()), v)

    def test_a_time_is_seen_to_be_like_a_time(self):
        amounts = [look(("share", "message", "said", "shape"), ITEM, i)["amount"] for i in range(3)]
        self.assertEqual(amounts.index(max(amounts)), 1)

    def test_an_untrained_state_has_no_opinion_and_a_saved_one_says_the_same(self):
        self.assertEqual(len(set(Sense().chances(ITEM))), 1)
        s = Sense([("share", "message", "said", "shape")], {"share|message|said|shape": {"amount": 2.0}})
        self.assertEqual(s.chances(ITEM), Sense.restored(json.loads(json.dumps(s.saved()))).chances(ITEM))


class Judged(unittest.TestCase):
    def folder(self, d):
        (Path(d) / "items.jsonl").write_text(json.dumps(ITEM) + "\n")
        (Path(d) / "answers.jsonl").write_text(json.dumps(dict(id="1", answer=1, service="tea", conversation="a", origin="x")) + "\n")
        return d

    def test_the_right_exchange_counts_and_a_tie_does_not(self):
        s = Sense([("share", "message", "said", "shape")], {"share|message|said|shape": {"amount": 2.0}})
        with tempfile.TemporaryDirectory() as d:
            r = judge.judge(self.folder(d), dict(trained=s.saved(), blank=Sense().saved()), [("trained", "blank")])
        self.assertEqual((r["results"]["trained"]["found"], r["results"]["blank"]["found"]), (1.0, 0.0))

    def test_a_test_is_unseen_only_once(self):
        with tempfile.TemporaryDirectory() as d:
            judge.judge(self.folder(d), dict(blank=Sense().saved()), [])
            with self.assertRaises(RuntimeError):
                judge.judge(d, dict(blank=Sense().saved()), [])
            self.assertFalse(judge.judge(d, dict(blank=Sense().saved()), [], repeat=True)["unseen"])

    def test_an_item_that_carries_its_answer_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            self.folder(d)
            (Path(d) / "items.jsonl").write_text(json.dumps(dict(ITEM, answer=1)) + "\n")
            with self.assertRaises(ValueError):
                judge.judge(d, dict(blank=Sense().saved()), [])


def wants(*turns):
    """(what is heard, what the user says, what they want after it) in the form of MultiWOZ."""
    out = []
    for heard, message, state in turns:
        out += [dict(speaker="SYSTEM", utterance=heard, frames=[]), dict(speaker="USER", utterance=message, frames=[dict(service="hotel", state=dict(slot_values=state))])]
    return dict(dialogue_id="d1", services=["hotel"], turns=out)


class Wanted(unittest.TestCase):
    start = [("Hello", "A cheap hotel please", dict(price=["cheap"])), ("Which day?", "Friday, 2 nights", dict(price=["cheap"], day=["friday"], stay=["2"]))]

    def last(self, message, state):
        return list(wanted.lessons(wants(*self.start, ("Nothing is free.", message, state)), "MultiWOZ"))[-1:]

    def test_a_new_value_points_to_the_statement_that_gave_the_old_one(self):
        self.assertEqual(self.last("An expensive one then", dict(price=["expensive"], day=["friday"], stay=["2"]))[0][1], 0)
        self.assertEqual(self.last("Then 1 night", dict(price=["cheap"], day=["friday"], stay=["1"]))[0][1], 1)

    def test_a_value_that_is_new_or_worded_otherwise_changes_nothing(self):
        self.assertIsNone(self.last("In the north", dict(price=["cheap"], day=["friday"], stay=["2"], area=["north"]))[0][1])
        self.assertIsNone(self.last("Yes, Friday", dict(price=["cheap"], day=["fri", "friday"], stay=["2"]))[0][1])

    def test_where_the_record_cannot_say_the_message_is_left_out(self):
        self.assertEqual(self.last("Another one", dict(price=["expensive"], day=["friday"], stay=["2"])), [])       # not in the message
        self.assertEqual(self.last("Expensive, 1 night", dict(price=["expensive"], day=["friday"], stay=["1"])), [])   # two statements at once


class Grounded(unittest.TestCase):
    task = dict(scene=dict(floor_plan="Room1"), plan=dict(high_pddl=[dict(discrete_action=dict(action=a, args=x)) for a, x in
                [("GotoLocation", ["mug"]), ("PickupObject", ["mug"]), ("PutObject", ["mug", "sink"]), ("NoOp", [])]]),
                turk_annotations=dict(anns=[dict(high_descs=["walk over", "take the mug", "drop it in the sink"]), dict(high_descs=["one step short"])]))

    def test_each_sentence_points_to_its_step_and_no_name_is_handed_over(self):
        events, rows = grounded.lessons(self.task)
        self.assertEqual([r["text"] for r in rows], ["walk over", "take the mug", "drop it in the sink"])
        self.assertEqual(len({r["event"] for r in rows}), 3)
        self.assertNotRegex(json.dumps(events), "(?i)mug|sink|pickup")

    def test_a_thing_keeps_its_code_from_step_to_step(self):
        steps = [grounded.step(p) for p in self.task["plan"]["high_pddl"][:3]]
        self.assertEqual(len(set.intersection(*({tuple(c) for c in s} for s in steps))), 1)

    def test_the_range_goes_by_rooms(self):
        rows = [dict(group=g) for g in "aabb"]
        self.assertEqual(grounded.ahead(rows, [1, 1, 1, 1], [0, 0, 0, 0])["low"], 1)
        self.assertLess(grounded.ahead(rows, [1, 1, 0, 0], [0, 0, 1, 1])["low"], 0)


class Foresight(unittest.TestCase):
    def world(self, n=3000):
        rng = np.random.default_rng(0)
        beat = np.sin(np.arange(n) * 2 * np.pi / 37)                 # a rhythm of 37 steps, which nobody tells
        return np.column_stack([beat + .3 * rng.normal(size=n), rng.normal(size=n)])

    def test_it_finds_a_rhythm_nobody_told_it_of(self):
        w = foresight.World(self.world(), 0, 5)
        best, score, _ = foresight.search(w, 2000, 150)
        self.assertLess(score, .25)
        self.assertTrue(any(b.what == 0 for b in best))

    def test_nothing_later_than_what_is_known_is_looked_at(self):
        x = self.world()
        later = x.copy()
        later[2000:] = 99
        a, b = (foresight.World(t, 0, 5) for t in (x, later))
        self.assertEqual(foresight.search(a, 2000, 40)[:2], foresight.search(b, 2000, 40)[:2])
        windows = [foresight.Window(0, 0, 3, "level"), foresight.Window(1, 7, 2, "rise")]
        cut = 2004                                                  # five steps ahead: known up to 1999
        self.assertTrue(np.allclose(foresight.follow(a, windows, 1990, 2100)[0][:cut - 1990 + 1], foresight.follow(b, windows, 1990, 2100)[0][:cut - 1990 + 1]))

    def test_a_gap_takes_the_last_known_value_and_not_the_next(self):
        w = foresight.World([[1.0], [float("nan")], [5.0]], 0, 1)
        self.assertEqual(list(w.raw), [1, 1, 5])

    def test_a_rival_that_foretells_badly_loses_its_say_and_only_known_results_count(self):
        x = self.world()
        w = foresight.World(x, 0, 5)
        good, bad = [foresight.Window(0, 32, 1, "level"), foresight.Window(0, 69, 1, "level")], [foresight.Window(1, 3, 1, "level")]
        out, _, lean = foresight.together(w, [good, bad], 1500, 2500)
        self.assertGreater(lean[0], .8)
        x[2000:] = 50
        self.assertTrue(np.allclose(out[:505], foresight.together(foresight.World(x, 0, 5), [good, bad], 1500, 2500)[0][:505]))

    def test_what_was_not_measured_is_no_evidence(self):
        x = self.world(4000)
        x[1200:2300, 0] = np.nan                                    # nothing was measured for a long time
        w = foresight.World(x, 0, 5)
        best, score, _ = foresight.search(w, 3000, 150)
        self.assertLess(score, .3)
        self.assertEqual(foresight.study(x, 0, 5, 1500, (1,), 20)[1]["test"], 4000 - 2300)


TRIP = [("Hello, what can I do?", "I need a table at an Italian place"), ("For what time?", "7 pm please"), ("How many people?", "There are 4 of us")]
PLAIN = [("I will book it.", "Actually make it 8 pm", 1), ("They have no table at 7 pm.", "How about 8 pm then?", 1), ("So a table for 4?", "No, for 5 people", 2),
         ("That place is closed.", "Can we do a Thai place instead?", 0), ("All set for 4 people.", "Sorry, there are 6 of us now", 2), ("Shall I book it?", "Yes, go ahead", None),
         ("It is booked.", "Thank you, bye", None), ("Which day?", "On Friday", None), ("Anything else?", "Do they have parking?", None), ("Under which name?", "Miller", None)]


def plain(sense):
    """How many of the plain cases a state gets right. Written before the state they are meant for was trained."""
    a = Amends(STATES / "amend.json")
    a.sense = sense
    return sum(a.about(message, TRIP, heard)[0] == answer for heard, message, answer in PLAIN)


class Amending(unittest.TestCase):
    said = [("Where to?", "The airport"), ("What time?", "7 pm")]

    def test_nothing_said_before_or_nothing_said_now_changes_nothing(self):
        self.assertEqual(Amends(STATES / "amend.json").about("make it 8", [])[0], None)
        self.assertEqual(Amends(STATES / "amend.json").about("  ", self.said)[0], None)

    def test_the_answer_counts_from_the_first_statement_even_when_only_the_latest_are_read(self):
        class Last:
            def chances(self, item):
                n = len(item["history"])
                return [0.0] * (n - 1) + [.9, .1]
        a = Amends(STATES / "amend.json")
        a.sense = Last()
        self.assertEqual(a.about("no, 8", self.said * 10), (19, .9))

    def test_the_state_carries_its_source_its_license_and_its_limit(self):
        about = json.loads((STATES / "amend.json").read_text(encoding="utf-8"))["about"]
        self.assertTrue(about["source"] and about["license"] and about["limit"])


class Programs(unittest.TestCase):
    def test_eic_gets_numbers_and_nothing_of_the_wording_or_the_solution(self):
        p = dict(task_id=1, text="Write a function to add", code="def add(a, b):\n    return a + b", test_list=["assert add(1, 2) == 3", "assert add(5, 5) == 10", "assert add(7, 2) == 9"])
        t = programs.task(p)
        self.assertTrue(all(i["a"] + i["b"] == o for i, o in t["shown"] + t["kept"]))
        self.assertNotIn("add", json.dumps(t))
        self.assertFalse({json.dumps(c) for c in t["shown"]} & {json.dumps(c) for c in t["kept"]})

    def test_a_problem_with_one_result_for_everything_is_left_out(self):
        p = dict(task_id=2, text="", code="def f(a):\n    return 7", test_list=["assert f(1) == 7", "assert f(2) == 7"])
        self.assertIsNone(programs.task(p))

    def test_text_and_fractions_are_not_forced_into_whole_numbers(self):
        self.assertIsNone(programs.calls(dict(test_list=["assert f('a') == 1"])))
        self.assertIsNone(programs.calls(dict(test_list=["assert f(1.5) == 1"])))


if __name__ == "__main__":
    unittest.main()
