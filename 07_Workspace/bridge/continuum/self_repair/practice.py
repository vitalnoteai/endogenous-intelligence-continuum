"""Evolve a search policy on self-generated tasks. Selection never sees the transfer batch."""
import hashlib
import json
import random
from .language import run,OPS
from .search import solve,FEATURES,PARENT


def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def stream(seed,purpose):
    return random.Random(digest([seed,purpose]))


def episode(rng):
    """Draw a random computation, discard invalid, trivial and nearly constant instances."""
    def grow(k):
        if k<=0:
            return rng.choice(names) if rng.randrange(4) else rng.randint(-4,4)
        op=rng.choice(OPS)
        if op=="abs":
            return [op,grow(k-1)]
        j=rng.randrange(k)
        if op=="if":
            return [op,grow(j),grow(k-j-1),grow(0)]
        return [op,grow(j),grow(k-j-1)]
    while True:
        n=rng.randint(2,5)
        names=["x"+str(i) for i in range(n)]
        tree=grow(rng.randint(3,6))
        xs=[[rng.randint(-8,8) for _ in names] for _ in range(42)]
        if len(set(map(tuple,xs)))!=len(xs):
            continue
        try:
            ys=[run(tree,x) for x in xs]
        except (ValueError,ArithmeticError):
            continue
        if len(set(ys))<6 or any(ys==list(v) for v in zip(*xs)):
            continue
        return dict(train=[x+[y] for x,y in zip(xs[:24],ys[:24])],test=xs[24:]),ys[24:]


def score(policy,tasks):
    correct=[]
    work=0
    for data,targets in tasks:
        answer,detail=solve(data,policy,width=7,rounds=3,branches=False)
        correct.append(int(answer is not None and answer["predictions"]==targets))
        work+=detail["expanded"]
    return dict(rule=policy,passed=sum(correct),cases=correct,visits=work)


def compare(before,after):
    pairs=list(zip(before["cases"],after["cases"],strict=True))
    return dict(gains=[i for i,p in enumerate(pairs) if p==(0,1)],
                losses=[i for i,p in enumerate(pairs) if p==(1,0)],
                unchanged=sum(a==b for a,b in pairs))


def evolve(seed,count=64,unseen=160):
    train=stream(seed,"development")
    rng=stream(seed,"mutation")
    tasks=[episode(train) for _ in range(count)]
    ledger=[]
    visited=set()
    def evaluate(policy):
        identity=digest(policy)
        if identity not in visited:
            visited.add(identity)
            ledger.append(score(policy,tasks))
    def rank(row):
        return -row["passed"],row["visits"],len(json.dumps(row["rule"]))
    for name in FEATURES:
        evaluate(name)
    parent=ledger[0]
    if parent["rule"]!=PARENT:
        raise ValueError("Missing parent.")
    history=[]
    # Compose the strongest scoring rules and measure recoveries on the
    # parent's failures, accounting for earlier successes they damage.
    for generation in range(2):
        leaders=sorted(ledger,key=rank)[:4]
        start=len(ledger)
        while len(ledger)<start+8:
            a=rng.choice(leaders)["rule"]
            b=rng.choice(leaders)["rule"] if rng.randrange(2) else rng.choice(FEATURES)
            evaluate([rng.choice(("+","-","*","min","max")),a,b])
        leader=min(ledger,key=rank)
        history.append(dict(generation=generation+1,rule=leader["rule"],change=compare(parent,leader)))
    candidate=min(ledger,key=rank)
    # Freeze the selected expression before generating tests from a new stream.
    frozen=digest(candidate)
    other=stream(seed,"fresh")
    tests=[episode(other) for _ in range(unseen)]
    before=score(PARENT,tests)
    after=score(candidate["rule"],tests)
    retain=candidate["passed"]>parent["passed"] and after["passed"]>before["passed"]
    return dict(seed=seed,practice=digest(tasks),test=digest(tests),selection=frozen,ledger=ledger,
                history=history,diagnosis=dict(parent_misses=count-parent["passed"],
                recovered=compare(parent,candidate)),proposed=candidate["rule"],before=before,after=after,
                change=compare(before,after),retained=retain,parent=PARENT,
                active=candidate["rule"] if retain else PARENT)
