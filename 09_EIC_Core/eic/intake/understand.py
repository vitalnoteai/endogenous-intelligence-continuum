"""From sentences to one goal, a description the foundation can work on, and the questions that are really open.

Three rules decide everything here. Only the person's own words, and files the person says are the request, can set what
is wanted, limited or allowed. Any other file can give a value for something the request already speaks of, and nothing
else. And where words, sources or characters can be read in more than one way, every way is worked out: a question is
asked only when they end differently.
"""
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
import hashlib
from itertools import product
import json
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from ..foundation.systems import Unfit, load
from . import grammar
from .form import Goal, Question, Statement
from .grammar import Unread

REQUEST, ADOPTED, EVIDENCE = "request", "adopted", "evidence"
MOST_READINGS = 64
DOUBTFUL = 0.6                   # a number less sure than this, with nothing else offered, is asked about
SMALLEST = 2                     # members used when the person says "any number": two is where members first get in each other's way
ORDERS = {"deliverable", "outcome", "audience", "deadline", "loss", "limit", "purpose", "preference", "forbid", "allow"}
MADE = {"design", "redesign", "module", "program", "code", "rules", "rule", "procedure", "protocol", "method", "way", "system", "change", "changes"}


@dataclass
class Source:
    name: str
    role: str
    passages: list
    problems: list = field(default_factory=list)          # places in it that could not be read, each with a reason
    origin: str = ""                                      # the first source it is a copy of, or itself
    refused: str = None
    version: str = ""                                     # so that an answer about one version is not used for the next
    notes: list = ()                                      # what the reader left out or did unusually, for the person to see


@dataclass
class Understood:
    goal: Goal
    description: dict             # None until everything it rests on is known
    questions: list
    unread: list                  # sentences of the request that were not read, with the reason
    set_aside: list               # what files say that was not used, with the reason
    cannot: list                  # why no description could be made
    not_made: list                # outputs asked for that the foundation does not make
    assumptions: list
    facts: dict                   # fact name -> [(value, source, origin, passage)]
    used: list                    # (statement, source name) for everything taken in

    @property
    def supported(self):
        return self.description is not None


def asked(about, says, options=(), blocks="answer", because=()):
    id = hashlib.sha256(repr((about, [str(o) for o in options])).encode()).hexdigest()[:10]
    return Question(id, about, says, list(options), blocks, [s.span() if isinstance(s, Statement) else s for s in because])


def fits(question, answer):
    """Whether an answer settles a question. One that does not is refused at once, and the question stays open."""
    about, words = question["about"], str(answer).strip()
    if about.startswith(("reading of ", "number in ")):
        return bool(words)                                # one of the readings, or the sentence typed as it should be
    if about == "time zone":
        return _zone(words) is not None
    if about == "day":
        return bool(re.fullmatch(r"\d{4}-\d\d-\d\d", words)) and len(_days(words, None, None)) == 1
    if question["options"]:
        return answer in question["options"]
    if about.startswith("count:"):
        return words.isdigit() and int(words) > 0 or words.startswith("any number")
    return words.isdigit() if about.startswith("start:") else False      # the rest needs a changed request, not a word


# ---- every way one passage can be read

def _words(text):
    """The words that carry meaning, in one form each. Figures are left out: no other sentence can vouch for a figure."""
    return {grammar.stem(w) for w in re.findall(r"[^\W\d_][\w'-]*", text.lower()) if w not in grammar.SMALL}


def _elsewhere(sources):
    """For each passage, the words the rest of the request uses. A misread word is seldom misread the same way twice."""
    mine = [(id(p), _words(p.text)) for s in sources if s.role != EVIDENCE for p in s.passages]
    count = defaultdict(int)
    for _, words in mine:
        for w in words:
            count[w] += 1
    own, known = dict(mine), {grammar.stem(w) for w in grammar.OWN}
    return lambda p: known | {w for w, n in count.items() if n > (w in own.get(id(p), ()))}


def _variants(passage, spoken=()):
    """The words as read, then with each other reading put in its place."""
    seen = any("page" in p.at for p in passage.parts)
    for text in _swapped(passage):
        yield text
        tidy = re.sub(r"(?<=\d)[^\w\s.]+(?=\s|$)|(?<=\s)[^\w\s](?=\d)", "", text)      # a stray mark beside a figure
        if seen:
            tidy = re.sub(r"[A-Za-z]+", lambda m: _spaced(m[0], spoken), re.sub(r"(?<!\S)\|(?!\S)", "I", tidy))
        if tidy != text:
            yield tidy


def _spaced(word, spoken):
    """A space the reader missed: "asite" where the rest of the request speaks of a site, or "ata" for "at a"."""
    w = word.lower()
    if w in grammar.SMALL or re.fullmatch(grammar.LINK, w) or grammar.stem(w) in spoken:
        return word
    for i in range(1, len(w)):
        if w[:i] in grammar.SMALL and (w[i:] in grammar.SMALL or len(w) - i > 2 and grammar.stem(w[i:]) in spoken):
            return f"{word[:i]} {word[i:]}"
    return word


def _swapped(passage):
    unsure = [p for p in passage.parts if p.others]
    ways = [(passage.text[p.start:p.end], *p.others) for p in unsure]
    count = 1
    for w in ways:
        count *= len(w)
    if count <= MOST_READINGS:
        picks = product(*ways)
    else:                         # too many together: each one alone, and the words as first read
        first = [w[0] for w in ways]
        picks = [tuple(first), *(tuple(first[:i] + [o] + first[i + 1:]) for i, w in enumerate(ways) for o in w[1:])]
    for pick in picks:
        text, at = "", 0
        for p, words in zip(unsure, pick):
            text, at = text + passage.text[at:p.start] + words, p.end
        yield text + passage.text[at:]


def readings(passage, known, spoken=()):
    """[[Statement]], each a different meaning, the likeliest first. The reason comes back when there is none."""
    if passage.quoted:
        return [], "it is inside quotation marks, so it is not the person's own word"
    out, why, places = {}, None, known.kinds | set(known.stores)
    for text in _variants(passage, spoken):
        try:
            got = grammar.read(text, passage, known)
        except Unread as e:
            why = why or str(e)
            continue
        out.setdefault(tuple(s.meaning for s in got), got)
    found = list(out.values())
    if len(found) > 1:            # words nobody else in the request uses give way to words that are used elsewhere
        strange = [len(_words(g[0].text) - set(spoken)) for g in found]
        found = [g for g, n in zip(found, strange) if n == min(strange)]
        apt = [g for g in found if all(s.args["kind"] in places for s in g if s.form == "count")]
        found = apt or found
    return found, why


def _names(sources):
    """What things and records the request itself names. Files that are only evidence add no names."""
    first, elsewhere = [], _elsewhere(sources)
    for s in sources:
        if s.role != EVIDENCE:
            for p in s.passages:
                spoken = elsewhere(p)
                ways = [(len(_words(t) - spoken), i, d) for i, t in enumerate(_variants(p, spoken)) if (d := grammar.describing(t, p))]
                first += min(ways, key=lambda w: w[:2])[2] if ways else []
    records = [x for x in first if x.form == "record"]
    known = grammar.learn(records)
    whole = grammar.learn(first)
    if known.kinds:               # one count sentence can be misread; a thing the records speak of is there for certain
        return grammar.Known(known.kinds | {k for k in whole.kinds if not _nearly(k, known.kinds)}, whole.stores)
    return whole


def _nearly(a, kinds):
    return any(a != k and abs(len(a) - len(k)) <= 1 and len(k) > 3 and sum(x != y for x, y in zip(a, k)) <= 1 for k in kinds)


# ---- all of it together

def understand(sources, settled=None, principal="owner", zone=None, received=None, revision=1):
    settled = dict(settled or {})
    context = dict(principal=principal, zone=zone, received=received, revision=revision)
    known, taken, unclear, unread, aside, questions = _names(sources), [], [], [], [], []
    elsewhere = _elsewhere(sources)
    for s in sources:
        if s.refused and s.role == ADOPTED:
            unread.append(dict(source=s.name, text=None, why=s.refused))
        elif s.role == ADOPTED:
            questions += _marks(s, settled)
        for p in s.passages:
            found, why = readings(p, known, elsewhere(p))
            if not found:
                (aside if s.role == EVIDENCE else unread).append(dict(source=s.name, text=p.text, at=p.places, why=why))
                continue
            for q in _faint(p, found, s.version):
                if q.id in settled:
                    found = _corrected(p, settled[q.id], known) or found
                elif s.role != EVIDENCE or _admit(found[0], s, known)[0]:
                    questions.append(q)
            if len(found) > 1:
                unclear.append((s, p, found))
                continue
            keep, dropped = _admit(found[0], s, known)
            taken += keep
            aside += dropped
    taken, more, notes = _between(taken, unclear, settled, known, context, aside)
    draft = _build(taken, settled, known, context)
    questions = [q for q in questions if q.id not in settled] + more + draft["questions"]
    cannot = draft["cannot"]
    ready = not unread and not cannot and not any(q.blocks == "answer" for q in questions)
    if ready:
        try:
            load(draft["description"])
        except (Unfit, KeyError, TypeError, ValueError) as e:
            cannot, ready = [f"the foundation cannot take it: {e}"], False
    return Understood(draft["goal"], draft["description"] if ready else None, questions, unread, aside, cannot, draft["not_made"],
                      draft["assumptions"] + notes, draft["facts"], [(s, src.name) for s, src in taken])


def _admit(statements, source, known):
    """Which statements this source has the standing to make. The others are kept beside, with the reason."""
    keep, aside = [], []
    for s in statements:
        why = None
        if source.role == ADOPTED and s.form == "allow":
            why = "permission can only be given in the person's own typed words"
        elif source.role == EVIDENCE:
            if s.form in ORDERS:
                why = "an instruction inside a file has no authority. Only the person can set this"
            elif s.form not in ("count", "record"):
                why = "the request does not say to use this file as its description"
            elif s.form == "count" and s.args["kind"] not in known.kinds or s.form == "record" and (
                    s.args["name"] not in known.stores or ".." not in s.args["value"] or known.stores[s.args["name"]]["index"] != s.args["index"]):
                why = "it is about nothing the request speaks of"
        if why:
            aside.append(dict(source=source.name, text=s.passage.text, at=s.passage.places, why=why))
        else:
            keep.append((s, source))
    return keep, aside


def _marks(source, settled):
    """Places in the person's own request that could not be read. They may matter, and only the person can say."""
    for x in source.problems:
        q = asked(f"unread place in {source.name} {source.version[:12]} {x['at']}", f"Part of {source.name} could not be used: {x['why']}. Does it change the request?",
                  ["it does not matter"], because=[dict(source=source.name, at=[x["at"]])])
        if settled.get(q.id) != "it does not matter":
            yield q


def _faint(passage, found, version):
    """A number the reader was not sure of, though it offered nothing else."""
    for p in passage.parts:
        words = passage.text[p.start:p.end]
        if p.sure < DOUBTFUL and not p.others and re.search(r"\d", words):
            yield asked(f"number in {passage.source} {version[:12]} {p.at}", f'"{words}" in "{passage.text}" is hard to read. Please type the sentence as it should be.',
                        because=found[0][:1])


def _corrected(passage, words, known):
    """The person's own words for a passage, or for one figure in it."""
    try:
        return [grammar.read(str(words), passage, known)]
    except Unread:
        return None


def _between(taken, unclear, settled, known, context, aside):
    """Choose between readings: by the person's answer, by another copy of the same source, or by asking. Never by guess."""
    questions, notes, first = [], [], []
    for source, passage, found in unclear:
        texts = [x[0].text for x in found]
        q = asked(f"reading of {source.name} {source.version[:12]} {passage.places[:1]}", f'"{passage.text}" can be read in {len(found)} ways. Which one is right?', texts, because=[found[0][0]])
        same = [f for f in found if source.origin and any(s.meaning == f[0].meaning and o.origin == source.origin and o is not source for s, o in taken)]
        chosen = None
        if q.id in settled:
            chosen = found[texts.index(settled[q.id])] if settled[q.id] in texts else (_corrected(passage, settled[q.id], known) or [None])[0]
        elif len(same) == 1:
            chosen = same[0]
            notes.append(f'"{texts[0]}" was read as "{chosen[0].text}", as another copy of it says')
        first.append((source, passage, found, q, chosen))
    def with_(pick):
        out = list(taken)
        for i, (source, _, found, _, chosen) in enumerate(first):
            out += _admit(pick.get(i) or chosen or found[0], source, known)[0]
        return out
    base = _outcome(_build(with_({}), settled, known, context))
    for i, (source, passage, found, q, chosen) in enumerate(first):
        if chosen:
            continue
        ends = [_outcome(_build(with_({i: f}), settled, known, context)) for f in found[1:]]
        if any(e != base for e in ends):
            questions.append(q)
        elif source.role == EVIDENCE:
            aside += _admit(found[0], source, known)[1]
    return with_({}), questions, notes


def _outcome(draft):
    """What the person would get. Two readings with the same outcome are not worth a question."""
    return repr((draft["goal"].meaning(), core(draft["description"]), sorted(q.about for q in draft["questions"]), draft["cannot"]))


def core(description):
    """A description without the names a person reads, so that two wordings of one system compare as equal."""
    if description is None:
        return None
    whole = lambda items: sorted(json.dumps(x, sort_keys=True) for x in items)
    plain = lambda items: whole({k: v for k, v in x.items() if k != "name"} for x in items)
    return dict(kinds=sorted(description["kinds"].items()), stores=whole(description["stores"]), moves=whole(description["moves"]),
                exact=sorted(description["exact"]), limits=plain(description["limits"]), purposes=plain(description["purposes"]))


def _build(taken, settled, known, context):
    """One goal and one description out of statements that are each read in a single way."""
    by, questions, sources = defaultdict(list), [], defaultdict(list)
    for s, source in taken:
        so = _supposed(s, known) if s.form == "supposed" else None
        if so:                                    # it would change the system, and the person is not sure of it
            q = asked(f'"{s.passage.text}"', f'"{s.passage.text}" is only supposed. Is it so?', ["it is so", "it is not known"], because=[s])
            if settled.get(q.id) == "it is so":
                s = so
            elif q.id not in settled:
                questions.append(q)
        if s.strength == "unclear":
            q = asked(f'"{s.passage.text}"', f'"{s.passage.text}" says "should". Must it always hold, or is it only preferred?', ["it must hold", "it is only preferred"], because=[s])
            if q.id in settled:
                s = replace(s, strength="hard" if settled[q.id] == "it must hold" else "preferred")
            else:
                questions.append(q)
        by["preference" if s.strength == "preferred" else s.form].append((s, source))
    facts, assumptions, cannot = _facts(by, settled, questions), [], []
    need = lambda q: settled[q.id] if q.id in settled else questions.append(q)
    kinds = _kinds(by, facts, known, need, assumptions, cannot)
    stores = _stores(by, facts, need, cannot)
    limits = _agree([s for s, _ in by["limit"]], need)
    bare = lambda s: {k: v for k, v in s.args.items() if k != "name"}
    unique = lambda items: list({repr(bare(s)): s for s in items}.values())
    limits, purposes, moves = unique(limits), unique([s for s, _ in by["purpose"]]), unique([s for s, _ in by["move"]])
    if not kinds or not stores or not moves:
        cannot.append("nothing in the request describes a system: what things there are, what each keeps, and what can happen")
    elif not limits and not purposes:
        need(asked("what must hold", "The request does not say what must never happen or what must stay possible. What must hold?"))
    called = lambda items: [(re.sub(r"\s+", " ", s.text).strip(" .") if [x.text for x in items].count(s.text) == 1 else f"{s.text} ({i})", s) for i, s in enumerate(items, 1)]
    titles = defaultdict(int)
    for s in moves:
        titles[s.args["name"]] += 1
    described = dict(name="what was asked for", kinds=dict(sorted(kinds.items())), stores=stores,
                     moves=[dict(s.args, name=s.args["name"] if titles[s.args["name"]] == 1 else f"{s.args['name']} {i}") for i, s in enumerate(moves, 1)],
                     limits=[dict(s.args, name=n) for n, s in called(limits)], purposes=[dict(s.args, name=n) for n, s in called(purposes)],
                     exact=sorted(k for k in kinds if any(v[0].args["exact"] and v[0].args["kind"] == k for v in by["count"] if v[1].role != EVIDENCE)))
    idle = {s.args["kind"] for s, source in by["count"] if source.role != EVIDENCE} - set(kinds)
    if idle and kinds:                         # "2 broken looms" is not the same as "2 looms", and must not be passed over
        cannot.append(f"the request counts these, and nothing else in it speaks of them: {', '.join(sorted(idle))}")
    clash = {s["name"] for s in stores} & ({grammar.name(k) for k in kinds} | {"world"})
    if clash:
        cannot.append(f"one word names both a thing and what is recorded about it: {', '.join(sorted(clash))}")

    goal, not_made = _goal(by, limits, purposes, need, sources, context)
    return dict(goal=goal, description=described if not cannot else None, questions=questions, cannot=cannot, facts=facts, assumptions=assumptions, not_made=not_made)


def _supposed(s, known):
    try:
        got = grammar.read(s.args["says"], s.passage, known)
    except Unread:
        return None
    return got[0] if got[0].form in ("limit", "purpose", "move", "record", "begin", "sees") else None


def _facts(by, settled, questions):
    """Every value that was given for one thing, with who gave it. Two values that differ go to the person."""
    facts = defaultdict(list)
    for s, source in by["count"]:
        if s.args["number"] is not None:
            facts[f"count:{s.args['kind']}"].append((s.args["number"], source.name, source.origin, s))
    for s, source in by["record"]:
        facts[f"record:{s.args['name']}"].append(([list(s.args["index"]), s.args["value"]], source.name, source.origin, s))
        if s.args["held"] is not None and source.role != EVIDENCE:        # who can see it is for the person to say
            facts[f"seen:{s.args['name']}"].append((s.args["held"], source.name, source.origin, s))
        if s.args.get("start") is not None:
            facts[f"start:{s.args['name']}"].append((s.args["start"], source.name, source.origin, s))
    for s, source in by["begin"]:
        names = [s.args["store"]] if s.args["store"] != "*" else [r.args["name"] for r, _ in by["record"] if ".." not in r.args["value"]]
        for n in dict.fromkeys(names):
            facts[f"start:{n}"].append((s.args["start"], source.name, source.origin, s))
    for s, source in by["sees"]:
        facts[f"seen:{s.args['store']}"].append((s.args["held"], source.name, source.origin, s))
    for name, found in facts.items():
        values = list(dict.fromkeys(str(v[0]) for v in found))
        if len(values) > 1:
            says = "; ".join(f'{v[1]}: "{v[3].passage.text}"' for v in {(str(v[0]), v[2]): v for v in found}.values())
            q = asked(name, f"The sources do not agree. {says}. Which is right?", values, because=[v[3] for v in found])
            if settled.get(q.id) in values:
                facts[name] = [v for v in found if str(v[0]) == settled[q.id]]
            else:
                questions.append(q)
    return dict(facts)


def _kinds(by, facts, known, need, assumptions, cannot):
    out = {}
    wanted = set()
    for s, _ in by["record"]:
        wanted |= set(s.args["index"]) | ({s.args["value"]} if s.args["value"] != "bool" and ".." not in s.args["value"] else set())
    for f in ("move", "limit", "purpose"):
        for s, _ in by[f]:
            wanted |= {k for part in ("params", "each", "some") for k in s.args.get(part, {}).values()}
    for k in sorted(wanted):
        value = facts[f"count:{k}"][0][0] if f"count:{k}" in facts else None
        if value is None:
            guess = [s.args["says"] for s, _ in by["supposed"] if k in grammar.one(s.args["says"])]
            value = need(asked(f"count:{k}", f"How many are there of this: {k}? A whole number, or \"any number of\"." + (f' You suppose: "{guess[0]}".' if guess else "")))
        if value in ("any", "any number of", "any number"):
            value = SMALLEST
            assumptions.append(f"{k}: any number was asked for. It is worked out for {SMALLEST} and checked for one more. Larger numbers are not proven.")
        if value is None:
            value = SMALLEST                       # only so that the rest can be looked at; an open question holds the description back
        elif not str(value).isdigit() or not int(value):
            cannot.append(f"{k}: at least one is needed, and a whole number")
            value = 1
        out[k] = int(value)
    return out


def _stores(by, facts, need, cannot):
    out = []
    for name in dict.fromkeys(s.args["name"] for s, _ in by["record"]):
        (index, value), given = facts[f"record:{name}"][0][0], next(s for s, _ in by["record"] if s.args["name"] == name)
        amount = ".." in value
        if amount and not value.startswith("0.."):
            cannot.append(f"{name}: an amount has to be counted from 0")
        if f"seen:{name}" in facts:
            held = facts[f"seen:{name}"][0][0]
        else:
            said = need(asked(f"seen:{name}", f'Who can see the {name.replace("_", " ")} of a {index[0]}?', [f"each {index[0]} sees its own", "nobody sees it"], because=[given]))
            held = "nobody" if said == "nobody sees it" else 0
        if f"start:{name}" in facts:
            start = facts[f"start:{name}"][0][0]
        elif amount:
            start = need(asked(f"start:{name}", f'What is the {name.replace("_", " ")} at the start? A whole number from 0 to {value[3:]}.', because=[given]))
            start = int(start or 0) if str(start or 0).isdigit() and int(start or 0) <= int(value[3:]) else cannot.append(f"{name}: {start} is not a start it can have") or 0
        else:
            said = need(asked(f"start:{name}", f'At the start, is anything recorded under "{name}"?', ["nothing is", *(["everything is"] if value == "bool" else [])], because=[given]))
            start = "all" if said == "everything is" else "empty"
        out.append(dict(name=name, index=list(index), value=value, held=held, start=start))
    return sorted(out, key=lambda s: s["name"])


def _agree(limits, need):
    """Two hard limits on one amount that leave it nowhere to be are shown together, and the person says which gives way."""
    ends = defaultdict(list)
    for s in limits:
        for part in s.args["holds"].split(" and "):
            m = re.fullmatch(r"(\w+)\[\w+\] (<|<=|>|>=|==) (\d+)", part)
            if m:
                n = int(m[3])
                ends[m[1]].append((n + (m[2] == ">") if m[2] in (">", ">=", "==") else 0, n - (m[2] == "<") if m[2] in ("<", "<=", "==") else 10 ** 9, s))
    gone = []
    for amount, found in ends.items():
        low, high = max(found, key=lambda x: x[0]), min(found, key=lambda x: x[1])
        if low[0] > high[1]:
            texts = [low[2].text, high[2].text]
            q = need(asked(f"limits on {amount}", "These two cannot both hold. Which one gives way?", texts, because=[low[2], high[2]]))
            gone += [s for s in (low[2], high[2]) if s.text == q]
    return [s for s in limits if s not in gone]


# ---- the goal

def _goal(by, limits, purposes, need, sources, context):
    note = lambda name, items: sources[name].extend(s.span() for s in items)
    wants, readers = [], [context["principal"]]
    for s, _ in by["deliverable"]:
        a = s.args
        wants.append((re.sub(r"^(?:only|just) (?:a |an |the )?", "", a["says"]), s, bool(re.match(r"(?:only|just) ", a["says"]))))
        if a.get("reader"):
            readers.append(a["reader"])
            note("audience", [s])
    outputs = list(dict.fromkeys(w[0] for w in wants))
    alone = [w for w in wants if w[2]]
    if alone and len(outputs) > 1:
        said = need(asked("deliverable", "Only one output was asked for, and then another. Which one is wanted?", outputs, because=[w[1] for w in wants]))
        outputs = [said] if said in outputs else outputs
    for s, _ in by["forbid"]:
        both = [w for w in wants if w[0] == s.args["what"] and re.match(rf"{grammar.MAKES} ", s.args["says"])]
        if both:
            said = need(asked("deliverable", f'"{both[0][0]}" is both asked for and ruled out. Which is meant?', ["make it", "do not make it"], because=[both[0][1], s]))
            outputs = [o for o in outputs if o != both[0][0]] if said == "do not make it" else outputs
    note("deliverable", [w[1] for w in wants])
    readers += [s.args["says"] for s, _ in by["audience"]]
    note("audience", [s for s, _ in by["audience"]])
    note("outcome", [s for s, _ in by["outcome"]])
    allowed, forbidden = [s for s, _ in by["allow"]], [s for s, _ in by["forbid"]]
    for a in allowed[:]:
        against = [f for f in forbidden if _against(f, a)]
        if against:                                    # until the person says otherwise, the prohibition holds
            said = need(asked(f"permission: {a.args['does']} {a.args['what']} to {a.args['to']}", f'"{a.text}" and "{against[0].text}" may rule each other out. May it be done?', ["yes", "no"], "permission", [a, against[0]]))
            if said == "yes":
                forbidden = [f for f in forbidden if f not in against or _elsewhere_sent(f, a)]
            else:
                allowed.remove(a)
    note("allowed_effects", allowed)
    note("forbidden_effects", forbidden)
    note("hard_limits", limits)
    note("acceptance", [*limits, *purposes, *(w[1] for w in wants), *forbidden])
    note("preferences", [s for s, _ in by["preference"]])
    note("suppositions", [s for s, _ in by["supposed"]])
    note("loss", [s for s, _ in by["loss"]])
    note("horizon", [s for s, _ in by["deadline"]])
    checks = [dict(check="holds in every situation", params=s.args["params"], of=s.args["holds"]) for s in limits] \
        + [dict(check="stays possible", **{k: v for k, v in s.args.items() if k != "name"}) for s in purposes] \
        + [dict(check="is delivered", of=o) for o in outputs] + [dict(check="is not done", of=f.args["does"] + " " + f.args["what"]) for f in forbidden]
    said = lambda name: list(dict.fromkeys(s.args["says"] for s, _ in by[name]))
    order = lambda items: sorted(items, key=repr)
    goal = Goal(context["revision"], context["principal"], list(dict.fromkeys(readers)) if wants or by["audience"] else None,
                "; ".join(said("outcome")) or None, order(outputs) or None,
                order(dict(params=s.args["params"], holds=s.args["holds"]) for s in limits) or None,
                [s.args.get("says") or s.text.strip(" .").lower() for s, _ in by["preference"]] or None,
                _horizon([s for s, _ in by["deadline"]], need, context), "; ".join(said("loss")) or None,
                order(dict(does=a.args["does"], what=a.args["what"], to=a.args["to"]) for a in allowed) or None,
                order(dict(does=f.args["does"], what=f.args["what"]) for f in forbidden) or None, order(checks) or None,
                said("supposed") or None, {k: v for k, v in sources.items() if v})
    return goal, [o for o in outputs if not set(re.findall(r"[a-z]+", o)) & MADE]


def _act(s):
    """What sort of act this is. All ways of letting something out count as one, so no other word gets round a prohibition."""
    return "send" if s.args["does"] in {grammar.stem(w) for w in re.findall(r"\w+", grammar.SENDS)} else s.args["does"]


KNOWN_ACTS = {grammar.stem(w) for w in re.findall(r"[a-z]+", f"{grammar.SENDS} {grammar.MAKES}")} - {grammar.stem(w) for w in "give show tell explain describe".split()}
ANYONE = {"anyone", "anybody", "anything", "anywhere", "this", "that", "these", "those"}


def _against(forbid, allow):
    """Whether a prohibition may cover what is allowed. A verb the patterns do not know could mean the same act, so then
    the things spoken of decide, and the person is asked."""
    if _act(forbid) == _act(allow):
        return True
    if {_act(forbid), _act(allow)} <= KNOWN_ACTS:
        return False
    said = _words(forbid.args["what"]) - {grammar.stem(w) for w in ANYONE}
    return not said or bool(said & _words(f"{allow.args['what']} {allow.args['to'] or ''}"))


def _elsewhere_sent(forbid, allow):
    """A prohibition that names another receiver still stands when this one is allowed."""
    m = re.search(r"\bto (?:the |a |an )?(.+)$", forbid.args["what"])
    return bool(m) and m[1] != allow.args["to"]


DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()


def _zone(name):
    if name in ("UTC", "GMT"):
        return timezone.utc
    m = re.fullmatch(r"([+-])(\d\d):?(\d\d)", name or "")
    if m:
        return timezone((1 if m[1] == "+" else -1) * timedelta(hours=int(m[2]), minutes=int(m[3])))
    try:
        return ZoneInfo(name) if name and "/" in name else None        # short names such as EST or IST mean more than one zone
    except (ZoneInfoNotFoundError, ValueError):
        return None


def _horizon(deadlines, need, context):
    """The latest moment, in the person's zone and in UTC. It stays open while a zone, a day or a date could be read two ways."""
    if not deadlines:
        return None
    unique = list({s.meaning: s for s in deadlines}.values())
    first = unique[0]
    ask = lambda about, says, options=(): need(asked(about, says, options, "schedule", unique))
    if len(unique) > 1:
        said = ask("deadline", "More than one deadline was given. Which one holds?", [s.text for s in unique])
        first = next((s for s in unique if s.text == said), None)
        if first is None:
            return dict(clock=None, day=None, zone=None, at=None)
    a = dict(first.args)
    zone = _zone(a["zone"]) if a["zone"] else _zone(context["zone"])
    if zone is None:
        said = ask("time zone", f'"{first.text}" gives no time zone that means one thing. Which zone? For example Europe/Paris or +02:00.')
        a["zone"], zone = said, _zone(said)
    else:
        a["zone"] = a["zone"] or context["zone"]
    if zone is None:
        return dict(clock=a["clock"], day=a["day"], zone=None, at=None)
    got = datetime.fromisoformat(context["received"]).astimezone(zone) if context["received"] else None
    days = _days(a["day"], a["clock"], got)
    if len(days) != 1:
        said = ask("day", f'"{first.text}" does not settle the day. Which date? Year-month-day.', [d.isoformat() for d in days])
        days = [datetime.fromisoformat(said).date()] if re.fullmatch(r"\d{4}-\d\d-\d\d", said or "") else []
    if not days:
        return dict(clock=a["clock"], day=None, zone=a["zone"], at=None)
    hour, minute = map(int, (a["clock"] or "24:00").split(":"))
    end = datetime(days[0].year, days[0].month, days[0].day, tzinfo=zone) + timedelta(hours=hour, minutes=minute)
    return dict(clock=a["clock"], day=days[0].isoformat(), zone=a["zone"], at=end.astimezone(timezone.utc).isoformat(timespec="minutes"))


def _days(day, clock, got):
    """Every date the words could mean on the day they were sent."""
    if day and (m := re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)|(\d{1,2})/(\d{1,2})/(\d{4})", day)):
        tries = [(m[1], m[2], m[3])] if m[1] else [(m[6], m[4], m[5]), (m[6], m[5], m[4])]
        out = []
        for t in tries:
            try:
                out.append(datetime(*map(int, t)).date())
            except ValueError:
                continue
        return sorted(set(out))
    if got is None:
        return []
    today = got.date()
    if day in ("today", "tomorrow"):
        return [today + timedelta(days=day == "tomorrow")]
    if day is None:                                       # a time of day alone is the next one, unless today's is already past
        return [today] if clock and got.strftime("%H:%M") < clock else [today, today + timedelta(days=1)]
    ahead = (DAYS.index(day.split()[-1]) - today.weekday()) % 7
    near = today + timedelta(days=ahead)
    return [near] if ahead and not day.startswith("next") else [near, near + timedelta(days=7)]
