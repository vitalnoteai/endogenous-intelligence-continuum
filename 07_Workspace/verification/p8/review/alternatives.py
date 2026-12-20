"""Diagnostic sensitivities, kept separate from confirmatory P8 comparisons."""
from itertools import permutations
from functools import lru_cache
from fractions import Fraction
from statistics import median
import laws


@lru_cache(maxsize=None)
def installation(masks):
    # In this diagnostic alone, grant the evaluator the true pin sets.
    # Use all words of a short binary linear code and check each projection.
    k = max(m.bit_count() for m in masks)
    for forms in permutations(range(1, 1 << k), 6):
        probes = sorted({sum(((u & f).bit_count() & 1) << i for i,f in enumerate(forms))
                         for u in range(1<<k)})
        if all(len({p & m for p in probes}) == 1 << m.bit_count() for m in masks):
            return tuple(probes)
    return ()


def evaluate(profile, supports):
    data = profile["design"]
    prep = data["fees"]
    queries = {name:sum(len(site[name]) for site in data["probes"]) for name in prep}

    scenarios = [dict(denominator=d, setup_credits=setup)
                 for d,setup in ((16,1),(64,1),(128,1),(256,1),(128,2),(128,4))]
    # For setup > 1 vary the deployment charge only. Hold acquisition and preparation fixed.
    for case in scenarios:
        d = case["denominator"]
        fees = {arm:3*case["setup_credits"]+queries[arm]+Fraction(prep[arm],d) for arm in prep}
        case["improvement"] = {ref:float((fees[ref]-fees["child"])/fees[ref])
                               for ref in ("original","parent","external")}
    group_cost = [sum(1+len(t["adaptive"]) for t in item["sites"]) for item in profile["raw"]]
    probes = [installation(tuple(m)) for m in supports]
    minimum = [1 << max(x.bit_count() for x in masks) for masks in supports]
    for p, m, n in zip(probes,supports,minimum):
        if p:
            laws.check(len(p)==n and all(len({x & mask for x in p})==1 << mask.bit_count() for mask in m))
    return dict(price_sensitivity=scenarios, adaptive=dict(minimum=min(group_cost),
                median=median(group_cost), maximum=max(group_cost)),
                informed=dict(per_site_query_lower_bound=minimum, certificates=probes,
                              attained=[bool(p) for p in probes]))

