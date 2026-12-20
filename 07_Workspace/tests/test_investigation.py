from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
import tempfile

from bridge.continuum.investigation import design, investigate, references, run, Inquiry


class TestInformation(TestCase):
    # The first sensor resolves as much uncertainty as the second but cannot change the decision.
    costs = [[0, 16], [0, 16], [8, 0], [8, 0]]
    readings = [[1, 0, 1, 0], [0, 0, 1, 1]]

    def experiment(self, truth, price=0, budget=1):
        events = []
        def observe(q):
            self.assertEqual(events[-1]["test"], q)
            self.assertEqual(events[-1]["predictions"], self.readings[q])
            self.assertEqual(q, 1)
            return truth
        return investigate(self.costs, self.readings, observe, events.append, budget, price)

    def test_cost_denial_and_budget(self):
        self.assertEqual(self.experiment(1, 3.99)["plan"], 1)
        self.assertEqual(self.experiment(1, 4)["calls"], 0)
        self.assertEqual(self.experiment(1, 4.01)["calls"], 0)
        self.assertEqual(self.experiment(1, 0, 0)["reason"], "budget")
        refused = self.experiment(None, price=1, budget=2)
        self.assertEqual((refused["calls"], refused["plan"]), (1, 0))
        self.assertEqual(refused["history"][0]["remaining"], list(range(4)))

    def test_two_measurements_jointly_help(self):
        matrix = [[0,1], [1,0], [1,0], [0,1]]
        one = design(matrix, self.readings, 1)
        self.assertIn("stop", one["policy"])
        two = design(matrix, self.readings, 2)
        self.assertEqual(two["policy"]["total"], 0)
        self.assertEqual(references(matrix, self.readings, 2)["perfect"], 0)
        broken = deepcopy(two)
        broken["policy"]["total"] = 10
        with self.assertRaises(ValueError):
            investigate(matrix, self.readings, print, print, 2, frozen=broken)
        with self.assertRaises(ValueError):
            self.experiment(True)
        with self.assertRaises(ValueError):
            self.experiment(0, -1)

    def test_workbench(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict("os.environ", EIC_STATE_DIR=folder):
            r = run(Inquiry(project="question", outcome=0))
            self.assertLessEqual(r.data["evidence"]["calls"], 3)
            self.assertEqual(len(r.data["selected"]), 5)
            self.assertTrue(r.data["run"])
