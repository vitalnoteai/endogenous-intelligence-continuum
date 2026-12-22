"""Box 6 of the flow map, Planner (stage 3).

  compare the two answers -> aim at the difference -> list the allowed moves -> play each
  out in every rival model -> drop what breaks a limit -> time to test? if not, the least
  harmful move already approved -> pick -> can it be undone? if not, ask a person first

One sum does the choosing. A first move is played in each rival, then what would best follow,
given what its result and the signals would show by then. So delay, information and risk are
all counted in harm (BCSO:0275 value of information: worth something only through the
decision it changes, within the horizon, less its delay). Loss here is harm plus the cost of
every move on the path, priced by WORTH unless the brief states what harm is worth in cost.
Pricing the whole path matters: a repair that must come anyway is not made cheaper by waiting.

Hypothesis.predicts says what a test would show: {move: {field: value or {value: chance}}}.
Unusable input never becomes a guess: with no playable rival the plan is to wait for a person.
"""
from dataclasses import replace
import math

import numpy as np

from . import permissions, reserve
from .act import RANGE_Z, label
from .compiler import NONE
from .contracts import Plan, Reading
from .problem_finder import WINDOWS
from .reasoner import INFORMS

ROOM = 12          # rivals played out at effort 1: each adds a forecast for every pair of moves
SAMPLES = 64       # imagined signal readings per rival at effort 1
SLIGHT = 0.002     # a rival with odds under this changes no choice and is not played out
LAPSE = 0.02       # no test is taken as certain: chance kept back for a result a rival calls impossible
WORTH = 0.01       # the dearest move is worth making only to save this share of the harm at stake
TIED = 1e-6        # odds this close are equal
TIE = 1e-4         # loss differences under this share of the harm at stake are rounding, not reasons
NEGLIGIBLE = 1.0   # percent of need unmet per tick: forecasts are no finer than this, so less is not worth a move
SHOWN = 0.8        # the check is made once the two forecast ranges part, or at this share of the clearest effect
WAITING = Plan("wait", None, {}, "", False, {})


def choose(answers, models, brief, stake, problem, readings, settings, courses=None):
    now = readings[-1].tick if readings else 0
    left = brief["ticks"] - now
    if settings.stop:
        return _hold(f"A hard limit was crossed: {settings.stop}.", True)
    if problem.stuck == "impossible":
        return _hold(f"The problem cannot be solved as stated. {problem.why}", True)
    if left <= 0 or (readings and readings[-1].busy):
        return _hold("A move is still under way." if left > 0 else "No time is left.")
    quiet = problem.present is False
    if quiet and courses is None:
        return _hold("Nothing is wrong beyond normal noise. Keep watching.")

    own = next((a for a in answers if a and a.source == "eic" and a.rivals), None)
    other = next((a for a in answers if a and a.source != "eic" and a.rivals), None)
    late = any(a and a.source == "eic" and a.state == "out_of_time" for a in answers)
    game = _Game(own, other, models, brief, stake, readings, left, settings)
    if not game.moves:
        return _hold("No move is allowed, not even waiting: your limits cannot be read, or they conflict and are not ranked. Which one wins?", True)
    if not game.rivals:
        if late:
            return _approved_first(game, "No rival can be played out and time is out")
        return _hold("No account of what is wrong can be played out.", True)

    slight = problem.present is None and problem.surprise == "slight"
    settled = slight and own is not None and own.state == "commit"
    # Too slight a gap for an act, unless the Reasoner commits to a cause. That nothing is wrong is no cause.
    shown = problem.present is not None or settled and own.rivals[0].cause != NONE
    acts_ok = shown and not game.unplayed_lead
    asked = _just_answered(brief, readings) if slight and not shown else []
    options = [m for m in game.moves if (acts_ok if m[0] == "act" else (m[1], m[2]) not in asked)]
    if quiet or settled and not shown and not game.disagree:       # nothing is wrong, so the only question is whether a course already begun has a next step
        return courses and _on_course(game, courses, _key(WAITING_MOVE), None) or \
            _hold("Nothing is wrong beyond normal noise. " + ("The course goes on as planned." if quiet else "Keep watching."))
    if courses:
        plans = courses(game)
        courses, game.courses = lambda _: plans, plans if plans.whole else None
        options = [m for m in options if m[0] != "act" or m[1] not in plans.staged and plans.again(_key(m), readings)
                   and plans.grounds(_key(m)) == dict(P007=reserve.TRUE, P018=reserve.TRUE)]
    scores = {m: s for m in map(_key, options) if game.helps(m) and (s := game.score(m, game.view)) is not None}
    if slight and not shown and not asked and any(m[0] == "test" and s.bits >= INFORMS for m, s in scores.items()):
        # Waiting looks cheap because it counts on acting next, and no act is open yet. Only a look brings one nearer. Once one
        # has been made, a further one has to be worth more than going on watching.
        scores = {m: s for m, s in scores.items() if m[0] != "wait" and s.bits >= INFORMS}
    if other and own:      # an unproven answer may raise a doubt but not carry an action
        still = game.score(_key(WAITING_MOVE), game.own)
        for m in [m for m in scores if m[0] == "act"]:
            mine = game.score(m, game.own)
            if still and mine.loss > still.loss:
                del scores[m]
    offered = [n for n, m in brief["moves"].items() if m["kind"] == "test" and stake.permissions.get(n) in ("free", "ask")]
    now_best = min((s for m, s in scores.items() if m[0] != "test"), key=lambda s: s.total, default=None)
    undecided = now_best is None or now_best.regret > game.small
    no_time = late or (undecided and offered and not any(game.in_time(n) for n in offered))
    if no_time:
        return _fallback(game, scores, late)
    if not scores:
        return _hold("No allowed move can be played out in the rival models.", True)

    best = min(s.total for s in scores.values())
    close = [m for m, s in scores.items() if s.total <= best + game.small]
    pick = min(close, key=lambda m: (game.permanent(m), round(game.alone(m) / game.small), -round(scores[m].bits, 2), game.cost(m), str(m)))
    plan = game.plan(pick, scores[pick], _why(game, pick, scores))
    return (_on_course(game, courses, pick, plan) or plan) if courses and acts_ok else plan


def _just_answered(brief, readings):
    """Looks answered while the gap still rests on the same readings. Asking one again is then not news: a gap that is real
    grows past "slight" and opens every move, and one that is not would be looked at for as long as it lasts."""
    return [(x["move"], dict(x.get("arguments") or {})) for r in readings if r.tick > readings[-1].tick - WINDOWS[-1]
            for x in r.results if brief["moves"].get(x["move"], {}).get("kind") == "test"]


def _on_course(game, courses, pick, plan):
    """The Planner's move as part of the whole course each diagnosis calls for, or the step of a course that should come first."""
    courses = courses(game)
    lead = game._ticks(pick) if pick[0] != "act" else pick
    step = courses.advance(lead) if pick[0] != "act" or pick in game.cures else None
    if step:
        move, loss, plain = step
        plan = game.plan(("act", move, ()), None, f"{move}: the next step of the course. Expected loss {loss:.3g}, {plain:.3g} if it is left for later.")
        lead = game._ticks(("act", move, ()))
    grounds = courses.grounds(("act", plan.move, tuple(sorted(plan.arguments.items())))) if plan and plan.kind == "act" else {}
    return replace(plan, course=courses.pathways(lead, step and step[0]), grounds=grounds) if plan else None


def push(wanted, answers, models, brief, stake, readings, settings):
    """The Grounder's push, to settle which role a signal plays. Made only if, over all rivals, the system is
    expected to come to no more harm with it than without. Its price is the price of knowing. None: do not make it."""
    own = next((a for a in answers if a and a.source == "eic" and a.rivals), None)
    if own is None:
        return None
    game = _Game(own, None, models, brief, stake, readings, brief["ticks"] - readings[-1].tick, settings)
    m = _key(("act", wanted["move"], wanted["arguments"]))
    if m not in set(map(_key, game.moves)) or game.permanent(m) or not game.rivals:
        return None
    done, idle = game.full(m), game.full(_key(WAITING_MOVE))
    score = game.score(m, game.view) if None not in done and None not in idle else None
    if score is None or float(game.view @ [sum(a.harm) - sum(b.harm) for a, b in zip(done, idle)]) > game.small:
        return None
    return game.plan(m, score, f"{_name(m)}: a safe push, to see which signals answer it. Two roles are tied and nothing better is open.")


def weigh(answers, models, brief, stake, readings, settings):
    """The rivals `choose` plays out for these answers, and the odds it gives them."""
    own, other = (next((a for a in answers if a and (a.source == "eic") is mine and a.rivals), None) for mine in (True, False))
    game = _Game(own, other, models, brief, stake, readings, brief["ticks"] - readings[-1].tick, settings)
    return game.rivals, game.view


WAITING_MOVE = ("wait", None, {})


def _hold(reason, person=False):
    return Plan("wait", None, {}, reason, person, dict(cause=None, horizon=1, signals={}, result=None, untreated={}))


def _key(move):
    kind, name, arguments = move
    return kind, name, tuple(sorted(arguments.items()))


def _plan(m):
    return Plan(m[0], m[1], dict(m[2]), "", False, {})


def _cure(model):
    fix = model.repair
    return _key(("act", fix["move"], fix.get("arguments") or {})) if fix else None


def _name(m):
    return "waiting" if m[0] == "wait" else m[1] + (f" ({', '.join(str(v) for _, v in m[2])})" if m[2] else "")


class _Score:
    """total: what is minimised. loss: plain expected loss. regret: loss due to not knowing which rival is true."""
    def __init__(self, total, loss, regret, bits):
        self.total, self.loss, self.regret, self.bits = total, loss, regret, bits


class _Game:
    """Every allowed move against every rival model."""

    def __init__(self, own, other, models, brief, stake, readings, left, settings):
        self.brief, self.stake, self.readings, self.left, self.settings = brief, stake, readings, left, settings
        self.now = readings[-1].tick if readings else 0
        self.step = brief.get("tick_seconds")
        self._full, self._after, self._late, self.courses = {}, {}, {}, None
        self._read(own, other, models)
        self.moves = self._allowed()
        allowed = {m for m in map(_key, self.moves) if m[0] == "act"}
        self.cures = [c if (c := _cure(r)) in allowed else None for r in self.rivals]     # one per rival
        self.repairs = list(dict.fromkeys(c for c in self.cures if c))
        stake = self._at_stake()
        self.small, self.stake_size = TIE * stake + 1e-9, stake
        said = brief.get("stated", {}).get("harm", {}).get("price")        # cost of one tick of total loss, which is 100 of harm
        self.price = 100 / said if said else WORTH * stake / max([self.cost(m) for m in map(_key, self.moves)] + [1e-9])
        self._size, self._noise = max(8, round(SAMPLES * settings.effort)), {}

    # --- compare the two answers ----------------------------------------------
    def _read(self, own, other, models):
        lead, spare = own or other, other if own else None
        self.unproven = own is None
        # A lead that is only the first of several equals is not an answer the other one could agree with.
        tied = bool(lead) and len(lead.rivals) > 1 and lead.rivals[0].odds - lead.rivals[1].odds < TIED
        self.disagree = bool(spare) and (tied or self._differ(lead.rivals[0], spare.rivals[0]))
        mine, missing = self._weights(lead, models)
        theirs, _ = self._weights(spare, models) if self.disagree else ({}, 0.0)
        # Asked to settle a disagreement, the test treats both sides as equally open.
        mixed = {i: (mine.get(i, 0) + theirs.get(i, 0)) / (2 if theirs else 1) for i in mine.keys() | theirs.keys()}
        playable = {i: w for i, w in mixed.items() if self._play(models[i], WAITING) is not None}
        room = max(2, round(ROOM * self.settings.effort))
        kept = sorted(playable, key=lambda i: (-playable[i], i))[:room]
        kept = [i for i in kept if playable[i] >= SLIGHT] or kept[:1]
        self.rivals = [models[i] for i in kept]
        self.view, self.own = (self._share([w.get(i, 0) for i in kept]) for w in (mixed, mine))
        self.unplayed = missing + sum(w for i, w in mine.items() if i not in kept)
        self.unplayed_lead = self.unplayed > 0 and self.unplayed > max((mine.get(i, 0) for i in kept), default=0)
        said = [h for a in (lead, spare) if a for h in a.rivals]
        self.says = [next((h.predicts for h in said if h.predicts and self._about(h, m)), {}) for m in self.rivals]
        self.sides = [next((k for k, m in enumerate(self.rivals) if self._about(a.rivals[0], m)), None)
                      for a in (lead, spare) if a] if self.disagree else []

    @staticmethod
    def _differ(a, b):
        if a.repair or b.repair:
            return a.repair != b.repair
        return a.cause != b.cause

    @staticmethod
    def _about(hypothesis, model):
        return hypothesis.cause == model.cause or bool(hypothesis.repair) and hypothesis.repair == model.repair

    def _weights(self, answer, models):
        """Each hypothesis's odds, shared among its models by their own odds. Second: odds no model speaks for."""
        weights, missing = {}, 0.0
        for h in answer.rivals if answer else ():
            found = [i for i, m in enumerate(models) if m.cause == h.cause] or \
                    [i for i, m in enumerate(models) if self._about(h, m)]
            total = sum(models[i].odds for i in found)
            if not found:
                missing += h.odds
            for i in found:
                weights[i] = weights.get(i, 0) + h.odds * (models[i].odds / total if total > 0 else 1 / len(found))
        return {i: w for i, w in weights.items() if w > 0}, missing

    @staticmethod
    def _share(weights):
        w = np.array(weights, float)
        return w / w.sum() if w.sum() > 0 else w

    # --- list the allowed moves -------------------------------------------------
    def _allowed(self):
        moves = [WAITING_MOVE] if self.permitted(permissions.WAIT, {}) else []
        for name, arguments in permissions.every_move(self.brief):
            if self.permitted(name, arguments) and self.in_time(name):
                moves.append((self.brief["moves"][name]["kind"], name, arguments))
        return moves

    def permitted(self, name, arguments):
        """Could it be done if a person says yes where a person is needed?"""
        return permissions.check(self.stake, self.brief, name, arguments, self.readings, approved=True).ok

    def in_time(self, name):
        """The map's reserve rule: a move counts only if the threat and window are named and it is
        reached in time. A test must also leave time for the quickest repair after it."""
        moves = self.brief["moves"]
        ticks, step = moves[name].get("ticks"), self.step
        if moves[name]["kind"] == "test":
            cures = {r.repair["move"] for r in self.rivals if r.repair and r.repair["move"] in moves}
            acts = [moves[n]["ticks"] for n in cures if moves[n].get("ticks") is not None]
            ticks = None if ticks is None or not acts else ticks + min(acts)
        reach = None if ticks is None or step is None else ticks * step
        window = None if step is None else (self.left - 1) * step       # done on the last tick helps nobody
        source = reserve.Source(name, None, reach, True, name)
        return reserve.counts(source, threat=self.stake.protect, window_s=window) == reserve.TRUE

    def cost(self, m):
        return 0 if m[0] == "wait" else self.brief["moves"][m[1]].get("cost") or 0

    def permanent(self, m):
        return m[0] != "wait" and self.brief["moves"][m[1]].get("reversible") is not True

    def _ticks(self, m):
        return 1 if m[0] == "wait" else max(1, self.brief["moves"][m[1]]["ticks"])

    # --- play each move out in every rival model ----------------------------------
    def _play(self, model, plan, readings=None, ticks=None):
        """A usable forecast or None. A model that cannot say is not filled in."""
        ticks = ticks or self.left
        f = model.forecast(self.readings if readings is None else readings, plan, ticks)
        if f is None or len(f.harm) < ticks or any(h is None or not math.isfinite(h) for h in f.harm):
            return None
        return f

    def full(self, m):
        """This move alone, to the end of the case, in each rival."""
        if m not in self._full:
            self._full[m] = [self._play(r, _plan(m)) for r in self.rivals]
        return self._full[m]

    def _table(self, m):
        """What follows move m, per rival: harm while it runs, loss if nothing more is ever done, and loss
        if the rival's cure starts after 0, 1, 2 ... more ticks, and loss with the best relief after its own cure.
        None if a rival cannot say."""
        if m not in self._after:
            played = self.full(m)
            self._after[m] = None if None in played else [self._row(i, m, f) for i, f in enumerate(played)]
        return self._after[m]

    def _row(self, i, m, f):
        k, spent = self._ticks(m), self.price * self.cost(m)
        head, alone, cure = sum(f.harm[:k]) + spent, sum(f.harm) + spent, self.cures[i]
        if self.courses:
            alone, late = self.courses.row(i, m, spent)
            return head, alone, late, alone
        left = self.left - k
        if cure is None or cure == m or left < 1:
            return head, alone, None, (self._relieved(i, m, f, head, alone) if cure == m and left > 0 else alone)
        start = self._imagine(self.readings, m, f, k)
        spot = (i, k, m if m[0] == "act" else None, tuple(sorted(start[-1].signals.items())))
        if spot not in self._late:       # tests and waiting often leave the system alike: played once
            self._late[spot] = self._delayed(i, cure, start, left)
        late = self._late[spot]
        return head, alone, None if late is None else head + late, alone

    def _relieved(self, i, m, f, head, alone):
        """Relief before the cure is credited with the cure that follows, so the cure is credited with the relief that
        can follow it. Without this, a sure cure could lose to some other act that also takes load off."""
        start, left, best = self._imagine(self.readings, m, f, self._ticks(m)), self.left - self._ticks(m), alone
        for c in {_key(a) for a in self.moves if a[0] == "act"} - {m}:
            if c[1] != m[1]:
                then = self._play(self.rivals[i], _plan(c), start, left)
                best = best if then is None else min(best, head + sum(then.harm) + self.price * self.cost(c))
        return best

    def _delayed(self, i, cure, start, left):
        idle = self._play(self.rivals[i], WAITING, start, left)
        if idle is None:
            return None
        ticks, losses = [0], []
        while ticks[-1] < left:
            ticks.append(min(left, max(ticks[-1] + 1, round(1.6 * ticks[-1]))))       # finer where it matters first
        if hasattr(self.rivals[i], "delayed"):
            losses = self.rivals[i].delayed(start, _plan(cure), ticks[:-1], left)
            if not all(map(math.isfinite, losses)):
                return None
        for t in ticks[:-1] if not losses else ():
            then = self._imagine(start, _key(WAITING_MOVE), idle, t) if t else start
            f = self._play(self.rivals[i], _plan(cure), then, left - t)
            if f is None:
                return None
            losses.append(sum(idle.harm[:t]) + sum(f.harm))
        losses.append(sum(idle.harm))                      # too late for the cure to do anything
        whole = np.interp(np.arange(left + 1), ticks, losses) + self.price * self.cost(cure)
        whole[-1] -= self.price * self.cost(cure)
        return whole

    def _next_best(self, m, odds):
        """Least expected loss once the odds are as given (last axis: rivals), over what to do next: nothing
        more, or a repair, then the other repairs from likeliest down until one works. Every first move is
        followed by this same rule, so none looks better only because more is assumed after it."""
        rows, repairs = self._table(m), [c for c in self.repairs if c != m]
        alone = np.array([r[3] for r in rows])
        best = odds @ alone
        if not repairs or self.left - self._ticks(m) < 1:
            return best
        ticks = np.array([self._ticks(c) for c in repairs])
        extra = np.array([[self._side(j, c) + self.price * self.cost(c) for c in repairs] for j in range(len(rows))])
        chance = np.stack([odds @ np.array([c == cure for cure in self.cures], float) for c in repairs], axis=-1)
        rank = np.argsort(np.argsort(-chance, axis=-1, kind="stable"), axis=-1)
        for b in range(len(repairs)):
            order = np.where(np.arange(len(repairs)) == b, -1, rank)
            loss = 0.0
            for j, (*_, late, idle) in enumerate(rows):
                if late is None:
                    loss = loss + odds[..., j] * (idle + extra[j, b])
                    continue
                before = order < order[..., [repairs.index(self.cures[j])]]
                loss = loss + odds[..., j] * (late[np.minimum(before @ ticks, len(late) - 1)] + before @ extra[j])
            best = np.minimum(best, loss)
        return best

    def _side(self, j, c):
        """Harm repair c adds in rival j, when it is not what rival j needs."""
        idle, done = self.full(_key(WAITING_MOVE))[j], self.full(c)[j]
        # A benefit is not carried over: past the cure it would be counted twice.
        return 0.0 if done is None else max(0.0, sum(done.harm) - sum(idle.harm))

    def _imagine(self, readings, m, forecast, k):
        """The readings this rival expects while the move runs, so the next move starts from the later state."""
        past, now = list(readings), readings[-1].tick if readings else self.now
        if m[0] != "wait" and past:
            last = past[-1]
            past[-1] = Reading(last.tick, last.signals, last.results, last.busy,
                               dict(move=m[1], arguments=dict(m[2]), status="started"))
        for t in range(k):
            signals = {s: (v[t][1] if v[t] else None) for s, v in forecast.signals.items()}
            done = (dict(move=m[1], arguments=dict(m[2]), done=True),) if m[0] == "act" and t == k - 1 else ()
            past.append(Reading(now + t + 1, signals, done, m[0] != "wait" and t < k - 1))
        return tuple(past)

    # --- what each move would show ---------------------------------------------------
    def _results(self, m):
        """Chance of each test result (columns) in each rival (rows), from Hypothesis.predicts."""
        rows = []
        for says in self.says:
            row = {(): 1.0}
            for name, chances in sorted((says.get(m[1]) or {}).items()) if m[0] == "test" else ():
                spread = chances if isinstance(chances, dict) else {chances: 1.0}
                total = sum(spread.values())
                if total > 0:
                    row = {seen + ((name, label(v)),): p * q / total for seen, p in row.items() for v, q in spread.items()}
            rows.append(row if () not in row else None)
        known = [r for r in rows if r]
        if not known:
            return np.ones((len(rows), 1))
        names = sorted({o for r in known for o in r})
        table = np.array([[r.get(o, 0.0) for o in names] if r else [np.nan] * len(names) for r in rows])
        table = np.where(np.isnan(table), np.nanmean(table, axis=0), table)      # a rival that says nothing is not told apart
        return (1 - LAPSE) * table + LAPSE / len(names)

    def _signals(self, m):
        """Log chance of imagined readings: [true rival, draw, rival judged]. One tick only, because
        a model's errors at neighbouring ticks are not separate evidence."""
        played, at = self.full(m), min(self._ticks(m), self.left) - 1
        n, spans = len(played), []
        for s in sorted(set.intersection(*(set(f.signals) for f in played))):
            row = [f.signals[s][at] for f in played]
            if all(v is not None and None not in v for v in row):
                spans.append(row)
        if not spans:
            return np.zeros((n, 1, n))
        low, middle, high = np.moveaxis(np.array(spans, float), 2, 0)            # each [signal, rival]
        wide = np.maximum((high - low) / (2 * RANGE_Z), 1e-6 * (1 + np.abs(middle)))
        shape = (n, self._size, len(spans))
        if shape not in self._noise:
            # One fixed set of draws: the same input gives the same plan.
            self._noise[shape] = np.random.default_rng(0).standard_normal((1, self._size, len(spans)))
        seen = middle.T[:, None, :] + wide.T[:, None, :] * self._noise[shape]
        off = (seen[:, :, None, :] - middle.T[None, None]) / wide.T[None, None]
        return (-0.5 * off**2 - np.log(wide.T)[None, None]).sum(axis=3)

    # --- weigh ----------------------------------------------------------------------
    def floor(self, weights):
        """Expected loss if the true rival were known now."""
        if self.courses:
            return float(weights @ np.min([[r[1] for r in rows] for m in map(_key, self.moves) if m[0] == "wait" or m in self.repairs
                                           if (rows := self._table(m))], axis=0))
        alone = [[sum(f.harm) + self.price * self.cost(m) for f in self.full(m)] for m in map(_key, self.moves)
                 if m[0] != "test" and None not in self.full(m)]
        return float(weights @ np.min(alone, axis=0)) if alone else 0.0

    def _at_stake(self):
        """What the best single move saves in the rival where leaving things alone does most harm."""
        alone = [[sum(f.harm) for f in self.full(m)] for m in map(_key, self.moves) if None not in self.full(m)]
        idle = [sum(f.harm) for f in self.full(_key(WAITING_MOVE))]
        saved = float(np.max(np.array(idle) - np.min(alone, axis=0))) if alone and idle else 0.0
        return max(saved, NEGLIGIBLE * self.left)

    def score(self, m, weights):
        table = self._table(m)
        if table is None or not weights.sum():
            return None
        seen, shown = self._signals(m), self._results(m)
        odds = weights[None, None, None, :] * shown.T[None, None] * \
            np.exp(seen - seen.max(axis=2, keepdims=True))[:, :, None, :]                           # [true, draw, result, rival]
        total = odds.sum(axis=3, keepdims=True)
        after = np.divide(odds, total, out=np.zeros_like(odds), where=total > 0)
        chance = weights[:, None, None] * shown[:, None, :] / odds.shape[1]              # [true, draw, result]
        loss = float((chance * self._next_best(m, after)).sum())
        floor = self.floor(weights)
        # A test or a wait costs its delay even if it settles everything. All an act can lose is from not knowing.
        informed = floor if m[0] == "act" else float(weights @ [min(alone, late[0]) if late is not None else alone for _, alone, late, _ in table])
        delay, regret = informed - floor, max(0.0, loss - informed)
        return _Score(floor + self.settings.pace * delay + self.settings.caution * regret, loss, regret,
                      self._bits(after, chance, weights))

    def alone(self, m):
        """Expected loss if nothing followed this move. Of two orders of the same moves, the one that does most now is
        kept: what is planned for later may never come."""
        rows = self._table(m)
        return float(self.view @ np.array([r[1] for r in rows])) if rows else math.inf

    def helps(self, m):
        """An act must be expected to do better by itself than leaving things alone, its price included. Otherwise
        its only use would be to rule it out, which is how a repair that has already been done gets done again."""
        if m[0] != "act":
            return True
        rows, idle = self._table(m), self._table(_key(WAITING_MOVE))
        if rows is None or idle is None:
            return rows is not None
        return float(self.view @ np.array([a[1] - b[1] for a, b in zip(rows, idle)])) < 0

    def _bits(self, after, chance, weights):
        """Expected drop in doubt, in bits: between the two answers if they disagree, else among all rivals."""
        pair = self.sides if len(self.sides) == 2 and None not in self.sides and self.sides[0] != self.sides[1] else None
        if pair:
            after = after[..., pair]
            chance = chance * np.isin(np.arange(len(weights)), pair)[:, None, None]
            weights = weights[pair]
        after = after / np.maximum(after.sum(axis=3, keepdims=True), 1e-300)

        def doubt(p):
            return -(p * np.log2(np.where(p > 0, p, 1))).sum(axis=-1)
        return max(0.0, float(doubt(self._share(weights)) - (chance * doubt(after)).sum() / max(chance.sum() * after.shape[1], 1e-300)))

    # --- the chosen move, with the prediction to be sealed -----------------------------
    def plan(self, m, score, reason):
        kind, name, arguments = m[0], m[1], dict(m[2])
        fits = [i for i, c in enumerate(self.cures) if c == m]
        weights = self.own if self.own.sum() else self.view
        lead = max(fits or range(len(self.rivals)), key=lambda i: weights[i])
        treated, untreated = self.full(m)[lead], self.full(_key(WAITING_MOVE))[lead]
        h = self._ticks(m) if kind != "act" else self._shows(treated, untreated, self._ticks(m))

        def spans(f):
            return {s: (float(v[h - 1][0]), float(v[h - 1][2])) for s, v in sorted(f.signals.items())
                    if v[h - 1] and None not in v[h - 1]}
        expected = {}
        for field, chances in ((self.says[lead].get(name) or {}) if kind == "test" else {}).items():
            expected[field] = max(chances, key=chances.get) if isinstance(chances, dict) else chances
        person = kind != "wait" and permissions.needs_person(self.stake, self.brief, name)
        person = person or (kind == "act" and self.unproven)
        return Plan(kind, name, arguments, reason, person,
                    dict(cause=self.rivals[lead].cause, horizon=h, signals=spans(treated), result=expected or None,
                         untreated=spans(untreated)))

    def _shows(self, treated, untreated, k):
        """First tick after the move at which its effect should be plain to see."""
        clear = []
        for t in range(min(k, self.left - 1), self.left):
            pairs = [(treated.signals[s][t], untreated.signals[s][t]) for s in treated.signals if s in untreated.signals]
            clear.append(max((abs(a[1] - b[1]) / max(a[2] - a[0], b[2] - b[0], 1e-9) for a, b in pairs
                              if a and b and None not in a and None not in b), default=0.0))
        first = next(i for i, c in enumerate(clear) if c >= min(1.0, SHOWN * max(clear)))
        return min(k, self.left - 1) + first + 1


# --- no time to test -------------------------------------------------------------------
def _pre_approved(game):
    for item in game.stake.fallback:
        name, arguments = (item, {}) if isinstance(item, str) else (item["move"], item.get("arguments") or {})
        if name == permissions.WAIT:
            yield _key(WAITING_MOVE)
        elif name in game.brief["moves"]:
            yield _key((game.brief["moves"][name]["kind"], name, arguments))


def _approved_first(game, why):
    """Nothing can be played out, so the person's own order, least harm first, decides."""
    allowed = {_key(m) for m in game.moves}
    m = next((m for m in _pre_approved(game) if m in allowed), None)
    if m is None:
        return _hold(f"{why}, and no move you approved in advance is open.", True)
    return Plan(m[0], m[1], dict(m[2]), f"{why}. First move you approved in advance: {_name(m)}.",
                m[0] != "wait" and permissions.needs_person(game.stake, game.brief, m[1]),
                dict(cause=None, horizon=game._ticks(m), signals={}, result=None, untreated={}))


def _fallback(game, scores, late):
    why = "The Reasoner is out of time" if late else "No test can finish in time to act on it"
    allowed = {_key(m) for m in game.moves}
    ready = {m: s for m in dict.fromkeys(_pre_approved(game)) if m in allowed and (s := scores.get(m) or game.score(m, game.view))}
    if not ready:
        return _approved_first(game, why)
    m = min(ready, key=lambda k: ready[k].loss)       # equal loss: the person's order decides
    return game.plan(m, ready[m], f"{why}. Least harmful of the moves you approved in advance: {_name(m)}, "
                                  f"expected loss {ready[m].loss:.3g}.")


def _why(game, pick, scores):
    lead = int(np.argmax(game.view))
    parts = [f"{_name(pick)}: expected loss {scores[pick].loss:.3g}"]
    rest = {k: min((s.loss for m, s in scores.items() if m[0] == k and m != pick), default=None) for k in ("test", "act", "wait")}
    parts[0] += "".join(f", best other {k} {v:.3g}" for k, v in rest.items() if v is not None) + "."
    parts.append(f"Leading account {game.rivals[lead].cause}, odds {game.view[lead]:.2f} of {len(game.rivals)} played out.")
    if game.disagree:
        parts.append("The two answers disagree, so both sides were treated as open.")
    if game.unplayed > 0.005:
        parts.append(f"Odds of {game.unplayed:.2f} belong to accounts that could not be played out.")
    if game.permanent(pick):
        parts.append("It cannot be undone, so a person must agree first.")
    return " ".join(parts)
