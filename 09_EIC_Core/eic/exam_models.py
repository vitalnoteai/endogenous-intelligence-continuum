"""Boxes 1 and 2 for an outside exam's system: the packet becomes the brief, the stake, the readings and the facts
that the Compiler, Reasoner and Planner of the main loop work from.

There are no practice cases for the system. What practice would have taught is stated in the packet instead, and goes
to the Compiler as such: how noisy each signal is, what a move changes in a healthy system and for how long, where
harm begins and what it is worth. Which cause a test points to is stated nowhere. It is taken from the LLM's plan, or
from words that a test's name shares with a repair's, and is trusted only so far.

Input faults: a field that must be readable and is not raises Unusable. A move or test with an unreadable cost,
delay or permission is unknown, so it is not permitted. A missing reading stays None.
"""
import math
import re

import numpy as np

from . import permissions
from .compiler import NONE, UNKNOWN
from .contracts import Reading, Role, Settings, Stake
from .exam import number
from .grounder import REGULATED, RESERVE, ground
from .problem_finder import BASE, UNKNOWN_NOISE, find

LONGEST = 500         # ticks of horizon or history: beyond this the packet is not believed
RECENT = 60           # readings used, the latest: the Compiler tries every tick of them as the start of the fault
MOST = 30             # signals, moves or tests, for the same reason
TRUST = 0.6           # an LLM's lead is taken as right more often than not, and no more: it is unproven
RIGHT = 0.8           # chance that a test said to point to a cause does so: halfway from that trust to certain
LAPSE = 0.01          # chance that a test reads abnormal with nothing wrong: noise three widths out, or a slip
FEW = 8.0             # "a few ticks ago", which is all the exam's own words say of when a fault began
MOVED = 3.0           # gap, in normal noise, at which the key signal is taken to have moved, and shows which way is bad
LAG = 4               # ticks between the two groundings whose reserves are compared
IRREVERSIBLE = re.compile(r"irreversib|(cannot|can't|can not) be (undone|reversed)", re.I)
LIMIT = re.compile(r"\b(below|under|less than|above|over|exceeds?|exceeding|more than|greater than)\s+(?:about |around )?"
                   r"(-?\d+(?:\.\d+)?)", re.I)
FALLS, RISES = re.compile(r"below|under|less|short|run dry|run out", re.I), re.compile(r"above|over|exceed|more|greater|excess", re.I)


class Unusable(ValueError):
    """The packet cannot be read well enough to act on."""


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
        self.length = min(lengths.pop(), RECENT)
        self.seen, self.noise, self.delay = {}, {}, {}
        for k, row in rows.items():
            if isinstance(given.get(k), list):
                self.seen[k] = [number(v) for v in given[k][-RECENT:]]
                spread = number(row.get("typical_noise"), 0)
                steps = np.abs(np.diff([v for v in self.seen[k] if v is not None]))
                self.noise[k] = max(spread if spread is not None else float(np.median(steps)) if len(steps) else 0.0, 1e-9)
                self.delay[k] = int(number(row.get("delay_ticks"), 0, LONGEST) or 0)

    def _actions(self, packet):
        offered, tests = _rows(packet.get("moves"), ("wait", "end")), _rows(packet.get("tests"), ("wait", "end"))
        both = offered.keys() & tests.keys()
        self.names, self.tests, rows, self.allowed = {}, {}, {}, {}
        for k, row in offered.items():
            text = " ".join(str(v) for v in row.values() if isinstance(v, str))
            undoable = not (row.get("reversible") is False or row.get("irreversible") is True or IRREVERSIBLE.search(text))
            after, lasts, cost = number(row.get("starts_working_after"), 0), number(row.get("lasts"), 0), number(row.get("cost_points"), 0)
            changes = row.get("measured_change_in_a_healthy_system")
            if None not in (after, cost):
                # A move begun at tick 0 with no delay works from tick 0 on, one tick after the last reading.
                rows[k] = dict(kind="act", options={}, cost=cost, reversible=undoable, ticks=math.ceil(after) + 1,
                               lasts=math.inf if lasts is None else math.ceil(lasts))
                if isinstance(changes, dict):
                    rows[k]["changes"] = {s: v for s in changes if s in self.seen and (v := number(changes[s])) is not None}
            self.allowed[k] = "ask" if row.get("allowed") is True and undoable and k not in self.forbidden and k not in both else "never"
            self.names[k] = str(row.get("name", ""))
        for k, row in tests.items():
            cost, after = number(row.get("cost_points"), 0), number(row.get("result_after"), 0)
            healthy = number(row.get("reading_in_a_healthy_system"))
            if k not in both and k not in self.forbidden and row.get("allowed") is not False and None not in (cost, after):
                self.tests[k] = dict(healthy=healthy, noise=number(row.get("typical_noise"), 0) or 0.0, after=math.ceil(after))
                rows[k] = dict(kind="test", options={}, cost=cost, reversible=True, ticks=max(1, math.ceil(after)))
                self.names[k] = str(row.get("name", ""))
                self.allowed[k] = "free"
        self.offers = rows
        # "allowed" in the packet is the person's own yes, given in advance, also for when time runs out.
        self.stake = Stake(REGULATED, self.words, permissions=self.allowed, max_tries=1)
        now = (Reading(0, {}),)
        self.moves = {k: m for k, m in rows.items() if m["kind"] == "act"
                      and permissions.check(self.stake, dict(moves=rows), k, {}, now, approved=True).ok}
        self.offers = {k: m for k, m in rows.items() if k in self.moves or k in self.tests}
        self.stake = Stake(REGULATED, self.words, permissions=self.allowed, max_tries=1,
                           fallback=("wait", *sorted(self.moves, key=lambda k: (self.moves[k]["cost"], k))))
        self.repairs = [k for k, m in self.moves.items() if m["lasts"] == math.inf]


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


def abnormal(case, claims, names, test, cause):
    """Chance that a test reads abnormal when this is what is wrong. `claims`: {test: ("<" or ">", limit, moves it points
    to)} from the LLM's plan. `names`: {test: repairs whose words it shares}."""
    if cause == NONE:
        return LAPSE
    points = claims[test][2] if test in claims else names[test]
    return 0.5 if not points else RIGHT if cause in points else 1 - RIGHT


class Account:
    """What the history supports: the Problem finder's and Grounder's findings, and the brief the Compiler works from."""

    def __init__(self, case, ontology, claims):
        self.case = case
        names, repairs = list(case.seen), {k: case.names[k] for k in case.repairs}
        self.odd = {t: {c: abnormal(case, claims, linked(case, {t: case.names[t]}, repairs), t, c) for c in [*repairs, NONE, UNKNOWN]}
                    for t in case.tests}
        moves = {k: dict(m, reports={c: dict(abnormal=p, normal=1 - p) for c, p in self.odd[k].items()})
                 if k in self.odd and case.tests[k]["healthy"] is not None else m for k, m in case.offers.items()}
        self.brief = dict(signals=names, moves=moves, ticks=case.length + case.horizon, tick_seconds=1)
        # The Problem finder expects noise as a share of normal; on this scale the packet's own noise is exactly that.
        self._middle = {k: float(np.median([v for v in case.seen[k][:max(BASE, case.length // 3)] if v is not None] or [0.0])) for k in names}
        shown = tuple(Reading(t, {k: case.seen[k][t] for k in names}) for t in range(case.length))
        self.problem = self.find(shown)
        self.grounding = ground(ontology, self.brief, case.stake, shown, Settings())
        early = ground(ontology, self.brief, case.stake, shown[:-LAG], Settings()).hidden.get(RESERVE)
        now = self.grounding.hidden.get(RESERVE)
        self.reserve = now[0] if now else None
        self.trend = (now[0] - early[0]) / LAG if now and early else None
        # Which signal must not fail is stated, so its role is not left to the Grounder.
        self.grounding.roles[case.key] = Role(REGULATED, 1.0, ((REGULATED, 1.0),))
        self.brief["stated"] = dict(noise=case.noise, begun=(case.length - 1, FEW), harm=self._harm())
        # The Compiler reasons on when things happened: a reading that comes late is put back at its own moment.
        self.readings = tuple(Reading(t, {k: v[t + case.delay[k]] if t + case.delay[k] < case.length else None
                                          for k, v in case.seen.items()}) for t in range(case.length))

    def find(self, readings):
        case = self.case
        scaled = tuple(Reading(r.tick, {k: None if v is None else 1 + UNKNOWN_NOISE * (v - self._middle[k]) / case.noise[k]
                                        for k, v in r.signals.items()}, r.results, r.busy, r.asked) for r in readings)
        return find(self.brief, case.stake, scaled, (), Settings())

    def _harm(self):
        """Where harm begins, which way is bad, and the size of a total loss, from the packet's own words."""
        case, key = self.case, self.case.key
        found, noise = LIMIT.search(case.words), case.noise[key]
        since = self.problem.since if self.problem.since is not None else case.length - BASE
        since = int(np.clip(since, BASE, max(BASE, case.length - 3)))
        known = [v for v in case.seen[key][:since] if v is not None] or [v for v in case.seen[key] if v is not None] or [0.0]
        base = float(np.mean(known))
        gap = (float(np.mean([v for v in case.seen[key] if v is not None][-3:] or [base])) - base) / noise
        if found:
            limit, worse = float(found[2]), -1 if FALLS.search(found[1]) else 1
        else:
            falls, rises = bool(FALLS.search(case.words)), bool(RISES.search(case.words))
            worse = (1 if rises else -1) if falls != rises else int(np.sign(gap)) if abs(gap) > MOVED else -1
            limit = base + worse * MOVED * noise                       # unknown: taken as leaving normal
        # What counts as a total loss is stated nowhere: taken as past the limit by the limit's own size, so below it, zero.
        return dict(signal=key, limit=limit, worse=worse, whole=max(abs(limit), 3 * noise), price=max(case.price, 1e-9))

    def partner(self, chances, weight):
        """The LLM's reply as chances of each cause, or None if it says nothing about one. `weight`: how far its plan
        leans on each move. A part it suspects stands for the repairs whose words it shares."""
        case, said = self.case, {k: w for k, w in weight.items() if k in self.case.repairs}
        for part, moves in linked(case, case.parts, {k: case.names[k] for k in case.repairs}).items():
            for k in moves:
                said[k] = said.get(k, 0.0) + (chances or {}).get(part, 0.0)
        if not said or not sum(said.values()):
            return None
        none = (chances or {}).get(NONE, 0.0)
        return {NONE: none} | {k: (1 - none) * w / sum(said.values()) for k, w in said.items()}
