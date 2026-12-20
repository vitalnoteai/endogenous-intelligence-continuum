"""Exercise the workspace skills against the repository's actual research files."""
import json
import math
from pathlib import Path
import unittest
from unittest.mock import patch

from bridge import research


def call(name, **values):
    skill = next(s for s in research.SKILLS if s.name == "eic." + name)
    result = skill.run(skill.inputs(**values))
    json.dumps(result.model_dump(), allow_nan=False)
    return result.data


class ResearchTests(unittest.TestCase):
    def test_search_includes_tradeoffs(self):
        self.assertEqual(len(call("atlas")["rows"]), 30)
        row, = call("atlas", query="d15 EFFICIENCY")["rows"]
        self.assertEqual(row["id"], "D15")
        self.assertIn("88.43%", row["comparison"])
        self.assertEqual(call("atlas", query="nonexistent-input")["rows"], [])

    def test_development_scope_and_resolution(self):
        rows = call("mechanisms")["rows"]
        self.assertEqual(len(rows), 15)
        for row in rows:
            self.assertEqual(row["stage"], "development")
            self.assertTrue(row["limit"])
            resolved = call("mechanisms", mechanism=row["mechanism"], domain=row["domains"][:3])
            self.assertEqual(resolved["rows"][-1], row)
        order = call("mechanisms", mechanism="projection", domain="D03")["rows"]
        self.assertEqual([r["mechanism"] for r in order], ["dispatch", "capacity", "projection"])
        for options in [dict(domain="D05"), dict(domain="D03", stage="final"), dict(domain="D03", admitted=True)]:
            with self.assertRaises(ValueError):
                call("mechanisms", mechanism="dispatch", **options)
        with self.assertRaises(ValueError):
            call("mechanisms", mechanism="../other.py", domain="D03")

    def test_tampered_source_rejected_before_import(self):
        read = Path.read_bytes

        def changed(path):
            return b"raise AssertionError('unexpected import')" if path.name == "registry.py" else read(path)

        with patch.object(Path, "read_bytes", changed), self.assertRaisesRegex(ValueError, "checksum mismatch"):
            call("racks", work=2, peak=1)

    def test_slot_conservation_and_rotation(self):
        a, b = [call("racks", work=29.75, peak=4.5, step=i) for i in (0, 2)]
        work = [row["assigned"] for row in a["rows"]]
        self.assertEqual(len(work), 8)
        self.assertAlmostEqual(math.fsum(work), 29.75)
        self.assertLessEqual(max(work), 4.5)
        self.assertEqual(a["assigned_slots"], 30)
        self.assertEqual([r["assigned"] for r in b["rows"]], work[-2:] + work[:-2])
        for bad in (33, -1, math.inf, math.nan):
            with self.assertRaises(ValueError):
                call("racks", work=bad, peak=4)

    def test_dispatch_limits_loss_and_shortfall(self):
        grid = call("dispatch", domain="D03", critical=16, routine=7, stock=14, source=0.85)
        self.assertEqual((grid["release"], grid["closing_stock"], grid["shortfall"]), (6, 8, 0))
        self.assertAlmostEqual(grid["closing_wear"], 1.08)
        water = call("dispatch", domain="D04", critical=21, routine=24, stock=99)
        self.assertEqual(water["charge"], 22)
        self.assertAlmostEqual(water["closing_stock"], 99 + 0.85 * 22)
        service = call("dispatch", domain="D02", critical=12, routine=1, stock=2, source=0)
        self.assertEqual((service["release"], service["shortfall"]), (2, 11))
        with self.assertRaises(ValueError):
            call("dispatch", domain="D03", critical=0, routine=1, stock=29)
