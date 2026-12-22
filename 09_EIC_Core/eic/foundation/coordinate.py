"""One case, one choice at a time, and one place from which anything is sent.

`consider` asks every way of thinking for courses at the same revision of the case, chooses, and records who disagreed.
`send` makes the first step of the chosen course and no other: after it the case has changed, and the rest is chosen
again. Sending goes through `effects.Outside` and nothing else, under a grant, and the revision is looked at again in
the same transaction that saves the intention. What was sent and never answered is read back and not sent again.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
import json

from .duties import Duties
from .effects import DONE, READY, REFUSED, UNCLEAR, WAITING, Outside, Wish, agrees
from .elapsed import instant
from .proposals import Choice, barred, choose, restored
from .rules import holds, open_parts

TABLES = """
CREATE TABLE IF NOT EXISTS choices(id TEXT PRIMARY KEY, "case" TEXT, rev INTEGER, occurrence TEXT, step TEXT, expires TEXT,
  state TEXT, why TEXT, key TEXT);
CREATE TABLE IF NOT EXISTS reserved(choice TEXT, resource TEXT, begins TEXT, ends TEXT, amount REAL);
"""
CHOSEN, GOING, CANCELLED = "chosen", "going", "cancelled"
ENDED = (DONE, REFUSED, CANCELLED)


class Once(Outside):
    """The same way out, with one more thing asked at the moment the intention is saved: is this still the case the
    choice was made for? Nothing about sending is changed here."""

    def __init__(self, outside, rev):
        self.record, self.ports, self.clock, self.rev = outside.record, outside.ports, outside.clock, rev

    def grounds(self, case, wish):
        found = super().grounds(case, wish)
        return found | dict(safety=found["safety"] and case.rev == self.rev)


@dataclass(frozen=True)
class Sent:
    """What became of a choice: its state, and why when it was not made."""
    state: str
    why: str = ""
    key: str = ""


class Coordinator:
    def __init__(self, case, log, outside, rules, engines, who="coordinator"):
        """engines: ways of thinking, each with `name`, `propose(revision, at)` -> proposals, `rivals()`, and if it
        has notes of its own `kept()`, called when a choice was made from what it said."""
        self.case, self.log, self.outside, self.rules, self.engines, self.who = case, log, outside, rules, engines, who
        self.db = case.record.db
        self.db.executescript(TABLES)
        self.duties = Duties(case.record, outside.clock)

    def now(self):
        return datetime.fromtimestamp(self.outside.clock(), timezone.utc)

    # ---- choosing

    def consider(self):
        """One choice from what every way of thinking proposes for the case as it stands. (its id or None, the Choice)."""
        self.resume()
        open_ = self.db.execute('SELECT id FROM choices WHERE "case"=? AND state IN (?,?)', (self.case.id, GOING, UNCLEAR)).fetchone()
        if open_:                                       # an effect nobody can account for comes before any new plan
            return None, Choice(None, {"any": [f"it is not known whether {open_['id']} was made"]}, {}, ())
        rev, at, proposals, rivals, silent = self.case.rev, self.now(), [], [], {}
        for engine in self.engines:
            try:
                proposals += engine.propose(rev, at)
            except Exception as e:                      # one that fails has no say, and that is on record
                silent[engine.name] = f"{type(e).__name__}: {e}"
            try:
                rivals += engine.rivals()               # asked even then: what it knows to be ruled out stays ruled out
            except Exception as e:
                silent.setdefault(engine.name, f"{type(e).__name__}: {e}")
        if self.case.rev != rev:
            return None, Choice(None, {"any": ["the case changed while it was being thought about"]}, {}, ())
        choice = choose(proposals, rivals, self.rules, self.log, rev, at, self._reserved())
        id = self._keep(choice, rev, at, silent)
        for engine in self.engines if id else ():
            if hasattr(engine, "kept"):                 # only now may a way of thinking go on from what it thought
                engine.kept()
        return id, choice

    def _keep(self, choice, rev, at, silent):
        """Record the choice, what it was made on and who disagreed. Its revision is the one after all of that."""
        with self.case.record.together():
            if self.case.rev != rev:
                return None
            self._cancel_unsent("a new choice was made")
            p = choice.chosen
            id = f"{rev}:{p.id if p else 'none'}"
            places = {(n.entity, n.field) for n in (p.first.needs if p and p.steps else ())} | {e.place for _, e in self.log.events()}
            self.log.remember(id, sorted(places), at)
            self.case.learn(f"choice:{id}", dict(chosen=p and asdict(p), refused=choice.refused, losses=choice.losses, silent=silent,
                                                 question=None if p else "no course is allowed, not even doing nothing"), "inferred", "EIC")
            for n, d in enumerate(choice.disagreements):
                self.case.learn(f"disagreement:{id}:{n}", d, "inferred", "EIC")
            if p and p.steps:
                self.db.execute("INSERT OR REPLACE INTO choices VALUES(?,?,?,?,?,?,?,?,?)",
                                (id, self.case.id, self.case.rev, p.first.occurrence, json.dumps(asdict(p.first)), p.expires, CHOSEN, "", ""))
        return id

    def _cancel_unsent(self, why):
        self.db.execute('UPDATE choices SET state=?, why=? WHERE "case"=? AND state=?', (CANCELLED, why, self.case.id, CHOSEN))

    def _reserved(self):
        rows = self.db.execute("SELECT resource, begins, ends, amount FROM reserved WHERE ends>?", (self.now().isoformat(),))
        return [(r["resource"], instant(r["begins"]), instant(r["ends"]), r["amount"]) for r in rows]

    # ---- sending

    def row(self, id):
        r = self.db.execute("SELECT * FROM choices WHERE id=?", (id,)).fetchone()
        return dict(r) if r else None

    def send(self, id):
        """Make the first step of a choice, at most once, however often and however late this is asked."""
        row = self.row(id)
        if row is None:
            return Sent(CANCELLED, "no such choice")
        if row["state"] in ENDED:
            return Sent(row["state"], row["why"], row["key"])
        if row["state"] in (GOING, UNCLEAR):
            return self._settle(row)
        step, now = json.loads(row["step"]), self.now()
        wish = self._wish(step)
        key = self.outside.key(self.case, wish)
        with self.case.record.together():
            row = self.row(id)                           # someone else may have been here since
            if row["state"] != CHOSEN:
                return Sent(row["state"], row["why"], row["key"])
            why = self._gone(row, step, now, key)
            if why:
                return self._end(id, CANCELLED, why)
            if self.case.state == "paused":
                return Sent(CHOSEN, "the case is paused")
            if now < instant(step["start"][0]):
                return Sent(CHOSEN, "it is not time yet")
            grounds = self.outside.grounds(self.case, wish)
            if not holds("P007", grounds):               # unknown authority is no authority
                return Sent(WAITING, "needs " + ", ".join(open_parts("P007", grounds)))
            self.db.execute("UPDATE choices SET state=?, key=? WHERE id=?", (GOING, key, id))
            ends = now + timedelta(seconds=float(step["lasts"][1]))
            self.db.executemany("INSERT INTO reserved VALUES(?,?,?,?,?)", [(id, n, now.isoformat(), ends.isoformat(), a) for n, a in step["uses"]])
            if step["watch"]:                            # owed from before it is sent, so a crash cannot lose it
                entity, field, first, last = step["watch"]
                opens, closes = now + timedelta(seconds=float(step["lasts"][0]) + first), ends + timedelta(seconds=last)
                self.duties.owe(self.case, key, entity, field, opens, closes, closes, step["fallback"], key)
        Once(self.outside, row["rev"]).make(self.case, wish)
        return self._settled(self.row(id))

    def _gone(self, row, step, now, key):
        """Why a choice that was not sent yet must not be sent any more, or None."""
        if self.case.state in ("stopped", "done"):
            return f"the case is {self.case.state}"
        if self.case.rev != row["rev"]:
            return "the case has changed since it was chosen"
        if now >= instant(row["expires"]):
            return "it has expired"
        if now > instant(step["start"][1]):
            return "its latest start has passed"
        made = self.outside.row(key)
        if made and made["phase"] != READY:
            return "this very action was sent before"
        # Time alone can undo a choice: a reading gets too old, a deadline comes too near. So the whole course is judged again.
        course = restored(self.case.value(f"choice:{row['id']}")["chosen"])
        return "; ".join(barred(course, self.rules, self.log, course.revision, now, self._reserved())) or None

    @staticmethod
    def _wish(step):
        """The step as the way out wants it. Two equal actions made one after the other differ by their occurrence."""
        body = {**step["body"], "occurrence": step["occurrence"]} if isinstance(step["body"], dict) else step["body"]
        return Wish(step["action"], step["target"], body, step["expects"], step["fallback"], float(step["lasts"][1]), step["reversible"])

    def _end(self, id, state, why=""):
        with self.case.record.together():
            row = self.row(id)
            self.db.execute("UPDATE choices SET state=?, why=? WHERE id=?", (state, why, id))
            if state in (CANCELLED, REFUSED):            # nothing was done, so it holds nothing and nothing is owed for it
                self.db.execute("DELETE FROM reserved WHERE choice=?", (id,))
                if row["key"] and self.duties.row(row["key"]):
                    self.duties.drop(row["key"], why)
        return Sent(state, why, row["key"])

    def _settle(self, row):
        """An earlier attempt whose end is not known: look, and send nothing."""
        made = self.outside.row(row["key"])
        if made and made["phase"] == UNCLEAR:
            self.outside.settle(self.case, row["key"])
        return self._settled(row)

    def _settled(self, row):
        made = self.outside.row(row["key"])
        phase = made["phase"] if made else None
        if phase is None:
            why = "it was interrupted, the case changed, or leave was withdrawn before it was sent"
            with self.case.record.together():            # the new revision stops whoever may still be about to send it
                if self.outside.row(row["key"]) is None:
                    self.case.learn(f"not sent:{row['id']}", why, "inferred", "coordinator")
                    self.case.withdraw(f"waiting:{row['key']}", why)
                    return self._end(row["id"], CANCELLED, why)
            return self._settle(row)
        if phase == READY:
            return self._end(row["id"], CANCELLED, "it is proven not to have been made; it has to be chosen again")
        if phase == REFUSED:
            return self._end(row["id"], REFUSED, "refused by the outside")
        return self._end(row["id"], phase, "" if phase == DONE else "it is not known whether it was made")

    def resume(self):
        """After a restart, or before anything new: find out what became of whatever was under way."""
        rows = self.db.execute('SELECT * FROM choices WHERE "case"=? AND state IN (?,?)', (self.case.id, GOING, UNCLEAR)).fetchall()
        return [self._settle(dict(r)) for r in rows]

    # ---- what came of it

    def follow_up(self):
        """Look at every outcome that is due. Runs for a paused or stopped case as well: {effect: Found}.

        One that was settled is looked at again if a later reading took away or changed what it was settled on."""
        out = {}
        for d in self.duties.met(self.case):
            with self.case.record.together():
                found = self.duties.again(d["id"], self.log)
                if found is None:
                    continue
                if made := self.outside.row(d["operation"]) if d["operation"] else None:
                    self.db.execute("UPDATE effects SET outcome=NULL WHERE key=?", (made["key"],))
                    self.case.withdraw(f"outcome:{made['key']}", "what it was read from has changed")
                    if found.met:
                        self._review(made, found, d)
            out[d["id"]] = found
        for d in self.duties.open(self.case, self.now()):
            if not self.duties.lease(d["id"], self.who, 60):
                continue
            made = self.outside.row(d["operation"]) if d["operation"] else None
            with self.case.record.together():            # settled and reviewed at once, so a crash cannot part the two
                found = self.duties.check(d["id"], self.log, self.who, self.now())
                if found.met and made:
                    self._review(made, found, d)
            out[d["id"]] = found
        return out

    def _review(self, made, found, duty):
        """The reading set beside the forecast that was saved before anything was sent. Only a reading comes this far."""
        expected, value = json.loads(made["forecast"]), found.value
        ranged = isinstance(expected, list) and len(expected) == 2 and isinstance(value, (int, float)) and not isinstance(value, bool)
        fits, unseen = (expected[0] <= value <= expected[1], []) if ranged else agrees(
            expected, {f"{duty['entity']}.{duty['field']}": value} if isinstance(expected, dict) and set(expected) == {"may_be"} else value)
        early = self.outside.clock() < made["due"]
        with self.case.record.together():
            self.db.execute("UPDATE effects SET outcome=? WHERE key=?", (json.dumps(value), made["key"]))
            self.case.learn(f"outcome:{made['key']}", value, "measured", found.source, [f"event:{found.source}:{found.event}"])
            # Whether it was carried out at all may still be unclear, and that is no failure yet.
            facts = dict(nonresponse=None if fits is None else not fits and not early, outside_window=False, adverse_response=False,
                         paradoxical_response=False, implementation_failure=False if made["phase"] == DONE else None, material_evidence=False)
            self.case.learn(f"review:{made['key']}", dict(expected=expected, found=value, as_expected=fits, not_seen=unseen, early=early,
                                                             reopen=holds("P017", facts)),
                            "inferred", "EIC", [f"outcome:{made['key']}"])
