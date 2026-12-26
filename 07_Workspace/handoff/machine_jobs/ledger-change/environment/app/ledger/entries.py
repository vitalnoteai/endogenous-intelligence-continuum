"""Entries of a ledger file."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Entry:
    day: date
    account: str
    amount: Decimal
    currency: str


def read(text):
    """All entries of a file's text. Empty lines and lines that begin with # are left out."""
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            day, account, amount, currency = line.split()
            out.append(Entry(date.fromisoformat(day), account, Decimal(amount), currency))
        except (ValueError, ArithmeticError) as e:
            raise ValueError(f"line {number}: {line!r} is no entry") from e
    return out
