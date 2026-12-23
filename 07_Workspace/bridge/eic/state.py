"""The one state every request enters and every mechanism reads and writes.

It lives beside the project's evidence journal and survives restarts. A request row holds what the
person means, what they need, what is true, what must change and how success will be judged. All
other rows (examples, capabilities, operations, judgement, questions, attempts, events) exist to
move some request from open to delivered, or to keep the system able to do so.
"""
import gzip
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from uuid import uuid4

from ..continuum.journal import directory
from .values import pack, unpack

SEED = Path(__file__).with_name("seed.json.gz")
SCHEMA = """
CREATE TABLE IF NOT EXISTS request(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, text TEXT, kind TEXT, status TEXT,
  meaning TEXT, need TEXT, truth TEXT, change TEXT, success TEXT,
  answer TEXT, confidence REAL, basis TEXT, capability TEXT, outcome TEXT, note TEXT, deadline REAL, practice INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS kind(id TEXT PRIMARY KEY, seq INTEGER, created TEXT, title TEXT, reading TEXT, words TEXT, gap TEXT, spent REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS evidence(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, question TEXT, answer TEXT, source TEXT, withheld INTEGER, valid INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS capability(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, status TEXT, program TEXT, form TEXT, reading TEXT, how TEXT,
  bits REAL, evidence REAL, passed INTEGER, tested INTEGER, right REAL DEFAULT 0, wrong REAL DEFAULT 0, open REAL DEFAULT 0, surprise REAL DEFAULT 0,
  anew INTEGER DEFAULT 0, disagreed INTEGER DEFAULT 0, rivals TEXT, record TEXT, note TEXT, seen INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS operation(name TEXT PRIMARY KEY, created TEXT, form TEXT, body TEXT, phrase TEXT, uses INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS policy(version INTEGER PRIMARY KEY, created TEXT, body TEXT, status TEXT, report TEXT);
CREATE TABLE IF NOT EXISTS lesson(seq INTEGER PRIMARY KEY, looks TEXT, used TEXT, tactic TEXT, weight REAL, source TEXT);
CREATE TABLE IF NOT EXISTS trial(seq INTEGER PRIMARY KEY, facts TEXT, right INTEGER);
CREATE TABLE IF NOT EXISTS question(id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, request TEXT, gap TEXT, text TEXT, body TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS event(seq INTEGER PRIMARY KEY, stamp TEXT, action TEXT, subject TEXT, forecast TEXT, observed TEXT, seconds REAL);
CREATE TABLE IF NOT EXISTS memo(key TEXT PRIMARY KEY, body TEXT);
CREATE INDEX IF NOT EXISTS request_kind ON request(kind, status);
CREATE INDEX IF NOT EXISTS evidence_order ON evidence(kind, valid, seq);
CREATE INDEX IF NOT EXISTS capability_kind ON capability(kind, status);
"""
JSON = {"meaning", "need", "truth", "change", "success", "basis", "outcome", "words", "gap", "program", "form", "reading", "how", "report", "looks",
        "used", "body", "forecast", "observed", "rivals", "facts"}
OPEN = ("open", "waiting")


def now():
    return datetime.now(timezone.utc).isoformat()


class State:
    def __init__(self, project):
        root = directory(project)
        root.mkdir(parents=True, exist_ok=True)
        self.project, self.root, self.lock = project, root, RLock()
        self.db = sqlite3.connect(root / "state.sqlite3", check_same_thread=False, isolation_level=None, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(SCHEMA)
        if "seen" not in {r["name"] for r in self.db.execute("PRAGMA table_info(capability)")}:       # a state begun before methods were audited
            self.db.execute("ALTER TABLE capability ADD COLUMN seen INTEGER DEFAULT 0")
        self.depth = 0

    def endow(self, path=None):
        """Start a new project from what EIC has learned about learning itself.

        Judgement about where effort pays, trust in evidence, time estimates, named parts and proved
        methods come along. No request, example or answer does. All of it stays open to revision.
        """
        path = Path(path or os.environ.get("EIC_SEED") or SEED)
        if self.memo("endowed") is not None or self.count("policy") or not path.is_file():
            return False
        held = json.loads(gzip.decompress(path.read_bytes()))
        with self.together():
            if held.get("policy"):
                self.add("policy", version=1, created=now(), body=held["policy"], status="active", report={"source": "seed", **(held.get("about") or {})})
            for key in ("trust", "hazard", "field"):
                if held.get(key):
                    self.memo(key, held[key])
            for row in held.get("operations", ()):
                names = ",".join(row)
                self.db.execute(f"INSERT OR IGNORE INTO operation({names}) VALUES({','.join('?' * len(row))})", list(row.values()))
            self.memo("inherited", held.get("precedents") or [])
            self.memo("endowed", {"at": now(), **(held.get("about") or {})})
        return True

    # -------------------------------------------------- plain storage

    @contextmanager
    def together(self):
        """Changes that take effect as one, or not at all."""
        with self.lock:
            self.depth += 1
            if self.depth == 1:
                self.db.execute("BEGIN IMMEDIATE")
            try:
                yield self
            except BaseException:
                self.depth -= 1
                if self.depth == 0:
                    self.db.execute("ROLLBACK")
                raise
            self.depth -= 1
            if self.depth == 0:
                self.db.execute("COMMIT")

    @staticmethod
    def _out(name, value):
        return json.dumps(pack(value), ensure_ascii=False, separators=(",", ":")) if name in JSON and value is not None else value

    @staticmethod
    def _in(row):
        out = dict(row)
        for name in out:
            if name in JSON and out[name] is not None:
                out[name] = json.loads(out[name])
        return out

    def add(self, table, **row):
        with self.lock:
            if table in ("request", "kind", "evidence", "capability", "question"):
                row.setdefault("id", uuid4().hex)
                row["seq"] = self.db.execute(f"SELECT coalesce(max(seq),0)+1 FROM {table}").fetchone()[0]
                row.setdefault("created", now())
            names = list(row)
            self.db.execute(f"INSERT INTO {table}({','.join(names)}) VALUES({','.join('?' * len(names))})",
                            [self._out(n, row[n]) for n in names])
            return row.get("id")

    def set(self, table, key, **changes):
        column = {"operation": "name", "policy": "version", "memo": "key"}.get(table, "id")
        with self.lock:
            self.db.execute(f"UPDATE {table} SET {','.join(f'{n}=?' for n in changes)} WHERE {column}=?",
                            [self._out(n, v) for n, v in changes.items()] + [key])

    def get(self, table, key):
        column = {"operation": "name", "policy": "version", "memo": "key"}.get(table, "id")
        with self.lock:
            row = self.db.execute(f"SELECT * FROM {table} WHERE {column}=?", (key,)).fetchone()
        return self._in(row) if row else None

    def find(self, table, where="1=1", values=(), order="seq", limit=None):
        with self.lock:
            rows = self.db.execute(f"SELECT * FROM {table} WHERE {where}" + (f" ORDER BY {order}" if order else "")
                                   + (f" LIMIT {int(limit)}" if limit else ""), tuple(values)).fetchall()
        return [self._in(r) for r in rows]

    def count(self, table, where="1=1", values=()):
        with self.lock:
            return self.db.execute(f"SELECT count(*) FROM {table} WHERE {where}", tuple(values)).fetchone()[0]

    def memo(self, key, value=None):
        with self.lock:
            if value is not None:
                self.db.execute("INSERT OR REPLACE INTO memo VALUES(?,?)", (key, json.dumps(value)))
                return value
            row = self.db.execute("SELECT body FROM memo WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    def event(self, action, subject="", forecast=None, observed=None, seconds=0.0):
        with self.lock:
            self.db.execute("INSERT INTO event(stamp,action,subject,forecast,observed,seconds) VALUES(?,?,?,?,?,?)",
                            (now(), action, subject, self._out("forecast", forecast), self._out("observed", observed), seconds))
            # The log is a working memory of the controller, kept to a useful length.
            self.db.execute("DELETE FROM event WHERE seq <= (SELECT max(seq) FROM event) - 20000")

    # -------------------------------------------------- shared vocabulary

    def library(self):
        """Reusable operations the system built itself: name -> (argument names, body)."""
        out, forms = {}, {}
        for row in self.find("operation", "status='active'", order="created"):
            names, body = row["body"]
            out[row["name"]] = (tuple(names), unpack(body))
            args, result = row["form"]
            forms[row["name"]] = (unpack(args), unpack(result))
        return out, forms

    def policy(self, version=None):
        rows = (self.find("policy", "version=?", (version,), order=None) if version is not None
                else self.find("policy", "status='active'", order="version DESC", limit=1))
        return rows[0] if rows else None

    def examples(self, kind, withheld=None):
        where, values = "kind=? AND valid=1", [kind]
        if withheld is not None:
            where, values = where + " AND withheld=?", values + [int(withheld)]
        return self.find("evidence", where, values)

    def close(self):
        with self.lock:
            self.db.close()
