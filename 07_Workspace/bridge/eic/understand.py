"""Turning wording into a goal, and a result back into the wording the person uses.

A kind of request is whatever can be read by one structure. Its goal has a row for every worked
example and, unlabelled, for every request still waiting. Some examples are set aside before any
search and are used only to test what the search found.
"""
import hashlib
import re
from collections import Counter
from decimal import Decimal
from math import log, log2
from time import monotonic

from . import reading as R
from .language import attempt, free, substitute
from .search import Goal
from .values import near, plain, unpack, word

CONSTANTS = (("int", 0, 3), ("int", 1, 3), ("int", 2, 4))
ALONE = re.compile(r"(?<![\w.])\d{1,9}(?:\.\d{1,6})?(?!\w|\.\d)")


# ---------------------------------------------------------------- structures as data

def freeze(node):
    name = type(node).__name__
    if name == "Record":
        return ["Record", [p if isinstance(p, str) else freeze(p) for p in node.parts]]
    if name == "Sequence":
        return ["Sequence", node.sep, freeze(node.item), node.arity, node.last]
    if name == "Either":
        return ["Either", [freeze(f) for f in node.forms]]
    if name == "Notation":
        return ["Notation", node.kind, node.style, freeze(node.leaf) if node.leaf else None, freeze(node.real) if node.real and node.real is not node.leaf else None]
    if name == "Real":
        return [name, node.form, node.comma, node.places, node.short]
    if name == "Whole":
        return [name, node.form]
    if name == "Flag":
        return ["Flag", node.yes, node.no]
    return [name, node.text] if name == "Fixed" else [name]


def thaw(data):
    name = data[0]
    if name == "Record":
        return R.Record([p if isinstance(p, str) else thaw(p) for p in data[1]])
    if name == "Sequence":
        return R.Sequence(data[1], thaw(data[2]), data[3], last=data[4] if len(data) > 4 else None)
    if name == "Either":
        return R.Either([thaw(f) for f in data[1]])
    if name == "Notation":
        return R.Notation(unpack(data[1]), unpack(data[2]), thaw(data[3]) if data[3] else None, thaw(data[4]) if data[4:] and data[4] else None)
    return {"Whole": R.Whole, "Real": R.Real, "Flag": R.Flag, "Fixed": R.Fixed}.get(name, lambda *a: R.Text())(*data[1:])


class Meaning(R.Reading):
    """A stored reading: same structure, same variable names, without the texts it came from."""

    def __init__(self, node, keep, shape=()):
        self.node, self.keep, self.sample, self.shape = node, [(i, k) for i, k in keep], [], shape

    @classmethod
    def learn(cls, texts):
        found = R.Reading(texts)
        shape = [(n, k, tag) for n, k, _, tag in found.columns(texts[:1])]
        return cls(found.node, found.keep, shape)

    def state(self):
        return {"node": freeze(self.node), "keep": [[i, k] for i, k in self.keep], "shape": [list(s) for s in self.shape]}

    @classmethod
    def load(cls, state):
        return cls(thaw(state["node"]), [(i, unpack(k)) for i, k in state["keep"]], [(n, unpack(k), tag) for n, k, tag in state.get("shape", ())])

    def variables(self):
        """[(name, kind, label)] of the facts a request of this kind states, without copies of raw text."""
        return [(n, k, tag) for n, k, tag in self.shape or () if not tag.endswith("as written")]

    def facts(self, text):
        """Typed quantities stated by one request: [(name, kind, value, label)], or None if it does not fit."""
        try:
            return [(n, k, c[0], tag) for n, k, c, tag in self.columns([text])]
        except (ValueError, ArithmeticError, TypeError, LookupError, RecursionError):       # whatever the reason, it does not fit
            return None


# ---------------------------------------------------------------- wording

DULL = set("a an and are as at be by can do does for from given has have how i if in is it its of on or that the then there these they this to was what "
           "when where which will with you your".split())


def words(text):
    return [w for w in re.findall(r"[a-z]{2,}", text.lower()) if w not in DULL]


def likeness(text, vocabulary, spread):
    """Share of a request's telling words that a known kind also uses."""
    own = set(words(text))
    if not own:
        return 0.0
    price = {w: log(1 + 8 / (1 + spread.get(w, 0))) for w in own | set(vocabulary)}
    both = sum(price[w] for w in own & set(vocabulary))
    return both / max(sum(price[w] for w in own), 1e-9) * min(1.0, 2 * both / max(sum(price[w] for w in vocabulary), 1e-9))


def foreign(text, wording, known):
    """Does a request share no more with a kind than words like "what is", and speak of things the kind never speaks of?

    "What is the capital of Denmark?" can be read like "What is 5 + 3?", as "What is" with something after it.
    Whether new words are news depends on the kind: some bring one in every request, others never do.
    """
    if words(" ".join(wording)) or not known:
        return False
    theirs = [set(words(t)) for t in known]
    met = Counter(w for t in theirs for w in t)
    return len(set(words(text)) - met.keys()) > 2 * max(sum(met[w] == 1 for w in t) for t in theirs)


def marks(texts, others):
    """Telling words that all of these requests contain and none of the others."""
    return set.intersection(*(set(words(t)) for t in texts)) - {w for t in others for w in words(t)} if texts else set()


def aside(questions):
    """The quarter of a batch that no search will see. Fixed by content, so a retry cannot reshuffle it."""
    if len(questions) == 1:
        return {q for q in questions if _mark(q) % 4 == 0}
    return set(sorted(questions, key=_mark)[:min(12, round(len(questions) / 4))])


def _mark(question):
    return int(hashlib.sha256(("aside" + question).encode()).hexdigest(), 16)


def rebind(reading, text):
    """Fill a known kind's variables from a request worded differently: its numbers and names, in order.

    Only when the count and types fit exactly, so nothing is silently dropped or invented.
    """
    needs = [(name, kind) for i, (name, kind, *_) in enumerate(Meaning.load(reading).variables()) if name]
    if not needs or any(k not in ("int", "dec") and k != ("list", "int") for _, k in needs):
        return None
    lists = [k for _, k in needs if isinstance(k, tuple)]
    numbers = re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w])", text)
    if lists and (len(needs) > 1 or len(numbers) < 2) or not lists and len(numbers) != len(needs):
        return None
    try:
        if lists:
            return [(needs[0][0], needs[0][1], tuple(int(n) for n in numbers), "")]
        return [(name, kind, int(n) if kind == "int" else Decimal(n), "") for (name, kind), n in zip(needs, numbers)]
    except (ValueError, ArithmeticError):
        return None


def carried(program, old, new, texts, most=40):
    """A rule found under an earlier reading of the same requests, in the quantities of this one. None if they do not carry over.

    Each quantity the rule uses is matched to one that has the same value in every request both readings understand.
    """
    if old.state() == new.state():
        return program
    both = [(a, b) for a, b in (({n: (k, v) for n, k, v, _ in m.facts(t) or ()} for m in (old, new)) for t in texts[:most]) if a and b]
    names = {}
    for need in free(program):
        same = [n for n in both[0][1] if all(need in a and b.get(n) == a[need] for a, b in both)] if len(both) >= 3 else []
        if not same:
            return None
        names[need] = ("var", need if need in same else same[0])
    return substitute(program, names)


# ---------------------------------------------------------------- goals

def stated(meaning, most=6):
    """The numbers that every request of this kind mentions ("is it above 0.9?") are likelier to matter than any others."""
    found = dict.fromkeys(text for phrase in meaning.wording() for text in ALONE.findall(phrase))
    named = {(kind, value) for kind, value, _ in CONSTANTS}
    values = [v for v in dict.fromkeys(("dec", Decimal(t)) if "." in t else ("int", int(t)) for t in found) if v not in named]
    return tuple((*v, 5 + log2(len(values))) for v in values) if len(values) <= most else ()


def goals(meaning, examples, waiting=(), must=None):
    """[(answer form, goal)], likeliest answer form first.

    waiting: requests nobody has answered yet. must: {request: answers known to be wrong}, for those that
    the method in service leaves without a right answer. A better method has to give them one.
    """
    rows = [(meaning.facts(q), a) for q, a in examples]
    rows = [(f, a) for f, a in rows if f is not None]
    if len(rows) < 2:
        return []
    must = must or {}
    open_ = [(q, meaning.facts(q)) for q in list(dict.fromkeys([*must, *waiting]))[:12]]
    open_ = [(q, f) for q, f in open_ if f is not None]
    asked = [f for _, f in open_]
    names, kinds = [n for n, *_ in rows[0][0]], {n: k for n, k, *_ in rows[0][0]}
    columns = {n: [f[i][2] for f, _ in rows] + [f[i][2] for f in asked] for i, n in enumerate(names)}
    costs = {n: 7 for n, _, _, tag in rows[0][0] if tag.endswith("as written")}
    out, constants = [], (*CONSTANTS, *stated(meaning))
    for form in R.answers([a for _, a in rows], like=meaning.node)[:3]:
        try:
            wanted = [form.parse(R.plainly(a)) for _, a in rows]
        except (R.Mismatch, ValueError, ArithmeticError):
            continue
        wrong = {len(rows) + i: tuple(v for v in (_parsed(form, a) for a in must[q]) if v is not None) for i, (q, _) in enumerate(open_) if q in must}
        out.append((form, Goal(names, kinds, columns, wanted, form.kind, constants, costs=costs, must=wrong)))
    return out


def _parsed(form, answer):
    try:
        return form.parse(R.plainly(answer).strip())
    except (R.Mismatch, ValueError, ArithmeticError):
        return None                             # not even written like a right answer


def fitted(form, goal, program, answers, library=None, until=1e18):
    """Choose the number style that makes computed values print as the examples do. Forms without such numbers leave nothing to choose."""
    if "Real" in repr(freeze(form)):
        values = []
        for r in range(goal.known):
            if values and monotonic() > until:
                break
            values.append(attempt(program, goal.env(r), library, 400000)[1])
        R.tune(form, values, [R.plainly(a).strip() for a in list(answers)[:len(values)]])
    return form


def wording(form, value):
    try:
        return form.show(value)
    except (ValueError, TypeError, ArithmeticError, StopIteration, IndexError, KeyError):
        return None


def matches(form, given, value):
    """Would the person who gave this answer accept what EIC would write? What counts is the text they would get to see."""
    shown, given = wording(form, value), R.plainly(given).strip()
    if shown is None or shown.strip() == given:
        return shown is not None
    try:
        return near(form.parse(shown.strip()), form.parse(given))
    except (R.Mismatch, ValueError, TypeError, ArithmeticError):
        return False


def widens(wide, narrow, texts, text, used=None):
    """Does a wider reading take in one more text without losing what is needed? used: names of the needed quantities, or all of them.

    Each one must still be drawn from the other texts, by itself or as one place in a list, and stated by the new text too.
    """
    if wide.facts(text) is None:
        return False
    texts = [t for t in texts if narrow.facts(t) is not None]
    try:
        drawn = wide.columns(texts)
    except R.Mismatch:
        return False
    carriers = {repr(tuple(v[j] for v in c)): n for n, _, c, _ in drawn for j in (2, 1, 0) if all(isinstance(v, tuple) and len(v) > j for v in c)}
    carriers.update((repr(tuple(c)), n) for n, _, c, _ in reversed(drawn))
    needed = {carriers.get(repr(tuple(c))) for n, _, c, tag in narrow.columns(texts) if (n in used if used else not tag.endswith(("as written", "form", "forms")))}
    return None not in needed and not needed & wide.unstated(text)


def telling(facts):
    """The facts of a request in plain terms."""
    out = []
    for name, kind, value, tag in facts or ():
        if not tag.endswith("as written"):
            shown = str(plain(value))
            out.append({"name": name, "what": tag or word(kind), "type": word(kind), "value": shown[:240] + ("…" if len(shown) > 240 else "")})
    return out


def title(text):
    line = next((l.strip() for l in text.strip().split("\n") if l.strip()), "request")
    return line[:90] + ("…" if len(line) > 90 else "")


def tally(texts):
    return Counter(w for t in texts for w in set(words(t)))
