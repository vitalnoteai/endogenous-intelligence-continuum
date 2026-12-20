"""Finite synthesis and typed anti-unification. No identifiers or environment labels are terminals."""
from itertools import product
from math import prod
from ..kit.engine import need, digest, js
from .gaps import diagnose
from .representations import graph_check, local_type, walk

SLOTS = dict(hop=(1,2,3,4), reduce=("sum","min","max"), op=("abs","mul","sub","lt","eq"),
             a=(0,1,2), b=(0,1,2))
KINDS = dict(hop="depth", reduce="fold", op="pair", a="column", b="column")
FOLDS = dict(sum=sum, min=min, max=max)
PAIRS = dict(abs=lambda x,y:abs(x-y), mul=lambda x,y:x*y, sub=lambda x,y:x-y,
             lt=lambda x,y:int(x<y), eq=lambda x,y:int(x==y))


def syntax(p):
    need(type(p) is dict and p.keys() == SLOTS.keys() and
         all(type(p[k]) is type(domain[0]) and p[k] in domain for k,domain in SLOTS.items()),
         "Unbound, ill-typed or effectful program.")


def evaluate(p, graph, trace=False):
    fold, pair, depth = FOLDS[p["reduce"]], PAIRS[p["op"]], p["hop"]
    a, b, values = p["a"], p["b"], graph["values"]
    scores, paths, terms = [], [], []
    for links in graph["links"]:
        path = walk(links, depth)
        parts = [pair(row[a], values[j][b]) for row,j in zip(values,path)]
        scores.append(fold(parts))
        if trace:
            paths.append(path)
            terms.append(parts)
    label = None if scores[0] == scores[1] else int(scores[1] > scores[0])
    if not trace:
        return label
    return dict(scores=scores, paths=paths, terms=terms, label=label,
                steps=2*len(values)*(depth+4)+1)


def interpret(program, graph, limit=225):
    syntax(program)
    graph_check(graph)
    need(type(limit) is int and limit >= 2*len(graph["values"])*(program["hop"]+4)+1,
         "Insufficient execution allowance.")
    return evaluate(program, graph, True)


def primitives():
    for values in product(*SLOTS.values()):
        yield dict(zip(SLOTS, values))


def abstraction(parents):
    """A shared variable binds once, even if its corresponding inputs differ across tasks."""
    need(2 <= len(parents) <= 8 and len({digest(p) for p in parents}) == len(parents),
         "Independent derivations required.")
    for p in parents:
        syntax(p)
    pattern, variables, seen = {}, {}, {}
    for k,domain in SLOTS.items():
        samples = tuple(p[k] for p in parents)
        if len(set(samples)) == 1:
            pattern[k] = samples[0]
        else:
            key = (KINDS[k], samples)
            if key not in seen:
                seen[key] = "v"+str(len(seen))
            variable = seen[key]
            pattern[k] = dict(var=variable)
            variables[variable] = KINDS[k]
    return dict(match="graph-pair -> preferred-index?", pattern=pattern, variables=variables,
                guard=["well-formed", "in-budget", "strict choice"], effects=[],
                limit=prod(len(next(v for k,v in SLOTS.items() if KINDS[k] == kind))
                           for kind in variables.values()), parents=[digest(p) for p in parents])


def weaken(rule):
    """Try dropping repeated-argument equalities when testing a different task."""
    pattern, variables, used = {}, dict(rule["variables"]), set()
    for k in SLOTS:
        x = rule["pattern"][k]
        if type(x) is dict:
            if x["var"] in used:
                x = dict(var="v"+str(len(variables)))
                variables[x["var"]] = KINDS[k]
            used.add(x["var"])
        pattern[k] = x
    return dict(rule, pattern=pattern, variables=variables,
                limit=prod(len(SLOTS[k]) for k,x in pattern.items() if type(x) is dict))


def expand(rule):
    pattern = rule["pattern"]
    keys = list(sorted(rule["variables"]))
    domains = [next(v for k,v in SLOTS.items() if KINDS[k] == rule["variables"][name]) for name in keys]
    need(0 < prod(map(len,domains)) == rule["limit"] <= 540 and rule["effects"] == [],
         "Invalid or effectful expansion.")
    for t in product(*domains):
        substitution = dict(zip(keys,t))
        result = {k:substitution[x["var"]] if type(x) is dict else x for k,x in pattern.items()}
        syntax(result)
        yield result


def search(rows, programs, cap, *, strict=False):
    need(type(cap) is int and 0 <= cap <= 540, "Invalid search limit.")
    log, seen, best, rank, solutions = [], {}, None, None, 0
    for p in programs:
        if len(log) == cap:
            break
        syntax(p)
        predictions, misses = [], 0
        for r in rows:
            answer = evaluate(p, r["graph"])
            predictions.append("-" if answer is None else str(answer))
            misses += int(answer != r["label"])
            if strict and misses:
                break
        behavior = "".join(predictions)
        log.append([p, behavior, seen.get(behavior)])
        seen.setdefault(behavior,len(log)-1)
        if strict and misses:
            continue
        solutions += int(misses == 0)
        cost = (misses, p["hop"], len(js(p)), js(p))
        if rank is None or cost < rank:
            rank, best = cost, p
    return dict(program=best, proposals=len(log), exact=solutions, checks=sum(len(r[1]) for r in log),
                tested=digest(log), trace=log)


def prepare(sources):
    need(type(sources) is list and len(sources) == 3, "Need three independent histories.")
    support = []
    for rows in sources:
        gap = diagnose(rows)
        need(gap["status"] == "gap", "Unsupported source history.")
        fit = search(rows, primitives(), 540, strict=True)
        need(fit["exact"] == 1, "Source procedure remains unidentified.")
        support.append(dict(contrast=gap, **fit))
    programs = [s["program"] for s in support]
    production = abstraction(programs)
    need(all(p in list(expand(production)) for p in programs), "Unification lost a parent.")
    return dict(support=support, rule=production)


def bindings(rule, p):
    result = {}
    for k, x in rule["pattern"].items():
        if type(x) is dict:
            need(result.setdefault(x["var"],p[k]) == p[k], "Inconsistent variable.")
        else:
            need(p[k] == x, "Procedure outside the production.")
    return result
