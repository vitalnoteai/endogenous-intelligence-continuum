"""P5 exact lineages and protected comparisons. Costs are integer sums over eight decisions."""
from fractions import Fraction
from math import comb
from statistics import median

M = 512
N = 96
GAIN = Fraction(1, 10)
BAND = Fraction(1, 20)
CONTROLS = ("reset", "no_retrieval", "no_promotion", "fresh", "substitute",
            "no_selector", "no_reader", "prior")
SUBMISSIONS = ("full", "restored", "direct", *CONTROLS)
ARMS = (*SUBMISSIONS, "conventional")


def lower_tail(n, value):
    return Fraction(sum(comb(n, j) for j in range(value+1)), 2**n)


def cutoff(n):
    return max((j for j in range(1, n+1) if lower_tail(n, j-1) <= Fraction(1, 40*M)), default=0)


K = cutoff(N)


def compare(rows, a, b, margin=None):
    differences = [Fraction(r[a]-r[b], 8) for r in rows]
    n = len(rows)
    ordered = sorted(differences)
    k = K if n == N else cutoff(n)
    interval = [float(ordered[k-1]), float(ordered[-k])] if k else None
    data = dict(a_minus_b=[a, b], n=n, median=float(median(ordered)), interval=interval,
                mean=float(sum(ordered)/n), negative=sum(v < 0 for v in ordered),
                ties=ordered.count(0), positive=sum(v > 0 for v in ordered),
                negative_lineages=[i for i, v in enumerate(differences) if v < 0])
    if margin is not None:
        strict = sum(v > margin for v in ordered)
        p = lower_tail(n, n-strict)
        data.update(margin=float(margin), strict=strict, upper_tail=float(p),
                    passed=bool(n == N and k and p <= Fraction(1, 20*M) and ordered[k-1] > margin))
    return data


def family(rows):
    controls = {arm: compare(rows, arm, "full", GAIN) for arm in CONTROLS}
    protected = {
        "competence": compare(rows, "conventional", "full", -BAND),
        "remove_selector": compare(rows, "no_selector", "reset", -GAIN),
        "remove_reader": compare(rows, "no_reader", "reset", -GAIN),
        "restore_lower": compare(rows, "restored", "full", -BAND),
        "restore_upper": compare(rows, "full", "restored", -BAND),
    }
    descriptives = {
        "direct_use": compare(rows, "prior", "direct"),
        "direct_vs_reset": compare(rows, "reset", "direct"),
        "value_of_adaptation": compare(rows, "direct", "full"),
    }
    score = median([Fraction(row["reset"]-row["full"], 8) for row in rows])/GAIN
    return dict(comparisons=controls, protected=protected, descriptive=descriptives,
                decisions=8*len(rows), totals={a: sum(r[a] for r in rows) for a in ARMS},
                normalized_contribution=float(score),
                useful=all(t["passed"] for t in controls.values()),
                protected_passed=all(t["passed"] for t in protected.values()))


def summarize(by_domain):
    # Compute the entire precommitted roster before selecting a contributor to remove.
    metrics = {d: family(rows) for d, rows in by_domain.items()}
    positive = [d for d, r in metrics.items() if r["normalized_contribution"] > 0]
    largest = min(positive, key=lambda d: (-metrics[d]["normalized_contribution"], d), default=None)
    survivors = sorted(d for d, r in metrics.items() if d != largest and r["useful"])
    errors = [f"{d}/{scope}/{name}" for d, r in metrics.items()
              for scope in ("comparisons", "protected")
              for name, c in r[scope].items() if not c["passed"]]
    return dict(domains=metrics, drop=largest, remaining_successes=survivors,
                missed_thresholds=errors, passed=bool(largest and len(survivors) >= 3 and
                                                   all(r["protected_passed"] for r in metrics.values())))
