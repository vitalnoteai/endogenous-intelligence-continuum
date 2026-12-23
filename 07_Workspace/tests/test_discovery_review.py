"""Formulas found earlier stay usable only inside the range they were tested on."""
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bridge.registry import execute


class FoundEarlier(TestCase):
    def setUp(self):
        try:
            import numpy
        except ImportError:
            self.skipTest("The scientific environment is required")
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patcher = patch.dict(os.environ,EIC_STATE_DIR=folder.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_every_formula_and_its_verdict_can_be_reopened(self):
        record = execute("eic.discover",{"project":"research"})["result"]["data"]
        self.assertEqual({s["id"]:s["status"] for s in record["studies"]}["A2"],"accepted")
        self.assertTrue(any(s["status"]!="accepted" for s in record["studies"]))
        self.assertEqual(record,execute("eic.memory",dict(project="research",run=record["run"]))["result"]["data"]["result"])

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
