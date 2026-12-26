import unittest
from datetime import date
from decimal import Decimal

from ledger.entries import Entry
from ledger.totals import totals


class Totals(unittest.TestCase):
    def test_adds_up(self):
        entries = [Entry(date(2026, 1, 1), "food", Decimal("1.50"), "EUR"), Entry(date(2026, 1, 2), "food", Decimal("2.00"), "EUR")]
        self.assertEqual(totals(entries), {"food": Decimal("3.50")})
