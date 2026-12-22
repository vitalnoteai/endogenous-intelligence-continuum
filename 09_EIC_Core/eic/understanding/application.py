"""How the result will meet reality, rehearsed before it is made and again before it is delivered.

The rehearsal follows nine steps, from the user receiving the result to whether the purpose is served. At each step
something may be needed of the result. Whether it is needed depends on settings that are often uncertain, so every need
has a chance and a cost of being missed. Three things follow from the same numbers:
- the result gets a part when leaving it out costs more, on average, than putting it in;
- a question is asked only when the likely answers lead to results that do not fit each other. Where one result serves them all,
  EIC carries on;
- the steps where most is still at risk are the ones to go back to.

The needs, their costs and the starting chances are the engineer's, listed in `NEEDS` and `USUAL` with their reasons.
Outcomes move both, and an outcome that no need covers becomes a new need (see experience.py).
"""
from dataclasses import dataclass
from itertools import product
import re

from .knowledge import leads
from .questions import BY_ID
from .reader import named
from .models import challenges, doubted
from .shared import DIRECT, PERMANENT, STATED
from .situation import released
from .store import UNSURE
from .terms import leanings, terms
from .words import TOKEN, common, content, base, meaning, near

STEPS = ("The result arrives", "It is understood", "It is applied", "The surroundings respond", "It meets what it depends on", "Something goes wrong",
         "Reality changes", "The purpose is served", "Another way might do better")
SURE = 0.97


@dataclass(frozen=True)
class Need:
    id: str
    step: int                     # 1 to 9
    part: str                     # what the result then has to have
    risk: str                     # what happens without it
    on: tuple                     # the settings it depends on
    cost: object                  # (values) -> 0 to 1: what it costs when the part is missing
    signs: str = ""               # a pattern that shows a written draft has it
    price: float = 0.06           # what the part itself costs: more to read, build, wait for and keep up
    runs: bool = False            # it matters only for a result that is put to work, not for one that is read once


def _any(v, *names):
    return any(n in names for n in (v if isinstance(v, (list, tuple, set, frozenset)) else [v]) if isinstance(n, str))


def _event(name, part, risk, step, cost, signs, price=0.15):
    return Need(name, step, part, risk, ("event:" + name,), lambda v: cost if v["event:" + name] else 0, signs, price, True)


HABITS = ("proof", "tools", "risk")      # permanent settings that say how the user works, not what every small request needs


HARM = dict(injury=1.0, many=1.0, loss=.6, waste=.1, little=0)
NEEDS = (
    Need("everyday words", 2, "Everyday words, with every special term explained", "They cannot follow it", ("level",),
         lambda v: dict(new=.8, some=.1, expert=0)[v["level"]], r"\b(that is|which means|in other words|meaning)\b", price=0.15),
    Need("expert detail", 2, "The exact terms and the detail of the field", "It says less than they already know", ("level", "use"),
         lambda v: dict(new=0, some=.1, expert=.6)[v["level"]] * (1 if _any(v["use"], "act", "build", "decide", "publish") else .4), r"\d", price=0.12),
    Need("ready to use", 3, "Everything needed to use it without coming back to EIC", "Whoever uses it is stuck at the first missing piece", ("use",),
         lambda v: dict(act=.7, build=.8, give=.6, decide=.3, convince=.2, publish=.3, know=.05).get(v["use"], .3), r"(?m)^\s*(?:\d+[.)]|[-*]) ", price=0.15),
    Need("stands alone", 1, "The background, since the receiver was not part of this conversation", "The receiver does not know what it is about", ("receiver",),
         lambda v: .5 if v["receiver"] == "other" else 0, r"\b(background|context|because|about)\b", price=0.05),
    Need("instructions", 3, "Instructions for the person who runs it", "It works, but nobody knows how to run it", ("operator", "use"),
         lambda v: dict(expert=.05, trained=.4, anyone=.7, itself=.1)[v["operator"]] * (1 if _any(v["use"], "act", "build", "give") else .1),
         r"\b(step|first|then|how to|press|open)\b", price=0.12, runs=True),
    Need("language", 1, "The language they read", "They cannot read it", ("language",), lambda v: 1.0 if v["language"] == "other" else 0, price=0.5),
    Need("access", 1, "A form that works for the needs you named", "Some of them cannot use it", ("access",), lambda v: .8 if v["access"] else 0, price=0.15),
    _event("offline", "A way to work without a connection", "It stops when the connection drops", 4, .6, r"\b(offline|no connection|without (?:internet|a connection|network))\b"),
    _event("mistakes", "A check that catches the likely human mistakes", "One slip spoils it", 4, .4, r"\b(double-check|confirm|check|undo|warn)\w*\b"),
    _event("rush", "Room for many users at once", "It fails when it is needed most", 4, .5, r"\b(at once|peak|load|capacity|queue)\b"),
    _event("weather", "A plan for bad weather or a disaster", "The surroundings break it", 4, .4, r"\b(weather|storm|flood|heat|cold|disaster|rain)\b"),
    _event("copies", "Rules for copied and restored data", "An old copy brings back what was changed", 5, .5, r"\b(backup|restor|copy|copies|version)\w*\b"),
    _event("late", "What to do when information is late or wrong", "It acts on something that is no longer true", 5, .4, r"\b(late|delay|outdated|stale|verify|up to date)\w*\b"),
    _event("shortage", "A version for when money, staff or supplies run short", "It cannot be kept going", 5, .4, r"\b(shortage|budget|spare|reserve|substitut)\w*\b"),
    Need("connections", 5, "How it connects to what is already in use", "It works alone and fits nothing", ("tools",),
         lambda v: .5 if v["tools"] else 0, r"\b(connect|import|export|compatib|integrat|works with)\w*\b", price=0.1, runs=True),
    _event("halfway", "A way to pick up after it stopped halfway", "It is left half done and nobody knows where", 6, .5, r"\b(resume|restart|half|interrupt|roll ?back)\w*\b"),
    _event("parts", "What to do when a part fails", "One broken part stops everything", 6, .5, r"\b(fail|spare|replace|backup|redundan)\w*\b"),
    _event("attack", "Protection against misuse", "Someone uses it against you", 6, .7, r"\b(secur|encrypt|permission|password|misuse|access)\w*\b"),
    Need("safe fallback", 6, "A safe thing to do when it goes wrong", "A failure turns into harm", ("worst",), lambda v: HARM[v["worst"]] * .8,
         r"\b(if (?:it|this|that|anything) (?:fails|goes wrong|stops)|in case|fallback|emergency|stop and)\b", price=0.08, runs=True),
    Need("second look", 6, "A person's yes before it is used", "A mistake reaches people unseen", ("worst",), lambda v: HARM[v["worst"]] * .7,
         r"\b(approv|sign off|review|a second person|confirm with)\w*\b", price=0.1),
    Need("sources", 8, "Where each claim comes from", "Nobody can check it", ("proof", "use"),
         lambda v: max(dict(none=0, sources=.6, tested=.4, repeat=.6)[v["proof"]], .4 if _any(v["use"], "publish", "convince") else .3 if _any(v["use"], "decide") else 0),
         r"https?://|\b(source|according to|reference|study)\w*\b", price=0.1),
    Need("trial", 7, "A trial on a real case, with what came out", "It is right on paper and fails in use", ("proof", "worst", "lasts"),
         lambda v: max(dict(none=0, sources=0, tested=.7, repeat=.7)[v["proof"]], HARM[v["worst"]] * .5, 0 if v["lasts"] in ("once", "weeks") else .35), r"\b(test|tried|trial|measured|result)\w*\b", price=0.2, runs=True),
    Need("recipe", 7, "Everything another person needs to repeat it", "Others cannot confirm it", ("proof",), lambda v: .7 if v["proof"] == "repeat" else 0,
         r"\b(method|settings|version|data used|repeat)\w*\b", price=0.25),
    Need("upkeep", 7, "Who keeps it working, and how", "It fades after the first months", ("lasts",),
         lambda v: dict(once=0, weeks=.05, years=.5, decades=.6, centuries=.7)[v["lasts"]], r"\b(maintain|maintenance|upkeep|every (?:week|month|year)|update)\w*\b", price=0.1, runs=True),
)
EITHER = (("everyday words", "expert detail"),)      # one text cannot be both
# Starting chances where nothing is known. They say "could be anything" more than they say something is likely; outcomes move them.
USUAL = dict(level=dict(new=.2, some=.55, expert=.25), use=dict(act=.35, build=.1, give=.15, decide=.15, convince=.05, publish=.05, know=.15),
             operator=dict(expert=.25, trained=.4, anyone=.25, itself=.1), worst=dict(little=.35, waste=.45, loss=.12, injury=.06, many=.02),
             proof=dict(none=.75, sources=.15, tested=.07, repeat=.03), lasts=dict(once=.45, weeks=.25, years=.25, decades=.04, centuries=.01),
             receiver=dict(me=.75, other=.25), language=dict(same=.97, other=.03), access={False: .85, True: .15}, tools={False: .85, True: .15})
READ = frozenset("answer explain decide predict discover agree".split())      # outcomes that are read, not put to work
GUESS = "Not known, so EIC plays it safe"
MAYBE = 0.4                       # that a thing to make is a text, picture or idea, when nothing says what it is
STILL = .15                       # how much a need of working results counts for one that is only read
USE = dict(answer=dict(know=.6, act=.2, decide=.2), explain=dict(know=.6, give=.2, act=.2), decide=dict(decide=.8, act=.2), predict=dict(decide=.6, act=.2, know=.2),
           discover=dict(know=.5, publish=.2, build=.2, decide=.1), learn=dict(act=.7, give=.3), agree=dict(act=.7, decide=.3),
           run=dict(act=1.0), fix=dict(act=1.0), improve=dict(act=.8, build=.2),
           invent=dict(act=.4, build=.4, publish=.2))      # what a result of each sort is usually used for
EVENT = .12                       # that any one event will happen in use, before anything points to it
CROWD = 0.6                       # how much dearer each part gets with every part already in: a receiver has only so much attention
NAMED = 1.5                       # how much more an event counts that the user names: people name what has already cost them something
ASK = dict(level="level", use="use", operator="operator", worst="worst", proof="proof", lasts="lasts", receiver="receiver", access="access", tools="fits",
           language="language")

LIKELY = 0.2                      # an answer less likely than this is not planned for when EIC asks itself whether two readings part


def suits(picture, serious=0.0):
    """How far the user's habits of work belong to this request, 0 to 1: it lies in their field, or a mistake would cost.
    A physician who wants proof repeated by others does not want that for a dinner idea."""
    known, words = [picture.value(k) for k in ("role", "duties", "workplace", "expert", "know", "asker", "field")], content(picture.case.words)
    fields = [f for k in known if k for f in (k if isinstance(k, list) else [k]) if isinstance(f, str)]
    if not fields:
        return 1.0                                          # nothing says where the habit belongs, so it holds
    return max(serious, min(1.0, max(0.0, max(belongs(words, f) for f in fields))))


def belongs(words, field):
    """How far a request lies in a field, by its three words that point there most."""
    top = leads(words, field)[:3]
    return max((near(meaning(words), meaning(field)) - .1) / .3, (sum(x for x, _ in top) / max(1, len(top)) - 1) / .8)


def _spread(id, picture, raised, fit=1.0, experience=None, doubt=1.0):
    """How likely each value of a setting is, given what is known: a value -> chance table."""
    if id.startswith("event:"):
        name, e = id[6:], picture.best("events")
        if e and e.value != UNSURE and e.confidence >= SURE:
            yes = float(_any(e.value, name))
        else:
            yes = max(EVENT, .5 * raised.get("events", {}).get(name, 0))
            if e and _any(e.value, name):
                yes = max(yes, e.confidence, .9 if e.how == STATED else 0)
        return {True: yes, False: 1 - yes}
    usual = dict(experience.start(id, USUAL[id]) if experience else USUAL[id])
    wanted = picture.best("outcome")
    if id == "use" and wanted and isinstance(wanted.value, str) and wanted.value in USE:
        usual = {k: .3 * x + .7 * USE[wanted.value].get(k, 0) for k, x in usual.items()}
    for value, more in raised.get(id, {}).items():         # half of the likely share moves to what a dimension points to
        if value in usual:
            usual = {k: x * (1 - .5 * more) + (.5 * more if k == value else 0) for k, x in usual.items()}
    e = picture.best(id) or (picture.best("fits") if id == "tools" else None)
    if e is None or e.value == UNSURE:
        return usual
    v, sure = e.value, doubt * e.confidence * (fit if id in HABITS and e.how == PERMANENT else 1.0)
    if id == "receiver":
        v = "me" if isinstance(v, str) and v.lower() in ("me", "myself", "us") else "other"
    elif id == "language":
        v = "same" if isinstance(v, str) and v.lower().startswith("en") else "other"
    elif id in ("access", "tools"):
        v = bool(v)
    if v not in usual:                                      # "something else": known, but not to this table
        return usual
    return {k: (sure if k == v else 0) + (1 - sure) * x for k, x in usual.items()}


class Rehearsal:
    def __init__(self, picture, raised=None, experience=None):
        """raised: what the dimensions of reality make more likely. experience: what earlier outcomes showed."""
        self.picture, self.raised, self.experience = picture, raised or {}, experience
        self.needs = [*NEEDS, *(experience.needs(picture) if experience else ())]
        leant, self.weights = leanings(picture)
        leant["events"] = {k: 2 * x for k, x in leant.get("events", {}).items()}      # the user said where it is used, so this is no mere hint
        self.raised = {k: {**self.raised.get(k, {}), **{v: max(x, self.raised.get(k, {}).get(v, 0)) for v, x in leant.get(k, {}).items()}} for k in {*self.raised, *leant}}
        self.challenges = challenges(picture, self.raised)
        doubt = doubted(self.challenges)
        self.crowd = experience.crowd(CROWD) if experience else CROWD
        self.crowd *= self.weights.get("crowd", 1.0)
        worst = _spread("worst", picture, self.raised, 1.0, experience, doubt.get("worst", 1.0))
        self.fit = suits(picture, max(0.0, sum(worst[k] - USUAL["worst"][k] for k in ("loss", "injury", "many"))))
        self.chances = {s: _spread(s, picture, self.raised, self.fit, experience, doubt.get(s, 1.0)) for n in self.needs for s in n.on}
        wanted = picture.best("outcome")
        form = picture.best("form")
        read = wanted.confidence if wanted and isinstance(wanted.value, str) and wanted.value in READ else \
            form.confidence if form and isinstance(form.value, list) and set(map(str, form.value)) <= {"document", "media", "theory"} else 0.0
        self.open_form = bool(form is None and wanted and isinstance(wanted.value, str) and wanted.value in ("make", "invent", "improve")
                              and (named(str(picture.value("want") or "")) or ("",))[0] != "artifact")
        read = MAYBE if self.open_form else read
        self.works = 1 - read * (1 - STILL)                  # how far the result is something that is put to work
        risk = picture.best("risk")
        dare = dict(enumerate((.4, .7, 1, 1.6, 2.5), 1)).get(picture.value("risk"), 1)      # how much risk the user accepts
        told = " ".join(m["text"] for m in picture.case.value("messages") or [])
        self.free = " ".join(released(told))                 # what the user says is not needed
        self.dare = dare ** (self.fit if risk and risk.how == PERMANENT else 1)

    def _price(self, need):
        return need.price * self.dare

    def _cost(self, need, known=None, works=None, plain=()):
        """What leaving the part out costs on average, with some settings taken as known, or (plain) as they usually are."""
        spreads = [{(known or {}).get(s): 1.0} if s in (known or {}) else USUAL[s] if s in plain else self.chances[s] for s in need.on]
        total = sum(_product(p for _, p in combo) * need.cost(dict(zip(need.on, (v for v, _ in combo)))) for combo in product(*(s.items() for s in spreads)))
        total *= (self.works if works is None else works) if need.runs else 1
        named = self.picture.best("events") if need.on and need.on[0].startswith("event:") else None
        if named and named.how in (DIRECT, STATED) and _any(named.value, need.id):
            total = min(.95, total * NAMED)
        total *= self.weights.get(need.id, 1.0)
        return min(1.0, total * (self.experience.factor(need.id) if self.experience else 1))

    def ranked(self):
        """Every need as (how much more it costs to leave out than to put in, cost, need), dearest first. Of two that rule
        each other out, only the dearer one."""
        found = [(0.0 if self.free and n.signs and re.search(n.signs, self.free, re.I) else self._cost(n), n) for n in self.needs]
        less = {min((c, n.id) for c, n in found if n.id in pair)[1] for pair in EITHER}
        return sorted(((c - self._price(n), c, n) for c, n in found if n.id not in less), key=lambda x: -x[0])

    def parts(self):
        """The needs the result has to meet, dearest first. Each one takes attention from the others, so the more there are, the
        more the next one has to be worth."""
        kept = []
        for left, c, n in self.ranked():
            if c > self._price(n) * (1 + (0 if self._asked(n) else self.crowd * len(kept))):
                kept.append((c, n))
        return [self._told(c, n) for c, n in kept]

    def terms(self):
        """What the user's answers demand of the result, beside the parts it needs in use."""
        return terms(self.picture, self.fit)

    def considered(self):
        """The needs that would be worth it alone, and are left out because the others matter more."""
        chosen = {p["id"] for p in self.parts()}
        return [self._told(c, n) for left, c, n in self.ranked() if left > 0 and n.id not in chosen]

    def _asked(self, need):
        """Whether the user's own direct word makes this part matter more than it usually does."""
        return any((e := self.picture.best(s)) and (e.how == DIRECT or s == "language" and e.how == STATED) and e.value != UNSURE and self._cost(need) > self._cost(need, plain={s}) for s in need.on if s in USUAL)

    def _told(self, c, n):
        return dict(id=n.id, step=n.step, part=n.part, risk=n.risk, at_stake=round(c, 3), because=self._because(n), known=self._because(n) != GUESS)

    def _because(self, need):
        """The settings behind it, named only when something is known about them."""
        out = []
        for s in need.on:
            id = "events" if s.startswith("event:") else s
            e = self.picture.best(id) or (self.picture.best("fits") if id == "tools" else None)
            if e and e.value != UNSURE and e.id in BY_ID and (not s.startswith("event:") or _any(e.value, s[6:])):
                out.append(f"{BY_ID[e.id].short}: {self.picture.words(e)}")
        return "; ".join(out) or GUESS

    def guess(self, setting):
        """What EIC works with while a setting is open: (value, chance)."""
        if setting not in self.chances:
            return None, None
        value = max(self.chances[setting], key=self.chances[setting].get)
        return value, round(self.chances[setting][value], 2)

    def harm(self):
        """What a mistake is expected to cost beyond the usual, 0 to 1."""
        return max(0.0, sum(HARM[v] * (p - USUAL["worst"][v]) for v, p in self.chances["worst"].items()))

    def _readings(self, setting):
        """The answers to a setting that are likely enough to plan for: (chance, settings known, how far it is put to work)."""
        if setting == "form":
            return [(MAYBE, {}, STILL), (1 - MAYBE, {}, 1.0)] if self.open_form else []
        if setting == "events":                              # one question covers them all, so they come true together or not at all
            doubtful = {s: p[True] for s, p in self.chances.items() if s.startswith("event:") and LIKELY <= p[True] <= 1 - LIKELY}
            some = sum(doubtful.values()) / max(1, len(doubtful))
            return [(some, dict.fromkeys(doubtful, True), None), (1 - some, dict.fromkeys(doubtful, False), None)] if doubtful else []
        return [(p, {setting: v}, None) for v, p in self.chances.get(setting, {}).items() if p >= LIKELY]

    def _chosen(self, known, works):
        """The parts the result would get if this were known, and what leaving out each part would then cost."""
        costs = {n.id: 0.0 if self.free and n.signs and re.search(n.signs, self.free, re.I) else self._cost(n, known, works) for n in self.needs}
        less = {min(pair, key=lambda x: costs[x]) for pair in EITHER}
        kept = []
        for n in sorted((n for n in self.needs if n.id not in less), key=lambda n: self._price(n) - costs[n.id]):
            if costs[n.id] > self._price(n) * (1 + self.crowd * len(kept)):
                kept.append(n.id)
        return frozenset(kept), costs

    def _loss(self, parts, costs):
        """What a result with these parts costs where these costs hold: what is missing, and the attention the parts take."""
        prices = sorted((self._price(n) for n in self.needs if n.id in parts), reverse=True)
        return sum(c for id, c in costs.items() if id not in parts) + sum(p * (1 + self.crowd * i) for i, p in enumerate(prices))

    def split(self, setting):
        """How far the likely readings of an open setting pull the result apart: (what the best single result loses where it fits
        worst, what an answer would save on average). Near 0 when one result serves every reading, so there is nothing to ask."""
        readings = self._readings(setting)
        if len(readings) < 2:
            return 0.0, 0.0
        made = [(p, *self._chosen(known, works)) for p, known, works in readings]
        every = frozenset().union(*(s for _, s, _ in made))
        single = {s for _, s, _ in made} | ({every} if not any(set(pair) <= every for pair in EITHER) else set())      # a text cannot be both plain and technical
        regrets = {s: [self._loss(s, costs) - self._loss(own, costs) for _, own, costs in made] for s in single}
        whole = sum(p for p, _, _ in made)
        worst = min(max(r) for r in regrets.values())
        saves = min(sum(p * x for (p, _, _), x in zip(made, r)) / whole for r in regrets.values())
        return max(0.0, worst), max(0.0, saves)

    def apart(self, setting, entries):
        """How far readings that disagree pull the result apart: 0 when one result serves them all."""
        values = {e.value for e in entries if isinstance(e.value, str) and e.value in self.chances.get(setting, {})}
        made = [self._chosen({setting: v}, None) for v in sorted(values)]
        if len(made) < len({str(e.value) for e in entries}):
            return 1.0                                       # one of them is not in the tables, so nothing says that they fit
        return min((max(self._loss(s, c) - self._loss(own, c) for own, c in made) for s, _ in made), default=0.0)

    def worth_asking(self):
        """The open settings whose likely answers lead to results that do not fit each other: (saved on average, setting, lost at worst)."""
        out = []
        for id in {*(ASK[s] for s in self.chances if not s.startswith("event:")), "events", "form"}:
            worst, saves = self.split(next((k for k, v in ASK.items() if v == id), id))
            if worst > 1e-6:
                out.append((round(saves, 3), id, round(worst, 3)))
        return sorted(out, reverse=True)

    def run(self, has=None):
        """The nine steps with what is still at risk in each. has: the ids of the needs the result meets; None for all it should."""
        wanted = {p["id"] for p in self.parts()}
        met = wanted if has is None else set(has)
        steps = []
        for i, name in enumerate(STEPS, 1):
            open_ = [(self._cost(n), n) for n in self.needs if n.step == i and n.id not in met]
            left = 1 - _product(1 - c for c, _ in open_)
            worst = max(open_, key=lambda x: x[0], default=None)
            steps.append(dict(step=i, name=name, at_risk=round(left, 3), missing=[n.part for c, n in open_ if n.id in wanted],
                              risk=worst[1].risk if worst and worst[0] > self._price(worst[1]) else ""))
        whole = _product(1 - s["at_risk"] for s in steps)
        return dict(steps=steps, holds=round(whole, 3))


def _product(values):
    out = 1.0
    for v in values:
        out *= v
    return out


def compare(rehearsal):
    """The result as the words ask for it, against the result with what it needs to be of use: step nine."""
    literal, full = rehearsal.run(has=()), rehearsal.run()
    return dict(words_only=literal["holds"], with_parts=full["holds"], parts=len(rehearsal.parts()))


# ---- a written draft

def reading_ease(text):
    """How hard a text is to read: the share of words a newcomer may not know, and words per sentence."""
    tokens = [t for t in TOKEN.findall(text) if t[0].isalpha()]
    ends = max(1, len(re.findall(r"[.!?](?:\s|$)|\n\s*\n", text)))
    hard = sorted({t.lower() for t in tokens if len(t) > 6 and (b := base(t)) and common(b) < 1.0} | {t.lower() for t in tokens if len(t) > 6 and not base(t)})
    return dict(words=len(tokens), a_sentence=round(len(tokens) / ends, 1), hard=hard, share=round(sum(t.lower() in set(hard) for t in tokens) / max(1, len(tokens)), 3))


def covers(draft, line):
    """How well the nearest passage of a draft speaks to a goal or rule, 0 to 1. Close words are not proof that it is met."""
    want = set(content(line))
    r, best = meaning(line), 0.0
    for passage in [p for p in re.split(r"(?<=[.!?])\s+|\n+", draft) if p.strip()]:
        has = set(content(passage))
        shared = len(want & has) / len(want) if want else 0
        best = max(best, .6 * shared + .4 * max(0.0, near(r, meaning(passage))))
    return round(best, 2)


def review(rehearsal, draft):
    """Rehearse a written draft: which needed parts it shows signs of, which goals and rules it speaks to, what to go back to."""
    picture, ease = rehearsal.picture, reading_ease(draft)
    plain = ease["share"] <= .06 and ease["a_sentence"] <= 22
    has = {n.id for n in rehearsal.needs if n.signs and re.search(n.signs, draft, re.I)}
    has = has | {"everyday words"} if plain else has - {"everyday words"}
    lines = [dict(kind=k, text=r["text"], met=covers(draft, r["text"])) for k, rows in
             (("goals", _rows(picture.value("goals"))), ("rules", picture.rules()), ("done", _rows(picture.value("done")))) for r in rows]
    why = picture.value("why")
    if isinstance(why, str):
        lines.append(dict(kind="why", text=why, met=covers(draft, why)))
    for t in rehearsal.terms():
        near_it = covers(draft, t["line"]) if t["line"] else None
        met = (1 - near_it if t["avoid"] else near_it) if t["line"] else float(bool(re.search(t["sign"], draft, re.I | re.M))) if t["sign"] else None
        if met is not None:                                  # a tone or a size of letters cannot be read off the words
            lines.append(dict(kind=t["setting"], text=t["part"], met=round(met, 2)))
    ran = rehearsal.run(has)
    back = [dict(step=p["step"], do=p["part"], because=p["risk"]) for p in rehearsal.parts() if p["id"] not in has]
    back += [dict(step=8, do="Speak to: " + x["text"], because="Nothing in the draft is close to it") for x in lines if x["met"] < .35]
    return dict(ran, has=sorted(has), lines=lines, ease=dict(ease, hard=ease["hard"][:12]), back=back)


def _rows(value):
    return value if isinstance(value, list) and all(isinstance(r, dict) and "text" in r for r in value) else []
