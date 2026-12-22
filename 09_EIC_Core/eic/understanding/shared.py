"""The one picture of a request that every stage reads, adds to and revises. It lives in EIC's record, not beside it.

Each entry is a claim `part:<id>` that keeps its value, who put it there, on what evidence, how sure they are, what it
applies to and until when. Nothing is overwritten: a later word from the same source replaces its earlier one, the old
one stays in the history, and what rested on it falls.

Who may say what:
- The user may say anything, and the user's direct word stands above everything else.
- A reader may say what it takes the user's own words to mean. That holds until the user says otherwise.
- Any other mechanism may add what it finds. For the objective (`OBJECTIVE`) that is only an offer, which changes nothing
  until the user confirms it. For permissions (`AUTHORITY`) nobody but the user can say anything at all.

The independent evaluator and the free ways of the search must not read this picture (see search.py and evaluate.py).
One wrong reading would otherwise mislead both the work and the check of the work.
"""
from dataclasses import dataclass
from datetime import date
import json

from ..foundation.rules import CONFLICT, TRUE, UNKNOWN
from .questions import BY_ID
from .store import OWNER, UNSURE, Refused, fitted, said

OBJECTIVE = frozenset("want outcome goals why threat purposes keep done".split())
AUTHORITY = frozenset("act steps minutes forbid accept private memory".split())
DIRECT, STATED, FOUND, IMPLIED = "direct", "stated", "found", "implied"      # strongest first within one request
KIND = {DIRECT: "measured", STATED: "inferred", FOUND: "inferred", IMPLIED: "proposed"}
PROJECT, PERMANENT = "project settings", "permanent settings"
ORDER = {DIRECT: 5, STATED: 4, PROJECT: 3, PERMANENT: 2, FOUND: 1, IMPLIED: 0}
CLEAR = .6                        # from this chance on, what this request's own words point to counts before a setting made for all requests
USUAL = "what is usual"           # who puts in a guess that rests on no word of the request


@dataclass(frozen=True)
class Entry:
    id: str
    value: object
    how: str                      # direct, stated, found, implied, or the settings it comes from
    by: str                       # who put it there
    basis: str                    # the words, facts or cases it rests on
    confidence: float             # 0 to 1
    applies: str                  # "this request", "this project" or "all work"
    until: str | None = None      # a date after which it no longer counts
    rule: str = ""                # what made it, for the track record

    @property
    def rank(self):
        """This request's own words come before anything carried over from elsewhere: settings, when the words are clear enough,
        and earlier requests always."""
        level = ORDER[self.how]
        if self.how == IMPLIED:
            level = -1 if self.by == USUAL else 0 if not self.by.startswith("reader:") else 3.5 if self.confidence >= CLEAR else 1.5
        return level, self.confidence


class Picture:
    """What is known about one request, its user, the reality it meets and how the result will be used."""

    def __init__(self, case, setup, today=None):
        """case: a case of EIC's record. setup: the project's settings, which rest on the permanent ones."""
        self.case, self.setup, self.today = case, setup, today or date.today()

    # ---- adding and revising

    def say(self, id, value, by, how=FOUND, basis="", confidence=0.5, until=None, rule="", upon=()):
        """Add or revise one entry. Returns "held" when it now counts and "offered" when the user has to confirm it."""
        if id in AUTHORITY and (by, how) != (OWNER, DIRECT):
            raise Refused("Only the user can set a permission.")
        if (how == DIRECT) != (by == OWNER):
            raise Refused("A direct word is the user's, and only the user's.")
        value = fitted(BY_ID[id], value, self.setup.system()) if id in BY_ID else value
        if not 0 <= confidence <= 1:
            raise Refused("Confidence is between 0 and 1.")
        offer = id in OBJECTIVE and how not in (DIRECT, STATED) and not by.startswith("reader:")
        body = dict(value=value, how=how, basis=basis, confidence=1.0 if how == DIRECT else round(confidence, 3), until=until, rule=rule)
        self.case.learn(("offer:" if offer else "part:") + id, body, "proposed" if offer else KIND[how], by, upon)
        return "offered" if offer else "held"

    def take_back(self, id, why="taken back by the user"):
        """Withdraw the user's own word. What others found then counts again."""
        for c in self.case.claims("part:" + id):
            if c.source == OWNER:
                self.case._fall(c.id, why)

    def offers(self):
        """What mechanisms suggest about the objective and the user has not answered."""
        turned = self.case.value("offers turned down") or []
        return [dict(id=c.name[6:], by=c.source, **c.value) for c in self.case.claims() if c.name.startswith("offer:")
                and [c.name[6:], c.source, c.value["value"]] not in turned]

    def settle(self, id, by, yes):
        for o in self.offers():
            if (o["id"], o["by"]) == (id, by):
                if yes:
                    self.say(id, o["value"], OWNER, DIRECT, f"confirmed what {by} offered")
                self.case.learn("offers turned down", [*(self.case.value("offers turned down") or []), [id, by, o["value"]]], "measured", OWNER)
                return
        raise Refused("There is no such offer.")

    # ---- reading

    def entries(self, id=None):
        """Every standing entry, strongest first."""
        out = []
        for c in self.case.claims():
            if c.name.startswith("part:") and id in (None, c.name[5:]):
                v = c.value
                if not v["until"] or v["until"] >= self.today.isoformat():
                    out.append(Entry(c.name[5:], v["value"], v["how"], c.source, v["basis"], v["confidence"], "this request", v["until"], v["rule"]))
        base = self.setup.base.own() if self.setup.base else {}
        for level, answers, applies in ((PROJECT, self.setup.own(), "this project"), (PERMANENT, base, "all work")):
            level = level if self.setup.base else PERMANENT
            out += [Entry(k, v, level, OWNER, "your " + level, 1.0, applies if self.setup.base else "all work")
                    for k, v in answers.items() if id in (None, k)]
        return sorted(out, key=lambda e: e.rank, reverse=True)

    def best(self, id):
        found = self.entries(id)
        return found[0] if found else None

    def held(self):
        """The entry that counts for each id."""
        out = {}
        for e in self.entries():
            out.setdefault(e.id, e)
        return out

    def value(self, id, other=None):
        e = self.best(id)
        return other if e is None or e.value == UNSURE else e.value

    def answers(self):
        """The values that count, in the form the settings use."""
        return {k: e.value for k, e in self.held().items() if k in BY_ID}

    def sure(self):
        """The values that were said or found, without what is only assumed. Work rests on these."""
        return {k: e.value for k, e in self.held().items() if k in BY_ID and e.how != IMPLIED}

    def rules(self):
        """Every rule the result must respect: the request's own, and what the user forbade for all requests."""
        out = []
        for id in ("forbid", "rules"):
            e = self.best(id)
            for r in e.value if e and isinstance(e.value, list) else ():
                out.append(dict(text=("Never: " if id == "forbid" else "") + r["text"], strength="never" if id == "forbid" else r.get("strength", "never"),
                                applies=e.applies, by=e.by))
        return out

    def status(self, id):
        """The state of an entry in UBSRL's terms, so that its rules can be applied to it: true, unknown or conflict."""
        found = self.entries(id)
        if not found or found[0].value == UNSURE or found[0].how == IMPLIED:
            return UNKNOWN
        same = [e for e in found if e.how == found[0].how]
        return CONFLICT if len({json.dumps(e.value, sort_keys=True) for e in same}) > 1 else TRUE

    def since(self, revision):
        """The ids that changed after this revision of the case, so that a stage can look again at what it built on them."""
        rows = self.case.record.db.execute('SELECT body FROM log WHERE "case"=? AND rev>?', (self.case.id, revision)).fetchall()
        names = set()
        for r in rows:
            b = json.loads(r["body"])
            names |= set(b.get("names", ())) | ({b["name"]} if "name" in b else set())
        return sorted(n[5:] for n in names if n.startswith("part:"))

    def history(self, id):
        """Everything that was ever said about it, oldest first, with why each word no longer stands."""
        rows = self.case.record.db.execute('SELECT value, source, at, stands, why FROM claims WHERE "case"=? AND name=? ORDER BY id', (self.case.id, "part:" + id))
        return [dict(json.loads(r["value"]), by=r["source"], at=r["at"], stands=bool(r["stands"]), why=r["why"]) for r in rows]

    def words(self, e):
        return said(BY_ID[e.id], e.value) if e.id in BY_ID else e.value if isinstance(e.value, str) else json.dumps(e.value)


