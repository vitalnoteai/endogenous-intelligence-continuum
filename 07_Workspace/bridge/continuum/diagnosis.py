"""Localize an incident by checking each operation against the inputs it actually received."""
from itertools import combinations
from ..kit.engine import digest, need
from .procedures import syntax, PAIRS, FOLDS
from .representations import graph_check, walk

DEPENDENCIES = dict(evidence=(),memory=(),representation=("evidence","memory"),
                    search=("evidence","memory","representation"),execution=("search",))


def operation(stage, source, program, values):
    if stage=="evidence":
        return source
    if stage=="memory":
        return program
    if stage=="execution":
        x,y=values["search"]
        return None if x==y else int(y>x)
    p=values["memory"]
    if stage=="representation":
        return [walk(v,p["hop"]) for v in values["evidence"]["links"]]
    need(stage=="search","Undefined transformation.")
    rows=values["evidence"]["values"]
    combine,fold=PAIRS[p["op"]],FOLDS[p["reduce"]]
    return [fold(combine(row[p["a"]],rows[j][p["b"]]) for row,j in zip(rows,path,strict=True))
            for path in values["representation"]]


def mismatch(expected,observed,path=()):
    if type(expected) is dict and type(observed) is dict and expected.keys()==observed.keys():
        for k in sorted(expected):
            err=mismatch(expected[k],observed[k],path+(k,))
            if err:
                return err
    elif type(expected) is list and type(observed) is list and len(expected)==len(observed):
        for i,(a,b) in enumerate(zip(expected,observed)):
            err=mismatch(a,b,path+(i,))
            if err:
                return err
    elif type(expected) is not type(observed) or expected!=observed:
        return dict(path=list(path),expected=expected,observed=observed)
    return None


def verify_sample(record):
    need(type(record) is dict and set(record)=={"trace","source"},"Invalid incident.")
    trace=record["trace"]
    need(type(trace) is dict and trace.keys()==DEPENDENCIES.keys(),"Incomplete incident trace.")
    if record["source"] is not None:
        graph_check(record["source"])
    graph_check(trace["evidence"])
    syntax(trace["memory"])
    n=len(trace["evidence"]["values"])
    need(type(trace["representation"]) is list and len(trace["representation"])==2 and
         all(type(x) is list and len(x)==n and all(type(j) is int and 0<=j<n for j in x)
             for x in trace["representation"]),"Invalid endpoint.")
    need(type(trace["search"]) is list and len(trace["search"])==2 and
         all(type(t) is int for t in trace["search"]) and
         (trace["execution"] is None or type(trace["execution"]) is int and trace["execution"] in (0,1)),
         "Malformed comparison.")


def divergence(sample,program):
    verify_sample(sample)
    syntax(program)
    if sample["source"] is None:
        return None
    found=[]
    for stage in DEPENDENCIES:
        expected=operation(stage,sample["source"],program,sample["trace"])
        difference=mismatch(expected,sample["trace"][stage])
        if difference:
            found.append(dict(stage=stage,**difference))
    return found


def intervene(sample,program,replace):
    """Recompute descendants from changed inputs. Keep independent branches unchanged."""
    before=sample["trace"]
    state={}
    dirty=set()
    for stage,parents in DEPENDENCIES.items():
        if stage in replace or dirty.intersection(parents):
            state[stage]=operation(stage,sample["source"],program,state)
            if state[stage]!=before[stage]:
                dirty.add(stage)
        else:
            state[stage]=before[stage]
    return state


def investigate_failure(job):
    s,p=job["incident"],job["program"]
    differences=divergence(s,p)
    if differences is None:
        return dict(status="contain",findings=[],predicted=None,edits=[],reason="No independent observation.",
                    attempts=[],evidence=digest(s),method=digest(p))
    bad=[d["stage"] for d in differences]
    attempts=[]
    for size in range(min(len(bad),2)+1):
        for subset in combinations(bad,size):
            fork=intervene(s,p,subset)
            # A recorded defect describes only its original inputs. Recomputing it as a
            # healthy operation on different inputs would silently repair another fault.
            held=next((stage for stage in bad if stage not in subset and
                       any(fork[x]!=s["trace"][x] for x in DEPENDENCIES[stage])),None)
            if held:
                attempts.append(dict(edit=list(subset),prediction=None,held=held,
                                     remaining=[d for d in differences if d["stage"] not in subset]))
                continue
            errors=divergence(dict(s,trace=fork),p)
            attempts.append(dict(edit=list(subset),prediction=fork["execution"],remaining=errors))
            if not errors and set(subset)==set(bad):
                return dict(status="repair" if subset else "clean",findings=differences,edits=list(subset),
                            predicted=fork["execution"],evidence=digest(s),method=digest(p),
                            attempts=attempts,unchanged=[k for k in fork if fork[k]==s["trace"][k]],
                            bound=5,restore=digest(s["trace"]),predicate="P017")
    return dict(status="contain",findings=differences,predicted=None,edits=[],attempts=attempts,
                evidence=digest(s),method=digest(p),reason="Insufficient causal support.")


def check_repair(job):
    p,proposal,samples=job["program"],job["proposal"],job["samples"]
    need(proposal["evidence"]==digest(samples[0]) and proposal["method"]==digest(p)
         and digest(proposal)==job["seal"],"Changed diagnosis.")
    need(len(samples)==4 and len(proposal["edits"])<=2,"Unsupported challenge.")
    outcomes={k:[] for k in ("baseline","sham","reversed","retry","repaired")}
    for s in samples:
        verify_sample(s)
        original=s["trace"]["execution"]
        outcomes["baseline"].append(original)
        outcomes["sham"].append(intervene(s,p,[])["execution"])
        # Reopening the saved attempt retains every deployed component.
        outcomes["retry"].append(intervene(s,p,set())["execution"])
        if proposal["status"]=="contain":
            outcomes["repaired"].append(None)
        else:
            changed=intervene(s,p,proposal["edits"])
            need(divergence(dict(s,trace=changed),p)==[],"Unexplained effect on a sibling.")
            outcomes["repaired"].append(changed["execution"])
        outcomes["reversed"].append(s["trace"]["execution"])
    need(proposal["predicted"]==outcomes["repaired"][0],"Prediction did not survive intervention.")
    return dict(**{k:proposal[k] for k in ("status","findings","predicted")},**outcomes)
