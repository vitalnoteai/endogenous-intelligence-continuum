"""Reads settings out of a message by grammar: the small words that carry structure in English, and the sorts of the others.

Each finding says which rule made it and which words it rests on. A rule is a guess with a track record, kept in
`experience.py`, and that record is where its confidence comes from. What a message only hints at is mostly missed here.
A stronger reader is any object with `read(message, before, today) -> list of Found`; see `Mind.readers` in mind.py.
"""
from dataclasses import dataclass
from datetime import date, timedelta
import re

from .knowledge import is_a, kinds
from .words import base, common, content, meaning, near, share, sorts

STATED, IMPLIED = "stated", "implied"


@dataclass(frozen=True)
class Found:
    setting: str
    value: object
    how: str                      # stated: it is in the words. implied: it is concluded from them
    rule: str
    basis: str                    # the words it rests on
    chance: float | None = None   # how likely it is right before its rule has a record of its own
    usual: bool = False           # a guess that rests on no word of the message


SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“])|\n+")
ABOUT = {                         # verbs that say what should exist afterwards; others go to the nearest of these in the dictionary
    "make": "write build design draft create compose prepare produce draw paint develop code generate translate cook sew", "invent": "invent devise conceive",
    "fix": "fix repair debug restore cure resolve mend correct unblock", "improve": "improve reduce shorten cut speed optimize simplify increase lower upgrade tidy strengthen",
    "predict": "predict forecast estimate project anticipate", "prevent": "prevent avoid protect block", "decide": "choose decide compare pick recommend rank select",
    "plan": "plan organize schedule arrange coordinate", "learn": "teach train coach", "discover": "investigate prove test explore study measure research examine disprove",
    "run": "send stop start turn run monitor order book pay post deliver call operate watch", "agree": "agree negotiate reconcile mediate",
    "explain": "explain describe clarify summarize", "answer": "answer tell say show list define calculate"}
VERBS = {v: k for k, vs in ABOUT.items() for v in vs.split()}
DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
MONTHS = "january february march april may june july august september october november december".split()
NUMBERS = dict(a=1, an=1, one=1, two=2, three=3, four=4, five=5, six=6, seven=7, eight=8, nine=9, ten=10, twelve=12)
MONTH = "(?:" + "|".join(m[:3] + (f"(?:{m[3:]})?" if m[3:] else "") for m in MONTHS) + ")"
WHEN = (rf"(?:the )?(?:end of (?:the |this |next )?(?:day|week|month|year)|(?:next |this |coming )?(?:{'|'.join(DAYS)}|week|month|year)|tonight|today|tomorrow|noon|midnight|"
        rf"{MONTH}\.? \d{{1,2}}(?:st|nd|rd|th)?(?:,? \d{{4}})?|\d{{1,2}}(?:st|nd|rd|th)? (?:of )?{MONTH}(?: \d{{4}})?|\d{{4}}-\d\d-\d\d|first of (?:the|each) month|\d{{1,2}}(?::\d\d)? ?(?:am|pm))")
DUE = [re.compile(p, re.I) for p in (
    rf"\b(?:by|before|due|until|no later than|not later than|due on|on)\s+(?:the (?:guests|start|end)[^.,;]*?\s)?({WHEN})\b", rf"\bdeadline[^.]*?({WHEN})\b",
    rf"(?<=\s)((?:next|this|coming) (?:{'|'.join(DAYS)}))\b", rf"\b(?:within|in (?:the next )?)\s*((?:\d+|{'|'.join(NUMBERS)}) (?:hour|day|week|month)s?)\b(?! (?:old|long|ago))", r"\b(tonight|tomorrow|today|right now|immediately|asap)\b", rf"\bbefore\b[^.,;]*?\bon ({WHEN})\b")]
HARD = re.compile(r"\b(must not|mustn't|must|never|has to|have to|cannot|can't be|may not|not allowed|no more than|at most|at least|nobody|no one|not? (?:be )?(?:more|less|longer) than|"
                  r"(?:under|below|within) (?=[\d$€£])|without|nothing but|respects?|even (?:when|if)|with no|and no|stay(?:s)? (?:above|below|under|within)|don't|do not|no longer than)\b", re.I)
SOFT = re.compile(r"\b(ideally|preferably|if possible|try to|prefer|would be nice|rather not|avoid)\b", re.I)
NOW = re.compile(r"\b(?:currently|at the moment|right now|so far|these days|nowadays|today)\b|\b(?:we|i|they) (?:now|still|always|usually) \w+", re.I)
TRIED = re.compile(r"\b(?:we|i|they)(?:'ve| have)? (?:already |once )?tried (?!to\b)([^.;!?]+?)(?=,? (?:but|and|which)\b|[.;!?]|$)", re.I)
REASON = re.compile(r"(?:,\s*|\s)(?:because|so that|in order to|since(?! (?:yesterday|last|then|\d))|given that|so (?=(?:i|we|they|he|she|it|people|you|villages|[a-z]+s) [a-z' ]*?(?:can|don't|do not|will|won't|could|know|knows)\b)|as (?=(?:i|we|they|it|he|she)\b))\s*([^.;!?]+)", re.I)
NEED = re.compile(r"\b(?:i|we) (?:need|want|have) (?:to|it (?:to|for)|this (?:to|for))\s+([^.;!?]+)", re.I)
TOO = re.compile(r"\b(?:is|are|it's|takes|runs?) (?:way |far |much )?too [^.;!?]+", re.I)
TO_WHOM = re.compile(r"\b(for|to)\s+((?:(?:my|our|the|a|an|his|her|their|your|new|young|newborn|\w+['’]s?|[a-z]+-year-old)\s+)*)([a-z]+(?:-[a-z]+)*)((?:\s+[a-z]+){0,2})", re.I)
EVENTS = dict(offline=r"(?:network|internet|connection|wi-?fi|signal|server|scanner|system)[^.,;]{0,20}\b(?:down|drops?|fails?|out|lost|offline)|\boffline\b|without (?:internet|a connection|power)",
              rush=r"\bat once\b|\bpeak\b|\brush\b|\bcrowds?\b", weather=r"\b(?:storm|flood|heavy rain|hurricane|earthquake|blizzard|salt air|heat ?wave)s?\b",
              attack=r"\b(?:hack|steal|abuse|fraud|attack|cheat)\w*\b", shortage=r"\b(?:shortage|run(?:s|ning)? (?:out|short|low)|without (?:power|supplies|staff))\b",
              parts=r"\b(?:wears? out|breaks? down|part fails|battery dies)\b", copies=r"\b(?:restored?|backup)\b", mistakes=r"\b(?:mistakes?|errors?|typos?|forgets?)\b")
STARTS = dict(
    approve=r"(?:yes|yep|yeah|ok|okay|sure|approved?|agreed|go ahead|sounds good|do it|perfect|great|correct|exactly|that works)\b",
    correct=r"(?:no\b(?! \w+ (?:can|may|is|should))|not\b|nope|actually|i meant|i said|wrong|instead|rather|sorry,|that's not|that is not|correction)",
    inform=r"(?:fyi|for your information|just so you know|for the record|note that|heads up|by the way)\b",
    explore=r"(?:let'?s (?:explore|think|talk|discuss|brainstorm|consider|look)|i (?:wonder|am wondering|'?m wondering)|i(?:'ve| have) been wondering|i(?:'m| am) curious|explore)\b",
    propose=r"(?:what if|how about|what about|why not|why don't we|let'?s|we (?:could|should|might)|maybe (?:we|i|you)|perhaps|i (?:think|suggest|propose|believe) .*\b(?:should|could)\b|i (?:suggest|propose))")
STARTS = {k: re.compile(p, re.I) for k, p in STARTS.items()}
ASKS = re.compile(r"^(?:who|what|when|where|why|how|which|whose|is|are|am|do|does|did|can|could|will|would|should|has|have|may)\b", re.I)
POLITE = re.compile(r"^(?:please|kindly|(?:can|could|would|will) you(?: please)?|i(?:'d| would) like you to|i (?:want|need) you to|help (?:me|us)(?: to)?|(?:i|we) (?:want|need) to|go and)\s+", re.I)


WISH = re.compile(r"^(?:(?:so|and|but|now|also),? )?(?:i|we|my [\w-]+|our [\w-]+)(?: (?:really|also|now|still|just))?(?:'d like| would (?:like|love)| (?:need|want|wants|needs|have|has|am looking for|are looking for))\s+(.+)", re.I)
TOLD = re.compile(r"^(?:me |us |\w+ |(?:my|our|the|all|every) (?:[\w-]+ ){1,4}?)?to (\w+.*)", re.I)       # "want the nurses to stop missing": the verb is what is wanted
PAIR = re.compile(r"^([a-z]+) (?:(?:it|this|that|them) )?(up|out|down|off|together|over|back|away|in|on)(?: with)?\b", re.I)


def wished(sentence):
    """What a sentence of wanting or needing asks for: ("do", an order) or ("have", a thing), or None."""
    m = WISH.match(sentence.strip())
    if not m:
        return None
    rest = m[1].strip()
    t = TOLD.match(rest)
    if t:
        return "do", t[1]
    return ("have", rest) if re.match(r"(?:an?|some|something|the|another|\d+|new|better|\w+)\b", rest, re.I) and not re.match(r"(?:been|had|got|to|no|not|never|already|lost)\b", rest, re.I) else None


def way(verb):
    """The outcome a verb asks for, by the dictionary: its own entry, or the kind of act that it is."""
    if verb in VERBS:
        return VERBS[verb], 1.0
    above, rows = kinds(verb, "v"), {}
    for k, vs in ABOUT.items():
        rows[k] = max((above.get(v, 0.0) for v in vs.split()), default=0.0)
    best = max(rows, key=rows.get)
    return (best, rows[best]) if rows[best] >= .3 else None


QUOTED = re.compile(r"[\"“”„«]([^\"“”„«»]{12,})[\"“”»]|(?m:^\s*>.*$)")


def own_words(message):
    """The message without what it quotes. Someone else's "send it by Friday" is no order of the user's."""
    left = QUOTED.sub(lambda m: m[0] if m[1] and len(m[1].split()) < 3 else " (quoted) ", message)
    return left if re.search(r"\w{2}", left.replace("(quoted)", "")) else message


def sentences(text):
    return [s.strip() for s in SENTENCE.split(text.strip()) if s.strip()]


def verb(sentence):
    """The verb an instruction starts with, or None."""
    rest = POLITE.sub("", re.sub(r"^(?:and|so|then|also|now|next|first|just)[, ]+", "", sentence, flags=re.I))
    words = re.findall(r"[A-Za-z'-]+", rest)
    if not words:
        return None
    w = words[0].lower()
    if (m := PAIR.match(rest)) and kinds(m[1].lower() + "_" + m[2].lower(), "v"):
        return w
    known = base(w)
    if known != w or known is None:                       # an order uses the plain form
        return None
    if len(words) > 1 and words[1].lower() in ("the", "a", "an", "my", "our", "this", "these", "me", "us") and share(w, "v") >= .2:      # "name my cat"
        return w
    if w in VERBS or w in ("give", "make", "keep", "let", "find", "help", "use", "get", "put", "add", "remove", "take", "reach"):
        return w
    follows = words[1].lower() if len(words) > 1 else ""
    return w if share(w, "v") >= 0.5 and (follows in ("the", "a", "an", "my", "our", "this", "that", "these", "me", "us", "all", "each", "whether", "every", "it")
                                          or share(w, "v") > 0.8) else None


def turned(sentence):
    """A sentence that tells something and then, after a comma, gives an order is two."""
    if verb(sentence) or sentence.endswith("?"):
        return [sentence]
    head, _, tail = sentence.rpartition(", ")
    return [head, tail[:1].upper() + tail[1:]] if head and len(head.split()) > 3 and tail.split()[0].lower() not in ("and", "or", "but") and verb(tail) and len(tail.split()) > 1 else [sentence]


def act(sentence):
    """What one sentence does: approve, correct, inform, explore, propose, ask or instruct."""
    s = sentence.strip()
    if STARTS["approve"].match(s) and len(s.split()) <= 9:
        return "approve"
    for kind in ("inform", "explore", "propose", "correct"):
        if STARTS[kind].match(s):
            return kind
    if s.endswith("?") or ASKS.match(s) and not s.endswith("."):
        return "ask"
    if wished(s):
        return "instruct"
    return "instruct" if verb(s) or POLITE.match(s) else "inform"


def aim(sentence, kind):
    """(outcome, how, rule) for the sentence that carries the request."""
    s, wish = sentence.lower(), wished(sentence)
    if wish:
        if wish[0] == "do":
            inner = wish[1][:1].upper() + wish[1][1:]
            if re.match(r"(?:stop|quit|not|avoid|never) ", inner, re.I):
                return "prevent", STATED, "outcome from a wish"
            return aim(inner, "instruct") or ("make", IMPLIED, "outcome from a wish")
        return ("invent" if re.search(r"\b(?:new|different|better) (?:way|kind|sort)\b|\bnobody\b", s) else "make"), STATED, "outcome from a wish"
    if re.search(r"\bwhat (?:would|will|could|might) (?:happen|change|be)\b|\bwhat happens if\b|\bhow (?:many|much|long) .*\bwill\b", s):
        return "predict", STATED, "outcome from the question"
    if re.match(r"(?:please )?(?:check|find out|see|work out|test|confirm|verify) (?:whether|if)\b", s):
        return "answer", STATED, "outcome from the verb"
    if re.match(r"(?:please )?find out (?:why|how)\b", s) or re.search(r",? (?:please )?find out why\b", s):
        return "explain", STATED, "outcome from the verb"
    if re.search(r"\b(?:that )?(?:nobody|no one)(?: else)? (?:has|have|ever|made|did)\b|\bnever been (?:done|made|tried)\b", s):
        return "invent", STATED, "outcome from the words for new"
    if kind == "propose" and not s.startswith("what if"):
        return None
    if kind == "explore":
        return "discover", IMPLIED, "outcome from exploring"
    if kind == "propose":
        return "invent", IMPLIED, "outcome from what if"
    if re.search(r"\bfind (?:me |us )?(?:a|another|some) (?:new )?way\b", s) or re.search(r"\binvent\b", s):
        return "invent", STATED, "outcome from the verb"
    if re.search(r"\b(?:prevent|avoid|keep \w+(?: \w+)? from|protect \w+ (?:from|against)|make sure .* never)\b", s) and VERBS.get(verb(sentence) or "") not in ("explain", "learn"):
        return "prevent", STATED, "outcome from the verb"
    if re.search(r"\b(?:which (?:one|of|is best)|(?<!how )(?<!what )(?<!when )(?<!where )should (?:i|we|they)\b|(?:better|best) (?:one|option|choice)|\bversus\b|\bvs\b)", s):
        return "decide", STATED, "outcome from the question"
    if re.search(r"\b(?:agree|agreement|compromise)\b", s):
        return "agree", STATED, "outcome from the verb"
    if kind == "ask" or re.match(r"(?:can|could) you (?:tell|find out|explain)", s) or re.match(r"find out", s):
        if re.search(r"\bwhy\b|\bhow (?:does|do|did|is|are|come|was)\b(?! (?:i|we|you))", s):
            return "explain", STATED, "outcome from the question"
        m = re.search(r"\bhow (?:can|do|could|should|would|might) (?:i|we|you|one|a|the)\b\s*([a-z]+)?", s)
        if m:
            o = VERBS.get(m.group(1) or "")
            return ("plan" if o in (None, "make", "run", "answer") else o), IMPLIED, "outcome from the question"
        if not re.match(r"(?:can|could|would|will) you\b", s):
            return "answer", STATED, "outcome from the question"
    v, rest = verb(sentence), POLITE.sub("", sentence.strip())
    pair = PAIR.match(rest)
    if pair:
        two = pair[1].lower() + "_" + pair[2].lower()
        found = way(two) if kinds(two, "v") else None
        if found:
            return found[0], IMPLIED, "outcome from a two-word verb"
    if v == "make" and re.search(r"\bmake\b.{0,40}?\b(\w+er|more|less|better)\b", s) and not re.search(r"\bmake (?:me |us )?an? ", s):
        return "improve", STATED, "outcome from the verb"
    if v == "give" and (m := re.search(r"\bgive (?:me|us) (?:\w+ ){1,5}?(\w+)(?= (?:for|with|about|to|on|that)|[.,?!]|$)", s)) and is_a(m[1], ("idea", "thought", "suggestion", "information", "statement", "number")) >= .5:
        return "answer", STATED, "outcome from what is to be given"
    if v in ("make", "give"):
        return "make", STATED, "outcome from the verb"
    if v in VERBS:
        return VERBS[v], STATED, "outcome from the verb"
    if v and (found := way(v)):
        return found[0], IMPLIED, "outcome from a kind of verb"
    if v and common(v):
        rows = {k: max(near(meaning([v]), meaning([x])) for x in vs.split()[:6] if meaning([x])) for k, vs in ABOUT.items()}
        best = max(rows, key=rows.get)
        return (best, IMPLIED, "outcome from a like verb") if rows[best] > 0.35 else None
    return None


def day(phrase, today):
    """The date a phrase means, or None when it does not name one."""
    p = phrase.lower().strip().removeprefix("the ")
    if p in ("today", "tonight", "right now", "immediately", "asap", "end of day", "end of the day", "noon", "midnight"):
        return today
    if p == "tomorrow":
        return today + timedelta(1)
    m = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", p)
    if m:
        return _made(*map(int, m.groups()))
    m = re.fullmatch(r"(\w+) (hour|day|week)s?", p)
    if m and (m[1].isdigit() or m[1] in NUMBERS):
        return today + timedelta(int(NUMBERS.get(m[1], 0) or m[1]) * dict(hour=0, day=1, week=7)[m[2]])
    m = re.fullmatch(rf"(next |this |coming )?({'|'.join(DAYS)})", p)
    if m:
        ahead = (DAYS.index(m[2]) - today.weekday()) % 7 or 7
        return today + timedelta(ahead)                    # "next" is used both ways, so the nearer day is taken: early beats late
    m = re.search(rf"({MONTH})\.? (\d{{1,2}})(?:st|nd|rd|th)?(?:,? (\d{{4}}))?|(\d{{1,2}})(?:st|nd|rd|th)? (?:of )?({MONTH})(?: (\d{{4}}))?", p)
    if m:
        month = next(i for i, x in enumerate(MONTHS, 1) if x.startswith((m[1] or m[5])[:3]))
        d, year = int(m[2] or m[4]), m[3] or m[6]
        found = _made(int(year) if year else today.year, month, d)
        return _made(today.year + 1, month, d) if found and not year and found < today else found
    return None


def _made(y, m, d):
    try:
        return date(y, m, d)
    except ValueError:
        return None


def person(word):
    b = base(word)
    if not b:
        return False
    s = sorts(b, "n")
    whole = sum(s.values())
    return whole > 0.3 and (s.get("person", 0) + (s.get("group", 0) if common(b) > 1 else 0)) / whole >= 0.5 and b not in ("one", "sum", "second", "minute", "example", "case", "set", "number")


def receiver(sentence, v):
    """Who gets the result, when the sentence says so."""
    s = sentence
    m = re.match(r"(?:please )?(?:teach|train|coach|give|tell|show|help)\s+((?:my|our|the|a|an)\s+)?(me|us|\w+)", s, re.I)
    if m and v in ("teach", "train", "coach", "give", "show"):
        if m[2].lower() == "me":
            return "me", m[0]
        if m[2].lower() == "us":
            return "us", m[0]
        if person(m[2]):
            return ((m[1] or "") + m[2]).strip(), m[0]
    for m in TO_WHOM.finditer(s):
        words = m[3].split("-")
        if person(m[3]) or re.search(r"year-olds?$", m[3]):
            if m[1].lower() == "to" and v not in ("write", "send", "explain", "give", "show", "present", "tell", "read", "lend"):
                continue
            return (m[2] + m[3]).strip(), m[0].strip()
        nxt = m[4].split()
        if m[2].strip() and nxt and person(nxt[0]) and not person(words[-1]):
            return (m[2] + m[3] + " " + nxt[0]).strip(), m[0].strip()
    return None


def named(sentence):
    """The dictionary's sort of the first plain noun after the verb, and the word."""
    for w in re.findall(r"[a-z'-]+", POLITE.sub("", sentence).lower())[1:8]:
        b = base(w)
        if w in ("for", "to", "that", "so", "because", "with"):
            return None
        s = sorts(b, "n") if b and content(w) else {}
        if s and sum(s.values()) > .3:
            top = max(s, key=s.get)
            return (top, w) if s[top] > .4 * sum(s.values()) else None
    return None


class Grammar:
    """The reader that works without a language model."""
    name = "grammar"

    def read(self, message, before=None, today=None):
        today, parts, out = today or date.today(), sentences(message), []
        if not parts:
            return out
        parts = [x for s in parts for x in turned(s)]
        kinds = [act(s) for s in parts]
        lead = next((i for i, k in enumerate(kinds) if k in ("approve", "correct")), None) if kinds[0] in ("approve", "correct") else None
        if lead is None:
            lead = next((i for want in (("instruct",), ("ask",), ("propose", "explore"), ("inform",)) for i, k in enumerate(kinds) if k in want), 0)
        kind, main = kinds[lead], parts[lead]
        out.append(Found("kind", kind, STATED if kind in ("ask", "instruct", "approve") else IMPLIED, "kind from " + kind, main))
        got = aim(main, kind) if kind not in ("approve", "correct", "inform") else None
        trouble = re.search(r"\b(?:loses?|jams?|drops?|won't|doesn't|does not|will not|isn't|stopped|keeps? \w+ing|broken?|crash\w*|fail\w*|leak\w*)\b", message, re.I)
        if kind == "inform" and trouble and not STARTS["inform"].match(main):
            got = ("fix", IMPLIED, "outcome from trouble told")
        if got and got[0] == "make" and trouble and re.match(r"(?:please )?make (?:it|this|them|that|sure)\b", main, re.I):
            got = ("fix", IMPLIED, "outcome from trouble told")
        if got:
            out.append(Found("outcome", got[0], got[1], got[2], main))
        if kind not in ("approve", "inform"):
            out.append(Found("want", main, STATED, "the request itself", main))
        if got and got[0] in ("make", "invent", "improve"):
            what = named(main)
            if what and what[0] in ("communication", "cognition"):
                out.append(Found("form", ["document" if what[0] == "communication" else "theory"], IMPLIED, "form from the thing named", what[1]))
        for rule in DUE:
            m = rule.search(message)
            if m:
                d = day(m[1], today)
                out.append(Found("deadline", d.isoformat() if d else dict(other=m[1]), STATED, "a time in the words", m[0].strip()))
                break
        for s in parts:
            if (m := NOW.search(s)) and act(s) == "inform":
                out.append(Found("now", s.strip(" .!"), STATED, "how it is done now", m[0]))
            if (m := TRIED.search(s)):
                out.append(Found("tried", [dict(text=(m[1] or s).strip(" .,!"))], STATED, "what was tried", m[0]))
        rules = []
        for s in parts:
            for c in re.split(r"(?<=[a-z]),? (?:but|and) (?=(?:it |the |they |this |that )?(?:must|never|has to|cannot|don't|do not|no))|, (?=(?:but|and|even)\b)|; ", s):
                bare = REASON.sub("", " " + c).strip()
                hard, soft = HARD.search(bare), SOFT.search(bare)
                if hard and hard[1].lower() in ("nobody", "no one") and act(s) == "inform" and not re.search(r"\b(?:may|can|should|must|is allowed)\b", bare[hard.end():], re.I):
                    hard = None                              # "nobody answers" tells how it is and forbids nothing
                if (hard or soft) and act(s) not in ("explore", "inform", "approve", "correct") or hard and hard[1].lower() in ("must", "must not", "never", "nobody", "has to", "cannot", "may not"):
                    if act(c) == "ask" and hard and hard[1].lower() in ("have to", "has to", "must"):
                        continue
                    if re.search(r"\b(?:has|have) to\b", bare, re.I) and re.match(r"(?:i|we) ", bare, re.I):
                        continue
                    rules.append(dict(text=clause(bare, hard or soft), strength="avoid" if soft and not hard else "never"))
        if rules:
            out.append(Found("rules", rules, STATED, "a rule in the words", "; ".join(r["text"] for r in rules)))
        m = kind != "inform" and (REASON.search(message) or NEED.search(message) or TOO.search(message))
        if m:
            out.append(Found("why", (m[1] if m.lastindex else m[0]).strip(), STATED, "a reason in the words", m[0].strip(" ,")))
        who = next((r for s, k in zip(parts, kinds) if k in ("instruct", "ask") for r in [receiver(s, verb(s))] if r), None)
        if not who and TOO.search(message):
            r = receiver(message, None)
            who = r
        if who:
            out.append(Found("receiver", who[0], STATED, "a receiver in the words", who[1]))
        events = [k for k, p in EVENTS.items() if re.search(p, message, re.I)]
        if events and kind in ("ask", "instruct", "propose", "explore"):
            out.append(Found("events", events, STATED, "events in the words", message[:200]))
        m = re.search(r"\bI(?:'m| am) an? ([a-z][a-z -]+?)(?=[.,;!?]| (?:and|who|with|at|in)\b|$)", message)
        if m and any(person(w) for w in m[1].split()):
            out.append(Found("asker", m[1], STATED, "the asker in the words", m[0]))
        return out


def clause(text, m):
    """The part of a sentence that holds the rule: from the marker when it opens a phrase, else the whole."""
    if m[1].lower() in ("without", "even when", "even if", "with no", "nothing but", "and no") or m[1].lower().strip() in ("under", "below", "within"):
        text = text[m.start():]
    return text.strip(" ,.;!?")
