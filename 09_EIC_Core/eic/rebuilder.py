"""Box 14, Rebuilder (stage 5, again after 6). Slow loop, between cases.

Steps on the map, in order, all inside `Rebuilder.step`:
  pick one: how it reasons, discovers, invents or learns; make a changed copy ... `_copy`
  run old and new on unrelated problems ........................................ `_better`
  better, and quicker to find the next gain? no: roll back, keep the old one ... `_quicker`
  are all old abilities still intact? no: roll back ............................ `_intact`
  do you approve it? no: it stays out .......................................... `approve`
  release it, ready to undo ..................................... `Store.release`, `rollback`

A version is plain data, never program code:
  {"values": {name: number or option}, "search": {"evidence": {move: [weight, mean gain]}, "steps": {name: share of range}}}
`search` is how the version looks for its own next gain (`seek`). The live version searches many
times over: this measures what a gain costs it, and the best find becomes the changed copy, which
carries what those searches learned. So a later gain can really cost less, and a copy with a worse
search can lose. The copy's own cost is measured on problems nobody has seen.

The charter is written once by the person and fixes everything a version must not touch: the
space of values, the problem families, the size of a gain, and the error rate.

  evaluate(version, problems, seed) -> (scores, cost)
      problems: [{"family": one from the charter, "draw": int}]; scores: one number per problem,
      higher is better, None if unknown; cost: what the run used, above 0. The same seed must give
      two versions the same luck.
  approve(report) -> True releases. Anything else, an error included, keeps the version out.

Error rate. Attempt n is tested at error_rate / (n (n + 1)); over any number of attempts these sum
to error_rate. "Better" and "quicker" must both pass at that level, so the chance that a version
which is not both is ever released is at most error_rate. Attempts are counted before they are run,
so a crash uses one up. "Intact" is shown for each family at error_rate, for each attempt.

Failure: a wrong form raises before anything runs. A result that is missing, or an evaluate that
fails, makes the attempt "unknown", which is a rollback with its record kept.
"""
from contextlib import contextmanager
import hashlib
import json
import math
import sqlite3

import numpy as np

AREAS = ("reason", "discover", "invent", "learn")
CHARTER = dict(space=dict, practice=list, unrelated=list, min_gain=float, tolerance=float, error_rate=float, seed=int,
               screen=int, confirm=int, draws=int, searches=int, max_changes=int)
FLIPS = 20_000             # random sign flips in a paired test; the smallest error rate it can show is 1 in 20,001
STEP = (0.02, 0.5)         # smallest and largest change, as a share of a value's range
WIDEN, NARROW = 1.5, 0.7   # a step that paid is stretched; two that did not undo one that did
MOST_WEIGHT = 8.0          # evidence never weighs more than this many trials, so it can be overturned
FADE = 0.5                 # after a change the old evidence is about a different version, and counts half


class Unknown(Exception):
    """A result needed for a decision is missing."""


def text(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(text(value).encode()).hexdigest()


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def check_charter(charter):
    if set(charter) != set(CHARTER):
        raise ValueError(f"the charter needs exactly {sorted(CHARTER)}")
    for name, kind in CHARTER.items():
        good = isinstance(charter[name], kind) if kind in (dict, list) else _is_number(charter[name]) and charter[name] > 0
        if not good or kind is int and int(charter[name]) != charter[name]:
            raise ValueError(f"charter: {name}")
    for name, rule in charter["space"].items():
        ranged = _is_number(rule.get("low")) and _is_number(rule.get("high")) and rule["low"] < rule["high"]
        if rule.get("area") not in AREAS or not (ranged or len(rule.get("options", ())) > 1):
            raise ValueError(f"charter: space of {name}")
    old, new = ({text(f) for f in charter[k]} for k in ("practice", "unrelated"))
    if old & new or not old:
        raise ValueError("unrelated problems must not be practice problems")
    if max(2.0 ** -len(new), 2.0 ** -charter["searches"]) > charter["error_rate"] / 2:
        raise ValueError("too few unrelated families or searches to ever show anything at this error rate")


def moves(space):
    """Every single change a version can make: a value up or down, or a switch to another option."""
    for name, rule in space.items():
        for kind in rule.get("options") or ("+", "-"):
            yield f"{name}={kind}" if "options" in rule else name + kind, name, kind


def check_version(body, charter):
    if not isinstance(body, dict) or set(body) != {"values", "search"} or set(body["search"]) != {"evidence", "steps"}:
        raise ValueError("a version is {'values', 'search': {'evidence', 'steps'}}")
    space, values = charter["space"], body["values"]
    if set(values) != set(space):
        raise ValueError("a version sets exactly the values the charter names")
    for name, rule in space.items():
        value = values[name]
        if not (value in rule["options"] if "options" in rule else _is_number(value) and rule["low"] <= value <= rule["high"]):
            raise ValueError(f"outside the charter: {name}")
    known, steps = {m for m, *_ in moves(space)}, body["search"]["steps"]
    for move, pair in body["search"]["evidence"].items():
        if move not in known or len(pair) != 2 or not all(map(_is_number, pair)) or not 0 <= pair[0] <= MOST_WEIGHT:
            raise ValueError(f"not usable evidence: {move}")
    if set(steps) != {n for n, r in space.items() if "options" not in r} or not all(
            _is_number(s) and STEP[0] <= s <= STEP[1] for s in steps.values()):
        raise ValueError("not usable steps")


def founder(values, charter, step=0.2):
    """A first version that knows nothing yet about where its gains are."""
    return dict(values=dict(values), search=dict(evidence={}, steps={
        n: step for n, r in charter["space"].items() if "options" not in r}))


class Store:
    """Versions with parent links, never altered, and one live pointer: the newest line of the log.

    Every change is one SQLite transaction flushed to disk, so a crash leaves it done or not begun.
    """

    def __init__(self, path, charter=None, first=None):
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.execute("PRAGMA synchronous=FULL")
        with self._write():
            for table in ("charter(body TEXT)", "versions(id TEXT PRIMARY KEY, parent TEXT, body TEXT)",
                          "log(n INTEGER PRIMARY KEY, kind TEXT, live TEXT, note TEXT)"):
                self.db.execute(f"CREATE TABLE IF NOT EXISTS {table}")
                name = table.split("(")[0]
                for verb in ("UPDATE", "DELETE"):
                    self.db.execute(f"CREATE TRIGGER IF NOT EXISTS {name}_{verb} BEFORE {verb} ON {name} "
                                    "BEGIN SELECT RAISE(ABORT, 'records are never altered'); END")
            row = self.db.execute("SELECT body FROM charter").fetchone()
            if row is None:
                if charter is None or first is None:
                    raise ValueError("a new store needs a charter and a first version")
                check_charter(charter)
                check_version(first, charter)
                self.db.execute("INSERT INTO charter VALUES(?)", (text(charter),))
                self._log("release", self._add(first, None), dict(reason="founder"))
            elif charter is not None and text(charter) != row[0]:
                raise ValueError("the charter of this store is already set")
        self.charter = json.loads(self.db.execute("SELECT body FROM charter").fetchone()[0])

    @contextmanager
    def _write(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def _add(self, body, parent):
        key = digest([parent, body])
        self.db.execute("INSERT OR IGNORE INTO versions VALUES(?,?,?)", (key, parent, text(body)))
        return key

    def _log(self, kind, live, note):
        return self.db.execute("INSERT INTO log(kind, live, note) VALUES(?,?,?)", (kind, live, text(note))).lastrowid

    def live(self):
        return self.db.execute("SELECT live FROM log ORDER BY n DESC LIMIT 1").fetchone()[0]

    def parent(self, key):
        return self._row(key)[0]

    def body(self, key):
        parent, body = self._row(key)
        body = json.loads(body)
        if digest([parent, body]) != key:
            raise ValueError(f"version {key[:12]} is damaged")
        return body

    def _row(self, key):
        row = self.db.execute("SELECT parent, body FROM versions WHERE id=?", (key,)).fetchone()
        if row is None:
            raise KeyError(key)
        return row

    def lineage(self, key):
        line = [key]
        while (key := self.parent(key)) is not None:
            line.append(key)
        return line

    def history(self):
        return [dict(json.loads(note), kind=kind, live=live)
                for kind, live, note in self.db.execute("SELECT kind, live, note FROM log ORDER BY n")]

    def begin(self):
        """Count an attempt before it is run."""
        with self._write():
            n = 1 + self.db.execute("SELECT COUNT(*) FROM log WHERE kind='attempt'").fetchone()[0]
            self._log("attempt", self.live(), dict(attempt=n))
        return n

    def keep(self, report, body, parent):
        """Store a version that did not go live, with its record."""
        with self._write():
            key = self._add(body, parent) if body else None
            self._log("kept out", self.live(), dict(report, child=key))
        return key

    def release(self, body, parent, report):
        with self._write():
            if self.live() != parent:
                raise RuntimeError("another version went live in the meantime")
            key = self._add(body, parent)
            self._log("release", key, dict(report, child=key))
        return key

    def rollback(self, to=None, reason=""):
        """Make the parent, or any older ancestor, live again."""
        with self._write():
            live = self.live()
            older = self.lineage(live)[1:]
            to = to or (older[0] if older else None)
            if to not in older:
                raise ValueError("can only roll back to an ancestor of the live version")
            self.body(to)
            self._log("rollback", to, dict(reason=reason, undone=live))
        return to


def _learn(evidence, move, gain):
    weight, mean = evidence.get(move, (0.0, 0.0))
    evidence[move] = [min(MOST_WEIGHT, weight + 1), (weight * mean + gain) / (weight + 1)]


def flip_test(gaps, seed):
    """One-sided chance of a mean this high if old and new were alike. Then a pair's sign is a coin toss."""
    gaps = np.asarray(gaps, float)
    signs = np.random.default_rng(seed).choice((-1.0, 1.0), (FLIPS, len(gaps)))
    return float((1 + np.sum(signs @ gaps >= gaps.sum() - 1e-12)) / (1 + FLIPS))


class Rebuilder:
    def __init__(self, store):
        self.store, self.charter = store, store.charter

    def step(self, parent, evaluate, approve, candidate=None):
        """One attempt from the live version `parent`. `candidate` is a changed copy brought from outside
        (the Inventor, a person); without it the version looks for its own. Returns the record."""
        store = self.store
        if parent != store.live():
            raise ValueError("a step starts from the live version")
        old = store.body(parent)
        if candidate is not None:
            check_version(candidate, self.charter)
        n = store.begin()
        report = dict(attempt=n, parent=parent, level=self.charter["error_rate"] / (n * (n + 1)))
        child = candidate
        try:
            if child is None:
                before = self._searches(old, evaluate, n, "old")
                found = self._copy(old, before, self._refused(parent))
                if found is None:
                    return self._out(report, "no new gain found", None, parent)
                child = found.pop("child")
                report |= found
            else:
                before = None
            for check in (self._better, self._quicker, self._intact):
                report[check.__name__[1:]] = result = check(old, child, evaluate, n, report["level"], before)
                if not result["passed"]:
                    return self._out(report, f"rolled back: not {check.__name__[1:]}", child, parent)
        except Exception as fault:                      # whatever evaluate raised: nothing was shown
            return self._out(report, f"unknown: {type(fault).__name__}: {fault}", child, parent)
        try:
            approved = approve(json.loads(text(dict(report, old=old, new=child)))) is True
        except Exception as fault:
            approved, report["approval"] = False, f"{type(fault).__name__}: {fault}"
        if not approved:
            return self._out(report, "not approved", child, parent)
        report |= dict(state="released", reason="better, quicker, intact and approved")
        return dict(report, child=store.release(child, parent, report))

    def _out(self, report, reason, child, parent):
        report |= dict(state="kept out", reason=reason)
        return dict(report, child=self.store.keep(report, child, parent))

    # --- pick one area and make a changed copy -----------------------------
    def _searches(self, version, evaluate, attempt, whose):
        return [self.seek(version, evaluate, self._seed(attempt, f"next gain of the {whose}", k))
                for k in range(int(self.charter["searches"]))]

    def _refused(self, parent):
        """Moves already tried from this version and kept out: another go would only spend another attempt."""
        return {h["move"] for h in self.store.history() if h["kind"] == "kept out" and h["parent"] == parent and "move" in h}

    def _copy(self, old, searches, refused):
        """The largest confirmed gain not yet refused, and with it all the searches learned about where gains are."""
        found = max((s for s in searches if s["change"] and s["move"] not in refused), key=lambda s: s["gain"], default=None)
        if found is None:
            return None
        name, value = found["change"]
        evidence = {k: list(v) for k, v in old["search"]["evidence"].items()}
        for move, gain in (t for s in searches for t in s["trials"]):
            _learn(evidence, move, gain)
        evidence = {k: [w * FADE, m] for k, (w, m) in evidence.items()}
        steps = {n: float(np.exp(np.mean([math.log(s["steps"][n]) for s in searches]))) for n in old["search"]["steps"]}
        return dict(child=dict(values=dict(old["values"], **{name: value}), search=dict(evidence=evidence, steps=steps)),
                    area=self.charter["space"][name]["area"], move=found["move"], change={name: [old["values"][name], value]})

    def seek(self, version, evaluate, seed):
        """The version's own search for its next gain, on practice problems. Cost counts every run it needs."""
        charter, r = self.charter, np.random.default_rng(seed)
        evidence = {k: list(v) for k, v in version["search"]["evidence"].items()}
        steps = dict(version["search"]["steps"])
        spent, change, trials = 0.0, None, []
        for tried in range(1, charter["max_changes"] + 1):
            move, name, value = self._pick(version["values"], evidence, steps, r)
            copy = dict(version, values=dict(version["values"], **{name: value}))
            gain, _, cost = self._trial(version, copy, evaluate, charter["screen"], r)
            spent += cost
            confirmed = False
            if gain is not None and gain >= charter["min_gain"]:
                gain, doubt, cost = self._trial(version, copy, evaluate, charter["confirm"], r)
                spent += cost
                # 1.645: one-sided 95%. Old and new searches face the same bar, so it cannot favour either.
                confirmed = gain is not None and gain >= charter["min_gain"] and gain > 1.645 * doubt
            if gain is not None:
                _learn(evidence, move, gain)
                trials.append((move, gain))
            if name in steps:
                steps[name] = float(np.clip(steps[name] * (WIDEN if confirmed else NARROW ** 0.5), *STEP))
            if confirmed:
                change = (name, value)
                break
        return dict(change=change, move=move, gain=gain, cost=spent, tried=tried, trials=trials, steps=steps)

    def _pick(self, values, evidence, steps, r):
        """Draw a believable gain for every possible move from the evidence so far, and take the best."""
        scale = max([self.charter["min_gain"]] + [abs(m) for _, m in evidence.values()])
        options = []
        for move, name, kind in moves(self.charter["space"]):
            rule, value = self.charter["space"][name], kind
            if "options" not in rule:
                width = (rule["high"] - rule["low"]) * steps[name] * (1 if kind == "+" else -1)
                value = float(np.clip(values[name] + width, rule["low"], rule["high"]))
            if value == values[name]:
                continue
            weight, mean = evidence.get(move, (0.0, 0.0))
            options.append((r.normal(weight * mean / (weight + 1), scale / math.sqrt(weight + 1)), move, name, value))
        return max(options)[1:]

    # --- run old and new on the same problems ------------------------------
    def _run(self, version, problems, seed, evaluate):
        scores, cost = evaluate(json.loads(text(version)), [dict(p) for p in problems], seed)
        if len(scores) != len(problems) or not _is_number(cost) or cost <= 0:
            raise Unknown("evaluate did not return one score per problem and a cost")
        return [float(s) if _is_number(s) else math.nan for s in scores], float(cost)

    def _pairs(self, old, new, evaluate, problems, seed):
        """New minus old, problem by problem. A pair the old one could not score is left out for both."""
        a, spent = self._run(old, problems, seed, evaluate)
        b, more = self._run(new, problems, seed, evaluate)
        gaps = np.array(b) - np.array(a)
        lost = np.isnan(b) & ~np.isnan(a)
        return gaps, bool(lost.any()), spent + more

    def _trial(self, old, new, evaluate, count, r):
        families = self.charter["practice"]
        problems = [dict(family=families[i % len(families)], draw=int(r.integers(2 ** 53)))
                    for i in r.permutation(len(families) * math.ceil(count / len(families)))[:count]]
        gaps, lost, cost = self._pairs(old, new, evaluate, problems, int(r.integers(2 ** 53)))
        gaps = gaps[~np.isnan(gaps)]
        if lost or len(gaps) < 2:
            return None, None, cost
        return float(gaps.mean()), float(gaps.std(ddof=1) / math.sqrt(len(gaps))), cost

    def _seed(self, attempt, purpose, extra=0):
        return int(digest([self.charter["seed"], attempt, purpose, extra])[:13], 16)

    def _by_family(self, old, new, evaluate, families, attempt, purpose):
        r, draws = np.random.default_rng(self._seed(attempt, purpose)), int(self.charter["draws"])
        problems = [dict(family=f, draw=int(r.integers(2 ** 53))) for f in families for _ in range(draws)]
        gaps, lost, _ = self._pairs(old, new, evaluate, problems, int(r.integers(2 ** 53)))
        gaps = gaps.reshape(len(families), draws)
        if lost or np.isnan(gaps).all(axis=1).any():
            raise Unknown("the new version gave no score where one was needed")
        return gaps

    # --- the four questions --------------------------------------------------
    def _better(self, old, new, evaluate, attempt, level, _):
        """Each unrelated family counts once, however many draws it has."""
        gaps = np.nanmean(self._by_family(old, new, evaluate, self.charter["unrelated"], attempt, "better"), axis=1)
        p = flip_test(gaps, self._seed(attempt, "better test"))
        return dict(passed=p <= level, gain=float(gaps.mean()), p=p, families=len(gaps))

    def _quicker(self, old, new, evaluate, attempt, level, before):
        """What the next gain cost the old version, and what the one after costs the new, over many searches.
        A search that gives up is charged all it spent, and the count of those is reported."""
        before = before or self._searches(old, evaluate, attempt, "old")
        after = self._searches(new, evaluate, attempt, "new")
        logs = np.log([[a["cost"], b["cost"]] for a, b in zip(before, after)])
        gave_up = [sum(s["change"] is None for s in side) for side in (before, after)]
        p = flip_test(logs[:, 0] - logs[:, 1], self._seed(attempt, "quicker test"))
        middle = np.exp(logs.mean(0))
        return dict(passed=p <= level and gave_up[1] <= gave_up[0], cost_before=float(middle[0]),
                    cost_after=float(middle[1]), p=p, gave_up=gave_up, searches=len(logs))

    def _intact(self, old, new, evaluate, attempt, level, _):
        """For every family, fresh problems must show that no more than `tolerance` was lost."""
        families = self.charter["practice"] + self.charter["unrelated"]
        gaps = self._by_family(old, new, evaluate, families, attempt, "intact")
        lost = []
        for i, (family, row) in enumerate(zip(families, gaps)):
            row = row[~np.isnan(row)]
            if flip_test(row + self.charter["tolerance"], self._seed(attempt, "intact test", i)) > self.charter["error_rate"]:
                lost.append(family)
        return dict(passed=not lost, not_shown_intact=lost, families=len(families))
