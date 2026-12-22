"""The clinical picture: the state of the whole system as the proof shows it. Between boxes 3 and 4 of the flow map.

A signal is not the state (A03), and output in range is not health (A08): a system can hold its function by working harder
while its store runs down. So the state behind the signals is estimated first, over every rival account, each by its
odds. Then UBSRL says what kind of state it is, by its own rules (07_Workspace/translator/predicates.tsv):

  P001 viable                P002 compensated        P003 strained compensation     P004 decompensated
  P005 reserve adequate      P009 recovered          P010 looks normal, not shown well

Each comes out true, false or unknown, with the chance behind it. This file only measures the facts those rules ask for.
What a fact means is taken from the BCSO record of its class, named beside it. Nothing here names a cause.

Unknown stays unknown (A12). A fact that cannot be measured is left out, and UBSRL then answers unknown where it matters.
"""
import csv

import numpy as np

from .compiler import UNKNOWN
from .contracts import Course, Picture
from .equations import CAPACITY, POOL, RESERVE
from .reasoner import weigh_proof
from . import reserve  # noqa: F401  puts the repository's translator on the path
from translator.logic import FALSE, TRUE, UNKNOWN as OPEN, parse
import translator

FUNCTION, EFFORT, DYSFUNCTION = "BCSO:0025", "BCSO:0042", "BCSO:0078"
STABLE, WORSE = "BCSO:0156", "BCSO:0155"
VIABLE, COMPENSATED, STRAINED, DECOMPENSATED, ADEQUATE, RECOVERED, APPARENT = \
    "P001", "P002", "P003", "P004", "P005", "P009", "P010"
STATES = (VIABLE, COMPENSATED, STRAINED, DECOMPENSATED, ADEQUATE, RECOVERED, APPARENT)
NAMES = {VIABLE: "viable", COMPENSATED: "compensated", STRAINED: "strained", DECOMPENSATED: "decompensated",
         ADEQUATE: "reserve adequate", RECOVERED: "recovered", APPARENT: "looks normal but not shown well",
         STABLE: "stable", WORSE: "getting worse"}

HOLD = 3               # ticks a state has to last before it is said to hold
MET = 0.1              # share of the need that may go unmet with function still in its target range
LOST = 0.5             # share unmet at which a critical failure is under way
RAISED = 0.05          # effort this share above rest is a system working harder
FLOOR = 0.25           # reserve below this share of what it is at rest is low
FULL = 0.9             # a store or a reach of effort above this share of its size is taken as whole
SURE = 0.8             # chance at which a state is called true; one less this, false


def _rules():
    with open(translator.__path__[0] + "/predicates.tsv", encoding="utf-8") as f:
        return {r["id"]: parse(r["require"]) for r in csv.DictReader(f, delimiter="\t")}


_RULES = _rules()


def judge(name, facts):
    """One UBSRL rule over many draws at once: (shown true, shown false), arrays. The same four-valued logic as
    translator.logic.evaluate, which it is tested against."""
    size = next(np.shape(v) for v in facts.values() if v is not None)

    def read(key):
        if key in _RULES:
            return judge(key, facts)
        v = facts.get(key)
        if v is None:
            return np.zeros(size, bool), np.zeros(size, bool)
        v = np.broadcast_to(v, size)
        return v, ~v
    stack = []
    for op, key in _RULES[name]:
        if op == "read":
            stack.append(read(key))
        elif op == "not":
            stack.append(stack.pop()[::-1])
        elif op == "known":
            yes, no = stack.pop()
            stack.append((yes & ~no, ~(yes & ~no)))
        else:
            (a, b), (c, d) = stack.pop(), stack.pop()
            stack.append((a & c, b | d) if op == "and" else (a | c, b & d))
    return stack[0]


def _lasts(holds):
    """Does it hold at this tick and the next ones?"""
    out = holds.copy()
    for k in range(1, min(HOLD, holds.shape[1])):
        out[:, :-k] &= holds[:, k:]
    return out


def facts(c):
    """What UBSRL's rules ask, measured on a course: {fact: [draw, tick]}."""
    lack, effort, pool, spare = 1 - c.parts[FUNCTION], c.parts[EFFORT], c.parts[POOL], c.parts[RESERVE]
    reach = c.parts[CAPACITY] / np.maximum(pool, 1e-9)                # what effort can rise to
    rest = (reach / np.maximum(c.whole, 1e-9)).max(axis=1, keepdims=True) - 1
    after = lambda x: np.concatenate([x[:, 1:], x[:, -1:]], axis=1)
    before = lambda x: np.concatenate([x[:, :1], x[:, :-1]], axis=1)
    falling = np.concatenate([np.diff(pool, axis=1), np.diff(pool[:, -2:], axis=1)], axis=1) < -1e-3
    fine, working, low = lack < MET, effort > 1 + RAISED, spare < FLOOR * rest
    out = dict(
        within_envelope=fine,                                          # BCSO:0020
        invariants=np.ones(lack.shape, bool),                          # hard limits stop EIC elsewhere before this is asked
        critical_resources=spare > 0, uncontained_failure=lack > LOST,
        function_within_target=fine,
        deficit_persists=c.ill | (pool < FULL),                        # BCSO:0078 or BCSO:0057
        internal_compensation=working,                                 # BCSO:0065. The effort is inferred from all signals together
        external_support=c.supported, counts_external=np.zeros(lack.shape, bool),
        named_effort_above_baseline=working,
        reserve_below_floor=low, burden_above_ceiling=c.whole < FULL,  # BCSO:0069
        adverse_trend=falling | (after(spare) < spare - 1e-3),         # BCSO:0223
        saturated=effort > 0.97 * reach, exhausted=pool < 0.1, insufficient=~fine, compensation_failed=~fine & ~after(working),
        required_function_lost=~fine,
        reserve_magnitude=~low, accessibility=np.ones(lack.shape, bool), topology=np.ones(lack.shape, bool),       # one store
        mobilization_time=np.ones(lack.shape, bool),                   # it answers within the lag the Compiler fitted
        replenishment=~falling, reserve_horizon=_lasts(~low),
        criteria=fine, viable_throughout=_lasts(fine & (spare > 0)),
        sustainable_compensation=~working, acceptable_burden=(c.whole >= FULL) & ~c.supported,
        acceptable_deficit=(pool >= FULL) & ~c.ill,
        critical_closed_with_provenance=~c.supported, deadline_breached=np.zeros(lack.shape, bool), escalation_recorded=None,
        safety=np.ones(lack.shape, bool), robustness=np.broadcast_to(~c.gives_way[:, None], lack.shape),
        normalized=fine)
    viable, held = judge(VIABLE, out)[0], judge(COMPENSATED, out)[0]
    out.update(previous_viable=before(viable), previous_compensated=before(held))
    out["_worse"] = falling | ~fine
    return out


def states(course, names=(*STATES, STABLE, WORSE)):
    """{state: (shown true, shown false)}, each [draw, tick]. Two more come from the BCSO records alone: BCSO:0156, worsening has
    ceased and the vital variables are in range, for a time; and BCSO:0155, its opposite."""
    known = facts(course)
    out = {name: judge(name, known) for name in STATES if name in names}
    if DECOMPENSATED in names:                      # the rule names the moment. The state lasts until the system is viable again
        lost, viable = out[DECOMPENSATED][0].copy(), judge(VIABLE, known)[0]
        for t in range(1, lost.shape[1]):
            lost[:, t] |= lost[:, t - 1] & ~viable[:, t]
        out[DECOMPENSATED] = lost, ~lost
    if STABLE in names:
        stable = _lasts(~known["_worse"] & known["critical_resources"])
        out[STABLE] = stable, ~stable
    if WORSE in names:
        out[WORSE] = known["_worse"], ~known["_worse"]
    return out


def paint(models, grounding, readings):
    """The Picture now. None if no model can say anything."""
    odds = weigh_proof(models, readings)
    seen = [(m, odds.get(m.cause, 0.0)) for m in models if odds.get(m.cause, 0.0) > 1e-3 and m.cause != UNKNOWN]
    if not seen or not readings:
        return None
    now = readings[-1].tick
    runs = [m.course(((),), HOLD + 1, past=True)[0] for m, _ in seen]
    weight = np.concatenate([np.full(len(r.ill), w / len(r.ill)) for r, (_, w) in zip(runs, seen)])
    total, doubt = weight.sum(), odds.get(UNKNOWN, 0.0)
    join = lambda get: np.concatenate([get(r) for r in runs])
    course = Course({k: join(lambda r: r.parts[k]) for k in runs[0].parts}, join(lambda r: r.ill), join(lambda r: r.whole),
                    join(lambda r: r.supported), join(lambda r: r.gives_way))
    chance, said, since = {}, {}, {}
    for name, (yes, no) in states(course).items():
        # What the unknown cause takes is neither shown true nor shown false.
        shown, against = (weight @ v / total * (1 - doubt) for v in (yes[:, :now + 1], no[:, :now + 1]))
        chance[name] = float(shown[now])
        said[name] = TRUE if shown[now] >= SURE else FALSE if against[now] >= SURE else OPEN
        if said[name] == TRUE:
            since[name] = next(t for t in range(now + 1) if (shown[t:] >= SURE).all())
    noise = {s: float(x.relative) for s, x in seen[0][0]._case.signals.items()}
    unknown = [s for s, r in grounding.roles.items() if r.role is None or r.sure < 0.5] + [k for k, v in said.items() if v == OPEN]
    return Picture(now, {k: _spread(v[:, now], weight) for k, v in course.parts.items()},
                   {k: _spread(v[:, -1], weight) for k, v in course.parts.items()}, HOLD, chance, said, since,
                   {s: (r.role, r.sure, noise.get(s)) for s, r in grounding.roles.items() if r.role}, tuple(unknown))


def _spread(values, weight):
    order = np.argsort(values, kind="stable")
    at = np.cumsum(weight[order]) / weight.sum()
    return tuple(float(values[order][min(np.searchsorted(at, p), len(at) - 1)]) for p in (0.05, 0.5, 0.95))


def in_words(picture):
    """For the person and the record."""
    said = {word: [NAMES[k] + (f" since tick {picture.since[k]}" if k in picture.since and picture.since[k] else "") for k, v in picture.said.items() if v == word] for word in (TRUE, FALSE, OPEN)}
    return "; ".join(f"{word}: {', '.join(names)}" for word, names in said.items() if names)

