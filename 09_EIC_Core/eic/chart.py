"""Box 12 of the flow map, the living chart (stage 4).

  save the belief, its proof and where it stops working -> link it to everything built on it
  (`save`) -> does it overturn an old belief? yes: reopen everything built on the old one
  (`_fall`) -> merge or retire what adds nothing (`save` merges repeats, `retire`) -> set a
  date to recheck it (`due`) -> give the next case a better start (`held`, `before`).

One append-only SQLite table. Each action is one row, so a crash leaves all of it or none of it.
Each row carries the hash of the row before it. The present state is worked out from the rows.

States: "held" is the only one a part may use. "reopened" must be proven again. "unknown",
"rejected", "retracted" and "retired" stay on record. A held belief never rests on one that is not held.

Faults: a row or file that does not check out raises ChartCorrupt and nothing is served; a
dependency that was never saved raises KeyError; circular support raises ValueError.
"""
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import exp
import sqlite3

from .contracts import Claim

START = "0" * 64


class ChartCorrupt(RuntimeError):
    """The saved record is damaged or was altered. A person must look at it."""


def _text(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _hash(previous, body):
    return sha256(f"{previous}\n{body}".encode()).hexdigest()


def key(claim):
    """The same claim always has the same id, so a repeat merges with it."""
    return sha256(_text([claim.kind, claim.statement]).encode()).hexdigest()[:16]


class Chart:
    def __init__(self, path):
        try:
            self._db = sqlite3.connect(path, isolation_level=None, timeout=30)
            self._db.execute("PRAGMA synchronous=FULL")
            self._db.executescript("""
              CREATE TABLE IF NOT EXISTS log(seq INTEGER PRIMARY KEY AUTOINCREMENT,
                previous TEXT NOT NULL, body TEXT NOT NULL, hash TEXT NOT NULL);
              CREATE TRIGGER IF NOT EXISTS no_change BEFORE UPDATE ON log
                BEGIN SELECT RAISE(ABORT, 'the chart is append only'); END;
              CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON log
                BEGIN SELECT RAISE(ABORT, 'the chart is append only'); END;""")
        except sqlite3.DatabaseError as error:
            if isinstance(error, sqlite3.OperationalError):
                raise
            raise ChartCorrupt(str(error)) from error
        self.verify()

    def close(self):
        self._db.close()

    # --- reading the record ------------------------------------------------
    def verify(self):
        """Read every row again from disk and check it. Returns the latest hash, for a run record."""
        self._rows, self._beliefs, self._head = [], {}, START
        self._version = None                  # stays None after a fault, so every later call checks again
        try:
            fault = self._db.execute("PRAGMA integrity_check").fetchone()[0]
            if fault != "ok":
                raise ChartCorrupt(fault)
            version = self._db.execute("PRAGMA data_version").fetchone()[0]
            rows = self._db.execute("SELECT seq, previous, body, hash FROM log ORDER BY seq").fetchall()
            last = self._db.execute("SELECT seq FROM sqlite_sequence WHERE name='log'").fetchone()
        except sqlite3.DatabaseError as error:
            raise ChartCorrupt(str(error)) from error
        for place, (seq, previous, body, stamp) in enumerate(rows, 1):
            if seq != place or previous != self._head or stamp != _hash(previous, body):
                raise ChartCorrupt(f"row {place} does not match the chain")
            self._take(seq, body, stamp)
        if (last[0] if last else 0) != len(rows):
            raise ChartCorrupt("rows are missing from the end")
        self._version = version
        return self._head

    def _current(self):
        if self._db.execute("PRAGMA data_version").fetchone()[0] != self._version:
            self.verify()                     # another connection has written

    def _take(self, seq, body, stamp):
        event = dict(json.loads(body), seq=seq)
        self._rows.append(event)
        self._head = stamp
        if "belief" in event:
            self._beliefs[event["id"]] = dict(event["belief"], id=event["id"])
        for name, state in event["states"].items():
            self._beliefs[name].update(state=state, why=event["why"])

    @contextmanager
    def _writing(self):
        """Yields `write`. Checked and written under one lock, so two users cannot cross."""
        self._db.execute("BEGIN IMMEDIATE")
        try:
            self._current()
            made = []

            def write(**event):
                body = _text(dict(event, at=datetime.now(timezone.utc).isoformat()))
                stamp = _hash(self._head, body)
                seq = self._db.execute("INSERT INTO log(previous, body, hash) VALUES(?,?,?)",
                                       (self._head, body, stamp)).lastrowid
                made.append((seq, body, stamp))
            yield write
            self._db.execute("COMMIT")
        except BaseException:
            if self._db.in_transaction:
                self._db.execute("ROLLBACK")
            raise
        for row in made:
            self._take(*row)

    # --- links ---------------------------------------------------------------
    def _stands_for(self, name):
        """A belief merged into another is answered for by that other."""
        while self._beliefs[name].get("into"):
            name = self._beliefs[name]["into"]
        return name

    def _built_on(self, names):
        """Everything resting on any of `names`, at any depth, without the names themselves."""
        above = {}
        for name, belief in self._beliefs.items():
            for below in belief["depends_on"]:
                for support in {below, self._stands_for(below)}:
                    above.setdefault(support, set()).add(name)
            if belief.get("into"):
                above.setdefault(self._stands_for(name), set()).add(name)
        seen, todo = set(names), list(names)
        while todo:
            for name in above.get(todo.pop(), ()):
                if name not in seen:
                    seen.add(name)
                    todo.append(name)
        return seen - set(names)

    def _fall(self, names, state):
        """New states when `names` stop being held: they take `state`, what rests on them reopens."""
        rest = {n: "reopened" for n in self._built_on(names) if self._beliefs[n]["state"] == "held"}
        return dict(rest, **dict.fromkeys(names, state))

    def _need(self, name):
        if name not in self._beliefs:
            raise KeyError(f"no such belief: {name}")

    # --- the actions -----------------------------------------------------------
    def save(self, verdict, *, overturns=(), at=None):
        """Record a verdict and return the belief's id. `at` is the number of cases EIC has seen so far.

        `overturns` names old beliefs that this accepted one shows to be wrong. A held belief
        that comes back rejected is overturned; one that comes back unknown is reopened.
        """
        claim, name = verdict.claim, key(verdict.claim)
        if verdict.state not in ("accepted", "rejected", "unknown"):
            raise ValueError(f"not a verdict: {verdict.state}")
        with self._writing() as write:
            for other in (*claim.depends_on, *overturns):
                self._need(other)
            old = self._beliefs.get(name)
            held = old is not None and old["state"] == "held"
            leaned_on = held or old is not None and bool(old.get("into"))     # others may rest on it
            depends, states = set(claim.depends_on), {}
            if verdict.state == "accepted":
                if held:
                    depends |= set(old["depends_on"])      # a second proof does not free it from the first
                if old and ({self._stands_for(d) for d in depends} & (self._built_on([name]) | {name})) \
                        or name in depends:
                    raise ValueError("circular support")
                shaken = self._built_on(overturns) | set(overturns)
                if shaken & {name, *depends, *map(self._stands_for, depends)}:
                    raise ValueError("a belief cannot overturn itself or what it rests on")
                sound = all(self._beliefs[self._stands_for(d)]["state"] == "held" for d in depends)
                state = "held" if sound else "reopened"
                why = "accepted" if sound else "accepted, but something it rests on is no longer held"
                if sound and overturns:
                    states = self._fall(overturns, "retracted")
                elif leaned_on and not sound:
                    states = self._fall([name], "reopened")
            else:
                if overturns:
                    raise ValueError("only an accepted belief can overturn another")
                state = verdict.state
                why = f"{state} on fresh cases"
                if leaned_on:
                    state = "retracted" if state == "rejected" else "reopened"
                    states = self._fall([name], state)
            due = at + verdict.recheck_after if None not in (at, verdict.recheck_after) else None
            belief = dict(state=state, why=why, claim=asdict(claim), depends_on=sorted(depends), novel=verdict.novel,
                          limits=verdict.limits, recheck_at=due, into=None)
            states[name] = state
            write(action="save", id=name, verdict=verdict.state, belief=belief, states=states, why=why)
        return name

    def _drop(self, action, name, state, why):
        with self._writing() as write:
            self._need(name)
            states = self._fall([name], state)
            write(action=action, id=name, states=states, why=why)
        return sorted(states)

    def reopen(self, name, why):
        """The belief must be proven again, with everything built on it. Returns the ids changed."""
        return self._drop("reopen", name, "reopened", why)

    def retract(self, name, why):
        """The belief was wrong. Everything built on it reopens. Returns the ids changed."""
        return self._drop("retract", name, "retracted", why)

    def retire(self, name, why, *, into=None):
        """Set aside a belief that adds nothing. With `into`, that belief now answers for it."""
        with self._writing() as write:
            self._need(name)
            old = self._beliefs[name]
            if old["state"] != "held":
                raise ValueError("only a held belief can be retired")
            built = self._built_on([name])
            if into is None and any(self._beliefs[n]["state"] == "held" for n in built):
                raise ValueError("other beliefs rest on it, so it adds something")
            if into is not None:
                self._need(into)
                if self._beliefs[into]["state"] != "held" or into == name or into in built:
                    raise ValueError("it can only merge into a held belief that does not rest on it")
            belief = {k: v for k, v in old.items() if k != "id"}
            write(action="retire", id=name, belief=dict(belief, into=into), states={name: "retired"}, why=why)

    # --- what other parts read ---------------------------------------------------
    def belief(self, claim):
        """The present view of one belief, by claim or id. None if it was never recorded."""
        self._current()
        found = self._beliefs.get(key(claim) if isinstance(claim, Claim) else claim)
        return json.loads(_text(found)) if found else None

    def held(self, kind=None):
        """What the next case may start from."""
        self._current()
        return [json.loads(_text(b)) for b in self._beliefs.values()
                if b["state"] == "held" and kind in (None, b["claim"]["kind"])]

    def before(self, claim):
        """For Claim.before: 0.0 when the chart has never held it, None when it is in doubt.

        For a held belief, its proof against even odds.
        """
        found = self.belief(claim)
        if found and found["state"] == "retired" and found["into"]:
            found = self._beliefs[self._stands_for(found["id"])]
        if found is None or found["state"] in ("rejected", "retracted"):
            return 0.0
        proof = found["limits"].get("log_e_value")
        return 1 / (1 + exp(-proof)) if found["state"] == "held" and proof is not None else None

    def due(self, now):
        """Beliefs to test again at `now` cases: held ones whose date has come or was never set, and every reopened
        one, once all it rests on is held."""
        def sound(b):
            return all(self._beliefs[self._stands_for(d)]["state"] == "held" for d in b["depends_on"])
        return [b["id"] for b in self.held() if b["recheck_at"] is None or b["recheck_at"] <= now] + \
               [n for n, b in self._beliefs.items() if b["state"] == "reopened" and sound(b)]

    def history(self, claim=None):
        """Every action, or every action that touched one belief, oldest first."""
        self._current()
        name = key(claim) if isinstance(claim, Claim) else claim
        return [json.loads(_text(e)) for e in self._rows if name is None or name == e["id"] or name in e["states"]]
