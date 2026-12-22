"""The evaluator is apart from the search, refuses what is wrong, and cannot be read or written by EIC."""
import copy
import json
from pathlib import Path
import re
import tempfile
import unittest

from eic.foundation import EIC
from eic.foundation.evaluate import Ledger, evaluate
from test_foundation import forks

FOUNDATION = Path(__file__).parents[1] / "eic" / "foundation"


class Apart(unittest.TestCase):
    def test_a_good_answer_holds_and_a_tampered_one_or_an_overclaimed_one_does_not(self):
        eic = EIC()
        eic.ask("tools", forks())
        r = eic.pursue("tools", learn=False)
        design = eic.record.open("tools").value("design")["system"]
        with tempfile.TemporaryDirectory() as folder:
            ledger, revision = Path(folder) / "l.jsonl", eic.record.open("tools").rev
            self.assertEqual(evaluate(forks(), r, design, ledger)["judged"], "holds")
            self.assertEqual(evaluate(forks(), r, forks(), ledger)["judged"], "does not hold")
            worse = copy.deepcopy(design)
            worse["purposes"] = []
            worse["moves"] = worse["moves"][:-1]
            self.assertEqual(evaluate(forks(), r, worse, ledger)["judged"], "does not hold")
            self.assertEqual(eic.record.open("tools").rev, revision)              # EIC's record did not change
            self.assertTrue(Ledger(ledger).whole())
            lines = ledger.read_text().splitlines()
            first = json.loads(lines[1]) | dict(judged="holds")
            ledger.write_text("\n".join([lines[0], json.dumps(first), *lines[2:]]) + "\n")
            self.assertFalse(Ledger(ledger).whole())

    def test_nothing_in_eic_but_the_owners_runner_knows_the_evaluator(self):
        for path in FOUNDATION.glob("*.py"):
            if path.name not in ("run.py", "evaluate.py"):
                self.assertIsNone(re.search(r"from \.evaluate|import evaluate|\bLedger\b|\.ledger", path.read_text(encoding="utf-8")), path.name)

    def test_it_shares_no_code_with_the_engine_of_the_search(self):
        for name in ("recheck.py", "evaluate.py"):
            self.assertIsNone(re.search(r"import.*(Engine|Growth|search)|from \.(explore|growth|search)", (FOUNDATION / name).read_text()))


if __name__ == "__main__":
    unittest.main()
