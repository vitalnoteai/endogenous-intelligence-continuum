"""Box 10 of the flow map, the cause finder (stage 4).

  right, and for the right reason? (`_right`, `_earned`) -> could it just be chance?
  (`_near_miss`, then the same case replayed unchanged) -> replay the steps, back to the start
  (`_fixes`) -> check each part three separate ways -> do the checkers share mistakes? then
  swap one -> what was wrong: role, equation, choice, clash, or cannot tell (None).

The three ways, for each part:
  record    was the better output live in the part's own record?     (no replay)
  replace   does putting it in make the result right, every time?   (replay)
  remove    with the suspect taken out and nothing put in, does the same move still fail the same way?
            If so the suspect is cleared.
Record and replace share a source, the part's own list of alternatives, so their agreement is
not proof. `remove` does not use that list, so it is run before any part is blamed.

`steps` is a sequence of {"part", "input", "output"}, part being the module's name. `rerun(part,
replacement)` replays the case from that part's step and returns the new Outcome, or None if it
cannot. It should draw fresh noise each time; if it cannot, chance is judged by `_near_miss` only.
Outcome.actual and .untreated are {"signals": {name: value}, "result", "harm"} or just
{name: value}. `harm` is the score. Without it, no longer acting is never counted as a fix.

Faults: no outcome, no prediction to judge, an unrecorded part or an unusable replay all give
part None with the reason in the evidence.
"""
from copy import copy
from dataclasses import is_dataclass, replace
from itertools import combinations
from math import isfinite, log

from scipy.stats import chi2

from .contracts import Answer, Fault, Plan, Reading, Role

FAULTS = dict(grounder="role", compiler="equation", planner="choice")
ORDER = ("grounder", "compiler", "reasoner", "planner")
REPEATS = 3        # three right against three wrong is the least that one-sided chance gives at most 1 time in 20
MAX_SWAPS = 24     # alternatives tried per part; the evidence says when some were left untried
LIVE = 0.05        # an alternative the part itself gave less than this was not live
RANGE_Z = 1.645    # a forecast range is read as its central 90%, as boxes 3 and 7 use it
CHANCE = 0.05      # misses at least this likely under a true forecast are put down to chance
FACTOR = log(3)    # odds of 3 to 1, the least that counts as evidence for one account over another


# --- reading an outcome -----------------------------------------------------------
def _number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x)


def _range(x):
    """A value or a (low, ..., high) range, as (low, high). None if unknown."""
    ends = (x[0], x[-1]) if isinstance(x, (tuple, list)) and x else (x, x)
    return ends if all(map(_number, ends)) else None


def _signals(facts):
    return (facts or {}).get("signals", facts or {}) or {}


def _bands(outcome):
    for name, band in (outcome.plan.prediction.get("signals") or {}).items():
        if _range(band):
            yield name, _range(band)


def _right(outcome):
    if outcome is None or outcome.happened is not True:
        return None
    return outcome.matched


def _judged(outcome):
    """For each forecast signal that was read: its value, the forecast's middle and its spread."""
    for name, (low, high) in _bands(outcome):
        seen = _signals(outcome.actual).get(name)
        if _number(seen):
            yield name, seen, (low + high) / 2, max((high - low) / 2 / RANGE_Z, 1e-9 * (1 + abs(seen)))


def _earned(outcome):
    """Did the result need the move? Weighs what was forecast against what was expected without it.

    False when doing nothing explains the signals at least as well. None when they cannot tell.
    """
    gain, told = 0.0, False
    for name, seen, middle, spread in _judged(outcome):
        without = _range(_signals(outcome.untreated).get(name))
        if without:
            told = True
            low, high = without
            wide = (high - low) / 2 / RANGE_Z or spread         # a bare value is as uncertain as the forecast
            gain += ((seen - (low + high) / 2) / wide) ** 2 / 2 + log(wide)
            gain -= ((seen - middle) / spread) ** 2 / 2 + log(spread)
    return None if not told or 0 < gain < FACTOR else gain > 0


def _harm(outcome):
    harm = (outcome.actual or {}).get("harm")
    return harm if _number(harm) else None


def _near_miss(outcome):
    """The forecast missed, but by no more than chance allows for this many signals."""
    off = [abs(seen - middle) / spread for _, seen, middle, spread in _judged(outcome)]
    return (outcome.plan.kind != "test" and bool(off) and max(off) > RANGE_Z
            and chi2.sf(sum(z * z for z in off), len(off)) >= CHANCE and _earned(outcome) is not False)


# --- the other outputs a part could have given, from its own record -----------------
def _with(thing, **changes):
    if is_dataclass(thing):
        return replace(thing, **changes)
    thing = copy(thing)
    for name, value in changes.items():
        setattr(thing, name, value)
    return thing


def _move(action):
    """What is done, whether it comes from a Plan or a Hypothesis's repair."""
    if isinstance(action, Plan):
        action = dict(move=action.move, arguments=action.arguments) if action.kind != "wait" else None
    return (action["move"], tuple(sorted((action.get("arguments") or {}).items()))) if action else None


def _find(kind, value):
    """Every object of one type inside a step's input, however it is nested."""
    if isinstance(value, dict):
        value = value.values()
    elif not isinstance(value, (tuple, list)):
        return [value] if isinstance(value, kind) else []
    return [hit for item in value for hit in _find(kind, item)]


def _swap_roles(output, _):
    roles, single = output.roles, []
    for name, role in roles.items():
        for other, odds in role.ranked:
            if other != role.role and odds > 0:
                single.append((odds, {name: other}))
    ranked = {name: dict(role.ranked) for name, role in roles.items()}
    for a, b in combinations(roles, 2):       # two signals taken for each other
        odds = min(ranked[a].get(roles[b].role, 0), ranked[b].get(roles[a].role, 0))
        if roles[a].role != roles[b].role and odds > 0:
            single.append((odds, {a: roles[b].role, b: roles[a].role}))
    for odds, change in sorted(single, key=lambda c: -c[0]):
        new = {n: Role(r, ranked[n].get(r, 0.0), roles[n].ranked) for n, r in change.items()}
        gone = {n: Role(None, 0.0, roles[n].ranked) for n in change}
        yield (f"{change}", odds >= LIVE, replace(output, roles={**roles, **new}, together=()),
               replace(output, roles={**roles, **gone}, together=()))


def _swap_leader(items):
    """Give each rival in turn the leader's odds and place."""
    items = sorted(items, key=lambda i: -i.odds)
    total = sum(i.odds for i in items) or 1
    for i in range(1, len(items)):
        rest = [_with(x, odds=items[i].odds) if x is items[0] else x for j, x in enumerate(items) if j != i]
        rest.sort(key=lambda x: -x.odds)
        left = sum(x.odds for x in items[1:])
        gone = [_with(x, odds=x.odds * total / left if left else total / (len(items) - 1)) for x in items[1:]]
        yield (f"{items[i].cause} over {items[0].cause}", items[i].odds / total >= LIVE,
               (_with(items[i], odds=items[0].odds), *rest), tuple(gone))


def _swap_models(output, _):
    yield from _swap_leader(output)


def _swap_answer(output, _):
    for name, live, new, gone in _swap_leader(output.rivals):
        yield name, live, replace(output, rivals=new), replace(output, rivals=gone)


def _swap_plan(output, given):
    """The moves the planner was offered. Live means: this is what its leading answer called for.

    A test that came out unexpected says nothing against choosing to test, so tests have no alternatives here.
    """
    if output.kind == "test":
        return
    promise = output.prediction
    wait = replace(output, kind="wait", move=None, arguments={}, reason="replay: nothing done",
                   prediction=dict(promise, cause=None, signals={}, result=None))
    seen = {_move(output)}
    for answer in sorted(_find(Answer, given), key=lambda a: a.source != "eic"):
        ordered = sorted(answer.rivals, key=lambda h: -h.odds)
        for h in ordered:
            if _move(h.repair) in seen:
                continue
            seen.add(_move(h.repair))
            plan = wait if h.repair is None else Plan("act", h.repair["move"], dict(h.repair.get("arguments") or {}),
                                                      "replay: a rival's repair", True, promise)
            yield (str(_move(h.repair)), h is ordered[0] and answer.source == "eic",
                   replace(plan, prediction=dict(promise, cause=h.cause, result=None,
                                                 signals=_promised(h, plan, given, promise))), wait)


def _promised(hypothesis, plan, given, promise):
    """What the rival's own model forecasts for its move. Without one, it is held to the first promise."""
    models = [m for m in _objects(given) if getattr(m, "cause", None) == hypothesis.cause]
    ticks = promise.get("horizon")
    if not models or not ticks:
        return promise.get("signals") or {}
    signals = max(models, key=lambda m: m.odds).forecast(tuple(_find(Reading, given)), plan, ticks).signals
    return {name: (float(v[-1][0]), float(v[-1][-1])) for name, v in signals.items() if v and _range(v[-1])}


def _objects(given):
    return [m for m in _find(object, given) if callable(getattr(m, "forecast", None))]


SWAPS = dict(grounder=_swap_roles, compiler=_swap_models, reasoner=_swap_answer, planner=_swap_plan)


# --- the box ----------------------------------------------------------------------------
def _latest(steps, outcome):
    """The last step of each part before the one that made the plan. The planner must be on record."""
    ends = [i for i, s in enumerate(steps) if s["part"] == "planner" and s["output"] == outcome.plan]
    return {s["part"]: s for s in steps[:ends[-1] + 1] if s["output"] is not None} if ends else {}


def explain(outcome, steps, rerun):
    evidence = []

    def fault(part, why, reason=None):
        return Fault(part, (*evidence, why), reason)

    if outcome is None or outcome.happened is not True:
        return fault(None, "the move is not known to have been carried out, so the result says nothing about the parts")
    if outcome.matched is None:
        return fault(None, "there is no judged result to explain")
    if outcome.matched:
        reason = _earned(outcome) if outcome.plan.kind == "act" else None
        if reason is False:
            return fault("chance", "right, but the same would have happened without the move: repeat it", False)
        return fault(None, "nothing to fix: right" + (", for the right reason" if reason else
                                                       ", but the reason could not be checked"), reason)

    if _near_miss(outcome):
        return fault("chance", "the miss is within what chance allows: repeat before blaming", False)
    record = _latest(steps, outcome)
    missing = [p for p in FAULTS if p not in record]
    if missing:
        return fault(None, f"no usable record of: {', '.join(missing)}", False)

    # The unchanged replay: is the failure still there when nothing is different?
    same = [rerun("grounder", record["grounder"]["output"]) for _ in range(REPEATS)]
    if any(_right(o) for o in same):
        return fault("chance", "the same case replayed unchanged came out right: repeat before blaming", False)
    if any(_right(o) is None for o in same):
        return fault(None, "the case could not be replayed", False)
    evidence.append(f"replayed unchanged {REPEATS} times: wrong each time")
    harms = [_harm(o) for o in (outcome, *same)]
    harms = harms if None not in harms else None

    def fixed(new):
        if not _right(new):
            return False
        harm = _harm(new) if harms else None
        if harm is None:
            return _earned(new) is not False and (new.plan.kind == "act" or outcome.plan.kind != "act")
        if harm < min(harms):
            return True
        return harm <= max(harms) and _earned(new) is not False and (
            new.plan.kind == "act" or outcome.plan.kind != "act")

    fixes, untried = {}, []
    for part in reversed([p for p in ORDER if p in record]):       # back to the start
        found, tried = [], 0
        for name, live, new, gone in SWAPS[part](record[part]["output"], record[part]["input"]):
            if tried == MAX_SWAPS:
                untried.append(part)
                break
            tried += 1
            results = []
            while len(results) < REPEATS and (not results or fixed(results[-1])):
                results.append(rerun(part, new))
            if not fixed(results[-1]):
                continue
            # Record and replace share the part's own list, so swap one of the checkers: take the suspect out.
            without = rerun(part, gone)
            # Another move failing in its own way says nothing. The same move failing the same way clears the suspect.
            if without is not None and without.matched is False and _move(without.plan) == _move(outcome.plan):
                evidence.append(f"{part}: {name} makes it right, but the failure stays with the suspect removed")
                continue
            found.append((live, _move(results[-1].plan)))
            evidence.append(f"{part}: {name} makes it right, {'live' if live else 'not live'} in its own record")
        if found:
            fixes[part] = found
        else:
            evidence.append(f"{part}: none of {tried} alternatives makes it right")
    if untried:
        evidence.append(f"alternatives left untried: {', '.join(untried)}")

    # A part that was handed the right answer and did not use it is at fault, and those before it are not.
    if any(live for live, _ in fixes.get("planner", ())):
        return fault("choice", "the planner was given the right answer and chose something else", False)
    models = sorted(record["compiler"]["output"], key=lambda m: -m.odds)
    if "reasoner" in fixes and models and _move(models[0].repair) in {m for _, m in fixes["reasoner"]} \
            and _move(models[0].repair) != _move(outcome.plan):
        return fault(None, "the weighing between compiler and planner went wrong, which has no name on the map", False)
    first = [p for p in ("grounder", "compiler") if p in fixes]
    if len(first) == 1:
        if set(untried) - set(first):
            return fault(None, "another part still has alternatives that were not tried", False)
        return fault(FAULTS[first[0]], f"only replacing the {first[0]}'s output puts it right", False)
    if first:
        moves = [{m for _, m in fixes[p]} for p in first]
        if not moves[0] & moves[1]:
            return fault("clash", "changing either the grounder or the compiler puts it right, in different ways: "
                                  "they do not fit together", False)
        live = [p for p in first if any(k for k, _ in fixes[p])]
        if len(live) == 1:
            return fault(FAULTS[live[0]], f"both can put it right, but only the {live[0]} had it live", False)
        return fault(None, "grounder and compiler can each put it right in the same way: cannot tell which", False)
    if fixes:
        return fault(None, "the planner followed what it was given; the fault lies before it, not found", False)
    return fault(None, "no single replacement puts it right", False)
