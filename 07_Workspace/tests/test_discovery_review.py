"""Ensure a withdrawn, altered, duplicate, or missing result cannot grant P10."""
import json
import os
import shutil
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from bridge.registry import execute


class ResearchEvidence(TestCase):
    def setUp(self):
        try:
            from verification.p10 import report
            from cryptography.exceptions import InvalidSignature
            import numpy
        except ImportError:
            self.skipTest("The research environment is required")
        self.report = report
        self.invalid = InvalidSignature
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        patcher = patch.dict(os.environ,EIC_STATE_DIR=str(self.folder))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_published_controls_and_reopened_history(self):
        report = self.report.compute()
        self.assertEqual(report["accepted_fields"],["A","C","E"])
        self.assertEqual(report["feasibility_stops"],["D"])
        self.assertEqual(len(report["trials"]),5)
        self.assertTrue(report["qualified"])
        record = execute("eic.discover",{"project":"research"})["result"]["data"]
        self.assertEqual([s["status"] for s in record["studies"]],[s["status"] for s in report["trials"]])
        self.assertEqual(record,execute("eic.memory",dict(project="research",run=record["run"]))["result"]["data"]["result"])

    def test_veto_even_at_better_precision(self):
        from verification.p10.report import read, HERE, evaluate
        results = read(HERE/"replication"/"B1-results.json")
        self.assertTrue(results["numerical_pass"])
        decision = read(HERE/"replication"/"B1-decision.json")["payload"]
        prior = dict(verdict="approve")
        proposal = read(HERE/"development"/"B"/"proposal.json")
        self.assertEqual(evaluate("B",prior,decision,results,proposal)["status"],"rejected")
        decision.update(verdict="approve",originality_confirmed=True)
        proposal["predicted_upper"] = 0.
        self.assertEqual(evaluate("B",prior,decision,results,proposal)["status"],"rejected")

    def test_only_approved_ranges_and_formulas_are_available(self):
        import numpy as np
        from bridge.continuum.discovery_skill import kernels
        f = kernels()
        self.assertEqual(set(f),{"A2","C1","E1"})
        probes = execute("eic.discover",{"probe":"1"})["result"]["data"]["studies"]
        for s in probes:
            if s["status"]=="accepted":
                self.assertLess(s["probe"]["absolute_error"],1e-6)
                self.assertEqual(f[s["id"]]([1,1])[1],s["probe"]["estimate"])
            else:
                self.assertNotIn("probe",s)
        for key,x in (("A2",0.),("C1",-9.),("E1",np.inf),("C1",np.nan)):
            with self.assertRaises(ValueError):
                f[key]([1,x])
        with self.assertRaises(ValueError):
            execute("eic.discover",{"probe":"20"})

    def test_disallow_changed_or_missing_review(self):
        from verification.p10.report import HERE, compute
        dest = self.folder/"test"
        shutil.copytree(HERE,dest,ignore=shutil.ignore_patterns("search.json.gz","__pycache__"))
        for file in ("prior/decisions.json","replication/A2-expanded.json","replication/C1-paired.csv.gz",
                     "development/E/proposal.json"):
            path = dest/file
            keep = path.read_bytes()
            path.write_bytes(keep+b" ")
            with self.assertRaises(ValueError):
                compute(dest)
            path.write_bytes(keep)
        path = dest/"replication/B1-decision.json"
        original = path.read_bytes()
        forged = json.loads(original)
        forged["payload"]["verdict"]="approve"
        path.write_text(json.dumps(forged))
        with self.assertRaises(self.invalid):
            compute(dest)
        path.write_bytes(original)
        path = dest/"nominations.json"
        entries = json.loads(path.read_bytes())
        for bad in (entries[1:],entries+[entries[0]],entries[:-1]):
            path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                compute(dest)
