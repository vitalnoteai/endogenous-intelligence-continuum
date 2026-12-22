"""Box 7 of the flow map, Act and recheck (stage 3).

  permitted? -> seal the prediction -> act -> did it really happen? -> wait out the
  delay -> subtract what would have happened anyway -> compare predicted with actual

begin() does the first three steps, recheck() the rest, once per reading. Refused, not
started, not finished when due, or finished without effect on record: EIC stops and enters
the safe state (action.safe).
Every outcome is put to UBSRL P017: no response, a response the other way, a move that did not happen or a result nobody
expected calls for the diagnosis to be looked at again, and the same repair is then not made again on the old proof.
 A signal missing at the check stays unknown.
"""
from dataclasses import dataclass, field
import hashlib
import json
import math

from . import permissions, reserve  # noqa: F401  reserve puts the repository's translator on the path
from .contracts import Outcome, Plan, falls, pack
from .safe_state import SafeState
from translator.logic import evaluate

RANGE_Z = 1.645          # a forecast's (low, high) is read as its central 90% range
MISS = 0.10              # so this share of true predictions falls outside by chance
CHANCE = 0.05            # misses rarer than this under a true prediction count against it
AGAINST = -1.645         # mean shift, in units of its error, past which the signals went the other way from what was foretold
FACTOR = math.log(3)     # odds of 3 to 1, the usual least that counts as evidence for one account over another
REOPENS = "nonresponse | adverse_response | paradoxical_response | outside_window | implementation_failure | material_evidence"      # UBSRL P017


@dataclass
class Action:
    """One move under way. Only the sealed text is used afterwards, never the plan it was made from."""
    plan: Plan
    safe: SafeState
    stake: object
    seal: str = ""
    sealed: str = ""
    asked: int | None = None
    status: str = ""
    log: list = field(default_factory=list)       # {"order", "tick", "event", "hash"}: each hash covers the one before
    outcome: Outcome | None = None

    def note(self, event, tick, text=""):
        before = self.log[-1]["hash"] if self.log else ""
        order = len(self.log)
        body = json.dumps([before, order, tick, event, text], separators=(",", ":"))
        self.log.append(dict(order=order, tick=tick, event=event, hash=hashlib.sha256(body.encode()).hexdigest()))


def begin(plan, port, stake, approver, safe=None):
    """Start one move. `approver(plan)` answers True, False or None, and is asked only when a person is needed."""
    action = Action(plan, safe or SafeState(), stake)
    readings, brief = port.readings, port.brief()
    tick = readings[-1].tick if readings else 0

    def stop(status, reason):
        action.status = status
        action.note(status, tick, reason)
        action.safe.stop(reason, stake=stake, readings=port.readings, plan=plan)
        return action

    if action.safe.stopped:
        return stop("refused", "EIC is stopped and nobody has told it to go on")
    move = plan.move or permissions.WAIT
    person = plan.needs_person or permissions.needs_person(stake, brief, move)
    approved = approver(plan) if person else None
    permit = permissions.check(stake, brief, move, plan.arguments, readings, approved=approved)
    if not permit.ok:
        return stop("refused", f"{move} is not permitted: {permit.why}")
    if person and approved is not True:
        return stop("refused", f"a person is needed and has not said yes. {plan.reason}")
    try:
        action.sealed = pack(plan)
    except (TypeError, ValueError) as error:
        return stop("refused", f"the prediction cannot be sealed: {error}")
    action.seal = hashlib.sha256(action.sealed.encode()).hexdigest()
    action.note("sealed", tick, action.seal)
    action.asked = tick
    if plan.kind == permissions.WAIT:
        action.status = "started"
        action.note("waiting", tick)
        return action
    if hasattr(port, "seal"):                 # under a judge, the judge holds the seal too
        port.seal(action.sealed)
    status = port.request(plan.move, dict(plan.arguments), approved=approved is True)
    if status != "started":
        return stop(status, f"{plan.move} did not start: {status}")
    action.status, action.asked = status, port.readings[-1].tick if port.readings else 0    # a world in real time moved on
    action.note("asked", action.asked, status)
    return action


def recheck(action, port):
    """Call after every reading. None while the delay runs, then the Outcome."""
    if action.outcome or action.asked is None:
        return action.outcome
    plan = json.loads(action.sealed)
    since = [r for r in port.readings if r.tick > action.asked]
    now = since[-1].tick if since else action.asked
    result = None
    if plan["kind"] != permissions.WAIT:
        happened, result = _happened(plan, since, action, port.brief())
        if happened is not True:
            if happened is None and action.status == "started" and now < _due(plan, action, port.brief()):
                return None
            words = {False: "did not happen", None: "is overdue, and whether it happened is unknown"}[happened]
            action.note("not confirmed", now, words)
            action.safe.stop(f"{plan['move']} {words}", stake=action.stake, readings=port.readings, plan=action.plan)
            return _close(action, happened, None, None, None, dict(implementation_failure=True, outside_window=happened is None))
    said = plan["prediction"]
    due = action.asked + (said.get("horizon") or 0)
    if now < due:
        return None
    seen = next((r for r in since if r.tick >= due), None)
    actual = seen.signals if seen else {}
    untreated, expected = said.get("untreated") or {}, said.get("signals") or {}
    effect = {k: actual[k] - _middle(untreated[k]) for k in untreated if actual.get(k) is not None}
    if plan["kind"] == "test":
        matched = _same_result(said.get("result"), result)
    else:
        # A second act before the check mixes two effects, so neither can be judged on its own.
        kinds = port.brief()["moves"]
        mixed = any(r.asked and r.asked["status"] == "started" and kinds[r.asked["move"]]["kind"] == "act"
                    for r in since if r.tick < due)
        matched = None if mixed else _matched(expected, untreated, actual, acted=plan["kind"] == "act")
    action.note("compared", now, json.dumps(matched))
    return _close(action, True, untreated or None, dict(tick=seen.tick if seen else now, signals=dict(actual),
                                                      effect=effect, result=result), matched,
                  _response(plan["kind"], expected, untreated, actual, matched))


def _response(kind, expected, untreated, actual, matched):
    """What UBSRL asks before a diagnosis is kept. A fact that was not measured is left out, and so stays unknown."""
    facts = dict(implementation_failure=False, outside_window=False)
    if kind == "wait" or matched is None:
        return facts
    if kind == "test":
        return facts | dict(material_evidence=not matched)
    # Which way did the signals go, compared with leaving things alone? +1: just as foretold. Below 0: the other way.
    pushes = [(actual[k] - _middle(untreated[k])) * math.copysign(1, _middle(expected[k]) - _middle(untreated[k]))
              * 2 * RANGE_Z / max(untreated[k][1] - untreated[k][0], 1e-12)
              for k in untreated if k in expected and actual.get(k) is not None and _middle(expected[k]) != _middle(untreated[k])]
    against = bool(pushes) and sum(pushes) / math.sqrt(len(pushes)) < AGAINST
    return facts | dict(nonresponse=not matched and not against, paradoxical_response=not matched and against, adverse_response=against,
                        material_evidence=False)


def _close(action, happened, untreated, actual, matched, facts):
    review = dict(P017=evaluate(REOPENS, facts), because=sorted(k for k, v in facts.items() if v))
    action.outcome = Outcome(action.plan, action.seal, happened, untreated, actual, matched, review)
    return action.outcome


def _due(plan, action, brief):
    return action.asked + brief["moves"][plan["move"]]["ticks"]


def _happened(plan, since, action, brief):
    """The world's own record of the finished move, or None while there is none."""
    if action.status != "started":
        return False, None
    for reading in since:
        for found in reading.results:
            if found.get("move") == plan["move"] and (found.get("arguments") or {}) == plan["arguments"]:
                result = {k: v for k, v in found.items() if k not in ("move", "arguments")}
                return result.get("done", True) is True, result
    overdue = since and since[-1].tick >= _due(plan, action, brief)
    return (False if overdue and not since[-1].busy else None), None


def label(value):
    """One spelling for a test result, the same before and after sealing."""
    return value if isinstance(value, str) else json.dumps(value, sort_keys=True)


def _same_result(expected, found):
    shared = [k for k in expected or {} if k in (found or {})]
    def same(said, value):
        number = isinstance(value, (int, float)) and not isinstance(value, bool)
        inside = falls(value, said) if number else None
        return label(said) == label(value) if inside is None else inside
    return all(same(expected[k], found[k]) for k in shared) if shared else None


def _middle(span):
    return (span[0] + span[1]) / 2


def _log_density(value, span):
    spread = max((span[1] - span[0]) / (2 * RANGE_Z), 1e-9 * (1 + abs(value)))
    return -0.5 * ((value - _middle(span)) / spread) ** 2 - math.log(spread)


def _matched(expected, untreated, actual, *, acted):
    """False: more misses than chance allows, or doing nothing explains the signals better.
    None: the signals cannot tell the move's effect from what would have happened anyway."""
    seen = {k: actual[k] for k in expected if actual.get(k) is not None}
    if not seen:
        return None
    n, misses = len(seen), sum(not expected[k][0] <= v <= expected[k][1] for k, v in seen.items())
    by_chance = sum(math.comb(n, j) * MISS**j * (1 - MISS) ** (n - j) for j in range(misses, n + 1))
    if by_chance < CHANCE:
        return False
    if not acted:
        return True
    gain = sum(_log_density(v, expected[k]) - _log_density(v, untreated[k]) for k, v in seen.items() if k in untreated)
    return True if gain >= FACTOR else False if gain <= -FACTOR else None
