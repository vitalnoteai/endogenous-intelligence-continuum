"""What the user stated, kept as claims in EIC's own record.

An answer is a measured claim from the owner. What anything else believes about the user's intent comes in through
`propose` as a proposed claim, which the record never treats as known: it is shown to the user, who takes it or not.
That is the place for a mechanism that works out why a request was made. None is built here.

"Not sure yet" is kept as an answer of its own. It is never replaced by a default.
"""
from datetime import date
import json

from ..foundation.systems import Unfit, load
from .questions import BY_ID, HARM, NOW, QUESTIONS, READY, SAVED, SECTIONS, picked

OWNER, BASE, CASE = "owner", "All work", "setup"
UNSURE = dict(unsure=True)
MOST, LONG = 20, 4000


class Refused(ValueError):
    """An answer that does not fit its question."""


def text(value, most=LONG):
    if not isinstance(value, str) or not value.strip() or len(value) > most:
        raise Refused(f"Write between 1 and {most} characters.")
    return value.strip()


def _one(q, value, allowed):
    if isinstance(value, dict) and set(value) == {"other"} and q.other:
        return dict(other=text(value["other"], 300))
    if not isinstance(value, str) or value not in allowed:
        raise Refused("Choose one of the options.")
    return value


def _rows(value, names, columns, own):
    """A list of rows. `names` limits the texts to what the attached system has; None lets the owner write them."""
    if not isinstance(value, list) or not 1 <= len(value) <= MOST:
        raise Refused(f"Give between 1 and {MOST} lines.")
    rows = []
    for row in value:
        if not isinstance(row, dict) or not set(row) <= {"text", *(c[0] for c in columns)}:
            raise Refused("A line has something in it that does not belong there.")
        new = dict(text=text(row.get("text"), 500))
        if names is not None and new["text"] not in names:
            raise Refused(f"The attached system has nothing called {new['text']}.")
        for name, _, options, needed in columns:
            given = row.get(name)
            if given in (None, ""):
                if needed and not own:
                    raise Refused(f"Choose for {new['text']}.")
                continue
            if options and given not in dict(options):
                raise Refused("Choose one of the options.")
            new[name] = given if options else text(given, 300)
        rows.append(new)
    if len({r["text"] for r in rows}) != len(rows):
        raise Refused("Two lines say the same.")
    return rows


def _number(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high or value != int(value):
        raise Refused(f"Give a whole number from {low:g} to {high:g}.")
    return int(value)


def fitted(q, value, system=None):
    """The answer in its stored form, or `Refused`."""
    if value == UNSURE:
        return dict(UNSURE)
    if q.kind == "text":
        return text(value)
    if q.kind == "choice":
        return _one(q, value, dict(q.options))
    if q.kind in ("many", "pick"):
        allowed = dict(q.options) if q.kind == "many" else {x for _, group in q.options for x in group}
        if not isinstance(value, list) or not 1 <= len(value) <= 60:
            raise Refused("Choose at least one.")
        found = [_one(q, v, allowed) for v in value]
        if len({json.dumps(v) for v in found}) != len(found):
            raise Refused("One of them is there twice.")
        return found
    if q.kind == "scale":
        return _number(value, 1, len(q.options))
    if q.kind == "number":
        return _number(value, q.low, q.high)
    if q.kind == "date":
        if isinstance(value, dict) and set(value) == {"other"}:          # a time in words, such as "first of each month"
            return dict(other=text(value["other"], 100))
        try:
            return date.fromisoformat(value).isoformat()
        except (TypeError, ValueError):
            raise Refused("Give a date.") from None
    if q.kind == "items":
        return _rows(value, None, q.columns, True)
    if system is None:
        raise Refused("Attach a system first.")
    if q.kind == "purposes":
        return _rows(value, {p.name for p in system.purposes}, BY_ID["goals"].columns, False)
    if q.kind == "moves":
        names = {m.name for m in system.moves if m.by}
        if not isinstance(value, list) or not value or not set(value) <= names:
            raise Refused("Choose what the attached system can do.")
        return sorted(set(value))
    if q.kind == "counts":
        if not isinstance(value, dict) or not value or not set(value) <= set(dict(system.sizes)):
            raise Refused("Give a number for what the attached system has.")
        return {k: _number(v, 1, 10**9) for k, v in value.items()}
    raise Refused("This question cannot be answered.")


NEEDS_SYSTEM = ("purposes", "moves", "counts")


class Setup:
    """The answers for one project. A project without an answer of its own uses the one given for all work."""

    def __init__(self, record, base=None, name=""):
        """record: EIC's record for this project. base: the Setup for all work, or None when this is that one."""
        self.case, self.base = record.open(CASE, name), base

    # ---- answers

    def _stated(self):
        return {c.name[7:]: c for c in self.case.claims() if c.name.startswith("stated:") and c.source == OWNER}

    def own(self):
        return {k: c.value for k, c in self._stated().items()}

    def answers(self):
        """The answers that hold here, those for all work included, leaving out follow-ups that no longer apply."""
        found = {**(self.base.own() if self.base else {}), **self.own()}
        system = self.system()
        for _ in QUESTIONS:                                  # a follow-up may hang on another follow-up
            gone = [k for k in found if not self._applies(BY_ID[k], found, system)]
            if not gone:
                break
            for k in gone:
                del found[k]
        return found

    @staticmethod
    def _applies(q, answers, system):
        if q.kind in NEEDS_SYSTEM:
            if system is None or q.kind == "purposes" and not system.purposes:
                return False
            try:
                q.id in answers and fitted(q, answers[q.id], system)
            except Refused:                                  # the attached system was changed under it
                return False
        return q.when is None or bool(q.when(answers))

    def asked(self):
        """The questions that apply now, in order."""
        answers, system = self.answers(), self.system()
        return [q for q in QUESTIONS if self._applies(q, {k: v for k, v in answers.items() if k != q.id}, system)]

    def state(self, changes):
        """Save answers, all of them or none. None takes an answer back."""
        system, ready = self.system(), {}
        for id, value in changes.items():
            if id not in BY_ID:
                raise Refused(f"There is no question called {id}.")
            try:
                ready[id] = None if value is None else fitted(BY_ID[id], value, system)
            except Refused as e:
                raise Refused(f"{BY_ID[id].short}: {e}") from None
        with self.case.record.together():
            for id, value in ready.items():
                if value is None:
                    for c in self.case.claims("stated:" + id):      # only the owner's word goes, what others suggest stays
                        if c.source == OWNER:
                            self.case._fall(c.id, "taken back by the owner")
                else:
                    self.case.learn("stated:" + id, value, "measured", OWNER)

    # ---- the system it is about

    def attach(self, description):
        """The structured description EIC works on. See foundation/FORMAT.md."""
        try:
            load(description)
        except Unfit as e:
            raise Refused(f"EIC cannot use this description: {e}") from None
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as e:
            raise Refused(f"EIC cannot read this description. Something is missing or misplaced: {e}") from None
        self.case.learn("description", description, "measured", OWNER)

    def detach(self):
        self.case.withdraw("description", "taken away by the owner")

    def description(self):
        return self.case.value("description")

    def system(self):
        d = self.description()
        return load(d) if d else None

    # ---- what others believe about the intent

    def propose(self, id, value, why, source):
        """A guess about an answer. It is only ever offered, and the owner's own answer stands above it."""
        if source == OWNER or not source:
            raise Refused("A guess needs a source of its own.")
        self.case.learn("stated:" + id, dict(value=fitted(BY_ID[id], value, self.system()), why=text(why, 1000)), "proposed", source)

    def proposals(self):
        said, turned = self._stated(), self.case.value("turned down") or []
        return [dict(id=c.name[7:], source=c.source, **c.value) for c in self.case.claims()
                if c.name.startswith("stated:") and c.kind == "proposed" and c.name[7:] not in said
                and [c.name[7:], c.source, c.value["value"]] not in turned]

    def settle(self, id, source, yes):
        """The owner's word on a guess. A yes makes it the owner's own answer."""
        for p in self.proposals():
            if (p["id"], p["source"]) == (id, source):
                if yes:
                    self.state({id: p["value"]})
                else:
                    self.case.learn("turned down", [*(self.case.value("turned down") or []), [id, source, p["value"]]], "measured", OWNER)
                return
        raise Refused("There is no such suggestion.")

    # ---- reading it back

    def clashes(self, today=None, answers=None):
        """Answers that do not fit together. `blocks` names what may not happen until the owner has changed one."""
        a, found = self.answers() if answers is None else answers, []

        def say(says, ids, blocks=""):
            found.append(dict(says=says, ids=ids, blocks=blocks))
        if a.get("deadline") and isinstance(a["deadline"], str) and a["deadline"] < (today or date.today()).isoformat():
            say("The date you need it by has passed.", ["deadline"], "start")
        if picked(a, "act", "allowed") and picked(a, "worst", *HARM):
            say("A mistake could hurt someone, but EIC may act without asking you each time.", ["act", "worst"], "act")
        if picked(a, "outcome", "run") and picked(a, "act", "nothing"):
            say("You want a task carried out, but EIC may not act. It can only prepare the work.", ["outcome", "act"])
        for id in ("goals", "purposes"):
            rows = a.get(id)
            if picked(a, "clash", "least") and isinstance(rows, list) and all(r.get("weight") == "must" for r in rows):
                say("EIC may give up the least important goal, but every goal has to happen.", ["clash", id])
        goals, done = a.get("goals"), a.get("done")
        if isinstance(goals, list) and not isinstance(done, list):
            say("There are goals, but nothing yet that shows they were reached.", ["done"])
        if isinstance(done, list) and any(r.get("by") == "measure" and not r.get("target") for r in done):
            say("A success sign is measured as a number, but has no target.", ["done"])
        if picked(a, "worst", "loss", *HARM) and picked(a, "accept", "eic"):
            say("A mistake could do real harm, and nobody looks at the result before it counts as finished.", ["worst", "accept"])
        if picked(a, "accept", "person") and a.get("judge") in (None, UNSURE):
            say("Someone else decides when it is finished, but it does not say who.", ["judge"])
        if a.get("new") == 5 and picked(a, "worst", *HARM):
            say("It may be something nobody has tried, and a mistake could hurt someone.", ["new", "worst"])
        return found

    def brief(self, today=None):
        """Everything another reader needs, with what is known, not known and not asked kept apart."""
        answers, own, asked = self.answers(), self.own(), self.asked()
        rows = [dict(id=q.id, section=q.section, name=q.short, question=q.ask, answer=answers[q.id], says=said(q, answers[q.id]),
                     use=q.effect, changes=q.changes, whose="this" if q.id in own or not self.base else BASE)
                for q in asked if q.id in answers and answers[q.id] != UNSURE]
        system = self.system()
        return dict(project=self.case.words, revision=self.case.rev, sections=dict((s[0], s[1]) for s in SECTIONS), stated=rows,
                    unsure=[q.id for q in asked if answers.get(q.id) == UNSURE], open=[q.id for q in asked if q.core and q.id not in answers],
                    clashes=self.clashes(today), suggested=self.proposals(),
                    held=[dict(name=x.name, holds=x.holds) for x in system.limits] if system else [],
                    reading={NOW: "EIC acts on this today", READY: "EIC acts on this once a live system is connected", SAVED: "Kept, but EIC does not use it yet"})


def said(q, value):
    """An answer in words."""
    if value == UNSURE:
        return "Not sure yet"
    if isinstance(value, dict) and set(value) == {"other"} and q.kind in ("choice", "many", "pick", "date"):
        return value["other"]
    if q.kind == "choice":
        return dict(q.options)[value]
    if q.kind == "many":
        return "; ".join(v["other"] if isinstance(v, dict) else dict(q.options)[v] for v in value)
    if q.kind in ("pick", "moves"):
        return "; ".join(v["other"] if isinstance(v, dict) else v for v in value)
    if q.kind == "scale":
        return q.options[value - 1]
    if q.kind == "counts":
        return "; ".join(f"{k}: {v:,}" for k, v in value.items())
    if q.kind in ("items", "purposes"):
        columns = q.columns or BY_ID["goals"].columns
        lines = []
        for i, row in enumerate(value):
            extra = [dict(o)[row[n]] if o else f"{label.lower()} {row[n]}" for n, label, o, _ in columns if row.get(n)]
            lines.append((f"{i + 1}. " if q.ordered or q.kind == "purposes" else "") + row["text"] + (f" ({', '.join(extra)})" if extra else ""))
        return "\n".join(lines)
    if q.kind == "number":
        return f"{value:,} {q.unit}".strip()
    return str(value)
