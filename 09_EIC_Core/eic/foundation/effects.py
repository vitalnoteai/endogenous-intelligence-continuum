"""Changing something outside the case: once, with permission, and never again until it is known what happened.

The intention is saved before anything is sent. If the reply is lost, or EIC itself stops in between, the effect is
"unclear" and stays blocked until the outside has been read back. A receipt says the change was made. Whether it did
any good is a separate measurement, due later, and stopping the work does not cancel that duty.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time

from .rules import holds, open_parts
from .work import Ability

TABLES = """
CREATE TABLE IF NOT EXISTS grants(id TEXT PRIMARY KEY, owner TEXT, action TEXT, target TEXT, until REAL, uses INTEGER, live INTEGER);
CREATE TABLE IF NOT EXISTS effects(key TEXT PRIMARY KEY, "case" TEXT, action TEXT, target TEXT, body TEXT, forecast TEXT,
  fallback TEXT, due REAL, allowed TEXT, phase TEXT, receipt TEXT, outcome TEXT, tries INTEGER DEFAULT 0);
"""
DONE, UNCLEAR, REFUSED, WAITING, READY, FAILED = "done", "unclear", "refused", "waiting", "ready", "failed"


@dataclass(frozen=True)
class Wish:
    """An effect EIC wants: what, where, what it should bring about, what to do if it goes wrong, when to look."""
    action: str
    target: str
    body: object
    forecast: object
    fallback: str
    due: float                    # seconds from now until the outcome should be visible
    reversible: bool = True


class Outside:
    """Every outside change of one record passes through here."""

    def __init__(self, record, ports, clock=time.time):
        """ports: action -> an object with `send(key, target, body)` and `look(key, target)`.

        `look` returns what it finds for this key, or None. `port.sure` says whether None proves nothing was done.
        """
        self.record, self.ports, self.clock = record, ports, clock
        record.db.executescript(TABLES)

    # ---- permission

    def grant(self, id, owner, action, target, seconds, uses=1):
        with self.record.together():
            self.record.db.execute("INSERT OR REPLACE INTO grants VALUES(?,?,?,?,?,?,1)",
                                   (id, owner, action, target, self.clock() + seconds, uses))

    def revoke(self, id):
        with self.record.together():
            self.record.db.execute("UPDATE grants SET live=0 WHERE id=?", (id,))

    def _grant(self, wish):
        return self.record.db.execute("""SELECT id FROM grants WHERE action=? AND target=? AND live=1 AND uses>0 AND until>?
                                         ORDER BY until""", (wish.action, wish.target, self.clock())).fetchone()

    def permits(self, action, target):
        return self.record.db.execute("SELECT 1 FROM grants WHERE action=? AND target=? AND live=1 AND uses>0 AND until>?",
                                      (action, target, self.clock())).fetchone() is not None

    def count(self, case, action):
        """How many of these the case has finished with, so that the same change can be wanted a second time."""
        return self.record.db.execute("""SELECT COUNT(*) FROM effects WHERE "case"=? AND action=? AND phase IN (?,?)""",
                                      (case.id, action, DONE, REFUSED)).fetchone()[0]

    def grounds(self, case, wish):
        """The facts the permission rule needs, read now and not remembered."""
        held = self.record.db.execute("SELECT 1 FROM effects WHERE target=? AND phase=? AND key<>?",
                                      (wish.target, UNCLEAR, self.key(case, wish))).fetchone()
        return dict(authority=self._grant(wish) is not None, preconditions=bool(wish.fallback) and wish.forecast is not None,
                    resources=wish.action in self.ports, safety=case.state == "open",
                    hard_contraindication=held is not None)          # something unresolved is already under way there

    # ---- the effect

    @staticmethod
    def key(case, wish):
        text = json.dumps([case.id, wish.action, wish.target, wish.body], sort_keys=True)
        return hashlib.sha256(text.encode()).hexdigest()[:20]

    def row(self, key):
        r = self.record.db.execute("SELECT * FROM effects WHERE key=?", (key,)).fetchone()
        return dict(r) if r else None

    def make(self, case, wish):
        """Bring the effect about, or find out what became of an earlier attempt. Returns the phase it is in."""
        key = self.key(case, wish)
        row = self.row(key)
        if row and row["phase"] in (DONE, REFUSED):
            return row["phase"]
        if row and row["phase"] == UNCLEAR and self.settle(case, key) != READY:
            return self.row(key)["phase"]
        with self.record.together():                 # the intention and the use of the grant are saved together, first
            grounds, grant = self.grounds(case, wish), self._grant(wish)
            if not holds("P007", grounds):
                case.learn(f"waiting:{key}", dict(wants=wish.action, target=wish.target, needs=open_parts("P007", grounds)),
                           "inferred", "permission rule")
                return WAITING
            self.record.db.execute("UPDATE grants SET uses=uses-1 WHERE id=?", (grant["id"],))
            self.record.db.execute("""INSERT INTO effects(key,"case",action,target,body,forecast,fallback,due,allowed,phase,tries)
                VALUES(?,?,?,?,?,?,?,?,?,?,1) ON CONFLICT(key) DO UPDATE SET phase=excluded.phase, allowed=excluded.allowed,
                tries=tries+1""", (key, case.id, wish.action, wish.target, json.dumps(wish.body), json.dumps(wish.forecast),
                                   wish.fallback, self.clock() + wish.due, grant["id"], UNCLEAR))
            case.withdraw(f"waiting:{key}", "allowed")
        try:
            receipt = self.ports[wish.action].send(key, wish.target, wish.body)
        except PermissionError as e:                 # the outside said no, plainly: nothing was done
            self._now(key, REFUSED, dict(refused=str(e)))
            case.learn(f"effect:{key}", False, "measured", "outside")
            return REFUSED
        except Exception as e:                       # no answer is not the same as no effect
            case.learn(f"unclear:{key}", f"{type(e).__name__}: {e}", "measured", "outside")
            receipt = None
        self.settle(case, key, receipt)
        return self.row(key)["phase"]

    def settle(self, case, key, receipt=None):
        """Read the outside back. Only what is found there, matching what was asked, counts as done."""
        row = self.row(key)
        port = self.ports[row["action"]]
        try:
            found = port.look(key, row["target"])
        except Exception as e:
            case.learn(f"unclear:{key}", f"could not read it back: {e}", "measured", "outside")
            return UNCLEAR
        if found is not None and found == json.loads(row["body"]):
            self._now(key, DONE, receipt or dict(read_back=True))
            case.learn(f"effect:{key}", True, "measured", "read back")
            case.withdraw(f"unclear:{key}", "read back")
            return DONE
        if found is not None:                        # something else is there: a person has to look
            case.learn(f"unclear:{key}", "what is there is not what was asked for", "measured", "read back")
            return UNCLEAR
        if port.sure:
            self._now(key, READY, None)              # proven not done, so it may be tried again
            return READY
        return UNCLEAR

    def _now(self, key, phase, receipt):
        with self.record.together():
            self.record.db.execute("UPDATE effects SET phase=?, receipt=? WHERE key=?", (phase, json.dumps(receipt), key))

    # ---- afterwards

    def duties(self, case=None):
        """Outcomes that still have to be looked at, and effects nobody can account for. Stopping a case leaves them here."""
        rows = self.record.db.execute("""SELECT * FROM effects WHERE (? IS NULL OR "case"=?) AND
            (phase='unclear' OR phase='done' AND outcome IS NULL) ORDER BY due""", (case and case.id, case and case.id))
        return [dict(key=r["key"], phase=r["phase"], target=r["target"], due=r["due"], late=r["due"] < self.clock(),
                     fallback=r["fallback"]) for r in rows]

    def outcome(self, case, key, value, source):
        """A measurement of what the effect brought about, set against the forecast made before it."""
        row = self.row(key)
        if row is None or row["phase"] not in (DONE, UNCLEAR):
            raise ValueError("no such effect was made")
        expected = json.loads(row["forecast"])
        with self.record.together():
            self.record.db.execute("UPDATE effects SET outcome=? WHERE key=?", (json.dumps(value), key))
            case.learn(f"outcome:{key}", value, "measured", source)
            early, good, unseen = self.clock() < row["due"], *agrees(expected, value)
            case.learn(f"review:{key}", dict(expected=expected, found=value, as_expected=good, not_seen=unseen, early=early,
                                             reopen=holds("P017", dict(nonresponse=None if good is None else not good and not early,
                                                                       outside_window=False, adverse_response=False,
                                                                       paradoxical_response=False, implementation_failure=False,
                                                                       material_evidence=False))),
                       "inferred", "EIC", [f"outcome:{key}"])
        return good


def reviewed(case):
    """[(action, target, body, whether it came out as forecast or None)] for every effect of a case, in the order they were made."""
    db = case.record.db
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='effects'").fetchone():
        return []
    return [(r["action"], r["target"], json.loads(r["body"]), (case.value(f"review:{r['key']}") or {}).get("as_expected"))
            for r in db.execute('SELECT key, action, target, body FROM effects WHERE "case"=? AND phase<>? ORDER BY rowid', (case.id, REFUSED))]


def agrees(expected, found):
    """(whether it came out as forecast, what was not seen). Nothing seen is neither a yes nor a no.

    A forecast is one value, or for each reading the values it may have.
    """
    if not (isinstance(expected, dict) and set(expected) == {"may_be"}):
        return found == expected, []
    unseen = [k for k in expected["may_be"] if k not in found]
    if any(found[k] not in may for k, may in expected["may_be"].items() if k in found):
        return False, unseen
    return (None if unseen else True), unseen


def outward(outside, name, gives, needs, wish, stage="12", cost=1.0):
    """An ability that ends in an outside effect. `wish(case)` says what is wanted; permission is asked at that moment."""
    def run(case, control):
        w = wish(case)
        if outside.make(case, w) == DONE:
            case.learn(gives, dict(effect=outside.key(case, w)), "measured", "read back", list(needs))
    return Ability(name, stage, (gives,), needs, run, cost, direct=True)


class Folder:
    """A real outside: files in one folder. A file is written whole or not at all, and read back from disk."""
    sure = True

    def __init__(self, root):
        self.root = Path(root).resolve()

    def _path(self, target):
        path = (self.root / target).resolve()
        if self.root not in path.parents:
            raise PermissionError("outside the folder")
        return path

    def send(self, key, target, body):
        path = self._path(target)
        if path.exists():
            raise PermissionError("a file with that name is already there")
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(f".{path.name}.{key}")
        part.write_text(body, encoding="utf-8")
        part.replace(path)
        return dict(path=str(path), key=key)

    def look(self, key, target):
        path = self._path(target)
        return path.read_text(encoding="utf-8") if path.exists() else None
