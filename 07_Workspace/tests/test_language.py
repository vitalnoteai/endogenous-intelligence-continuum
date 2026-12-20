"""Check operational abstraction, time isolation, promotion, withdrawal and failures."""
from contextlib import closing
from copy import deepcopy
from importlib.util import find_spec
import json
import os
import random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bridge.continuum import control
from bridge.continuum.journal import Journal
from bridge.continuum.language import application, assessment, experiment, induction as I, runtime as R
from bridge.registry import execute


class StudyIdentity(unittest.TestCase):
    def test_changed_split_scope_and_truncated_events_are_rejected(self):
        import gzip
        from verification.language_study import SAVED, check
        study = json.loads(gzip.decompress(SAVED.read_bytes()))
        body = study["result"]
        split = dict(body["split"], D02=(body["split"]["D03"] + 1) % 4)
        for change in (dict(split=split), dict(split={}), dict(scope="unknown")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(dict(study, result=dict(body, **change)))
        with self.assertRaises(ValueError):
            check(dict(study, events=study["events"][:-1]))


def simulate(n):
    rng = random.Random(140)
    streams = {}
    for k in range(36):
        parent = rng.choice(I.LABELS)
        alternate = rng.choice([label for label in I.LABELS if label != parent])
        seq = []
        for _ in range(n):
            dose = rng.choice((.5, 1., 1.5))
            value = alternate if k % 3 == 0 and dose == 1.5 else parent
            if rng.random() < .08:
                value = rng.choice(I.LABELS)
            seq.append(dict(events={"event": dict(response=value, dose=dose, size=rng.random())}))
        streams["case" + str(k)] = seq
    return streams


def call(skill, **kwargs):
    return execute("eic." + skill, kwargs)["result"]["data"]


class LanguageTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, EIC_STATE_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    @unittest.skipUnless(find_spec("numpy"), "Native scientific dependencies unavailable")
    def test_learns_a_new_callable_and_reuses_it_on_changed_arguments(self):
        history = simulate(30)
        seen = []
        worker = I.search

        def observe(rows, records):
            seen.append(deepcopy(rows))
            return worker(rows, records)

        with patch.object(I, "search", observe):
            first = I.grow({k: v[:18] for k, v in history.items()}, [])
            second = I.grow(history, first["records"], first["selected"])
        self.assertEqual([len(r[0]) for r in seen], [12, 24])
        self.assertNotIn("case", json.dumps(seen))
        self.assertNotIn("gains", json.dumps(seen))
        self.assertTrue(first["additions"])
        self.assertGreater(second["tried"]["reuse"], 0)
        self.assertEqual(second["origin"], "reuse")
        self.assertTrue(second["additions"])
        library = R.definitions(second["records"])
        selected = second["selected"]
        best = second["candidates"][0]
        self.assertIn(best["tree"][0], first["additions"])
        self.assertTrue(any(isinstance(arg, list) for arg in best["tree"][1:]))
        self.assertEqual(R.expand(selected, library), R.expand(best["tree"], library))
        self.assertLess(I.loss(best["check"]), I.loss(second["reference"]))
        seq = [[0, 1., .5], [1, .5, 0], [1, 1.5, .8]] * 160
        self.assertEqual(R.predict(R.compile_steps(selected, library), seq, 1.),
                         R.predict(R.compile_steps(R.expand(selected, library), {}), seq, 1.))

    def test_registers_are_local_to_call_sites_and_accept_new_sequences(self):
        tree = ["scan", ["add", "prior", "hit"]]
        entry, _ = R.generalize(tree)
        name = entry["name"]
        double, _ = R.generalize(["sub", [name, "hit"], [name, "size"]])
        model = dict(library=[entry, double], selected=[name, "hit"])
        actual = application.apply_case(model, {"call": double["name"], "inputs": [[2, 7, 1], [1, 4, 5]]})
        self.assertEqual(actual["output"], [1, 4, 0])
        with self.assertRaisesRegex(ValueError, "forward"):
            R.definitions([double, entry])
        forged = deepcopy(entry)
        forged["body"][1][0] = "sub"
        with self.assertRaisesRegex(ValueError, "binding"):
            R.definitions([forged])
        for expression in (["add", "hit"], ["import", "size"], "prior", [name, "unit", "hit"]):
            with self.assertRaises(ValueError):
                R.compile_steps(expression, R.definitions(model["library"]))
        for values in ([[1], [2, 3]], [["x"], [1]], [[], []]):
            with self.assertRaises(ValueError):
                application.apply_case(model, {"call": double["name"], "inputs": values})

    def test_qualification_requires_all_blocks_both_primary_controls_and_macro(self):
        def score(n):
            return dict(correct=n, n=100, macro=n / 100, grouped=n / 100, skipped=0)

        block = dict(scores=dict(evolved=score(85), previous_eic=score(80), repeat_last=score(82)), profiles={})
        blocks = [deepcopy(block) for _ in range(3)]
        self.assertTrue(assessment.verdict(blocks)["sustained"])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            assessment.verdict(blocks[:2])
        for key in assessment.PRIMARY:
            for measure in ("correct", "macro"):
                attempted = deepcopy(blocks)
                attempted[1]["scores"][key][measure] = block["scores"]["evolved"][measure]
                result = assessment.verdict(attempted)
                self.assertEqual(result["passed"], [True, False, True])
                self.assertFalse(result["sustained"])
        for row in blocks:
            row["scores"]["incumbent"] = score(85)
        self.assertFalse(assessment.verdict(blocks)["replaces"])

    def test_failure_or_stop_cannot_issue_a_binding(self):
        from test_native import FixturePanel
        panel = FixturePanel()
        split = {entry["kernel"]: i % 4 for i, entry in enumerate(panel.entries.values())}
        with closing(Journal("local")) as j:
            j.begin("test")
            study = dict(split=split)
            with j.commit(study):
                pass
        for error, state in [(ValueError("incomplete"), "incomplete"), (control.Stopped("stop"), "stopped")]:
            with closing(Journal("local")) as j, patch.object(panel, "run", side_effect=error):
                data = experiment.evaluate(j, panel, study, 1)
                self.assertFalse(data["complete"])
                self.assertEqual(data["state"], state)
                self.assertEqual(data["executions"], 0)
                self.assertIsNone(j.active(data["scope"]))
                self.assertNotIn("decision", data)

    def test_qualified_operator_use_and_withdrawal(self):
        entry, call_tree = R.generalize(["scan", ["add", "prior", "hit"]])
        model = dict(type="evolution", state="trial", scope="synthetic", selected=call_tree, library=[entry])
        with closing(Journal("local")) as j:
            j.begin("evolution")
            with j.commit(model) as q:
                q("INSERT INTO bindings VALUES(?,?)", (model["scope"], j.run))
        case = json.dumps(dict(query=3, events=[["alpha", 1, 0], ["alpha", 1, 1], ["beta", 2, 0]]))
        applied = call("operator", method=model["run"], case=case)
        self.assertEqual(applied["output"], "alpha")
        self.assertTrue(call("memory", run=model["run"])["active"])
        with self.assertRaises(ValueError):
            call("operator", project="other", method=model["run"], case=case)
        revision = call("revise", method=model["run"])
        self.assertIn(applied["run"], revision["withdrawn"])
        with self.assertRaises(ValueError):
            call("operator", method=model["run"], case=case)
