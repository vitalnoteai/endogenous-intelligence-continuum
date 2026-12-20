"""Learn when to switch procedures using only earlier mistakes, then freeze the choice."""
from ..language import assessment, challenge
from ...kit.engine import digest, need
from .terms import context

CHOICES = ("incumbent", "imported", "refit")
EXTRA = ("repair", "other_kernels", "rotated")


def disputes(history, anchors, estimates, case):
    """Do not learn from answers on which all procedures agree."""
    for d, trials in sorted(anchors.items()):
        for i, p in enumerate(trials):
            for k in sorted(p["events"]):
                replies = [estimates[a][d][k][i] for a in CHOICES]
                if len(set(replies)) > 1:
                    yield d, k, i, context(case(history[d], p, k))[1].features, replies


def learn(rows, depth=2, minimum=4, penalty=2):
    """Induce observable predicates. A split must gain more hits than its complexity cost."""
    def leaf(counts):
        best = counts.index(max(counts))
        return counts[best], dict(use=CHOICES[best], support=len(rows))

    totals = [sum(y[a] for _, y in rows) for a in range(len(CHOICES))]
    score, result = leaf(totals)
    if not depth or len(rows) < minimum * 2:
        return result
    best = score + penalty
    split = None
    for key in sorted(rows[0][0]):
        left = [0] * len(totals)
        ordered = sorted(rows, key=lambda pair: pair[0][key])
        for pos, (features, hits) in enumerate(ordered[:-minimum], 1):
            for i, hit in enumerate(hits):
                left[i] += hit
            if pos < minimum or features[key] == ordered[pos][0][key]:
                continue
            gain = max(left) + max(t - l for t, l in zip(totals, left, strict=True))
            if gain > best:
                best = gain
                split = key, features[key], ordered[:pos], ordered[pos:]
    if not split:
        return result
    key, cut, yes, no = split
    return dict(feature=key, at_most=cut, support=len(rows),
                yes=learn(yes, depth-1, minimum, penalty),
                no=learn(no, depth-1, minimum, penalty))


def select(tree, features):
    while "use" not in tree:
        tree = tree["yes" if features[tree["feature"]] <= tree["at_most"] else "no"]
    return tree["use"]


def fit(parent, previous, case):
    history, _ = challenge.freeze(parent)
    answers = assessment.observed(previous["replications"])
    catalog = parent["catalog"]
    samples = [(catalog[d]["kernel"], x, [int(r == answers[d][k][i]) for r in votes])
               for d, k, i, x, votes in disputes(history, previous["anchors"], previous["forecasts"], case)]
    kernels = sorted({v["kernel"] for v in catalog.values()})
    trees = {key: learn([(x, y) for group, x, y in samples if group != key]) for key in kernels}
    return dict(tree=learn([(x, y) for _, x, y in samples]), excluded=trees, disputes=len(samples),
                previous=previous["seal"], training=digest(samples))


def apply(parent, model, anchors, estimates, case):
    """The placebo preserves the choice counts while shifting which cases receive them."""
    history, _ = challenge.freeze(parent)
    disputed = list(disputes(history, anchors, estimates, case))
    selected = [select(model["tree"], x) for _, _, _, x, _ in disputed]
    excluded = [select(model["excluded"][parent["catalog"][d]["kernel"]], x)
                for d, _, _, x, _ in disputed]
    shift = len(selected) // 2
    for name, choices in zip(EXTRA, [selected, excluded, selected[shift:] + selected[:shift]], strict=True):
        replica = {d: {k: list(seq) for k, seq in profile.items()}
                   for d, profile in estimates["incumbent"].items()}
        for (d, k, i, _, _), arm in zip(disputed, choices, strict=True):
            need(arm in CHOICES, "Unexpected repair choice.")
            replica[d][k][i] = estimates[arm][d][k][i]
        estimates[name] = replica
    return {a: selected.count(a) for a in CHOICES}
