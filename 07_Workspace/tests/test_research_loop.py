"""Reject broken controls, leakage, unbound relations and unsupported use."""
from contextlib import closing
from copy import deepcopy
import gzip
import json
from importlib.util import find_spec
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from bridge.continuum.invention import frozen, predict_many, lab, meaning, policy, transfer, repair
from bridge.continuum.invention.reference_interpreter import predict
from bridge.continuum.journal import Journal
from bridge.continuum.language.assessment import observed
from bridge.registry import execute

# Measurements from the original simulators, kept as inputs because those programs need a 183 MB archive.
DATA = Path(__file__).with_name("data")


def load():
    return json.loads(gzip.decompress(lab.CASES.read_bytes()))


def study(name):
    return json.loads(gzip.decompress((DATA / name).read_bytes()))["result"]


class Controls(TestCase):
    def test_probe_prices_denial_and_no_signal(self):
        forecasts = [["a", "b"], ["a", "b"], ["c", "d"]]
        self.assertIsNone(policy.next_probe(forecasts, [0, 1], [0, 1, 2], .5))
        self.assertEqual(policy.next_probe(forecasts, [0, 1], [0, 1, 2], .49)["value"], .5)
        self.assertIsNone(policy.next_probe(forecasts, [0], [0, 1, 2], 0))
        self.assertIsNone(policy.next_probe(forecasts, [0, 1], [0], 0))
        sealed = []
        cases = [r["case"] for r in load()[:25]]
        def refuse(index):
            self.assertEqual(sealed[-1]["index"], index)
            return None
        trials = policy.probe(frozen(), cases, refuse, lambda **entry: sealed.append(entry), 2, 0)
        self.assertTrue(trials)
        self.assertEqual(trials[0]["remaining"], trials[0]["assumptions"])

    def test_unbound_relation_and_missing_evidence(self):
        bindings = meaning.load()
        meaning.require_edge(bindings, "BCSO:0842", "BCSOR:101", "BCSO:0114")
        with self.assertRaises(ValueError):
            meaning.require_edge(bindings, "BCSO:0114", "BCSOR:101", "BCSO:0842")
        v = meaning.assessment(bindings, sealed=False, same_version=True, changed=True,
                               results=dict(n=200, parent=0, child=200))
        self.assertFalse(v["promote"])
        self.assertEqual(v["disposition"], "hold")
        self.assertEqual(v["P012"], "unknown")

    def test_relabeling_cannot_resubmit_a_case(self):
        subset = load()[:160]
        relabeled = deepcopy(subset[0])
        for event in relabeled["case"]["events"]:
            event[0] = "alt" + event[0]
        relabeled["target"] = "alt" + relabeled["target"]
        with self.assertRaisesRegex(ValueError, "relabeled"):
            lab.split([*subset, relabeled])

    def test_reference_agrees_on_all_development_cases(self):
        cases = [r["case"] for r in load()]
        model = frozen()
        self.assertEqual(predict_many(cases), [predict(model, c) for c in cases])

    def test_native_comparison_rejects_a_bad_control(self):
        r, catalog = study("transfer-study.json.gz"), study("language-study.json.gz")["catalog"]
        obs = observed(r["replications"])
        self.assertEqual(transfer.compare(r["forecasts"], obs, catalog), r["decision"])
        next(iter(r["forecasts"]["incumbent"]["D01"].values()))[0] = "invalid"
        with self.assertRaises(ValueError):
            transfer.compare(r["forecasts"], obs, catalog)

    def test_repair_can_decline_and_preserves_exclusions(self):
        self.assertEqual(repair.learn([])["use"], "incumbent")
        self.assertEqual(repair.learn([({}, [0, 0, 0])])["use"], "incumbent")
        prior, parent = study("transfer-study.json.gz"), study("language-study.json.gz")
        model = repair.fit(parent, prior, transfer.case)
        self.assertEqual(len(model["excluded"]), 28)
        # Changing earlier labels from one family cannot affect its own excluded policy.
        for pair in prior["replications"]["D08"]:
            for event in pair["events"].values():
                event["response"] = "changed"
        key = parent["catalog"]["D08"]["kernel"]
        altered = repair.fit(parent, prior, transfer.case)
        self.assertNotEqual(model["training"], altered["training"])
        self.assertEqual(model["excluded"][key], altered["excluded"][key])
        self.assertNotEqual(model["tree"], altered["tree"])

    def test_missing_score_abstains(self):
        v = meaning.assessment(meaning.load(), sealed=True, same_version=True,
                               changed=True, results=dict(n=300, parent=0))
        self.assertFalse(v["promote"])
        self.assertEqual(v["P006"], "unknown")


@skipUnless(find_spec("numpy"), "Install the scientific environment for induction.")
class Learning(TestCase):
    def test_algebraic_equivalents_choose_the_same_order(self):
        import numpy as np
        values = np.random.default_rng(37).integers(2, size=(304, 70))
        indices = list(range(304))
        # correct + disagreed equals twice rescued plus a constant across available alternatives.
        self.assertEqual(policy.shortlist(values, indices, "rescued", 12),
                         policy.shortlist(values, indices, ["add", "correct", "disagreed"], 12))

    def test_audit_targets_cannot_change_the_frozen_proposal(self):
        rows = load()[:160]
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
            def study():
                args = dict(examples=json.dumps(dict(rows=rows)), probes=1)
                return execute("eic.invent", args)["result"]["data"]
            first = study()
            for item in lab.split(rows)[-1]:
                item["target"] = next(tag for tag, _, _ in item["case"]["events"] if tag != item["target"])
            second = study()
            for key in ("proposal", "model", "forecasts", "probes"):
                self.assertEqual(first[key], second[key])
            with closing(Journal("local")) as j:
                events = [e["kind"] for e in j.explain(first["run"])["events"]]
            self.assertLess(events.index("rule-frozen"), events.index("audit-forecasts"))
            self.assertLess(events.index("audit-forecasts"), events.index("audit-results"))
            request = dict(method=first["run"], case=json.dumps(rows[0]["case"]))
            child = execute("eic.try_method", request)["result"]["data"]
            withdrawn = execute("eic.revise", dict(method=first["run"]))["result"]["data"]["withdrawn"]
            self.assertIn(child["run"], withdrawn)
            with self.assertRaises(ValueError):
                execute("eic.try_method", request)
