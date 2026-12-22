"""Word meanings are found by predicting events. The languages here are random letters, so nothing about English can help."""
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "practice/understanding"))
from eic.understanding.language import Event, Lexicon, lesson  # noqa: E402
from words_from_events import carry, word  # noqa: E402

THINGS = [("class", f"c{i}") for i in range(12)]


def teach(lexicon, rng, says, lessons, plain=("ta", "ku", "mi")):
    gave = []
    for _ in range(lessons):
        here = [Event(str(i), frozenset(rng.sample(THINGS, 3))) for i in range(5)]
        text = " ".join([says[c] for c in here[0].concepts] + rng.choices(plain, k=2))
        gave.append(lexicon.learn(text, here, 0))
    return gave


class Language(unittest.TestCase):
    def setUp(self):
        self.rng, used = random.Random(3), {"ta", "ku", "mi"}
        self.says = {c: word(self.rng, used) for c in THINGS}

    def test_meanings_are_found_from_nothing_and_empty_words_get_none(self):
        x = Lexicon()
        gave = teach(x, self.rng, self.says, 300)
        self.assertAlmostEqual(gave[0], 1 / 5)                  # the first prediction knows nothing
        self.assertGreater(sum(gave[-50:]) / 50, .9)
        for c, w in self.says.items():
            self.assertEqual(x.means(w, 1)[0][0], c)
        self.assertFalse({"ta", "ku", "mi"} & set(x.held()))

    def test_a_word_that_changes_its_meaning_is_started_over_with_the_old_one_on_record(self):
        x = Lexicon()
        teach(x, self.rng, self.says, 300)
        a, b = THINGS[:2]
        self.says[a], self.says[b] = self.says[b], self.says[a]
        teach(x, self.rng, self.says, 500)
        for c in (a, b):
            self.assertEqual(x.means(self.says[c], 1)[0][0], c)

        self.assertTrue(any("no longer does" in p for c in (a, b) for p in x.words[self.says[c]].past))

    def test_when_words_have_nothing_to_do_with_events_nothing_is_claimed(self):
        x = Lexicon()
        for _ in range(500):
            here = [Event(str(i), frozenset(self.rng.sample(THINGS, 3))) for i in range(5)]
            x.learn(" ".join(self.rng.sample(sorted(self.says.values()), 3)), here, 0)
        self.assertLess(len(x.held()), 3)
        self.assertLess(x.score / x.lessons, .05)

    def test_meanings_carry_over_to_systems_never_seen_only_through_bcso_relations(self):
        right, chance, _ = carry(11, 300, "relations")
        self.assertGreater(right, chance + .4)
        for way in ("swapped", "names"):                       # relations mixed up by lot, or only the parts' own names
            other, chance, _ = carry(11, 300, way)
            self.assertLess(other, chance + .12)

    def test_it_survives_being_saved(self):
        x = Lexicon()
        teach(x, self.rng, self.says, 60)
        y = Lexicon.restored(json.loads(json.dumps(x.saved())))
        here = [Event(str(i), frozenset(self.rng.sample(THINGS, 3))) for i in range(5)]
        text = " ".join(list(self.says.values())[:4])
        for a, b in zip(x.predict(text, here), y.predict(text, here)):
            self.assertAlmostEqual(a, b)

    def test_a_practice_line_that_hands_over_the_answer_is_refused(self):
        good = dict(text="the tank ran low", event="a", among=["a", "b"], source=dict(kind="person", name="x", date="2026-12-22"))
        self.assertEqual(lesson(good), good)
        for bad in (dict(text="BCSOR:015 of the tank"), dict(event="c"), dict(among=["a"]), dict(source=dict(kind="unknown", name="x", date="")), dict(label="depletes")):
            with self.assertRaises(ValueError):
                lesson(good | bad)

    def test_while_disconnected_nothing_can_reach_a_model(self):
        script = """
import socket, subprocess, sys
from eic.understanding.language import Connected, disconnected
from datetime import date
from eic.foundation import EIC
from eic.understanding import Mind
tries = [lambda: socket.create_connection(("127.0.0.1", 9), 1), lambda: subprocess.run(["true"]), lambda: __import__("eic.llm_partner")]
with disconnected():
    for t in tries:
        try:
            t()
            sys.exit("got out")
        except Connected:
            pass
    m = Mind(EIC(), EIC().record, "t", date(2026, 12, 22))
    assert m.view(m.hear("Write a letter to my landlord by Friday."))["understood"]
"""
        got = subprocess.run([sys.executable, "-W", "ignore", "-c", script], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual((got.returncode, got.stderr), (0, ""))


if __name__ == "__main__":
    unittest.main()
