"""Properties of the anonymous case interface and bounded program search."""
from copy import deepcopy
import gzip
import importlib.util
import json
from unittest import TestCase, skipUnless

from bridge.continuum.invention import frozen, lab, predict_many
from bridge.continuum.invention.learner import apply_model, examples, fit, validate
from bridge.continuum.invention.terms import PROGRAMS, context


def load():
    return json.loads(gzip.decompress(lab.CASES.read_bytes()))


class AnonymousTests(TestCase):
    def test_independent_of_order_and_symbol_spelling(self):
        cases = [d["case"] for d in load()[::41]]
        predictions = predict_many(cases)
        self.assertEqual(predict_many(list(reversed(cases))), list(reversed(predictions)))
        altered = deepcopy(cases)
        for data in altered:
            for row in data["events"]:
                row[0] = "new_" + row[0]
        self.assertEqual(predict_many(altered), ["new_" + s for s in predictions])
        for case, symbol in zip(cases, predictions):
            self.assertIn(symbol, {s for s, _, _ in case["events"]})

    def test_cannot_accept_task_identity_or_target(self):
        item = load()[0]
        for extra in (dict(target=item["target"]), dict(family="any"), dict(answer="A")):
            with self.assertRaises(ValueError):
                predict_many([dict(item["case"], **extra)])
        with self.assertRaises(ValueError):
            predict_many([dict(query=True, events=[["A", 2, 1]] * 10)])
        self.assertEqual(predict_many([dict(query=1, events=[["A", 0, 0]] * 5)]), [None])

    def test_no_undeclared_fields_or_generated_python(self):
        _, history = context(load()[0]["case"])
        tree = frozen()["trees"][0]
        for invalid in [dict(tree, feature="family"), dict(tree, answer="any"),
                        dict(use=["all", 1, "unknown", 0, "sum"]), dict(tree, at=float("nan"))]:
            with self.assertRaises(ValueError):
                validate(dict(trees=[invalid]), history.features)

    def test_every_expression_handles_sparse_contexts(self):
        case = dict(query=9, events=[["a", 1, 0], ["a", 1, -1], ["b", 9, 0], ["b", 1, 2]])
        for query in (9, 1, -99):
            _, h = context(dict(case, query=query))
            for program in PROGRAMS:
                self.assertIn(h.evaluate(program)[0], (0, 1))
            report = apply_model(frozen(), dict(case, query=query), detail=True)
            self.assertEqual(sum(report["votes"].values()), len(report["paths"]))

    @skipUnless(importlib.util.find_spec("numpy"), "Training requires the scientific environment.")
    def test_training_learns_from_observations_and_rejects_duplicates(self):
        rows = load()[:60]
        with self.assertRaisesRegex(ValueError, "Repeated"):
            examples([rows[0]]*60)
        data = examples(rows)
        candidate, trace = fit(data, range(len(rows)), count=1)
        self.assertTrue(trace[0])
        self.assertTrue(all(s["before"] < s["after"] for s in trace[0]))
        self.assertIn(apply_model(candidate, rows[0]["case"])["state"], ("prediction", "abstained"))
