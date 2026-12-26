"""Sums over entries."""
from collections import defaultdict
from decimal import Decimal


def totals(entries):
    """{account: total}"""
    out = defaultdict(Decimal)
    for e in entries:
        out[e.account] += e.amount
    return dict(out)
