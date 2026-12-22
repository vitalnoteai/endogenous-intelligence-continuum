"""Two things people know that a request leaves unsaid: what a thing is a kind of, and what tends to come of it.

`kinds` comes from the WordNet dictionary (tools/build_kinds.py): a nurse is a professional, a spreadsheet is a program.
`leads` comes from 1.1 million statements written by people in ATOMIC 2020 (tools/build_consequences.py): people connect a
wound with getting hurt, and an invoice with money. Both are tables made by counting. No language model is involved, and
either can be replaced by a table EIC learned itself.
"""
from functools import lru_cache
import gzip
from operator import mul

from .words import HOME, background, base, content, near, rarity, row

SIZE = 96
SPELLINGS = (("our", "or"), ("ise", "ize"), ("isation", "ization"), ("ogue", "og"), ("tre", "ter"))       # British to American
PLURALS = ((r"children", "child"), (r"women", "woman"), (r"men", "man"), (r"people", "person"), (r"ies", "y"), (r"ves", "f"), (r"es", ""), (r"s", ""))


@lru_cache(1)
def _kinds():
    out = {}
    for line in gzip.open(HOME / "kinds.tsv.gz", "rt", encoding="utf-8"):
        word, part, rest = line.rstrip("\n").split("\t")
        out[word, part] = rest
    return out


@lru_cache(20000)
def forms(word, part):
    """The forms of a word the table may know it by, nearest first."""
    w = word.lower().replace("’", "'").removesuffix("'s").strip("'-")
    tries = [w, base(w)] + [w[:-len(a)] + b for a, b in PLURALS if part == "n" and w.endswith(a) and len(w) > len(a) + 2]
    if part == "v":
        tries += [w[:-len(a)] + b for a, b in (("ies", "y"), ("es", ""), ("s", ""), ("ied", "y"), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e")) if w.endswith(a)]
    tries += [t.replace(a, b) for t in tries if t for a, b in SPELLINGS if a in t]
    tries += [w.split("-")[-1]] if "-" in w else []
    return [t for t in dict.fromkeys(tries) if t]


@lru_cache(20000)
def kinds(word, part="n"):
    """kind -> the share of the word's uses in which it is one. The word is its own kind."""
    table = _kinds()
    for w in forms(word, part):
        if (w, part) in table:
            return {w: 1.0, **{a: float(x) for a, x in (t.rsplit(":", 1) for t in table[w, part].split())}}
    return {}


def is_a(word, names, part="n"):
    """How far a word is a kind of one of these, 0 to 1."""
    known = kinds(word, part)
    return max((known.get(n, 0.0) for n in names), default=0.0)


@lru_cache(1)
def _follows():
    first, second = {}, {}
    for i, line in enumerate(gzip.open(HOME / "follows.tsv.gz", "rt", encoding="utf-8")):
        word, side, _ = line.split("\t")
        (first if side == "s" else second)[word] = i
    return first, second, memoryview(gzip.open(HOME / "follows.bin.gz").read()).cast("b")


def _unit(r):
    length = sum(map(mul, r, r)) ** 0.5 or 1.0
    return [x / length for x in r]


@lru_cache(20000)
def _row(word, side):
    first, second, rows = _follows()
    i = (first if side == "s" else second).get(word)
    return None if i is None else _unit(rows[i * SIZE:(i + 1) * SIZE].tolist())


@lru_cache(64)
def _toward(outcome):
    """An outcome in words as a direction in both tables, each with how ordinary words lie to it."""
    words = content(outcome)
    out = []
    for direction, ordinary in ((_sum([_row(w, "f") for w in words]), [r for w in list(_follows()[0])[60:4060:14] if (r := _row(w, "s"))]),
                                (_sum([row(w) for w in words]), [row(w) for w in background()])):
        seen = [near(r, direction) for r in ordinary]
        mean = sum(seen) / len(seen)
        out.append((direction, mean, (sum((x - mean) ** 2 for x in seen) / len(seen)) ** .5 or 1.0))
    return out


def _sum(rows):
    rows = [r for r in rows if r]
    return _unit([sum(c) for c in zip(*rows)]) if rows else None


def leads(words, outcome):
    """How strongly each word points to an outcome, in spreads above ordinary words, strongest first."""
    (told, m1, s1), (like, m2, s2) = _toward(outcome)
    out = []
    for w in dict.fromkeys(words):
        a, b = _row(w, "s"), row(w)
        x = (near(a, told) - m1) / s1 if a and told else 0.0
        y = (near(b, like) - m2) / s2 if b and like else 0.0
        out.append(((x + y) / 2 * rarity(w) ** .5, w))
    return sorted(out, reverse=True)


def toward(words, outcome):
    """How strongly a text points to an outcome: its two strongest words."""
    top = leads(words, outcome)[:2]
    return sum(max(0.0, x) for x, _ in top) / 2
