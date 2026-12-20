"""Evidence-level faults, interruption, identity, budget and thermometer tests for P1."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from unittest import TestCase

from verification.p1 import verify

gate = verify.trial


class Integrity(TestCase):
    def test_interrupted_run_cannot_be_overwritten_or_claimed_complete(self):
        with TemporaryDirectory() as directory:
            log = gate.Log(directory, "exam", gate.pin())
            log.write("start", phase="initial", arm="default", action="apply")
            with self.assertRaises(FileExistsError):
                gate.Log(directory, "exam", gate.pin())
            with self.assertRaises(ValueError):
                verify.verify(dict(evidence={}, events=log.events), "exam", verify.RESULTS/"retired.json")

    def test_replay_rejects_meter_tampering_even_before_output(self):
        receipt, _ = verify.read(verify.RESULTS, "public1")
        for k, value in [("system_us", 11_000_000), ("peak_rss_kib", 150000),
                         ("container_peak_bytes", 200_000_000), ("wall_us", 21_000_000),
                         ("uid", 0), ("status", "timeout"), ("input_bytes", 0)]:
            changed = deepcopy(receipt)
            changed["events"][2]["meter"][k] = value
            with self.assertRaises(ValueError):
                verify.verify(changed, "public1")

    def test_renaming_and_reordering_cannot_move_families(self):
        training, rows = gate.public_inputs()
        gate.validate(rows, training)
        group = [r for r in rows if r["domain"] == "D17" and r["group"] == 0]
        for r in group:
            target = next(x for x in rows if x["domain"] == "D17" and x["variant"] == r["variant"]
                          and x["group"] == 1)
            target["task"] = deepcopy(r["task"])
            target["task"]["jobs"].reverse()
            for j in target["task"]["jobs"]:
                j["id"] = "copy_"+j["id"]
                j["batch"] += 40
        with self.assertRaisesRegex(ValueError, "duplicate"):
            gate.validate(rows, training)

    def test_measurement_must_match_registered_sensor(self):
        _, rows = gate.public_inputs()
        r = next(r for r in rows if r["variant"] == "missing")
        for m in [dict(field="solution", value=0), dict(field="separation", value=True), None]:
            with self.assertRaises(ValueError):
                gate.authorize(dict(r, measurement=m))

    def test_first_failure_cannot_be_counted_as_a_win(self):
        receipt, _ = verify.read(verify.RESULTS, "exam")
        s = receipt["evidence"]["independent"]
        self.assertFalse(s["full_service"])
        self.assertEqual(s["totals"]["default"]["unresolved"], 6)
        effects = gate.contrasts(receipt["evidence"]["result"]["records"], False)
        self.assertFalse(any(d[k]["meets_margin"] for d in effects.values() for k in gate.ARMS[:2]))
