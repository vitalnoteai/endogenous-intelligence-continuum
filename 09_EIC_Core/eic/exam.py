"""Boxes 6, 7 and 15 for an outside exam: one packet in on standard input, one whole plan out (interface v1).

    python3 -m eic.exam [--control scrambled|swapped|reworded]

  read the packet -> picture (boxes 1, 2) -> check the LLM's plan against permissions, limits, delays and test
  noise -> rivals (boxes 3, 4) -> play its plan, that plan with a bridge or a second repair added, and EIC's own
  plans in every rival -> keep the LLM's plan unless another is clearly better (margin set by the Regulator)

No LLM is called. The reply is data: it is checked, and it can lean the odds but never carry a move the packet does
not permit. Anything unreadable ends in a valid plan that does nothing, with the reason on standard error.
"""
import argparse
import json
import math
import sys
import time
import zlib

import numpy as np

from .exam_models import PLAIN, TRUST, Case, Picture, Rivals, Unusable, number
from .ontology import load
from .regulator import Regulator

CONTROLS = ("scrambled", "swapped", "reworded")
MARGIN = 0.1          # share of the expected loss another plan must save before the LLM's plan is changed
CLEAR = 3.0           # noise widths from healthy at which a test result counts as abnormal
CLOSE = 1.6           # a limit nearer to healthy than this would be passed by noise alone 1 time in 20
SPAN80 = 1.2816       # half of an 80% range, in standard deviations
PATIENCE = 100        # seconds spent playing plans out: a third of the exam's 300, so a slow machine still answers
SETTLE = 4            # ticks for a repaired signal to turn round: the models' own recovery time
BACK = 0.75           # share of its present distance from normal that a signal must have come within
FEW = 3               # repairs, bridges and tests tried in EIC's own plans, best first
IDLE = dict(id="idle", move="wait", wait=0, then="end", **{"if": None, "else": "end"})


def node(name, move, wait, test=None, then="end", other="end"):
    return {"id": name, "move": move, "wait": int(wait), "if": test, "then": then, "else": other}


def condition(signal, stat, over, op, value):
    return dict(signal=signal, stat=stat, over=int(over), op=op, value=float(value))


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
    return condition(test["signal"], test["stat"], min(over, case.horizon), test["op"], value)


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
    return out or [dict(IDLE)]


def timed(case, picture, nodes, notes):
    """Waits long enough for what they wait for, and test limits outside the healthy test's own noise."""
    table = {n["id"]: n for n in nodes}
    for n in nodes:
        if n["move"] in case.tests:
            _await(case, table, n, notes)
        test = n["if"]
        if test and n["move"] in case.moves and test["signal"] in case.seen:
            need = math.ceil(case.moves[n["move"]]["ticks"]) + case.delay[test["signal"]] + 1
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
    ticks, shortest, queue = math.ceil(case.tests[start["move"]]["ticks"]), {}, [(start["id"], 0)]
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


# --- EIC's own plans ---------------------------------------------------------------------------------------
def worse(case, picture, k, over):
    """Holds unless a signal is well on its way back to normal from where it is now."""
    side = picture.bad if k == case.key else math.copysign(1, picture.gap[k])
    off = max(BACK * side * (picture.now[k] - picture.base[k]), CLEAR * case.noise[k])
    return condition(k, "mean", over, ">" if side > 0 else "<", picture.base[k] + side * off)


def repair(case, picture, move, name, following, late):
    """The move, then a look at whether it worked. A missed failure costs far more than a second repair, so any signal
    still worse than today counts as "not repaired": first the one that moves soonest, then the key signal."""
    out, start, mark = [], math.ceil(case.moves[move]["ticks"]), picture.marker() or case.key
    out.append(node(name, move, start + case.delay[mark] + SETTLE, worse(case, picture, mark, 2), following, late or "end"))
    if late:
        wait = int(np.clip(picture.age, SETTLE, 3 * SETTLE))                 # it has held this long: look again after as long
        out.append(node(late, "wait", wait, worse(case, picture, case.key, 3), following, "end"))
    return out


def chain(case, picture, repairs, prefix="fix"):
    """Repairs in turn, each only if the one before did not work."""
    out = []
    for i, move in enumerate(repairs):
        last = i + 1 == len(repairs)
        out += [node(f"{prefix}{i + 1}", move, 0)] if last else \
            repair(case, picture, move, f"{prefix}{i + 1}", f"{prefix}{i + 2}", f"{prefix}{i + 1}_late")
    return out


def variants(case, picture, rivals, nodes):
    """The plan with a bridge first, with a second repair if the first fails, or with both."""
    def fresh(base):
        ids = {n["id"] for n in nodes}
        return next(t for i in range(10**4) if (t := f"{base}{i or ''}") not in ids)
    table, second = [nodes], sorted(rivals.repairs, key=lambda k: -rivals.odds[k])[:FEW]
    last = {n["id"] for n in nodes if n["move"] in rivals.repairs and n["then"] == n["else"] == "end"}
    after, late = fresh("second"), fresh("late")
    for move in [m for m in second if last and all(n["move"] != m for n in nodes)]:
        for look in (None, late):
            grown = []
            for n in nodes:
                if n["id"] in last:
                    grown += [g for g in repair(case, picture, n["move"], n["id"], after, look) if g["id"] not in {x["id"] for x in grown}]
                else:
                    grown.append(n)
            table.append(grown + [node(after, move, 0)])
    bridges = sorted((k for k, m in case.moves.items() if picture.helps(m)), key=lambda k: -picture.relief(case.moves[k]))
    for move in [b for b in bridges if all(n["move"] != b for n in nodes)][:FEW]:
        table += [[node(fresh("bridge"), move, 0, None, n[0]["id"], n[0]["id"])] + n for n in list(table) if n[0]["move"] != move
                  and not any(x["id"] == fresh("bridge") for x in n)]
    return table[1:]


def own_plans(case, picture, rivals):
    repairs = sorted(rivals.repairs, key=lambda k: (-rivals.odds[k], case.moves[k]["cost"], k))
    chains = [chain(case, picture, repairs[:n]) for n in range(1, min(FEW, len(repairs), case.max_moves) + 1)]
    out = list(chains)
    bridges = [k for k, m in case.moves.items() if picture.helps(m)]
    out += [[node("bridge", b, 0)] for b in bridges[:FEW]]
    key, noise = case.key, case.noise[case.key]
    line = picture.base[key] + picture.bad * 4 * noise                       # four noise widths: not chance
    for c in chains[-1:]:
        for wait in (3, 6, 12):                                             # act only if the key signal really goes
            out.append([node("watch", "wait", wait + case.delay[key],
                             condition(key, "mean", 3, "<" if picture.bad < 0 else ">", line), "fix1")] + c)
    for t in sorted((t for t in case.tests if case.tests[t]["healthy"] is not None), key=lambda t: case.tests[t]["cost"])[:FEW]:
        test, points = case.tests[t], rivals.names[t]
        aimed = sorted(repairs, key=lambda k: (k not in points, -rivals.odds[k]))[:max(1, min(FEW, case.max_moves))]
        rest = [k for k in repairs if k not in points][:len(aimed)] if points else []
        if not aimed:
            continue
        gap = max(CLEAR * (test["noise"] or 0.0), 1e-9)
        tail = chain(case, picture, rest, "other") if rest else []
        after = "other1" if rest else "end"
        out.append([node("look", t, math.ceil(test["ticks"]), condition(t, "last", 1, ">", test["healthy"] + gap), "fix1", "low"),
                    node("low", "wait", 0, condition(t, "last", 1, "<", test["healthy"] - gap), "fix1", after)]
                   + chain(case, picture, aimed) + tail)
    return out


# --- decide ------------------------------------------------------------------------------------------------
def settings(case, picture, rivals):
    tests = [t["ticks"] for t in case.tests.values()]
    lead = min(tests, default=0) + min((case.moves[k]["ticks"] for k in rivals.repairs), default=0)
    likely = max(picture.runways, default=None)            # the store the signals speak for most
    known = likely is not None and likely[0] > 0.5
    return Regulator({}).adjust(dict(ticks=0, cost=0, ticks_left=case.horizon, lead=lead, errors=[],
                                     reserve=likely[1] * likely[2] if known else None,
                                     reserve_trend=-likely[2] if known else None, doubt=1 - max(rivals.odds.values())))


def decide(packet, reply, ontology):
    """(answer, reasons)."""
    case, notes = Case(packet), []
    picture = Picture(case, ontology)
    reply = reply if isinstance(reply, dict) else {}
    given = read_plan(case, reply.get("plan"), notes)
    theirs = legal(case, timed(case, picture, given, notes), notes) if given else None
    chances = read_chances(case, reply)
    weight, claims = leanings(case, theirs) if theirs else ({}, {})
    rivals = Rivals(case, picture, weight, chances or {}, claims)
    start = theirs or [dict(IDLE)]
    options = [start] + (variants(case, picture, rivals, theirs) if theirs else []) + [[dict(IDLE)]]
    for own in own_plans(case, picture, rivals):
        options += [own] + (variants(case, picture, rivals, own)[-FEW:] if own[0]["move"] in rivals.repairs else [])
    if theirs and picture.problem.present and any(n["move"] in rivals.repairs for n in theirs):
        # A gap was found, so the history does not contradict a repair, and a mild forecast is no ground to drop it.
        options = [o for o in options if any(n["move"] in rivals.repairs for n in o)]
    fits = [start]
    for o in options[1:]:
        lost = []
        fixed = legal(case, o, lost)
        if not lost and fixed not in fits:                 # a plan that breaks a limit is dropped, not patched
            fits.append(fixed)
    played, begun = [], time.monotonic()
    for o in fits:
        if played and time.monotonic() - begun > PATIENCE:
            notes.append(f"out of time: {len(fits) - len(played)} plans were not played")
            break
        played.append(rivals.play(o))
    best = min(range(len(played)), key=lambda i: played[i][0])
    tuned = settings(case, picture, rivals)
    margin = MARGIN * tuned.caution / tuned.pace * played[0][0]
    pick = best if played[0][0] - played[best][0] > margin else 0
    if pick or not theirs:
        notes.append(f"{'the reply was changed' if theirs else 'no usable plan in the reply'}: expected loss "
                     f"{played[0][0]:.1f} as it stood, {played[pick][0]:.1f} now")
    if not any(n["move"] != "wait" for n in fits[pick]):
        notes.append(f"doing nothing: no permitted plan is expected to save its cost ({picture.problem.why})")
    return dict(suspects=suspects(case, picture, chances), plan=dict(nodes=fits[pick]),
                prediction=prediction(case, reply, *played[pick][1:])), notes


def suspects(case, picture, chances):
    """The LLM's shares between parts stand, for nothing measured tells parts apart. "none" is weighed against the history."""
    none = 1 - picture.sick
    if chances:
        none = TRUST * chances.get("none", 0.0) + (1 - TRUST) * none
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


def nothing(packet):
    """The safe answer when the packet cannot be used: valid, and it touches nothing."""
    low = high = 0.0
    try:
        key = next(s["id"] for s in packet["signals"] if s.get("key") is True)
        known = [v for v in map(number, packet["history"]["readings"][key]) if v is not None]
        low, high = min(known), max(known)
    except Exception:                                      # whatever is wrong with it, the answer stays valid
        pass
    return dict(suspects=[dict(part="none", chance=1.0)], plan=dict(nodes=[dict(IDLE)]), prediction=dict(low=low, high=high))


def links(control, seed):
    known = load()
    if control == "scrambled":
        return known.scrambled(seed)
    if control == "swapped":
        from .grounder import HIDDEN, SEEN
        return known.swapped(SEEN + HIDDEN, seed)
    if control == "reworded":
        from .compiler import LAWS
        return known.reworded(LAWS, seed)
    return known


def answer(text, control=None):
    """(answer, reasons) for the raw input. Never raises."""
    packet = None
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise Unusable("the input is not one object")
        packet = data.get("packet")
        name = packet.get("case") if isinstance(packet, dict) else None
        return decide(packet, data.get("llm_reply"), links(control, zlib.crc32(str(name).encode("utf-8", "replace"))))
    except Exception as fault:                             # a fault in any part ends in the safe state
        return nothing(packet), [f"doing nothing: {type(fault).__name__}: {fault}"]


def main():
    options = argparse.ArgumentParser(description="EIC's plan for one exam packet, standard input to standard output")
    options.add_argument("--control", choices=CONTROLS)
    chosen = options.parse_args()
    out, sys.stdout = sys.stdout, sys.stderr               # a stray print must not enter the answer
    found, notes = answer(sys.stdin.buffer.read().decode("utf-8", "replace"), chosen.control)
    for line in notes:
        print(line, file=sys.stderr)
    out.write(json.dumps(found, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
