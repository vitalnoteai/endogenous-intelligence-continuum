"""The training pipeline: what may come in, what is kept apart, and what the test at the end is worth."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "practice/understanding"))
from eic.understanding.language import Lexicon  # noqa: E402
from eic.understanding.training import check, final, gather, read, split, train  # noqa: E402
from pipeline import make  # noqa: E402


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            make(folder, systems=70, each=30)
            cls.about, cls.events, cls.rows = read(folder)

    def test_a_good_source_passes_and_a_bad_one_says_why(self):
        self.assertTrue(check(self.about, self.events, self.rows)[0]["ready"])
        for change in ({"license": ""}, {"license": "CC-BY-NC-4.0"}, {"link": None}, {"by a model": True}):
            got = check(self.about | change, self.events, self.rows)[0]
            self.assertFalse(got["ready"], change)
            self.assertTrue(got["stops"])

    def test_lines_that_may_not_be_used_are_left_out_and_counted(self):
        r = self.rows[0]
        bad = [r, r | dict(text="write to ann@example.org"), r | dict(text="call 555-201-3344 now"), r | dict(text="BCSOR:015 it is"), r | dict(event="nowhere"),
               r | dict(among=[r["event"]]), r | dict(text=""), r | dict(by="?")]
        got, good = check(self.about, self.events, [*self.rows, *bad])
        self.assertEqual(sum(got["facts"]["left_out"].values()), len(bad))
        self.assertEqual(good, self.rows)

    def test_what_is_set_aside_is_whole_systems_and_always_the_same(self):
        parts, prints = split(self.rows)
        groups = [{r["group"] for r in v} for v in parts.values()]
        self.assertFalse(groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
        self.assertEqual(prints, split(list(reversed(self.rows)))[1])
        self.assertTrue(all(parts.values()))

    def test_what_is_learned_holds_on_systems_never_seen_and_untrained_it_does_not(self):
        parts, _ = split(self.rows)
        lexicon, how = train(self.events, parts["learn"], parts["practice"], 800)
        got, nothing = final(lexicon, self.events, parts["held"]), final(Lexicon(), self.events, parts["held"])
        self.assertGreater(got["right"], .75)
        self.assertAlmostEqual(nothing["bits"], 0)
        self.assertLess(got["off"], .15)
        self.assertGreater(got["says none when none fits"], got["says none when one fits"] + .2)
        self.assertLessEqual(how["lessons"], 800)

    def test_mixed_up_answers_teach_nothing(self):
        parts, _ = split(self.rows)
        wrong = [r | dict(event=r["among"][i % len(r["among"])]) for i, r in enumerate(parts["learn"])]
        lexicon, _ = train(self.events, wrong, parts["practice"], 800)
        self.assertLess(final(lexicon, self.events, parts["held"])["bits"], .3)

    def test_several_sources_train_their_own_parts_and_no_line_set_aside_is_learned_elsewhere(self):
        import json
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            make(home / "a", systems=30, each=20)
            make(home / "b", systems=30, each=20, seed=6)
            about = json.loads((home / "b/source.json").read_text())
            (home / "b/source.json").write_text(json.dumps(about | {"name": "Second world"}))
            shared = [json.loads(x)["text"] for x in (home / "a/lessons.jsonl").read_text().splitlines()]
            for name, change in (("c", {"part": "changes", "name": "Talk"}), ("d", {"part": "changes", "name": "Closed", "license": "CC-BY-NC-4.0"})):
                (home / name).mkdir()
                (home / name / "source.json").write_text(json.dumps(about | change))
                (home / name / "lessons.jsonl").write_text("\n".join(json.dumps(dict(text=t, group=f"talk {i}", by="person")) for i, t in enumerate(shared)))
            parts, records = gather([home / x for x in "abcd"])
        self.assertEqual({r["source"]: r["ready"] for r in records}, {"Made-up world": True, "Second world": True, "Talk": True, "Closed": False})
        self.assertEqual({r["license"] for r in records}, {"CC0-1.0", "CC-BY-NC-4.0"})
        self.assertEqual({k: {r["source"] for r in p["learn"]} for k, p in parts.items()}, {"words": {"Made-up world", "Second world"}, "changes": {"Talk"}})
        aside = {r["text"] for p in parts.values() for r in p["held"]}
        self.assertFalse(aside & {r["text"] for p in parts.values() for r in p["learn"] + p["practice"]})
        self.assertGreater(parts["changes"]["taken out of learn"], 0)
        lexicon, _ = train(parts["words"]["events"], parts["words"]["learn"], parts["words"]["practice"], 200)
        self.assertEqual(lexicon.lessons, 200)

    def test_it_stops_when_time_is_up(self):
        parts, _ = split(self.rows)
        self.assertEqual(train(self.events, parts["learn"], parts["practice"], 10**6, seconds=.2)[1]["stopped"], "time")


if __name__ == "__main__":
    unittest.main()
