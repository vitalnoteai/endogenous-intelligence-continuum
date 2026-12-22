"""The understanding that runs behind every message, and the ports it is reached by.

A message is kept word for word. The readers say what they take it to mean, what is known about the user and from earlier
work fills in more, the dimensions of reality that matter are picked, the result is rehearsed, and a question is asked
only if its answer could change something. The same steps run again on every correction, new message or outcome.

Everything goes through the shared picture (shared.py), which any stage of EIC can read, add to and revise.
"""
from datetime import date
import re

from .application import Rehearsal, _rows, belongs, compare, covers, review
from .chart import inspect
from .clauses import acts, roles
from .knowledge import is_a
from .connect import Desk
from .experience import Experience
from .questions import BY_ID
from .models import route
from .reader import STATED, Grammar, own_words, sentences
from .situation import Situation, amended, follows, told, unlike
from .reality import Reality
from .shared import AUTHORITY, DIRECT, FOUND, IMPLIED, OBJECTIVE, PERMANENT, PROJECT, USUAL, Picture
from .store import OWNER, UNSURE, Refused, Setup, said, text as checked
from .tasks import barred, halt, split
from .terms import picture_text
from .words import content
from . import work

MATTERS = dict(matters=1.0, often=.3, never=99.0)       # how much more an answer has to save than it costs to give
TROUBLE = dict(choice=.13, scale=.13, date=.1, number=.1, text=.2, many=.35, pick=.35)      # what it costs the user to answer, by kind of question
PART = .2                         # what one result may lose under a likely reading and still count as serving it
QUICK = 2.0                       # a short answer is given again as quickly as a question about it is answered
STAKES = 8                        # how much readier EIC is to ask when a mistake could do harm
CLOSE = .5                        # how close a request comes to a forbidden thing before EIC stops and asks
USED_AFTER = 1                    # days after which EIC asks what happened when the result was used
MOST_ASKED = 2                    # questions about one request that are not about permission or meaning
BAD = ("fail", "neglect", "forget", "lose", "break", "omit", "refuse", "worsen", "miss", "skip", "die", "leak", "crash", "stop", "stumble", "waste")      # kinds of doing that nobody wants
BLANK = "it that this them these those one".split()
CHANGES = ("deadline", "rules", "receiver", "why", "asker")      # what a correction in words can change by itself
SHOWN = ("kind", "outcome", "why", "receiver", "level", "use", "form", "deadline", "rules", "goals", "worst", "proof", "events")


class Mind:
    def __init__(self, eic, base, name="", today=None):
        """eic: the EIC of one project. base: the record that holds what is permanent about the user, for all projects."""
        self.eic, self.today = eic, today or date.today()
        self.setup = Setup(eic.record, Setup(base, name="All work"), name)
        own = base.open("experience")
        self.experience, self.reality = Experience(own, self.today), Reality(own)
        self.readers = [Situation(self.experience.usual)]                       # a stronger reader, such as a language model, is added here

    # ---- requests

    def requests(self):
        return [c for c in self.eic.record.cases() if c.startswith("request:")]

    def case(self, id):
        if id not in self.requests():
            raise Refused("There is no such request.")
        return self.eic.record.open(id)

    def picture(self, id):
        return Picture(self.case(id), self.setup, self.today)

    def hear(self, message, about=None):
        """Take in a message. It starts a request, or changes the one it is about. Returns the id of that request."""
        message, before = checked(message, 20000), self.requests()
        plain = own_words(message)
        state = halt(plain) if about or before else None
        if state:
            self._halt(about or before[-1], message, state)
            return about or before[-1]
        found = [f for r in self.readers for f in self._read(r, plain, before)]
        if barred(plain) and (about or before):
            return self._bar(about or before[-1], message)
        kind = next((f.value for f in found if f.setting == "kind"), "inform")
        about = about or (before[-1] if before else None)
        if about and before and follows(plain) and kind not in ("approve", "correct"):
            kind = "correct"
        if about and (kind in ("correct", "approve") or kind == "inform" and not any(f.setting == "outcome" for f in found)):
            self._change(about, message, plain, kind, found)
            return about
        id = f"request:{len(before) + 1}"
        with self.eic.record.together():
            case = self.eic.record.open(id, message)
            case.learn("messages", [dict(text=message, at=self.today.isoformat(), kind=kind)], "measured", OWNER)
            picture = Picture(case, self.setup, self.today)
            for f in found:
                self._take(picture, f)
            self._work_out(picture, before)
        return id

    def _halt(self, id, message, state):
        """Stop, pause or take up a request. What was made stays, and only what is still to be done waits."""
        case = self.eic.record.open(id)
        with self.eic.record.together():
            case.learn("messages", [*(case.value("messages") or []), dict(text=message, at=self.today.isoformat(), kind="correct")], "measured", OWNER)
            case.set(state)
            if state != "open":
                self._revoke()

    def _bar(self, id, message):
        """The user takes back what EIC may do outside for this request. Words can do that, and they can never give it."""
        case = self.eic.record.open(id)
        with self.eic.record.together():
            case.learn("messages", [*(case.value("messages") or []), dict(text=message, at=self.today.isoformat(), kind="correct")], "measured", OWNER)
            Picture(case, self.setup, self.today).say("act", "nothing", OWNER, DIRECT, message)
            self._revoke()
        return id

    def _revoke(self):
        """End every permission that an earlier yes gave for a live system. A step already taken stays in the record."""
        for r in self.eic.record.db.execute("SELECT id FROM grants WHERE live=1 AND id LIKE 'setup:%'").fetchall():
            self.eic.outside.revoke(r["id"])

    def state(self, id):
        """open, paused or stopped."""
        s = self.case(id).state
        return s if s in ("paused", "stopped") and self._halted(id) else "open"

    def _halted(self, id):
        """Whether the user's own word stopped it. EIC also stops by itself, when its working time is over."""
        texts = [m["text"] for m in self.case(id).value("messages") or []]
        return next((s != "open" for t in reversed(texts) if (s := halt(own_words(t)))), False)

    def _read(self, reader, message, before):
        """What a reader finds. One that breaks or finds things that do not fit leaves the rest untouched."""
        out = []
        for f in reader.read(message, before, self.today):
            if f.setting not in AUTHORITY and f.setting in BY_ID:
                out.append((reader.name, f))
        return [_Read(name, f) for name, f in out]

    def _take(self, picture, f):
        try:
            picture.say(f.setting, f.value, USUAL if f.usual else "reader:" + f.reader, STATED if f.how == "stated" else IMPLIED, f.basis,
                        1.0 if f.value == f.basis else self.experience.trust(f.rule, f.chance), rule=f.rule)       # the user's own words are not a guess
        except Refused:
            pass                                          # a reader's finding that is not a possible answer is not one

    def _change(self, id, message, plain, kind, found):
        case, was = self.eic.record.open(id), self._made(id)
        with self.eic.record.together():
            case.learn("messages", [*(case.value("messages") or []), dict(text=message, at=self.today.isoformat(), kind=kind)], "measured", OWNER)
            picture, taken = Picture(case, self.setup, self.today), 0
            if kind != "approve":
                held = {k: e.value for k, e in picture.held().items()}
                new = [_Read("grammar", f) for f in amended(plain, held, self.today)]
                named = {f.setting for f in new}
                for f in [f for f in found if f.setting not in named] + new:
                    if f.setting in CHANGES or f in new or f.how == "stated" and f.setting not in ("kind", "want", "outcome"):
                        if f.setting == "rules":
                            f = f.with_value([*(r for r in picture.value("rules") or [] if r not in f.value), *f.value][-20:])
                        self._take(picture, f)
                        taken += 1
            if kind == "correct" and not taken:
                rest = re.sub(r"^(?:no|actually|sorry|instead|rather|correction|i meant)[,: ]+", "", plain.strip(), flags=re.I).strip(" .!")
                order = next((f for f in self._read(Grammar(), rest[:1].upper() + rest[1:] + ".", []) if f.setting == "kind" and f.value == "instruct"), None)
                if order or re.match(r"(?:don't|do not|never|must|only|without)\b", rest, re.I):
                    picture.say("rules", [*(picture.value("rules") or []), dict(text=rest, strength="never")][-20:], "reader:grammar", "stated", message,
                                self.experience.trust("a correction as a rule"), rule="a correction as a rule")
                else:
                    case.learn("unclear", message, "measured", "reader")
            self._work_out(picture, [])
            self._reopen(id, was)

    def _made(self, id):
        """What the understanding leads to now: the settings that count, the parts of the result, and what is asked of it."""
        picture, _, rehearsal = self._parts(id)
        return dict(settings={k: e.value for k, e in picture.held().items()}, parts={p["id"]: p["part"] for p in rehearsal.parts()}, terms={t["part"] for t in rehearsal.terms()})

    def _reopen(self, id, was):
        """Say what a change touches, and let only that fall: a rehearsed draft no longer counts when what it was held against
        has changed. Finished steps, earlier outcomes and everything else stay."""
        now, case = self._made(id), self.case(id)
        settings = sorted(k for k in {*was["settings"], *now["settings"]} if was["settings"].get(k) != now["settings"].get(k))
        if not settings:
            return
        new, gone = [p for k, p in now["parts"].items() if k not in was["parts"]], [p for k, p in was["parts"].items() if k not in now["parts"]]
        touched = bool(new or gone or was["terms"] != now["terms"] or {"goals", "rules", "why", "done", "want"} & set(settings))
        if touched and case.value("review"):
            case.withdraw("review", "what it was held against has changed")
        case.learn("changed", dict(settings=settings, new=[*new, *sorted(now["terms"] - was["terms"])], gone=[*gone, *sorted(was["terms"] - now["terms"])], touched=touched), "measured", "EIC")

    def _work_out(self, picture, before):
        """What follows from what is known: what the user knows, earlier requests, and what "it" points to."""
        answers, words = picture.answers(), picture.case.words
        expert = answers.get("expert")
        to = answers.get("receiver")
        if isinstance(expert, list) and (to is None or isinstance(to, str) and to.lower() in ("me", "us")):
            lead = max(((belongs(content(words), f), f) for f in expert if isinstance(f, str)), default=(0, ""))
            if lead[0] >= .5:
                picture.say("level", "expert", "understanding", FOUND, f"You know {lead[1]} well", min(.9, .5 + lead[0] * .4), rule="your own field")
        now = {k: e.value for k, e in picture.held().items() if e.how in (DIRECT, STATED) or e.how == IMPLIED and e.by.startswith("reader:")}
        told_apart = unlike(" ".join(m["text"] for m in picture.case.value("messages") or []))
        for id, value, like, old, last in () if told_apart else self.experience.recall(words, picture.case.id, now):
            if id not in AUTHORITY and id in BY_ID and id not in OBJECTIVE:
                picture.say(id, value, "earlier requests", IMPLIED, "You said so for: " + self._title(old), round(like * self.experience.trust("earlier requests"), 3),
                            until=last, rule="earlier requests")
        main = picture.value("want") or ""
        tokens = re.findall(r"[a-z']+", main.lower())
        if before and len(tokens) <= 9 and any(t in BLANK for t in tokens[1:]) and not picture.entries("about"):
            picture.say("about", self._title(before[-1]), "understanding", IMPLIED, "The request before this one", self.experience.trust("what it points to"), rule="what it points to")

        other = route(picture, self._trouble)
        if other and not any(o["id"] == "outcome" for o in picture.offers()):
            picture.say("outcome", other["value"], "understanding", FOUND, other["basis"], self.experience.trust("another route"), rule="another route")

    @staticmethod
    def _trouble(why):
        """What a reason asks for by itself: something is broken, or people do what they should not."""
        found = [r for r in roles(why) if r["does"]]
        if not found:
            return None
        bad = [r for r in found if is_a(r["does"], BAD, "v") >= .4 or r["denied"]]
        return None if not bad else "prevent" if bad[0]["who"] and acts(bad[0]["who"]) else "fix"

    def desk(self, id):
        """The picture of this request as the stages use it, see connect.py."""
        self.case(id)
        return Desk(self, id)

    def _title(self, id):
        words = self.eic.record.open(id).words if id in self.requests() else id
        return sentences(words)[0][:120] if words.strip() else id

    # ---- the user's word

    def correct(self, id, setting, value):
        """The user says what a setting is. Whatever had read it is told whether it was right."""
        picture = self.picture(id)
        if setting not in BY_ID:
            raise Refused("There is no such setting.")
        was = self._made(id)
        if value is None:
            picture.take_back(setting)
        else:
            others = [e for e in picture.entries(setting) if e.by != OWNER]
            picture.say(setting, value, OWNER, DIRECT, "You said so")
            now = picture.best(setting).value
            for e in others:
                if now != UNSURE:
                    self.experience.mark(e.rule, e.value == now)
        if setting == "about" or value is not None:
            picture.case.withdraw("unclear", "answered")
        self._keep(id, picture)
        self._work_out(picture, [])
        self._reopen(id, was)

    def answer(self, id, value):
        """The user's answer to the question that is open. "Not sure" counts as an answer and is not asked again."""
        picture, _, rehearsal = self._parts(id)
        q = self.question(id, picture, rehearsal)
        if not q:
            raise Refused("There is no open question.")
        self.correct(id, q["setting"], value)
        picture.case.learn("answered", [*(picture.case.value("answered") or []), q["setting"]], "measured", OWNER)

    def confirm(self, id):
        """The user says the whole reading is right."""
        picture = self.picture(id)
        for k, e in picture.held().items():
            if e.how in ("stated", FOUND, IMPLIED):
                self.experience.mark(e.rule, True)
                if k in BY_ID:
                    picture.say(k, e.value, OWNER, DIRECT, "You confirmed it")
        for d in self.view(id)["reality"]["looked"]:
            self.reality.mark(d["name"], True)
        self._keep(id, picture)

    def _keep(self, id, picture):
        said = {k: e.value for k, e in picture.held().items() if e.how == DIRECT and e.value != UNSURE and k in BY_ID and k not in AUTHORITY}
        lasting = picture.value("memory") != "no"
        self.experience.remember(id, picture.case.words, said if lasting else {}, picture.value("outcome"))
        for k, v, n in self.experience.lasting(self.setup.base.own()):
            try:
                self.setup.base.propose(k, v, f"You gave this answer in {n} requests", "experience")
            except Refused:
                pass

    def dimension(self, id, name, matters=True):
        """The user adds a dimension that matters, or says that one does not."""
        name = checked(name, 60)
        if matters:
            name = self.reality.add(name, self.case(id).words, "you", "Added by you")["name"]
        elif name not in {d["name"] for d in self.reality.dimensions()}:
            raise Refused("There is no such dimension.")
        case = self.case(id)
        kept, removed = set(case.value("kept dimensions") or []), set(case.value("removed dimensions") or [])
        (kept if matters else removed).add(name)
        (removed if matters else kept).discard(name)
        case.learn("kept dimensions", sorted(kept), "measured", OWNER)
        case.learn("removed dimensions", sorted(removed), "measured", OWNER)
        self.reality.mark(name, matters)

    # ---- reading it back

    def _parts(self, id):
        picture = self.picture(id)
        case, texts = picture.case, [picture.case.words]
        texts += [r["text"] for k in ("goals", "rules") for r in _rows(picture.value(k))]
        texts += [v for k in ("why", "threat", "wrong") if isinstance(v := picture.value(k), str)]
        texts += picture_text(picture)
        reality = self.reality.assess(" ".join(texts), case.value("kept dimensions") or (), case.value("removed dimensions") or ())
        return picture, reality, Rehearsal(picture, self.reality.raised(reality["looked"]), self.experience)

    def question(self, id, picture, rehearsal):
        """The one question worth asking now, or None. Everything else is carried on with and shown as assumed."""
        def ask(setting, why, saves=1.0):
            return dict(setting=setting, ask=BY_ID[setting].ask, why=why, saves=saves)
        if self.state(id) != "open":
            return None                                      # nobody is asked about work that rests
        if picture.case.value("unclear"):
            return ask("about", "EIC cannot tell what your last message changes.")
        for c in self._clashes(picture):
            if c["blocks"]:
                return ask(c["ids"][0], c["says"])
        conflicts = [k for k in picture.held() if picture.status(k) == "conflict" and (k not in rehearsal.chances or rehearsal.apart(k, picture.entries(k)) > PART)]
        if conflicts and conflicts[0] in BY_ID:
            return ask(conflicts[0], "Two readings of your words disagree.")
        tokens = re.findall(r"[a-z']+", str(picture.value("want") or "").lower())
        if len(tokens) <= 5 and any(t in BLANK for t in tokens) and len(sentences(picture.case.words)) == 1 and not picture.entries("about"):
            return ask("about", "Nothing so far says what this refers to.")
        limit = MATTERS.get(picture.value("asking"), MATTERS["matters"]) / (1 + STAKES * rehearsal.harm()) * (QUICK if picture.value("outcome") == "answer" else 1)
        answered = picture.case.value("answered") or []
        if len(answered) >= MOST_ASKED and picture.value("asking") != "often":
            return None
        gain = [(saves - limit * TROUBLE[BY_ID[k].kind], saves, k) for saves, k, worst in rehearsal.worth_asking() if worst > (0 if picture.value("asking") == "often" else PART)      # who asked to be asked often is
                and not ((e := picture.best(k)) and e.how in (DIRECT, STATED, PROJECT, PERMANENT))]
        best = max(gain, default=(0, 0, ""))
        return ask(best[2], "The likely answers lead to results that do not fit each other.", best[1]) if best[0] > 0 else None

    def _clashes(self, picture):
        """Answers that do not fit together, and a request that comes close to something the user forbade."""
        found = self.setup.clashes(self.today, picture.answers())
        for r in picture.value("forbid") or []:
            if covers(picture.case.words, r["text"]) >= CLOSE:
                found.append(dict(says=f"This may be something you told EIC never to do: {r['text']}", ids=["forbid"], blocks="act"))
        return found

    def view(self, id):
        """Everything the Understanding panel shows, and what a stage or another model is handed."""
        picture, reality, rehearsal = self._parts(id)
        held, answers = picture.held(), picture.answers()
        parts = rehearsal.parts()
        entries = [dict(id=k, name=BY_ID[k].short if k in BY_ID else k, says=picture.words(e), value=e.value, how=e.how, by=e.by, basis=e.basis,
                        confidence=e.confidence, applies=e.applies, until=e.until, others=[dict(says=picture.words(o), by=o.by, how=o.how) for o in picture.entries(k)[1:]])
                   for k, e in held.items() if e.value != UNSURE]
        known = {e["id"] for e in entries}
        assumed = []
        for k in ("receiver", "level", "use", "worst", "proof", "operator", "lasts", "language"):
            value, chance = rehearsal.guess(k)
            if k not in known and value is not None:
                says = ("Someone else" if value == "other" else "You") if k == "receiver" else ("The language of your request" if value == "same" else "Another language") if k == "language" else said(BY_ID[k], value)
                assumed.append(dict(id=k, name=BY_ID[k].short, value=value, says=says, chance=chance))
        order = {q: i for i, q in enumerate([*SHOWN, *(k for k in BY_ID if k not in SHOWN)])}
        entries.sort(key=lambda e: order.get(e["id"], 999))
        return dict(id=id, title=self._title(id), messages=picture.case.value("messages") or [], revision=picture.case.rev, understood=entries,
                    unknown=[k for k in SHOWN if k not in answers or answers[k] == UNSURE], reality=reality,
                    rehearsal=dict(rehearsal.run(), **compare(rehearsal)), state=self.state(id), changed=picture.case.value("changed"), tasks=self.tasks(id, picture), chart=inspect(picture, rehearsal, PART),
                    parts=parts, considered=rehearsal.considered(), assumed=assumed, terms=[dict(t, name=BY_ID[t["setting"]].short) for t in rehearsal.terms()], challenges=[self._challenge(c) for c in rehearsal.challenges], roles=roles(" ".join(own_words(m["text"]) for m in picture.case.value("messages") or [])), question=self.question(id, picture, rehearsal),
                    rules=picture.rules(), clashes=self._clashes(picture), offers=[dict(o, says=said(BY_ID[o["id"]], o["value"]) if o["id"] in BY_ID else str(o["value"])) for o in picture.offers()], outcome=picture.case.value("outcome"), believed=picture.case.value("believed cause"),
                    review=picture.case.value("review"))

    def tasks(self, id, picture=None):
        """The request as connected tasks, and what all of them share. One task alone is the request itself."""
        picture = picture or self.picture(id)
        found = split(own_words(picture.case.words))
        shared = [r["text"] for r in picture.rules() if r["applies"] == "this request"]
        due = picture.best("deadline")
        return dict(tasks=found if len(found) > 1 else [], shared=[*shared, *(["Needed by " + picture.words(due)] if due and due.value != UNSURE else [])])

    @staticmethod
    def _challenge(c):
        q = BY_ID[c["setting"]]
        return dict(c, name=q.short, held=said(q, c["held"]) if q.kind != "text" else str(c["held"]), says=said(q, c["says"]) if c["says"] is not None else "")

    def order(self, id):
        """Every part the result could be given, the most needed first."""
        return [n.id for _, _, n in self._parts(id)[2].ranked()]

    def brief(self, id):
        """The understanding as plain text, ready to hand to a person or another model."""
        v, picture = self.view(id), self.picture(id)
        out = ["# " + v["title"], "", "## The request, word for word", *("> " + m["text"].replace("\n", "\n> ") for m in v["messages"]), "", "## What EIC understands"]
        for e in v["understood"]:
            sure = "" if e["how"] in (DIRECT, PROJECT, PERMANENT) else " (read from the words)" if e["how"] == "stated" else f" (assumed, about {e['confidence']:.0%} sure)"
            out.append(f"- {e['name']}: " + e["says"].replace("\n", "; ") + sure)
        never = [r["text"] for r in picture.rules() if r["applies"] != "this request"]
        out += ["", "## Always holds", *("- " + r for r in never)] if never else []
        out += ["", "## Not known", *(f"- {BY_ID[k].short}" for k in v["unknown"])] if v["unknown"] else []
        out += ["", "## What the result has to have", *(f"- {p['part']}. Without it: {p['risk'][0].lower()}{p['risk'][1:]}." for p in v["parts"])]
        out += ["", "## What your answers ask of it", *(f"- {t['part']}" for t in v["terms"])] if v["terms"] else []
        if v["tasks"]["tasks"]:
            out[out.index("## What EIC understands") - 1:out.index("## What EIC understands") - 1] = ["", "## The tasks in it", *(
                f"{t['id']}. {t['do']}" + (f" (after {', '.join(map(str, t['needs']))})" if t["needs"] else "") for t in v["tasks"]["tasks"]), *("For all of them: " + s for s in v["tasks"]["shared"])]
        out += ["", "## Sides of reality to look at", *(f"- {d['name']}: {d['considers']}" for d in v["reality"]["looked"])]
        out += ["", "Nothing here gives permission to act outside this request."]
        return "\n".join(out) + "\n"

    # ---- EIC's own work on it

    def work(self, id, ledger):
        """Let EIC work on the attached system for this request. Only what was said counts here, nothing assumed."""
        picture = self.picture(id)
        if self.state(id) != "open":
            raise Refused("You stopped or paused this request. Say \"go on\" first.")
        if any(c["blocks"] == "act" and c["ids"] == ["forbid"] for c in self._clashes(picture)):
            raise Refused("This comes close to something you told EIC never to do. Change the request or that rule first.")
        return work.begin(self.eic, self.setup, ledger, self.today, picture.sure(), id, self.brief(id))

    def report(self, id):
        return work.report(self.eic, self.setup, self.picture(id).sure(), id)

    def accept(self, id, yes):
        return work.accept(self.eic, self.setup, yes, self.picture(id).sure(), id)

    def allow(self, id, moves, approved=False):
        if self.state(id) != "open":
            raise Refused("You stopped or paused this request. Say \"go on\" first.")
        return work.allow(self.eic, self.setup, moves, approved, self.picture(id).sure())

    # ---- before and after delivery

    def rehearse(self, id, draft):
        """Rehearse a written draft against this request."""
        _, _, rehearsal = self._parts(id)
        found = review(rehearsal, checked(draft, 200000))
        self.case(id).learn("review", found, "simulated", "rehearsal")
        return found

    def spare(self, id, need):
        """The user says that a part the result was given is not needed. It weighs less from now on."""
        if need not in {n.id for n in self._parts(id)[2].needs}:
            raise Refused("There is no such part.")
        self.experience.spared(need)

    def waiting(self):
        """Requests whose result may have been used by now and of which EIC never heard how it went, the oldest first."""
        out = []
        for id in self.requests():
            case = self.eic.record.open(id)
            messages = case.value("messages") or []
            if messages and not case.value("outcome") and self.state(id) != "stopped" and (self.today - date.fromisoformat(messages[-1]["at"])).days >= USED_AFTER:
                out.append(id)
        return out

    def outcome(self, id, worked, note="", need="", think=""):
        """What happened when the result was used. The user is EIC's senses there, so three things are kept apart:
        note, what they saw; need, the part they believe was missing; think, why they believe it happened.
        What was seen teaches at full weight. A belief that nothing seen speaks for counts a little, and is never made into
        a fact. Where what was seen points to another part than the one believed, both are kept and the other is shown."""
        if worked not in ("yes", "partly", "no"):
            raise Refused("Say yes, partly or no.")
        picture, reality, rehearsal = self._parts(id)
        if need and need not in {n.id for n in rehearsal.needs}:
            raise Refused("There is no such part.")
        note, think = checked(note, 1000) if note else "", checked(think, 1000) if think else ""
        seen = self._seen(note, rehearsal) if note and worked != "yes" else ""
        rival = seen if need and seen and seen != need else ""
        picture.case.learn("outcome", dict(worked=worked, note=note, need=need, rival=rival), "measured", OWNER)
        if think:
            picture.case.learn("believed cause", think, "proposed", OWNER)
        self.experience.outcome(picture.case.words, worked == "yes", seen, note)
        if need and need != seen:
            self.experience.believed(need)
        for d in reality["looked"]:
            self.reality.mark(d["name"], True) if worked == "yes" and d["kept"] else None
        return self.reality.discover(note) if note and worked != "yes" and not seen else None

    @staticmethod
    def _seen(note, rehearsal):
        """The part that what the user saw speaks for, or nothing when it speaks for none clearly."""
        known = {n.id for n in rehearsal.needs}
        return next((x for x in told(note) if x in known), "")


class _Read:
    """A finding with the reader that made it."""

    def __init__(self, reader, found, value=None):
        self.reader, self.found = reader, found
        self.setting, self.how, self.rule, self.basis, self.chance = found.setting, found.how, found.rule, found.basis, found.chance
        self.usual = getattr(found, "usual", False)
        self.value = found.value if value is None else value

    def with_value(self, value):
        return _Read(self.reader, self.found, value)

