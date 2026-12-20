"""Evidence checks independent of the original ZIP, including corruption tests."""
from copy import deepcopy
import gzip
import json
import unittest

from bridge.continuum.language import challenge, induction, runtime
from verification.language_study import SAVED, check, profile_table


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads(gzip.decompress(SAVED.read_bytes()))

    def test_recompute_predictions_using_exclusively_permitted_history(self):
        plans = check(self.saved)
        self.assertEqual(len(plans), 7)
        data = self.saved["result"]
        history = deepcopy(data["pilot"])
        for i, b in enumerate(data["blocks"]):
            growth = b["growth"]
            records = growth["records"]
            runtime.definitions(records)
            self.assertTrue(all(len(p) == 18 + i * 12 for p in history.values()))
            forecasts = induction.forecast(growth["selected"], records, history, b["anchors"])
            self.assertEqual(forecasts, b["forecasts"]["evolved"])
            for d in history:
                history[d].extend(b["anchors"][d])

    def test_late_seal_changed_forecast_or_incomplete_measurement_cannot_pass(self):
        altered = deepcopy(self.saved)
        events = altered["events"]
        index = next(i for i, e in enumerate(events) if e["kind"] == "sealed-language")
        events[index], events[index + 1] = events[index + 1], events[index]
        with self.assertRaisesRegex(ValueError, "misordered"):
            check(altered)
        altered = deepcopy(self.saved)
        forecasts = altered["result"]["blocks"][1]["forecasts"]["evolved"]["D01"]
        next(iter(forecasts.values()))[0] = None
        with self.assertRaisesRegex(ValueError, "prediction"):
            check(altered)
        altered = deepcopy(self.saved)
        del altered["result"]["blocks"][0]["replications"]["D30"]
        with self.assertRaisesRegex(ValueError, "profile"):
            check(altered)

    def test_profile_totals_and_primary_gate_are_recounted(self):
        published = SAVED.with_name("language-profiles.csv")
        self.assertEqual(profile_table(self.saved), published.read_text(encoding="utf-8"))
        data = self.saved["result"]
        recount = {key: 0 for key in data["decision"]["totals"]}
        for block in data["blocks"]:
            by_profile = {name: [] for name in recount}
            for d, trials in block["replications"].items():
                for name, counts in by_profile.items():
                    predictions = block["forecasts"][name][d]
                    correct = sum(predictions[k][i] == event["response"]
                                  for i, t in enumerate(trials) for k, event in t["events"].items())
                    n = sum(len(t["events"]) for t in trials)
                    self.assertEqual(dict(n=n, correct=correct), block["profiles"][d][name])
                    recount[name] += correct
                    counts.append(correct / n)
            for name, values in by_profile.items():
                self.assertAlmostEqual(sum(values) / len(values), block["scores"][name]["macro"], places=9)
            winner = all(block["scores"]["evolved"]["correct"] > block["scores"][key]["correct"]
                         and sum(by_profile["evolved"]) > sum(by_profile[key])
                         for key in ("previous_eic", "repeat_last"))
            self.assertEqual(winner, data["decision"]["passed"][block["number"] - 1])
        self.assertEqual(recount, {k: v["correct"] for k, v in data["decision"]["totals"].items()})

    def test_followup_ignores_first_study_replications(self):
        data = deepcopy(self.saved["result"])
        history, programs = challenge.freeze(data)
        for block in data["blocks"]:
            del block["replications"]
            del block["forecasts"]
            del block["profiles"]
        self.assertEqual((history, programs), challenge.freeze(data))
        self.assertEqual({len(v) for v in history.values()}, {54})
        self.assertEqual(programs["evolved"], data["selected"])

    def test_followup_requires_strict_wins_and_rejects_missing_controls(self):
        observations = {d: {k: ["ties"] * challenge.N for k in entry["goals"]}
                        for d, entry in self.saved["result"]["catalog"].items()}
        predictions = {k: deepcopy(observations) for k in
                       ("evolved", "frozen", "no_library", "pooled", "matched", "repeat_last")}
        result = challenge.score_all(predictions, observations)
        self.assertFalse(result["sustained"])
        for key in ("frozen", "no_library"):
            row = next(iter(predictions[key]["D01"].values()))
            for i in range(0, challenge.N, challenge.WIDTH):
                row[i] = "losses"
        self.assertTrue(challenge.score_all(predictions, observations)["sustained"])
        row[challenge.WIDTH] = "ties"
        self.assertEqual(challenge.score_all(predictions, observations)["passed"], [True, False, True])
        del predictions["no_library"]
        with self.assertRaisesRegex(ValueError, "control"):
            challenge.score_all(predictions, observations)
