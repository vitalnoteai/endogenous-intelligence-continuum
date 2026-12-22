"""What still has to be looked at, and by when. A duty outlives the process, a pause and the end of the task.

Only a sound reading of the right thing, taken inside the right window, closes a duty. A reading that is missing,
doubted, contradicted, or that several actions could have caused leaves it open. When it is overdue one review is asked
for, once, however often EIC is started again.
"""
from dataclasses import dataclass
from datetime import timedelta
import json
import time

from .elapsed import instant
from .events import CONFLICT, GOOD

TABLES = """
CREATE TABLE IF NOT EXISTS owed(id TEXT PRIMARY KEY, "case" TEXT, entity TEXT, field TEXT, opens TEXT, closes TEXT, due TEXT,
  operation TEXT, review_by TEXT, held_by TEXT, held_until REAL, looked INTEGER DEFAULT 0, state TEXT, evidence TEXT, why TEXT);
"""
OPEN, MET, NEVER = "open", "met", "never made"
SEVERAL = "several actions could have caused what was read"


@dataclass(frozen=True)
class Found:
    """What a look at a duty came to. `value` is a reading; without one it is None and `why` says so."""
    met: bool
    value: object = None
    source: str = ""
    event: str = ""
    why: str = ""


class Duties:
    def __init__(self, record, clock=time.time):
        self.record, self.clock = record, clock
        record.db.executescript(TABLES)

    def owe(self, case, id, entity, field, opens, closes, due, review_by, operation=None):
        """Take on to look at `entity.field` as it was between `opens` and `closes`. The same duty again changes nothing.

        `due`: when the reading should be there. `review_by`: who is to be asked if it is not.
        """
        opens, closes, due = (instant(t).isoformat() for t in (opens, closes, due))
        if closes < opens or not review_by:
            raise ValueError("a duty needs a window and someone to turn to")
        with self.record.together():
            self.record.db.execute("""INSERT OR IGNORE INTO owed(id,"case",entity,field,opens,closes,due,operation,review_by,state)
                                      VALUES(?,?,?,?,?,?,?,?,?,?)""", (id, case.id, entity, field, opens, closes, due, operation, review_by, OPEN))
        return self.row(id)

    def row(self, id):
        r = self.record.db.execute("SELECT * FROM owed WHERE id=?", (id,)).fetchone()
        return dict(r) if r else None

    def open(self, case=None, at=None):
        """Every duty not met yet, soonest first; with `at`, only those due by then. The state of the case plays no part."""
        rows = self.record.db.execute("""SELECT * FROM owed WHERE state=? AND (? IS NULL OR "case"=?) ORDER BY due, id""",
                                      (OPEN, case and case.id, case and case.id))
        return [dict(r) for r in rows if at is None or r["due"] <= instant(at).isoformat()]

    def met(self, case):
        return [dict(r) for r in self.record.db.execute('SELECT * FROM owed WHERE state=? AND "case"=? ORDER BY due, id', (MET, case.id))]

    def again(self, id, log):
        """Whether what settled a duty still does, now that more was heard: None if so, else what is found instead. If
        that is nothing sound the duty is open again."""
        with self.record.together():
            row = self.row(id)
            was, found = json.loads(row["evidence"]), self._look(row, log)
            now = dict(value=found.value, source=found.source, event=found.event)
            if found.met and now == was or found.why == SEVERAL:     # an action made since does not undo what was settled
                return None
            self.record.db.execute("UPDATE owed SET state=?, evidence=?, why=? WHERE id=?",
                                   (MET, json.dumps(now), "", id) if found.met else (OPEN, None, found.why, id))
            return found

    def lease(self, id, who, seconds):
        """Take the duty for a while, so two workers do not both follow it up. If the holder dies it comes free by itself."""
        with self.record.together():
            now = self.clock()
            return self.record.db.execute("""UPDATE owed SET held_by=?, held_until=? WHERE id=? AND state=? AND
                (held_by IS NULL OR held_by=? OR held_until<=?)""", (who, now + seconds, id, OPEN, who, now)).rowcount == 1

    def drop(self, id, why):
        """Only for an action that is proven not to have been made: nothing is owed for what never happened."""
        with self.record.together():
            r = self.record.db.execute("SELECT phase FROM effects WHERE key=?", (self.row(id)["operation"],)).fetchone()
            if r and r["phase"] not in ("refused", "ready"):
                raise ValueError("it was made, or may have been, so its outcome is still owed")
            self.record.db.execute("UPDATE owed SET state=?, why=? WHERE id=?", (NEVER, why, id))

    def check(self, id, log, who, at):
        """Look among the readings for the one this duty waits for. `at`: the moment now."""
        with self.record.together():
            row = self.row(id)
            if row["state"] == MET:
                return Found(True, **json.loads(row["evidence"]))
            if row["state"] != OPEN:
                return Found(False, why=row["why"])
            if row["held_by"] != who or row["held_until"] <= self.clock():
                return Found(False, why="not leased to this worker")
            found = self._look(row, log)
            if found.met:
                kept = dict(value=found.value, source=found.source, event=found.event)
                self.record.db.execute("UPDATE owed SET state=?, evidence=?, held_by=NULL WHERE id=?", (MET, json.dumps(kept), id))
                return found
            self.record.db.execute("UPDATE owed SET looked=looked+1, why=? WHERE id=?", (found.why, id))
            asked = self.record.db.execute('SELECT 1 FROM claims WHERE "case"=? AND name=?', (row["case"], f"review due:{id}")).fetchone()
            if instant(at).isoformat() > row["due"] and not asked:      # asked for once: looked up among fallen claims as well
                log.case.learn(f"review due:{id}", dict(ask=row["review_by"], why=found.why, due=row["due"]), "inferred", "duties")
            return found

    def _look(self, row, log):
        place, opens, closes = (row["entity"], row["field"]), instant(row["opens"]), instant(row["closes"])
        inside, edge = [], False
        for when, e in log.in_order(place):
            off = timedelta(seconds=e.clock_error)
            if opens <= when - off and when + off <= closes:
                inside.append((when, e))
            else:
                edge = edge or when + off >= opens and when - off <= closes
        mine = [(t, e) for t, e in inside if e.operation_id in (None, row["operation"])]
        good = [(t, e) for t, e in mine if e.quality == GOOD]
        if not good:
            return Found(False, why="the readings there are missing or doubted" if mine else
                         "it cannot be told whether a reading falls in the window" if edge else "no reading")
        named = [x for x in good if x[1].operation_id is not None]
        if not named and row["operation"] and self._rivals(row):
            return Found(False, why=SEVERAL)
        when, last = (named or good)[-1]
        if CONFLICT in (log.see(*place, at=t).status for t in (when, closes)):       # a later silence does not settle it
            return Found(False, why="the sources contradict each other")
        return Found(True, log.base(last)[0], last.source, last.event_id)

    def _rivals(self, row):
        """Other actions whose effect on the same thing was to show in an overlapping window."""
        return self.record.db.execute("""SELECT 1 FROM owed WHERE id<>? AND "case"=? AND entity=? AND field=? AND operation IS NOT NULL
            AND operation<>? AND state<>? AND opens<=? AND closes>=?""",
                                      (row["id"], row["case"], row["entity"], row["field"], row["operation"], NEVER, row["closes"], row["opens"])).fetchone()
