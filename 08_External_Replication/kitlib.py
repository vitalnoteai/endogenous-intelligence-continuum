"""Shared helpers for the external replication kit. Python standard library only.

These are scoring and statistics helpers. They contain no code that computes the
archived EIC results, so a Tier 2 replicator cannot reuse them as analysis code.
"""
import hashlib
import json
import math
import re
from pathlib import Path

KIT = Path(__file__).resolve().parent
ROOT = KIT.parent
Z95 = 1.959963984540054


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_inputs(manifest=KIT / "inputs.sha256"):
    """Return a list of (path, expected, observed) for every input that does not match."""
    bad = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel = line.split(None, 1)
        rel = rel.strip().lstrip("*")
        path = ROOT / rel
        observed = sha256_file(path) if path.is_file() else "MISSING"
        if observed != expected:
            bad.append((rel, expected, observed))
    return bad


def wilson(k, n, z=Z95):
    """Two-sided Wilson score interval for k events in n trials, as proportions."""
    if n == 0:
        raise ValueError("Wilson interval needs n > 0")
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, centre - half), min(1.0, centre + half)


def binom_tail_ge(k, n, p=0.5):
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def sign_test_one_sided(wins, losses):
    """Exact one-sided sign test that wins exceed losses; ties are excluded beforehand."""
    n = wins + losses
    return 1.0 if n == 0 else binom_tail_ge(wins, n)


def mcnemar_exact(b, c):
    """Exact two-sided McNemar p-value from the two discordant counts."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, p)


def wilcoxon_one_sided(diffs):
    """One-sided Wilcoxon signed-rank p-value that the differences are positive.

    Zero differences are dropped. Exact when absolute differences have no ties,
    otherwise the normal approximation with tie correction and continuity correction.
    Returns (W_plus, n_used, p, method).
    """
    d = [x for x in diffs if x != 0]
    n = len(d)
    if n == 0:
        return 0.0, 0, 1.0, "no non-zero differences"
    order = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    i = 0
    ties = []
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]):
            j += 1
        avg = (i + j) / 2 + 1
        for t in range(i, j + 1):
            ranks[order[t]] = avg
        if j > i:
            ties.append(j - i + 1)
        i = j + 1
    w_plus = sum(r for r, x in zip(ranks, d) if x > 0)
    if not ties:
        # exact null distribution of the positive-rank sum
        total = n * (n + 1) // 2
        counts = [0] * (total + 1)
        counts[0] = 1
        for r in range(1, n + 1):
            for s in range(total, r - 1, -1):
                counts[s] += counts[s - r]
        p = sum(counts[int(w_plus):]) / 2 ** n
        return w_plus, n, p, "exact"
    mean = n * (n + 1) / 4
    var = n * (n + 1) * (2 * n + 1) / 24 - sum(t ** 3 - t for t in ties) / 48
    zstat = (w_plus - mean - 0.5) / math.sqrt(var)
    p = 0.5 * math.erfc(zstat / math.sqrt(2))
    return w_plus, n, p, "normal approximation (tied ranks)"


def hodges_lehmann(diffs):
    walsh = sorted((diffs[i] + diffs[j]) / 2 for i in range(len(diffs)) for j in range(i, len(diffs)))
    m = len(walsh)
    if m == 0:
        return float("nan")
    return walsh[m // 2] if m % 2 else (walsh[m // 2 - 1] + walsh[m // 2]) / 2


def median(values):
    v = sorted(values)
    m = len(v)
    return v[m // 2] if m % 2 else (v[m // 2 - 1] + v[m // 2]) / 2


NUMBER = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def tolerant_text_match(observed, expected, rel_tol=1e-12):
    """True if two outputs differ only in float digits beyond rel_tol.

    Integers must match exactly and all non-numeric text must be identical.
    Line endings are normalized first.
    """
    o = observed.replace("\r\n", "\n")
    e = expected.replace("\r\n", "\n")
    if NUMBER.sub("#", o) != NUMBER.sub("#", e):
        return False, "non-numeric text differs"
    on, en = NUMBER.findall(o), NUMBER.findall(e)
    if len(on) != len(en):
        return False, "different count of numbers"
    for a, b in zip(on, en):
        if a == b:
            continue
        int_like = not any(c in a + b for c in ".eE")
        if int_like:
            return False, f"integer {a} differs from {b}"
        x, y = float(a), float(b)
        if abs(x - y) > rel_tol * max(abs(x), abs(y), 1e-300):
            return False, f"float {a} differs from {b} beyond {rel_tol}"
    return True, "numerically equivalent"


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
