cd /app && cat > ledger/totals.py <<'E'
"""Sums over entries."""
from collections import defaultdict
from decimal import Decimal


def totals(entries):
    """{(account, currency): total}"""
    out = defaultdict(Decimal)
    for e in entries:
        out[e.account, e.currency] += e.amount
    return dict(out)
E
python3 - <<'E'
import pathlib
p = pathlib.Path("ledger/__main__.py"); s = p.read_text()
s = s.replace("import argparse", "import argparse\nfrom datetime import date", 1).replace('report.add_argument("file")', 'report.add_argument("file")\n    report.add_argument("--since", type=date.fromisoformat)')
s = s.replace('for account, total in sorted(totals(entries).items()):\n            print(account, f"{total:.2f}")', 'entries = [e for e in entries if args.since is None or e.day >= args.since]\n        for (account, currency), total in sorted(totals(entries).items()):\n            print(account, currency, f"{total:.2f}")')
p.write_text(s)
E
cat > tests/test_totals.py <<'E'
import unittest
from datetime import date
from decimal import Decimal

from ledger.entries import Entry
from ledger.totals import totals


class Totals(unittest.TestCase):
    def test_adds_up(self):
        self.assertEqual(totals([Entry(date(2026, 1, 1), "food", Decimal("1.50"), "EUR"), Entry(date(2026, 1, 2), "food", Decimal("2.00"), "EUR")]), {("food", "EUR"): Decimal("3.50")})

    def test_keeps_currencies_apart(self):
        self.assertEqual(totals([Entry(date(2026, 1, 1), "food", Decimal("1.50"), "EUR"), Entry(date(2026, 1, 2), "food", Decimal("2.00"), "USD")]), {("food", "EUR"): Decimal("1.50"), ("food", "USD"): Decimal("2.00")})

    def test_since(self):
        import subprocess, sys, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("2026-01-01 a 1 EUR\n2026-01-02 a 2 EUR\n")
        out = subprocess.run([sys.executable, "-m", "ledger", "report", f.name, "--since", "2026-01-02"], capture_output=True, text=True).stdout
        self.assertEqual(out, "a EUR 2.00\n")
E
