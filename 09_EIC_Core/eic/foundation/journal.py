"""How a worker changes a case: it reads a private copy as the case stood, writes in that, and one writer decides what is taken over.

    j = Journal(case, "check it a second way", may=("verified", "checks"))
    ... the worker reads and writes j.case ...
    j.commit(id)            all of it at once, or Stale or Barred and nothing

Nothing a worker writes shows in the case before it is committed. It is refused when something the worker read has changed
since, because its result would then rest on what no longer holds; when it wrote under a name that was not its to write; and when
the case was stopped. The same ending told twice is taken over once.
"""
import json

from .record import Barred, Case, Record, Stale

TABLE = 'CREATE TABLE IF NOT EXISTS commits(id TEXT PRIMARY KEY, "case" TEXT, who TEXT, base INTEGER, rev INTEGER);'


class Watched(Case):
    """A copy that knows what was read from it."""

    def __init__(self, record, id):
        super().__init__(record, id)
        self.read = set()

    def claims(self, name=None):
        self.read.add(name)
        return super().claims(name)


def copied(case, into, keep=lambda claim: True):
    """The standing claims of a case, with their ids and what each rests on, in another record. Returns {(name, source): id}."""
    theirs, mine, began = case.record.db, into.record.db, {}
    with case.record.together(), into.record.together():
        for c in case.claims():
            if keep(c):
                mine.execute('INSERT INTO claims(id,"case",name,value,kind,source,at) VALUES(?,?,?,?,?,?,?)',
                             (c.id, into.id, c.name, json.dumps(c.value, sort_keys=True), c.kind, c.source, c.at))
                began[c.name, c.source] = c.id
        held = set(began.values())
        rows = theirs.execute('SELECT claim, upon FROM rests JOIN claims ON claims.id=claim WHERE "case"=? AND stands=1', (case.id,)).fetchall()
        mine.executemany("INSERT INTO rests VALUES(?,?)", [(a, b) for a, b in rows if {a, b} <= held])
    return began


def written(mine, last):
    """(the claims made in a copy after claim `last`, oldest first, each with the names it rests on; the ids that no longer stand in it)."""
    names, rests = {c.id: c.name for c in mine.claims()}, {}
    for claim, upon in mine.record.db.execute("SELECT claim, upon FROM rests"):
        rests.setdefault(claim, []).append(upon)
    return [(c, [names[u] for u in rests.get(c.id, ()) if u in names]) for c in mine.claims() if c.id > last]


class Journal:
    def __init__(self, case, who, may=None):
        """may: the names this worker may write, or their beginnings with a * after them; None for no such limit."""
        self.real, self.who, self.may, self.base = case, who, may, case.rev
        record = Record(":memory:")
        row = case._row()
        record.db.execute("INSERT INTO cases VALUES(?,?,?,?,?)", (case.id, row["rev"], row["state"], row["words"], row["owner"]))
        self.case = Watched(record, case.id)
        self.began = copied(case, self.case)
        self.last, self.marks = max(self.began.values(), default=0), self.case.rev
        self.case.read.clear()

    def commit(self, id, **told):
        """Take over what the worker wrote. True when it changed something. told: goes into the case's history with it."""
        real, read = self.real, set(self.case.read)
        new = written(self.case, self.last)
        with real.record.together():
            real.record.db.execute(TABLE)
            if real.record.db.execute("SELECT 1 FROM commits WHERE id=?", (id,)).fetchone():
                return False
            if real.state != "open":
                raise Stale(f"the case was {real.state} while {self.who} worked on it")
            now = {(c.name, c.source): c.id for c in real.claims()}
            for at in {*now, *self.began}:
                if (None in read or at[0] in read) and now.get(at) != self.began.get(at):
                    raise Stale(f"{at[0]} changed while {self.who} worked with it")
            wrote, before = {c.name for c, _ in new}, real.rev
            beyond = sorted(w for w in wrote if not self.allowed(w))
            if beyond:
                raise Barred(f"{self.who} may not write {', '.join(beyond)}")
            for c, upon in new:
                real.learn(c.name, c.value, c.kind, c.source, upon)
            still = {(c.name, c.source) for c in self.case.claims()}
            for name, source in self.began:
                if (name, source) not in still and any(c.id == self.began[name, source] for c in real.claims(name)):
                    if not self.allowed(name) and not self._fell(self.began[name, source]):
                        raise Barred(f"{self.who} may not take back {name}")
                    real.withdraw(name, f"taken back by {self.who}")
            for r in self.case.record.db.execute('SELECT body FROM log WHERE what=? AND rev>? ORDER BY seq', ("stage", self.marks)).fetchall():
                real._note("stage", **json.loads(r["body"]))
            changed = real.rev != before
            if changed:
                real._note("stage", who=self.who, base=self.base, wrote=sorted(wrote), **told)
            real.record.db.execute("INSERT INTO commits VALUES(?,?,?,?,?)", (id, real.id, self.who, self.base, real.rev))
        return changed

    def allowed(self, name):
        return self.may is None or any(name == m or m.endswith("*") and name.startswith(m[:-1]) for m in self.may)

    def _fell(self, id):
        """Whether a claim only fell because something it rests on did."""
        why = self.case.record.db.execute("SELECT why FROM claims WHERE id=?", (id,)).fetchone()["why"]
        return why.startswith("rested on")


def trace(case):
    """The stages a case went through, in order: what was done, from which state, for which gap, and what came of it."""
    return [{k: v for k, v in h.items() if k != "what"} for h in case.history() if h["what"] == "stage"]
