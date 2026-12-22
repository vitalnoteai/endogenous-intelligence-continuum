"""Reads out of BCSO's class records what drives a thing, what ends it, how much, at what level, how long and under what condition.

    python cards/read_records.py              writes eic/foundation/cards.csv; the records and the release are only read
    python cards/read_records.py --check      says whether the table is what the records give today
    python cards/read_records.py --sample 80 --seed 5 --half even      facts to be judged by hand

Every row holds the exact words it was read from and the rule that read them. Nothing is worked out beyond the words, and a slot
without a row is unknown. The rules look for general words of time, change and limit. None names a class, a domain or a test system.
They were written by the engineer while looking at classes with odd numbers only; those with even numbers are kept for judging them.

A fact belongs to the class only where the sentence is about the class: its subject is the class's own name, a word standing for it, or
nothing at all, as in "Begins within seconds". Everything else, and every number from a parameter row, is an example.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "08_BCSO_Class_Baseline"
OUT = ROOT / "eic" / "foundation" / "cards.csv"
COLUMNS = ("class", "slot", "says", "with", "low", "high", "unit", "about", "scope", "holds_for", "hedged", "basis", "field", "words", "rule")
DRIVEN, ENDED, AMOUNT, LEVEL, TIME, CONDITION = SLOTS = ("driven by", "ended by", "amount", "level", "time", "condition")

SECONDS = dict(ns=1e-9, nanosecond=1e-9, us=1e-6, microsecond=1e-6, ms=1e-3, millisecond=1e-3, s=1, sec=1, second=1, min=60, minute=60, h=3600, hour=3600,
               d=86400, day=86400, wk=604800, week=604800, month=2629800, y=31557600, yr=31557600, year=31557600, decade=315576000)
LADDER = ["microsecond", "millisecond", "second", "minute", "hour", "day", "week", "month", "year", "decade"]
LONG = "|".join(sorted((u for u in SECONDS if len(u) > 2 and u not in ("sec", "min")), key=len, reverse=True))
NUM = r"\d+(?:[.,]\d+)*"
NO = re.compile(r"\b(not|never|no|nor|neither|without|rarely|cannot|unlike|rather than|instead of|n't)\b", re.I)
MAYBE = re.compile(r"\b(may|might|can|could|often|usually|typically|sometimes|roughly|partly|generally|tends?)\b", re.I)


# ---- the records

def records():
    """class id -> (label, {field number: text})"""
    out = {}
    for path in sorted((BASE / "records").glob("M*/*.md")):
        text = path.read_text(encoding="utf-8")
        parts = re.split(r"(?m)^## (?=\d+\. )", text)
        out[re.search(r"(?m)^id: (\S+)", text)[1]] = (re.search(r"(?m)^label: (.*)", text)[1].strip(),
                                                      {int(re.match(r"\d+", p)[0]): p.partition("\n")[2].strip() for p in parts[1:]})
    return out


def sentences(text):
    """Pieces that each make one statement, exactly as they stand."""
    return [s.strip() for s in re.split(r"(?<=[.;?!\]])\s+(?=[A-Z\"(]|[a-z])(?<!vs\.\s)(?<!e\.g\.\s)(?<!i\.e\.\s)|\n(?:- )?", text) if len(s.strip()) > 3 and not re.fullmatch(r"[\[(].*[\])]\.?", s.strip())]


def grade(words):
    found = re.findall(r"\[(S\d+, \w+|authoring judgment)\]", words)
    return "; ".join(dict.fromkeys(found))


OPENS = r"(appears|begins|starts|develops|persists|accumulates|increases|decreases|progresses|follows|arises|lasts|changes|varies|fluctuates|grows|falls|rises|recurs|acts|occurs|runs|builds|emerges|evolves)\b"
PLAIN = {"a", "an", "the", "this", "that", "each", "any", "every", "such", "and", "usually", "often"}


def about_class(before, label):
    """Whether what stands before a statement makes the class its subject."""
    before = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", before).strip(" -,:").lower()
    if not before or re.fullmatch(r"((it|this|these|they|usually|often|typically|then|and|an? (instance|episode|state|value)|the (state|class|process|response|effect|value|condition)|which|that|can|may|only|also|is|are|be|has|have)\s*)+", before):
        return True
    if re.match(OPENS, before):                              # "Appears after onset, and persists ...": the subject left out is the class
        return len(before.split()) <= 25 and not re.search(r"[;:]", before)
    *_, last = before.split(",")
    if len(last.split()) <= 6 and re.match(r"\s*(and|but|or|then)\b", last):
        before = before.split(",")[0]                       # "X does this, and ...": still about X
    head = re.escape(label.lower().split()[-1].rstrip("s"))
    if len(before.split()) > 9 or re.search(r"[,;:=]", before):          # far from its subject, or in another clause
        return False
    if re.search(r"bcso:\d", before):
        return False
    named = re.search(rf"(?:([\w-]+) )?\b{head}(s|es)?\b", before)
    if not named or named[1] and named[1] not in PLAIN and named[1] not in re.split(r"[ -]", label.lower()):       # "muscle fatigue" is one sort of fatigue
        return False
    return not re.search(rf"\b(of|in|for|from|to|by|with|against|on|unlike) (an? |the )?([\w-]+ )?{head}", before)


# ---- rules on sentences: (rule, slot, says, pattern, fields)

RULES = [
    ("fades", ENDED, "ends by itself", r"\b(spontaneous(ly)? (resol|recover|return|revers|remi)\w*|resolv\w+ (spontaneously|by itself|on its own)|self-limit\w+|wanes?\b|fades?\b|decays\b|(may|can|will|and|or|they|to) decay\b|relax(es)? (back|toward)|dissipates?\b)", (1, 4, 11)),
    ("permanent", ENDED, "does not end", r"\b((is|are|be|often|usually|essentially) (irreversible|permanent|lifelong)|irreversibly|permanently|lifelong|does not (resolve|recover|reverse)|(irreversible|permanent) (loss|change|cessation|arrest|destruction|conversion))\b", (1, 4, 11)),
    ("on stopping", ENDED, "reversed by stopping", r"\b((after|on|upon|with) (withdrawal|removal|cessation|discontinuation)|once the [\w\- ]{2,40} (is|are) (removed|withdrawn|stopped)|(ends?|stops?) (when|once) [\w\- ]{2,50})", (1, 4, 11)),
    ("until", ENDED, "goes on until", r"\b(?<!not )(persists?|continues?|lasts?|remains?|stays?|holds?|open|active|valid|active|runs?)\b[^.;,]{0,40}\buntil\b[^.;]+", (1, 4, 11)),
    ("only while", ENDED, "holds only while", r"\b(only (while|as long as|so long as)|(persists?|lasts?|holds?|continues?|remains?)( only)? (while|as long as|for as long as|so long as))\b[^.;]+", (1, 4, 11)),
    ("adds up with time", AMOUNT, "adds up with time", r"\b((accumulat|accru|grow|ris|increas|build)\w* (up )?(with|over) (the )?(\w+ )?(time|duration|interval|minutes|hours|days|weeks|months|years))\b", (1, 4, 11)),
    ("adds up with each", AMOUNT, "adds up with each", r"\b(with (each|every|repeated|successive) \w+|over (repeated|successive) \w+|(repeated|continued) (or \w+ )?(exposure|activation|stimulation|use|dosing|practice|presentation|adaptive|episodes?)\b|(grows?|rises?|increases?|builds?|accumulat\w+) with (the )?(number|exposure|use)\b)", (1, 4, 11)),
    ("runs down", AMOUNT, "falls as something goes on", r"\b((shrinks?|falls?|declines?|decreases?|depletes?|is (used up|depleted|spent|consumed)) (with|by|as|over|during) [\w\- ]{2,40})", (1, 4, 11)),
    ("past a limit", CONDITION, "past a limit", r"\b(exceed(s|ed|ing)?|(above|below|beyond|crosses|reaches) (a|an|the|its|some)( \w+)? (threshold|limit|ceiling|floor|capacity|level|point|criterion|margin))\b", (1, 4, 15)),
    ("needs", CONDITION, "comes first", r"\b(requires? (a |an )?(prior|previous|preceding|earlier) [\w\- ]+)", (11,)),
    ("level", LEVEL, None, r"\b(molecular|cellular|cell|tissue|organ|organism|whole-body|component|subsystem|system|individual|person|patient|team|organi[sz]ation|organi[sz]ational|population|societal|community)([- ](level|scale)\b)(?! intervention)", (2, 3, 4, 5, 11)),
]
RULES = [(a, b, c, re.compile(d, re.I), e) for a, b, c, d, e in RULES]
LEVELS = {"molecular": "molecule", "cellular": "cell", "organisational": "organization", "organizational": "organization", "organisation": "organization", "whole-body": "organism", "person": "individual",
          "patient": "individual", "societal": "population", "community": "population"}

# ---- time

RANGE = re.compile(rf"(?P<a>{NUM})\s*(?P<ua>{LONG})?s?\s*(?:to|-|–|and|or)\s*(?P<b>{NUM})\s*(?P<ub>{LONG}|ms|min|h|s)(?:s|es)?\b|(?P<c>{NUM})\s*(?P<uc>{LONG}|ms|min|h)(?:s|es)?\b"
                   rf"|\b(?P<ud>{LONG})s?\s*(?:to|or|and)\s*(?:\w+ )?(?P<ue>{LONG})s\b|\b(?P<uf>{LONG})s\b", re.I)
WAYS = [("starts after", r"\b(latenc(y|ies)|lag|lags|delay(ed)?|onset|begins?|starts?|starting|appears?|time to (effect|start)|before (the )?(effect|onset|response))\b"),
        ("recovers in", r"\b(recover(s|y|ed)?|restor\w+|offset|returns?|resolv\w+|resolution|revers\w+|wash-?out|resynthes\w+|replenish\w+)\b"),
        ("lasts", r"\b(lasts?|lasting|persist\w*|duration|sustained|remains?|refractory period|holds? for|for up to|outlasts?)\b"),
        ("repeats every", r"\b(every|interval|period(ic|icity)?|cycle|frequency|per)\b"),
        ("falls by half in", r"\b(half-li(fe|ves)|half-time)\b"),
        ("changes over", r"\b(changes?|var(y|ies)|drifts?|fluctuat\w+|alter)\b"),
        ("develops over", r"\b(develops?|develop(ing|ment)|builds?|time constant|over|evolves?|grows?|accrues?|matur\w+|progress\w*|within|takes?|acts?|time scale)\b")]
WAYS = [(a, re.compile(b, re.I)) for a, b in WAYS]


def singular(u):
    return u.lower().rstrip("s") if u and u.lower().rstrip("s") in SECONDS else (u or "").lower()


def spans(text):
    """(low, high in seconds, "about", match) for every time stated. A bare "minutes" is one minute up to the next unit."""
    for m in RANGE.finditer(text):
        g = m.groupdict()
        n = lambda x: float(x.replace(",", ""))
        if g["a"]:
            hi = SECONDS[singular(g["ub"])]
            yield n(g["a"]) * (SECONDS[singular(g["ua"])] if g["ua"] else hi), n(g["b"]) * hi, "about", m
        elif g["c"]:
            v = n(g["c"]) * SECONDS[singular(g["uc"])]
            yield v, v, "about", m
        else:
            one, two = sorted((singular(g["ud"] or g["uf"]), singular(g["ue"] or g["uf"])), key=lambda u: SECONDS[u])
            above = LADDER.index(two) + 1 if two in LADDER else 0
            yield SECONDS[one], SECONDS[LADDER[above]] if above < len(LADDER) else 10 * SECONDS[two], "unit only", m


def way(text, at):
    """How a stated time is meant: by the nearest such word before it in its clause, else after it. None when nothing says so."""
    clause = max(text.rfind(c, 0, at) for c in ";:,(") + 1
    for part in (text[clause:at], text[:at]):
        hits = [(m.end(), -i, says) for i, (says, p) in enumerate(WAYS) for m in p.finditer(part)]
        if hits:
            return max(hits)[2]
    after = [(m.start(), i, says) for i, (says, p) in enumerate(WAYS) for m in p.finditer(text[at:at + 60])]
    return min(after)[2] if after else None


# ---- links

# relation -> (slot, says) for the class the relation points at, and for the one it starts from
POINTS = {"BCSOR:105": (DRIVEN, "set off by"), "BCSOR:024": (DRIVEN, "caused by"), "BCSOR:046": (DRIVEN, "produced by"), "BCSOR:025": (DRIVEN, "added to by"), "BCSOR:022": (DRIVEN, "loaded by"),
          "BCSOR:017": (DRIVEN, "filled by"), "BCSOR:015": (ENDED, "used up by"), "BCSOR:016": (ENDED, "used up by"), "BCSOR:023": (ENDED, "used up by"),
          "BCSOR:111": (ENDED, "held back by"), "BCSOR:126": (ENDED, "countered by"), "BCSOR:021": (ENDED, "made good by"), "BCSOR:044": (CONDITION, "comes after"), "BCSOR:115": (CONDITION, "let through by")}
STARTS = {"BCSOR:018": (CONDITION, "limited by"), "BCSOR:015": (CONDITION, "needs some of"), "BCSOR:016": (CONDITION, "needs some of"), "BCSOR:041": (CONDITION, "needs first"), "BCSOR:045": (CONDITION, "needs first"), "BCSOR:020": (DRIVEN, "answers to"),
          "BCSOR:071": (TIME, "starts after a delay"), "BCSOR:070": (TIME, "lasts for a time"), "BCSOR:094": (LEVEL, "holds at a scale")}
TURNED = {"BCSOR:023": "depleted by", "BCSOR:025": "contributed to by"}        # one name only in the release, but written the other way round in the note


def from_links(labels):
    for e in json.loads((BASE / "graph" / "bcso_graph.json").read_text(encoding="utf-8"))["edges"]:
        r, a, b, note = e["relation"], e["source"], e["target"], e.get("note") or ""
        first, _, second = (e.get("relation_label") or "").lower().partition(" / ")
        low = note.lower()
        said = re.search(r"\b(follow|preced)", low) if r == "BCSOR:044" else None
        if said and said[1] == "follow" or r != "BCSOR:044" and second and second in low and (first not in low or low.startswith(second)) or low.startswith(TURNED.get(r, "\0")):
            a, b = b, a
        base = {"field": f"link {e['source']} {r} {e['target']}", "words": note, "scope": "class", "hedged": "yes" if MAYBE.search(note) else "", "rule": "link"}
        if a not in labels or b not in labels:
            continue
        if r == "BCSOR:069":                             # "starts at" and "ends at" are two statements, not one said from both sides
            slot, says = (ENDED, "ends at") if low.startswith("ends at") else (DRIVEN, "starts at")
            yield dict(base, **{"class": e["source"], "slot": slot, "says": says, "with": e["target"]})
            continue
        if r in POINTS:
            yield dict(base, **{"class": b, "slot": POINTS[r][0], "says": POINTS[r][1], "with": a})
        if r in STARTS:
            yield dict(base, **{"class": a, "slot": STARTS[r][0], "says": STARTS[r][1], "with": b})


# ---- fields

def definition(identity):
    """The definition of the release, which the record quotes."""
    return (re.search(r'[Dd]efinition[^\n"]*: "(.+)"\s*(?:\n|$)', identity) or ["", ""])[1]


def from_sentences(label, fields):
    for f in (1, 2, 3, 4, 5, 11, 15):
        if fields.get(f, "").startswith("Not warranted"):
            continue
        for s in sentences(definition(fields[1]) if f == 1 else fields.get(f, "")):
            base = {"field": f, "words": s, "basis": grade(s), "hedged": "yes" if MAYBE.search(s) else ""}
            for rule, slot, says, pattern, where in RULES:
                m = pattern.search(s) if f in where else None
                if not m or NO.search(re.split(r"\bwithout [\w ]+ (?=it\b)", " ".join(s[:m.start()].split()[-6:]))[-1]) or re.search(r"\b(is not|are not) (this|the|a|an) (class|instance)", s):
                    continue
                own = f == 1 or bool(re.search(r"\bits (own )?\w+( only)?\s*$", s[:m.start()], re.I)) or f == 4 and rule == "past a limit" or about_class(s[:m.start()], label)
                yield dict(base, slot=slot, says=says or LEVELS.get(m[1].lower(), m[1].lower()), scope="class" if own else "example", holds_for="" if own else s[:m.start()].strip(" -,;:")[:120], rule=rule)
            if f == 11:
                for low, high, about, m in spans(s):
                    says = way(s, m.start())
                    if says is None and m.start() > 25 or NO.search(" ".join(s[:m.start()].split()[-3:])):
                        continue
                    own = about == "unit only" and not re.match(r"\s*(for|in|after)\b", s[m.end():]) and about_class(re.sub(r"\b(begins?|starts?|builds?|lasts?|persists?|develops?|runs?|acts?|over|within|for|from|and|after|ranges?|to|varies)\b", "", s[:m.start()], flags=re.I), label)
                    yield dict(base, slot=TIME, says=says or "is of the order of", low=low, high=high, unit="s", about=about, scope="class" if own else "example",
                               holds_for="" if own else s[:m.start()].strip(" -,;:")[:120], rule="time in words")
    for bullet in re.findall(r"(?m)^- (.*)$", fields.get(4, "")):
        head = re.split(r"(?<=[.;])\s", bullet)[0]
        if re.match(r"(no|absence of|not (?!all|only|by))\b", head, re.I):
            says = "must not be"
        elif re.match(r"(an? |the |its |all )?(\w+ )?(declared|named|stated|defined|specified|identified|recorded|registered|documented)\b", head, re.I):
            says = "has to be declared"                  # what has to be known about a case, not what makes it happen
        elif re.search(r"\b(?<!without a )(?<!without )(?<!its )(prior(?! (state|selection))|preceding|previous|earlier (?!states)|initiating|antecedent|already|since then)\b", head, re.I) or re.match(r"(an? |the )?depleted\b", head, re.I):
            says = "comes first"
        elif not re.search(r"contribut\w+ to persist", head, re.I) and re.search(r"\b(continued|continuing|repeated|sustained|ongoing|persists?|persistence|persisting|actively|over (an|the|a) (\w+ )?interval|maintained)\b", head, re.I):
            says = "goes on"
        else:
            says = "has to hold"
        yield dict(slot=CONDITION, says=says, field=4, words=head, basis=grade(bullet), scope="class", hedged="yes" if MAYBE.search(head) else "", rule="necessary condition")


# ---- equations: how a quantity changes, read by the signs and factors of its terms, whatever its letters stand for

CHANGE = re.compile(r"(?<![\w/])d\[?(?P<x>[^\W\d][\w₀-₉θμτ]*)\]?\s?/\s?dt\s*=\s*")


def terms(right):
    """(sign, factors as text) for each term of a sum, brackets kept whole; None when a bracket is left open."""
    out, depth, sign, now = [], 0, "+", ""
    for c in right.replace("−", "-") + "+":
        depth += (c in "([{") - (c in ")]}")
        if depth < 0:
            return None
        if c in "+-" and depth == 0 and not re.search(r"[·*/^=(]\s*$", now):
            if now.strip():
                out.append((sign, now.strip()))
            sign, now = c, ""
        else:
            now += c
    return out if depth == 0 else None


def right_side(text):
    """The rest of an equation up to where its sentence or clause ends."""
    depth = 0
    for i, c in enumerate(text):
        depth += (c in "([{") - (c in ")]}")
        if depth == 1 and re.match(r"\[S\d|\[auth", text[i:]) or depth == 1 and text[i - 1:i] == " " and re.match(r"\((the|no|k0|master|[a-z]{4,}) ", text[i:]):
            return text[:i]
        if depth == 0 and (c in ",;" or c == "." and not text[i + 1:i + 2].isdigit()) or depth < 0:
            return text[:i]
        if depth == 0 and re.match(r"\s(where|with|and|when|once|for|or|so|in|as|from|plus|which|after|until|while|if|is|integrated|give|gives|has|under|once|supports|≤|over)\b", text[i:]):
            return text[:i]
    return text


def from_equations(label, fields):
    text = fields.get(15, "")
    for m in CHANGE.finditer(text):
        right = right_side(text[m.end():]).rstrip()
        found = terms(re.sub(r"\((no|zero|k0|at)[^)]*\)", "", right))
        if not found or re.fullmatch(r"\s*-?\s*[fg]_?\w*\(.*", right):              # "= f(x, u)" says only that something changes it
            continue
        x, words = m["x"], text[m.start():m.end() + len(right)]
        named = re.search(rf"\b{re.escape(label.lower().split()[-1])}\w* (level |state |variable )?{re.escape(x)}\b", text, re.I) or label[0] == x and len(x) == 1
        base = dict(field=15, words=words, scope="class" if named else "quantity", holds_for=x, basis=grade(text[m.end():].split(".")[0]), rule="equation")
        ways = {w for sign, t in found for w in what(sign, t, x)}
        if text[m.end() + len(right):m.end() + len(right) + 1] == "," and len(found) == 1:         # cut short by an index such as "J_a,b"
            continue
        if ways == {"put in"}:
            yield dict(base, slot=AMOUNT, says="only adds up")
        for way, slot, says in (("back", ENDED, "ends by itself"), ("taken", ENDED, "taken away by something else"), ("put in", DRIVEN, "put in by something else"), ("itself", DRIVEN, "grows on itself"),
                                ("full", AMOUNT, "levels off")):
            if way in ways:
                yield dict(base, slot=slot, says=says)


RATE = re.compile(r"(k|r|b|c|d|m|g|δ|α|η|kout|k_out|lambda|λ|CL|V|tau|τ|alpha|β|μ|mu|gamma|γ|κ|K)(_?\w*)?$")


def what(sign, term, x):
    """What one term does to the quantity x: "back" towards rest by itself, "taken" by something else, "put in" by something else, grows on "itself",
    or "full" when the rest of the room limits it. "unclear" when x stands only inside a function whose sign is not given."""
    term = re.sub(r"\(t\)", "", term)
    term = re.sub(rf"([α-ω]){re.escape(x)}(?!\w)", rf"\1·{x}", term)                      # "αX" is α times X
    me = rf"(?<!\w){re.escape(x)}(?![\w(³])"
    if term.strip() in ("0", ""):
        return ["still"]
    if re.fullmatch(rf"{re.escape(x)}[A-Z]\w*", term.strip()):                      # "pQ", a product written without a sign between
        return ["unclear"]
    outside = re.sub(r"[^\W\d]\w*\([^()]*\)", "", term)                    # without the arguments of functions
    if re.search(rf"\(\s*{me}\s*-", term):                                       # -(x - goal): pulled to a value
        return ["back" if sign == "-" else "unclear"]
    pulled = re.search(rf"\(([^()]*)-\s*{me}\s*\)", term)
    if pulled and sign == "+":                                                    # k (goal - x), or (1 - x): the room that is left
        return ["full", *(["itself"] if re.search(me, term.replace(pulled[0], "")) else ["put in"])] if pulled[1].strip() == "1" else ["back"]
    if not re.search(me, outside):
        return ["unclear"] if re.search(rf"(?<!\w){re.escape(x)}(?!\w)", term) or "-" in term[1:] else ["put in" if sign == "+" else "taken"]
    if sign == "+":
        return ["unclear"] if "-" in term or re.search(rf"/\s*\([^)]*{me}", term) else ["itself"]
    sums = re.search(r"^\(([^()]*\+[^()]*)\)", term)
    out = []
    for part in (sums[1].split("+") if sums else [re.sub(me, "", term)]):
        letters = set(re.findall(r"[^\W\d_][\w]*", re.sub(rf"(?<=[α-ω]){re.escape(x)}(?!\w)", "", re.sub(me, "", part))))
        out.append("back" if all(RATE.match(w) for w in letters) and "(S" not in part else "taken")
    return out


TESTS = [("aims at", r"\b(target|goal|set ?point)\b"), ("acts below", r"\b(below which|lower (bound|limit)|minimum|floor)\b"), ("acts above", r"\b(above which|upper (bound|limit)|maximum|ceiling|limit|capacity)\b"),
         ("acts at", r"\b(threshold|trigger|cut-?off|criterion|trigger(ing)?|prompting)\b"), ("changes by", r"\b(reduction|increase|decrease|rise|fall|change|gain|loss)\b")]
TESTS = [(a, re.compile(b, re.I)) for a, b in TESTS]


def from_parameters(fields):
    for line in re.findall(r"(?m)^- (.*)$", fields.get(16, "")):
        cells = [c.strip() for c in line.split("|")]
        if len(cells) != 5 or fields[16].startswith("Not warranted"):
            continue
        name, _, value, unit, basis = cells
        m = re.match(rf"(?P<w>about |approximately |roughly |around |above |over |more than |below |under |less than |at least |up to |at most )?(?P<a>[-−]?{NUM})(?:\s*(?:to|–)\s*(?P<b>[-−]?{NUM}))?(?P<rest>.*)$", value)
        if not m or re.search(r"\d|[×·^*/=]", m["rest"]):       # a formula, several values in one cell, or words: not a number that can be taken over
            continue
        a, b = (float(x.replace(",", "").replace("−", "-")) if x else None for x in (m["a"], m["b"]))
        w = (m["w"] or "").strip()
        low, high = a, a if b is None else b
        if w in ("above", "over", "more than", "at least"):
            high = ""
        elif w in ("below", "under", "less than", "up to", "at most"):
            low = ""
        row = dict(field=16, words=line, basis=re.sub(r"[\[\]]", "", basis), scope="example", holds_for=name, rule="parameter row", about="about" if w in ("about", "approximately", "roughly", "around") else "")
        one = SECONDS.get(singular(unit))
        if one:
            says = next((s for s, p in WAYS[:5] if p.search(name)), "develops over" if re.search(r"time constant|time to|time for", name, re.I) else "takes")
            says = "falls by half in" if re.search(r"half-li|half-time", name, re.I) else says
            yield dict(row, slot=TIME, says=says, low=low if low == "" else low * one, high=high if high == "" else high * one, unit="s")
        else:
            says = next((s for s, p in TESTS if p.search(name)), "uses per time" if re.search(r"/(s|min|h|d|day|hour|year)\b|per (second|minute|hour|day|year)", unit) else "is about")
            yield dict(row, slot=AMOUNT, says=says, low=low, high=high, unit=unit)


def rows():
    out, seen = [], set()
    there = records()
    labels = {k: v[0] for k, v in there.items()}
    found = [r for r in from_links(labels)]
    for id, (label, fields) in there.items():
        for r in (*from_sentences(label, fields), *from_parameters(fields), *from_equations(label, fields)):
            if r["words"] not in fields[r["field"]]:
                raise ValueError(f"{id}, field {r['field']}: these words are not in the record: {r['words']}")
            found.append(dict(r, **{"class": id}))
    for r in found:
        r = {c: r.get(c, "") for c in COLUMNS}
        for c in ("low", "high"):
            r[c] = f"{r[c]:.6g}" if r[c] != "" else ""
        key = tuple(r[c] for c in COLUMNS)
        if key not in seen:
            seen.add(key)
            out.append(r)
    return sorted(out, key=lambda r: (r["class"], SLOTS.index(r["slot"]), str(r["field"]), r["words"], r["says"], r["low"]))


def text(found):
    f = io.StringIO()
    w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(found)
    return f.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    p.add_argument("--sample", type=int)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--scope")
    p.add_argument("--half", choices=("odd", "even"), default="odd")
    a = p.parse_args()
    found = rows()
    if a.check:
        same = OUT.read_text(encoding="utf-8") == text(found)
        print("the table is what the records give" if same else "the table and the records differ")
        sys.exit(not same)
    if a.sample:
        labels = {k: v[0] for k, v in records().items()}
        by = {}
        for r in found:
            if r["rule"] != "link" and a.scope in (None, r["scope"]) and int(r["class"][-1]) % 2 == (a.half == "odd"):
                by.setdefault(r["rule"], []).append(r)
        rng = random.Random(a.seed)
        for rule, rs in by.items():
            print(f"\n== {rule} ({len(rs)})")
            for r in rng.sample(rs, min(len(rs), a.sample)):
                print(f"{labels[r['class']]} | {r['scope']} | {r['slot']}: {r['says']} {r['low']}..{r['high']} {r['unit']} | {r['words'][:260]}")
        return
    OUT.write_text(text(found), encoding="utf-8")
    print(f"{len(found)} facts on {len({r['class'] for r in found})} classes")


if __name__ == "__main__":
    main()
