"""The one state every request enters and every mechanism reads and writes.

It lives beside the project's evidence journal and survives restarts. A request row holds what the
person means, what they need, what is true, what must change and how success will be judged. All
other rows (examples, capabilities, operations, judgement, questions, attempts, events) exist to
move some request from open to delivered, or to keep the system able to do so.
"""
import gzip
import hashlib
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


def fingerprint(home=Path(__file__).resolve().parents[2]):
    """One name for all the code EIC is made of, so that a measurement can say what it was made on."""
    parts = sorted(f for where in ("bridge", "translator") for f in (home / where).rglob("*.py"))
    return hashlib.sha256("".join(f"{f.relative_to(home).as_posix()} {hashlib.sha256(f.read_bytes()).hexdigest()}\n" for f in parts).encode()).hexdigest()


CODE = fingerprint()        # as it was when EIC started. What is changed on disk later does not run
NOTHING = "none"            # EIC_SEED=none starts from nothing on purpose. Any other name must be a file.
SCHEMA = """
CREATE TABLE IF NOT EXISTS request(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, text TEXT, kind TEXT, status TEXT,
  meaning TEXT, need TEXT, truth TEXT, change TEXT, success TEXT,
  answer TEXT, confidence REAL, basis TEXT, capability TEXT, outcome TEXT, note TEXT, deadline REAL, practice INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS kind(id TEXT PRIMARY KEY, seq INTEGER, created TEXT, title TEXT, reading TEXT, words TEXT, gap TEXT, spent REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS evidence(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, question TEXT, answer TEXT, source TEXT, withheld INTEGER,
  valid INTEGER DEFAULT 1);     -- valid=0: known to be the wrong answer
CREATE TABLE IF NOT EXISTS capability(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, status TEXT, program TEXT, form TEXT, reading TEXT, how TEXT,
  bits REAL, price REAL, evidence REAL, passed INTEGER, tested INTEGER, right REAL DEFAULT 0, wrong REAL DEFAULT 0, surprise REAL DEFAULT 0,
  anew INTEGER DEFAULT 0, disagreed INTEGER DEFAULT 0, rivals TEXT, record TEXT, note TEXT, seen INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS operation(name TEXT PRIMARY KEY, created TEXT, form TEXT, body TEXT, phrase TEXT, uses INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS policy(version INTEGER PRIMARY KEY, created TEXT, body TEXT, status TEXT, report TEXT);
CREATE TABLE IF NOT EXISTS lesson(seq INTEGER PRIMARY KEY, looks TEXT, used TEXT, tactic TEXT, kind TEXT);     -- kind: NULL for practice
CREATE TABLE IF NOT EXISTS trial(seq INTEGER PRIMARY KEY, facts TEXT, right INTEGER, request TEXT, method TEXT);
CREATE TABLE IF NOT EXISTS question(id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, request TEXT, gap TEXT, text TEXT, body TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS finding(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, request TEXT, way TEXT, what TEXT, step INTEGER, status TEXT, answer TEXT, body TEXT, sure REAL);
CREATE TABLE IF NOT EXISTS tool(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, kind TEXT, name TEXT, about TEXT, source TEXT, status TEXT, passed INTEGER DEFAULT 0, tested INTEGER DEFAULT 0, made INTEGER DEFAULT 0,
  right INTEGER DEFAULT 0, wrong INTEGER DEFAULT 0, uses INTEGER DEFAULT 0, words TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS insight(
  id TEXT PRIMARY KEY, seq INTEGER, created TEXT, request TEXT, work TEXT, words TEXT, text TEXT, status TEXT, right INTEGER DEFAULT 0, wrong INTEGER DEFAULT 0, body TEXT);
CREATE TABLE IF NOT EXISTS event(seq INTEGER PRIMARY KEY, stamp TEXT, action TEXT, subject TEXT, forecast TEXT, observed TEXT, seconds REAL);
CREATE TABLE IF NOT EXISTS memo(key TEXT PRIMARY KEY, body TEXT);
CREATE INDEX IF NOT EXISTS tool_kind ON tool(kind, status);
CREATE INDEX IF NOT EXISTS insight_status ON insight(status);
CREATE INDEX IF NOT EXISTS finding_request ON finding(request, seq);
CREATE INDEX IF NOT EXISTS request_kind ON request(kind, status);
CREATE INDEX IF NOT EXISTS request_status ON request(status, deadline);
CREATE INDEX IF NOT EXISTS request_text ON request(text);
CREATE INDEX IF NOT EXISTS evidence_order ON evidence(kind, valid, seq);
CREATE INDEX IF NOT EXISTS evidence_question ON evidence(kind, question);
CREATE INDEX IF NOT EXISTS evidence_mark ON evidence(kind, seq, valid, withheld);
CREATE INDEX IF NOT EXISTS capability_kind ON capability(kind, status);
CREATE INDEX IF NOT EXISTS capability_status ON capability(status);
"""
JSON = {"meaning", "need", "truth", "change", "success", "basis", "outcome", "words", "gap", "program", "form", "reading", "how", "report", "looks",
        "used", "body", "forecast", "observed", "rivals", "facts"}


def now():
    return datetime.now(timezone.utc).isoformat()


def unfinished():
    """Projects that were left with an open request, with a mistake that nobody has thought over yet, or with two programs that nobody has compared."""
    return holding("EXISTS(SELECT 1 FROM request WHERE status='open') OR EXISTS(SELECT 1 FROM insight WHERE status='to think over' OR status IN ('unproved','qualified') AND body LIKE '%\"apart\":[{%')")


def used():
    """Projects in which somebody has asked something. Each has something to study when EIC is started again: a program to make a tool of, a tool to try on what really happened, or practice to go on with."""
    return holding("EXISTS(SELECT 1 FROM request)")


def holding(what):
    """The projects on this machine whose state holds something: what is a condition in the words of the database."""
    out = []
    for path in sorted(directory("local").parent.glob("*/state.sqlite3")):
        try:
            db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=5)
        except sqlite3.Error:
            continue
        try:
            name = db.execute("SELECT body FROM memo WHERE key='project'").fetchone()
            if name and db.execute(f"SELECT {what}").fetchone()[0]:
                out.append(json.loads(name[0]))
        except sqlite3.Error:                       # the state of another program or an old version, which is brought up to date once somebody opens it
            pass
        finally:
            db.close()
    return out


class State:
    def __init__(self, project):
        root = directory(project)
        root.mkdir(parents=True, exist_ok=True)
        self.project, self.root, self.lock = project, root, RLock()
        self.db = sqlite3.connect(root / "state.sqlite3", check_same_thread=False, isolation_level=None, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.depth, self.judgement = 0, None
        self._begin()
        if self.memo("project") != project:
            self.memo("project", project)           # the folder does not say it

    def _begin(self):
        """Create the tables. One begun by an earlier version is given the columns it lacks."""
        fresh = sqlite3.connect(":memory:")
        fresh.executescript(SCHEMA)
        for table, in fresh.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
            held = {r["name"] for r in self.db.execute(f"PRAGMA table_info({table})")}
            for _, name, kind, _, default, _ in fresh.execute(f"PRAGMA table_info({table})").fetchall() if held else ():
                if name not in held:
                    self.db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}" + (f" DEFAULT {default}" if default is not None else ""))
        fresh.close()
        self.db.executescript(SCHEMA)

    def endow(self, path=None):
        """Start a new project from what EIC has learned about learning itself.

        Judgement about where effort pays, trust in evidence, time estimates, named parts and proved
        methods come along, these without their words and amounts. No request, example or answer does.
        All of it stays open to revision.

        Only a project that holds nothing yet is started this way. Admission orders are written at admission: what a patient's own chart has come to hold after three weeks on the ward is not
        written over with the order set because the admission form was found empty. A project that was begun from nothing and has answered requests since has its own time estimates, its own
        trust in each kind of evidence and its own field. Started once more where a seed was at hand, such a project had all three replaced by the seed's.
        """
        named = path or os.environ.get("EIC_SEED")
        if self.memo("endowed") is not None or self.count("policy") or self.count("request") or self.count("event") or named == NOTHING:
            return False
        path = Path(named or SEED)
        if not path.is_file():
            if named:
                raise FileNotFoundError(f"EIC_SEED names {named}, which is no file. Use EIC_SEED={NOTHING} to start from nothing.")
            return False
        body = gzip.decompress(path.read_bytes())
        held = json.loads(body)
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
            self.memo("endowed", {"at": now(), "seed": hashlib.sha256(body).hexdigest(), **(held.get("about") or {})})
        return True

    # -------------------------------------------------- plain storage

    @contextmanager
    def together(self):
        """Changes that take effect as one, or not at all."""
        with self.lock:
            if self.depth == 0:
                self.db.execute("BEGIN IMMEDIATE")      # should this fail, nothing has begun, and the next caller tries again
            self.depth += 1
            try:
                yield self
                if self.depth == 1:
                    self.db.execute("COMMIT")
            except BaseException:
                if self.depth == 1 and self.db.in_transaction:
                    self.db.execute("ROLLBACK")
                raise
            finally:
                self.depth -= 1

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
            if table in ("request", "kind", "evidence", "capability", "question", "finding", "tool", "insight"):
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

    def amend(self, table, key, name, drop=(), **changes):
        """Change some entries of one record and leave the others as they now stand, whoever wrote them last."""
        with self.together():
            held = (self.get(table, key) or {}).get(name) or {}
            self.set(table, key, **{name: {**{k: v for k, v in held.items() if k not in drop}, **changes}})

    def get(self, table, key):
        column = {"operation": "name", "policy": "version", "memo": "key"}.get(table, "id")
        with self.lock:
            row = self.db.execute(f"SELECT * FROM {table} WHERE {column}=?", (key,)).fetchone()
        return self._in(row) if row else None

    ASKED = "(need IS NULL OR need NOT LIKE '%\"inner\":%')"          # requests that a person made, and not those that EIC has set itself on the way to an answer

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

    def lessons(self, practice, work=4000):
        """What solving has taught, as stored: the latest from practice, and from requests. Older practice is forgotten."""
        with self.lock:
            self.db.execute("DELETE FROM lesson WHERE kind IS NULL AND seq <= (SELECT seq FROM lesson WHERE kind IS NULL ORDER BY seq DESC LIMIT 1 OFFSET ?)", (practice,))
            return [tuple(r) for side in ("kind IS NULL", f"kind IS NOT NULL ORDER BY seq DESC LIMIT {int(work)}")
                    for r in self.db.execute(f"SELECT looks, used, tactic, kind FROM lesson WHERE {side}")]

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
        """The judgement in use, or an earlier one. It is large and asked for in every pass, so the one in use is kept at hand."""
        if version is not None:
            return self.get("policy", version)
        with self.lock:
            latest = self.db.execute("SELECT max(version) FROM policy WHERE status='active'").fetchone()[0]
            if latest is None or not self.judgement or self.judgement["version"] != latest:
                self.judgement = latest and self.get("policy", latest)
            return self.judgement

    def examples(self, kind, withheld=None):
        where, values = "kind=? AND valid=1", [kind]
        if withheld is not None:
            where, values = where + " AND withheld=?", values + [int(withheld)]
        return self.find("evidence", where, values)

    def kinds(self, table, where):
        """Kinds of request with such an entry, those that waited longest first."""
        with self.lock:
            return [r[0] for r in self.db.execute(f"SELECT kind FROM {table} WHERE {where} GROUP BY kind ORDER BY min(seq)")]

    def names(self, table, where, most):
        """The latest such entries, by name only."""
        with self.lock:
            return [r[0] for r in self.db.execute(f"SELECT id FROM {table} WHERE {where} ORDER BY seq DESC LIMIT ?", (most,))]

    def latest(self, kind):
        """When the last of those who wait for an answer of this kind stops waiting. 0 if nobody does."""
        with self.lock:
            return self.db.execute("SELECT max(deadline) FROM request WHERE kind=? AND status='open'", (kind,)).fetchone()[0] or 0.0

    def waiting(self, most):
        """Kinds of request that someone still waits for, those with the latest reply first."""
        with self.lock:
            return [r[0] for r in self.db.execute("SELECT kind FROM request WHERE status IN ('open','waiting') AND kind IS NOT NULL GROUP BY kind ORDER BY max(deadline) DESC, max(seq) DESC LIMIT ?", (most,))]

    def denied(self, kind, since=0):
        """Answers known to be wrong, for requests whose right answer nobody has given."""
        return self.find("evidence", "kind=? AND valid=0 AND seq>? AND NOT EXISTS(SELECT 1 FROM evidence e WHERE e.kind=evidence.kind AND e.question=evidence.question AND e.valid=1)",
                         (kind, since))

    def close(self):
        with self.lock:
            self.db.close()
