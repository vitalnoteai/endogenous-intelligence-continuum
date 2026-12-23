"""The requirements baseline holds together: nothing asked for is missing, and nothing is built that nobody asked for."""
import sys
import unittest
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "evaluation"))
import baseline  # noqa: E402


class Links(unittest.TestCase):
    def test_every_line_leads_somewhere_in_both_directions(self):
        self.assertEqual(baseline.faults(), [])

    def test_the_document_is_what_the_program_writes(self):
        self.assertEqual((HOME / "ENGINEERING.md").read_text(encoding="utf-8"), baseline.document())

    def test_no_claim_of_superintelligence_is_made_anywhere_people_read(self):
        for path in [HOME / "README.md", HOME.parent / "README.md", HOME / "live" / "index.html", HOME / "live" / "ask.js"]:
            said = path.read_text(encoding="utf-8").lower()
            for claim in ("eic is superintelligent", "eic is a superintelligence", "is the first superintelligence", "has achieved superintelligence"):
                self.assertNotIn(claim, said, path)


if __name__ == "__main__":
    unittest.main()
