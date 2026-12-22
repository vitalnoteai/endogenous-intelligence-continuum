"""Every line of the runtime matrix points at code and tests that exist, and nothing is called verified without a test."""
import csv
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "assurance"))


class Traceable(unittest.TestCase):
    def test_every_line_points_at_something_that_exists(self):
        from build_runtime_matrix import rows
        for r in rows():
            with self.subTest(r["id"]):
                self.assertEqual(bool(r["code"]), r["state"] != "missing")
                if r["code"]:
                    path, name = r["code"].split(":")
                    text = (ROOT / path).read_text(encoding="utf-8")
                    for part in name.split("."):
                        self.assertRegex(text, rf"(?m)^\s*(def|class) {re.escape(part)}\b|^{re.escape(part)}\b.*=|^[A-Z, ]*\b{re.escape(part)}\b.* = ")
                if r["state"] == "verified":
                    self.assertTrue(r["test"])
                if r["test"]:
                    path, name = r["test"].split("::")
                    self.assertRegex((ROOT / path).read_text(encoding="utf-8"), rf"def {name}\(")

    def test_the_saved_matrix_is_the_one_the_source_gives(self):
        from build_runtime_matrix import rows
        with (ROOT / "assurance" / "RUNTIME_MATRIX.csv").open(encoding="utf-8") as f:
            self.assertEqual(list(csv.DictReader(f)), [{k: str(v) for k, v in r.items()} for r in rows()])


if __name__ == "__main__":
    unittest.main()
