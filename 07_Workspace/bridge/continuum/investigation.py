"""P3. Conditional measurement decisions over finite rival hypotheses and service actions."""
from contextlib import closing
from functools import lru_cache
from itertools import combinations
from math import isfinite
from pathlib import Path

from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import digest, need
from . import control
from .journal import Journal
from .problem import normalize, forecast, contract
from .sources import Project


def costs(worlds, plans):
    need(type(worlds) is list and 1 <= len(worlds) <= 32 and
         type(plans) is list and 1 <= len(plans) <= 64, "Invalid set of rival states or plans.")
    normalized = [normalize(t) for t in worlds]
    need(len({t["kind"] for t in normalized}) == 1, "Incomparable services.")
    results = [[forecast(t, plan) for plan in plans] for t in normalized]
    need(all(p["valid"] for group in results for p in group), "A proposed plan cannot serve every scenario.")
    return [[p["cost"] for p in group] for group in results]


def design(losses, sensors, budget, price=0, *, active=None, allowed=None):
    """Price each observation in expected decision units. A refusal carries no likelihood."""
    n = len(losses)
    need(type(budget) is int and 0 <= budget <= 4 and type(price) in (float, int)
         and isfinite(price) and price >= 0, "Invalid measurement limits.")
    need(1 <= n <= 64 and 1 <= len(losses[0]) <= 64 and
         all(len(r) == len(losses[0]) and all(type(v) is int and v >= 0 for v in r) for r in losses),
         "Invalid decision costs.")
    need(len(sensors) <= 12 and all(len(s) == n and all(type(x) is int and x in (0, 1) for x in s)
                                     for s in sensors), "Only binary measurements are registered.")
    pool = tuple(range(len(sensors))) if allowed is None else tuple(allowed)
    current = tuple(range(n)) if active is None else tuple(active)
    need(current and set(current) <= set(range(n)) and set(pool) <= set(range(len(sensors)))
         and len(set(current)) == len(current) and len(set(pool)) == len(pool), "Unknown or repeated alternative.")

    @lru_cache(None)
    def visit(group, left):
        totals = [sum(losses[i][k] for i in group) for k in range(len(losses[0]))]
        best = min(totals)
        result = dict(stop=totals.index(best), total=best, states=list(group), reason="resolved")
        if not left:
            result["reason"] = "budget"
            return result
        if best == sum(min(losses[i]) for i in group):
            return result
        rejected = []
        result["reason"] = "no useful measurement"
        for q in pool:
            bins = [tuple(i for i in group if sensors[q][i] == b) for b in (0, 1)]
            if not all(bins):
                continue
            # A previously asked question is constant in every descendant. Never ask it again.
            branches = [visit(g, left-1) for g in bins]
            value = sum(t["total"] for t in branches) + price*len(group)
            rejected.append(dict(sensor=q, net_gain=(best-value)/len(group)))
            if value < result["total"]:
                result = dict(sensor=q, branches=branches, total=value, states=list(group),
                              net_gain=(best-value)/len(group), without=totals.index(best))
        result["offers"] = rejected
        return result

    policy = visit(current, budget)
    return dict(policy=policy, states_considered=visit.cache_info().currsize,
                seal=digest([losses, sensors, budget, price, current, pool, policy]))


def investigate(losses, sensors, read, log, budget=3, price=0, *, frozen=None):
    active, allowed = tuple(range(len(losses))), tuple(range(len(sensors)))
    decision = frozen or design(losses, sensors, budget, price)
    root = decision["seal"]
    need(root == digest([losses, sensors, budget, price, active, allowed, decision["policy"]]),
         "Policy changed after registration.")
    tree = decision["policy"]
    history = []
    while "sensor" in tree:
        q = tree["sensor"]
        need(q in allowed and len(history) < budget, "Exhausted or repeated measurement.")
        choices = [min(range(len(losses[i])), key=losses[i].__getitem__) for i in active]
        question = dict(test=q, alternatives=list(active), predictions=[sensors[q][i] for i in active],
                        rival_plans=choices, question=f"Can reading {q+1} change the choice among "
                        f"{len(set(choices))} preferred plans?", net_gain=tree["net_gain"],
                        authorized_by=decision["seal"])
        log(question)
        answer = read(q)
        need(answer is None or (type(answer) is int and answer in (0, 1)), "Invalid result.")
        allowed = tuple(k for k in allowed if k != q)
        if answer is None:
            decision = design(losses, sensors, budget-len(history)-1, price, active=active, allowed=allowed)
            tree = decision["policy"]
        else:
            tree = tree["branches"][answer]
            active = tuple(i for i in active if sensors[q][i] == answer)
        need(active and tuple(tree["states"]) == active, "Observed evidence conflicts with predictions.")
        history.append(dict(question=question, observed=answer, remaining=list(active)))
    return dict(seal=root, plan=tree["stop"], reason=tree["reason"], history=history, calls=len(history))


def references(losses, sensors, budget=3):
    """Full cost summed over the equiprobable states, with expectation over random triples."""
    states = tuple(range(len(losses)))
    def leaf(g):
        return min(sum(losses[i][k] for i in g) for k in range(len(losses[0])))
    def split(g, q):
        return [tuple(i for i in g if sensors[q][i] == b) for b in (0, 1)]
    def fixed(questions):
        groups = [states]
        for q in questions:
            groups = [part for g in groups for part in split(g, q) if part]
        return sum(leaf(g) for g in groups)
    def greedy(g, left, strategy):
        if not left or len(g) <= 1:
            return leaf(g)
        available = [split(g, q) for q in range(len(sensors))]
        choices = [v for v in available if all(v)]
        if not choices:
            return leaf(g)
        best = min(choices, key=(lambda x: abs(len(x[0])-len(x[1]))) if strategy == "entropy"
                   else (lambda x: sum(leaf(part) for part in x)))
        return sum(greedy(part, left-1, strategy) for part in best)
    triples = [fixed(c) for c in combinations(range(len(sensors)), budget)]
    return dict(none=leaf(states), fixed=triples[0], random=sum(triples)/len(triples), best_fixed=min(triples),
                entropy=greedy(states, budget, "entropy"), myopic=greedy(states, budget, "myopic"),
                perfect=sum(map(min, losses)))


class Inquiry(Project):
    experiment: str = Field("", max_length=200000, description="Optional JSON with worlds, plans and binary sensors.")
    outcome: int = Field(0, ge=0, le=31, description="World held by the observation channel for this exercise.")
    price: float = Field(0, ge=0, le=100000)
    budget: int = Field(3, ge=0, le=4)


def run(args):
    case = contract.loads(args.experiment) if args.experiment else contract.loads(
        (Path(__file__).resolve().parents[2]/"verification"/"p3"/"example.json").read_bytes())
    need(type(case) is dict and set(case) == {"worlds", "plans", "sensors"}, "Expected a service experiment.")
    matrix = costs(case["worlds"], case["plans"])
    need(args.outcome < len(matrix), "Unknown outcome.")
    readings = case["sensors"]
    with closing(Journal(args.project)) as j:
        j.begin("investigation", task=digest(case), budget=args.budget, price=args.price)
        result = investigate(matrix, readings, lambda q: readings[q][args.outcome],
                             lambda q: j.event("measurement-sealed", **q), args.budget, args.price)
        report = dict(type="investigation", state="measured", target="Choose measurements",
                      experiment=case, evidence=result, selected=case["plans"][result["plan"]],
                      cost=matrix[args.outcome][result["plan"]], actual=args.outcome)
        j.event("comparison", decision=result["plan"], cost=report["cost"])
        with j.commit(report):
            pass
    return Result(summary=f"Used {result['calls']} measurements. Selected plan {result['plan']+1}.",
                  data=report, sources=[digest(case)],
                  limitations=["Finite equiprobable scenarios and deterministic measurements."])


SKILLS = [Skill("eic.investigate", "Choose measurements", "Ask questions only when their answers can "
                "reduce decision loss.", ["Discover", "Invent"], Inquiry, run, persistent=True)]
