import hashlib
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent


def read(domain):
    return json.loads((HERE/"records"/f"{domain}.json").read_bytes())


class NativeControls(unittest.TestCase):
    def test_receipts_certify_original_inputs_and_outputs(self):
        registry = json.loads((HERE.parents[2]/"phase1/source/source_map.json").read_bytes())
        mapping = {r["domain_id"]:r for r in registry["rows"]}
        for domain in ["D13","D14","D15","D16","D17","D18"]:
            r = read(domain)
            replay = json.loads((HERE/"replay"/f"{domain}.json").read_bytes())
            self.assertEqual(replay["comparison"],"exact")
            self.assertEqual(r["source_kernel_sha256"],mapping[domain]["registered_kernel_sha256"])
            self.assertEqual(r["source_archive_sha256"],mapping[domain]["registered_archive_sha256"])
            self.assertEqual(r["protocol_sha256"],hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest())
            self.assertEqual(replay["scalar_record_sha256"],hashlib.sha256((HERE/"records"/f"{domain}.json").read_bytes()).hexdigest())

    def test_storage_throughput_and_grid_balance(self):
        for arm in ("reference","contrast"):
            battery = read("D15")[arm]
            self.assertAlmostEqual(battery["delivered_kwh"]+battery["unserved_kwh"],battery["demand_kwh"],places=6)
            grid = read("D13")[arm]
            self.assertTrue(grid["feasible"])
            self.assertAlmostEqual(grid["served_GW"]+grid["unserved_GW"],grid["demand_GW"],places=5)
            factory = read("D17")[arm]
            self.assertEqual(factory["jobs_arrived"],factory["good_shipped"]+factory["unshipped_wip"]+factory["final_process_defect_scrapped"])

    def test_null_controls_and_reserve_difference(self):
        self.assertEqual(read("D14")["reference"],read("D14")["contrast"])
        trace = json.loads((HERE/"replay/D14.json").read_bytes())["reference_and_contrast"]
        self.assertEqual(trace[0]["trace_sha256"], trace[1]["trace_sha256"])
        self.assertEqual(trace[0]["trace_length"],24)
        fab=read("D16")
        self.assertEqual(fab["reference"]["good_wpd"],fab["contrast"]["good_wpd"])
        self.assertLess(fab["contrast"]["energy_mwh_day"],fab["reference"]["energy_mwh_day"])
        self.assertAlmostEqual(read("D18")["delta"]["water_remaining_kg"],-35)


if __name__=="__main__":
    unittest.main()
