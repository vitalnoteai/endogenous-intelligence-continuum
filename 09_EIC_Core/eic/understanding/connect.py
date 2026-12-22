"""The shared picture as each stage meets it. A stage gets what it needs in plain data and has one way to give back.

    desk = mind.desk(id)
    desk.missing()      stage 03: what is not known, what knowing it would save, and how far a guess goes today
    desk.found(...)     stage 03: a fact from a file or a source, with where it comes from
    desk.bind(said)     stage 04: possible BCSO classes with their odds, "none of them" included. Never a fact
    desk.gap()          stage 05: how things are, how they should be, and what lies between, for each goal
    desk.purpose()      stage 06: what an ability made for this request has to be good for
    desk.shape()        stage 10: what the result has to contain, for whom, and what it must respect
    desk.held(draft)    stage 10: what a result still lacks

Everything is read afresh at each call. `desk.changed(revision)` says what is new since a stage last looked. The independent
evaluator and the free ways of the search do not use this.
"""
import re

from .application import _rows, review
from .clauses import acts, roles
from .questions import BY_ID
from .shared import FOUND, IMPLIED, OBJECTIVE
from .store import Refused, UNSURE

EVEN = 1e-6


class Desk:
    def __init__(self, mind, id):
        self.mind, self.id = mind, id

    def _now(self):
        return self.mind._parts(self.id)

    def changed(self, revision):
        return self.mind.picture(self.id).since(revision)

    # ---- stage 03

    def missing(self):
        """The settings that are open, the ones worth the most first."""
        picture, _, rehearsal = self._now()
        held, out = picture.held(), []
        for saves, id, _ in rehearsal.worth_asking():
            e = held.get(id)
            if e and e.how not in (IMPLIED, FOUND) or saves <= EVEN:
                continue
            guess = rehearsal.guess(id)
            out.append(dict(setting=id, ask=BY_ID[id].ask, saves=saves, guess=guess[0], chance=guess[1], options=[o[0] for o in BY_ID[id].options or () if isinstance(o, tuple)]))
        return out

    def found(self, setting, value, source, confidence, until=None):
        """A fact that was looked up. source: where it can be checked. The user's words and settings stand above it."""
        if not str(source).strip():
            raise Refused("Say where it was found.")
        if setting in OBJECTIVE:
            raise Refused("What the user wants is not looked up.")
        return self.mind.picture(self.id).say(setting, value, "stage 03", FOUND, str(source)[:300], confidence, until, rule="found by looking")

    # ---- stage 04

    def bind(self, said):
        """Keep the possible classes of each part, as binding.py's said() gives them. They are odds and stay odds."""
        for part, row in said["parts"].items():
            total = sum(c["odds"] for c in row["candidates"]) + row["none"] + row["others"]
            if abs(total - 1) > .02:
                raise Refused(f"The odds of {part} do not add up to 1.")
        self.mind.case(self.id).learn("possible classes", said, "proposed", "stage 04")

    def classes(self):
        """part -> possible classes with their odds, and the odds that none fits. Empty while nothing was matched."""
        said = self.mind.case(self.id).value("possible classes")
        return said["parts"] if said else {}

    # ---- stage 05

    def gap(self):
        """What is, what should be, and what stands between. Only what the user or a source said counts as how things are."""
        picture, _, rehearsal = self._now()
        sure, story = picture.sure(), " ".join(m["text"] for m in picture.case.value("messages") or [])
        now = [r for r in roles(". ".join(str(sure[k]) for k in ("why", "wrong", "now") if isinstance(sure.get(k), str)) or "")]
        goals = _rows(sure.get("goals")) or ([dict(text=sure["want"], weight="must")] if isinstance(sure.get("want"), str) else [])
        return dict(now=[dict(r, by_person=acts(r["who"]) if r["who"] else None) for r in now], wanted=goals, outcome=picture.value("outcome"),
                    done=_rows(sure.get("done")), threat=sure.get("threat"), between=[p["risk"] for p in rehearsal.parts()],
                    said_now=bool(now), who_does_what=roles(story))

    # ---- stage 06

    def purpose(self):
        """What an ability is for, and how it will be judged: by the use of the result, and not by the ability."""
        picture, _, rehearsal = self._now()
        return dict(want=picture.value("want") or picture.case.words, why=picture.value("why"), outcome=picture.value("outcome"), rules=picture.rules(),
                    must_hold=[p["part"] for p in rehearsal.parts()], holds_now=rehearsal.run(has=())["holds"], unknown=[m["setting"] for m in self.missing()])

    # ---- stage 10

    def shape(self):
        """What the result has to be like. `said` marks what the user said, so that a guess can be told from an order."""
        picture, _, rehearsal = self._now()
        about = {k: dict(value=e.value, says=picture.words(e), said=e.how not in (IMPLIED, FOUND), chance=e.confidence)
                 for k, e in picture.held().items() if k in ("outcome", "form", "receiver", "level", "use", "language", "operator", "lasts", "deadline", "access", "fits", "detail", "words", "tone")
                 and e.value != UNSURE}
        return dict(contains=rehearsal.parts(), terms=rehearsal.terms(), about=about, goals=_rows(picture.value("goals")), rules=picture.rules(), done=_rows(picture.value("done")), why=picture.value("why"))

    def held(self, draft):
        """What a result in words still lacks, each with the reason. An empty list is no proof that its content is right."""
        if not re.search(r"\w", draft):
            raise Refused("There is nothing in it.")
        return review(self._now()[2], draft)["back"]
