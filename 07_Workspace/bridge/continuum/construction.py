"""Transfer a learned grammar to a fresh set of observations and return actions to the service."""
from math import prod
from ..kit.engine import need, digest
from .gaps import diagnose
from .investigation import investigate
from .representations import local_type, walk, graph_check
from .procedures import SLOTS, primitives, expand, interpret, search, abstraction, bindings, weaken


def prioritized(prior, rule):
    """A proposal stream. Preserve a route to any primitive when the allowance grows."""
    used = set()
    for proposals in (expand(rule) if rule else (), expand(weaken(rule)) if rule else (),
                      prior, sorted(primitives(), key=digest)):
        for p in proposals:
            key = digest(p)
            if key not in used:
                used.add(key)
                yield p


def choose(rows, prior, rule, width=18, certify=True):
    gap = diagnose(rows)
    if gap["status"] != "gap":
        return dict(status=gap["status"], contrast=gap)
    fit = search(rows, prioritized(prior, rule), width)
    p = fit["program"]
    evidence = dict(contrast=gap, fit=fit)
    if p is None or (certify and fit["exact"] != 1):
        return dict(status="unresolved", **evidence)
    template = None
    if rule:
        for variant in [rule, weaken(rule)]:
            if p in list(expand(variant)):
                template = variant
                break
    proof = dict(program=p, representation=local_type(p), effects=[], origin="primitive", bound=225,
                 ancestry=digest(rows), guards=["valid measurements","enough steps","non-tied read"],
                 algorithm="BCSO:0855", scope="anonymous graphs with two observed relations")
    if template:
        proof.update(origin=digest(rule), bindings=bindings(template,p), relaxed=template != rule)
    return dict(status="derived", method=proof, **evidence)


def calibrate(losses, predicted, read, log, price=0, budget=1):
    """Either polarity is possible. A second nuisance variable has no service consequence."""
    need(predicted in (0,1), "A tied comparison cannot support calibration.")
    outcome = [predicted, predicted, 1-predicted, 1-predicted]
    sensors = [[0,1,0,1], outcome]
    hypothesis = [losses[v] for v in outcome]
    result = investigate(hypothesis, sensors, read, log, budget=budget, price=price)
    match = next((h["observed"] for h in result["history"] if h["question"]["test"] == 1), None)
    result["orientation"] = None if match is None else predicted ^ match
    return result


def prior_action(losses):
    return min(range(2), key=lambda k:losses[0][k]+losses[1][k])


def serve(predictions, calibration, losses):
    flip = calibration["orientation"]
    return [prior_action(losses) if v is None or flip is None else v ^ flip for v in predictions]


def features(g, types):
    vals = g["values"]
    if not types:
        return [z for i,r in enumerate(vals) for z in r+[v[i] for v in g["links"]]]+[0]*(5*(14-len(vals)))
    out = []
    for typ in types:
        a,b = typ["read"]
        for links in g["links"]:
            pairs = sorted((x[a],vals[j][b]) for x,j in zip(vals,walk(links,typ["repeat"])))
            out.extend(z for pair in pairs for z in pair)
            out.extend([0]*(2*(14-len(vals))))
    return out


def nearest(rows, types, graphs):
    base = [(features(r["graph"],types),r["label"]) for r in rows]
    def vote(point):
        return min(base,key=lambda r:sum(abs(x-y) for x,y in zip(point,r[0])))[1]
    return [vote(features(g,types)) for g in graphs]


def fit_job(packet):
    rows, spec = packet["rows"], packet["spec"]
    if "distance" in spec or "prior_only" in spec:
        return dict(spec=spec, program=None)
    method = choose(rows, spec["priority"], spec["production"], certify=spec["strict"])
    need(method["status"] == "derived", "No admissible method within allowance.")
    return dict(program=method["method"]["program"], evidence=method)


def apply_job(packet):
    policy, losses = packet["policy"], packet["losses"]
    graphs = [packet["probe"]]
    for g in packet["tests"]:
        graphs.extend([g,dict(values=g["values"],links=g["links"][::-1])])
    for g in graphs:
        graph_check(g)
    p = policy["program"]
    if p:
        traces = [interpret(p,g) for g in graphs]
        predictions = [t["label"] for t in traces]
    elif "distance" in policy:
        traces = []
        predictions = nearest(packet["rows"],policy["distance"],graphs)
    else:
        traces, predictions = [], [None]*len(graphs)
    calls, actions, branches = [], [], []
    for response in (0,1):
        events = []
        def disclose(q):
            need(q == 1 and events[-1]["test"] == q, "Unsealed or useless probe.")
            return response
        if predictions[0] is None:
            result = dict(orientation=None, calls=0, reason="no discriminating prediction")
        else:
            result = calibrate(losses,predictions[0],disclose,events.append,budget=packet["budget"])
        calls.append(result["calls"])
        actions.append(serve(predictions[1:],result,losses))
        branches.append(result)
    return dict(decision=dict(program=p, calls=calls, actions=actions),
                branches=branches, predictions=predictions, traces=traces)
