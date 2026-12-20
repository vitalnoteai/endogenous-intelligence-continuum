"""The learning statistic is editable. Evaluation, problem data and search limits are fixed."""
from contextlib import closing
from copy import deepcopy
import gzip
import json
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bridge.continuum.pilots import successors as s, reassessment
from bridge.continuum.journal import Journal
from bridge.registry import execute
from verification.pilot_study import TRIAL, replay


class LearningPrograms(TestCase):
    def test_order_reversal_and_indifference(self):
        fit = dict(trials=[dict(costs=[v], rule=[i]) for i, v in enumerate([1, 2, 2, 5, None])])
        stats = s.statistics(fit)
        failed = ["min", "rank", "ties"]
        c = reassessment.counterexample(fit, stats, failed)
        self.assertEqual((c["cheaper"]["cost"], c["dearer"]["cost"]), (2, 5))
        self.assertIsNone(reassessment.counterexample(fit, stats, "rank"))
        self.assertIsNone(reassessment.counterexample(fit, stats, "miss"))
        reviewed = reassessment.screen(dict(attempts=[dict(expression=failed, loss=0),
                                                       dict(expression="rank", loss=2)]), fit)
        self.assertEqual(reviewed["selected"], "rank")
        self.assertEqual(reviewed["excluded"], 1)

    def test_protected_objects_and_depth(self):
        for expr in ["budget", "oracle", "score", "domain", ["write", "rank", "miss"],
                     ["min", 0, "rank"], {"source": "cost"}, ["mean", "rank"]]:
            with self.assertRaises(ValueError):
                s.evaluate(expr, dict.fromkeys(s.ATOMS, 3))
        expr = "rank"
        for _ in range(4):
            expr = ["max", expr, "miss"]
        with self.assertRaises(ValueError):
            s.evaluate(expr, dict.fromkeys(s.ATOMS, 3))

    def test_registered_parent_and_tie(self):
        t = json.loads(gzip.decompress(TRIAL.read_bytes()))["evidence"]["result"]["training"]
        self.assertEqual(s.acquire(t, s.statistics(t), "rank"), t["conditional"])
        tune = deepcopy(t)
        for attempt in tune["trials"]:
            attempt["costs"] = [1]*24
        self.assertEqual(s.propose("miss", t, tune)["child"], "miss")
        with self.assertRaisesRegex(ValueError, "Original learner"):
            s.propose("miss", tune, t)

    def test_three_resets_and_cascade(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
            src = replay(json.loads(gzip.decompress(TRIAL.read_bytes()))["evidence"], current=True)
            with closing(Journal("local")) as j:
                j.begin("pilots")
                with j.commit(src):
                    pass
            with closing(Journal("local")) as j:
                r = s.experiment(j, src, "development-test")
                self.assertTrue(r["complete"], r.get("error"))
                kinds = [e["kind"] for e in j.explain(r["run"])["events"]]
                self.assertEqual(kinds[1:13], ["edit-frozen", "acquisitions", "service-submissions",
                                                 "research-comparison"]*3)
            parent = "rank"
            seen = set()
            for row in r["rounds"]:
                self.assertEqual(row["proposal"]["parent"], parent)
                parent = row["proposal"]["child"]
                self.assertLessEqual(row["proposal"]["selected"], row["proposal"]["previous"])
                seen.update(row["curricula"])
                self.assertEqual(len(row["records"]), 72)
                for record in row["records"]:
                    self.assertTrue(all(a["visits"] <= 48 for a in record["submissions"]))
                    if row["policies"][1] == row["policies"][2]:
                        self.assertEqual(record["submissions"][1], record["submissions"][2])
            self.assertEqual(len(seen), 9)
            result = execute("eic.revise", dict(method=src["run"]))["result"]["data"]
            self.assertIn(r["run"], result["withdrawn"])
