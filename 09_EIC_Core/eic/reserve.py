"""The map's reserve rules, as arithmetic.

  pool      next = pool + refill - use - ongoing loss
  capacity  the smaller of what the pool supports and what can be delivered
  reserve   capacity minus demand: always calculated, and it can go below zero
  counts    only if the threat and time window are named, it can be reached in
            time, and it is allowed. Shared capacity counts once.

Unknown stays unknown: a missing input gives None, never zero and never a guess.
Whether a reserve counts is decided by UBSRL's own evidence logic, the one the
repository already uses in 07_Workspace/translator.
"""
from dataclasses import dataclass
from pathlib import Path
import sys

_WORKSPACE = str(Path(__file__).resolve().parents[2] / "07_Workspace")
if _WORKSPACE not in sys.path:
    sys.path.append(_WORKSPACE)

from translator.logic import FALSE, TRUE, UNKNOWN, evaluate  # noqa: E402

COUNTS = "threat_named & window_named & reachable & allowed"


def _known(*values):
    return all(v is not None for v in values)


def next_pool(pool, *, refill, use, loss):
    return pool + refill - use - loss if _known(pool, refill, use, loss) else None


def capacity(*, pool_supports, can_deliver):
    return min(pool_supports, can_deliver) if _known(pool_supports, can_deliver) else None


def reserve(*, capacity, demand):
    return capacity - demand if _known(capacity, demand) else None


@dataclass(frozen=True)
class Source:
    """One place spare capacity could come from. Sources with the same `shares` draw on one pool."""
    name: str
    amount: float | None
    reach_s: float | None
    allowed: bool | None
    shares: str


def counts(source, *, threat, window_s):
    reachable = source.reach_s <= window_s if _known(source.reach_s, window_s) else None
    return evaluate(COUNTS, dict(threat_named=bool(threat), window_named=window_s is not None,
                                 reachable=reachable, allowed=source.allowed))


def countable(sources, *, threat, window_s):
    """Total amount that counts, each shared pool once. None if any part is unknown."""
    pools = {}
    for source in sources:
        state = counts(source, threat=threat, window_s=window_s)
        if state == FALSE:
            continue
        if state != TRUE or source.amount is None:
            return None
        pools[source.shares] = max(pools.get(source.shares, 0.0), source.amount)
    return sum(pools.values())


__all__ = ["TRUE", "FALSE", "UNKNOWN", "Source", "next_pool", "capacity", "reserve", "counts", "countable"]
