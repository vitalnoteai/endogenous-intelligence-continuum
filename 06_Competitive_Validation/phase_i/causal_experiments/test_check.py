"""Small fault injections for the public arithmetic verifier."""

import json
import unittest

import check


class IntegrityTests(unittest.TestCase):
    def test_recorded_panels(self):
        self.assertEqual(check.evaluate(), json.loads((check.HERE/"findings.json").read_bytes()))

    def test_changed_delta(self):
        base = [dict(observed=dict(index=0, served=20), delta_from_reference={"served": 0})]
        corrupt = [dict(observed=dict(index=0, served=21), delta_from_reference={"served": -1})]
        with self.assertRaisesRegex(ValueError, "contrast"):
            check.validate_trace(base, corrupt)

    def test_changed_index(self):
        base = [dict(observed=dict(index=0, served=20), delta_from_reference={"served": 0})]
        corrupt = [dict(observed=dict(index=1, served=20), delta_from_reference={"served": 0})]
        with self.assertRaisesRegex(ValueError, "indices"):
            check.validate_trace(base, corrupt)

    def test_inconsistent_aircraft_ledger(self):
        metric = dict(scheduled_flights=10, completed_flights=8, missed_flights=1)
        with self.assertRaisesRegex(ValueError, "Values differ"):
            check.reconcile("D19", metric, [])

    def test_reject_nonfinite(self):
        with self.assertRaisesRegex(ValueError, "Values differ"):
            check.close(float("nan"), 0)


if __name__ == "__main__":
    unittest.main()
