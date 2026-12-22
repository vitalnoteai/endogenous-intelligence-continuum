"""The sentences EIC can read by itself, with no language model. GRAMMAR.md lists them for people.

A sentence fits one of these patterns as a whole or it is not read, and is reported as not read. The patterns hold only
the small words of English. Every name of a thing, a state or an amount is the writer's own: things are learned from the
sentences that count or describe them, and no list of subjects exists anywhere here.
"""
from dataclasses import dataclass, field
import keyword
import re

from .form import Statement

NUMBER = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())} | {"a single": 1, "no": 0}
N = r"(?:\d+|" + "|".join(k for k in NUMBER if k != "no") + ")"
NP = r"[a-z][\w-]*(?: [a-z][\w-]*){0,2}?"
EACH = r"(?:each|every|any|all)"
ONE = r"(?:a|an|the|this|that|each|every|any|one)"
IT = r"(?:it|he|she|they)"
IS = r"(?:is|are|has|have)"
SMALL = {"a", "an", "the", "it", "its", "he", "she", "they", "them", "each", "every", "any", "some", "no", "not", "same", "different", "other",
         "another", "already", "one", "two", "for", "at", "in", "on", "with", "by", "to", "from", "of", "is", "are", "has", "have", "be", "been",
         "and", "or", "if", "when", "while", "unless", "than", "that", "which", "whether", "together", "once", "ever", "never", "only"}
LINK = r"(?:for|at|in|on|with|by|to|from|into|of|onto)"
TOGETHER = r"(?: (?:at (?:a|the same|any one|one|any) time|at once|together|simultaneously))"
ALONE = r"(?: (?:on (?:its|their|his|her) own|alone|by (?:itself|themselves)|without (?:any )?(?:contact|a connection|help|asking anyone)(?: with (?:the )?others?)?))"
CMP = [(r"(?:not |never )?(?:above|over|more than|greater than|higher than)", ">"), (r"(?:not |never )?(?:below|under|less than|lower than)", "<"),
       (r"at least|no less than|no lower than", ">="), (r"at most|no more than|no higher than", "<="), (r"not(?: exactly| equal to)?", "!="), (r"(?:exactly|equal to)?", "==")]
OPPOSITE = {">": "<=", "<": ">=", ">=": "<", "<=": ">", "==": "!=", "!=": "=="}
SAY_NO = r"(?:do not|don't|never|you must not|you may not|you must never|you cannot|you can't)"
SENDS = r"(?:send|email|mail|share|forward|publish|post|submit|upload|deliver|hand)"
MAKES = r"(?:(?:give|show|tell|send)(?= me | us )|write|make|prepare|produce|draft|build|find|design|create|work out|list|flag|mark|explain|describe|summarize|compare|check)"

OWN = set(re.findall(r"[a-z]{3,}", f"{SENDS} {MAKES} {SAY_NO}"))         # words the patterns themselves hold


class Unread(ValueError):
    """The sentence has a shape that is known, but a part of it cannot be placed. The message says which."""


def stem(word):
    """One form for use, uses, used and using. Irregular forms are not known, and then the sentence is not read."""
    w = word.lower()
    if len(w) > 4 and re.search(r"(?:ies|ied|ying)$", w):
        return re.sub(r"(?:ies|ied|ying)$", "i", w)
    w = re.sub(r"(?:ing|ed|es|s)$", "", w) if len(w) > 3 and not w.endswith("ss") else w
    w = re.sub(r"(?<=[a-z]{2})e$", "", w)
    w = re.sub(r"([bdfgklmnprt])\1$", r"\1", w)
    return re.sub(r"y$", "i", w)


def one(noun):
    """A thing named as one of many: sites, buses and factories as site, bus and factory."""
    head, _, last = noun.lower().strip().rpartition(" ")
    if re.search(r"[^aeiou]ies$", last):
        last = last[:-3] + "y"
    elif re.search(r"(?:s|x|z|ch|sh)es$", last) and not last.endswith("ses") or re.search(r"(?:ss|us)es$", last):
        last = last[:-2]
    elif last.endswith("s") and not re.search(r"(?:ss|us|is)$", last):
        last = last[:-1]
    return f"{head} {last}".strip()


def number(word):
    w = word.lower()
    return int(w) if w.isdigit() else NUMBER[w]


def name(words):
    """A name the foundation's small language can hold."""
    n = re.sub(r"\W+", "_", words.lower()).strip("_")
    return n + "_" if keyword.iskeyword(n) or n in ("true", "false", "none") else n


@dataclass
class Known:
    """What the sentences so far have named."""
    kinds: set = field(default_factory=set)
    stores: dict = field(default_factory=dict)             # name -> dict(index, value, held, stem, low, high)

    def kind(self, noun):
        n = one(noun)
        return n if n in self.kinds else noun.lower() if noun.lower() in self.kinds else None

    def find(self, words):
        """The record a word such as `using` speaks of."""
        if {"no", "not", "never", "only", "if", "unless"} & set(words.lower().split()):
            return None                                 # a word that turns the meaning round is never passed over
        want = tuple(stem(w) for w in words.split() if w.lower() not in SMALL)
        hits = [n for n, s in self.stores.items() if s["stem"] == want]
        return hits[0] if len(hits) == 1 else None


class Scope:
    """The members one sentence talks about. `the site` is the one already named; `a site` is a new one."""

    def __init__(self, known):
        self.known, self.params, self.subject = known, {}, None
        self.apart = []           # members said to be different ones

    def new(self, kind):
        base = p = name(kind)
        n = 2
        while p in self.params:
            p, n = f"{base}_{n}", n + 1
        self.params[p] = kind
        return p

    def that(self, kind):
        hits = [p for p, k in self.params.items() if k == kind]
        if len(hits) != 1:
            raise Unread(f"it is not clear which {kind} is meant")
        return hits[0]


def objects(known, text):
    """`every job for each crew` as [(every, job), (each, crew)]. None when something in it is not a known thing."""
    out, rest = [], text.strip()
    while rest:
        m = re.match(rf"(?:(?:{LINK}) )?(?:(a|an|the same|the other|the|each other|each|every other|every|any other|any|all|some|no|another|different|that|this|at least one|one) )?(.+)$", rest, re.I)
        det, words = (m[1] or "").lower(), m[2]
        if re.match(r"(?:it|them|itself)(?: |$)", words):
            out.append(("it", None))
            rest = words.partition(" ")[2]
            continue
        parts = words.split()
        size = next((i for i in range(min(4, len(parts)), 0, -1) if known.kind(" ".join(parts[:i]))), 0)
        if not size:
            return None
        out.append((det, known.kind(" ".join(parts[:size]))))
        rest = " ".join(parts[size:])
        if rest and not re.match(rf"{LINK} ", rest):
            return None
    return out


def split(known, text):
    """`observing each telescope` as (record name, objects). None when no record fits the words."""
    words = text.split()
    for i in range(min(3, len(words)), 0, -1):
        found = known.find(" ".join(words[:i]))
        if found and words[i - 1].lower() not in SMALL:
            obj = objects(known, " ".join(words[i:]))
            if obj is not None:
                return found, obj
    return None


SAME = ("the", "that", "this", "the same", "it")


def named(store):
    """Whether the record holds the name of a thing, and not yes or no or an amount."""
    return store["value"] != "bool" and ".." not in store["value"]


def entry(store, params):
    return f"{store}[{','.join(params)}]"


# ---- first look: what things and records there are

def describing(text, passage):
    """Statements that name things: how many there are, what each keeps, what each has."""
    if asks(text):
        return None
    t = _plain(text)
    m = re.fullmatch(r"(?:there (?:are|is)|we have) (.+)", t, re.I)
    if m:
        items, out = re.split(r",? and |, ", m[1]), []
        for it in items:
            c = re.fullmatch(rf"(exactly |only |always |at most |never more than )?(?:({N})|(any number of|a few|a|an|some|several|many)) ({NP})", it, re.I)
            if not c or set(c[4].lower().split()) & SMALL or (c[3] or "").lower() in ("a", "an") and re.match(r"there are ", t, re.I):
                return None
            if c[3] and c[3].lower() not in ("any number of", "a", "an"):
                n = None
            else:
                n = number(c[2]) if c[2] else 1 if c[3].lower() in ("a", "an") else "any"
            out.append(Statement("count", dict(kind=one(c[4]), number=n, exact=bool(c[1])), passage, text))
        return out
    m = re.fullmatch(rf"{ONE} ({NP}) (?:records|keeps track of|knows|notes|tracks|sees) whether {IT} (?:is|are|has|have|can)(?: been)? (.+)", t, re.I)
    blind = None if m else re.fullmatch(rf"(?:nobody|no one) (?:sees|knows|can see|can tell) whether {ONE} ({NP}) (?:is|has)(?: been)? (.+)", t, re.I)
    if m or blind:
        m = m or blind
        word, others = _tail(m[2])
        if word:
            return [Statement("record", dict(name=name(word), index=(one(m[1]), *others), value="bool", held="nobody" if blind else 0,
                                             stem=tuple(stem(w) for w in word.split())), passage, text)]
    m = re.fullmatch(rf"{ONE} ({NP}) (?:records|keeps track of|knows|notes|tracks) (?:which|what) ({NP}) {IT} (?:is|has)(?: been)? (.+)", t, re.I)
    if m:
        word, others = _tail(m[3])
        if word:
            return [Statement("record", dict(name=name(word), index=(one(m[1]), *others), value=one(m[2]), held=0,
                                             stem=tuple(stem(w) for w in word.split())), passage, text)]
    m = re.fullmatch(rf"{ONE} ({NP}) (has|records|keeps|knows|sees) (?:an?|its(?: own)?) ({NP}) (?:from|between) ({N}) (?:to|and) ({N})(?:,? (?:and |which |that )?(?:starting|starts|begins|beginning) at ({N}))?", t, re.I)
    if m:
        low, high = number(m[4]), number(m[5])
        return [Statement("record", dict(name=name(m[3]), index=(one(m[1]),), value=f"{low}..{high}", held=None if m[2].lower() == "has" else 0,
                                         stem=tuple(stem(w) for w in m[3].split()), start=None if m[6] is None else number(m[6])), passage, text)]
    return None


def _tail(text):
    """`booked for each crew` as (booked, [crew]). The things come after `each`, so an unknown noun can be told from a verb."""
    m = re.fullmatch(r"((?:(?!each |a |an |any |every |the )[\w-]+ ){0,2}?[\w-]+?)((?: (?:(?:for|at|in|on|with|by|to|from|into) )?(?:each|a|an|any|every|the) (?:other )?" + NP + r")*)", text, re.I)
    if not m or set(m[1].lower().split()) <= SMALL:
        return None, ()
    word = re.sub(rf" {LINK}$", "", m[1].lower())
    return word, tuple(one(x) for x in re.findall(r"(?:each|a|an|any|every|the) (?:other )?(" + NP + r")(?= (?:for|at|in|on|with|by|to|from|into) | (?:each|a|an|any|every|the) |$)", m[2], re.I))


def learn(statements):
    """The names those statements bring."""
    known = Known()
    for s in statements:
        a = s.args
        if s.form == "count":
            known.kinds.add(a["kind"])
        elif s.form == "record":
            known.kinds |= set(a["index"]) | ({a["value"]} if a["value"] != "bool" and ".." not in a["value"] else set())
            known.stores.setdefault(a["name"], dict(index=a["index"], value=a["value"], held=a["held"], stem=a["stem"]))
    return known


# ---- second look: everything else, with those names known

def _plain(text):
    t = re.sub(r"\s+", " ", text).strip().rstrip(".,!?;:").strip()
    t = t.replace("\u2019", "'")
    for a, b in (("can't", "cannot"), ("don't", "do not"), ("mustn't", "must not"), ("isn't", "is not"), ("hasn't", "has not"), ("won't", "will not"), ("doesn't", "does not")):
        t = re.sub(a, b, t, flags=re.I)
    return t


def asks(text):
    """Whether it only asks. "Could you make a list?" is a request, "you may send it?" is not a permission."""
    return text.rstrip().endswith("?") and not re.match(r"\s*(?:please|could you|can you|would you|will you)\b", text, re.I)


def read(text, passage, known):
    """[Statement] for one sentence. Raises Unread, with the reason, when it fits no pattern."""
    if asks(text):
        raise Unread("it is a question, so it does not say that anything is so or allowed")
    found = describing(text, passage)
    if found:
        return found
    t, strength = _plain(text), "hard"
    m = re.match(r"(?:(ideally|preferably|if possible|i would prefer that|i would like it if)|(i think|i believe|we assume|probably|perhaps|maybe|i suppose|it seems)(?: that)?),? ", t, re.I)
    if m:
        t, strength = t[m.end():], "preferred" if m[1] else "supposed"
    if strength == "supposed":
        return [Statement("supposed", dict(says=t), passage, text, strength)]
    m = re.match(r"(limit|rule|fact|requirement|purpose|preference)\s*: ?", t, re.I)
    if m:
        t, strength = t[m.end():], "preferred" if m[1].lower() == "preference" else strength
        found = describing(t, passage)
        if found:
            return found
    if re.search(r" should ", f" {t} ") and strength == "hard":
        t, strength = re.sub(r"\bshould not\b", "must not", t), "unclear"
        t = re.sub(r"\bshould\b", "must", t)
    why = None
    for way in (_begins, _sees, _limit, _purpose, _happens, _move):
        try:
            got = way(t, known)
        except Unread as e:
            why = why or str(e)
            continue
        if got:
            return [Statement(f, a, passage, text, strength) for f, a in got]
    got = _asked(t, known)
    if got:
        return [Statement(f, a, passage, text, strength) for f, a in got]
    if strength == "preferred":
        return [Statement("preference", dict(says=t), passage, text, strength)]
    raise Unread(why or "it fits none of the sentence patterns that can be read")


def _begins(t, known):
    m = re.fullmatch(r"(?:at the start|at first|in the beginning|to begin with|initially),? (.+)", t, re.I)
    if not m:
        return None
    if re.fullmatch(r"(?:nothing is recorded|everything is empty|nothing has happened(?: yet)?)", m[1], re.I):
        return [("begin", dict(store="*", start="empty"))]
    n = re.fullmatch(rf"(no|every|each) ({NP}) {IS}(?: been)? (.+)", m[1], re.I)
    if n and known.kind(n[2]) and (got := split(known, n[3])):
        full = n[1].lower() != "no"
        if full and known.stores[got[0]]["value"] != "bool":
            raise Unread("a record that names a thing cannot start full")
        if full and any(det not in ("every", "each", "") for det, _ in got[1]):
            raise Unread("only some start that way, and a start is the same for all")
        return [("begin", dict(store=got[0], start="all" if full else "empty"))]
    n = re.fullmatch(rf"the ({NP})(?: of (?:each|every|the|a|an) ({NP}))? is ({N})", m[1], re.I)
    if n and (s := known.find(n[1])) and _whose(known, s, n[2]):
        return [("begin", dict(store=s, start=number(n[3])))]
    raise Unread("how it starts is not said in a way that can be read")


def _sees(t, known):
    m = re.fullmatch(rf"(nobody|no one) (?:sees|knows|can see|can tell) the ({NP})(?: of {ONE} (?P<of>{NP}))?", t, re.I) or \
        re.fullmatch(rf"({EACH}) (?P<of>{NP}) (?:sees|knows|can see) its (?:own )?({NP})", t, re.I)
    if not m:
        return None
    what = m[2] if m[1].lower().startswith("no") else m[3]
    if (s := known.find(what)) and _whose(known, s, m["of"]):
        return [("sees", dict(store=s, held="nobody" if m[1].lower().startswith("no") else 0))]


def _whose(known, store, noun):
    """Whether the record is kept for that thing. Nothing named leaves it to the record."""
    return noun is None or known.kind(noun) == known.stores[store]["index"][0]


def fill(scope, store, obj, subject, strict=False):
    """The members an entry is about: the subject, then the things named, then whatever is already in the talk.

    strict: inside a condition. There only members already named can be meant: "it is using any telescope" speaks of all
    of them at once, which the foundation's conditions cannot say.
    """
    s = scope.known.stores[store]
    where, left = [subject], list(obj)
    def place(kind, needed=True):
        hit = next((x for x in left if x[1] == kind or x[1] is None), None)
        if hit is None:
            return scope.that(kind) if needed else None
        left.remove(hit)
        if hit[0] in SAME or hit[1] is None:
            return scope.that(kind)
        if strict:
            raise Unread(f'"{hit[0]} {kind}" speaks of more than the one already named, which a condition cannot do')
        p = scope.new(kind)
        if "other" in hit[0] or hit[0] == "different":
            scope.apart += [(q, p) for q, k in scope.params.items() if k == kind and q != p]
        return p
    value = place(s["value"], needed=False) if named(s) else None
    where += [place(k) for k in s["index"][1:]]
    if left:
        raise Unread(f'"{left[0][1] or "it"}" has no place in what is recorded under "{store}"')
    return entry(store, where), value


def condition(scope, text):
    """`it is not using it and its level is below 3` in the foundation's own words."""
    out = []
    for piece in re.split(r" and (?=(?:it|its|the|he|she|they) )", text.strip()):
        out.append(_atom(scope, piece))
    return " and ".join(out) if len(out) == 1 else " and ".join(f"({x})" if " or " in x else x for x in out)


def _atom(scope, text):
    known = scope.known
    m = re.fullmatch(rf"(?:the|its) ({NP})(?: of (?:the|that) ({NP}))? (?:is|stays|has been) (.+)", text, re.I)
    if m and (s := known.find(m[1])) and ".." in known.stores[s]["value"]:
        return _measure(scope, s, m[2], m[3])
    m = re.fullmatch(rf"(?:{IT}|the ({NP})) {IS}(?: been)? (not already |not yet |no longer |not |already |no |nothing )?(.+)", text, re.I)
    if not m:
        raise Unread(f'the condition "{text}" cannot be read')
    subject = scope.that(known.kind(m[1])) if m[1] and known.kind(m[1]) else None if m[1] else scope.subject
    if subject is None:
        raise Unread(f'the condition "{text}" is about something that was not named')
    said, no = m[3], (m[2] or "").strip().lower()
    if no == "no":                                      # "it has no job booked for the crew"
        k = re.match(rf"({NP}) (.+)$", said)
        words = said.split()
        size = next((i for i in range(min(3, len(words) - 1), 0, -1) if known.kind(" ".join(words[:i]))), 0)
        if not k or not size:
            raise Unread(f'the condition "{text}" cannot be read')
        said = " ".join(words[size:])
    got = split(known, said)
    if not got:
        raise Unread(f'nothing is recorded under the words "{said}"')
    store, obj = got
    s = known.stores[store]
    if s["index"][0] != scope.params[subject]:
        raise Unread(f'"{store}" is not recorded for a {scope.params[subject]}')
    names = named(s)
    if names and obj and obj[0][1] == s["value"] and obj[0][0] in ("a", "an", "any", "some", ""):
        obj, some = obj[1:], True                       # "has booked a job": any job at all
    else:
        some = names and not (obj and obj[0][1] in (s["value"], None))
    where, value = fill(scope, store, obj, subject, strict=True)
    if names:
        return f"{where} {'==' if no and no != 'already' else '!='} None" if some else f"{where} {'!=' if no and no != 'already' else '=='} {value}"
    return f"not {where}" if no and no != "already" else where


def _measure(scope, store, of, said):
    """`below 3`, `at least the capacity of the tank`: an amount against a number or another amount."""
    kind = scope.known.stores[store]["index"][0]
    if of and scope.known.kind(of) != kind:
        raise Unread(f'"{store}" is not an amount of a {of}')
    p = scope.that(kind)
    m = re.fullmatch(rf"between ({N}) and ({N})", said, re.I)
    if m:
        return f"{store}[{p}] >= {number(m[1])} and {store}[{p}] <= {number(m[2])}"
    for words, sign in CMP:
        m = re.fullmatch(rf"({words}) ?(?:({N})|(?:the|its) ({NP})(?: of (?:the|that|its) {NP})?)", said, re.I)
        if m:
            if m[1].lower().startswith(("not ", "never ")) and sign in "<>":
                sign = OPPOSITE[sign]
            if m[2]:
                return f"{store}[{p}] {sign} {number(m[2])}"
            other = scope.known.find(m[3])
            if other and ".." in scope.known.stores[other]["value"] and scope.known.stores[other]["index"] == (kind,):
                return f"{store}[{p}] {sign} {other}[{p}]"
    raise Unread(f'the amount "{said}" cannot be read')


def _subject(scope, noun):
    kind = scope.known.kind(noun)
    if not kind:
        raise Unread(f'"{noun}" is not one of the things described')
    scope.subject = scope.new(kind)
    return scope.subject


def _move(t, known):
    m = re.fullmatch(rf"(?:{ONE}|{EACH}) ({NP}) (?:can|may|is able to|is allowed to) (.+?)(?:,? (?:(?:but )?only )?(if|when|while|as long as|unless) (.+?))?(?:,? (?:and then|after which) (.+))?", t, re.I)
    if not m or re.match(r"(?:not|never|be|always|only) ", m[2] + " ", re.I) or not known.kind(m[1]):
        return None
    scope = Scope(known)
    who = _subject(scope, m[1])
    does, sets, needs = m[2], {}, []
    k = re.fullmatch(rf"(raise|increase|lower|decrease|reduce) (?:the|its) ({NP})(?: of (?:a|an|the|any|each) ({NP}))? by ({N})", does, re.I) or None
    put = None if k else re.fullmatch(rf"(set|reset) (?:the|its) ({NP})(?: of (?:a|an|the|any|each) ({NP}))? to ({N})", does, re.I)
    if k or put:
        k = k or put
        store = known.find(k[2])
        if not store or ".." not in known.stores[store]["value"]:
            raise Unread(f'"{k[2]}" is not an amount that was described')
        kind = known.stores[store]["index"][0]
        if k[3] and known.kind(k[3]) != kind or not k[3] and kind != scope.params[who]:
            raise Unread(f'it is not clear whose {k[2]} is meant')
        p = scope.new(kind) if k[3] else who
        sign = {"r": "+", "i": "+", "l": "-", "d": "-"}.get(k[1][0].lower()) if k[1].lower() != "reduce" else "-"
        sets[f"{store}[{p}]"] = str(number(k[4])) if put else f"{store}[{p}] {sign} {number(k[4])}"
    else:
        k = re.fullmatch(r"(start|begin|stop|finish|end|quit|cease|clear|drop|undo) (?:to )?(?:what (?:it|he|she|they) (?:is|has) )?(.+)", does, re.I)
        first = split(known, does)
        if first:
            k = None                                    # the writer's own verb comes first, even when it is a word such as `drop`
        got = split(known, k[2]) if k else first
        if not got:
            raise Unread(f'nothing is recorded that "{does}" would change')
        store, obj = got
        s = known.stores[store]
        if ".." in s["value"] or s["index"][0] != scope.params[who]:
            raise Unread(f'"{store}" is not something a {scope.params[who]} changes that way')
        off = k and k[1].lower() not in ("start", "begin")
        obj = [("a" if det in ("the", "each", "every", "all") else det, kind) for det, kind in obj]
        if s["value"] == "bool":
            where, _ = fill(scope, store, obj, who)
            needs += [where] if off else [f"not {where}"] if k else []
            sets[where] = "False" if off else "True"
        else:
            where, value = fill(scope, store, obj, who)
            if not off and value is None:
                raise Unread(f'it is not said which {s["value"]} is recorded')
            if off and value is not None:
                needs.append(f"{where} == {value}")
            elif off:
                needs.append(f"{where} != None")
            sets[where] = "None" if off else value
    if m[4]:
        asks = condition(scope, m[4])
        needs += [f"not ({asks})"] if m[3].lower() == "unless" else asks.split(" and ") if " or " not in asks else [asks]
    if m[5]:
        for piece in re.split(r" and (?=(?:it|its|the) )", m[5]):
            where, value = _effect(scope, piece)
            sets[where] = value
    needs = [f"{a} != {b}" for a, b in scope.apart] + needs
    return [("move", dict(name=_title(does), params=dict(scope.params), by=[who], needs=list(dict.fromkeys(needs)), sets=sets))]


def _effect(scope, text):
    known = scope.known
    m = re.fullmatch(rf"(?:the|its) ({NP})(?: of (?:the|that) {NP})? (?:(rises|goes up|increases|falls|goes down|drops|decreases) by|becomes) ({N})", text, re.I)
    if m and (s := known.find(m[1])) and ".." in known.stores[s]["value"]:
        where = f"{s}[{scope.that(known.stores[s]['index'][0])}]"
        return where, str(number(m[3])) if not m[2] else f"{where} {'+' if m[2].lower() in ('rises', 'goes up', 'increases') else '-'} {number(m[3])}"
    got = _atom(scope, text)
    if got.startswith("not "):
        return got[4:], "False"
    if " == " in got:
        return tuple(got.split(" == "))
    if " != " in got or " " in got:
        raise Unread(f'what "{text}" changes cannot be read')
    return got, "True"


def _happens(t, known):
    m = re.fullmatch(rf"(?:(?:at any time|by itself|sooner or later|eventually),? )?the ({NP}) of ({ONE}|{EACH}) ({NP}) (may|can|will) (rise|grow|increase|go up|fall|drop|decrease|go down)(?: by ({N}))?(?: (if|when|while) (.+))?", t, re.I)
    if not m or not known.find(m[1]):
        return None
    if not m[6]:
        raise Unread(f'it is not said by how much the {m[1]} changes')
    scope, store = Scope(known), known.find(m[1])
    p = _subject(scope, m[3])
    if known.stores[store]["index"] != (scope.params[p],) or ".." not in known.stores[store]["value"]:
        raise Unread(f'"{m[1]}" is not an amount of a {m[3]}')
    sign = "+" if m[5].lower() in ("rise", "grow", "increase", "go up") else "-"
    return [("move", dict(name=_title(f"{m[1]} {m[5]}s"), params=dict(scope.params), by=[], sure=m[4].lower() == "will",
                          needs=[condition(scope, m[8])] if m[8] else [], sets={f"{store}[{p}]": f"{store}[{p}] {sign} {number(m[6])}"}))]


def _title(text):
    """A name for a move out of its own words, without the small ones."""
    return " ".join(w for w in text.lower().split() if w not in SMALL) or text.lower()


def _limit(t, known):
    m = re.fullmatch(rf"(?:at most|no more than|only|never more than) one ({NP}) (?:may|can|must|is allowed to)(?: ever)? (?:(?:be|have)(?: been)? )?(.+?){TOGETHER}?", t, re.I)
    if m and known.kind(m[1]):
        return [("limit", _apart(known, m[1], m[2], "at most one"))]
    m = re.fullmatch(rf"(no two|two) (?:different )?({NP}) (may not|must not|must never|cannot|can never|may never|may|can|must)(?: ever)? (?:(?:be|have)(?: been)? )?(.+?){TOGETHER}?", t, re.I)
    if m and known.kind(m[2]):
        if (m[1].lower() == "no two") == (m[3].lower() in ("may", "can", "must")):
            return [("limit", _apart(known, m[2], m[4], "no two"))]
        return None
    m = re.fullmatch(rf"(no|a|an|the same|each|every) ({NP}) (may|can|must never|must not|may not|may never|cannot|can never)(?: ever)? be (.+?) by (?:more than one|two|two different) ({NP})((?: {LINK} the same (?!time){NP})?){TOGETHER}?", t, re.I)
    if m and known.kind(m[2]) and (m[1].lower() == "no") == (m[3].lower() in ("may", "can")):
        return [("limit", _apart(known, m[5], f"{m[4]} the same {m[2]}{m[6]}", "no two"))]
    m = re.fullmatch(rf"the ({NP}) of ({ONE}|{EACH}) ({NP}) (must|may|can|cannot)(?: (never|not|always))? (.+)", t, re.I)
    if m and known.find(m[1]) and ".." in known.stores[known.find(m[1])]["value"] and not re.match(r"(?:always )?be able to ", m[6]):
        no = (m[5] or "").lower() in ("never", "not") or m[4].lower() == "cannot"
        if m[4].lower() in ("may", "can") and not no:
            return None
        return [("limit", _bound(known, m[1], m[3], m[6], no))]
    m = re.fullmatch(rf"({ONE}|{EACH}|no) ({NP}) (must never|must not|may not|may never|cannot|can never|may|can|must)(?: only)?( always)? (?:(?:be|have)(?: been)? )?(.+?) (only while|only if|only when|while|if|when|unless) (.+)", t, re.I)
    if m and known.kind(m[2]):
        scope = Scope(known)
        who = _subject(scope, m[2])
        got = split(known, m[5])
        if not got:
            raise Unread(f'nothing is recorded under the words "{m[5]}"')
        obj = [("a" if d in ("the", "each", "every") else d, k) for d, k in got[1]]
        if m[3].lower() in ("may", "can") and m[1].lower() != "no" and not re.search(r" (?:may|can)(?: only)?(?: always)? (?:be|have) ", t, re.I):
            return None                                 # what may be done is a move, and what may be the case is a limit
        first, value = fill(scope, got[0], obj, who)
        first = first if known.stores[got[0]]["value"] == "bool" else f"{first} != None" if value is None else f"{first} == {value}"
        then = condition(scope, m[7])
        same = "".join(f"{a} == {b} or " for a, b in scope.apart)
        never = m[1].lower() == "no" or m[3].lower() not in ("may", "can", "must")
        only = " only " in f" {t.lower()} " or m[6].lower() == "unless" and never
        if only and (not never or m[6].lower() == "unless"):
            return [("limit", dict(params=dict(scope.params), holds=same + f"not {_wrap(first)} or ({then})"))]
        if never and not only:
            return [("limit", dict(params=dict(scope.params), holds=same + f"not {_wrap(first)} or not ({then})"))]
        raise Unread("it is not clear which of the two has to give way")
    m = re.fullmatch(rf"({ONE}|{EACH}|no) ({NP}) (must never|must not|may not|may never|cannot|can never|may|can)(?: ever)? (?:(?:be|have)(?: been)? )?(.+)", t, re.I)
    if m and known.kind(m[2]) and (m[1].lower() == "no") == (m[3].lower() in ("may", "can")):
        scope = Scope(known)
        who, got = _subject(scope, m[2]), split(known, m[4])
        if not got:
            raise Unread(f'nothing is recorded under the words "{m[4]}"')
        where, value = fill(scope, got[0], [("a" if d in ("the", "each", "every") else d, k) for d, k in got[1]], who)
        if known.stores[got[0]]["value"] != "bool":
            where = f"{where} == {value or 'None'}" if value else f"({where} != None)"
        return [("limit", dict(params=dict(scope.params), holds="".join(f"{a} == {b} or " for a, b in scope.apart) + f"not {_wrap(where) if value else where}"))]
    return None


def _wrap(f):
    return f if " " not in f else f"({f})"


def _apart(known, noun, said, how):
    """Two different members are never both so. With names recorded, never the same or never different ones."""
    got = split(known, said)
    if not got:
        raise Unread(f'nothing is recorded under the words "{said}"')
    store, obj = got
    s, kind = known.stores[store], known.kind(noun)
    if s["index"][0] != kind or ".." in s["value"]:
        raise Unread(f'"{store}" is not recorded for a {noun}')
    scope = Scope(known)
    a, b = scope.new(kind), scope.new(kind)
    dets = {k: d for d, k in obj}
    if named(s) and dets.get(s["value"]) not in ("the same", "different", "a", "an"):
        raise Unread(f'it is not said whether they may not have the same {s["value"]} or different ones')
    if named(s) and how == "at most one" and dets[s["value"]] == "different":
        raise Unread("one alone cannot be different")
    rest = [k for k in s["index"][1:]]
    if any(dets.get(k) is None for k in rest) or any(k not in (*rest, s["value"]) for k in dets):
        raise Unread("it is not said for which " + ", ".join(k for k in rest if k not in dets) if rest else "there is one thing too many")
    if how == "no two" and any(dets[k] in ("different", "another") or dets[k] in ("a", "an", "") for k in rest):
        raise Unread("it is not said whether the same one is meant or any one at all")
    if any(dets[k] in ("any", "every", "all") for k in rest):
        raise Unread("it is not clear whether each one is meant or all of them together. Say: at most one ... each ... at a time")
    where = [scope.new(k) for k in rest]
    x, y = entry(store, [a, *where]), entry(store, [b, *where])
    if not named(s):
        both = f"not {x} or not {y}"
    else:
        both = f"{x} == None or {y} == None" + {"different": f" or {x} == {y}", "the same": f" or {x} != {y}"}.get(dets[s["value"]], "")
    return dict(params=dict(scope.params), holds=f"{a} == {b} or {both}")


def _bound(known, amount, noun, said, no):
    scope, store = Scope(known), known.find(amount)
    _subject(scope, noun)
    said = re.sub(r"^(?:be|stay|remain|lie|be kept|go|get|rise|fall|drop) ", "", said, flags=re.I)
    said = re.sub(r"^(?:exceed|pass) ", "above ", said, flags=re.I)
    low, high = map(int, known.stores[store]["value"].split(".."))
    m = re.fullmatch(rf"reach ({N})", said, re.I)
    if m:
        if not no:
            raise Unread("it is not said whether it must get there or be able to")
        n = number(m[1])
        if n not in (low, high):
            raise Unread(f"it is not said from which side {n} must not be reached. Say above or below")
        return dict(params=dict(scope.params), holds=f"{store}[{scope.subject}] {'<' if n == high else '>'} {n}")
    f = _measure(scope, store, noun, said)
    m = re.fullmatch(r"(\S+) (\S+) (\S+)", f)
    if no and not m:
        raise Unread("a range that must not be entered cannot be read")
    return dict(params=dict(scope.params), holds=f"{m[1]} {OPPOSITE[m[2]]} {m[3]}" if no else f)


def _purpose(t, known):
    alone = re.search(ALONE, t, re.I)
    t = t[:alone.start()] + t[alone.end():] if alone else t
    always = re.search(r" (?:always|at any point|at all times|from any situation)\b", t, re.I)
    t = t[:always.start()] + t[always.end():] if always else t
    m = re.fullmatch(rf"the ({NP}) of ({EACH}|some|a|an|at least one) ({NP}) must be able to (?:reach|become|be|get to) ({N})", t, re.I)
    if m and known.find(m[1]):
        scope = Scope(known)
        p = _subject(scope, m[3])
        some = not re.fullmatch(EACH, m[2], re.I)
        return [("purpose", _reach({} if some else dict(scope.params), dict(scope.params) if some else {}, f"{known.find(m[1])}[{p}] == {number(m[4])}", alone, always, [p]))]
    front = re.match(rf"for (({EACH}) .+?), ?", t, re.I)
    scope, each = Scope(known), {}
    if front:
        t = t[front.end():]
        for bit in re.split(r",? and ", front[1]):
            got = objects(known, bit)
            if not got or len(got) != 1 or not re.fullmatch(EACH, got[0][0], re.I):
                return None
            each[scope.new(got[0][1])] = got[0][1]
    m = re.fullmatch(rf"({EACH}|some|a|an|at least one) ({NP}) (?:must|has to|needs to) be able to (?:come to )?(.+)", t, re.I)
    if not m or not known.kind(m[2]):
        return None
    passive = re.fullmatch(rf"be (.+?) by ({EACH}|some|a|an|at least one) ({NP})((?: {LINK} .+)?)", m[3], re.I)
    if passive and split(known, passive[1]) and known.kind(passive[3]):
        subject, det, said = passive[3], passive[2], f"{passive[1]} {m[1]} {m[2]}{passive[4]}"
    else:
        subject, det, said = m[2], m[1], re.sub(r"^(?:be|have)(?: been)? ", "", m[3])
    said = re.sub(r"^(?:start|begin) (?:to )?", "", said)
    got = split(known, said)
    if not got:
        raise Unread(f'nothing is recorded under the words "{said}"')
    store, obj = got
    s, some = known.stores[store], {}
    if s["index"][0] != known.kind(subject) or ".." in s["value"]:
        raise Unread(f'"{store}" is not recorded for a {subject}')
    if not passive and not re.fullmatch(EACH, det, re.I) and any(re.fullmatch(EACH, d, re.I) for d, _ in obj):
        raise Unread("it is not clear whether one must be able to do all of them. Say: for every ..., some ... must be able to ...")
    who = _subject(scope, subject)
    (each if re.fullmatch(EACH, det, re.I) else some)[who] = scope.params[who]
    obj = list(obj)
    def place(kind):
        hit = next((x for x in obj if x[1] == kind), None)
        if hit:
            obj.remove(hit)
        if hit is None or hit[0] in ("the", "that", "this"):
            return scope.that(kind)
        p = scope.new(kind)
        (each if hit[0] in ("each", "every", "any", "all", "every other", "any other", "each other") else some)[p] = kind
        if "other" in hit[0]:
            scope.apart += [(q, p) for q, k in scope.params.items() if k == kind and q != p]
        return p
    names = named(s)
    if names and not any(k == s["value"] for _, k in obj) and s["value"] not in scope.params.values():
        raise Unread(f'it is not said which {s["value"]} is meant')
    value = place(s["value"]) if names else None
    if any(k is None for _, k in obj):                  # "for each telescope, some site must be able to use it"
        obj = [x for x in obj if x[1] is not None]
    where = entry(store, [who, *(place(k) for k in s["index"][1:])])
    if obj:
        raise Unread(f'"{obj[0][1]}" has no place in what is recorded under "{store}"')
    same = "".join(f"{a} == {b} or " for a, b in scope.apart)
    return [("purpose", _reach(each, some, same + (f"{where} == {value}" if names else where), alone, always, [who]))]


def _reach(each, some, reach, alone, always, who):
    return dict(each=each, some=some, reach=reach, **(dict(alone=who) if alone else {}), **(dict(always=True) if always else {}))


# ---- what is wanted, for whom, by when, and what may be done

DAY = r"today|tomorrow|(?:next )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|\d{4}-\d\d-\d\d|\d{1,2}/\d{1,2}/\d{4}"
CLOCK = r"noon|midnight|\d{1,2}(?::\d\d)? ?[ap]\.?m\b\.?|\d{1,2}:\d\d"
ZONED = r"UTC|GMT|[A-Z][A-Za-z_]+/[A-Z][A-Za-z_/]+|[+-]\d\d:?\d\d|[A-Z]{2,5}"
WHEN = re.compile(rf",? (?:by|before|no later than|until) (?:(?P<c1>(?i:{CLOCK}))(?: (?P<z1>{ZONED})\b)?(?:,? (?:on )?(?P<d1>(?i:{DAY})))?|(?P<d2>(?i:{DAY}))(?:,? (?:at )?(?P<c2>(?i:{CLOCK})))?)(?: \(?(?P<z2>{ZONED})\)?)?$")


def when(text):
    """(the text without its deadline, the deadline). A zone or a day nobody gave stays None."""
    m = WHEN.search(" " + text)
    if not m:
        return text, None
    clock = _clock(m["c1"] or m["c2"]) or ("00:00" if re.match(r",? before ", m[0], re.I) else None)       # before a day is before it begins
    return (" " + text)[:m.start()].strip(), dict(clock=clock, day=(m["d1"] or m["d2"] or "").lower() or None, zone=m["z1"] or m["z2"])


def _clock(said):
    if not said:
        return None
    s = said.lower().replace(".", "").replace(" ", "")
    if s in ("noon", "midnight"):
        return "12:00" if s == "noon" else "24:00"
    m = re.fullmatch(r"(\d{1,2})(?::(\d\d))?([ap]m)?", s)
    hour, minute = int(m[1]), int(m[2] or 0)
    if m[3]:
        if not 1 <= hour <= 12:
            raise Unread(f'"{said}" is not a time of day')
        hour = hour % 12 + (12 if m[3] == "pm" else 0)
    if hour > 23 or minute > 59:
        raise Unread(f'"{said}" is not a time of day')
    return f"{hour:02d}:{minute:02d}"


def _thing(text):
    return re.sub(r"^(?:a|an|the|me|us|some) ", "", text.strip().lower())


def _asked(t, known):
    """The parts of the goal: outputs, deadline, reader, cost of a mistake, and what may or may not be done."""
    if re.fullmatch(r"(?:hello|hi|dear .{1,40}|thanks.{0,40}|thank you.{0,40}|(?:kind |best )?regards.{0,40})", t, re.I):
        return [("courtesy", {})]
    m = re.match(r"(deliverable|deadline|audience|outcome|loss|if wrong)\s*: ?(.+)", t, re.I)
    if m:
        label, v = m[1].lower(), m[2]
        if label == "deadline":
            left, due = when("by " + v)
            if left or not due:
                raise Unread("the deadline cannot be read")
            return [("deadline", due)]
        if label == "deliverable":
            return [("deliverable", _output(v, known) | dict(reader=None, says=_thing(v)))]
        if label == "outcome":
            _turns(v)
        return [({"loss": "loss", "if wrong": "loss"}.get(label, label), dict(says=_thing(v)))]
    m = re.fullmatch(r"(?:the deadline is|(?:i|we) need (?:it|this)) (.+)", t, re.I)
    if m:
        left, due = when(m[1] if re.match(r"(?:by|before|no later than) ", m[1]) else "by " + m[1])
        return None if left or not due else [("deadline", due)]
    m = re.fullmatch(r"(?:if (?:this|it|the result|the answer) (?:is wrong|goes wrong|fails),? |the worst (?:outcome|result|thing) (?:is|would be) (?:that )?|a (?:mistake|wrong answer|bad result|error) (?:would|will|could) )(.+)", t, re.I)
    if m:
        return [("loss", dict(says=m[1].lower()))]
    m = re.fullmatch(r"(?:this|it|the result) is for (.+)", t, re.I)
    if m:
        return [("audience", dict(says=_thing(m[1])))]
    m = re.fullmatch(rf"(?:please )?{SAY_NO} (\w+)(?: (.+))?", t, re.I)
    if m:
        return [("forbid", dict(does=stem(m[1]), what=_thing(m[2] or "it"), says=f"{m[1]} {m[2] or ''}".strip().lower()))]
    m = re.fullmatch(r"you (?:may|can|are allowed to|have my permission to) (?!only |not |never |also |just )(\w+)(?: (.+?))?(?: to (.+))?", t, re.I)
    if m:
        return [("allow", dict(does=stem(m[1]), what=_thing(m[2] or "it"), to=_thing(m[3]) if m[3] else None, says=_free(t).lower()))]
    body, due = when(re.sub(r"^(?:please|could you|can you|would you)(?: please)? ", "", t, flags=re.I))
    extra = [("deadline", due)] if due else []
    m = re.fullmatch(rf"({SENDS}) (?!me |us )(.+?) to (?!me$|us$)(.+)", body, re.I)
    if m:
        return [("allow", dict(does=stem(m[1]), what=_thing(m[2]), to=_thing(m[3]), says=_free(body).lower())), *extra]
    m = re.fullmatch(r"(?:i|we) (?:want|need|would like) (?!to |you )(.+)", body, re.I)
    if m:
        return [("deliverable", _output(m[1], known)), *extra]
    m = re.fullmatch(r"(?:i|we) (?:want|need|would like) (?:to |you to )(.+)", body, re.I)
    if m:
        _turns(m[1])
        return [("outcome", dict(says=m[1].lower())), *extra]
    body = re.sub(rf"^use .+? to (?={MAKES} )", "", body, flags=re.I)
    if re.match(rf"{MAKES} ", body, re.I):
        out = []
        for piece in re.split(rf",? and (?={MAKES} )", body, flags=re.I):
            m = re.fullmatch(rf"{MAKES} (?:(me|us) )?(.+)", piece, re.I)
            if not m:
                return None
            out.append(("deliverable", _output(m[2], known)))
        return out + extra
    return None


def _free(text):
    """A permission as said, or a refusal. A condition cannot be kept here, and dropping it would allow more than was said."""
    if re.search(r"\b(?:if|unless|when|while|once|until|till|after|before|but|except|excluding|only|provided|providing|as long as|subject to|with my|without|not|never|no|nobody|nothing|none)\b", text, re.I):
        raise Unread("a permission with a condition or an exception cannot be read. Give it plainly, or not at all")
    return text


def _turns(text):
    if m := re.search(rf"\b(?:but|unless|except|however)\b|\band (?:do not|never|{SENDS}(?= (?:it|them|this|that)\b))", text, re.I):
        raise Unread(f'"{m[0]}" begins something else. Say it in a sentence of its own')


def _output(text, known):
    """What is to be made, and for whom. Words that turn it round, or are no thing to make, are not passed off as a thing."""
    _turns(text)
    if re.match(r"(?:sure|certain|to|no|not|nothing|none|never|that|nobody)\b", text.strip(), re.I) or re.search(r"\b(?:not|never|nobody|without \w+ing)\b", text, re.I):
        raise Unread(f'"{text}" does not name something to make')
    m = re.fullmatch(r"(.+?) for (me|us|my .+|our .+|the .+)", text.strip(), re.I)
    if m and m[2].lower().startswith("the ") and known.kind(_thing(m[2])):          # a plan for the machines is about them, not to them
        m = None
    return dict(says=_thing(m[1]), reader=None if m[2].lower() in ("me", "us") else _thing(m[2])) if m else dict(says=_thing(text), reader=None)
