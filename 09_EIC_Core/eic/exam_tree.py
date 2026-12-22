"""Boxes 4, 6 and 7 for an outside exam that wants one whole if-then plan: the loop, run ahead on imagined readings.

  Loop   asks the Reasoner and the Planner for the next move at a moment that has not come yet, and does so again for
         each thing that could be seen after it. The moves they choose become a tree. It is asked twice: from tick 0,
         and from wherever the LLM's plan ends, since nobody stops watching when a plan has run out.
  Stage  plays any whole plan, EIC's tree and the LLM's plan alike, in every rival model, one run for each of the
         Compiler's draws. The forecasts are the Compiler's; the way a plan runs is the exam's.

After a test each result it could give is followed. After a move the signals are looked at where that pays most: at
the tick, signal and limit where acting on what is seen is expected to save most harm for its cost. Both sides of
the limit are followed, each with the readings that the runs on that side show on average, compiled anew.
"""
from dataclasses import dataclass, replace
import heapq
import math

import numpy as np

from .compiler import DRAWS, NONE, believing, compile_models
from .contracts import Answer, Reading, Settings
from .planner import choose
from .reasoner import reason

CLEAR = 3.0           # noise widths from healthy at which a test result counts as abnormal
OVER = 3              # ticks averaged when a signal is looked at, so one noisy reading does not decide
LOOKS = 14            # ticks tried for a look, closer together early on
RARE = 0.02           # a branch reached less often than this is not thought through
THINK = 7             # moments thought through for one tree, at most: each takes one or two seconds
WORK = 12_000         # ... fewer for a long case with many moves, by ticks times moves, and none beyond this
DIGITS = 6            # figures kept of an expected loss, so the last bits of a processor's arithmetic decide nothing


def node(name, move, wait, test=None, then="end", other="end"):
    return {"id": name, "move": move, "wait": int(wait), "if": test, "then": then, "else": other}


def condition(signal, stat, over, op, value):
    return dict(signal=signal, stat=stat, over=int(over), op=op, value=float(value))


class Stage:
    """Every rival at tick 0, with its odds. The same draws and the same luck serve every plan."""

    def __init__(self, case, account, claims, rivals, odds):
        self.case, self.account, self.claims, self.rivals, self.odds = case, account, claims, rivals, odds
        rng, self._seen, self._courses = np.random.default_rng(0), {}, {}
        self._noise = {k: rng.standard_normal((DRAWS, case.horizon)) * s for k, s in case.noise.items()}
        self._luck = {k: (rng.random(DRAWS), rng.choice((-1.0, 1.0), DRAWS), rng.standard_normal(DRAWS)) for k in case.tests}
        self._past = {}
        for k, values in case.seen.items():
            known, last = [], next((v for v in values if v is not None), 0.0)
            for v in values:
                last = last if v is None else v
                known.append(last)
            self._past[k] = np.array(known)

    def course(self, i, acts):
        """({signal: [draw, tick]}, points lost [draw, tick]) in rival i, after `acts`, a tuple of (move, tick begun)."""
        if (i, acts) not in self._courses:
            case = self.case
            done = [(case.length - 1 + at + case.moves[m]["ticks"], dict(move=m, arguments={})) for m, at in acts]
            signals, lost = self.rivals[i].draws(done, case.length + case.horizon - 1)
            self._courses[i, acts] = signals, lost * case.price
        return self._courses[i, acts]

    def seen(self, i, acts, k):
        """[draw, tick]: signal k as it is shown, noise and delay included. The history comes first."""
        if (i, acts, k) not in self._seen:
            past, late = np.tile(self._past[k], (DRAWS, 1)), self.case.delay[k]
            course = self.course(i, acts)[0].get(k)
            course = past[:, -1:] + self._noise[k] * 0 if course is None else course
            shown = np.concatenate([past, np.repeat(past[:, -1:], late, axis=1), course], axis=1)[:, :past.shape[1] + self.case.horizon]
            shown[:, past.shape[1]:] += self._noise[k]
            self._seen[i, acts, k] = shown
        return self._seen[i, acts, k]

    def result(self, i, test, acts, at):
        """What a test begun now reports, by draw. Once the cause is mended it reads as in a healthy system."""
        t, (chance, side, luck) = self.case.tests[test], self._luck[test]
        cause = self.rivals[i].cause
        mended = any(m == cause and begun + self.case.moves[m]["ticks"] - 1 <= at for m, begun in acts)
        size = max(4 * t["noise"], 1e-9)
        if test in self.claims:                                  # abnormal is the side the LLM's own limit marks out
            _, limit, _ = self.claims[test]
            side, size = (1.0 if limit >= t["healthy"] else -1.0), max(2 * abs(limit - t["healthy"]), size)
        return t["healthy"] + (chance < self.account.odd[test][NONE if mended else cause]) * side * size + t["noise"] * luck

    def odd(self, test, found):
        """Whether each result counts as abnormal: past the LLM's own limit, or clear of healthy noise on either side."""
        if test in self.claims:
            op, limit, _ = self.claims[test]
            return found < limit if op == "<" else found > limit
        t = self.case.tests[test]
        return abs(found - t["healthy"]) > max(CLEAR * t["noise"], 1e-9)

    def holds(self, i, test, at, acts, results):
        if test is None:
            return np.ones(DRAWS, bool)
        name = test["signal"]
        if name in self.case.tests:
            ready, value = results.get(name, (math.inf, None))
            if ready > at or value is None:
                return np.zeros(DRAWS, bool)
            value = value * 0 if test["stat"] == "change" else value
        else:
            end = self.case.length + at
            read = self.seen(i, acts, name)[:, max(0, end - test["over"]):end]
            value = dict(last=read[:, -1], mean=read.mean(axis=1), change=read[:, -1] - read[:, 0])[test["stat"]]
        return value < test["value"] if test["op"] == "<" else value > test["value"]

    def run(self, i, nodes):
        """Every draw of rival i through the plan, as INTERFACE.md says: harm, price paid, and the key signal at the end."""
        case, table = self.case, {n["id"]: n for n in nodes}
        harm, price, ends = np.empty((3, DRAWS))
        queue = [(nodes[0]["id"], 0, (), {}, 0.0, np.arange(DRAWS))]
        while queue:
            key, at, acts, results, spent, rows = queue.pop()
            if key == "end" or at >= case.horizon:
                signals, lost = self.course(i, acts)
                harm[rows], price[rows] = lost[rows].sum(axis=1), spent
                last = signals.get(case.key)
                ends[rows] = self._past[case.key][-1] if last is None else last[rows, -10:].mean(axis=1)
                continue
            n = table[key]
            if n["move"] in case.moves:
                acts, spent = (*acts, (n["move"], at)), spent + case.moves[n["move"]]["cost"]
            elif n["move"] in case.tests:
                t = case.tests[n["move"]]
                found = None if t["healthy"] is None else self.result(i, n["move"], acts, at)
                results, spent = results | {n["move"]: (at + t["after"], found)}, spent + case.offers[n["move"]]["cost"]
            at += n["wait"]
            holds = self.holds(i, n["if"], at, acts, results)[rows] if at < case.horizon else np.ones(len(rows), bool)
            queue += [(n[way], at, acts, results, spent, who) for way, who in (("then", rows[holds]), ("else", rows[~holds])) if len(who)]
        return harm, price, ends

    def play(self, nodes):
        """Expected loss, the harm in it, and the key signal's final means with their weights."""
        played = {i: self.run(i, nodes) for i, w in enumerate(self.odds) if w > 0}
        harm, price = (sum(float(self.odds[i] * p[j].mean()) for i, p in played.items()) for j in (0, 1))
        return *(float(f"{v:.{DIGITS}g}") for v in (harm + price, harm)), np.concatenate([p[2] for p in played.values()]), \
            np.repeat([self.odds[i] / DRAWS for i in played], DRAWS)


def _pruned(nodes, acts):
    """Without the looks and tests that turned out to lead to no act, whatever they show."""
    while True:
        idle = {n["id"] for n in nodes[1:] if n["move"] not in acts and n["then"] == n["else"] == "end"}
        if not idle:
            return nodes
        nodes = [dict(n, **{way: "end" if n[way] in idle else n[way] for way in ("then", "else")}) for n in nodes if n["id"] not in idle]
        nodes = [dict(n, **{"if": None}) if n["then"] == n["else"] == "end" else n for n in nodes]


@dataclass(frozen=True)
class Moment:
    """One point the plan could come to. `slots`: the ways out of earlier nodes that lead here. `open`: the node that
    leads here with nothing yet to look at, so that a look can be put into it."""
    at: int
    readings: tuple
    acts: tuple = ()
    tests: tuple = ()
    runs: object = None                # [rival, draw]: chance of each of the Stage's runs that comes here
    looked: int = 0                    # tick of the last look at the signals
    idle: int = 0                      # looks in a row that led to no move
    slots: tuple = ()
    open: dict | None = None
    problem: object = None             # what the Problem finder said when the signals were last looked at
    models: tuple | None = None        # EIC's own, and those from the LLM's chances, compiled on the same look


class Loop:
    """The main loop's Compiler, Reasoner and Planner, asked about moments ahead."""

    def __init__(self, ontology, case, account, chances):
        self.ontology, self.case, self.account, self.chances = ontology, case, account, chances
        self.settings, self.thoughts = Settings(), 0
        self.start = Moment(0, account.readings, problem=account.problem)

    def answers(self, moment):
        """(the moment with its models, EIC's Answer and the LLM's). The LLM spoke once, before anything was tried. Its
        chances are what it gave; what has been seen counts for or against them exactly as it does for EIC's own."""
        account, models = self.account, moment.models
        if models is None:
            grounding = replace(account.grounding, rebuild=None) if moment.looked else account.grounding
            models = [compile_models(self.ontology, account.brief, grounding, moment.readings, (), self.settings)]
            if self.chances:
                models.append(believing(models[0], self.chances))
        given = [reason(self.ontology, m, account.brief, moment.problem, self.case.stake, moment.readings, self.settings) for m in models]
        return replace(moment, models=tuple(models)), (given[0], *(Answer("llm", a.rivals, a.state, proven=False) for a in given[1:]))

    def think(self, moment):
        """What the Planner would do then: (its Plan, the moment with its models)."""
        case, account = self.case, self.account
        self.thoughts += 1
        moment = replace(moment, problem=moment.problem or account.find(moment.readings))
        moment, answers = self.answers(moment)
        used = {m for m, _ in moment.acts}
        closed = {k for k in case.moves if k in used or len(moment.acts) >= case.max_moves}
        closed |= {k for k in case.tests if k in moment.tests or len(moment.tests) >= case.max_tests}
        stake = replace(case.stake, permissions=case.allowed | dict.fromkeys(closed, "never"),
                        fallback=tuple(k for k in case.stake.fallback if k not in closed))
        return choose(answers, moment.models[0], account.brief, stake, moment.problem, moment.readings, self.settings), moment

    def grow(self, stage, given=()):
        """The tree, branches with most harm ahead first, until nothing more is worth doing or the nodes are used up. `given`: a
        plan to go on from where it ends, instead of starting at tick 0."""
        case, nodes, queue, count = self.case, [dict(n) for n in given], [], 0

        def add(moment, *new):
            nodes.extend(new)
            for n, way in moment.slots:
                n[way] = new[0]["id"]

        def wait_for(moments):
            nonlocal count
            for m in moments:
                chance = float(m.runs.sum())
                # With no act left to choose there is nothing to think about: a test would change nothing.
                if chance >= RARE and m.at < case.horizon - 1 and len(m.acts) < case.max_moves:
                    # Most harm still ahead first: a branch where all is well can go without more thought.
                    ahead = sum(float(m.runs[i] @ stage.course(i, m.acts)[1][:, m.at:].sum(axis=1)) for i in np.flatnonzero(m.runs.sum(axis=1)))
                    heapq.heappush(queue, (-float(f"{ahead:.{DIGITS}g}"), count, m))
                    count += 1
        start = replace(self.start, runs=np.tile(stage.odds[:, None] / DRAWS, (1, DRAWS)))
        wait_for(self._ends(start, nodes, stage) if given else [start])
        most = self.thoughts + min(THINK, WORK // (self.account.brief["ticks"] * (len(case.moves) + 1)))
        while queue and self.thoughts < most:
            _, _, now = heapq.heappop(queue)
            plan, now = self.think(now)
            room, taken, after = case.max_nodes - len(nodes), {n["id"] for n in nodes}, []
            name = next(f"n{i}" for i in range(len(nodes) + 1, 10**6) if not {f"n{i}", f"n{i}_low"} & taken)
            if plan.kind == "act" and room >= 1:
                n = node(name, plan.move, case.moves[plan.move]["ticks"])
                add(now, n)
                after = [self._later(now, n["wait"], plan.move, None, now.runs, ((n, "then"), (n, "else")), n)]
            elif plan.kind == "test" and room >= 2:
                after = self._test(now, plan.move, name, add, stage)
            elif plan.kind == "wait" and (now.open or room >= 1):
                look = self._look(now, stage)
                if look:
                    after = self._watch(now, look, name, add, stage)
            wait_for(after)
        return _pruned(nodes, case.moves)

    def _ends(self, start, nodes, stage):
        """Every moment at which this plan ends, with the runs that end there. A way out reached twice counts once."""
        case, table, out, met = self.case, {n["id"]: n for n in nodes}, [], set()
        queue = [(nodes[0], 0, (), {}, start.runs)]
        for _ in range(8 * case.max_nodes):
            if not queue:
                break
            n, at, acts, results, runs = queue.pop(0)
            if n["move"] in case.moves:
                acts = (*acts, (n["move"], at))
            elif n["move"] in case.tests:
                t = case.tests[n["move"]]
                found = None if t["healthy"] is None else [stage.result(i, n["move"], acts, at) for i in range(len(stage.rivals))]
                results = results | {n["move"]: (at, found)}
            at += n["wait"]
            if at >= case.horizon:
                continue
            seen = [{k: (begun + case.tests[k]["after"], None if found is None else found[i]) for k, (begun, found) in results.items()}
                    for i in range(len(stage.rivals))]
            holds = np.stack([stage.holds(i, n["if"], at, acts, seen[i]) for i in range(len(stage.rivals))])
            sides = [(("then",), holds), (("else",), ~holds)] if n["if"] else [(("then", "else"), holds)]
            for ways, side in sides:
                if not (runs * side).any():
                    continue
                if n[ways[0]] != "end":
                    queue.append((table[n[ways[0]]], at, acts, results, runs * side))
                elif (n["id"], ways) not in met:
                    met.add((n["id"], ways))
                    out.append(self._ended(start, n, ways, at, acts, results, runs * side, stage))
        return out

    def _ended(self, start, n, ways, at, acts, results, runs, stage):
        """The moment after a way out, once every move begun has had its time: its signals not looked at yet."""
        case, offers, last = self.case, self.account.brief["moves"], start.readings[-1].tick
        done = {}
        for move, begun in [*acts, *((k, b) for k, (b, _) in results.items())]:
            report, found = {}, results.get(move, (0, None))[1]
            if found is not None:
                odd = np.stack([stage.odd(move, f) for f in found])
                report = dict(report="abnormal" if (runs * odd).sum() > runs.sum() / 2 else "normal")
            done.setdefault(last + begun + offers[move]["ticks"], []).append(dict(move=move, arguments={}, done=True) | report)
        end = max([last + max(at, 1), *done])
        if not n["if"]:
            n["wait"] += end - last - at                      # so what follows can begin where the moment stands
        past = (*start.readings, *(Reading(t, {}, tuple(done.get(t, ()))) for t in range(last + 1, end + 1)))
        return replace(start, at=end - last if not n["if"] else at, readings=past, acts=acts, tests=tuple(results), runs=runs,
                       slots=tuple((n, way) for way in ways), open=None if n["if"] else n)

    def _later(self, now, ticks, move, found, runs, slots, open=None):
        """The moment after a move or test, its signals not looked at yet: missing, not guessed."""
        past = list(now.readings)
        past[-1] = replace(past[-1], asked=dict(move=move, arguments={}, status="started"))
        first = past[-1].tick + 1
        past += [Reading(t, {}) for t in range(first, first + ticks)]
        past[-1] = replace(past[-1], results=(dict(move=move, arguments={}, done=True) | ({} if found is None else dict(report=found)),))
        acts, tests = (now.acts, (*now.tests, move)) if move in self.case.tests else ((*now.acts, (move, now.at)), now.tests)
        return replace(now, at=now.at + ticks, readings=tuple(past), acts=acts, tests=tests, runs=runs, idle=0, slots=slots, open=open)

    def _test(self, now, move, name, add, stage):
        """The test, then a branch for each report. Where abnormal could lie on either side, both sides are asked."""
        t, ticks = self.case.tests[move], self.account.brief["moves"][move]["ticks"]
        if t["healthy"] is None:
            return []
        gap = max(CLEAR * t["noise"], 1e-9)
        first = node(name, move, ticks, condition(move, "last", 1, ">", t["healthy"] + gap))
        found = np.stack([stage.result(i, move, now.acts, now.at) for i in range(len(stage.rivals))])
        if move in stage.claims:
            op, limit, _ = stage.claims[move]
            first["if"].update(op=op, value=limit)
            new, odd, fine = [first], ((first, "then"),), ((first, "else"),)
        else:
            low = node(name + "_low", "wait", 0, condition(move, "last", 1, "<", t["healthy"] - gap))
            first["else"] = low["id"]
            new, odd, fine = [first, low], ((first, "then"), (low, "then")), ((low, "else"),)
        add(now, *new)
        shown = stage.odd(move, found)
        return [self._later(now, ticks, move, "abnormal", now.runs * shown, odd), self._later(now, ticks, move, "normal", now.runs * ~shown, fine)]

    # --- look at the signals ----------------------------------------------------------------------------
    def _look(self, now, stage):
        """(tick, signal, op, limit) at which acting on what is seen saves most, or None if no look is worth it.

        A run is worth acting on by the harm still ahead of it once another repair works, times the chance that the
        repair is the right one, less its cost. All runs beyond the limit are acted on, right or wrong."""
        case, tried, here = self.case, {m for m, _ in now.acts}, np.flatnonzero(now.runs.sum(axis=1))
        left = [k for k in case.repairs if k not in tried]
        if not left or len(now.acts) >= case.max_moves:
            return None
        right = min(1.0, (case.max_moves - len(now.acts)) / len(left))
        lead, cost = min(case.moves[k]["ticks"] for k in left), min(case.moves[k]["cost"] for k in left)
        # A look needs new readings, and each one that changed nothing doubles the time to the next.
        first = max(now.at, 1, now.looked + OVER * 2 ** now.idle if now.looked else 0)
        if first >= case.horizon:
            return None
        spots = (np.unique(np.geomspace(1, max(case.horizon - first, 1), LOOKS).round().astype(int)) - 1 + first).tolist()
        lost = np.stack([stage.course(i, now.acts)[1] for i in here])                                 # [rival, draw, tick]
        fixes = np.array([right if stage.rivals[i].cause in left else 0.0 for i in here])[:, None]
        best = (0.0, None)
        for at in spots:
            worth = (now.runs[here] * (fixes * lost[:, :, at + lead:].sum(axis=2) - cost)).ravel()
            for k in case.seen:
                read = np.stack([self._read(stage, i, now.acts, k, at) for i in here]).ravel()
                order = np.argsort(read, kind="stable")
                values, below = read[order], np.cumsum(worth[order])
                for op, gains in (("<", below[:-1]), (">", below[-1] - below[:-1])):
                    j = int(np.argmax(np.round(gains, DIGITS)))
                    if gains[j] > best[0] * (1 + 1e-6) + 1e-6:
                        best = float(gains[j]), (at, k, op, float(f"{(values[j] + values[j + 1]) / 2:.4g}"))
        return best[1]

    @staticmethod
    def _read(stage, i, acts, k, at):
        end = stage.case.length + at
        return stage.seen(i, acts, k)[:, end - OVER:end].mean(axis=1)

    def _watch(self, now, look, name, add, stage):
        """A look, then a branch for each side, with the readings that side's runs show on average."""
        case, (at, k, op, limit) = self.case, look
        test, here = condition(k, "mean", OVER, op, limit), np.flatnonzero(now.runs.sum(axis=1))
        if now.open:
            n = now.open
            n.update(wait=n["wait"] + at - now.at, **{"if": test})
        else:
            n = node(name, "wait", at - now.at, test)
            add(now, n)
        read = np.stack([self._read(stage, i, now.acts, k, at) for i in range(len(stage.rivals))])
        shown, out = read < limit if op == "<" else read > limit, []
        for way, runs in (("then", now.runs * shown), ("else", now.runs * ~shown)):
            chance = float(runs.sum())
            if chance < RARE:
                continue
            course = {s: sum(runs[i] @ stage.course(i, now.acts)[0][s] for i in here) / chance for s in stage.course(here[0], now.acts)[0]}
            since = now.models[0][0].rebuilt_at or 0          # what was seen of a system no longer there stays out
            past = {r.tick: r if r.tick >= since else replace(r, signals={}) for r in now.readings}
            for t in range(at):                       # a signal shown late is known only up to its delay
                tick = case.length + t
                past[tick] = replace(past.get(tick) or Reading(tick, {}),
                                     signals={s: float(v[t]) if t < at - case.delay[s] else None for s, v in course.items()})
            out.append(replace(now, at=at, looked=at, idle=now.idle + (now.open is None), readings=tuple(past[t] for t in sorted(past)), runs=runs, slots=((n, way),),
                               open=None, problem=None, models=None))
        return out
