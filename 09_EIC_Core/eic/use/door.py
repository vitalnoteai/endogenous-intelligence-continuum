"""Who is speaking, and what that person may do here.

Everything that comes in through the front of EIC is a `Word`: one act by one person, sealed with that person's key. The
seal covers the act, the case and all that was said with it, so none of it can be changed on the way, and a word that
was used once cannot be used again. Only the owner's own words give orders. What the owner attaches, and what anybody
else reports, is kept as content: it can be looked at, and nothing in it is ever followed.

A person without access, a wrong seal, somebody else's case and a case that does not exist all get the same answer. The
owner can see that somebody was turned away, when and at which act. What they said is not kept.
"""
from dataclasses import asdict, dataclass, replace
import hashlib
import hmac
import json
import uuid

from ..intake.desk import NotAllowed

TABLES = """
CREATE TABLE IF NOT EXISTS shares("case" TEXT, person TEXT, may TEXT, until REAL, PRIMARY KEY("case", person));
CREATE TABLE IF NOT EXISTS spoken(id TEXT PRIMARY KEY, at REAL);
CREATE TABLE IF NOT EXISTS turned_away(at REAL, person TEXT, act TEXT, known INTEGER);
"""
NO = "there is nothing here for this person"          # the same words whatever the reason is
SEE, REPORT = "see", "report"                         # to see, and to say how any result did; whoever received one may always say so
OPEN = {"see": (SEE, REPORT), "report": (SEE, REPORT), "reached": (SEE, REPORT)}      # act -> what somebody other than the owner needs for it
FRESH = 600                                           # seconds a sealed word may take to arrive
MOST = 1000                                           # refusals kept, so that nobody can fill the disk with them


@dataclass(frozen=True)
class Word:
    person: str
    act: str
    case: str = ""
    said: str = "{}"              # what goes with the act, as JSON
    at: float = 0.0
    id: str = ""
    seal: str = ""

    def body(self):
        return json.dumps({k: v for k, v in asdict(self).items() if k != "seal"}, sort_keys=True).encode()


def sealed(key, person, act, at, case="", /, **said):
    """A word as the person's own channel makes it. Only something that holds the key can."""
    w = Word(person, act, case, json.dumps(said, sort_keys=True), at, uuid.uuid4().hex)
    return replace(w, seal=hmac.new(key, w.body(), hashlib.sha256).hexdigest())


class Door:
    def __init__(self, record, owner, keys, clock):
        """keys: person -> secret key, held by whatever signs people in. owner: the one of them this EIC works for."""
        if owner not in keys or "EIC" in keys:
            raise ValueError("the owner needs a key, and EIC is not a person")
        self.record, self.owner, self.keys, self.clock = record, owner, dict(keys), clock
        record.db.executescript(TABLES)

    # ---- access

    def share(self, case, person, may, seconds):
        if person not in self.keys or person == self.owner or may not in (SEE, REPORT):
            raise ValueError("share with a person who can sign in, either to see or to report")
        self.record.db.execute("INSERT OR REPLACE INTO shares VALUES(?,?,?,?)", (case, person, may, self.clock() + seconds))

    def unshare(self, case, person):
        self.record.db.execute('DELETE FROM shares WHERE "case"=? AND person=?', (case, person))

    def may(self, person, case, act=SEE):
        if person == self.owner:
            return True
        r = self.record.db.execute('SELECT may FROM shares WHERE "case"=? AND person=? AND until>?', (case, person, self.clock())).fetchone()
        return bool(r) and person in self.keys and r["may"] in OPEN.get(act, ())

    def people(self, case):
        """Everyone who may see this case now."""
        return [p for p in self.keys if self.may(p, case)]

    # ---- coming in

    def enter(self, word, cases):
        """Let a word in once, or raise NotAllowed. `cases`: the ids of the cases there are."""
        w, now = word, self.clock()
        key = self.keys.get(w.person) if isinstance(w.person, str) else None
        sealed_ = hmac.compare_digest(hmac.new(key or b"nobody", w.body(), hashlib.sha256).hexdigest(), str(w.seal)) and key is not None
        there = w.case in cases if w.case else w.person == self.owner       # without a case, only the owner has anything to say
        if not (sealed_ and w.act in ACTS and abs(now - w.at) <= FRESH and there and self.may(w.person, w.case, w.act) and self._first(w.id, now)):
            self._note(w, now, key is not None)
            raise NotAllowed(NO)

    def _first(self, id, now):
        with self.record.together():
            self.record.db.execute("DELETE FROM spoken WHERE at<?", (now - 3 * FRESH,))       # too old to be let in again anyway
            return self.record.db.execute("INSERT OR IGNORE INTO spoken VALUES(?,?)", (id, now)).rowcount == 1

    def _note(self, w, now, known):
        with self.record.together():
            self.record.db.execute("INSERT INTO turned_away VALUES(?,?,?,?)", (now, w.person if known else "", w.act if w.act in ACTS else "", known))
            self.record.db.execute("DELETE FROM turned_away WHERE rowid <= (SELECT MAX(rowid) FROM turned_away) - ?", (MOST,))

    def turned_away(self):
        """What the owner may know of refusals: when, at which act, and who if it was somebody with a key."""
        return [dict(at=r["at"], person=r["person"], act=r["act"]) for r in self.record.db.execute("SELECT * FROM turned_away ORDER BY rowid")]


ACTS = ("ask", "say", "correct", "attach", "work", "operate", "accept", "send", "share", "unshare", "state", "see", "report", "reached", "forget", "open", "pause")
