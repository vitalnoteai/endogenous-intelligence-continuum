"""Independent checks of reported rates, penny sums, matched loads and limits."""

import csv
import gzip
import json
import unittest
from pathlib import Path

from settlement import charged_traversals
from telecom import flow_balance


HERE = Path(__file__).resolve().parent
HIST = HERE.parents[1] / "phase1"


class HistoricalChecks(unittest.TestCase):
    def test_d28_rounding_intervals(self):
        old = json.loads((HIST/"telecom/results/site_capacity.json").read_bytes())
        new = json.loads((HERE/"records/findings.json").read_bytes())["D28"]
        self.assertEqual(len(new["shared_cache_violations"]),2)
        for prior,current in zip(old["confirmed_overages"],new["shared_cache_violations"],strict=True):
            for key in ("design","event","seed","hour","site"):
                self.assertEqual(prior[key],current[key])
            self.assertLessEqual(prior["excess_lower_gbps"],current["excess_gbps"])
            self.assertLessEqual(current["excess_gbps"],prior["excess_upper_gbps"])

    def test_original_d28_costs(self):
        cases = json.loads(gzip.decompress((HERE/"records/D28_cases.json.gz").read_bytes()))
        with (HIST/"telecom/results/snapshots.csv").open(newline="") as f:
            for original,new in zip(csv.DictReader(f),cases,strict=True):
                self.assertAlmostEqual(float(original["economic_usd"]),new["modeled_economic_usd"],places=7)
                self.assertAlmostEqual(float(original["delivered_gbps"]),new["delivered_gbps"],places=8)

    def test_per_arm_d30_accounting(self):
        rows = json.loads(gzip.decompress((HERE/"records/D30_cases.json.gz").read_bytes()))
        self.assertEqual(len(rows),416)
        for r in rows:
            self.assertEqual(r["created"],r["finalized"]+r["queued"]+r["held"]+r["blocked_other"])
            self.assertEqual(r["created_principal_cents"],sum(r[k] for k in
                ["finalized_principal_cents","queue_principal_cents","nonqueued_nonfinalized_principal_cents"]))
            self.assertEqual(r["processing_fee_cents"],32*r["finalized"]+9*r["charged_link_traversals"])
            if r["design"]=="baseline_rtgs_lsm":
                self.assertEqual(r["charged_link_traversals"],2*r["finalized"])

    def test_inconsistent_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            charged_traversals(10,32*10+9*20+1)
        with self.assertRaises(ValueError):
            flow_balance(dict(arcs=[["_source","A",5,0,5],["A","_sink",5,0,4]],reported_units=4))


if __name__ == "__main__":
    unittest.main()
