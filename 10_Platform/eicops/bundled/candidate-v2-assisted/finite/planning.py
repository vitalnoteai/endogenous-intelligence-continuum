"""Optimize the sequence of eliminations using anonymous factor scopes and cardinalities."""
from itertools import combinations
from math import prod
import random

FEATURES = ("fill", "degree", "domain", "table", "join", "edge", "weight", "largest", "mass")
BASE = "fill"
MAX_BUCKET = 1_600_000
MAX_TOTAL = 12_000_000
MAX_STORED = 3_200_000


def value(rule, features):
    if type(rule) is str:
        return features[rule]
    op, left, right = rule
    x, y = value(left, features), value(right, features)
    if op == "+":
        return x+y
    if op == "-":
        return x-y
    if op == "*":
        return x*y
    if op == "min":
        return min(x,y)
    if op == "max":
        return max(x,y)
    raise ValueError("Unknown ranking operation.")


def order(sizes, scopes, rule):
    graph = {i:set() for i in range(len(sizes))}
    for scope in scopes:
        for a,b in combinations(scope,2):
            graph[a].add(b)
            graph[b].add(a)
    sequence = []
    peak = cells = stored = 0

    def rank(i):
        adjacent = graph[i]
        missing = [sizes[a]*sizes[b] for a,b in combinations(adjacent,2) if b not in graph[a]]
        table = prod(sizes[j] for j in adjacent)
        features = dict(fill=len(missing),degree=len(adjacent),domain=sizes[i],table=table,
                        join=table*sizes[i],edge=sum(missing),weight=sum(sizes[j] for j in adjacent),
                        largest=max(missing,default=0),mass=sum(sizes[j]**2 for j in adjacent))
        return value(rule,features),len(adjacent),i

    while graph:
        v = min(graph,key=rank) if rule is not None else min(graph)
        adjacent = graph.pop(v)
        table = prod(sizes[i] for i in adjacent)
        amount = sizes[v]*table
        cells += amount
        peak = max(peak,amount)
        stored += table
        sequence.append(v)
        for i in adjacent:
            graph[i].discard(v)
            graph[i].update(adjacent-{i})
    return dict(order=sequence, peak=peak, cells=cells, stored=stored,
                possible=(peak<=MAX_BUCKET and cells<=MAX_TOTAL and stored<=MAX_STORED))


def cost(plan):
    return (not plan["possible"],plan["cells"],plan["peak"],plan["stored"])


def choose(sizes,scopes,rules):
    plans = [order(sizes,scopes,r) for r in rules]
    index = min(range(len(plans)),key=lambda i:cost(plans[i]))
    return dict(plans[index],selected=index,estimates=[p["cells"] for p in plans])


def practice(rng):
    n = rng.randint(9,21)
    sizes = [rng.randint(2,6) for _ in range(n)]
    while prod(sizes)>10**17:
        sizes[sizes.index(max(sizes))] = 2
    scopes = []
    # Random neighborhoods and occasional long-range interactions.
    nodes = list(range(n))
    rng.shuffle(nodes)
    for i in range(1,n):
        scope = [nodes[i]]
        for _ in range(rng.choice((1,1,2,2,3))):
            j = rng.randrange(max(0,i-rng.choice((3,5,n))),i)
            if nodes[j] not in scope:
                scope.append(nodes[j])
        scopes.append(scope)
    for _ in range(rng.randrange(n//2+1)):
        scopes.append(rng.sample(nodes,2))
    return sizes,scopes


def measure(rule,problems,parent):
    plans = [order(*p,rule) for p in problems]
    portfolio = [min(a,b,key=cost) for a,b in zip(parent,plans,strict=True)]
    return dict(rule=rule,solo=sum(p["cells"] for p in plans),solo_stops=sum(not p["possible"] for p in plans),
                stops=sum(not p["possible"] for p in portfolio),
                cells=sum(p["cells"] for p in portfolio),
                improves=sum(cost(b)<cost(a) for a,b in zip(parent,plans,strict=True)),
                worse_alone=sum(cost(b)>cost(a) for a,b in zip(parent,plans,strict=True)))


def learn(seed,count):
    rng = random.Random(seed)
    cases = [practice(rng) for _ in range(count)]
    parent = [order(*p,BASE) for p in cases]
    ledger = [measure(x,cases,parent) for x in FEATURES]
    def rank(r):
        return r["stops"],r["cells"],-r["improves"],len(str(r["rule"]))
    history = []
    for _ in range(4):
        leaders = [item["rule"] for item in sorted(ledger,key=rank)[:5]]
        end = len(ledger)+12
        while len(ledger)<end:
            proposal = [rng.choice(("+","-","*","min","max")),rng.choice(leaders),
                        rng.choice(list(FEATURES)+leaders)]
            if not any(r["rule"]==proposal for r in ledger):
                ledger.append(measure(proposal,cases,parent))
        history.append(min(ledger,key=rank)["rule"])
    return dict(seed=seed,count=count,ledger=ledger,history=history,proposal=history[-1])


def validate(policy,seed,count):
    rng = random.Random(seed)
    cases = [practice(rng) for _ in range(count)]
    parent = [order(*p,BASE) for p in cases]
    child = [order(*p,policy["proposal"]) for p in cases]
    # Compare with adding a standard small-join rule under the same two-plan budget.
    control = [order(*p,"join") for p in cases]
    records = []
    for a,b,c in zip(parent,child,control,strict=True):
        attempts=[a,b,min(a,c,key=cost),min(a,b,key=cost)]
        records.append({name:{k:p[k] for k in ("possible","cells","peak","stored")}
                        for name,p in zip(("parent","solo","control","candidate"),attempts,strict=True)})
    summaries = {}
    for name in records[0]:
        summaries[name] = dict(cells=sum(row[name]["cells"] for row in records),
                               stops=sum(not row[name]["possible"] for row in records),
                               wins=sum(cost(row[name])<cost(row["parent"]) for row in records),
                               losses=sum(cost(row[name])>cost(row["parent"]) for row in records))
    winner = summaries["candidate"]
    keep = (winner["wins"]>0 and not winner["losses"] and winner["cells"]<summaries["parent"]["cells"]
            and winner["stops"]<=summaries["control"]["stops"] and winner["cells"]<summaries["control"]["cells"])
    return dict(seed=seed,count=count,summary=summaries,records=records,retained=keep,
                active=[BASE,policy["proposal"]] if keep else [BASE],rollback=[BASE])
