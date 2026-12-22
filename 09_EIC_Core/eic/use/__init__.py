"""The two ends of the loop, where a person connects EIC to reality: what may come in, what goes out, and what came of it.

    a sealed word -> understanding -> work -> looked at again -> let go or held -> used -> what happened -> the next result

`Use.take` is the only way in, and `foundation/effects.py` is the only way out. Reading a request, making a result and
keeping the record belong to `understanding` and `foundation`; nothing of that is done a second time here.

Why the last part matters: nothing EIC can work out tells it what happens outside. A receipt says that a result
arrived. Only the person who used it, or an instrument there, can say how it did, and the next result is made with that.
"""
from copy import copy
from datetime import datetime, timedelta, timezone
from inspect import signature
import json
import uuid

from ..foundation.attending import Attending
from ..foundation.coordinate import Coordinator, Once
from ..foundation.duties import Duties
from ..foundation.effects import DONE, READY, REFUSED, UNCLEAR, WAITING, Wish
from ..foundation.elapsed import instant
from ..foundation.events import GOOD, Log
from ..foundation.loop import Control
from ..foundation.modes import CANDIDATE, READ_ONLY, RELEASED
from ..foundation.proposals import Rules
from ..foundation.record import Stale
from ..understanding import work
from ..understanding.questions import picked
from ..understanding.store import Refused, text as checked
from .brief import decisive, shortened
from .door import NO, Door, NotAllowed, Word, sealed
from .lessons import HAPPENS, OTHER, Lessons
from .out import STATES, Place, fits, judged, may_go, opens, package
from .steps import steps

TABLES = """
CREATE TABLE IF NOT EXISTS told("case" TEXT, person TEXT, n INTEGER, result TEXT, field TEXT, value TEXT, at TEXT, error REAL,
  PRIMARY KEY("case", person, n));
"""
DAY = 86400
HOLD = 365                        # days after which an outcome no longer says anything about the delivery
LOST = 600                        # seconds after which a delivery that was prepared and never sent is given up
LOOKING = ("state", "see", "open")                       # acts that change nothing
ASK = 2                           # questions put to the person at one time
BY_HAND = 60.0                    # seconds a time that somebody remembers may be off, either way
WORKED = ("yes", "partly", "no")
SEAL = "deliver:"
CHANGED = "the case changed, or an earlier delivery there is not settled"


class People:
    """What one person said about the results of one case, as a source of readings (see foundation/attending.py)."""

    def __init__(self, db, case, person):
        self.db, self.case, self.person, self.name = db, case, person, "person:" + person

    def read(self, after, missing):
        for r in self.db.execute('SELECT * FROM told WHERE "case"=? AND person=? ORDER BY n', (self.case, self.person)).fetchall():
            if r["n"] > after or r["n"] in missing:
                yield dict(event_id=f"told {r['n']}", sequence=r["n"], entity="result:" + r["result"], field=r["field"], value=json.loads(r["value"]),
                           unit="", event_time_utc=r["at"], clock_error=r["error"], valid_interval=(r["at"], None), quality=GOOD,
                           evidence_id=f"{self.case}/{self.person}/{r['n']}")


class Use:
    def __init__(self, mind, owner, keys, places, ledger, clock=None, feeds=None, mode=READ_ONLY, live=None):
        """mind: understanding.Mind. keys: person -> secret key. places: name -> out.Place. ledger: where the separate checker writes.

        feeds: case id -> instruments that can tell how a result did, see foundation/attending.py. mode: what may be read of earlier
        lessons, see foundation/modes.py. With "clean", EIC works as if it had never heard how a result did.
        live: name -> a live system a finished design can be carried out in, see foundation/operate.py.
        """
        self.mind, self.eic, self.ledger, self.places, self.mode = mind, mind.eic, ledger, dict(places), mode
        self.record, self.outside = self.eic.record, self.eic.outside
        if clock:
            self.outside.clock = clock
        self.feeds, self.who = feeds or (lambda case: ()), uuid.uuid4().hex
        self.live = dict(live or {})
        self.record.db.executescript(TABLES)
        self.door = Door(self.record, owner, keys, self.outside.clock)
        self.duties, self.lessons = Duties(self.record, self.outside.clock), Lessons(self.eic.own, owner)
        self.outside.ports.update({SEAL + name: p.port for name, p in self.places.items()})

    owner = property(lambda self: self.door.owner)

    def now(self):
        return datetime.fromtimestamp(self.outside.clock(), timezone.utc)

    # ---- the way in

    def take(self, word):
        """Do what a sealed word asks, or raise NotAllowed, which says the same whatever the reason."""
        self.door.enter(word, self.mind.requests())
        self.mind.today = self.now().date()
        act, said = getattr(self, "_" + word.act), json.loads(word.said)
        try:
            signature(act).bind(word, **said)
        except TypeError:
            raise Refused("Something in this does not belong there, or is missing.") from None
        if word.case and word.act not in LOOKING:
            self.record.open(word.case).mark("01", f"let in: {word.act}", person=word.person)
        return act(word, **said)

    def _ask(self, w, text, attached=()):
        """A new request. Only `text` is the person speaking. `attached` is (name, text, who may see it) and gives no orders."""
        contents = [self._content(*a) for a in attached]
        id = self.mind.hear(text)
        self.record.open(id).mark("01", "let in: ask", person=w.person, new=True)
        for c in contents:
            self._keep(id, c)
        return self._state(self._at(w, id))

    def _say(self, w, text, attached=()):
        contents = [self._content(*a) for a in attached]
        id = self.mind.hear(text, w.case)
        for c in contents:
            self._keep(id, c)
        return self._state(self._at(w, id))

    def _attach(self, w, name, text, rights=None):
        self._keep(w.case, self._content(name, text, rights))
        return self._state(w)

    def _correct(self, w, setting, value):
        self.mind.correct(w.case, setting, value)
        return self._state(w)

    @staticmethod
    def _at(w, id):
        return Word(w.person, w.act, id)

    @staticmethod
    def _content(name, text, rights=None):
        return dict(name=checked(name, 200), text=checked(text, 200000), rights=rights and checked(rights, 500))

    def _keep(self, id, content):
        """Content is evidence that these words were in that place, and nothing more. No reader of requests is given it."""
        self.eic.record.open(id).learn("content:" + content["name"], content, "measured", "content:" + content["name"])

    # ---- the work, with what earlier results taught

    def answers(self, id):
        """(what counts for this request, which of it comes from earlier results, what the person's own answer left out of those)."""
        picture = self.mind.picture(id)
        found = picture.sure()
        met = self.lessons.expected(self.mode, picture.value("worst"), self.now().date())
        for c in picture.case.claims():                          # what happened to an earlier result of this very case is no guess
            if c.name.startswith("met:"):
                met |= {k: dict(happened=1, of=1, failed_then=int(c.value["worked"] != "yes")) for k, seen in c.value["saw"].items() if seen}
        best = picture.best("events")
        said = best is not None and best.by == "owner"           # the person answered this, for this request or for all of them
        have = [e for e in found.get("events") or [] if isinstance(e, str)] if isinstance(found.get("events"), list) else []
        new = {k: v for k, v in met.items() if k not in have}
        if new and not said:
            found["events"] = [*(found.get("events") if isinstance(found.get("events"), list) else []), *new]
        return found, {} if said else new, new if said else {}

    def _setup(self, id):
        """The settings with the system this very case is about. Another case may be about another system."""
        own = self.record.open(id).value("described")
        if own is None:
            return self.mind.setup
        setup = copy(self.mind.setup)
        setup.description = lambda: own
        return setup

    def _work(self, w, description=None, counts=None):
        """description: the system, see foundation/FORMAT.md. counts: how many of each there really are."""
        if any(c["blocks"] == "act" and c["ids"] == ["forbid"] for c in self.mind.view(w.case)["clashes"]):
            raise Refused("This comes close to something you told EIC never to do. Change the request or that rule first.")
        if description is not None:
            self.mind.setup.attach(description)
            self.record.open(w.case).learn("described", description, "measured", self.owner)
        setup = self._setup(w.case)
        if counts is not None:
            self.mind.picture(w.case).say("counts", counts, "owner", "direct", "You said so")      # about this system only, so no other request learns it
        found, learned, _ = self.answers(w.case)
        case, desk = self.record.open(w.case), self.mind.desk(w.case)
        case.mark("02", "worked out what it is for", want=str(self.mind.picture(w.case).value("want") or case.words)[:200], open=[m["setting"] for m in desk.missing()][:5])
        case.mark("03", "gathered what is known", from_use=sorted(learned), attached=[c.name[8:] for c in case.claims() if c.name.startswith("content:")],
                  sources=sorted(self.eic.sources.all), taught_in_other_work=len(self.eic.library.methods()) if picked(found, "memory", "yes") else 0)
        work.begin(self.eic, setup, self.ledger, self.mind.today, found, w.case, self.mind.brief(w.case))
        return self._state(w)

    def _accept(self, w, yes):
        work.accept(self.eic, self._setup(w.case), yes, self.answers(w.case)[0], w.case)
        return self._state(w)

    # ---- carrying it out in a live system

    def _operate(self, w, system, aims, trials=0, seconds=60):
        """Carry the finished design out in a live system the owner connected, until the aims hold there.

        This word orders the steps. The settings for this request decide whether it also allows them, and which are allowed is
        looked up again before each. trials: how many steps may be taken only to find something out.
        """
        if system not in self.live:
            raise Refused("There is no such system.")
        found = self.answers(w.case)[0]
        state = work.report(self.eic, self._setup(w.case), found, w.case)["state"]
        if state != "finished":
            raise Refused("The result is not finished: " + STATES.get(state, state))
        case, live = self.record.open(w.case), self.live[system]
        self.mind.allow(w.case, [m["name"] for m in case.value("design")["system"]["moves"] if m["by"]], approved=True)
        self.outside.ports["move"] = live
        got = self.eic.operate(w.case, live, aims, seconds=seconds, trials=trials, mode=CANDIDATE if self._lasting(w.case) else RELEASED)
        case.mark("CA", "took permitted steps in the live system", system=system, steps=len(got["steps"]), met=got["met"], why=got["why"], missing=got["missing"],
                  back_to="05" if not got["met"] and got["missing"] else None)
        return dict(self._state(w), live={k: got[k] for k in ("met", "why", "missing", "waiting_for", "still_to_check")} | dict(steps=len(got["steps"])))

    # ---- the way out

    def _send(self, w, place, to=None, after=1):
        """Deliver the finished result, or hold it. This word is the owner's leave for this one delivery and nothing else.

        after: days, from now or from the day it is needed, until EIC asks how it did.
        """
        case, to = self.record.open(w.case), to or self.owner
        if place not in self.places or to not in self.door.keys:
            raise Refused("There is no such place or person.")
        if type(after) not in (int, float) or not 0 < after < HOLD:
            raise Refused(f"Say in how many days EIC should ask, up to {HOLD}.")
        rev, picture = case.rev, self.mind.picture(w.case)
        found, learned, _ = self.answers(w.case)
        report = work.report(self.eic, self._setup(w.case), found | dict(detail="full"), w.case)
        chosen, sources = decisive(case)
        upon = {c.id for c in chosen if c.name == "answer"}
        module = report.get("module")
        mark, text = package(case.value("design")["system"], report, self._rests_on(case, True), sorted({f"{c.name} ({c.source})" for c in chosen if c.id in sources and self._under(case, upon, c.id)})) \
            if module else ("", "")
        old = self._delivery(w.case, mark, to, place) if module else None
        if old and old["phase"] == DONE:
            return dict(state=DONE, result=mark, why=[], where=old["target"])
        facts = dict(live=case.state == "open", finished=report["state"] == "finished", opens=opens(text) if module else None,
                     forbidden=any(c["blocks"] == "act" and c["ids"] == ["forbid"] for c in self.mind._clashes(picture)),
                     receiver_may_see=self.door.may(to, w.case), place_fits=fits(self.places[place], picture.value("private"), to, self.door.people(w.case)),
                     sources_may_go=may_go([c for c in chosen if self._under(case, upon, c.id)], to, self.owner))
        good, why = judged(facts, report["state"])
        if not good:
            why += [f"{HAPPENS[k]}: this happened in {v['happened']} of {v['of']} earlier uses that were reported" for k, v in learned.items()
                    if any(f["event"] == k for f in report.get("fails") or ())]
            case.learn("held:" + place, dict(why=why, to=to), "inferred", "EIC")
            case.mark("12", "held it back", to=to, place=place, why=why)
            return dict(state="held", result=mark, why=why, where=None)
        return self._deliver(case, rev, w, place, to, mark, text, after, picture)

    def _deliver(self, case, rev, w, place, to, mark, text, after, picture):
        field = f"result:{mark}.worked"
        wish = Wish(SEAL + place, f"{to}/{case.id.replace(':', '-')}-{mark}.py", text, dict(may_be={field: ["yes"]}),
                    "take it out of use and tell EIC what happened", self._until(picture, after))
        key, leave, duty = self.outside.key(case, wish), "leave:" + w.id, "result:" + w.id
        now, about = self.now(), dict(of=max(c.id for c in case.claims("answer")), to=to, place=place, key=key, duty=duty, rests_on=self._rests_on(case), worst=picture.value("worst"))
        try:
            with self.record.together():                # what went where, and what is owed for it, is saved before it is sent: a crash cannot lose it
                case.learn("result:" + mark, about, "measured", "EIC", seen=rev)
                rev = case.rev
                self.duties.owe(case, duty, "result:" + mark, "worked", now, now + timedelta(days=HOLD), now + timedelta(seconds=wish.due), to, key)
                self.outside.grant(leave, self.owner, wish.action, wish.target, 60)
        except Stale:
            return dict(state=WAITING, result=mark, why=[CHANGED], where=None)
        try:
            phase = Once(self.outside, rev).make(case, wish)          # not if the case changed since it was looked at
        finally:
            self.outside.revoke(leave)
        if phase in (REFUSED, READY, WAITING):
            self._never(case, duty, key, mark)
            why = [json.loads(self.outside.row(key)["receipt"])["refused"]] if phase == REFUSED else ["it did not arrive; send it again"] if phase == READY else [CHANGED]
            return dict(state=phase, result=mark, why=why, where=None)
        case.withdraw("held:" + place, "it was let go")
        case.mark("CA", "sent it once and looked whether it arrived", phase=phase, target=wish.target)
        case.mark("12", "delivered it", to=to, place=place, owed="how it did")
        why = [] if phase == DONE else ["it is not known whether it arrived; nothing more is sent there until that is settled"]
        return dict(state=phase, result=mark, why=why, where=wish.target)

    def _never(self, case, duty, key, mark):
        """It is certain that this did not arrive, so nothing is owed for it."""
        with self.record.together():
            self.duties.drop(duty, "it never arrived")
            case.withdraw("waiting:" + key, "the leave was for that moment only")
            case.withdraw("result:" + mark, "it never arrived")
            case.withdraw("reached:" + mark, "it is not there")

    def _until(self, picture, after):
        """Seconds until it makes sense to ask: some days after it is needed, or after now."""
        need, days = picture.value("deadline"), 0
        if isinstance(need, str):
            days = max(0, (datetime.fromisoformat(need).date() - self.now().date()).days)
        return min(days + after, HOLD - 1) * DAY

    def _delivery(self, id, mark, to, place):
        r = self.record.db.execute('SELECT * FROM effects WHERE "case"=? AND action=? AND target LIKE ?', (id, SEAL + place, f"{to}/%-{mark}.py")).fetchone()
        return dict(r) if r else None

    @staticmethod
    def _under(case, tops, id):
        """Whether one of `tops` rests on claim `id`, near or far, or is it."""
        return id in tops or case.record.db.execute(
            "WITH RECURSIVE up(id) AS (VALUES(?) UNION SELECT claim FROM rests JOIN up ON upon=up.id) SELECT 1 FROM up WHERE id IN "
            f"({','.join('?' * len(tops))})", (id, *tops)).fetchone() is not None

    @staticmethod
    def _rests_on(case, said=False):
        """What the result does not stand if it happens, by the names a person can answer to."""
        tried = (case.value("conditions") or {}).get("tried", ())
        out = [e for e, relation in work.RISKS.items() if any(x["relation"] == relation and (x["keeps"] is False or x.get("costs")) for x in tried)]
        return [HAPPENS[e] for e in out] if said else out

    # ---- what came of it

    def _report(self, w, result, worked, saw=None, note="", need="", think="", when=None):
        """How a result did. saw: {what can happen: whether it did}. What is not in it stays unknown.

        The owner's word also teaches the understanding. Anybody else's is kept as what that person saw, and the owner is shown it.
        """
        case, saw = self.record.open(w.case), saw or {}
        sent = case.value("result:" + result)
        if not sent or w.person not in (self.owner, sent["to"]) and not self.door.may(w.person, w.case, "report"):
            raise NotAllowed(NO)
        if worked not in WORKED or set(saw) - (set(HAPPENS) - {OTHER}) or not all(type(v) is bool for v in saw.values()):
            raise Refused("Say yes, partly or no, and for what happened only yes or no.")
        note, think = checked(note, 1000) if note else "", checked(think, 1000) if think else ""
        at, off = self._when(when, instant(self.duties.row(sent["duty"])["opens"]))
        if w.person == self.owner:
            self.mind.outcome(w.case, worked, note, need, think)
        with self.record.together():
            n = self.record.db.execute('SELECT COALESCE(MAX(n)+1, 0) FROM told WHERE "case"=? AND person=?', (w.case, w.person)).fetchone()[0]
            for i, (field, value) in enumerate([("worked", worked), *((f"saw {k}", v) for k, v in sorted(saw.items()))]):
                self.record.db.execute("INSERT INTO told VALUES(?,?,?,?,?,?,?,?)", (w.case, w.person, n + i, result, field, json.dumps(value), at.isoformat(), off))
            if w.person != self.owner:
                case.learn(f"report:{result}", dict(worked=worked, note=note, think=think), "measured", "person:" + w.person)
        self._look(w.case)
        return dict(taken=True, settled=self._settled(w.case, result), lasting=self._lasting(w.case))

    def _when(self, when, sent):
        """(the moment a report is about, how far off that may be). Without a time it is about some moment since the result was sent,
        so two people who then say different things contradict each other, and the later word does not simply win."""
        if when:
            at = instant(when)
            if at > self.now():
                raise Refused("That time has not come yet.")
            return at, BY_HAND
        half = max(0.0, (self.now() - sent).total_seconds() / 2)
        return self.now() - timedelta(seconds=half), max(0.0, half - .001)

    def _reached(self, w, result, usable=None, used=None, ask_in=None):
        """How far a result got with the person. That it arrived, that it can be used, that it was used and how it did are four
        different things, and each stays unknown until somebody says it. ask_in: days until EIC asks again.

        If the person cannot use it, the outside is read back first. Only if it is certain that nothing is there may it be sent again.
        """
        case = self.record.open(w.case)
        sent = case.value("result:" + result)
        if not sent or w.person not in (self.owner, sent["to"]) and not self.door.may(w.person, w.case, "report"):
            raise NotAllowed(NO)
        if any(x not in (True, False, None) or type(x) is int for x in (usable, used)) or ask_in is not None and (type(ask_in) not in (int, float) or not 0 < ask_in < HOLD):
            raise Refused(f"Say yes or no, and in how many days EIC should ask, up to {HOLD}.")
        old = next((c.value for c in case.claims("reached:" + result) if c.source == "person:" + w.person), {})
        new = dict(usable=old.get("usable") if usable is None else usable, used=old.get("used") if used is None else used,
                   ask=(self.now() + timedelta(days=ask_in)).isoformat() if ask_in else old.get("ask"))
        case.learn("reached:" + result, new, "measured", "person:" + w.person)
        gone = usable is False and self.outside.row(sent["key"])["phase"] == DONE and self.outside.settle(case, sent["key"]) == READY
        if gone:
            self._never(case, sent["duty"], sent["key"], result)
        return dict(taken=True, gone=gone)

    def _asks(self, id, mark, to):
        """When the receiver said to ask again, or None."""
        ask = next((c.value.get("ask") for c in self.record.open(id).claims("reached:" + mark) if c.source == "person:" + to), None)
        return instant(ask) if ask else None

    def _attending(self, id):
        case = self.record.open(id)
        feeds = [*(People(self.record.db, id, p) for p in self.door.keys), *self.feeds(id)]
        log = Log(case, [f.name for f in feeds])
        return Attending(Coordinator(case, log, self.outside, Rules(), [], self.who), feeds)

    def _look(self, id):
        """One look at what is owed for a case, and what it teaches. Returns when to look again if nobody says anything."""
        case = self.record.open(id)
        for d in self.duties.open(case):
            made = d["operation"] and self.outside.row(d["operation"])
            if not d["entity"].startswith("result:") or made and made["phase"] not in (UNCLEAR, READY):
                continue
            old = (self.now() - instant(d["opens"])).total_seconds() > LOST          # another process may be sending it at this moment
            if made and (old or case.state != "open"):                               # stopped work is accounted for at once
                made = dict(phase=self.outside.settle(case, d["operation"]))
            if old and (not made or made["phase"] == READY):
                self._never(case, d["id"], d["operation"], d["entity"][7:])
        one = self._attending(id)
        one.turn()
        self._early(one)
        self._learn(one)
        return one.wake()

    def _early(self, one):
        """An outcome that came before anybody had to be asked for it settles what is owed just the same."""
        for d in self.duties.open(one.case):
            if d["operation"] and one.log.see(d["entity"], d["field"], at=self.now()).known and self.duties.lease(d["id"], self.who, 60):
                with self.record.together():
                    found = self.duties.check(d["id"], one.log, self.who, self.now())
                    if found.met:
                        one.one._review(self.outside.row(d["operation"]), found, d)

    def _lasting(self, id):
        return picked(self.answers(id)[0], "memory", "yes")

    def _settled(self, id, result):
        sent = self.record.open(id).value("result:" + result)
        row = self.duties.row(sent["duty"]) if sent else None
        return bool(row) and row["state"] == "met"

    def _learn(self, one):
        """Turn settled outcomes into lessons, and take back the ones that no longer hold. Nothing is blamed while an outcome is
        missing or disputed, and nothing is kept for later work unless the owner allowed that."""
        case, keep = one.case, self._lasting(one.case.id)
        for c in case.claims():
            if not c.name.startswith("result:"):
                continue
            mark, sent, row = c.name[7:], c.value, self.duties.row(c.value["duty"])
            name = f"{case.id}/{mark}/{sent['to']}"
            if row["state"] != "met":
                case.withdraw("met:" + mark, "how it did is open again")
                self.lessons.note(name, None, "")
                continue
            said = json.loads(row["evidence"])
            seen = {k: one.log.see("result:" + mark, "saw " + k, at=self.now()) for k in HAPPENS if k != OTHER}
            use = dict(worked=said["value"], saw={k: s.value for k, s in seen.items() if s.known}, rests_on=sent["rests_on"])
            before = case.value("met:" + mark) or {}
            same = {k: v for k, v in before.items() if k != "at"} == use         # hearing nothing new does not make it more recent
            use["at"] = before["at"] if same else self.now().isoformat()
            case.learn("met:" + mark, use, "measured", said["source"])       # for this case it counts whatever is kept for later ones
            kept = self.lessons.note(name, use if keep else None, said["source"])
            if not same:
                again = use["worked"] != "yes"
                case.mark("13", "compared what came of it with what was expected", result=mark, worked=use["worked"], kept_for_later=list(kept), back_to="05" if again else None)

    def wake(self, control=None):
        """Look at everything that is owed, in every case, and say when to look next. For a timer, or a person who comes back.

        Returns `looked`, `ask`: the few questions most worth putting to a person now, and `next`: when something falls due, or
        None, and then EIC has nothing to do until somebody speaks.
        """
        control, moments, looked = control or Control(1000, 60.0), [], []
        self.mind.today = self.now().date()
        for id in dict.fromkeys(d["case"] for d in self.duties.open()):
            if control.refuses():
                moments.append(self.now())                       # the rest is still owed, and is looked at the next time
                break
            control.spend()
            moments.append(self._look(id))
            looked.append(id)
        ranked = self.questions()
        self.lessons.save(ranked)
        late = {}
        for d in self.duties.open(at=self.now()):
            if d["entity"].startswith("result:"):
                ask = self._asks(d["case"], d["entity"][7:], d["review_by"])
                if ask and ask > self.now():
                    moments.append(ask)                              # the person said when: the outcome stays unknown until then
                else:
                    late[d["entity"][7:]] = d
        ask = [dict(case=late[q["about"]]["case"], result=q["about"], ask=late[q["about"]]["review_by"], conditions=q["conditions"], worth=q["worth"])
               for q in ranked if q["ask"] == "outcome" and q["about"] in late]
        return dict(looked=looked, ask=ask[:ASK], waiting=len(ask), next=min((m for m in moments if m), default=None))

    def questions(self):
        """Everything open about results in use, the question worth most first."""
        in_use = []
        for d in self.duties.open():
            sent = self.record.open(d["case"]).value(d["entity"])
            if sent:
                in_use.append(dict(name=d["entity"][7:], rests_on=sent["rests_on"], worst=sent["worst"]))
        return self.lessons.rank(self.mode, in_use)

    # ---- looking

    def _state(self, w):
        """The whole case for its owner: what was understood, what came of it, what went out, what is held and what is owed."""
        case = self.record.open(w.case)
        found, learned, overruled = self.answers(w.case)
        design = case.value("design") if case.value("answer") else None
        return dict(self._see(w), report=work.report(self.eic, self._setup(w.case), found, w.case), steps=steps(design["system"], case.value("answer")["holds_only_if"]) if design else None, question=self.mind.view(w.case)["question"],
                    held={c.name[5:]: c.value for c in case.claims() if c.name.startswith("held:")},
                    content=[dict(name=c.value["name"], rights=c.value["rights"]) for c in case.claims() if c.name.startswith("content:")],
                    reports=[dict(c.value, result=c.name[7:], by=c.source[7:]) for c in case.claims() if c.name.startswith("report:")],
                    from_use=learned, you_said_otherwise=overruled, shared_with=[p for p in self.door.people(w.case) if p != self.owner],
                    turned_away=self.door.turned_away())

    def _see(self, w):
        """What somebody else may see: the results that went out and how far they are accounted for. For the owner, all of them."""
        case, results = self.record.open(w.case), []
        answer = {c.id for c in case.claims("answer")}               # what went out may be of an earlier design
        for c in case.claims():
            if c.name.startswith("result:") and w.person in (self.owner, c.value["to"]):
                made, row = self.outside.row(c.value["key"]), self.duties.row(c.value["duty"])
                said = [x.value for x in case.claims("reached:" + c.name[7:])]
                results.append(dict(result=c.name[7:], usable=self._one(said, "usable"), used=True if row["state"] == "met" else self._one(said, "used"), to=c.value["to"], place=c.value["place"], arrived=made["phase"] == DONE, where=made["target"],
                                    current=c.value["of"] in answer, outcome=json.loads(row["evidence"])["value"] if row["state"] == "met" else None, due=row["due"], why_open=row["why"] or ""))
        return dict(case=w.case, state=case.state, results=results)

    @staticmethod
    def _one(said, what):
        """What the people who spoke agree on. Silence and disagreement are both unknown."""
        found = {x[what] for x in said if x[what] is not None}
        return found.pop() if len(found) == 1 else None

    def _open(self, w, room=8000):
        """The case shortened to so many characters, without losing what decides it."""
        b = shortened(self.record.open(w.case), room)
        return dict(whole=b.whole, text=b.text, needs=b.needs, left_out=list(b.left_out))

    def _share(self, w, person, may="see", days=30):
        self.door.share(w.case, person, may, days * DAY)
        return self._state(w)

    def _unshare(self, w, person):
        self.door.unshare(w.case, person)
        return self._state(w)

    def _pause(self, w, state="paused"):
        """Paused, stopped or open again. What is owed for what went out stays owed."""
        self.record.open(w.case).set(state)
        self._look(w.case)                                           # nothing more goes out, and what was already sent is accounted for now
        return self._state(w)

    def _forget(self, w, what):
        self.lessons.forget(what)
        return self._state(w)


__all__ = ["Use", "Place", "NotAllowed", "Word", "sealed"]
