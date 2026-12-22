"""Boxes 1 to 4 for an outside exam's system: read the packet, then say how each rival account would play out.

There are no practice cases for the system, so nothing here says which part a move repairs. What is used:
  Problem finder  is something wrong, and since when
  Grounder        which signal is effort, store or function (BCSO), and the reserve left: that tells whether a
                  key signal that still holds is about to fail, and which signals are decoys
  reserve.py      how a shortfall grows once the store no longer supports the demand
  permissions     the packet's allowed and forbidden moves, in the four states

A rival is "none", one offered repair being the right one, or "other" (no offered move repairs it). `Rivals.play`
runs a whole plan in each of them as the interface says, noise included, and gives expected harm plus cost.

Input faults: a field that must be readable and is not raises Unusable. A move or test with an unreadable cost,
delay or permission is unknown, so it is not permitted. A missing reading stays None.
"""
import math
import re

import numpy as np
from scipy.stats import norm

from . import permissions, reserve
from .contracts import Reading, Settings, Stake
from .grounder import CAPACITY, EFFORT, POOL, REGULATED, RESERVE, ground
from .problem_finder import BASE, UNKNOWN_NOISE, find

LONGEST = 1000        # ticks of horizon or history that will be played: beyond this the packet is not believed
MOST = 50             # signals, moves or tests, for the same reason
TRUST = 0.6           # an LLM's lead is taken as right more often than not, and no more: it is unproven
OTHER = 0.1           # chance that no offered move repairs what is wrong
NAMED = 3.0           # odds for a move whose name shares a rare word with what is suspected
FAULT = 0.35, 0.95    # chance something is broken when no gap, or a plain one, is seen: exams ask about faults
PLAIN = 3.0, 8.0      # gaps, in normal noise, at which those two hold; 8 is the Problem finder's alarm level
RECOVERS = 4.0        # ticks for a repaired signal to come back by 63%: unknown, so short beside a case
LAG = 4               # ticks between the two groundings whose reserves are compared
DOUBT = 0.5           # a measured runway is good to about a factor of e^0.5: one trend, two estimates
DRAWS = 16            # noisy runs of a plan in each rival
IRREVERSIBLE = re.compile(r"irreversib|(cannot|can't|can not) be (undone|reversed)", re.I)
LIMIT = re.compile(r"\b(below|under|less than|above|over|exceeds?|exceeding|more than|greater than)\s+(?:about |around )?"
                   r"(-?\d+(?:\.\d+)?)", re.I)
FALLS, RISES = re.compile(r"below|under|less|short|run dry|run out", re.I), re.compile(r"above|over|exceed|more|greater|excess", re.I)


class Unusable(ValueError):
    """The packet cannot be read well enough to act on."""


def number(value, low=-1e15, high=1e15):
    """A finite number in range, or None."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if low <= value <= high else None


def _rows(value, words):
    """{id: row} for a list of things with ids. An id used twice contradicts itself, so neither is kept."""
    out, twice = {}, set()
    for row in value if isinstance(value, list) else ():
        key = row.get("id") if isinstance(row, dict) else None
        if isinstance(key, str) and key and key not in words:
            twice |= {key} & out.keys()
            out[key] = row
    if len(out) > MOST:
        raise Unusable("too many entries to consider")
    return {k: v for k, v in out.items() if k not in twice}


def _need(value, why):
    if value is None:
        raise Unusable(why)
    return value


class Case:
    """The packet, checked."""

    def __init__(self, packet):
        if not isinstance(packet, dict):
            raise Unusable("no packet")
        self.words = packet.get("must_not_fail") if isinstance(packet.get("must_not_fail"), str) else ""
        self.horizon = int(_need(number(packet.get("horizon_ticks"), 1, LONGEST), "no readable horizon"))
        scoring = packet.get("scoring") if isinstance(packet.get("scoring"), dict) else {}
        self.price = _need(number(scoring.get("harm_points_per_tick_of_total_loss"), 0), "harm has no readable price")
        self._limits(packet.get("limits"))
        self._signals(packet)
        parts = packet.get("parts_that_can_fail")
        self.parts = {k: str(v) for k, v in parts.items() if k != "none"} if isinstance(parts, dict) else {}
        if len(self.parts) > MOST:
            raise Unusable("too many parts to consider")
        self._actions(packet)

    def _limits(self, limits):
        limits = _need(limits if isinstance(limits, dict) else None, "no readable limits")
        self.max_moves, self.max_tests, self.max_nodes = (
            int(_need(number(limits.get(k), 0), f"{k} cannot be read")) for k in ("max_moves", "max_tests", "max_plan_nodes"))
        self.max_moves, self.max_tests = min(self.max_moves, MOST), min(self.max_tests, MOST)
        self.forbidden = limits.get("forbidden_moves", [])
        if not isinstance(self.forbidden, list) or not all(isinstance(f, str) for f in self.forbidden):
            raise Unusable("the forbidden moves cannot be read")

    def _signals(self, packet):
        rows = _rows(packet.get("signals"), ())
        history = packet.get("history") if isinstance(packet.get("history"), dict) else {}
        given = history.get("readings") if isinstance(history.get("readings"), dict) else {}
        self.key = _need(next((k for k, r in rows.items() if r.get("key") is True), None), "no key signal")
        lengths = {len(v) for v in given.values() if isinstance(v, list)}
        if len(lengths) != 1 or not 2 <= max(lengths) <= LONGEST or not isinstance(given.get(self.key), list):
            raise Unusable("the history cannot be read")
        self.length = lengths.pop()
        self.seen, self.noise, self.delay = {}, {}, {}
        for k, row in rows.items():
            if isinstance(given.get(k), list):
                self.seen[k] = [number(v) for v in given[k]]
                spread = number(row.get("typical_noise"), 0)
                steps = np.abs(np.diff([v for v in self.seen[k] if v is not None]))
                self.noise[k] = max(spread if spread is not None else float(np.median(steps)) if len(steps) else 0.0, 1e-9)
                self.delay[k] = int(number(row.get("delay_ticks"), 0, LONGEST) or 0)

    def _actions(self, packet):
        offered, tests = _rows(packet.get("moves"), ("wait", "end")), _rows(packet.get("tests"), ("wait", "end"))
        both = offered.keys() & tests.keys()
        self.names, self.tests, brief, allowed = {}, {}, {}, {}
        for k, row in offered.items():
            text = " ".join(str(v) for v in row.values() if isinstance(v, str))
            undoable = not (row.get("reversible") is False or row.get("irreversible") is True or IRREVERSIBLE.search(text))
            lasts = number(row.get("lasts"), 0)
            changes = row.get("measured_change_in_a_healthy_system")
            changes = changes if isinstance(changes, dict) else {}
            brief[k] = dict(kind="act", options={}, cost=number(row.get("cost_points"), 0), reversible=undoable,
                            ticks=number(row.get("starts_working_after"), 0), lasts=math.inf if lasts is None else lasts,
                            changes={s: v for s in changes if s in self.seen and (v := number(changes[s])) is not None})
            allowed[k] = "ask" if row.get("allowed") is True and undoable and k not in self.forbidden and k not in both else "never"
            self.names[k] = str(row.get("name", ""))
        # "allowed" in the packet is the person's own yes, given in advance.
        self.stake = Stake(REGULATED, self.words, permissions=allowed, max_tries=1)
        now = (Reading(0, {}),)
        self.moves = {k: m for k, m in brief.items() if m["ticks"] is not None and m["cost"] is not None
                      and permissions.check(self.stake, dict(moves=brief), k, {}, now, approved=True).ok}
        self.refused = offered.keys() - self.moves.keys()
        for k, row in tests.items():
            test = dict(cost=number(row.get("cost_points"), 0), ticks=number(row.get("result_after"), 0),
                        healthy=number(row.get("reading_in_a_healthy_system")), noise=number(row.get("typical_noise"), 0))
            if k not in both and k not in self.forbidden and row.get("allowed") is not False and None not in (test["cost"], test["ticks"]):
                self.tests[k] = test
                self.names[k] = str(row.get("name", ""))
                allowed[k] = "free"


def _tokens(text):
    return {w[:5] for w in re.findall(r"[a-z]{3,}", text.lower())}


def linked(case, left, right):
    """{left id: right ids whose words share a word that is rare among them}. Names are a hint, never proof."""
    words = {k: _tokens(f"{k} {v}".replace("_", " ")) for k, v in right.items()}
    count = {}
    for found in words.values():
        for w in found:
            count[w] = count.get(w, 0) + 1
    return {k: {r for r, found in words.items() if any(count[w] == 1 for w in found & _tokens(f"{k} {v}".replace("_", " ")))}
            for k, v in left.items()}


class Picture:
    """What the history supports: the Problem finder's and Grounder's findings, as a path for each signal."""

    def __init__(self, case, ontology):
        self.case, settings = case, Settings()
        names = list(case.seen)
        rows = [{k: case.seen[k][t] for k in names} for t in range(case.length)]
        offers = case.moves | {k: dict(t, kind="test", options={}, reversible=True) for k, t in case.tests.items()}
        brief = dict(signals=names, moves=offers, ticks=case.length + case.horizon, tick_seconds=1)
        # The Problem finder expects noise as a share of normal; on this scale the packet's own noise is exactly that.
        middle = {k: float(np.median([v for v in case.seen[k][:max(BASE, case.length // 3)] if v is not None] or [0.0])) for k in names}
        scaled = tuple(Reading(t, {k: None if v is None else 1 + UNKNOWN_NOISE * (v - middle[k]) / case.noise[k]
                                   for k, v in row.items()}) for t, row in enumerate(rows))
        self.problem = find(brief, case.stake, scaled, (), settings)
        readings = tuple(Reading(t, row) for t, row in enumerate(rows))
        self.grounding = ground(ontology, brief, case.stake, readings, settings)
        since = self.problem.since if self.problem.since is not None else case.length - BASE
        since = int(np.clip(since, BASE, max(BASE, case.length - 3)))
        self.age = max(1, case.length - since)
        self.base, self.now, self.slope, self.gap = {}, {}, {}, {}
        for k in names:
            self._path(k, since)
        self.sick = self._sick()
        self._limit()
        if self.slope[case.key] * self.bad < 0:
            self.slope[case.key] = 0.0                   # getting better by itself is not a thing to count on
        self.runways = self._runways(ontology, brief, readings, settings)

    def _path(self, k, since):
        values, noise = np.array([math.nan if v is None else v for v in self.case.seen[k]]), self.case.noise[k]
        known = ~np.isnan(values)
        before, after = values[:since][known[:since]], np.flatnonzero(known[since:]) + since
        self.base[k] = base = float(np.mean(before)) if len(before) else float(np.nanmean(values)) if known.any() else 0.0
        self.now[k], self.slope[k] = base, 0.0
        if len(after) >= 3:
            x, y = after[-8:] - self.case.length, values[after[-8:]]
            slope, _ = np.polyfit(x, y, 1)
            error = noise / math.sqrt(float(np.sum((x - x.mean())**2)))
            if abs(slope) > 2 * error:                                     # else it has settled, or never moved
                self.slope[k] = float(slope)
            self.now[k] = float(np.mean(y[-3:]) + self.slope[k] * -float(np.mean(x[-3:])))
        self.gap[k] = (self.now[k] - base) / noise

    def _sick(self):
        """Chance that something is broken."""
        if self.problem.present is None or self.problem.gap is None:
            return sum(FAULT) / 2
        return float(np.interp(self.problem.gap, PLAIN, FAULT))

    def _limit(self):
        """Where harm begins, which way is bad, and the size of a total loss, from the packet's own words."""
        key, found = self.case.key, LIMIT.search(self.case.words)
        base = self.base[key]
        self.known_limit = bool(found)
        if found:
            self.limit = float(found[2])
            self.bad = -1 if FALLS.search(found[1]) else 1
        else:
            falls, rises = bool(FALLS.search(self.case.words)), bool(RISES.search(self.case.words))
            moved = abs(self.gap[key]) > PLAIN[0]
            self.bad = (1 if rises else -1) if falls != rises else int(np.sign(self.gap[key])) if moved else -1
            self.limit = base + self.bad * 3 * self.case.noise[key]        # unknown: taken as leaving normal
        span = abs(self.limit) if self.bad < 0 else abs(self.limit - base)
        self.span = max(span, 3 * self.case.noise[key])

    def _runways(self, ontology, brief, readings, settings):
        """[(chance, ticks until the store no longer covers demand, share of capacity then lost per tick)].

        A signal's chance of being a store is the Grounder's, from BCSO links. The chances left over, up to 1,
        belong to "no measured runway"."""
        found = []
        for k, role in self.grounding.roles.items():
            chance = sum(p for c, p in role.ranked if c in (POOL, CAPACITY, RESERVE))
            if chance > 0 and self.slope[k] * self.base[k] < 0:
                share = -self.slope[k] / self.base[k]
                found.append((chance, max(0.0, self.now[k] / self.base[k] / share), share))
        now = self.grounding.hidden.get(RESERVE)
        early = ground(ontology, brief, self.case.stake, readings[:-LAG], settings).hidden.get(RESERVE)
        if now and early and early[0] > now[0]:
            share = (early[0] - now[0]) / LAG
            found.append((min(r.sure for r in self.grounding.roles.values() if r.role == EFFORT), max(0.0, now[0] / share), share))
        total = max(1.0, sum(f[0] for f in found))
        return sorted(((c / total, t, d) for c, t, d in found), key=lambda f: f[1])

    def counts(self, k):
        """How surely a signal has any role in the system, rather than being a decoy."""
        return 1.0 if k == self.case.key else sum(p for _, p in self.grounding.roles[k].ranked)

    def relief(self, move):
        """Share of the fault's progress a move holds off, from its measured effect on the signals that count."""
        gap, push = (np.array([self.counts(k) * v.get(k, 0.0) / size for k, size in self.case.noise.items()
                               if abs(self.gap[k]) > PLAIN[0] or k == self.case.key])
                     for v in ({k: g * self.case.noise[k] for k, g in self.gap.items()}, move["changes"]))
        return float(np.clip(-(gap @ push) / max(gap @ gap, 1.0), 0.0, 1.0))

    def helps(self, move):
        """Does its measured effect push the key signal the right way, or relieve the signals the fault has moved?"""
        key = self.case.key
        return -self.bad * move["changes"].get(key, 0.0) > self.case.noise[key] or self.relief(move) > 0.2

    def marker(self):
        """The signal that shows soonest whether a repair worked: still moving, and with a role in the system."""
        ready = [k for k in self.slope if self.slope[k] and self.counts(k) > 0.5]
        return max(ready, key=lambda k: self.counts(k) * abs(self.slope[k]) / self.case.noise[k], default=None)


class Rivals:
    """Every account of what is wrong, with its odds, able to run a plan."""

    def __init__(self, case, picture, reply_order, suspects, claims):
        """`reply_order`: {move: weight} the LLM leans on. `claims`: {test: ("<" or ">", limit, moves it points to)}."""
        self.case, self.picture, self.claims = case, picture, claims
        self.repairs = [k for k, m in case.moves.items() if m["lasts"] == math.inf or not picture.helps(m)]
        flat = {k: 1.0 for k in self.repairs}
        for part, moves in linked(case, case.parts, {k: case.names[k] for k in self.repairs}).items():
            for k in moves:
                flat[k] = max(flat[k], NAMED)                       # a repair is usually named after what it repairs
                if part in suspects:
                    reply_order[k] = reply_order.get(k, 0.0) + suspects[part]
        said = {k: v for k, v in reply_order.items() if k in flat}
        total, trust = sum(said.values()), TRUST if sum(said.values()) > 0 else 0.0
        self.odds = {"none": 1 - picture.sick, "other": picture.sick * (OTHER if flat else 1.0)}
        for k in flat:
            share = (1 - trust) * flat[k] / sum(flat.values()) + (trust * said.get(k, 0.0) / total if trust else 0.0)
            self.odds[k] = picture.sick * (1 - OTHER) * share
        self.names = {t: linked(case, {t: case.names[t]}, {k: case.names[k] for k in self.repairs})[t] for t in case.tests}
        self._ticks = np.arange(case.horizon + 1)
        self._relief = {k: picture.relief(m) for k, m in case.moves.items()}

    def abnormal(self, test, cause):
        """Chance that a test reads abnormal under this account."""
        if cause == "none":
            return 0.0
        points = set(self.claims[test][2]) if test in self.claims else self.names[test]
        if not points:
            return 0.5
        trust = (1 + TRUST) / 2
        return trust if cause in points else 1 - trust

    def run(self, nodes, cause, rng, life):
        """One run as INTERFACE.md says: (harm plus cost, mean of the key signal over the last ten ticks)."""
        case, seen = self.case, self.picture
        self._life = life
        table, node, at, spent, acts, results = {n["id"]: n for n in nodes}, nodes[0], 0, 0.0, [], {}
        cured, clock = None, self._clock(acts, None, cause)
        for _ in range(4 * case.horizon + len(nodes)):
            move = node["move"]
            if move in case.moves:
                spent += case.moves[move]["cost"]
                acts.append((move, at + case.moves[move]["ticks"]))
                if move == cause and cured is None:
                    cured = acts[-1][1]
                clock = self._clock(acts, cured, cause)
            elif move in case.tests:
                spent += case.tests[move]["cost"]
                results[move] = at + case.tests[move]["ticks"], self._result(move, cause, cured is not None and cured <= at, rng)
            at += node["wait"]
            if at >= case.horizon:
                break
            follow = node["then"] if self._holds(node["if"], at, clock, acts, cured, results, rng) else node["else"]
            if follow == "end":
                break
            node = table[follow]
        path = self._signal(case.key, self._ticks[:-1] + 1, clock, acts, cured)
        lost = np.clip(seen.bad * (path - seen.limit) / seen.span, 0, 1)
        return float(lost.sum()) * case.price + spent, float(np.mean(path[-10:]))

    def _clock(self, acts, cured, cause):
        """How far the fault has progressed by each tick, in ticks of its own untreated course."""
        if cause == "none":
            return None
        rate = np.ones(len(self._ticks))
        for move, start in acts:
            m = self.case.moves[move]
            rate[(self._ticks > start) & (self._ticks <= start + m["lasts"])] -= self._relief[move]
        rate = np.maximum(rate, 0)
        if cured is not None:
            rate[self._ticks > cured] = 0
        rate[0] = 0
        return np.cumsum(rate)

    def _signal(self, k, ticks, clock, acts, cured):
        case, seen = self.case, self.picture
        ticks, (runway, drain) = np.asarray(ticks), self._life
        ahead = np.clip(ticks, 0, case.horizon)
        broken = clock is not None
        far = clock[ahead] if broken else ahead
        off = (seen.now[k] - seen.base[k] + seen.slope[k] * np.where(ticks < 0, ticks, far)) if broken else np.zeros(len(ticks))
        if k == case.key and broken:
            # Past the runway the store supports less than demand: the shortfall is a negative reserve.
            short = reserve.reserve(capacity=1 - drain * np.maximum(0.0, far - runway), demand=1.0)
            whole = abs(seen.limit - seen.base[k]) + seen.span             # from normal to a total loss
            off = off - seen.bad * np.clip(short, -1, 0) * whole
        if cured is not None and broken:
            off = off * np.exp(-np.maximum(ticks - cured, 0) / RECOVERS)
        for move, start in acts:
            m = case.moves[move]
            off = off + m["changes"].get(k, 0.0) * ((ticks > start) & (ticks <= start + m["lasts"]))
        return seen.base[k] + off

    def _result(self, test, cause, cured, rng):
        t = self.case.tests[test]
        odd = rng.random() < self.abnormal(test, "none" if cured else cause)
        if t["healthy"] is None:
            return None
        noise = t["noise"] or 0.0
        size = max(4 * noise, 1e-9)
        side = 1
        if test in self.claims:                                     # abnormal is the side the LLM's own limit marks out
            _, limit, _ = self.claims[test]
            side, size = (1 if limit >= t["healthy"] else -1), max(2 * abs(limit - t["healthy"]), size)
        return t["healthy"] + (side * size if odd else 0.0) + noise * rng.standard_normal()

    def _holds(self, test, at, clock, acts, cured, results, rng):
        if test is None:
            return True
        name, value = test["signal"], None
        if name in self.case.tests:
            ready, found = results.get(name, (math.inf, None))
            value = found if ready <= at else None
            if test["stat"] == "change" and value is not None:
                value = 0.0
        elif name in self.case.seen:
            last = at - self.case.delay[name]
            ticks = np.arange(last - max(1, min(test["over"], self.case.length)) + 1, last + 1)
            read = self._signal(name, ticks, clock, acts, cured) + self.case.noise[name] * rng.standard_normal(len(ticks))
            value = dict(last=read[-1], mean=read.mean(), change=read[-1] - read[0])[test["stat"]]
        return value is not None and (value < test["value"] if test["op"] == "<" else value > test["value"])

    def _lives(self):
        """(ticks until the system stops holding, share of its capacity lost per tick after that), one per draw.

        Holding now is not evidence of holding later. With no measured runway, a fault that has lasted `age` ticks
        without failure is as likely as not to fail within as many again: P(longer than t) = age / (age + t)."""
        lives, seen = [], self.picture
        for d in range(DRAWS):
            chance, place = (d + 0.5) / DRAWS, (d * 7 % DRAWS + 0.5) / DRAWS         # 7 has no factor in DRAWS: spread evenly
            for odds, ticks, share in seen.runways:
                if chance < odds:
                    f = math.exp(DOUBT * norm.ppf(place))
                    lives.append((ticks * f, share / f))
                    break
                chance -= odds
            else:
                left = seen.age * (1 / place - 1)
                lives.append((left, 1 / (seen.age + left)))
        return lives

    def play(self, nodes):
        """Expected loss, and the key signal's final means with their weights. The same draws serve every plan."""
        total, ends, weights, lives = 0.0, [], [], self._lives()
        for i, (cause, odds) in enumerate(self.odds.items()):
            for d in range(DRAWS if odds > 0 else 0):
                loss, end = self.run(nodes, cause, np.random.default_rng((i, d)), lives[d])
                total += odds * loss / DRAWS
                ends.append(end)
                weights.append(odds / DRAWS)
        return total, np.array(ends), np.array(weights)
