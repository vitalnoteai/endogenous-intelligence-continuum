"""Rank anonymous, cost-eligible hypotheses before any independent observations are opened."""
from dataclasses import asdict
import numpy as np
from .search import scan, arrays, analyze, polish, score
from .graph import cost, evaluate, identity, serialize


def describe(plan):
    phi,z,d,p,q = plan
    return dict(projection=asdict(phi),coordinate=serialize(z),output=d,numerator=p,denominator=q)


def register(catalog, screen):
    """Preserve every eligible attempted shape including singular and dominated alternatives."""
    tried = []
    for peak,plan,coeff in screen:
        spec = describe(plan)
        key = identity(spec)
        catalog[key] = spec
        tried.append(dict(model=key, score=float(peak) if np.isfinite(peak) else None,
                          weights=coeff.tolist() if coeff is not None else None))
    return tried


def challenge(graph,sample):
    x,y,w = arrays(sample)
    out = evaluate(graph,x)
    losses = abs(out-y)*w
    i = int(np.argmax(losses))
    return dict(error=float(losses[i]), input=float(x[i]), answer=float(out[i]), target=float(y[i]),
                single=score(graph,sample,np.float32), budget=cost(graph))


def propose(train, tuning, challenge_set, extra=None):
    """The same ranking policy, hypothesis and counterexample rule applies to every table."""
    facts = analyze(*arrays(train)[:2])
    tried = scan(train)
    if extra is not None:
        tried = sorted(tried+extra(train,tried), key=lambda r:r[0])
    models = {}
    ledger = register(models,tried)
    frontier = polish(tuning,tried,12)
    proposals = []
    for value,graph,plan,weights in frontier:
        measurements = challenge(graph,challenge_set)
        if not all(np.isfinite(measurements[k]) for k in ("error","single")):
            continue
        proposals.append(dict(nodes=graph, model=identity(describe(plan)),
                              fit=value, evidence=measurements, coefficients=weights.tolist()))
    if not proposals:
        raise ValueError("No valid hypothesis.")
    proposals.sort(key=lambda p:(p["evidence"]["error"],p["evidence"]["single"],p["evidence"]["budget"]["ops"]))
    selected = proposals[0]
    # Predict a maximum allowing modest mesh and rounding error. An independent
    # reviewer can falsify the numerical prediction even if the quality ceiling passes.
    predicted = selected["evidence"]["error"]*1.02+1e-12
    hypothesis = dict(nodes=selected["nodes"], model=selected["model"], inferred=facts,
                      predicted_upper=predicted, development=selected["evidence"],
                      test="Maximum weighted absolute residual on unseen points, including refined local extrema.",
                      reject="Reject on missed margin, invalid shape, broken budget, known form or failed replication.")
    return hypothesis,dict(inputs=list(map(identity,(train,tuning,challenge_set))),limits=train["limits"],
                           models=models,search=ledger,finalists=proposals)
