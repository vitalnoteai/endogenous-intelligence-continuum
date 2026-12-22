"""Courses put forward by different ways of thinking, set side by side, and one chosen or none.

A proposal says everything a choice needs and can do nothing by itself. What the owner forbids, what cannot be done in
time and what does not fit the shared means is taken out first, whatever it promises. The rest is ranked by what each
rival account expects of it, in the owner's order of priorities. Doing nothing is always among the choices.

Within one way of thinking the rivals have odds, and are averaged by them. Between two ways nobody has measured which is
right more often, so a course is worth what the way that thinks least of it expects.
"""
from dataclasses import dataclass, field
from datetime import timedelta
import hashlib
import json

from .elapsed import instant

UNMET = "unmet"               # share of what must not fail, or of the aim, that is expected to be missing: 0 to 1
COST = "cost"


@dataclass(frozen=True)
class Need:
    """What has to be seen to hold before a step: an entry of the picture within a range, or equal to a value."""
    entity: str
    field: str
    low: object = None
    high: object = None
    equal: object = None

    def met(self, log, at):
        """True, False, or None when it is not known now."""
        seen = log.see(self.entity, self.field, at)
        if not seen.known:
            return None
        if self.low is None and self.high is None:
            return seen.value == self.equal
        if isinstance(seen.value, bool) or not isinstance(seen.value, (int, float)):
            return None
        return (self.low is None or seen.value >= self.low) and (self.high is None or seen.value <= self.high)


@dataclass(frozen=True)
class Step:
    """One action of a course, not yet made. `occurrence` names this one time it is made, and stays the same on a retry."""
    occurrence: str
    action: str
    target: str
    body: object
    start: tuple                      # (earliest, latest) moment to begin
    lasts: tuple                      # (least, most) seconds it takes
    fallback: str                     # what to do if it goes wrong
    expects: object = None            # what the watched entry should read: (low, high) or a value
    watch: tuple = None               # (entity, field, seconds after the end from which, until which, it should show)
    needs: tuple = ()
    uses: tuple = ()                  # (resource, amount) for as long as it lasts
    reversible: bool = True

    @property
    def busy(self):
        """The longest it can be under way, since when it begins is not settled."""
        return instant(self.start[0]), instant(self.start[1]) + timedelta(seconds=float(self.lasts[1]))


@dataclass(frozen=True)
class Proposal:
    case: str
    revision: int
    model: str                        # the way of thinking it comes from, and its version
    steps: tuple                      # none: do nothing
    predicts: dict                    # what should be seen, if the account it rests on is right
    uncertainty: dict                 # the rival accounts and their odds, or how much is out of sight
    fallback: str
    expires: str
    cost: object = None               # None: nobody said
    says: str = ""

    @property
    def id(self):
        plain = [self.case, self.revision, self.model, self.says, [(s.occurrence, s.action, s.target, s.body) for s in self.steps]]
        return hashlib.sha256(json.dumps(plain, sort_keys=True, default=str).encode()).hexdigest()[:16]

    @property
    def first(self):
        return self.steps[0] if self.steps else None


@dataclass(frozen=True)
class Judged:
    """What one rival account expects of a course. `loss` is None when it cannot say. `veto`: it breaks a hard limit."""
    loss: object = None
    veto: str = ""


@dataclass(frozen=True)
class Rival:
    way: str                          # the way of thinking it belongs to
    name: str
    odds: float                       # against the other rivals of the same way only
    judge: object                     # proposal -> Judged


@dataclass(frozen=True)
class Rules:
    """The owner's. Nothing here can be changed by a proposal."""
    forbidden: tuple = ()             # (action, target); a target of None means every target
    capacity: dict = field(default_factory=dict)          # resource -> how much there is at any one time
    deadline: object = None           # an elapsed.Deadline the whole course has to keep
    priorities: tuple = (UNMET, COST)
    alike: dict = field(default_factory=lambda: {UNMET: 0.01, COST: 0.0})       # differences too small to decide on
    recovery: float = 0.0             # seconds that must be left after the course, to put right what goes wrong


@dataclass(frozen=True)
class Choice:
    chosen: object                    # a Proposal, or None when not even doing nothing is allowed
    refused: dict                     # proposal id -> why it was taken out
    losses: dict                      # proposal id -> {criterion: loss}
    disagreements: tuple


def nothing(case, revision, expires):
    return Proposal(case, revision, "none", (), {}, {}, "look again", expires, 0.0, "do nothing")


def restored(plain):
    """A Proposal read back from the record, where it was kept as plain data."""
    steps = tuple(Step(**{**s, "needs": tuple(Need(**n) for n in s["needs"]), "uses": tuple(map(tuple, s["uses"]))}) for s in plain["steps"])
    return Proposal(**{**plain, "steps": steps})


def barred(p, rules, log, revision, at, reserved=()):
    """Every reason why this course may not be taken. What is not known counts against it. `reserved`: (resource, from,
    until, amount) already given to something else."""
    why, now = [], instant(at)
    if p.revision != revision or p.case != log.case.id:
        why.append("it was made for another revision of the case")
    if instant(p.expires) <= now:
        why.append("it has expired")
    if p.steps and not p.fallback:
        why.append("there is nothing to fall back on")
    end = now
    for s in p.steps:
        early, late = map(instant, s.start)
        if any(a == s.action and t in (None, s.target) for a, t in rules.forbidden):
            why.append(f"{s.action} of {s.target} is forbidden")
        if late < early or not 0 <= s.lasts[0] <= s.lasts[1]:
            why.append(f"{s.occurrence} has no possible time")
            continue
        if late < now:
            why.append(f"the latest start of {s.occurrence} has passed")
        if late < end:
            why.append(f"{s.occurrence} would have to start before the step ahead of it can be sure to have ended")
        end = max(end, early) + timedelta(seconds=float(s.lasts[1]))
    if p.steps:
        for n in p.first.needs:                       # what later steps need is looked at when their turn comes
            if (met := n.met(log, at)) is not True:
                why.append(f"{n.entity}.{n.field} is {'not as needed' if met is False else 'not known'}")
        if rules.deadline is not None:
            kept = rules.deadline.kept(end + timedelta(seconds=rules.recovery))
            if kept is not True:
                why.append("it can end too late" if kept is False else f"whether it is in time depends on what the deadline means, which {rules.deadline.why}")
    return why + crowded([(n, *s.busy, a) for s in p.steps for n, a in s.uses], rules.capacity, reserved)


def crowded(wanted, capacity, reserved=()):
    """Resources of which more could be in use at one moment than there is. Uses that may overlap are taken to overlap."""
    why = []
    for name in dict.fromkeys(n for n, *_ in wanted):
        if name not in capacity:
            why.append(f"nobody has said how much {name} there is")
            continue
        uses = [u for u in (*wanted, *reserved) if u[0] == name]
        if any(sum(a for _, begin, end, a in uses if begin <= at < end or begin == at) > capacity[name] for at in {u[1] for u in uses}):
            why.append(f"more {name} is needed at one time than there is")
    return why


def choose(proposals, rivals, rules, log, revision, at, reserved=()):
    """Take out what may not or cannot be done, rank the rest, and say who disagreed."""
    options = list({p.id: p for p in proposals}.values())
    if all(p.steps for p in options):
        options.append(nothing(log.case.id, revision, (instant(at) + timedelta(days=1)).isoformat()))
    refused, judged = {}, {}
    for p in options:
        why = barred(p, rules, log, revision, at, reserved)
        judged[p.id] = {(r.way, r.name): Judged() if why else r.judge(p) for r in rivals}
        why += [f"{way}, {name}: {j.veto}" for (way, name), j in judged[p.id].items() if j.veto]
        if why:
            refused[p.id] = why
    left = [p for p in options if p.id not in refused]
    table = {p.id: {r: _number(judged[p.id][r.way, r.name].loss) for r in rivals} for p in left}
    for r in rivals:                                  # what an account cannot judge is worth the worst it does expect
        worst = max((t[r] for t in table.values() if t[r] is not None), default=None)
        for t in table.values():
            t[r] = worst if t[r] is None else t[r]
    price, does = {}, lambda p: json.dumps([(s.action, s.target, s.body) for s in p.steps], sort_keys=True)
    for p in left:                                    # the same actions cost the same, whoever proposed them
        if p.cost is not None:
            price[does(p)] = max(float(p.cost), price.get(does(p), 0.0))
    losses = {p.id: {UNMET: _worst(table[p.id]), COST: price.get(does(p))} for p in left}
    if not left:
        return Choice(None, refused, losses, ())
    keep, settled = left, "every measure"
    for name in rules.priorities:
        known = [losses[p.id][name] for p in keep if losses[p.id][name] is not None]
        if known:
            closer = [p for p in keep if losses[p.id][name] is not None and losses[p.id][name] <= min(known) + rules.alike.get(name, 0.0)]
            settled, keep = (name if len(closer) < len(keep) else settled), closer
    pick = min(keep, key=lambda p: (sum(not s.reversible for s in p.steps), len(p.steps), p.id))
    return Choice(pick, refused, losses, tuple(_disagreements(left, options, refused, table, rivals, pick, settled, losses)))


def _number(loss):
    return None if loss is None else float(loss)


def _worst(row):
    """By odds within each way of thinking, and then the way that thinks least of it. None if nobody can say anything."""
    ways = {}
    for r, loss in row.items():
        if loss is not None:
            ways.setdefault(r.way, []).append((r.odds, loss))
    means = [sum(o * x for o, x in rows) / total for rows in ways.values() if (total := sum(o for o, _ in rows)) > 0]
    return max(means, default=None)


def _disagreements(left, options, refused, table, rivals, pick, settled, losses):
    """Who would have chosen otherwise, and why that was not followed."""
    about = lambda p: dict(id=p.id, model=p.model, does=[[s.action, s.target, s.body] for s in p.steps])
    said = {}
    for r in rivals:
        rows = [(table[p.id][r], p is not pick, len(p.steps), p.id, p) for p in left if table[p.id][r] is not None]
        if rows:
            best = min(rows, key=lambda x: x[:4])
            if best[4] is not pick and best[0] < table[pick.id][r]:
                said.setdefault(best[4].id, []).append(dict(way=r.way, account=r.name, odds=r.odds, expects=best[0], of_the_chosen=table[pick.id][r]))
    for id, who in said.items():
        other = next(p for p in left if p.id == id)
        yield dict(sort="rival accounts", prefers=about(other), chosen=about(pick), who=who,
                   because=f"decided on {settled}: {_say(losses[pick.id])} for the chosen, {_say(losses[id])} for the other")
    for p in options:                                 # another engine wanted something else and was refused, or was outranked
        if p is not pick and p.steps and p.model != pick.model and p.id not in said:
            same = pick.steps and (p.first.action, p.first.target, p.first.body) == (pick.first.action, pick.first.target, pick.first.body)
            if not same:
                yield dict(sort="proposals", prefers=about(p), chosen=about(pick), who=[],
                           because="; ".join(refused[p.id]) if p.id in refused else
                           f"decided on {settled}: {_say(losses[pick.id])} for the chosen, {_say(losses[p.id])} for the other")


def _say(row):
    return ", ".join(f"{k} {'not known' if v is None else format(v, '.4g')}" for k, v in row.items())
