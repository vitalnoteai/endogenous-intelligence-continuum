"""Project-scoped, append-only evidence on the engineering kit's SQLite store."""
import json
import os
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from ..kit.engine import OPS, System, digest, js, need, op


def now():
    return datetime.now(timezone.utc).isoformat()


def directory(project):
    base = Path(os.environ.get("EIC_STATE_DIR", Path.home() / ".eic" / "continuum"))
    return base / digest(project)


class Journal(System):
    """One connection per request. Candidate work happens outside write transactions."""

    def __init__(self, project):
        root = directory(project)
        root.mkdir(parents=True, exist_ok=True)
        super().__init__(root, ask=None)
        self.project = project
        self.db.db.executescript("""
          CREATE TABLE IF NOT EXISTS episodes(
            seq INTEGER PRIMARY KEY, run TEXT UNIQUE REFERENCES runs(id),
            kind TEXT, stamp TEXT, valid INTEGER DEFAULT 1, fingerprint TEXT);
          CREATE TABLE IF NOT EXISTS bindings(
            scope TEXT PRIMARY KEY, run TEXT REFERENCES episodes(run));
          CREATE TABLE IF NOT EXISTS exposures(
            scope TEXT, point TEXT, run TEXT, PRIMARY KEY(scope,point));
          CREATE TABLE IF NOT EXISTS outcomes(
            forecast TEXT PRIMARY KEY, run TEXT REFERENCES episodes(run));
          CREATE TABLE IF NOT EXISTS readings_index(
            reading TEXT PRIMARY KEY, run TEXT REFERENCES episodes(run));
          CREATE INDEX IF NOT EXISTS event_by_run ON events(run,seq);
          CREATE INDEX IF NOT EXISTS recent ON episodes(kind,valid,seq);
        """)
        self.run = uuid4().hex
        self.rev = 1
        self.epoch = self.latest()

    def latest(self):
        return self.db.db.execute("SELECT coalesce(max(seq),0) FROM episodes").fetchone()[0]

    def begin(self, kind, **intent):
        self.kind = kind
        self.sync(dict(run=self.run, revision=1, kind=kind, project=self.project, **intent))

    def event(self, kind, **data):
        self.db.event(self.run, kind, at=now(), **data)

    def record(self, run, *, history=False):
        row = self.db.one("""SELECT e.*,r.body FROM episodes e JOIN results r USING(run)
                             WHERE e.run=? AND r.rev=1""", run)
        need(history or row["valid"], "This record was withdrawn. Inspect project history.")
        body = json.loads(row.pop("body"))
        need(digest(body) == row["fingerprint"], "Stored result failed its integrity check.")
        return row, body

    @op(4)
    def active(self, scope):
        row = self.db.db.execute("SELECT run FROM bindings WHERE scope=?", (scope,)).fetchone()
        return self.record(row[0])[1] if row else None

    def library(self):
        rows = self.db.db.execute("""SELECT b.run FROM bindings b JOIN episodes e USING(run)
                                      WHERE e.kind='learn' ORDER BY b.rowid DESC LIMIT 12""")
        return [self.record(r[0])[1] for r in rows]

    def claim(self, scope, points):
        """A scored point cannot become another confirmation point in this scope."""
        for x in points:
            ok = self.db.db.execute("INSERT OR IGNORE INTO exposures VALUES(?,?,?)",
                                    (scope, digest(x), self.run)).rowcount
            need(ok, "Previously submitted input in this scope. Use fresh observations or inspect history.")

    @op(35)
    def invalidate(self, run):
        children = self.db.db.execute("""
          WITH RECURSIVE affected(id) AS (
            VALUES(?) UNION SELECT child FROM links JOIN affected ON parent=affected.id)
          SELECT id FROM affected""", (run,)).fetchall()
        ids = [row[0] for row in children]
        for key in ids:
            self.db.db.execute("UPDATE episodes SET valid=0 WHERE run=?", (key,))
            self.db.db.execute("DELETE FROM bindings WHERE run=?", (key,))
        self.event("withdrawn", records=ids)
        return ids

    @contextmanager
    def commit(self, result, parents=()):
        """Commit a result, dependencies and any binding changes together or none."""
        with self.db.tx() as q:
            q("PRAGMA defer_foreign_keys=ON")
            self.db.current(self.run, 1)
            need(self.latest() == self.epoch, "Project changed during evaluation. Recheck current evidence.")
            result.update(run=self.run, project=self.project, revision=1)
            for parent in set(parents):
                self.record(parent)
                q("INSERT INTO links VALUES(?,?)", (parent, self.run))
            yield q
            counts = Counter(t["op"] for t in self.trace)
            result["operations"] = sorted(counts)
            self.event("operations", calls=[dict(id=k, name=OPS[k]["name"], requirement="R"+OPS[k]["page"],
                                                 count=counts[k]) for k in sorted(counts)])
            q("INSERT INTO results VALUES(?,?,?)", (self.run, 1, js(result)))
            q("INSERT INTO episodes(run,kind,stamp,fingerprint) VALUES(?,?,?,?)",
              (self.run, self.kind, now(), digest(result)))
            self.event("delivered", fingerprint=digest(result))

    def explain(self, run):
        meta, result = self.record(run, history=True)
        events = [dict(seq=seq, kind=kind, **json.loads(body)) for seq, kind, body in
                  self.db.db.execute("SELECT seq,kind,body FROM events WHERE run=? ORDER BY seq", (run,))]
        parents = [r[0] for r in self.db.db.execute("SELECT parent FROM links WHERE child=?", (run,))]
        return dict(metadata=meta, result=result, events=events, dependencies=parents)
