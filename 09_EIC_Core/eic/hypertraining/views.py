"""A learned sense of which earlier statement a new message is about, built from views that EIC puts together itself.

A view is one way of looking at a message beside an earlier exchange: which part of each it looks at, what it takes from
the words there, and how it relates the two. The pieces are supplied by the engineer and listed below. Which views are
used together, and every weight, come from training. A representation is a set of views; `trial.py` searches for one.

Trained state is plain data: the views and a weight for each feature. Reading needs no library, network or language model.
"""
from functools import lru_cache
import math
import re

NOW = ("message", "heard")                          # the new message, and what the assistant said just before it
THEN = ("before", "said", "both")                   # an earlier exchange: the assistant's part, the user's part, both
TAKE = ("word", "stem", "shape", "pair")            # the word, its beginning, its pattern of letters and digits, two words together
NONE = -1


def every_view():
    """All views that can be put together from the pieces."""
    out = [("place", "end"), ("place", "start")]
    out += [("own", t, k) for t in THEN for k in TAKE]
    out += [("new", n, k) for n in NOW for k in TAKE]
    out += [("share", n, t, k) for n in NOW for t in THEN for k in TAKE]
    out += [("later", t, k) for t in THEN for k in TAKE]
    out += [("link", n, t, a, b) for n in NOW for t in THEN for a in TAKE[:3] for b in TAKE[:3]]
    return out


@lru_cache(200000)
def taken(text, how):
    if how == "shape":
        raw = (w.strip(".,!?;\"'()") for w in text.split())
        return frozenset(re.sub(r"(.)\1+", r"\1", re.sub(r"\d", "9", re.sub(r"[^\W\d_]", lambda m: "X" if m[0].isupper() else "x", w))) for w in raw if w)
    words = re.findall(r"[^\W\d_]+|\d+", text.lower())
    if how == "pair":
        return frozenset(f"{a} {b}" for a, b in zip(words, words[1:]))
    return frozenset(w[:4] for w in words) if how == "stem" else frozenset(words)


def part(item, i, which):
    before, said = item["history"][i]
    return before if which == "before" else said if which == "said" else before + " " + said


def rare(item, i_words, how, which):
    """How telling each word is inside this conversation: a word of every exchange says little about one of them."""
    seen = [taken(part(item, j, which), how) for j in range(len(item["history"]))]
    return sum(math.log((1 + len(seen)) / (.5 + sum(w in s for s in seen))) for w in i_words)


def look(view, item, i):
    """The features this view gives for exchange i, or for "none of them" (NONE), as name -> amount."""
    kind, n = view[0], len(item["history"])
    if kind == "place":
        return {} if i == NONE else {f"{view[1]}{min(6, n - 1 - i if view[1] == 'end' else i)}": 1.0}
    if kind == "new":
        return even(taken(item[view[1]], view[2])) if i == NONE else {}
    if kind == "own":
        return {} if i == NONE else even(taken(part(item, i, view[1]), view[2]))
    if kind == "share":
        now, amount = taken(item[view[1]], view[3]), lambda j: rare(item, now & taken(part(item, j, view[2]), view[3]), view[3], view[2])
        return {"best": max(map(amount, range(n)))} if i == NONE else {"amount": amount(i), "any": float(amount(i) > 0)}
    if kind == "later":
        if i == NONE:
            return {}
        mine = taken(part(item, i, view[1]), view[2])
        return {"amount": rare(item, mine & frozenset().union(*(taken(part(item, j, view[1]), view[2]) for j in range(i + 1, n)), taken(item["heard"], view[2])), view[2], view[1])}
    if i == NONE:
        return {}
    a, b = taken(item[view[1]], view[3]), taken(part(item, i, view[2]), view[4])
    size = 1 / math.sqrt(max(1, len(a) * len(b)))
    return {f"{x}~{y}": size for x in a for y in b}


def even(things):
    return {x: 1 / math.sqrt(len(things)) for x in things}


class Sense:
    """Trained state: views, and the weight of each feature under its view."""

    def __init__(self, views=(), weights=None, about=None):
        self.views, self.weights, self.about = [tuple(v) for v in views], weights or {}, about or {}

    def chances(self, item):
        """The chance for each earlier exchange, and last the chance that the message changes none of them."""
        scores = []
        for i in [*range(len(item["history"])), NONE]:
            scores.append(sum(x * self.weights.get("|".join(v), {}).get(f, 0.0) for v in self.views for f, x in look(v, item, i).items()))
        top = max(scores)
        out = [math.exp(s - top) for s in scores]
        return [x / sum(out) for x in out]

    def saved(self):
        return dict(format="eic-sense-1", views=self.views, weights=self.weights, about=self.about)

    @classmethod
    def restored(cls, data):
        if data.get("format") != "eic-sense-1":
            raise ValueError("unknown format of trained state")
        return cls(data["views"], data["weights"], data["about"])
