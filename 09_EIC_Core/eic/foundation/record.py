"""The one record every stage reads and changes: what is known, how it is known, and what rests on it.

A piece of work is a case. EIC's own abilities are a case too. Nothing is overwritten: a claim is replaced or
withdrawn, and everything that rested on it falls with it, so the next look at the case starts from what still stands.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import sqlite3

from .rules import CONFLICT, FALSE, TRUE, UNKNOWN

KINDS = ("proposed", "simulated", "inferred", "measured")      # weakest first; a stronger kind is believed over a weaker

TABLES = """
CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, rev INTEGER, state TEXT, words TEXT, owner TEXT);
CREATE TABLE IF NOT EXISTS claims(id INTEGER PRIMARY KEY, "case" TEXT, name TEXT, value TEXT, kind TEXT, source TEXT,
                                  at TEXT, stands INTEGER DEFAULT 1, why TEXT);
CREATE TABLE IF NOT EXISTS rests(claim INTEGER, upon INTEGER, PRIMARY KEY(claim, upon));
CREATE TABLE IF NOT EXISTS log(seq INTEGER PRIMARY KEY, "case" TEXT, rev INTEGER, at TEXT, what TEXT, body TEXT);
CREATE INDEX IF NOT EXISTS by_name ON claims("case", name, stands);
"""


class Stale(RuntimeError):
    """Someone changed the case after it was read."""


class Barred(PermissionError):
    """A worker wrote something that was not its to write."""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass(frozen=True)
class Claim:
    id: int
    name: str
    value: object
    kind: str
    source: str
    at: str


class Record:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(TABLES)
        self._deep = 0

    def close(self):
        self.db.close()

    @contextmanager
    def together(self):
        """All of these changes or none of them."""
        if self._deep:
            yield
            return
        self.db.execute("BEGIN IMMEDIATE")
        self._deep = 1
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        finally:
            self._deep = 0

    def open(self, id, words="", owner="owner"):
        """The case with this id, started if it is new. The words are kept exactly as given."""
        with self.together():
            if not self.db.execute("SELECT 1 FROM cases WHERE id=?", (id,)).fetchone():
                self.db.execute("INSERT INTO cases VALUES(?,0,'open',?,?)", (id, words, owner))
        return Case(self, id)

    def cases(self):
        return [r["id"] for r in self.db.execute("SELECT id FROM cases ORDER BY rowid")]


class Case:
    def __init__(self, record, id):
        self.record, self.id = record, id

    def _row(self):
        return self.record.db.execute("SELECT * FROM cases WHERE id=?", (self.id,)).fetchone()

    rev = property(lambda self: self._row()["rev"])
    state = property(lambda self: self._row()["state"])
    words = property(lambda self: self._row()["words"])

    def _note(self, what, **body):
        self.record.db.execute("UPDATE cases SET rev=rev+1 WHERE id=?", (self.id,))
        self.record.db.execute('INSERT INTO log("case",rev,at,what,body) VALUES(?,?,?,?,?)',
                               (self.id, self.rev, now(), what, json.dumps(body)))

    def set(self, state):
        if state not in ("open", "paused", "stopped", "done"):
            raise ValueError(state)
        with self.record.together():
            self.record.db.execute("UPDATE cases SET state=? WHERE id=?", (state, self.id))
            self._note("state", state=state)

    def learn(self, name, value, kind, source, upon=(), seen=None):
        """Add a claim. It replaces what the same source said before under this name, and what rested on that falls."""
        if kind not in KINDS or not source:
            raise ValueError("a claim needs a kind and a source")
        text = json.dumps(value, sort_keys=True)
        with self.record.together():
            if seen is not None and seen != self.rev:
                raise Stale(self.id)
            held = [c.id for u in upon for c in self.claims(u)]
            for c in self.claims(name):
                if c.source == source:
                    if json.dumps(c.value, sort_keys=True) == text and c.kind == kind:
                        self._rest(c.id, held)
                        return c.id
                    self._fall(c.id, f"replaced by a later word from {source}")
            id = self.record.db.execute(
                'INSERT INTO claims("case",name,value,kind,source,at) VALUES(?,?,?,?,?,?)',
                (self.id, name, text, kind, source, now())).lastrowid
            self._rest(id, held)
            self._note("learned", claim=id, name=name, kind=kind, source=source)
        return id

    def _rest(self, id, held):
        self.record.db.executemany("INSERT OR IGNORE INTO rests VALUES(?,?)", [(id, h) for h in held if h != id])

    def withdraw(self, name, why):
        with self.record.together():
            for c in self.claims(name):
                self._fall(c.id, why)

    def _fall(self, id, why):
        rows = self.record.db.execute("""
            WITH RECURSIVE down(id) AS (VALUES(?) UNION SELECT claim FROM rests JOIN down ON upon=down.id)
            SELECT claims.id, name FROM claims JOIN down USING(id) WHERE stands=1""", (id,)).fetchall()
        for r in rows:
            self.record.db.execute("UPDATE claims SET stands=0, why=? WHERE id=?",
                                   (why if r["id"] == id else f"rested on a claim that fell: {why}", r["id"]))
        self._note("fell", why=why, names=sorted({r["name"] for r in rows}))

    def mark(self, stage, what, **more):
        """Note that the work passed through a stage of the design, for the trace. It changes no claim."""
        with self.record.together():
            self._note("stage", stage=stage, did=what, **more)

    def claims(self, name=None):
        rows = self.record.db.execute('SELECT * FROM claims WHERE "case"=? AND stands=1 AND (? IS NULL OR name=?) ORDER BY id',
                                      (self.id, name, name))
        return [Claim(r["id"], r["name"], json.loads(r["value"]), r["kind"], r["source"], r["at"]) for r in rows]

    def best(self, name):
        """The strongest standing claims under a name. More than one value among them is a conflict."""
        found = self.claims(name)
        top = max((KINDS.index(c.kind) for c in found), default=None)
        return [c for c in found if KINDS.index(c.kind) == top]

    def value(self, name, other=None):
        found = self.best(name)
        return found[-1].value if found and self.status(name) != CONFLICT else other

    def status(self, name):
        """true, false, unknown or conflict. A proposal is never enough to make something known."""
        found = self.best(name)
        if not found or found[0].kind == "proposed":
            return UNKNOWN
        if len({json.dumps(c.value, sort_keys=True) for c in found}) > 1:
            return CONFLICT
        return FALSE if found[0].value is False or found[0].value is None else TRUE

    def history(self):
        return [dict(rev=r["rev"], at=r["at"], what=r["what"], **json.loads(r["body"]))
                for r in self.record.db.execute('SELECT * FROM log WHERE "case"=? ORDER BY seq', (self.id,))]
