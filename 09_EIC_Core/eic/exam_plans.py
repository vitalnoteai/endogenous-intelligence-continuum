"""Boxes 6, 7 and 15 for an outside exam: one packet and one saved LLM reply in, one whole plan out.

  read the packet, find the problem, ground the signals (exam_models.py) -> check the LLM's plan against permissions,
  limits, delays and test noise -> compile the rivals -> EIC's answer and the LLM's, by the Reasoner -> grow a plan
  with the Planner, moment by moment (exam_tree.py) -> play it, the LLM's plan and doing nothing in every rival ->
  keep the LLM's plan unless another is clearly better (margin set by the Regulator)

The reply is data: it is checked, and it can lean the odds but never carry a move the packet does not permit.
Nothing here depends on the clock, so the same packet always gets the same plan.
"""
import math

import numpy as np

from .exam import IDLE, number
from .exam_models import TRUST, Account, Case
from .exam_tree import CLEAR, Loop, Stage, condition, node
from .planner import weigh
from .regulator import Regulator

MARGIN = 0.1          # share of the loss at stake that another plan must save before the LLM's plan is changed
CLOSE = 1.6           # a limit nearer to healthy than this would be passed by noise alone 1 time in 20
SPAN80 = 1.2816       # half of an 80% range, in standard deviations
OVER = 30             # the longest window a condition may look back over


# --- check the LLM's answer --------------------------------------------------------------------------------
def read_plan(case, plan, notes):
    """Its nodes with every unreadable or unpermitted piece made harmless, or None."""
    rows = plan.get("nodes") if isinstance(plan, dict) else None
    if not isinstance(rows, list) or not 0 < len(rows) <= 1000:
        return None
    rows = [r for r in rows if isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"] not in ("", "end")]
    ids = [r["id"] for r in rows]
    if not rows or len(set(ids)) < len(ids):
        return None
    out = []
    for r in rows:
        move, wait = r.get("move"), number(r.get("wait"), 0)
        if move != "wait" and not (isinstance(move, str) and (move in case.moves or move in case.tests)):
            notes.append("a move that is not permitted or not offered was removed")
            move = "wait"
        test = r.get("if")
        then, other = (t if isinstance(t, str) and (t in ids or t == "end") else "end" for t in (r.get("then"), r.get("else")))
        if test is not None:
            test = _condition(case, test)
            if test is None:
                notes.append("a condition that cannot be read was treated as false")
                then = other
        out.append(node(r["id"], move, min(wait or 0, case.horizon), test, then, other))
    return out


def _condition(case, test):
    if not isinstance(test, dict) or not isinstance(test.get("signal"), str):
        return None
    over, value = number(test.get("over"), 1), number(test.get("value"))
    if (test["signal"] not in case.seen and test["signal"] not in case.tests or test.get("stat") not in ("last", "mean", "change")
            or test.get("op") not in ("<", ">") or over is None or value is None):
        return None
    return condition(test["signal"], test["stat"], min(over, OVER), test["op"], value)


def legal(case, nodes, notes):
    """The same plan with no path over a limit. A node reached with different budgets left is copied, and a move
    past its limit, or a lasting one already made, becomes a wait."""
    table, names, out, queue = {n["id"]: n for n in nodes}, {}, [], [(nodes[0]["id"], frozenset(), 0, 0)]

    def name(state):
        if state[0] == "end":
            return "end"
        if state not in names:
            taken = names.values()
            names[state] = state[0] if state[0] not in taken else next(
                t for i in range(2, 10**6) if (t := f"{state[0]}_{i}") not in taken and t not in table)
            queue.append(state)
        return names[state]
    first = queue.pop()
    name(first)
    while queue and len(out) < case.max_nodes:
        key, made, moves, tests = queue.pop(0)
        n = dict(table[key])
        label = names[(key, made, moves, tests)]
        if n["move"] in case.moves:
            if moves >= case.max_moves or n["move"] in made:
                notes.append("a move past the limit, or already made, was removed")
                n["move"] = "wait"
            else:
                moves += 1
                made |= {n["move"]} if case.moves[n["move"]]["lasts"] == math.inf else set()
        elif n["move"] in case.tests:
            if tests >= case.max_tests:
                notes.append("a test past the limit was removed")
                n["move"] = "wait"
            else:
                tests += 1
        n.update(id=label, then=name((n["then"], made, moves, tests)), **{"else": name((n["else"], made, moves, tests))})
        out.append(n)
    kept = {n["id"] for n in out}
    if queue:
        notes.append("the plan was too long and was cut")
    place = {n["id"]: i for i, n in enumerate(out)}
    for i, n in enumerate(out):
        for way in ("then", "else"):
            if n[way] not in kept:
                n[way] = "end"
            elif place[n[way]] <= i:
                n["wait"] = max(n["wait"], 1)              # a loop that takes no time would never end
        n["wait"] = min(n["wait"], case.horizon)
    return out or [dict(IDLE)]


def timed(case, nodes, notes):
    """Waits long enough for what they wait for, and test limits outside the healthy test's own noise."""
    table = {n["id"]: n for n in nodes}
    for n in nodes:
        if n["move"] in case.tests:
            _await(case, table, n, notes)
        test = n["if"]
        if test and n["move"] in case.moves and test["signal"] in case.seen:
            need = case.moves[n["move"]]["ticks"] + case.delay[test["signal"]]
            if n["wait"] < need:
                notes.append("a check came before the move could work, so it waits longer")
                n["wait"] = need
        if test and test["signal"] in case.tests and test["stat"] != "change":
            t = case.tests[test["signal"]]
            if t["healthy"] is not None and t["noise"]:
                off = test["value"] - t["healthy"]
                if abs(off) < CLOSE * t["noise"]:
                    side = math.copysign(1, off) if off else (1 if test["op"] == ">" else -1)
                    test["value"] = t["healthy"] + side * CLEAR * t["noise"]
                    notes.append("a test limit lay inside healthy noise and was moved out")
    return nodes


def _await(case, table, start, notes):
    """Raise the wait of any node that reads this test before it can have finished."""
    ticks, shortest, queue = case.tests[start["move"]]["after"], {}, [(start["id"], 0)]
    while queue:
        key, gone = queue.pop(0)
        n = table[key]
        if n["if"] and n["if"]["signal"] == start["move"] and gone + n["wait"] < ticks:
            notes.append("a test was read before it finished, so the plan waits longer")
            n["wait"] = ticks - gone
        gone += n["wait"]
        if gone < ticks and gone < shortest.get(key, math.inf):
            shortest[key] = gone
            queue += [(t, gone) for t in (n["then"], n["else"]) if t != "end"]


def read_chances(case, reply):
    """{part or "none": chance} adding to 1, or None."""
    rows, out = reply.get("suspects"), {}
    for r in rows if isinstance(rows, list) and len(rows) <= 1000 else ():
        part, chance = (r.get("part"), number(r.get("chance"), 0)) if isinstance(r, dict) else (None, None)
        if isinstance(part, str) and (part in case.parts or part == "none") and chance is not None:
            out[part] = out.get(part, 0.0) + min(chance, 1.0)
    total = sum(out.values())
    return {k: v / total for k, v in out.items()} if total > 0 else None


def leanings(case, nodes):
    """What the plan implies: a weight for each move (less for one kept in reserve), and what each test would show."""
    table, weight, claims = {n["id"]: n for n in nodes}, {}, {}

    def firsts(key, seen=()):
        if key == "end" or key in seen:
            return set()
        n = table[key]
        return {n["move"]} if n["move"] in case.moves else firsts(n["then"], (*seen, key)) | firsts(n["else"], (*seen, key))
    queue, met = [(nodes[0]["id"], 1.0)], set()
    while queue:
        key, w = queue.pop(0)
        if key == "end" or key in met:
            continue
        met.add(key)
        n, test = table[key], table[key]["if"]
        if n["move"] in case.moves:
            weight[n["move"]] = max(weight.get(n["move"], 0.0), w)
            w /= 2
        if test and test["signal"] in case.tests and test["stat"] != "change" and test["signal"] not in claims:
            healthy = case.tests[test["signal"]]["healthy"]
            if healthy is not None and healthy != test["value"]:
                odd = ">" if healthy < test["value"] else "<"
                points = firsts(n["then"] if test["op"] == odd else n["else"])
                if points:
                    claims[test["signal"]] = odd, test["value"], tuple(sorted(points))
        queue += [(n["then"], w), (n["else"], w)]
    return weight, claims


# --- decide ------------------------------------------------------------------------------------------------
def settings(case, account, answers):
    tests = [case.offers[t]["ticks"] for t in case.tests]
    lead = min(tests, default=0) + min((case.moves[k]["ticks"] for k in case.repairs), default=0)
    doubt = 1 - max((h.odds for a in answers for h in a.rivals), default=0.0)
    return Regulator({}).adjust(dict(ticks=0, cost=0, ticks_left=case.horizon, lead=lead, errors=[],
                                     reserve=account.reserve, reserve_trend=account.trend, doubt=doubt))


def hurried(nodes):
    """The same plan with nothing waited for in vain. The loop makes one move at a time; here a move can begin while
    another is on its way."""
    return [dict(n, wait=0) if n["if"] is None and n["then"] != "end" else n for n in nodes]


def decide(packet, reply, ontology):
    """(answer, reasons)."""
    case, notes = Case(packet), []
    reply = reply if isinstance(reply, dict) else {}
    given = read_plan(case, reply.get("plan"), notes)
    theirs = legal(case, timed(case, given, notes), notes) if given else None
    chances = read_chances(case, reply)
    weight, claims = leanings(case, theirs) if theirs else ({}, {})
    account = Account(case, ontology, claims)
    loop = Loop(ontology, case, account, account.partner(chances, weight))
    loop.settings = tuned = settings(case, account, loop.answers(loop.start)[1])
    loop.start, answers = loop.answers(loop.start)
    models = loop.start.models[0]
    among = {r.cause: w for r, w in zip(*weigh(answers, models, account.brief, case.stake, account.readings, tuned))}
    stage = Stage(case, account, claims, models, np.array([among.get(m.cause, 0.0) for m in models]))
    options = [theirs or [dict(IDLE)]]
    grown = [plan for plan in (loop.grow(stage, theirs) if theirs else None, loop.grow(stage)) if plan]
    if not loop.thoughts:
        notes.append("the case is too large to grow a plan in time: only the reply is weighed")
    for own in [*grown, *map(hurried, grown), [dict(IDLE)]]:
        own = legal(case, own, notes)
        if own not in options:
            options.append(own)
    played = [stage.play(o) for o in options]
    # Without practice the Compiler knows better which way harm goes than how large it is. A mild forecast alone is
    # therefore no ground to drop or put off the LLM's moves: another plan must cut the harm, not just the price.
    fair = [i for i, p in enumerate(played) if i == 0 or not theirs or p[1] < played[0][1]]
    best = min(fair, key=lambda i: played[i][0])
    # Harm that no plan prevents says nothing about which is better, so the margin is a share of what plans differ by.
    margin = MARGIN * tuned.caution / tuned.pace * (max(p[0] for p in played) - played[best][0]) if theirs else 0.0
    pick = best if played[0][0] - played[best][0] > margin else 0
    if pick or not theirs:
        notes.append(f"{'the reply was changed' if theirs else 'no usable plan in the reply'}: expected loss "
                     f"{played[0][0]:.1f} as it stood, {played[pick][0]:.1f} now")
    if not any(n["move"] != "wait" for n in options[pick]):
        notes.append(f"doing nothing: no permitted plan is expected to save its cost ({account.problem.why})")
    return dict(suspects=suspects(case, 1 - among.get("none", 0.0), chances), plan=dict(nodes=options[pick]),
                prediction=prediction(case, reply, *played[pick][2:])), notes


def suspects(case, sick, chances):
    """The LLM's shares between parts stand, for nothing measured tells parts apart. "none" is what the Planner's view
    of both answers leaves to it."""
    none = 1 - sick
    if not case.parts:
        return [dict(part="none", chance=1.0)]
    named = {p: (chances or {}).get(p, 0.0) for p in case.parts}
    total = sum(named.values())
    out = {p: (1 - none) * (v / total if total > 0 else 1 / len(named)) for p, v in named.items()}
    out["none"] = 1 - sum(out.values())
    return [dict(part=p, chance=round(max(v, 0.0), 6)) for p, v in out.items()]


def prediction(case, reply, ends, weights):
    """The middle 80% of EIC's runs, pooled with the LLM's own range: agreeing narrows it, disagreeing widens it."""
    rng, noise = np.random.default_rng(0), case.noise[case.key] / math.sqrt(10)
    values, share = ends + noise * rng.standard_normal(len(ends)), weights / weights.sum()
    said = reply.get("prediction") if isinstance(reply.get("prediction"), dict) else {}
    low, high = number(said.get("low")), number(said.get("high"))
    if low is not None and high is not None and low <= high:
        spread = np.linspace(-2, 2, 41) * max((high - low) / (2 * SPAN80), noise)
        mass = np.exp(-0.5 * np.linspace(-2, 2, 41)**2)
        values = np.concatenate([values, (low + high) / 2 + spread])
        share = np.concatenate([(1 - TRUST) * share, TRUST * mass / mass.sum()])
    order = np.argsort(values)
    low, high = np.interp((0.1, 0.9), np.cumsum(share[order]) - share[order] / 2, values[order])
    return dict(low=float(low), high=float(max(high, low + noise)))
