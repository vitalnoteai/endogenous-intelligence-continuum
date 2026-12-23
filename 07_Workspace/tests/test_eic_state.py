"""The shared state, trust in evidence, and the coupled functions.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_state.py.
"""
import os
import random
import sqlite3
import unittest
from decimal import Decimal as D
from math import exp
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bridge.eic import trust
from bridge.eic.field import EDGES, FUNCTIONS, STATED, SUPPOSED, Field
from bridge.eic.state import State
from bridge.eic.values import pack, unpack


class Shared(unittest.TestCase):
    def setUp(self):
        self.home = TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        held = patch.dict(os.environ, {"EIC_STATE_DIR": self.home.name, "EIC_SEED": "/nowhere"})
        held.start()
        self.addCleanup(held.stop)
        self.state = State("one")
        self.addCleanup(lambda: self.state.close())

    def test_a_request_outlives_the_process(self):
        rid = self.state.add("request", text="How much?", status="open", need={"examples": [["a", "b"]]}, meaning={"kind": "dose"})
        self.state.close()
        self.state = State("one")
        row = self.state.get("request", rid)
        self.assertEqual((row["text"], row["need"], row["meaning"]), ("How much?", {"examples": [["a", "b"]]}, {"kind": "dose"}))

    def test_changes_made_together_take_effect_together_or_not_at_all(self):
        with self.assertRaises(RuntimeError):
            with self.state.together():
                self.state.add("kind", title="half done")
                with self.state.together():
                    self.state.memo("note", {"a": 1})
                raise RuntimeError("stopped midway")
        self.assertEqual(self.state.count("kind"), 0)
        self.assertIsNone(self.state.memo("note"))

    def test_values_come_back_exactly_as_they_went_in(self):
        for value in (("const", D("0.10")), (("a", (1, D("2.50"))), ()), "text", 10 ** 30, True, ()):
            with self.subTest(value=value):
                back = unpack(__import__("json").loads(__import__("json").dumps(pack(value))))
                self.assertEqual((back, repr(back)), (value, repr(value)))

    def test_a_state_begun_by_an_earlier_version_is_brought_up_to_date(self):
        path = self.state.root / "state.sqlite3"
        self.state.close()
        db = sqlite3.connect(path)
        db.execute("ALTER TABLE capability DROP COLUMN seen")
        db.commit()
        db.close()
        self.state = State("one")
        cid = self.state.add("capability", kind="k", status="qualified", program=["const", 1])
        self.assertEqual(self.state.get("capability", cid)["seen"], 0)


class Trust(unittest.TestCase):
    def test_outcomes_teach_which_evidence_deserves_belief(self):
        """In this made-up world only hard tests predict being right. The weights have to find that out."""
        rng, rows = random.Random(5), []
        for _ in range(600):
            x = trust.facts(rng.uniform(10, 60), rng.uniform(10, 120), rng.uniform(0, 20))
            rows.append((x, int(rng.random() < 1 / (1 + exp(-(2.0 * x[2] - 3))))))
        learned = trust.refit(rows)
        self.assertGreater(learned[2], 1.4)
        self.assertLess(learned[1], 0.3)
        self.assertLess(trust.score(rows, learned), 0.8 * trust.score(rows, trust.START))

    def test_one_miss_among_several_hits_lowers_belief_and_repeated_misses_end_it(self):
        """The controller first refits after five outcomes."""
        x = trust.facts(20, 100, 18)
        before, once, often = trust.chance(trust.START, x), trust.chance(trust.refit([(x, 1)] * 4 + [(x, 0)]), x), trust.chance(trust.refit([(x, 0)] * 60), x)
        self.assertTrue(0.6 < once < before)
        self.assertLess(often, 0.1)
        self.assertAlmostEqual(trust.chance(trust.refit([(x, 1)] * 190 + [(x, 0)] * 10), x), 0.95, delta=0.01)

    def test_limits_on_the_weights_hold_without_distorting_the_rest(self):
        """Longer methods did better in this world. The weight may not say so, and belief must still match the rate seen."""
        rng, rows = random.Random(8), []
        for _ in range(500):
            short = rng.random() < 0.5
            rows.append((trust.facts(20 if short else 100, 100, 5), int(rng.random() < (0.3 if short else 0.7))))
        learned = trust.refit(rows)
        self.assertEqual(learned[1], 0.0)
        self.assertAlmostEqual(sum(trust.chance(learned, x) for x, _ in rows) / len(rows), sum(r for _, r in rows) / len(rows), delta=0.03)

    def test_surprise_is_what_a_guess_would_have_cost(self):
        self.assertGreater(trust.surprise("813", ["1", "2", "3"] * 5), trust.surprise("yes", ["yes", "no"] * 5))
        self.assertLess(trust.surprise("yes", ["yes"] * 20), 0.1)

    def test_rivals_share_belief_by_length(self):
        best, share, every = trust.blend([("a", 20, 1.0), ("b", 23, 1.0), ("a", 30, 1.0)])
        self.assertEqual((best, every), ("a", ["a", "b"]))
        self.assertTrue(0.6 < share < 0.75)


class Functions(unittest.TestCase):
    def healthy(self, **changed):
        rows = {f: (1.0, 1.0, 0.3, 0.2, 0.0) for f in FUNCTIONS}
        rows.update(changed)
        return rows

    def test_the_diagram_has_seventeen_functions_and_twenty_eight_dependencies(self):
        self.assertEqual((len(FUNCTIONS), len(set(EDGES)), len(STATED) + len(SUPPOSED)), (17, 28, 28))
        self.assertTrue(all(a in FUNCTIONS and b in FUNCTIONS and a != b for a, b in EDGES))

    def test_shortage_in_one_function_weakens_those_that_depend_on_it(self):
        well, short = Field().observe(self.healthy()), Field().observe(self.healthy(evidence=(0.2, 0.5, 2.0, 0.5, 0.0)))
        self.assertLess(short["evidence"], 0)
        for downstream in ("verification", "causal model"):
            self.assertLess(short[downstream], well[downstream])
        self.assertEqual(short["recovery"], well["recovery"])

    def test_unmet_demand_becomes_debt_and_slack_repays_it(self):
        field = Field()
        for _ in range(6):
            field.observe(self.healthy(verification=(0.3, 1.0, 3.0, 0.2, 0.0)))
        owed = field.debt["verification"]
        self.assertGreater(owed, 0.1)
        for _ in range(30):
            field.observe(self.healthy())
        self.assertLess(field.debt["verification"], 0.2 * owed)


if __name__ == "__main__":
    unittest.main()
