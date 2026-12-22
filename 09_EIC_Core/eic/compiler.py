"""Box 3 of the flow map, the Compiler (stage 2): roles and BCSO links in, working models that predict out.

  pull the links between the roles        equations.py
  turn each link into an equation         equations.py: LAWS, _pass()
  track pool, capacity and reserve        simulate(), by eic/reserve.py
  fit the numbers, with a range of error  _Case (this case), _Learned (practice cases)
  several fit equally well: keep them     one Model per cause, odds spread over them
  the system itself has changed: rebuild  _Case._settle()

Practice teaches most of the numbers. What the person who gave the brief has measured is taken as stated instead:
  brief["stated"]   noise: {signal: spread of one reading}, begun: (last tick by which anything wrong had begun, how many ticks
                    before that is usual),
                    harm: {signal, limit, worse: 1 above it or -1 below, whole: distance past it that is a total loss,
                    price: cost of one tick of total loss}
  a move's row      lasts: ticks until it wears off, changes: {signal: its change while the move works, system healthy},
                    reports: for a test, {what is wrong: {report: chance}}

Input faults: a missing reading is skipped; a signal with under three readings, or no
role, gets no equation and only a "stays near where it is, and may wander" forecast; a constant signal is
never trusted beyond FLOOR; no practice leaves wide priors and tests that prove nothing yet.
"""
from collections import defaultdict
from collections.abc import Mapping
from copy import copy
from dataclasses import dataclass, field
import json
import math

import numpy as np
from scipy.special import log_ndtr, logsumexp, ndtri_exp, stdtr
from scipy.stats import chi2, poisson, qmc

from . import reserve as rules
from .contracts import Course, Forecast, between, falls
from .equations import LAWS, equations  # noqa: F401

NONE, UNKNOWN = "none", "unknown cause"
LOSS, LOAD, FAILING = 1, 0, 2          # what can go wrong with the mechanism: its store leaks, its load grows, its effort gives out
STRANGE = {"unfamiliar loss": LOSS, "unfamiliar load": LOAD, "unfamiliar failure of effort": FAILING}     # seen in no practice case
SAYS = {LOSS: "the store is being lost", LOAD: "the load has grown", FAILING: "what does the work is giving out"}
BANK = 512             # settings of the hidden numbers tried per kind of disturbance; a power of two for Sobol
FLOOR = 0.002          # no signal is believed to better than 0.2% of its size, so a stuck one cannot look certain
TOP_SURE = 0.98        # no role is held as certain, so a signal can always turn out not to follow its equation
BORROW = (2.0, 10.0, 1000.0)     # cases it takes before a cause's own numbers outweigh all causes pooled; tried in turn
NOISE_BORROW = 10.0    # readings' worth of trust in practice when judging this case's noise
KEEP = 48              # settings carried into a case, best first by practice; unpractised, an evenly spread subset
DRAWS = 200            # sampled futures per forecast; the 5% and 95% ends then rest on 10 draws each
RANGE = (5, 50, 95)
WANDER = np.array([0.0, 0.1, 0.3, 1.0, 3.0])     # drift per tick, in units of noise, for a signal with no equation
FIRST_ERROR = 0.05     # how far an equation may miss, in resting sizes, until practice has measured it
DELAY_CASES, LATEST = 16, 5      # practice cases used to learn how many ticks an onset takes to show, and the most tried
TRUST_CASES = 24       # held-out practice cases replayed to set trust in the evidence; more changes little
TEMPERS = (1.0, 0.7, 0.5, 0.35, 0.25, 0.15, 0.08)
UNSAID = 0.01          # chance of a cause that a stated prior leaves out or rules out
EASED = 0.9            # most of the load that our own moves together can carry
BREAK = 3              # ticks after a move ends in which it may still interrupt the system
AGREED = 2.0           # standard errors by which practice cases must agree that a move does something of its own
CHANGE_P = 1e-4        # misfit this unlikely by chance raises "has the system itself changed?"
AGE_WIDTH = 1.0         # ticks by which the ages at which repairs gave way in practice are blurred
REOPEN = 48             # settings kept for a cause whose repair may have given way
SECURES = 0.05         # a move is said to keep repairs from giving way if chance alone would look like it this seldom
REGAIN, WORN = 1.05, 0.2   # reach of effort won back in a tick once support is off, and the least left on it
CHANGE_GAIN = 12.0     # and a break must then explain the readings e^12 times better, since many places are tried


# --- pool, capacity and reserve ----------------------------------------------------------------------
def _spread():
    """Evenly spread points for the hidden numbers. The first BANK rows are ongoing losses, the next
    changes of demand, the last a failing of what does the work."""
    return qmc.Sobol(8, seed=0).random(4 * BANK)[:3 * BANK].T


def _bank(u, ticks, practised=True):
    between = lambda x, low, high: np.exp(np.log(low) + x * np.log(high / low))
    kind = np.repeat([LOSS, LOAD, FAILING], BANK)
    drain = kind == LOSS
    # Share of what is missing from the pool that comes back by itself in a tick. Half the settings have none:
    # some stores refill once the loss stops, others wait for someone to fill them. With a stated brief in
    # place of practice every setting has some: all that is known then is that the system held steady, and with none the
    # least dip would grow.
    back = np.where(u[7] < 0.5, 0.0, between(2 * u[7] - 1, 0.01, 1.0)) if practised else between(u[7], 0.01, 1.0)
    return dict(
        kind=kind,
        # A loss that matters empties the pool in between 3 ticks and 3 case lengths. Practice shows which losses do;
        # without it, each is taken to be faster than what comes back, or it would level off and never matter.
        loss=np.where(drain, 1 / between(u[0], 3, 3 * max(ticks, 2)) + (0.0 if practised else back), 0.0),
        most=between(u[1], 1.1, 6.0),                  # capacity at rest, in units of normal demand
        lag=between(u[2], 0.1, 1.0),                   # share of the way effort moves toward its goal in a tick
        use=between(u[3], 1e-4, 0.1),                  # share of the pool used per tick at rest, matched by refill
        step=np.where(kind == LOAD, between(u[4], 0.1, 1.0), 0.0),
        fade=np.where(kind == FAILING, 1 / between(u[0], 2, max(ticks, 3)), 0.0),       # share of the reach of effort lost in a tick
        lasts=np.where(kind != LOAD, np.inf, between(u[5], 3, 2 * max(ticks, 2))),
        added=u[6] * 0.5,                              # what a move never practised may add to the pool
        back=back)


def _capacity(pool_supports, can_deliver):
    return np.minimum(pool_supports, can_deliver)      # rules.capacity, over arrays


def simulate(theta, start, stop, added, ticks, state=None, begin=0, eased=(), held=(), again=None):
    """Pool, capacity, demand and reserve for many settings at once, as the shapes equations use: shape -> [n, tick].

    Runs from tick `begin` through `ticks`, from rest or from an earlier (pool, effort, worn, able). Returns the shapes and the last state.
    `eased`: (first tick, last tick, share of normal demand taken off), for moves that carry part of the load.
    `held`: (first tick, last tick, share of the pool added, share of the reach of effort lost) per tick, for support that
    stays on until it is taken away. What is lost comes back at REGAIN a tick afterwards.
    `again`: (from tick, to tick) of a loss that came back after a repair.
    """
    n = len(start)
    pool, effort, worn, able = state or (np.ones(n),) * 4
    out = {k: np.empty((n, ticks + 1 - begin)) for k in ("drawn", "emptied", "demand", "spent", "lack", "ill", "whole", "held")}
    until = np.minimum(stop, start + theta["lasts"])
    fade = theta.get("fade", np.zeros(n))
    use, loss, most, lag, step, back = (theta[k] for k in ("use", "loss", "most", "lag", "step", "back"))
    for i, t in enumerate(range(begin, ticks + 1)):
        active = (start <= t) & (t < until)
        if again is not None:
            active = active | (again[0] <= t) & (t < again[1])
        demand = 1 + step * active - sum(off for a, b, off in eased if a <= t <= b)
        demand = np.maximum(demand, 1 - EASED) if eased else demand
        refill = use + back * (1 - pool) + (added[t] if t in added else 0.0)
        on = [row for row in held if row[0] <= t <= row[1]]
        refill = refill + sum(row[2] for row in on)
        wear = sum(row[3] for row in on)
        worn = np.where(wear > 0, np.maximum(worn * (1 - wear), WORN), np.minimum(worn * REGAIN, 1.0))
        able = np.where(active, able * (1 - fade), np.minimum(able * REGAIN, 1.0))
        most = theta["most"] * worn * able
        pool = np.clip(rules.next_pool(pool, refill=refill, use=use * effort, loss=loss * active), 0, 1)
        capacity = _capacity(most * pool, most)
        effort = effort + lag * (np.minimum(most, demand / np.maximum(pool, 1e-9)) - effort)
        out["drawn"][:, i] = (theta["most"] - 1 - rules.reserve(capacity=capacity, demand=demand)) / theta["most"]
        out["emptied"][:, i] = 1 - pool
        out["demand"][:, i] = demand - 1
        out["spent"][:, i] = effort - 1
        out["lack"][:, i] = np.maximum(0.0, 1 - effort * pool / demand)
        out["ill"][:, i], out["whole"][:, i], out["held"][:, i] = active, worn, bool(on)
    return out, (pool, effort, worn, able)


# --- one signal ---------------------------------------------------------------------------------------
class _Signal:
    """One signal's readings in units of its own resting size, with its noise."""

    def __init__(self, ticks, values, noise=None, error=0.0, stated=None):
        known = [(t, float(v)) for t, v in zip(ticks, values)
                 if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)]
        self.usable = len(known) >= 3
        if not self.usable:
            return
        self.t = np.array([t for t, _ in known])
        y = np.array([v for _, v in known])
        self.unit = max(abs(np.median(y[:5])), 0.1 * np.max(np.abs(y))) or 1.0
        self.centre = np.median(y)
        self.y = (y - self.centre) / self.unit
        size = np.maximum(np.abs([np.median(y[max(0, i - 2):i + 3]) for i in range(len(y))]) / self.unit, 0.1)
        steps = np.diff(y / self.unit) / size[1:]
        self.own = (np.median(np.abs(steps)) / 0.6745) ** 2 / 2      # robust variance of one reading
        ours = self.own if noise is None else (NOISE_BORROW * noise + len(steps) * self.own) / (NOISE_BORROW + len(steps))
        self.relative = max(math.sqrt(ours) if stated is None else stated / self.unit, FLOOR)
        self.reading = self.relative * size
        self.floor = np.mean(self.reading ** 2)
        self.set_error(error)

    def set_error(self, error):
        self.error = error
        self.sd = np.sqrt(self.reading ** 2 + error)

    def window(self, keep):
        w = np.where(keep(self.t), 1 / self.sd ** 2, 0.0)
        return w, -0.5 * np.sum(w * self.y ** 2) + 0.5 * np.sum(np.log(w[w > 0] / (2 * np.pi)))

    def fit(self, z, sign, gain, keep):
        """Bayes for base and gain at once: log evidence, mean and spread of both. z is [n, tick]."""
        w, constant = self.window(keep)
        mu, sd = gain
        z = z[:, self.t]
        a, c, d = 1 + w.sum(), z @ w, (z * z) @ w + 1 / sd ** 2
        p, q = np.sum(w * self.y), z @ (w * self.y) + sign * mu / sd ** 2
        det = a * d - c * c
        slope, base = (a * q - c * p) / det, (d * p - c * q) / det
        spread = np.sqrt(a / det)
        evidence = (constant - 0.5 * np.log(det) - math.log(sd) + 0.5 * (p * base + q * slope) - 0.5 * (mu / sd) ** 2
                    + log_ndtr(sign * slope / spread) - log_ndtr(mu / sd))
        return evidence, base, slope, spread, c / a, 1 / a

    def wander(self, keep):
        """No equation: a level that drifts. Log evidence, last level and its variance, for each drift tried."""
        drift = (WANDER * np.median(self.sd)) ** 2
        level, var, total, last = np.zeros(len(WANDER)), np.ones(len(WANDER)), np.zeros(len(WANDER)), None
        for t, y, sd, use in zip(self.t, self.y, self.sd, keep(self.t)):
            if not use:
                continue
            var = var + (drift * (t - last) if last is not None else 0)
            last, s = t, var + sd ** 2
            total -= 0.5 * ((y - level) ** 2 / s + np.log(2 * np.pi * s))
            level, var = level + var / s * (y - level), var * sd ** 2 / s
        return total - math.log(len(WANDER)), level, var, drift


# --- what practice teaches ----------------------------------------------------------------------------
def _repairs(brief):
    """Every act the brief offers, with each way to fill in its options."""
    for move, m in sorted(brief.get("moves", {}).items()):
        if m.get("kind") == "act":
            ways = [{}]
            for option, values in sorted(m.get("options", {}).items()):
                ways = [dict(w, **{option: v}) for w in ways for v in values]
            yield from (dict(move=move, arguments=w) for w in ways)


def _name(repair):
    return ":".join([repair["move"], *(str(v) for _, v in sorted(repair["arguments"].items()))])


def _known_repair(key, brief):
    """The practice key's repair as a full move, or None if there is none or it cannot be filled in."""
    if not key.get("repair"):
        return None
    ways = [r for r in _repairs(brief) if r["move"] == key["repair"]]
    given = key.get("arguments")
    fits = [r for r in ways if (r["arguments"] == given if given is not None
                                else not r["arguments"] or key["cause"] in r["arguments"].values())]
    return fits[0] if len(fits) == 1 else None


def done_so_far(readings):
    return [(r.tick, x) for r in readings for x in r.results if isinstance(x, dict) and x.get("done") is not False]


def _under_way(brief, readings):
    """The move asked for and not finished yet, with the tick it is due."""
    for r in reversed(readings):
        if r.asked and r.asked.get("status") == "started":
            move, now = brief["moves"].get(r.asked["move"]), readings[-1].tick
            return [(r.tick + move["ticks"], r.asked)] if move and r.tick + move["ticks"] > now else []
    return []


class _Learned:
    """Everything taken from practice. With no practice every number keeps its wide starting range."""

    def __init__(self, ontology, brief, practice):
        self.ontology, self.brief = ontology, brief
        self.ticks, self.stated = int(brief["ticks"]), brief.get("stated", {})
        self.points = _spread()
        keyed = [e for e in practice if e.key and e.key.get("cause")]
        self.unpractised = not keyed and bool(self.stated)       # the brief speaks in place of practice
        self.bank = _bank(self.points, self.ticks, not self.unpractised)
        self.repairs, counts = {}, defaultdict(int)
        for e in keyed:
            cause = e.key["cause"]
            counts[cause] += not e.key.get("watched")
            self.repairs[cause] = self.repairs.get(cause) or _known_repair(e.key, e.brief)
        # What wears off can relieve a lasting fault and never repair it.
        paired = {m for a, row in brief["moves"].items() if row.get("undoes") for m in (a, row["undoes"])}      # support, and its end
        offered = [r for r in _repairs(brief) if brief["moves"][r["move"]].get("lasts", math.inf) == math.inf and r["move"] not in paired]
        for cause, repair in self.repairs.items():
            if repair not in offered:
                self.repairs[cause] = None                       # not on offer in this case
        unseen = [r for r in offered if r not in self.repairs.values()]
        strange = {} if self.unpractised else STRANGE
        self.repairs = {NONE: None, **self.repairs, **{_name(r): r for r in unseen}, **dict.fromkeys(strange)}
        # Good and Turing: causes seen once show how often the next case brings one never seen.
        fresh = (sum(n == 1 for n in counts.values()) + 1) / (sum(counts.values()) + 1)
        blank = [c for c in self.repairs if not counts[c]] + [UNKNOWN]
        self.prior = {c: (1 - fresh) * n / max(sum(counts.values()), 1) for c, n in counts.items()}
        self.prior.update({c: self.prior.get(c, 0) + fresh / len(blank) for c in blank})

        self.kind = {c: strange.get(c, LOSS) for c in self.repairs if c != NONE}
        # A brief in place of practice does not say which: either kind of disturbance may be behind any cause.
        kinds = self.bank["kind"]
        self.settings = {c: np.isin(kinds, (LOSS, LOAD)) / (2 * BANK) if self.unpractised else (kinds == k) / BANK for c, k in self.kind.items()}
        self.noise, self.error, self.gains, self.shares, self.temper = {}, {}, {}, {}, 1.0
        self.breaks = defaultdict(dict)                      # move -> (role, ticks after it ended) -> share of its level
        self.relief = {}                                     # move -> best amount, its gain in log chance per case, and error
        self.undoes = {row["undoes"]: m for m, row in brief["moves"].items() if row.get("undoes")}   # lasting move -> what ends it
        self.holds = {}                                      # lasting move -> what it adds to the pool and wears off effort, a tick
        self.late, self.added = {LOSS: 1, LOAD: 1, FAILING: 1}, {}      # by kind: ticks before an onset shows
        self.weak, self.delays, self.secures = _study_lasting(keyed, self)
        self.starts = np.ones(self.ticks + 1)
        if "begun" in self.stated:
            last, usual = self.stated["begun"]
            before = last + 1 - np.arange(self.ticks + 1)                # an onset shows a tick later
            self.starts = np.where(before >= 0, np.exp(-before / usual), 0.0)
        self.starts /= self.starts.sum()
        self.tests = _Tests(self, keyed)
        if keyed:
            onsets = np.array([e.key["onset"] for e in keyed if e.key.get("onset") is not None and e.key["cause"] != NONE])
            if len(onsets):
                t = np.arange(self.ticks + 1)
                width = max(1.0, 1.06 * onsets.std() * len(onsets) ** -0.2)        # Silverman's rule
                bumps = np.exp(-0.5 * ((t[:, None] - onsets) / width) ** 2)
                self.starts = (bumps / bumps.sum(0)).sum(1) + self.starts
                self.starts /= self.starts.sum()
            self._study([e for e in keyed if e.key.get("roles") and len(e.readings) >= 3
                         and (e.key["cause"] == NONE or e.key.get("onset") is not None)])

    def repair_of(self, cause):
        return self.repairs.get(cause)

    def gain(self, cause, role, form):
        for key in ((cause, role, form), (None, role, form)):
            if key in self.gains:
                return self.gains[key]
        return 0.0, 1.0

    def share(self, role, e):
        return self.shares.get((role, e.shape, e.sign), e.prior)

    def effects(self, theta, cause, acts):
        """When a finished or planned act shows: the tick the loss stops, and what is added to the pool."""
        stop, added, repair = np.inf, {}, self.repair_of(cause)
        lag = max(self.late[LOSS] - 1, 0)            # onset is the last sound tick; an act counts in the tick it ends
        for tick, x in acts:
            move, shows = x.get("move"), tick + lag
            if self.brief["moves"].get(move, {}).get("kind") != "act":
                continue
            if repair and move == repair["move"] and dict(x.get("arguments") or {}) == repair["arguments"]:
                stop = min(stop, shows)
            elif move not in self.undoes and move not in self.undoes.values():      # those are in held()
                row = self.brief["moves"][move]
                # A lasting move that was measured and is not the repair does what was measured, and no more.
                known = 0.0 if "changes" in row and (row["changes"] or row["lasts"] == math.inf) else theta["added"]
                added[shows] = added.get(shows, 0) + self.added.get(move, known)
        return stop, added

    def gives_way(self, ages, secured=()):
        """Chance that a repair gives way at each of these ages. `secured`: (move, age) of what was done to prevent it."""
        ages = np.asarray(ages, float)
        if not self.weak:
            return np.zeros(len(ages))
        apart = (ages[:, None] - np.array(self.delays, float)) / AGE_WIDTH
        chance = self.weak * np.exp(-0.5 * apart ** 2).mean(1) / (AGE_WIDTH * math.sqrt(2 * math.pi))
        for move, at in secured:
            chance = np.where(ages > at, chance * self.secures[move], chance)
        return chance

    def held(self, acts):
        """[(first tick, last tick, added, worn)] for every spell of support that stays on until it is taken away."""
        out, lag = [], max(self.late[LOSS] - 1, 0)
        for move, end in self.undoes.items():
            since = None
            for t, x in sorted(((t, x["move"]) for t, x in acts if x.get("move") in (move, end))):
                if x == move and since is None:
                    since = t
                elif x == end and since is not None:
                    out.append((since + lag, t + lag - 1, *self.holds.get(move, (0.0, 0.0))))
                    since = None
            if since is not None:
                out.append((since + lag, math.inf, *self.holds.get(move, (0.0, 0.0))))
        return out

    def held_now(self, acts):
        """[(move, tick it was put on)] for support that is still on."""
        out = []
        for move, end in self.undoes.items():
            mine = sorted((t, x["move"]) for t, x in acts if x.get("move") in (move, end))
            if mine and mine[-1][1] == move:
                out.append((move, mine[-1][0]))
        return out

    def repaired(self, cause, acts):
        """Every tick at which this cause's repair shows."""
        repair, lag = self.repair_of(cause), max(self.late[LOSS] - 1, 0)
        return [t + lag for t, x in acts if repair and x.get("move") == repair["move"]
                and dict(x.get("arguments") or {}) == repair["arguments"]]

    def measured(self, acts):
        """[(first tick, last tick, {signal: change})] for every act whose effect in a healthy system is stated."""
        rows = [(tick, self.brief["moves"].get(x.get("move"), {})) for tick, x in acts]
        return [(tick, tick + row.get("lasts", math.inf) - 1, row["changes"]) for tick, row in rows if row.get("changes")]

    def _study(self, episodes):
        if not episodes:
            return
        cases = []
        noise = defaultdict(list)
        self._study_breaks(episodes)
        for e in episodes:
            seen = [r.tick for r in e.readings]
            for s, role in e.key["roles"].items():
                signal = _Signal(seen, [r.signals.get(s) for r in e.readings])
                if signal.usable:
                    noise[role].append(signal.own)
        self.noise = {role: float(np.median(v)) for role, v in noise.items()}
        for e in episodes:
            seen = [r.tick for r in e.readings]
            broken = self.broken(done_so_far(e.readings))
            signals = [(role, _Signal(seen, [None if (role, r.tick) in broken else r.signals.get(s) for r in e.readings],
                                      self.noise.get(role), FIRST_ERROR ** 2))
                       for s, role in sorted(e.key["roles"].items()) if role]
            cases.append((e, [(role, s) for role, s in signals if s.usable], done_so_far(e.readings)))
        moved = [c for c in cases if c[0].key["cause"] != NONE]
        if not moved:
            return
        # Which kind of disturbance a cause with no repair is, and how late an onset shows, are read from evidence.
        for cause in {c[0].key["cause"] for c in moved}:
            if self.repair_of(cause) is None and not any(e.key.get("repair") for e, *_ in moved if e.key["cause"] == cause):
                own = [c for c in moved if c[0].key["cause"] == cause]
                total = {k: sum(logsumexp(self._explain(c, k)[0]) for c in own) for k in (LOSS, LOAD, FAILING)}
                self.kind[cause] = max(total, key=total.get)
        for last in (False, True):            # expectation, then maximisation; the second time with a finer bank
            self._study_delay(moved)
            self._study_moves(moved)
            stats = [self._read_case(c) for c in moved]
            self._set_numbers(stats, BORROW[1])
            for _, signals, _ in cases:
                for role, signal in signals:
                    signal.set_error(self.error.get(role, 0.0))
            if not last:
                self._refine(stats)
        self._study_trust(cases, stats)

    def _study_breaks(self, episodes):
        """What carrying out a move does to each role for a moment, right or wrong repair alike: a restart interrupts.
        Kept only where practice shows it beyond doubt, as many moves, roles and ticks are looked at."""
        found = defaultdict(list)
        for e in episodes:
            acts, by_tick = done_so_far(e.readings), {r.tick: r.signals for r in e.readings}
            ends = {t for t, _ in acts}
            for t, x in acts:
                for s, role in e.key["roles"].items():
                    before = [v for k in range(t - 3, t) if (v := by_tick.get(k, {}).get(s)) is not None]
                    if role is None or len(before) < 2 or not np.mean(before) > 0:
                        continue
                    for lag in range(BREAK):
                        now = by_tick.get(t + lag, {}).get(s)
                        if now is not None and not any(t < k <= t + lag for k in ends):
                            found[x["move"], role, lag].append(now / np.mean(before) - 1)
        for (move, role, lag), v in found.items():
            middle = float(np.median(v))
            if len(v) >= 8 and abs(middle) > max(0.1, 2 * AGREED * 1.25 * np.std(v) / math.sqrt(len(v))):
                self.breaks[move][role, lag] = max(middle, -1.0)

    def broken(self, acts):
        """(role, tick) -> share by which a move's own interruption shifts it. Such a reading says nothing about the cause."""
        return {(role, t + lag): share for t, x in acts for (role, lag), share in self.breaks.get(x.get("move"), {}).items()}

    def interrupted(self, acts):
        """tick -> share of the need left unmet by our own moves: what they take from a quantity that falls when need is."""
        out = {}
        for (role, t), share in self.broken(acts).items():
            if share < 0 and any(f.shape == "lack" and f.sign < 0 for f in equations(self.ontology, role)):
                out[t] = max(out.get(t, 0.0), -share)
        return out

    def _explain(self, case, kind):
        """How well each setting of the hidden numbers explains one practice case whose cause and onset are known."""
        e, signals, acts = case
        cause = e.key["cause"]
        rows = np.flatnonzero(self.bank["kind"] == kind)
        theta = {k: v[rows] for k, v in self.bank.items()}
        stop, added = self.effects(theta, cause, acts)
        start = np.full(len(rows), float(e.key["onset"] + self.late[kind]))
        z = simulate(theta, start, np.where(stop > start, stop, np.inf), added, max(r.tick for r in e.readings),
                     held=self.held(acts), again=self._came_back(e, cause, acts, kind))[0]
        total, detail = np.zeros(len(rows)), []
        everything = lambda t: np.ones(len(t), bool)
        for role, signal in signals:
            forms = equations(self.ontology, role)
            if not forms:
                continue
            fits = [signal.fit(z[f.shape], f.sign, self.gain(cause, role, (f.shape, f.sign)), everything) for f in forms]
            logs = np.array([np.log(self.share(role, f)) + fit[0] for f, fit in zip(forms, fits)])
            total += logsumexp(logs, axis=0)
            detail.append((role, signal, forms, fits, logs, z))
        return total, rows, detail

    def _came_back(self, e, cause, acts, kind):
        """The second spell of a practice case whose repair gave way."""
        back = e.key.get("relapsed_at")
        if back is None:
            return None
        shows = back - 1 + self.late[kind]           # like an onset, which is the last sound tick
        return shows, min([t for t in self.repaired(cause, acts) if t > shows], default=math.inf)

    def _study_delay(self, moved):
        for kind in (LOSS, LOAD, FAILING):
            own, score = [c for c in moved if self.kind[c[0].key["cause"]] == kind][:DELAY_CASES], {}
            for self.late[kind] in range(LATEST + 1):
                score[self.late[kind]] = sum(logsumexp(self._explain(c, kind)[0]) for c in own)
            self.late[kind] = max(score, key=score.get) if own else self.late[LOSS]

    def _study_moves(self, moved):
        """What each act adds to the pool when it is not the repair, or takes from it. Nothing, unless practice cases
        agree on it: an effect read from noise would have EIC make moves for a relief that never comes."""
        for move in sorted({x["move"] for _, _, acts in moved for _, x in acts}):
            if self.brief["moves"].get(move, {}).get("kind") != "act" or move in self.undoes.values():
                continue
            with_it = [c for c in moved if any(x["move"] == move and self.repair_of(c[0].key["cause"]) !=
                                               dict(move=move, arguments=dict(x.get("arguments") or {})) for _, x in c[2])]
            if with_it:
                score = {}
                if move in self.undoes:
                    self._study_hold(move, with_it[:DELAY_CASES])
                    continue
                for amount in (-0.2, -0.1, -0.05, 0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
                    self.added[move] = amount
                    score[amount] = np.array([logsumexp(self._explain(c, self.kind[c[0].key["cause"]])[0]) for c in with_it])
                best = max(score, key=lambda a: score[a].sum())
                gain = score[best] - score[0.0]
                agreed = len(gain) > 2 and gain.mean() > AGREED * gain.std(ddof=1) / math.sqrt(len(gain))
                self.added[move] = best if agreed else 0.0
                self.relief[move] = (best, float(gain.mean()), float(gain.std() / math.sqrt(len(gain))))

    def _study_hold(self, move, with_it):
        """What lasting support adds in a tick, and what it wears away. Nothing, unless practice cases agree."""
        def gain(row):
            self.holds[move] = row
            return np.array([logsumexp(self._explain(c, self.kind[c[0].key["cause"]])[0]) for c in with_it])
        none, best = gain((0.0, 0.0)), (0.0, 0.0)
        for _ in range(2):                                   # one number at a time, twice round
            best = max(((a, best[1]) for a in (0.0, 0.01, 0.02, 0.03, 0.045, 0.07, 0.1)), key=lambda r: gain(r).sum())
            best = max(((best[0], w) for w in (0.0, 0.01, 0.02, 0.03, 0.045, 0.07)), key=lambda r: gain(r).sum())
        more = gain(best) - none
        agreed = len(more) > 2 and more.mean() > AGREED * more.std(ddof=1) / math.sqrt(len(more))
        self.holds[move] = best if agreed else (0.0, 0.0)

    def _read_case(self, case):
        """One practice case's say on the hidden numbers, the gains and which equation held."""
        cause = case[0].key["cause"]
        total, rows, detail = self._explain(case, self.kind[cause])
        total = total + np.log(np.maximum(self.settings[cause][rows], 1e-12))
        w = np.exp(total - logsumexp(total))
        best, sums, excess = np.argmax(w), [], []
        for role, signal, forms, fits, logs, z in detail:
            duty = np.exp(logs - logsumexp(logs, axis=0)) * w
            for f, fit, r in zip(forms, fits, duty):
                size = np.maximum(f.sign * fit[2], 0)
                sums.append(((role, (f.shape, f.sign)), np.array([r.sum(), r @ size, r @ (size ** 2 + fit[3] ** 2)])))
            f, fit = max(zip(forms, fits), key=lambda pair: pair[1][0][best])
            miss = signal.y - fit[1][best] - fit[2][best] * z[f.shape][best, signal.t]
            excess.append((role, np.mean(miss ** 2) - signal.floor))
        return cause, rows, w, sums, excess

    def _refine(self, stats):
        """Move half of the bank to where practice cases put the hidden numbers. The other half stays spread out."""
        rng = np.random.default_rng(0)
        for kind in (LOSS, LOAD, FAILING):
            known = kind in {self.kind[c] for c, *_ in stats}        # a kind never met still happens to this same mechanism
            weight = np.zeros(3 * BANK)
            for cause, rows, w, *_ in stats:
                if self.kind[cause] == kind or not known:
                    weight[rows] += w
            if not weight.sum():
                continue
            weight /= weight.sum()
            half = np.flatnonzero(self.bank["kind"] == kind)[BANK // 2:]
            width = np.sqrt(np.cov(self.points, aweights=weight, ddof=0).diagonal()) * (BANK / 2) ** (-1 / 12)      # Silverman, 8 numbers
            picks = self.points[:, rng.choice(3 * BANK, len(half), p=weight)]
            own = self.points[:, half].copy()
            self.points[:, half] = np.clip(picks + width[:, None] * rng.standard_normal(picks.shape), 0, 1)
            if not known:
                self.points[np.ix_([0, 4, 5], half)] = own[[0, 4, 5]]      # how it goes wrong is not taken from the others
        self.bank = _bank(self.points, self.ticks)
        self.settings = {c: np.where(self.bank["kind"] == k, 1.0, 0.0) / BANK for c, k in self.kind.items()}

    def _set_numbers(self, stats, borrow):
        weights = {c: np.zeros(3 * BANK) for c in self.kind}
        sums, excess = defaultdict(lambda: np.zeros(3)), defaultdict(list)
        for cause, rows, w, parts, misses in stats:
            weights[cause][rows] += w
            for (role, form), row in parts:
                sums[cause, role, form] += row
                sums[None, role, form] += row
            for role, miss in misses:
                excess[role].append(miss)
        flat = {k: np.where(self.bank["kind"] == k, 1.0, 0.0) / BANK for k in (LOSS, LOAD, FAILING)}
        pooled = {k: flat[k] + sum((weights[c] for c in weights if self.kind[c] == k), np.zeros(3 * BANK)) for k in flat}
        pooled = {k: v / v.sum() for k, v in pooled.items()}
        self.settings = {c: (weights[c] + borrow * pooled[self.kind[c]]) / (weights[c].sum() + borrow) for c in weights}
        # Pooled gains lean on the starting range (0, 1); a cause's own gains lean on the pooled ones.
        self.gains = {}
        for (cause, role, form), (n, m, s) in sorted(sums.items(), key=lambda kv: kv[0][0] is not None):
            mu0, sd0 = (0.0, 1.0) if cause is None else self.gains[None, role, form]
            lean = 1.0 if cause is None else borrow
            mu = (m + lean * mu0) / (n + lean)
            spread = math.sqrt(max((s + lean * (sd0 ** 2 + mu0 ** 2)) / (n + lean) - mu ** 2, 0))
            self.gains[cause, role, form] = float(mu), max(spread, 0.05)
        self.shares = {}
        for role in {r for _, r, _ in sums}:
            forms = equations(self.ontology, role)
            n = np.array([sums[None, role, (f.shape, f.sign)][0] + f.prior for f in forms])
            self.shares.update({(role, f.shape, f.sign): float(v) for f, v in zip(forms, n / n.sum())})
        self.error = {role: max(0.0, float(np.mean(v))) for role, v in excess.items()}      # what equations miss beyond noise

    def _study_trust(self, cases, stats):
        """How far causes differ, and how far to trust the evidence: the pair giving held-out practice cases the best odds."""
        ours = {id(c): i for i, c in enumerate([c for c in cases if c[0].key["cause"] != NONE])}
        score = np.zeros((len(BORROW), len(TEMPERS)))
        for half in (0, 1):
            for b, borrow in enumerate(BORROW):
                self._set_numbers([x for i, x in enumerate(stats) if i % 2 != half], borrow)
                for c in [c for i, c in enumerate(cases) if ours.get(id(c), i) % 2 == half][:TRUST_CASES // 2]:
                    score[b] += self._score(c[0])
        b, t = np.unravel_index(np.argmax(score), score.shape)
        self._set_numbers(stats, BORROW[b])
        self.temper = TEMPERS[t]

    def _score(self, e):
        roles = {s: ((role, TOP_SURE),) if role else () for s, role in e.key["roles"].items()}
        cause, score = e.key["cause"], np.zeros(len(TEMPERS))
        onset = e.key["onset"] if cause != NONE else len(e.readings) // 4
        for later in (5, 15):
            shown = e.readings[:onset + later]
            if len(shown) >= 5 and (e.key.get("repaired_at") or math.inf) > shown[-1].tick:
                case = _Case(self, roles, shown, settle=False)
                score += [math.log(max(case.weigh(power).get(cause, 0.0), 1e-9)) for power in TEMPERS]
        return score


def _study_lasting(keyed, learned):
    """Do repairs hold? (chance that one gives way, after how many ticks, {move made after it: share of that chance left}).

    Counted from practice cases that say when a repair gave way. A move is credited only if, over the ticks at risk after
    it, far fewer repairs gave way than did at the same age without it."""
    spells = []                                              # (repair done, gave way or None, last tick seen, {later act: tick})
    for e in keyed:
        if "relapsed_at" not in e.key or e.key.get("onset") is None:
            continue
        acts = done_so_far(e.readings)
        done = [t for t in learned.repaired(e.key["cause"], acts) if t > e.key["onset"]]
        if done:
            after = {}
            for t, x in acts:
                if t > done[0] and e.brief["moves"].get(x["move"], {}).get("kind") == "act":
                    after.setdefault(x["move"], t)
            spells.append((done[0], e.key["relapsed_at"], e.readings[-1].tick, after))
    delays = sorted(back - done for done, back, *_ in spells if back is not None)
    if not delays:
        return 0.0, (), {}
    secures = {}
    for move in sorted({m for *_, after in spells for m in after}):
        risk, fell = defaultdict(int), defaultdict(int)      # by age, without the move
        exposed, seen = defaultdict(int), 0
        for done, back, end, after in spells:
            for age in range(1, (end if back is None else back) - done + 1):
                gone = back is not None and done + age == back
                if after.get(move, math.inf) < done + age:
                    exposed[age] += 1
                    seen += gone
                else:
                    risk[age] += 1
                    fell[age] += gone
        due = sum(n * fell[age] / risk[age] for age, n in exposed.items() if risk[age])
        if poisson.cdf(seen, due) < SECURES:
            secures[move] = (seen + 0.5) / (due + 0.5)
    # Those made secure say nothing about how long they would have held alone, so each counts only up to then.
    risk, fell = defaultdict(int), defaultdict(int)
    for done, back, end, after in spells:
        end = min([end, *(t for m, t in after.items() if m in secures)])
        for age in range(1, min(end, math.inf if back is None else back) - done + 1):
            risk[age] += 1
            fell[age] += back is not None and done + age == back
    return 1 - math.prod(1 - fell[age] / risk[age] for age in risk), tuple(delays), secures


class _Tests:
    """How often each test says what, by what was wrong at the time. Learned from practice only."""

    def __init__(self, learned, episodes):
        self.repairs, self.told, self.cut = learned.repairs, {}, {}
        self.stated = {m: row["reports"] for m, row in learned.brief["moves"].items() if row.get("reports")}
        self.named = {str(v): c for c, r in learned.repairs.items() if r for v in r["arguments"].values()}
        self.named.update({c: c for c in learned.repairs if c != NONE})
        tests = {m for m, row in learned.brief["moves"].items() if row.get("kind") == "test"}
        self.seen = defaultdict(lambda: defaultdict(list))        # (move, what it reports) -> what was wrong -> values
        for e in episodes:
            key, over = e.key, e.key.get("repaired_at") or math.inf
            for tick, x in done_so_far(e.readings):
                if x.get("move") in tests:
                    wrong = key["cause"] if key["cause"] != NONE and key.get("onset") is not None \
                        and key["onset"] < tick <= over else NONE
                    for item, value in self.items(x):
                        self.seen[x["move"], item][wrong].append(value)

    def known(self, move, item):
        return (move, item) in self.seen or move in self.stated and item == "report"

    @staticmethod
    def items(result):
        return [(k, v) for k, v in sorted(result.items()) if k not in ("move", "arguments", "done")
                and (v is None or isinstance(v, (str, bool)) or isinstance(v, (int, float)) and math.isfinite(v))]

    @staticmethod
    def numeric(groups):
        values = [v for g in groups.values() for v in g if v is not None]
        return bool(values) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values)

    def _word(self, value, wrong):
        """A report that names a cause is read as "this one" or "another", so accuracy is shared between causes."""
        if isinstance(value, str) and value in self.named:
            return "this" if self.named[value] == wrong else "another"
        return value

    def chance(self, move, item, value, wrong, before=()):
        """Chance (or density) of this report if `wrong` is what is wrong. None: nothing learned, so no evidence.

        `before` holds this case's earlier reports in the same state. They count as practice for the next one, because
        a test whose accuracy is itself in doubt proves less each time it is repeated.
        """
        key = (move, item, value, type(value), wrong, before)
        if key not in self.told:
            self.told[key] = self._chance(move, item, value, wrong, before)
        return self.told[key]

    def _chance(self, move, item, value, wrong, before):
        if move in self.stated:
            return self.stated[move][wrong].get(value, 0.0)
        groups = self.seen.get((move, item))
        if not groups:
            return None
        if self.numeric(groups):
            return None if value is None or isinstance(value, (str, bool)) else self._density(groups, float(value), wrong, before)
        word = self._word(value, wrong)
        others = max(sum(self.named.get(n) != wrong for n in {n for r in self.repairs.values() if r
                                                              for n in map(str, r["arguments"].values())}), 1)
        words = {cause: [self._word(v, cause) for v in g] for cause, g in groups.items()}
        kin = [w for cause, g in words.items() if (cause == NONE) == (wrong == NONE) for w in g]
        kinds = {w for g in words.values() for w in g} | {word}
        broad = (kin.count(word) + 1 / len(kinds)) / (len(kin) + 1)
        own = words.get(wrong, []) + [self._word(v, wrong) for v in before]
        return (own.count(word) + broad) / (len(own) + 1) / (others if word == "another" else 1)

    @staticmethod
    def _spread(groups, wrong, before=()):
        """Student's t for a number a test reports: a cause's own values, leaning one case's worth on all values."""
        every = np.array([v for g in groups.values() for v in g if v is not None], float)
        own = np.array([v for v in (*groups.get(wrong, ()), *before) if v is not None], float)
        broad = max(every.var(), (FLOOR * max(np.abs(every).max(), 1.0)) ** 2)
        n = len(own)
        middle = (own.sum() + every.mean()) / (n + 1)
        square = broad + (((own - own.mean()) ** 2).sum() + n / (n + 1) * (own.mean() - every.mean()) ** 2 if n else 0.0)
        freedom = 1 + n
        return middle, math.sqrt(square / freedom * (n + 2) / (n + 1)), freedom

    def _density(self, groups, value, wrong, before):
        middle, scale, v = self._spread(groups, wrong, before)
        z = (value - middle) / scale
        return math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2) - (v + 1) / 2 * math.log1p(z * z / v)) \
            / (scale * math.sqrt(v * math.pi))

    def _under(self, groups, wrong, cuts):
        middle, scale, v = self._spread(groups, wrong)
        return [float(stdtr(v, (float(c) - middle) / scale)) for c in cuts]

    def _cuts(self, move, item, groups):
        """Up to two cuts that best tell apart what practice saw, so a number is reported by the difference it makes."""
        if (move, item) not in self.cut:
            middles = sorted({self._spread(groups, c)[0] for c in groups})
            offers, cuts = [(a + b) / 2 for a, b in zip(middles, middles[1:])], []

            def told(cuts):
                rows = np.maximum(np.diff([[0.0, *self._under(groups, c, sorted(cuts)), 1.0] for c in sorted(groups, key=str)]), 1e-12)
                return float((rows * np.log(rows / rows.mean(axis=0))).sum())
            for _ in range(min(2, len(offers))):
                cuts.append(max((c for c in offers if c not in cuts), key=lambda c: told([*cuts, c])))
            self.cut[move, item] = sorted(map(float, cuts))
        return self.cut[move, item]

    def outcomes(self, move, wrong):
        """Every report a test has given in practice, with its chance if `wrong` is what is wrong. {} if not learned."""
        out = {"report": dict(self.stated[move][wrong])} if move in self.stated else {}
        for (m, item), groups in sorted(self.seen.items()):
            if m != move:
                continue
            if self.numeric(groups):
                cuts = self._cuts(m, item, groups)
                rows = dict(zip([between(a, b) for a, b in zip((-math.inf, *cuts), (*cuts, math.inf))],
                                np.diff([0.0, *self._under(groups, wrong, cuts), 1.0]).tolist()))
            else:
                possible = sorted({v for g in groups.values() for v in g}, key=str)
                rows = {v if isinstance(v, str) else json.dumps(v): self.chance(move, item, v, wrong) for v in possible}
            total = sum(rows.values())
            out[item] = {k: v / total for k, v in rows.items()}
        return out


# --- this case ------------------------------------------------------------------------------------------
@dataclass
class _Part:
    """Weighted settings that share one cause: what is wrong, since when, until when."""
    cause: str
    theta: dict
    start: np.ndarray
    stop: np.ndarray
    log: np.ndarray
    again: np.ndarray        # when the loss came back after a repair, and when that spell ended. Infinite: it did not
    ended: np.ndarray

    def ill(self, shown):
        return (self.start <= shown) & (shown < np.minimum(self.stop, self.start + self.theta["lasts"])) \
            | (self.again <= shown) & (shown < self.ended)


class _Case:
    def __init__(self, learned, roles, readings, settle=True, rebuild=False, together=()):
        """`roles`: signal -> ((role, chance), ...). `together`: [(chance, {signal: ((role, share), ...)})], which roles go
        together. Without it the doubts about two signals are taken to have nothing to do with each other."""
        self.learned, self.roles, self.readings, self.together = learned, roles, readings, together
        self.futures = {}
        self.now = readings[-1].tick if readings else 0
        self.acts = done_so_far(readings)
        ticks = [r.tick for r in readings]
        self.signals = {}
        for s in sorted({s for r in readings for s in r.signals}):
            first = roles.get(s, ())[:1]
            role = first[0][0] if first else None
            signal = _Signal(ticks, self._undisturbed(s), learned.noise.get(role),
                             learned.error.get(role, 0.0 if role is None else FIRST_ERROR ** 2), learned.stated.get("noise", {}).get(s))
            if signal.usable:
                signal.name, self.signals[s] = s, signal
        self.since = 0                      # readings before this tick describe a system that is no longer there
        self.groups = self._groups()
        self.groups += self._reopened()
        self._explain()
        if settle:
            self._settle(rebuild)
        self.groups = [(*g[:5], None, g[6]) for g in self.groups]      # the simulations have been read, and are far too large to keep
        self.odds = self.weigh(learned.temper)

    def _undisturbed(self, name):
        """One signal's readings with the stated effect of our own moves taken back out."""
        changes = self.learned.measured(self.acts)
        return [v if v is None or not changes else v - sum(c.get(name, 0.0) for a, b, c in changes if a <= r.tick <= b)
                for r in self.readings for v in [r.signals.get(name)]]

    def _groups(self):
        """One simulation serves every cause whose loss would have stopped at the same tick."""
        L = self.learned
        groups, self.kept = {}, {}
        for cause, kind in L.kind.items():
            stop, _ = L.effects(L.bank, cause, self.acts)
            others = tuple((t, x["move"]) for t, x in self.acts if L.repair_of(cause) !=
                           dict(move=x["move"], arguments=dict(x.get("arguments") or {})))
            for k in (LOSS, LOAD) if L.unpractised else (kind,):
                groups.setdefault((k, stop, others), []).append(cause)
        out = []
        for (kind, stop, _), causes in groups.items():
            weight = sum(L.settings[c] for c in causes)
            rows = np.flatnonzero(L.bank["kind"] == kind)
            rows = np.sort(rows[np.argsort(-weight[rows], kind="stable")[:KEEP]])
            if L.unpractised:                    # those left out are no less likely, so the ones kept speak for them
                self.kept[kind] = len(rows) / BANK
            starts = np.arange(1, min(self.now + L.late[kind], L.ticks) + 1)
            row, start = (g.ravel() for g in np.meshgrid(rows, starts, indexing="ij"))
            if not len(row):
                continue
            theta = {k: v[row] for k, v in L.bank.items()}
            _, added = L.effects(theta, causes[0], self.acts)
            stops = np.where(stop > start, stop, np.inf)
            out.append((causes, row, theta, start, stops, simulate(theta, start, stops, added, self.now, held=L.held(self.acts))[0], None))
        return out

    def _reopened(self):
        """Has a repair given way? For each cause already repaired: its likeliest settings, with every tick at which the loss
        may have come back. Only where practice has shown that repairs can give way."""
        L, out = self.learned, []
        for causes, row, theta, start, stop, shapes, _ in self.groups if L.weak else ():
            fixed = np.flatnonzero(np.isfinite(stop))
            for cause in causes if len(fixed) else ():
                first, done = int(stop[fixed[0]]), L.repaired(cause, self.acts)
                backs = np.arange(first + 1, self.now + L.late[L.kind[cause]] + 1)
                likely = L.gives_way(backs - first, self._secured(first))
                backs, likely = backs[likely > 0], likely[likely > 0]
                if not len(backs):
                    continue
                part = lambda rows: ([cause], row[rows], {k: v[rows] for k, v in theta.items()}, start[rows], stop[rows])
                until = self._log(lambda t: t <= first, [(*part(fixed), {k: v[fixed] for k, v in shapes.items()}, None)])[0][0][cause]
                until = until + np.log(np.maximum(L.settings[cause][row[fixed]], 1e-12))
                best = np.argsort(-until, kind="stable")[:REOPEN]
                spare = logsumexp(until) - logsumexp(until[best])            # those kept speak for the rest
                pick, i = (g.ravel() for g in np.meshgrid(fixed[best], np.arange(len(backs)), indexing="ij"))
                back = backs[i].astype(float)
                ended = np.array([min([t for t in done if t > b], default=math.inf) for b in backs], float)[i]
                mine = part(pick)
                _, added = L.effects(mine[2], cause, self.acts)
                z = simulate(*mine[2:], added, self.now, held=L.held(self.acts), again=(back, ended))[0]
                out.append((*mine, z, (back, ended, np.log(likely)[i] + spare)))
        return out

    def _secured(self, since):
        return [(x["move"], t - since) for t, x in self.acts if x.get("move") in self.learned.secures and t > since]

    def forms(self, name, cause):
        """The equations open to one signal: (weight, equation, gain range). Doubt about the role is shared out."""
        out = []
        for role, sure in self.roles.get(name, ()):
            for e in equations(self.learned.ontology, role):
                weight = min(sure, TOP_SURE) * self.learned.share(role, e)
                if weight > 5e-3:
                    out.append((weight, e, self.learned.gain(cause, role, (e.shape, e.sign))))
        return self._as_stated(name, out) if name == self.learned.stated.get("harm", {}).get("signal") else out

    def _as_stated(self, name, forms):
        """The person said which signal shows the harm, which way, and where the loss is total. So this signal shows the
        need left unmet, all of it at a total loss: where the links offer that equation it is the one used."""
        harm, x = self.learned.stated["harm"], self.signals[name]
        shown = [(w, e) for w, e, _ in forms if e.shape == "lack" and e.sign == harm["worse"]]
        if not shown:
            return forms
        whole = abs(harm["limit"] + harm["worse"] * harm["whole"] - x.centre) / x.unit
        share = sum(w for w, *_ in forms) / sum(w for w, _ in shown)
        return [(w * share, e, (whole, whole / 2)) for w, e in shown]

    def _log(self, keep, groups=None):
        """Log evidence of the readings: by group and cause for each setting, at rest, and with no equations at all."""
        loose = {s: logsumexp(x.wander(keep)[0]) for s, x in self.signals.items()}
        rest, still = 0.0, np.zeros((1, self.now + 1))
        flat = {s: float(x.fit(still, 1, (0.0, 1.0), keep)[0][0]) for s, x in self.signals.items()}
        for s in self.signals:
            tied = sum(w for w, *_ in self.forms(s, None))
            rest += np.logaddexp(math.log(max(tied, 1e-12)) + flat[s], math.log(max(1 - tied, 1e-12)) + loose[s])
        if self.together:
            sure = {s: float(np.logaddexp(math.log(TOP_SURE) + flat[s], math.log(1 - TOP_SURE) + loose[s])) for s in self.signals}
            rest = float(self._whole(np.array([rest]), lambda s, role: np.array([sure[s]]), loose)[0])
        tables = []
        for causes, _, _, start, _, z, _ in self.groups if groups is None else groups:
            table, cache = {}, {}
            for cause in causes:
                total = np.zeros(len(start))
                for s, x in self.signals.items():
                    forms = self.forms(s, cause)
                    key = (s, tuple((w, e.shape, e.sign, g) for w, e, g in forms))
                    if key not in cache:
                        left = math.log(max(1 - sum(w for w, *_ in forms), 1e-12)) + loose[s]
                        logs = [math.log(w) + x.fit(z[e.shape], e.sign, g, keep)[0] for w, e, g in forms]
                        cache[key] = np.logaddexp.reduce(logs + [np.full(len(start), left)])
                    total += cache[key]
                if self.together:
                    def known(s, role, cause=cause):
                        forms = self._if(s, role, cause)
                        key = (s, role, tuple((w, e.shape, e.sign, g) for w, e, g in forms))
                        if key not in cache:
                            left = math.log(max(1 - sum(w for w, *_ in forms), 1e-12)) + loose[s]
                            cache[key] = np.logaddexp.reduce([math.log(w) + self.signals[s].fit(z[e.shape], e.sign, g, keep)[0] for w, e, g in forms]
                                                             + [np.full(len(start), left)])
                        return cache[key]
                    total = self._whole(total, known, loose)
                table[cause] = total
            tables.append(table)
        return tables, rest, sum(loose.values())

    def _if(self, name, role, cause):
        """The equations open to a signal if this is its role, with their shares: like `forms`, without the doubt about the role."""
        if name == self.learned.stated.get("harm", {}).get("signal"):       # what it shows was said, whatever its role is called
            forms = self.forms(name, cause)
            return [(TOP_SURE * w / sum(x for x, *_ in forms), e, g) for w, e, g in forms]
        found = [(TOP_SURE * self.learned.share(role, e), e, self.learned.gain(cause, role, (e.shape, e.sign)))
                 for e in equations(self.learned.ontology, role)]
        return [f for f in found if f[0] > 5e-3]

    def _whole(self, apart, known, loose):
        """Log evidence of all signals at once, over the sets of roles that go together. [setting]

        A fault that must show in some role is refuted when no signal shows it. Weighed one signal at a time it is not:
        each could be the one with no role, and nothing says that they cannot all be. `apart` is the evidence weighed that
        way, which stands for the assignments not handed over. `known`: (signal, role) -> its log evidence."""
        n, words, rows = len(apart), {}, {s: [] for s in self.signals}
        for s in self.signals:
            for _, chosen in self.together:
                word = chosen.get(s, ())
                if (s, word) not in words:
                    words[s, word] = len(rows[s])
                    none = 1 - sum(k for _, k in word)
                    parts = [math.log(k) + known(s, role) for role, k in word] + ([np.full(n, math.log(none) + loose[s])] if none > 1e-9 else [])
                    rows[s].append(np.logaddexp.reduce(parts))
        total = np.repeat(np.log([[chance] for chance, _ in self.together]), n, axis=1)
        for s, table in rows.items():
            total += np.array(table)[[words[s, chosen.get(s, ())] for _, chosen in self.together]]
        left = 1 - sum(chance for chance, _ in self.together)
        return np.logaddexp(logsumexp(total, axis=0), apart + math.log(left)) if left > 1e-9 else logsumexp(total, axis=0)

    def _explain(self):
        self.tables, self.rest, self.loose = self._log(lambda t: t >= self.since)

    def _total(self, logs):
        """Evidence of a stretch of readings under the equations, whatever the cause."""
        tables, rest, _ = logs
        best = [np.max(v) for table in tables for v in table.values()]
        return max([rest, *best])

    def _settle(self, rebuild):
        """Has the system itself changed? If one break explains the readings far better, start again from it."""
        if not self.signals or self.now < 10:
            return
        if not rebuild and not self._misfit():
            return
        whole = self._total((self.tables, self.rest, self.loose))
        gains = {}
        for cut in np.unique(np.linspace(4, self.now - 3, 10).astype(int)):
            gains[int(cut)] = (self._total(self._log(lambda t: t < cut)) + self._total(self._log(lambda t: t >= cut)) - whole)
        cut = max(gains, key=gains.get)
        if rebuild or gains[cut] > CHANGE_GAIN * max(1, len(self.signals) / 2):
            self.since = cut
            self._explain()

    def _misfit(self):
        """Are the latest readings beyond what the best equations and the noise allow?"""
        best = max(((np.max(v), i, c) for i, t in enumerate(self.tables) for c, v in t.items()), default=None)
        if best is None:
            return False
        flat = self.rest >= best[0]
        causes, _, _, _, _, z, _ = self.groups[best[1]]
        n = int(np.argmax(self.tables[best[1]][best[2]]))
        for s, x in self.signals.items():
            forms = self.forms(s, best[2])
            if not forms:
                continue
            misses = []
            for w, e, g in forms:
                shape = np.zeros((1, self.now + 1)) if flat else z[e.shape][n:n + 1]
                ev, base, slope, *_ = x.fit(shape, e.sign, g, lambda t: t >= self.since)
                miss = (x.y - base[0] - slope[0] * shape[0, x.t]) / x.sd
                misses.append((math.log(w) + ev[0], np.sum(miss ** 2)))
            if chi2.sf(max(misses)[1], len(x.y)) < CHANGE_P / len(self.signals):
                return True
        return False

    def weigh(self, power):
        """Odds of what is wrong now, from practice counts and the signals. Finished tests are left to the Reasoner."""
        L = self.learned
        parts = {c: [] for c in L.repairs}
        starts = np.log(np.maximum(L.starts, 1e-300))
        quiet = L.prior.get(NONE, 0.0)
        for (causes, row, theta, start, stop, _, back), table in zip(self.groups, self.tables):
            late, kept = L.late[L.kind[causes[0]]], self.kept.get(int(theta["kind"][0]), 1.0)
            later = L.starts[min(self.now + late, L.ticks) + 1:].sum() + L.starts[0]
            over = (stop <= self.now + late) | (start + theta["lasts"] <= self.now)
            again, ended, extra = back or (np.full(len(start), np.inf), np.full(len(start), np.inf), 0.0)
            if back:
                over = ended <= self.now + late
            elif L.weak and np.isfinite(stop).any():             # it has held so far
                first = int(stop[np.isfinite(stop)][0])
                gone = L.gives_way(np.arange(1, self.now + late - first + 1), self._secured(first)).sum()
                extra = np.where(np.isfinite(stop), math.log(max(1 - gone, 1e-9)), 0.0)
            for cause in causes:
                log = math.log(L.prior[cause] / kept) + np.log(np.maximum(L.settings[cause][row], 1e-12)) + starts[start] \
                    + power * table[cause] + extra
                quiet += L.prior[cause] * later
                for state, keep in ((cause, ~over), (NONE, over)):
                    if keep.any():
                        parts[state].append(_Part(cause, {k: v[keep] for k, v in theta.items()}, start[keep], stop[keep], log[keep],
                                                  again[keep], ended[keep]))
        never = np.full(1, np.inf)
        rest = {k: v[:1] for k, v in L.bank.items()}
        parts[NONE].append(_Part(NONE, rest, never, never, np.array([math.log(quiet) + power * self.rest]), never, never))
        parts[UNKNOWN] = [_Part(UNKNOWN, rest, never, never, np.array([math.log(L.prior[UNKNOWN]) + power * self.loose]),
                                     never, never)]
        self.parts = {c: p for c, p in parts.items() if p}
        logs = {c: logsumexp(np.concatenate([p.log for p in ps])) for c, ps in self.parts.items()}
        total = logsumexp(list(logs.values()))
        return {c: float(np.exp(v - total)) for c, v in logs.items()}

    def heard(self, part, acts):
        """Log chance of every finished test under each setting of one part, given what was wrong when it was run."""
        tests, late = self.learned.tests, self.learned.late[self.learned.kind.get(part.cause, True)]
        told = [(tick + late - 1, x["move"], item, value) for tick, x in acts for item, value in tests.items(x)
                if tests.known(x.get("move"), item)]
        if not told:
            return np.zeros(len(part.log))
        shown = np.array([t for t, *_ in told])[:, None]
        # An unknown cause has an unknown start, so it is taken as present throughout.
        ill = part.ill(shown) \
            if part.cause != UNKNOWN else np.ones((len(told), 1), bool)
        states, which = np.unique(ill, axis=1, return_inverse=True)
        total = np.zeros(states.shape[1])
        for i, state in enumerate(states.T):
            before = defaultdict(tuple)
            for now, (_, move, item, value) in zip(state, told):
                wrong = part.cause if now else NONE
                chance = tests.chance(move, item, value, wrong, before[move, item, wrong])
                if chance is not None:
                    total[i] += math.log(chance)
                before[move, item, wrong] += (value,)
        return np.broadcast_to(total[which.ravel()], part.log.shape)


# --- the way out -----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Model:
    """One rival account of what is wrong now. `odds` come from practice and the signals, before any test result."""
    cause: str
    repair: dict | None
    odds: float
    links: tuple
    equations: dict = field(repr=False)              # signal -> Equations in use
    rebuilt_at: int | None = None
    _case: _Case = field(default=None, repr=False, compare=False)
    mechanism: str | None = None                     # what is failing in the system, in words, known cause or not

    def _at(self, readings):
        """The case these readings belong to. Readings that run past the compiled ones are taken as what this model
        expected: their finished moves count, their signals teach nothing. Compile again to learn from new signals."""
        case = self._case
        if readings is None or readings is case.readings:
            return case
        same = len(readings) >= len(case.readings) and all(
            a.tick == b.tick and a.signals == b.signals for a, b in zip(case.readings, readings))
        return case if same else _Case(case.learned, case.roles, tuple(readings), together=case.together)

    def heard(self, readings=None):
        """Log chance of every finished test result if this model is right. 0.0 when no accuracy has been learned."""
        case = self._at(readings)
        parts = case.parts.get(self.cause, ())
        if not parts:
            return -math.inf
        acts = case.acts if readings is None else done_so_far(readings)
        log = np.concatenate([p.log for p in parts])
        return float(logsumexp(log + np.concatenate([case.heard(p, acts) for p in parts])) - logsumexp(log))

    def expects(self, move):
        """What a test would report if this model is right: {what it reports: {report: chance}}. {} if never practised.

        A report that is a number is given as a range, cut where practice shows causes to differ.
        """
        return self._case.learned.tests.outcomes(move, self.cause)

    def forecast(self, readings, plan, ticks):
        """The signals from here on, with or without a move. `ticks` is how many to look ahead, or the ticks themselves.

        Harm is the expected share of need left unmet in each tick, in percent.
        """
        case = self._at(readings)
        if case is not self._case:
            return Model(self.cause, self.repair, 0.0, (), {}, None, case).forecast(None, plan, ticks)
        readings = case.readings if readings is None else readings
        now = readings[-1].tick if readings else 0
        ahead = tuple(range(now + 1, now + 1 + ticks)) if isinstance(ticks, int) else tuple(int(t) for t in ticks)
        if not ahead:
            return Forecast(self.cause, (), {s: () for s in case.signals}, ())
        brief = case.learned.brief
        due = _under_way(brief, readings)
        acts = done_so_far(readings) + due
        if plan is not None and plan.move is not None:
            free = max([now, *(t for t, _ in due)])
            acts = acts + [(free + brief["moves"][plan.move]["ticks"], dict(move=plan.move, arguments=plan.arguments))]
        if self.cause not in case.futures:
            case.futures[self.cause] = _Futures(case, self.cause)
        harm, signals = case.futures[self.cause].play(acts, np.array(ahead))
        return Forecast(self.cause, ahead, signals, harm)

    def draws(self, acts, until):
        """`_Futures.draws` from the compiled readings on, once the finished moves `acts` are added to them."""
        case = self._case
        if self.cause not in case.futures:
            case.futures[self.cause] = _Futures(case, self.cause)
        return case.futures[self.cause].draws(case.acts + acts, until)

    def course(self, many, ticks, answer=None, past=False):
        """For each way of acting, [(finish tick, move)], the state of the system from now on: {class id: [draw, tick]}, now first.
        `answer`: ticks after which a repair that gives way is taken to be made again. `past`: from tick 0 on instead."""
        case = self._case
        if self.cause not in case.futures:
            case.futures[self.cause] = _Futures(case, self.cause)
        return case.futures[self.cause].courses([list(case.acts) + list(acts) for acts in many], case.now + ticks, answer, past)

    def began(self):
        """Tick at which this account thinks the trouble showed, or None if it holds that there was none."""
        case = self._case
        if self.cause not in case.futures:
            case.futures[self.cause] = _Futures(case, self.cause)
        start = case.futures[self.cause].start
        return float(np.median(start[np.isfinite(start)])) if np.isfinite(start).any() else None

    def shown(self, acts, at):
        """{signal: (low, high)} expected at one tick if these moves are made."""
        case = self._case
        if self.cause not in case.futures:
            case.futures[self.cause] = _Futures(case, self.cause)
        _, signals = case.futures[self.cause].play(list(case.acts) + list(acts), np.array([at]))
        return {s: (v[0][0], v[0][2]) for s, v in signals.items()}

    def delayed(self, readings, plan, delays, ticks):
        """Harm over `ticks` if the move starts after each of these delays, worked out together. The same sums as
        `forecast` would give for each, in the time of one."""
        case = self._at(readings)
        if case is not self._case:
            return Model(self.cause, self.repair, 0.0, (), {}, None, case).delayed(None, plan, delays, ticks)
        readings = case.readings if readings is None else readings
        now, brief = readings[-1].tick, case.learned.brief
        due = _under_way(brief, readings)
        free = max([now, *(t for t, _ in due)])
        if self.cause not in case.futures:
            case.futures[self.cause] = _Futures(case, self.cause)
        done = dict(move=plan.move, arguments=plan.arguments)
        acts = [done_so_far(readings) + due + [(max(free, now + d) + brief["moves"][plan.move]["ticks"], done)] for d in delays]
        return case.futures[self.cause].harms(acts, now + 1, now + ticks)


class _Futures:
    """DRAWS ways the case may stand under one cause: hidden numbers, then for each signal its equation, base and gain."""

    def __init__(self, case, cause):
        self.case, L, self.played = case, case.learned, {}
        parts = case.parts.get(cause) or [case.parts[NONE][-1]]
        logs = [p.log + case.heard(p, case.acts) for p in parts]
        mass = np.exp(np.concatenate(logs) - logsumexp(np.concatenate(logs)))
        self.rng = rng = np.random.default_rng(case.now)
        picks = np.searchsorted(np.cumsum(mass), (np.arange(DRAWS) + rng.random()) / DRAWS).clip(max=len(mass) - 1)
        rng.shuffle(picks)
        join = lambda get: np.concatenate([get(p) for p in parts])[picks]
        self.theta = {k: join(lambda p: p.theta[k]) for k in parts[0].theta}
        self.start = join(lambda p: p.start)
        self.again, self.ended = join(lambda p: p.again), join(lambda p: p.ended)
        causes = np.concatenate([np.full(len(p.log), i) for i, p in enumerate(parts)])[picks]
        self.who = [(p.cause, np.flatnonzero(causes == i)) for i, p in enumerate(parts) if (causes == i).any()]
        self._draw_luck()
        self.told = {}
        z, self.state = self._run(case.acts, case.now)
        self.told = {s: self._read(x, z, rng) for s, x in case.signals.items()}
        if L.measured(case.acts):                # what they took off the load is known only once the equations are fitted
            self.state = self._run(case.acts, case.now)[1]

    def _same(self, acts):
        """What tells two futures apart: the acts, and any test that disturbs. Waiting and looking lead to the same one."""
        L = self.case.learned
        return tuple((t, x["move"], tuple(sorted((x.get("arguments") or {}).items()))) for t, x in acts
                     if L.brief["moves"].get(x.get("move"), {}).get("kind") == "act" or L.breaks.get(x.get("move")))

    def harms(self, many, first, last):
        key = tuple(map(self._same, many)), first, last
        if key not in self.played:
            self.played[key] = tuple(self._harms(many, first, last))
        # Callers append the no-repair endpoint. Keep that local to each forecast.
        return list(self.played[key])

    def _harms(self, many, first, last):
        _, parts = self._together(many, last)
        ahead = np.arange(first, last + 1)
        return tuple(100 * float(self._lost(part, acts, ahead).mean(axis=0).sum()) for part, acts in zip(parts, many))

    def courses(self, many, last, answer, past=False):
        """The state behind the signals, tick by tick from now, under each set of acts."""
        _, parts = self._together(many, last, answer)
        most, z = self.theta["most"], self._run(self.case.acts, self.case.now)[0]
        was = {name: z[name] if past else z[name][:, -1:] for name in z}
        out = []
        for part, acts in zip(parts, many):
            z = {name: np.concatenate([was[name], v], axis=1) for name, v in part.items()}
            cut = self.case.learned.interrupted(acts)
            kept = np.array([1 - cut.get((0 if past else self.case.now) + t, 0.0) for t in range(z["lack"].shape[1])])
            spare = most[:, None] - 1 - z["drawn"] * most[:, None]
            stop, _ = self._effects(acts)
            back = self._relapses(stop, acts)
            out.append(Course({"BCSO:0025": (1 - z["lack"]) * kept, "BCSO:0042": 1 + z["spent"], "BCSO:0047": 1 - z["emptied"],
                               "BCSO:0052": 1 + z["demand"], "BCSO:0050": spare, "BCSO:0048": spare + 1 + z["demand"]},
                              z["ill"] > 0, z["whole"], z["held"] > 0,
                              np.zeros(DRAWS, bool) if back is None else (back[0] > self.case.now) & (back[0] < self.case.learned.ticks)))
        return out

    def _together(self, many, last, answer=None):
        k, now = len(many), self.case.now
        runs, added = [self._effects(acts) for acts in many], {}
        for i, (_, more) in enumerate(runs):
            for t, amount in more.items():
                added.setdefault(t, np.zeros(k * DRAWS))[i * DRAWS:(i + 1) * DRAWS] = amount
        theta = {name: np.tile(v, k) for name, v in self.theta.items()}
        eased = []
        for i, acts in enumerate(many):
            for a, b, off in self._eased(acts):
                eased.append((a, b, np.zeros(k * DRAWS)))
                eased[-1][2][i * DRAWS:(i + 1) * DRAWS] = off
        held = []
        for i, acts in enumerate(many):
            here = np.repeat(np.arange(k) == i, DRAWS)
            held += [(a, b, here * more, here * worn) for a, b, more, worn in self.case.learned.held(acts)]
        back = [self._relapses(stop, acts, answer) for (stop, _), acts in zip(runs, many)]
        z, _ = simulate(theta, np.tile(self.start, k), np.concatenate([stop for stop, _ in runs]), added, last,
                        tuple(np.tile(v, k) for v in self.state), now + 1, eased, held,
                        None if back[0] is None else tuple(np.concatenate(v) for v in zip(*back)))
        return z, [{name: v[i * DRAWS:(i + 1) * DRAWS] for name, v in z.items()} for i in range(k)]

    def _effects(self, acts):
        stop, added = np.full(DRAWS, np.inf), {}
        for cause, rows in self.who:
            ends, more = self.case.learned.effects({"added": self.theta["added"][rows]}, cause, acts)
            stop[rows] = ends
            for t, amount in more.items():
                added.setdefault(t, np.zeros(DRAWS))[rows] += amount
        return np.where(stop > self.start, stop, np.inf), added

    def _draw_luck(self):
        """For each draw, how long its repair holds: drawn once, so every plan is played against the same luck."""
        L, rng = self.case.learned, np.random.default_rng((self.case.now, 1))
        self.holds_for = np.full(DRAWS, np.inf)
        if not L.weak:
            return
        stop, _ = self._effects(self.case.acts)
        held = np.where(np.isfinite(stop), np.maximum(self.case.now - stop, 0), 0)       # what has held so far
        ages, u, self.luck = np.arange(1, L.ticks + 1), rng.random(DRAWS), rng.random(DRAWS)
        chance = L.gives_way(ages)
        for age in np.unique(held):
            here, left = held == age, np.where(ages > age, chance, 0.0) / max(1 - chance[ages <= age].sum(), 1e-9)
            at = np.searchsorted(np.cumsum(left), u[here])
            self.holds_for[here] = np.append(ages, np.inf)[at]

    def _relapses(self, stop, acts, answer=None):
        """(from, to) of a second spell in each draw: the one already seen, or the one its repair is due. None: never seen."""
        L = self.case.learned
        if not L.weak:
            return None
        due = np.where(np.isfinite(self.again), np.inf, stop + self.holds_for)
        for t, x in acts:
            if x.get("move") in L.secures:
                due = np.where((stop < t) & (t < due) & (self.luck > L.secures[x["move"]]), np.inf, due)
        since, until = np.where(np.isfinite(self.again), self.again, due), np.full(DRAWS, np.inf)
        for cause, rows in self.who:
            for t in sorted(L.repaired(cause, acts), reverse=True):
                until[rows] = np.where(t > since[rows], t, until[rows])
        return since, until if answer is None else np.where(since > self.case.now, np.minimum(until, since + answer), until)

    def _run(self, acts, until, state=None, begin=0):
        stop, added = self._effects(acts)
        return simulate(self.theta, self.start, stop, added, until, state, begin, self._eased(acts),
                        self.case.learned.held(acts), self._relapses(stop, acts))

    def _eased(self, acts):
        """What stated effects take off the load, by draw. In a healthy system effort only follows the load, so the
        change measured on a signal, read back through that draw's equation for effort, is the load carried."""
        out = []
        for a, b, changes in self.case.learned.measured(acts):
            top, below = np.zeros(DRAWS), np.zeros(DRAWS)
            for s, change in changes.items():
                if s in self.told:
                    x, (shape, _, gain, *_) = self.case.signals[s], self.told[s]
                    g = np.where(shape == "spent", gain, 0.0)
                    top, below = top - g * change / x.unit, below + g * g
            out.append((a, b, np.clip(top / (below + FIRST_ERROR ** 2), -EASED, EASED)))
        return out

    def levels(self, s, z, ahead, acts):
        """[draw, tick]: one signal without its reading noise, in units of its resting size."""
        x, (shape, base, gain, spread, pace, side) = self.case.signals[s], self.told[s]
        out = base[:, None] + (side[:, None] * np.sqrt(spread[:, None] + pace[:, None] * (ahead - x.t[-1]).clip(min=0)))
        columns = (ahead - self.case.now - 1).clip(min=0)
        for name in set(shape) - {""}:
            rows = np.flatnonzero(shape == name)
            out[rows] += gain[rows, None] * z[name][rows][:, columns]
        for a, b, changes in self.case.learned.measured(acts):
            if s in changes:                     # an equation in effort or load shows the change by itself
                direct = ~np.isin(shape, ("spent", "demand"))[:, None] & (a <= ahead) & (ahead <= b)
                out = out + direct * changes[s] / x.unit
        return out

    def _lost(self, z, acts, ahead):
        """[draw, tick]: share of a total loss, by the stated harm if there is one, else the share of need unmet."""
        L = self.case.learned
        harm, cut = L.stated.get("harm"), L.interrupted(acts)
        if harm and harm["signal"] in self.told:
            x = self.case.signals[harm["signal"]]
            past = harm["worse"] * (self.levels(harm["signal"], z, ahead, acts) * x.unit + x.centre - harm["limit"])
            lack = np.clip(past / harm["whole"], 0, 1)
        else:
            lack = z["lack"][:, (ahead - self.case.now - 1).clip(min=0)]
        return lack + (1 - lack) * np.array([cut.get(int(t), 0.0) for t in ahead])

    def draws(self, acts, until):
        """Every draw's own course after `now`: {signal: [draw, tick]} without reading noise, and its loss per tick."""
        ahead = np.arange(self.case.now + 1, until + 1)
        z, _ = self._run(acts, until, self.state, self.case.now + 1)
        return {s: self.levels(s, z, ahead, acts) * x.unit + x.centre for s, x in self.case.signals.items()}, self._lost(z, acts, ahead)

    def _read(self, x, z, rng):
        """For each draw: shape used ("" for a signal left to wander), base, gain, and the walk's spread and direction."""
        keep = lambda t: t >= self.case.since
        shape, base, gain = np.full(DRAWS, "", object), np.empty(DRAWS), np.zeros(DRAWS)
        ends, level, var, drift = x.wander(keep)
        spread, pace = np.zeros(DRAWS), np.zeros(DRAWS)
        for cause, rows in self.who:
            forms = () if cause == UNKNOWN else self.case.forms(x.name, cause)
            fits = [x.fit(z[e.shape][rows], e.sign, g, keep) for _, e, g in forms]
            left = math.log(max(1 - sum(w for w, *_ in forms), 1e-12))
            logs = np.array([math.log(w) + f[0] for (w, *_), f in zip(forms, fits)] + [np.full(len(rows), left + e) for e in ends])
            choice = np.argmax(logs + rng.gumbel(size=logs.shape), axis=0)
            for i in np.unique(choice):
                here = choice == i
                who, n = rows[here], here.sum()
                if i < len(forms):
                    _, middle, slope, wide, tilt, own = (v[here] if isinstance(v, np.ndarray) else v for v in fits[i])
                    sign = forms[i][1].sign
                    # A normal cut off at zero gain, drawn through its upper tail so a poor fit stays stable.
                    tail = np.log(rng.random(n)) + log_ndtr(sign * slope / wide)
                    gain[who] = np.maximum(sign * slope - wide * ndtri_exp(tail), 0) * sign
                    base[who] = middle - tilt * (gain[who] - slope) + math.sqrt(own) * rng.standard_normal(n)
                    shape[who] = forms[i][1].shape
                else:
                    j = i - len(forms)
                    base[who], spread[who], pace[who] = level[j], var[j], drift[j]
        return shape, base, gain, spread, pace, rng.standard_normal(DRAWS)

    def play(self, acts, ahead):
        key = self._same(acts), tuple(ahead.tolist())
        if key not in self.played:
            self.played[key] = self._play(acts, ahead)
        return self.played[key]

    def _play(self, acts, ahead):
        now = self.case.now
        z, _ = self._run(acts, max(now + 1, ahead.max()), self.state, now + 1)
        return tuple((100 * self._lost(z, acts, ahead).mean(0)).tolist()), \
            _Later(self.case.signals, lambda: self._signals(z, ahead, acts))

    def _signals(self, z, ahead, acts):
        noise, signals, broken = np.random.default_rng(self.case.now), {}, self.case.learned.broken(acts)
        for s, x in self.case.signals.items():
            out = self.levels(s, z, ahead, acts)
            size = np.maximum(np.abs(out + x.centre / x.unit), 0.1)
            out = out + np.sqrt((x.relative * size) ** 2 + x.error) * noise.standard_normal(out.shape)
            low, middle, high = np.percentile(out, RANGE, axis=0) * x.unit + x.centre
            role = max(self.case.roles.get(s, ()), key=lambda r: r[1], default=(None,))[0]
            moved = np.array([1 + broken.get((role, int(t)), 0.0) for t in ahead])
            low, middle, high = low * moved, middle * moved, high * moved
            signals[s] = tuple(zip(low.tolist(), middle.tolist(), high.tolist()))
        return signals


class _Later(Mapping):
    """The signals of a forecast, worked out when first read: most forecasts are only asked for their harm."""

    def __init__(self, names, work):
        self._names, self._work, self._found = tuple(names), work, None

    def __getitem__(self, name):
        if self._found is None:
            self._found, self._work = self._work(), None
        return self._found[name]

    def __iter__(self):
        return iter(self._names)

    def __len__(self):
        return len(self._names)


_LEARNED = {}


def _learn(ontology, brief, practice):
    """Practice is studied once. The entries keep their inputs alive, so an id cannot be reused while it is a key."""
    key = (id(ontology), repr((sorted(brief["moves"].items()), brief.get("stated"))), brief["ticks"], tuple(map(id, practice)))
    if key not in _LEARNED:
        while len(_LEARNED) >= 4:
            _LEARNED.pop(next(iter(_LEARNED)))
        _LEARNED[key] = (ontology, tuple(practice), _Learned(ontology, brief, tuple(practice)))
    return _LEARNED[key][2]


def likeliest(models, rivals, move):
    """{what a test reports: (likeliest report, a value of that kind seen in practice)} over all rivals. None if unknown."""
    tests, out = models[0]._case.learned.tests, {}
    for item in {i for h in rivals for i in h.predicts.get(move, {})}:
        chance = defaultdict(float)
        for h in rivals:
            for report, p in h.predicts.get(move, {}).get(item, {}).items():
                chance[report] += h.odds * p
        report = max(chance, key=chance.get)
        values = [v for g in tests.seen[move, item].values() for v in g if v is not None] if (move, item) in tests.seen else []
        inside = sorted(v for v in values if isinstance(v, (int, float)) and falls(v, report))
        same = [v for v in values if v == report or json.dumps(v) == report]
        if not inside and not same:
            return None
        out[item] = (report, inside[len(inside) // 2]) if inside else (same[0], same[0])
    return out or None


def learned(ontology, brief, practice):
    """What practice has taught, studied once."""
    return _learn(ontology, brief, practice)


def compile_models(ontology, brief, grounding, readings, practice, settings):
    """One Model per possible cause, most likely first. Odds add to 1 and leave finished tests to the Reasoner."""
    learned = _learn(ontology, brief, practice)
    roles = {}
    for s, r in grounding.roles.items():
        ranked = r.ranked or (((r.role, r.sure),) if r.role else ())
        roles[s] = tuple((c, float(p)) for c, p in ranked if c is not None and p > 0.05)
    # `rebuild` None: these readings are imagined, so they cannot show that the system itself has changed.
    together = defaultdict(float)
    for chance, chosen in grounding.together:          # a role given up above as too unlikely is given up here as well
        together[tuple((s, tuple((c, k) for c, k in chosen.get(s, ()) if any(c == kept for kept, _ in roles[s]))) for s in roles)] += chance
    return _models(_Case(learned, roles, tuple(readings), grounding.rebuild is not None, bool(grounding.rebuild),
                         [(chance, dict(chosen)) for chosen, chance in together.items()]))


def believing(models, prior):
    """The same accounts and evidence for someone who began with other chances: {cause: chance before the readings}."""
    case = copy(models[0]._case)
    case.learned, case.futures = copy(case.learned), {}
    said = {c: max(prior.get(c, 0.0), UNSAID) for c in case.learned.prior}
    case.learned.prior = {c: v / sum(said.values()) for c, v in said.items()}
    case.odds = case.weigh(case.learned.temper)
    return _models(case)


def _models(case):
    models, learned = [], case.learned
    for cause, odds in case.odds.items():
        used = {} if cause == UNKNOWN else {s: tuple(e for _, e, _ in case.forms(s, cause)) for s in case.signals}
        links = {k for es in used.values() for e in es for k in e.path}
        models.append(Model(cause, learned.repair_of(cause), odds, tuple(sorted(links, key=lambda k: (k.source, k.relation, k.target))),
                            used, case.since or None, case, SAYS.get(learned.kind.get(cause))))
    return tuple(sorted(models, key=lambda m: -m.odds))
