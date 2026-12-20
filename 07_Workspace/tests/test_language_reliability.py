"""Regression cases for applying a learned program and grading its evidence.

Run from 07_Workspace with python -B -m unittest discover -s tests -p test_language_reliability.py.
Only the checked-in study and a temporary project are used.
"""
from contextlib import closing
from copy import deepcopy
import gzip
import json
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bridge.continuum.journal import Journal
from bridge.continuum.language import application, assessment, challenge, runtime
from bridge.registry import execute
from verification.language_study import SAVED, check


class LanguageReliability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads(gzip.decompress(SAVED.read_bytes()))
        cls.model = cls.evidence["result"]
        cls.catalog = cls.model["catalog"]

    def test_one_symbol_never_implies_certainty(self):
        for count, query in ((1, 200), (12, 1)):
            with self.subTest(count=count):
                result = application.apply_case(self.model, dict(query=query, events=[["alpha", 1, .2]] * count))
                self.assertEqual(result["state"], "abstained")
                self.assertIsNone(result["output"])
                self.assertTrue(result["reason"].strip())
                self.assertEqual(result["weights"], {"alpha": 1.0})

    def test_tie_among_leaders_is_order_independent(self):
        events = [["a", 1, 0], ["b", 1, 0], ["c", .5, 0]]
        for seq in (events, list(reversed(events))):
            with self.subTest(first=seq[0][0]):
                result = application.apply_case(self.model, dict(query=1, events=seq))
                self.assertEqual(result["state"], "abstained")
                self.assertIsNone(result["output"])
                self.assertTrue(result["reason"].strip())
                self.assertIs(result["tied"], True)
                weights = result["weights"]
                self.assertEqual(set(weights), {"a", "b", "c"})
                self.assertAlmostEqual(sum(weights.values()), 1)
                self.assertEqual(weights["a"], weights["b"])
                self.assertGreater(weights["b"], weights["c"])

    def test_unique_leader_still_predicts(self):
        events = [["a", 1, 0], ["b", .5, 0]]
        result = application.apply_case(self.model, dict(query=1, events=events))
        self.assertEqual((result["state"], result["output"]), ("prediction", "a"))
        self.assertEqual(set(result["weights"]), {"a", "b"})
        self.assertAlmostEqual(sum(result["weights"].values()), 1)

    def test_abstention_is_a_dependent_receipt(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
            model = deepcopy(self.model)
            with closing(Journal("local")) as journal:
                journal.begin("evolution")
                with journal.commit(model) as write:
                    write("INSERT INTO bindings VALUES(?,?)", (model["scope"], journal.run))
            case = json.dumps(dict(query=1, events=[["a", 1, 0], ["b", 1, 0]]))
            report = execute("eic.operator", dict(method=model["run"], case=case))["result"]
            data = report["data"]
            self.assertEqual(data["state"], "abstained")
            self.assertIsNone(data["output"])
            self.assertNotIn("Predicted the next symbol", report["summary"])
            self.assertNotIn("None", report["summary"])
            with closing(Journal("local")) as journal:
                self.assertEqual(journal.explain(data["run"])["dependencies"], [model["run"]])
            revision = execute("eic.revise", dict(method=model["run"]))["result"]["data"]
            self.assertIn(data["run"], revision["withdrawn"])

    def test_numeric_calls_preserve_bounds_and_reject_saturation(self):
        # The first learned operation accumulates twice its argument.
        name = self.model["library"][0]["name"]

        def calculate(*values):
            return application.apply_case(self.model, dict(call=name, inputs=[list(values)]))["output"]

        self.assertEqual(calculate(500000, -500000, -500000), [1000000, 0, -1000000])
        for values in ((800000, 800000, -800000), (-800000,), (300000, 300000)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                calculate(*values)
        # Clipping can be hidden even when the final result is inside the range.
        entry, tree = runtime.generalize(["sub", ["add", "hit", "hit"], "hit"])
        model = dict(library=[entry], selected=tree)
        with self.assertRaises(ValueError):
            application.apply_case(model, dict(call=entry["name"], inputs=[[800000]]))

    def panel(self, frozen):
        n = challenge.N if frozen else assessment.PAIRS
        truth = {d: {k: ["ties"] * n for k in entry["goals"]} for d, entry in self.catalog.items()}
        names = ["evolved", "frozen", "no_library", "pooled", "matched", "repeat_last"]
        if not frozen:
            names.append("previous_eic")
        return {k: deepcopy(truth) for k in names}, truth

    def grade(self, frozen, predictions, truth):
        if frozen:
            return challenge.score_all(predictions, truth)
        scores, profiles = assessment.assess(predictions, truth, self.catalog)
        block = dict(scores=scores, profiles=profiles)
        return assessment.verdict([deepcopy(block) for _ in range(assessment.BLOCKS)])

    def test_bad_control_label_cannot_manufacture_a_frozen_win(self):
        predictions, truth = self.panel(True)
        self.assertFalse(self.grade(True, predictions, truth)["sustained"])
        for key in ("frozen", "no_library"):
            row = next(iter(predictions[key]["D01"].values()))
            for i in range(0, challenge.N, challenge.WIDTH):
                row[i] = "invalid"
        with self.assertRaises(ValueError):
            self.grade(True, predictions, truth)

    def test_malformed_vectors_are_rejected(self):
        for frozen in (False, True):
            for target in ("evolved", "frozen", "truth"):
                for bad in (None, ["gains"]):
                    predictions, truth = self.panel(frozen)
                    result = truth if target == "truth" else predictions[target]
                    result["D01"][next(iter(result["D01"]))] = bad
                    with self.subTest(frozen=frozen, target=target, bad=bad), self.assertRaises(ValueError):
                        self.grade(frozen, predictions, truth)

    def test_prior_eic_abstention_counts_as_a_miss(self):
        predictions, truth = self.panel(False)
        row = next(iter(predictions["previous_eic"]["D01"].values()))
        row[0] = None
        scores, _ = assessment.assess(predictions, truth, self.catalog)
        prior = scores["previous_eic"]
        self.assertEqual((prior["n"], prior["correct"], prior["skipped"]), (1212, 1211, 1))

    def test_both_strict_comparisons_are_required(self):
        # D01 has one endpoint, D05 has four. Losing 1 vs 4 respectively
        # ties the profile means. The reverse trade of 1 vs 1 ties total hits.
        cases = [(("D01", 1), ("D05", 4), False),
                 (("D05", 1), ("D01", 1), False),
                 (("D01", 0), ("D01", 1), True)]
        for frozen in (False, True):
            width = challenge.WIDTH if frozen else assessment.PAIRS
            for candidate, controls, expected in cases:
                predictions, truth = self.panel(frozen)
                for key, result in predictions.items():
                    domain, count = candidate if key == "evolved" else controls
                    for seq in list(result[domain].values())[:count]:
                        for i in range(0, len(seq), width):
                            seq[i] = "losses"
                with self.subTest(frozen=frozen, candidate=candidate, controls=controls):
                    verdict = self.grade(frozen, predictions, truth)
                    self.assertEqual(verdict["passed"], [expected] * 3)
                    self.assertEqual(verdict["sustained"], expected)

    def test_equal_history_gain_is_confined_to_one_profile(self):
        follow_up = SAVED.with_name("frozen-study.json.gz")
        final = json.loads(gzip.decompress(follow_up.read_bytes()))["result"]
        for blocks, expected in ((self.model["blocks"], 8), ([final], 12)):
            changed = []
            for block in blocks:
                forecasts = block["forecasts"]
                for domain, rows in block["replications"].items():
                    for i, row in enumerate(rows):
                        for key, event in row["events"].items():
                            guess = forecasts["evolved"][domain][key][i]
                            if guess != forecasts["no_library"][domain][key][i]:
                                self.assertEqual(guess, event["response"])
                                changed.append(domain)
            self.assertEqual(changed, ["D15"] * expected)

    def test_qualification_matches_the_final_sealed_program(self):
        self.assertEqual(len(check(self.evidence)), 7)
        for key, bad in dict(state="held", complete=False, selected="hit", library=[]).items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(dict(self.evidence, result=dict(self.model, **{key: bad})))


if __name__ == "__main__":
    unittest.main()
