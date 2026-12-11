"""Negative controls for the Phase 1 instruments; fixtures are not observations."""
import unittest

from checkpoint import HERE, audit_settlement_rows, read_json
from manufacturing.bench import evaluate_order
from telecom.compare import compare


class EvidenceChecks(unittest.TestCase):
    def test_reject_changed_payment_cost_or_faulty_ledger(self):
        path = HERE / "settlement/results/seed_240031.json"
        panel = [r for r in read_json(path) if r["scenario"] == "normal"]
        audit_settlement_rows(panel)
        for key, value, message in (("estimated_total_cost_usd", 0, "money units"),
                                    ("duplicate_finality", True, "ledger integrity"),
                                    ("workload_sha256", "different", "unmatched input")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, message):
                audit_settlement_rows([dict(panel[0], **{key: value}), *panel[1:]])

    def test_reject_infeasible_flow_even_with_correct_objective(self):
        problem = {"arcs": [("_source", "a", 4, 0, 4), ("a", "b", 4, 2, 4), ("b", "_sink", 4, 0, 4)],
                   "reported_units": 4, "reported_cost_units": 8}
        self.assertTrue(compare(problem)["agreement"])
        problem["arcs"][-1] = ("b", "_sink", 4, 0, 3)
        self.assertFalse(compare(problem)["agreement"])

    def test_reject_cyclic_schedule_with_complete_machine_assignment(self):
        problem = {"machines": 1, "operations": [{"operation": i, "duration": 2, "machine": 0} for i in range(2)],
                   "precedences": [{"before": 0, "after": 1}]}
        self.assertEqual(evaluate_order(problem, [[0, 1]]), 4)
        with self.assertRaisesRegex(ValueError, "Cyclic"):
            evaluate_order(problem, [[1, 0]])
