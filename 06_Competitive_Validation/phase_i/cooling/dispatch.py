"""Diagnostic only. Eight interchangeable powered racks with a causal ceiling."""
from math import ceil, floor, fsum


def slots(q):
    return sum(ceil(max(0.0, x - 1e-10)) for x in q)


def slot_bound(work, peak):
    whole = floor(peak)
    for n in range(65):
        full = min(n, 8 * whole)
        partial = min(8, max(0, n - 8 * whole))
        if work <= full + partial * (peak - whole) + 8e-10:
            return n
    return None


def project(equal, peak, step):
    """Rotate the fractional allocation, without looking at later temperatures."""
    work = fsum(equal)
    k = floor(work / 8)
    remainder = work - 8 * k
    u = min(1.0, peak - k)
    if remainder <= 1e-10 or u <= 1e-10:
        return list(equal), "integer_or_ambiguous"
    count = ceil(remainder / u - 1e-10)
    if not 1 <= count <= 8:
        return list(equal), "ambiguous_count"
    trial = [k + (remainder / count if (i - step) % 8 < count else 0.) for i in range(8)]
    if max(trial) > peak + 1e-10 or abs(fsum(trial) - work) > 1e-9:
        return list(equal), "roundoff"
    if slots(trial) != slot_bound(work, peak):
        return list(equal), "ambiguous_bound"
    return trial, "changed" if count < 8 else "already_minimal"
