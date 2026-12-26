import unittest
from datetime import date
from decimal import Decimal

from ledger.entries import Entry, read


class Read(unittest.TestCase):
    def test_one_entry(self):
        self.assertEqual(read("2026-01-05 food 10.00 EUR"), [Entry(date(2026, 1, 5), "food", Decimal("10.00"), "EUR")])

    def test_leaves_out_notes_and_empty_lines(self):
        self.assertEqual(read("# a note\n\n"), [])

    def test_says_which_line_is_wrong(self):
        with self.assertRaisesRegex(ValueError, "line 2"):
            read("2026-01-05 food 10.00 EUR\nnonsense")

    def test_keeps_the_currency(self):
        self.assertEqual(read("2026-01-05 food 10.00 USD")[0].currency, "USD")
