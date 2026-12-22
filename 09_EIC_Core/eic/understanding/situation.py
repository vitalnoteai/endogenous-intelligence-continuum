"""Gets from the words of a request to the situation behind them: who is involved and what they know, what is to be made,
how long it has to hold, what goes wrong around it, and what a mistake would cost.

The grammar (reader.py) finds what a sentence says outright. This reader adds what follows from it, in three ways, none of
which lists the words that may come up:
- KINDS ties each option of a setting to a few entries of the dictionary. Any word below such an entry counts, so "eulogy"
  is a document and "plumber" a skilled worker without either being named here.
- `leads` in knowledge.py says what people connect with a word, which gives the harm in a request nobody called dangerous.
- `OFTEN` says what usually goes with an outcome. These are the engineer's starting guesses. The user's own answers are
  counted for the same outcome and soon outweigh them (experience.py, `usual`).

Everything here is offered as assumed, with its chance, unless the words say it outright. The user sees it and can change it.
"""
from datetime import date, timedelta
import re

from .knowledge import is_a, kinds, toward
from .reader import DAYS, EVENTS, IMPLIED, MONTH, NUMBERS, STATED, VERBS, Found, Grammar, PAIR, POLITE, day, person, sentences, turned, verb, wished
from .words import SMALL, base, content, share

# option -> dictionary entries that stand for it. The first tuple holds nouns, the second verbs.
KINDS = dict(
    form=dict(software=(("software", "computer_program", "web_site", "site", "database", "computer"), ()),
              document=(("written_communication", "document", "text", "letter", "speech", "speech_act", "writing", "message", "roster", "list"), ()),
              media=(("picture", "film", "music", "musical_composition", "image", "sound_recording"), ()),
              object=(("device", "instrumentality", "container", "furniture", "clothing", "plaything", "equipment"), ()),
              place=(("structure", "building", "area", "room"), ()), rules=(("rule", "law", "agreement", "policy"), ()),
              substance=(("food", "drug", "chemical", "fabric", "building_material"), ()), theory=(("theory", "hypothesis"), ())),
    use=dict(decide=((), ("decide", "choose", "determine")), convince=((), ("persuade", "convince", "prove", "confirm")), publish=(("journal", "periodical"), ("publish",)),
             build=((), ("build", "construct")), give=((), ("give", "hand")), know=((), ("understand", "learn", "know"))),
    proof=dict(sources=(("source", "citation", "reference"), ("cite",)), repeat=((), ("reproduce", "duplicate", "replicate")), tested=((), ())),
    level=dict(new=(("child", "novice", "unskilled_person", "relative", "ancestor", "consumer", "patient", "neighbor", "dweller"), ()),
               some=(("educatee", "skilled_worker", "worker", "enthusiast", "employee", "organization"), ()),
               expert=(("professional", "expert", "scholar", "technologist", "scientist", "critic"), ())),
    events=dict(weather=(("atmospheric_phenomenon", "bad_weather", "atmospheric_condition", "natural_disaster", "cold_weather"), ()),
                attack=(("crime", "criminal", "wrongdoer", "fraud"), ("steal", "attack", "deceive", "cheat")), rush=(("crowd",), ("crowd",)),
                shortage=(("lack", "shortage", "deficiency", "need"), ("lack",)), parts=((), ("break", "wear_out", "leak", "break_down", "clog", "jam")),
                mistakes=(("mistake", "error"), ("mistake", "forget", "omit", "neglect")), halfway=((), ("interrupt",))),
)
OCCASION = ("social_event", "social_occasion", "ceremony", "celebration", "party", "meal", "examination", "contest", "performance")
SKILL = ("education", "training", "experience", "knowledge", "skill", "acquisition", "cognition", "ability")
HURT, LOSS = "someone hurt injured died sick dangerous harm", "lose money stolen property damaged ruined debt"
HARMFUL, COSTLY = 1.25, 1.3      # how strongly words must point to harm or loss
OFTEN = {                          # what usually goes with an outcome: setting -> (value, how likely)
    "make": dict(use=("act", .6)), "plan": dict(use=("act", .75)), "fix": dict(use=("act", .85), lasts=("years", .65)), "improve": dict(use=("act", .75), lasts=("years", .6)),
    "prevent": dict(use=("act", .75), lasts=("years", .65)), "invent": dict(use=("act", .5), lasts=("years", .5)), "run": dict(use=("act", .9)),
    "learn": dict(use=("act", .75)), "agree": dict(use=("act", .65), lasts=("years", .5)), "decide": dict(use=("decide", .85)), "predict": dict(use=("decide", .65)),
    "explain": dict(use=("know", .6)), "answer": dict(use=("know", .5)), "discover": dict(use=("know", .5))}
LEAST = .5                        # an assumption less likely than this is not made
SPAN = re.compile(rf"\b(?:for|over|in|next|last|lasts?|keep\w* .{{0,40}}? for)\s+(?:the next |at least |about |another )?(\d+|{'|'.join(NUMBERS)}|many|several|a few)\s+(day|week|month|year|decade|centur(?:y|ie)|generation)s?\b", re.I)
AGAIN = re.compile(rf"\b(?:every|each|per)\s+(?:single )?(?:\w+ )?(?:day|night|morning|evening|week|weekend|month|year|season|summer|winter|shift|time|hour|{'|'.join(DAYS)})s?\b|\b(?:daily|weekly|monthly|yearly|whenever|always|day to day|keeps? \w+ing)\b", re.I)
ALONE = re.compile(r"\b(?:by itself|on its own|by themselves|automatically|unattended|without (?:anyone|anybody|supervision)|(?:nobody|no one)(?: is|'s)? (?:home|there|around))\b", re.I)
ANYONE = re.compile(r"\b(?:anyone|anybody|everyone|everybody|whoever|the public)\b(?= (?:can|could|should|who|to|is|will)|\b)", re.I)
NOT = r"(?:without|with no|with little|no|never|lacks?|lacking|little|not much|zero|hardly any|don't have|doesn't have|first|new to)"
UNABLE = re.compile(r"\b(?:who|they|she|he|them|which|that)\b[^.;]{0,25}?\b(?:don't|doesn't|do not|does not|can't|cannot|can hardly|have never|has never|never|only) ([a-z]+)", re.I)
NOTHING = re.compile(r"\b(i|we|he|she|they|who)\s+(?:\w+ )?([a-z]+) (?:absolutely |next to |almost |very |hardly )?(?:nothing|little|anything|not much|zero)\b", re.I)
TROUBLE = re.compile(r"\b(?:when(?:ever)?|if|even if|even when|in case|after|every time|once|despite|while|as soon as|without|because|so that|stop|keep\w*|from)\b([^.;!?]*)", re.I)
AIMED = re.compile(r"\b(?:so (?:that )?|and |then |where |for )?(i|we|he|she|they|it|you|people|the [a-z]+|my [a-z]+|our [a-z]+|[a-z]+s?)\s+(?:can|could|will|may|must|has to|have to|needs? to|wants? to|want|should|be able to)\s+(?:\w+ly )?(?:be able to )?([a-z]+)", re.I)
PURPOSE = re.compile(r"\b(?:to|and|or|help me|let me|have to|need to|must) ([a-z]+)\b", re.I)
MONEY = re.compile(r"\bcan(?:'t|not) afford to\b|\bkill(?:s|ed)? (?:everything|all|the)|\blose (?:everything|it all|the)\b|\bruin", re.I)


# What a message lets go of: "no sources needed", "skip the references", "it doesn't have to be exact".
RELEASE = re.compile(r"\b(?:(?:no|without)(?: need (?:for|of|to))?(?: any)?|(?:skip|drop|omit|leave out|forget(?: about)?|never mind|spare me|don't bother (?:with|about|to)|do not bother (?:with|about|to)|don't worry about|enough of)(?: all)?(?: the| any| your| my)?"
                     r"|(?:nothing|nobody|no one|don't|doesn't|do not|does not|won't|needn't|need not|not)(?: really)? (?:needs?|have|has|requires?|wants?)(?: to(?: be)?)?(?: any| the| a)?) ((?:[a-z-]+ ?){1,4})", re.I)
EASED = re.compile(r"\b(?:don't|doesn't|do not|does not|needn't|need not|no)\s+(?:\w+\s+)?(?:need|have to|require|necessary|needed|required)\b|\b(?:nobody|no one) will\b|\bnot? (?:\w+ ){1,3}(?:needed|necessary|required)\b", re.I)
UNLIKE = re.compile(r"\b(?:this time|for once|just this once|not as usual|unlike (?:usual|normal|my)|instead of (?:my|the|our) usual|for a change|as an exception|normally|usually|this one(?:'s| is))\b", re.I)
OTHERS = re.compile(r"(?:^|(?<=[.!?;] ))(?:[^,.;!?]*\b(?:normally|usually|as a rule|most of the time)\b[^,.;!?]*)(?:,? but\b|[,.;]) *", re.I)      # what the clause says is about other requests
NARROW = ("on", "for", "in", "at", "with", "from", "before", "until", "if", "unless", "than")
EXACT = ("exactness", "accuracy", "perfection", "proof", "evidence", "verification")


def released(message):
    """The things a message says are not needed, as the words that name them."""
    out = []
    for m in RELEASE.finditer(message):
        words = re.findall(r"[a-z-]+", m[1].lower() + re.match(r"[\w-]*(?: [\w-]+)?", message[m.end():])[0].lower())
        stop = next((i for i, w in enumerate(words) if w in NARROW or w in ("needed", "necessary", "required", "this", "that", "because", "and", "but")), len(words))
        if stop == len(words) or words[stop] not in NARROW:       # "not tested on old phones" lets go of some tests, not of all
            out += words[:stop]
    return out


def unlike(message):
    """Whether the message says that this request is not like the user's others."""
    return bool(UNLIKE.search(message))


def anchored(word, setting, part="n"):
    """(option, share) that a word stands for under this setting, or None."""
    i, known = 0 if part == "n" else 1, base(word)
    if known and share(known, part) < .25:                   # "teach" can be a name, but nobody means it
        return None
    best = max(((is_a(word, k[i], part), o) for o, k in KINDS[setting].items() if k[i]), default=(0, ""))
    return (best[1], best[0]) if best[0] >= .45 else None


def someone(word):
    """How far a word names a person or a body of people."""
    whole = word.lower()
    if whole in SMALL or whole in ("one", "man", "case", "second", "number", "people", "somebody", "someone", "nobody", "anybody", "anyone", "everyone", "everybody", "person"):
        return 0.0
    return max(is_a(word, ("person", "someone")), .8 * is_a(word, ("social_group", "organization", "people", "community", "municipality")) if is_a(word, ("artifact", "communication")) < .5 else 0)


class People:
    """The people a message speaks of, and which of them the result goes to."""
    TO = re.compile(r"\b(?:for|to|with|tell|teach|show|give|help|remind\w*|ask|train|prepare|let|explain to|get|want|make sure|so(?: that)?)\s+(?:all |each |some |both )?$", re.I)
    GIVES = re.compile(r"\b(?:tell|teach|show|give|train|prepare|remind\w*|help|explain to|coach)\s+(?:all |each |some )?$", re.I)

    def __init__(self, message, parts, acts):
        self.found = []
        for i, (s, a) in enumerate(zip(parts, acts)):
            for m in re.finditer(r"[A-Za-z]+(?:-[a-z]+)*", s):
                w = m[0]
                old = re.search(r"(\d+)[- ]year[- ]olds?$", s[:m.end()])
                if (someone(w) < .6 and not old) or w[0].isupper() and m.start() > 0:
                    continue
                before = s[:m.start()]
                own = re.search(r"((?:my|our|the|an?|his|her|their|your|other|all|new|\d+)\s+(?:(?!(?:to|for|of|with|and|or|so|that|who|from|in|on|at|by|about|between)\b)[\w-]+\s+){0,3}?)$", before, re.I)
                lead = before[:own.start()] if own else before
                after = s[m.end():]
                following = re.match(r"\s+([a-z]+)", after)
                if following and someone(following[1]) >= .6 or re.search(r"\bI(?:'m| am) an? [\w\s-]*$", before):       # "school teacher": the last word names them
                    continue
                score = 1.0 if a in ("instruct", "ask") else .5
                score += 3 if self.GIVES.search(lead) else 2 if self.TO.search(lead) else 0
                score += 1.5 if re.match(r"(?:,? (?:who|that))?\s+(?:can|could|will|must|has to|have to|need|want|may|should)\b", after) else 0
                score += 2.5 if re.match(r" (?:[\w ,]{0,30}?(?:and|,) )?(?:wants|needs|would like|asked|asks|is looking)\b", after) else 0
                score -= 1.5 if following and following[1] in ("is", "are", "was") and a == "inform" else 0
                score -= 1.0 if re.search(r"\b(?:by|from|of|about|against|see|if|when|whenever)\s+$", lead, re.I) or after.startswith(("'s", "’s")) else 0
                self.found.append(dict(word=w, phrase=((own[1] if own else "") + w).strip(), score=score, age=int(old[1]) if old else None, sentence=s, at=m.start()))
        self.found.sort(key=lambda p: -p["score"])
        self.message = message

    def receiver(self):
        return self.found[0] if self.found and self.found[0]["score"] >= 2 else None


class Situation(Grammar):
    """The grammar, and what follows from it."""
    name = "grammar"

    def __init__(self, usual=None):
        """usual: (outcome, setting, value, chance) -> (value, chance), what the user's own answers make of a starting guess."""
        self.usual = usual or (lambda outcome, setting, value, chance: (value, chance))

    def read(self, message, before=None, today=None):
        rest = OTHERS.sub("", message).strip()
        aside, message = rest != message.strip(), rest[:1].upper() + rest[1:] if rest else message
        out = super().read(message, before, today)
        found = {f.setting: f for f in out}
        kind = found["kind"].value if "kind" in found else "inform"
        if kind in ("approve", "correct") or kind == "inform" and "outcome" not in found and not re.search(r"\b(?:has|have|needs?) to\b|\bmust\b", message) and not aside and not unlike(message):
            return out
        parts = [x for s in sentences(message) for x in turned(s)]
        acts = [("instruct" if verb(s) or wished(s) else "ask" if s.endswith("?") else "inform") for s in parts]
        outcome = found["outcome"].value if "outcome" in found else None
        self.out, self.found, self.words = out, found, content(message)
        rules = found.get("rules")
        if rules:                                             # what need not be is no rule against it
            kept = [r for r in rules.value if not EASED.search(r["text"])]
            if len(kept) < len(rules.value):
                out.remove(found.pop("rules"))
                if kept:
                    self.add("rules", kept, rules.how, rules.rule, rules.basis, rules.chance)
        people = People(message, parts, acts)
        self._receiver(people, outcome, message, kind)
        self._level(people, message)
        self._form(outcome, parts, acts)
        self._events(message)
        self._use(message, outcome, parts, acts)
        self._proof(message)
        self._operator(message, outcome)
        self._lasts(message, outcome, parts)
        self._worst(message, outcome)
        m = next((m for m in re.finditer(r"\b(?:in|into|reads?|speaks?|only|understands?) ([A-Z][a-z]+)\b", message) if is_a(m[1], ("natural_language", "tongue")) >= .3), None)
        if m:
            self.add("language", m[1], STATED, "a language in the words", m[0], .85)
        return out

    def add(self, setting, value, how, rule, basis, chance, usual=False):
        if setting in self.found:
            return
        f = Found(setting, value, how, rule, basis.strip()[:200], round(chance, 3) if chance else chance, usual)
        self.found[setting] = f
        self.out.append(f)

    def value(self, setting):
        return self.found[setting].value if setting in self.found else None

    def _receiver(self, people, outcome, message, kind):
        who = people.receiver()
        if who:
            old = self.found.get("receiver")
            if old and old.value.lower() not in ("me", "us") and who["word"].lower() not in old.value.lower() and who["score"] < 4:
                return
            if old:
                self.out.remove(self.found.pop("receiver"))
            self.add("receiver", who["phrase"], STATED if who["score"] >= 4 else IMPLIED, "a receiver by kind", who["phrase"], min(.9, .4 + .13 * who["score"]))
        elif outcome:
            us = len(re.findall(r"\b(?:we|us|our)\b", message, re.I)) > len(re.findall(r"\b(?:i|me|my)\b", message, re.I))
            plain = re.search(r"\b(?:for|give|show|tell|help|teach) (?:me|us)\b|\b(?:can|will|should|must|to) (?:i|we)\b|\b(?:i|we) (?:can|will|have to|need to)\b", message, re.I)
            self.add("receiver", "us" if us else "me", STATED if plain else IMPLIED, "the asker by default", plain[0] if plain else "Nobody else is named", .8 if plain else .65, usual=not plain)

    def _level(self, people, message):
        unknown = next((m for m in re.finditer(rf"\b{NOT}\s+((?:[a-z]+\s+){{0,2}}[a-z]+)", message, re.I) if any(is_a(w, SKILL) >= .5 for w in m[1].split())), None)
        unable = next((m for m in UNABLE.finditer(message) if is_a(m[1], ("understand", "communicate", "know", "interpret", "read", "speak"), "v") >= .3), None)
        lost = next((m for m in NOTHING.finditer(message) if is_a(m[2], ("understand", "know"), "v") >= .3
                     and (m[1].lower() not in ("i", "we") or str(self.value("receiver")).lower() in ("me", "us"))), None)
        if lost:
            unknown = unknown or lost
        if unknown or unable:
            self.add("level", "new", STATED, "a lack of knowledge in the words", (unknown or unable)[0], .85)
            return
        able = re.search(r"\b(?:already|do) (?:know|understand)s?\b|\b(?:is|are|am) (?:used to|familiar with)\b", message, re.I)
        if able:
            self.add("level", "some", IMPLIED, "knowledge in the words", able[0], .7)
            return
        who = people.receiver()
        spoken = [who] if who else [dict(word=w, phrase=w, age=None) for w in re.findall(r"\bfor an? ([a-z]+)", message)]
        for p in spoken:
            if p["age"]:
                self.add("level", "new" if p["age"] < 13 else "some", IMPLIED, "knowledge from age", p["phrase"], .75)
            else:
                got = anchored(p["word"], "level")
                if got and got[0] == "expert" and People.GIVES.search(re.split(rf"\b{re.escape(p['phrase'])}", message)[0]):
                    continue                                  # someone who has to be told is no expert in it, whatever their work is
                if got:
                    self.add("level", got[0], IMPLIED, "knowledge from who they are: " + got[0], p["phrase"], .4 + .3 * got[1])
        m = re.search(r"\bI(?:'m| am) an? ([a-z -]+)", message)
        if not who and m:
            got = next((g for w in reversed(m[1].split()[:4]) if (g := anchored(w, "level"))), None)
            if got:
                self.add("level", got[0], IMPLIED, "knowledge from who asks", m[0], .4 + .3 * got[1])

    def _form(self, outcome, parts, acts):
        if outcome not in ("make", "invent", "improve", "fix", None):
            return
        old = self.found.get("form")
        for s, a in zip(parts, acts):
            if a not in ("instruct", "ask"):
                continue
            wish = wished(s)
            rest = wish[1] if wish else PAIR.sub("", POLITE.sub("", s), 1)
            for w in thing(rest, skip=0 if wish and wish[0] == "have" else 1):
                got = anchored(w, "form")
                if got:
                    if old:
                        self.out.remove(self.found.pop("form"))
                    self.add("form", [got[0]], IMPLIED, "form by kind: " + got[0], w, .45 + .4 * got[1])
                    return

    def _events(self, message):
        old, seen, basis = self.found.get("events"), [], []
        for m in TROUBLE.finditer(message):
            words = re.findall(r"[a-z'-]+", m[1].lower())[:12]
            for i, w in enumerate(words):
                for part in "nv":
                    got = anchored(w, "events", part)
                    if got and got[1] >= .55 and got[0] not in seen:
                        seen.append(got[0])
                        basis.append(w)
            if re.search(r"\b(?:sick|absent|away)\b", m[1]) and "shortage" not in seen:
                seen.append("shortage")
                basis.append(m[0])
            if re.search(r"\b(?:power|electricity)\b[^.,;]*\b(?:out|off|down|fails?)\b", m[1]) and "halfway" not in seen:
                seen.append("halfway")
                basis.append(m[0])
        for w in re.findall(r"[a-z'-]+", message.lower()):       # crime and storms count wherever they are named
            for part in "nv":
                got = anchored(w, "events", part)
                if got and got[1] >= .55 and got[0] in ("attack", "weather", "mistakes", "parts") and got[0] not in seen:
                    seen.append(got[0])
                    basis.append(w)
        if re.search(r"\b(?:thousands|hundreds|dozens|a lot|lots|all(?: the)?) (?:of )?[\w ]{0,20}\b(?:together|at (?:once|the same time)|log ?in|arrive|hit)\b", message, re.I) and "rush" not in seen:
            seen.append("rush")
            basis.append("many together")
        if old:
            seen = [*old.value, *(s for s in seen if s not in old.value)]
            self.out.remove(self.found.pop("events"))
        if seen:
            self.add("events", seen, old.how if old and len(seen) == len(old.value) else STATED, "events by kind", (old.basis + "; " if old else "") + ", ".join(basis), .75)

    def _use(self, message, outcome, parts, acts):
        for m in [*AIMED.finditer(message), *PURPOSE.finditer(message)]:
            w = m[m.lastindex]
            got = anchored(w, "use", "v")
            if got and w not in ("find", "keep", "make", "get", "tell", "explain", "take", "work") and got[1] >= .5:
                self.add("use", got[0], STATED, "use from what they will do: " + got[0], m[0], .75)
                return
        for w in self.words:
            if is_a(w, KINDS["use"]["publish"][0]) >= .6:
                self.add("use", "publish", IMPLIED, "use from where it goes", w, .7)
                return
        self._often("use", outcome)

    def _often(self, setting, outcome):
        if outcome in OFTEN and setting in OFTEN[outcome]:
            value, chance = self.usual(outcome, setting, *OFTEN[outcome][setting])
            if chance >= LEAST:
                self.add(setting, value, IMPLIED, f"usual for this outcome: {setting}", "What usually goes with this kind of request", chance, usual=True)

    def _proof(self, message):
        free = [w for w in released(message) if anchored(w, "proof") or anchored(w, "proof", "v") or is_a(w, EXACT) >= .5 or w in ("exact", "precise", "perfect", "accurate", "proven", "checked", "tested")]
        if free:
            self.add("proof", "none", STATED, "proof is not needed", " ".join(free), .8)
            return
        for w in re.findall(r"[a-z]+", message.lower()):
            for part in "nv":
                got = anchored(w, "proof", part)
                if got and got[1] >= .44 and re.search(rf"\b(?:with|your|the|name|cite|their|and|can|to|able to|must)\s+(?:\w+\s+){{0,2}}{w}\b", message, re.I):
                    self.add("proof", got[0], STATED, "proof in the words: " + got[0], w, .7)
                    return
        m = re.search(r"\b(?:can|could|will(?: want to)?|to|must) (?:\w+ly )?([a-z]+) (?:\w+ ){0,3}(?:themselves|it|them|yourself|numbers?|results?)\b", message, re.I)
        if m and is_a(m[1], ("confirm", "examine", "check"), "v") >= .5:
            self.add("proof", "repeat", IMPLIED, "proof others can check", m[0], .6)

    def _operator(self, message, outcome):
        m = ALONE.search(message)
        if m:
            self.add("operator", "itself", STATED, "it runs by itself", m[0], .85)
            return
        level = self.found.get("level")
        if level and outcome in ("make", "invent", "improve", "fix", "run", None) and str(self.value("receiver")).lower() not in ("me", "us"):
            to = dict(new="anyone", some="trained", expert="expert")[level.value]
            read_only = self.value("form") in (["document"], ["media"])
            if not read_only:
                self.add("operator", to, IMPLIED, "who runs it from what they know", level.basis, (level.chance or .6) * .85)

    def _lasts(self, message, outcome, parts):
        for m in SPAN.finditer(message):
            unit, n = m[2].lower(), m[1].lower()
            years = (int(n) if n.isdigit() else NUMBERS.get(n, 5)) * dict(day=1 / 365, week=1 / 52, month=1 / 12, year=1, decade=10, generation=25).get(unit, 100)
            if m[0].lower().startswith(("in ", "last ")):
                continue
            self.add("lasts", "weeks" if years < 1 else "years" if years < 20 else "decades" if years < 100 else "centuries", STATED, "a span in the words", m[0], .8)
            return
        occasion = next((w for w in re.findall(r"[a-z]+", message.lower()) if is_a(w, OCCASION) >= .6), None)
        again = AGAIN.search(message)
        if occasion and not again and outcome not in ("fix", "improve", "discover"):
            self.add("lasts", "once", IMPLIED, "one occasion", occasion, .75)
        elif again and outcome not in ("answer", "explain", "decide", "predict", "discover"):
            self.add("lasts", "years", IMPLIED, "it comes back again and again", again[0], .65)
        elif self.value("operator") == "itself" or self.value("form") in (["software"], ["place"], ["object"]) and outcome in ("make", "invent", "improve", "fix"):
            self.add("lasts", "years", IMPLIED, "a thing that stays", str(self.value("form") or self.value("operator")), .6, usual=True)
        else:
            self._often("lasts", outcome)

    def _worst(self, message, outcome):
        hurt, loss = toward(self.words, HURT), toward(self.words, LOSS)
        plain = MONEY.search(message)
        if hurt >= HARMFUL and hurt >= loss * .8 and not plain:
            self.add("worst", "injury", IMPLIED, "what people connect with it: harm", "Words people connect with getting hurt", min(.8, .3 + .22 * hurt))
        elif plain or loss >= COSTLY:
            self.add("worst", "loss", STATED if plain else IMPLIED, "what people connect with it: loss", plain[0] if plain else "Words people connect with losing something", .75 if plain else min(.7, .25 + .2 * loss))
        # Finding no such word is no sign that nothing can go wrong: "which mushrooms can we eat" has none. It stays open.


AGAINST = re.compile(r"^(?:(?:no|nope|not quite|sorry|oh|oops|wait|hold on|actually|rather|instead|on second thought|scratch that|correction|good|thanks|well|hm+|i meant|i mean|make (?:it|that)|better)\b[,.:!]* *)+", re.I)
WEEKDAY = re.compile(rf"\b(next |this |coming )?({'|'.join(DAYS)})\b", re.I)
DATED = re.compile(rf"\b(?:today|tonight|tomorrow|\d{{4}}-\d\d-\d\d|(?:{MONTH})\.? \d{{1,2}}(?:st|nd|rd|th)?(?:,? \d{{4}})?|\d{{1,2}}(?:st|nd|rd|th)? (?:of )?(?:{MONTH})(?: \d{{4}})?|(?:next |this |coming )?(?:{'|'.join(DAYS)}))\b", re.I)
GOES = re.compile(r"\b(?:for|to|audience|reader|readers|receiver|it's|it is)\b(?: is| are| will be)?(?: now)?(?: for| to)? +(?:(?:the|a|an|my|our|his|her|their|all|some|new|young|other) +)*$", re.I)


def follows(message):
    """Whether a message goes on about the request before it: it takes something back, or lets go of something."""
    return bool(AGAINST.match(message) and AGAINST.match(message)[0].strip(" ,.:!")) or bool(re.match(RELEASE, message) and len(message.split()) <= 14)


def amended(message, held, today):
    """What a later message changes, though it is seldom a whole sentence: "sorry, I meant Friday", "no, for the teachers".
    Each thing it names goes to the setting for things of that kind. held: setting -> value, as it stands."""
    rest = AGAINST.sub("", message.strip())
    bare, reader = len(rest.split()) <= 5, Situation()
    reader.out, reader.found, reader.words = [], {}, content(rest)
    old = held.get("deadline")
    old = date.fromisoformat(old) if isinstance(old, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", old) else None
    dates = [m for m in DATED.finditer(rest) if not re.search(r"\b(?:not|from|instead of|than)(?: on| by)? $", rest[:m.start()], re.I)]
    if dates and (old or bare):
        m = dates[-1]
        new = day(m[0], today)
        if new and old and WEEKDAY.fullmatch(m[0]):            # "moved to Wednesday" is the Wednesday next to the old date
            new = min((new + timedelta(7 * k) for k in range(60)), key=lambda d: abs((d - old).days))
        if new:
            reader.add("deadline", new.isoformat(), STATED, "a new time in a correction", m[0], .85)
    for m in re.finditer(r"[a-z]+(?:-[a-z]+)*(?!['’a-z])", rest):
        lead = rest[:m.start()]
        if someone(m[0]) >= .6 and (GOES.search(lead) or bare and re.fullmatch(r"(?:(?:the|a|an|my|our|his|her|their|all) )?", lead, re.I)):
            own = re.search(r"((?:the|my|our|a|an|his|her|their|all) (?:[\w-]+ )?)$", lead, re.I)
            reader.add("receiver", (own[1] if own else "") + m[0], STATED, "a new receiver in a correction", rest, .85)
            break
    tongue = next((m[0] for m in re.finditer(r"\b[A-Z][a-z]+\b", rest) if is_a(m[0], ("natural_language", "tongue")) >= .3), None)
    if tongue and (bare or "language" in held or re.search(rf"\b(?:in|into) {tongue}", rest)):
        reader.add("language", tongue, STATED, "a new language in a correction", tongue, .85)
    reader._proof(rest)
    people = People(rest, [rest], ["inform"])
    if "receiver" not in reader.found and isinstance(held.get("receiver"), str):
        reader.found["receiver"] = Found("receiver", held["receiver"], IMPLIED, "", "")
    reader._level(people, rest)
    return reader.out


def told(note):
    """The parts that what somebody saw happen speaks for: the events in it, and people who could not follow."""
    reader = Situation()
    reader.out, reader.found, reader.words = [], {}, content(note)
    out = [e for e, p in EVENTS.items() if re.search(p, note, re.I)]
    reader._events("when " + note)
    out += [e for e in reader.value("events") or [] if e not in out]
    if any(is_a(m[1], ("understand", "know", "read"), "v") >= .3 for m in re.finditer(r"\b(?:didn't|did not|couldn't|could not|don't|doesn't|can't|cannot) ([a-z]+)", note, re.I)):
        out.append("everyday words")
    return out


def thing(text, skip=1):
    """The nouns that may name what is to be made, the likeliest first: the head of the first group of words."""
    words, group = re.findall(r"[a-z'-]+|[.,;:]", text.lower())[skip:], []
    small = {"a", "an", "the", "my", "our", "some", "me", "us", "new", "one", "his", "her", "their", "this", "that", "your"}
    for i, w in enumerate(words[:14]):
        if w in small and not (w == "that" and group):
            continue
        if w in (".", ",", ";", ":", "for", "that", "to", "so", "because", "with", "on", "of", "about", "in", "from", "at", "who", "which", "between", "where", "when", "into", "using"):
            if group:
                break
            continue
        if kinds(w, "n"):
            group.append(w)
        elif group and not base(w):
            break
    return [w for w in reversed(group) if someone(w) < .6]
