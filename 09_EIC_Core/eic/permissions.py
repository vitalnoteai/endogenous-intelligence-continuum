"""Boxes 6 and 7, "Drop any move that breaks a limit" and "Is it permitted?" (stage 3).

The rules are the person's: they arrive in Stake and the brief, and nothing here takes
Settings, so tuning cannot reach them. The decision is made in UBSRL's four states and
only `true` permits. A missing rule, a missing fact or an unreadable limit is unknown,
and unknown does not permit.
"""
from dataclasses import dataclass
from itertools import product

from . import reserve as _paths  # noqa: F401  (puts 07_Workspace on the import path)
from translator.logic import FALSE, TRUE, evaluate

RULE = "listed & rule_known & ~never & in_limits & affordable & tries_left & ((free & undoable) | approved)"
WORDS = dict(listed="it is not a move this system offers", rule_known="you have given no readable rule for it",
             never="you have ruled it out", in_limits="it breaks one of your limits, or a limit cannot be read",
             affordable="it would go over your cost limit, or its cost is unknown",
             tries_left="it has already been tried as often as you allow",
             approved="it needs your yes, and there is none")
WAIT = "wait"


@dataclass(frozen=True)
class Permit:
    state: str            # "true", "false", "unknown" or "conflict"
    why: str = ""

    @property
    def ok(self):
        return self.state == TRUE


def every_move(brief):
    """Each move the brief offers, with each allowed set of arguments."""
    return [(name, dict(zip(move["options"], values))) for name, move in brief["moves"].items()
            for values in product(*move["options"].values())]


def _rule(stake, move):
    return stake.permissions.get(move, "free" if move == WAIT else "never")


def _forbids(limit, move, arguments, tick):
    """True, False, or None when the limit cannot be read."""
    ban = limit.get("forbid")
    if not isinstance(ban, dict) or not isinstance(ban.get("move"), str):
        return None
    if ban["move"] != move:
        return False
    wanted, after = ban.get("arguments"), ban.get("after_tick")
    if wanted is not None and any(arguments.get(k) != v for k, v in wanted.items()):
        return False
    return after is None or tick > after


def standing(stake, brief, tick):
    """The limits in force. When together they forbid everything, waiting included, they conflict:
    the lowest ranked gives way first (rank 1 is highest). Without a clear ranking, None: ask the person.
    A limit that cannot be read never gives way."""
    limits = list(stake.limits)
    choices = [(WAIT, {})] + [c for c in every_move(brief) if _rule(stake, c[0]) in ("free", "ask")]

    def blocked():
        return all(any(_forbids(k, *c, tick) is True for k in limits) for c in choices)

    if not blocked():
        return limits
    ranks = [k.get("rank") for k in limits]
    if any(type(r) is not int for r in ranks) or len(set(ranks)) < len(ranks):
        return None
    limits.sort(key=lambda k: k["rank"])
    while blocked():
        limits.pop()
    return limits


def _started(readings):
    return [r.asked for r in readings if r.asked and r.asked.get("status") == "started"]


def needs_person(stake, brief, move):
    """True unless the move is free and known to be undoable."""
    if _rule(stake, move) != "free":
        return True
    return move != WAIT and brief["moves"].get(move, {}).get("reversible") is not True


def check(stake, brief, move, arguments, readings, *, approved=None):
    """May this move be started now? `approved` is the person's own True, False or None."""
    tick = readings[-1].tick if readings else 0
    offer, rule, limits = brief["moves"].get(move), _rule(stake, move), standing(stake, brief, tick)
    bans = [None] if limits is None else [_forbids(k, move, arguments, tick) for k in limits]
    done = _started(readings)
    if move == WAIT:
        listed, cost = not arguments, 0
    else:
        listed = offer is not None and (move, arguments) in every_move(brief)
        cost = offer.get("cost") if offer else None
    if stake.max_cost is None:
        affordable = True
    else:
        costs = [cost] + [brief["moves"].get(a["move"], {}).get("cost") for a in done]
        affordable = None if None in costs else sum(costs) <= stake.max_cost
    facts = dict(
        listed=listed, never=rule == "never", rule_known=rule in ("free", "ask", "never") or None, free=rule == "free",
        in_limits=False if True in bans else None if None in bans else True, affordable=affordable,
        tries_left=move == WAIT or sum(a["move"] == move and a["arguments"] == arguments for a in done) < stake.max_tries,
        undoable=True if move == WAIT else (offer or {}).get("reversible"),
        approved=approved if type(approved) is bool else None)
    state = evaluate(RULE, facts)
    if state == TRUE:
        return Permit(state)
    for name, words in WORDS.items():
        if evaluate("~never" if name == "never" else name, facts) != TRUE:
            return Permit(state, words)
    return Permit(state, "it is not permitted")


__all__ = ["TRUE", "FALSE", "WAIT", "Permit", "check", "every_move", "needs_person", "standing"]
