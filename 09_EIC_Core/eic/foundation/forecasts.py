"""What BCSO's links forecast about something nobody described, once it is said which parts they are about.

When a move does not do what it is said to, something unseen may be behind it. Each explanation in rivals.py says how that
unseen thing is changed and by which moves. Here each explanation is read as links: a move that uses it up, one that fills it,
one that stands in the way of another. How much BCSO speaks for the explanation then depends on which classes those moves may
belong to, and on both ends of every link: one move has to use up the very thing that the other one fills. The odds of the
classes are carried through. An explanation about parts nothing is known of gets the weight 1, neither for nor against.

Every explanation forecasts what the next step will do, so results rule some of them out. A class whose links favoured what was
ruled out loses odds by as much as it had staked on it, and one that favoured what is left gains.
"""
from collections import defaultdict

import numpy as np

from . import cards
from .binding import UNSEEN, Binding, bind, ties
from .laws import WAITED
from .mechanisms import HOLDS

FIRST, SECOND, ASKED = "first", "second", "asked"           # the step that works on it, the one that answers, the move in question
COUNTS, SWITCH, TURNS = "counts", "switch", "turns"
IS = "is"                                                   # a claim about the move itself, to be held against its card
SWITCHES = {body for r, (_, body, _) in HOLDS.items() if "not s" not in body}
FLIPS = {body for r, (_, body, _) in HOLDS.items() if "not s" in body}


def shape(body, start):
    """What sort of unseen thing a way of keeping something in mind describes, or None when BCSO's relations say nothing of it."""
    if body in SWITCHES:
        return SWITCH
    if body in FLIPS:
        return TURNS
    return COUNTS if start == "0" and "s + " in body and "@" in body else None


def links(body, start, test):
    """The links an explanation claims, between its steps, the move in question and the unseen thing. None when it claims none."""
    what, enough = shape(body, start), ">=" in test
    if what == COUNTS:                                      # it works until too much was used up, or only once enough was put in
        first = [(FIRST, "raises" if enough else "lowers", UNSEEN)] if "x[@0]" in body else []
        ends = [(SECOND if "x[@0]" in body else FIRST, "lowers" if enough else "raises", UNSEEN)] if "x[@1]" in body else []
        return [*first, *ends, (ASKED, "needs", UNSEEN)]    # where every step counts, the only step named is the one that ends it
    if what == SWITCH:
        on, off = ("opens", "shuts") if test == "{}" else ("shuts", "opens")
        return [(FIRST, on, ASKED), (SECOND, off, ASKED)]
    return None


def claims(asked, body, start, chosen, test):
    """What an explanation says of the move in question in the words of the cards (cards.py), as (slot, way)."""
    what, enough = shape(body, start), ">=" in test
    first, second = chosen[0], chosen[1] if len(chosen) > 1 else None
    end = lambda move: "itself" if move == WAITED else "other"
    if what == SWITCH and test == "{}":
        return [("condition", "before")]
    if what != COUNTS:
        return []
    if "x[@0]" not in body:                                 # every step counts, and one kind of step starts it over
        return [("amount", "time"), *([("condition", "before")] if enough else [])]
    if first == asked:                                      # it is the move's own doing
        return [("amount", "each"), ("ended by", end(second) if "x[@1]" in body else "never")]
    return [("condition", "before")] if enough else []


class Forecasts:
    """How much the links of BCSO speak for each explanation, given what each part may be."""

    def __init__(self, binding, cards=None):
        """cards: a Stated, what the records say of each class, or None to go by the links alone."""
        self.binding, self.reading, self.cards = binding, binding.reading, cards
        self._rows, self._weights, self._staked = {}, {}, {}

    def odds(self, part):
        return self.binding.odds.get(part)

    # ---- weights

    def weight(self, asked, body, start, chosen, test):
        """How much more, or less, than an explanation nothing is known about. `chosen` are the moves that fill its places."""
        claimed = self._claimed(asked, body, start, chosen, test)
        return self._value(claimed) if claimed else 1.0

    def _claimed(self, asked, body, start, chosen, test):
        claimed = links(body, start, test) or []
        who = {FIRST: chosen[0] if chosen else None, SECOND: chosen[1] if len(chosen) > 1 else None, ASKED: asked}
        said = claims(asked, body, start, chosen, test) if self.cards and chosen else []
        return tuple(sorted({(who.get(a, a), sort, who.get(b, b)) for a, sort, b in claimed} | {(asked, IS, f"{slot}={way}") for slot, way in said}))

    def in_sight(self, asked, record):
        """The same for an explanation by something in sight: the move needs that record to be so."""
        return self._value(((asked, "needs", record),))

    def _value(self, claimed):
        if claimed not in self._weights:
            v, first = self._about(claimed, claimed[0][0])
            o = self.odds(first)
            self._weights[claimed] = float(v @ o) if o is not None else 1.0
        return self._weights[claimed]

    def _about(self, claimed, part):
        """For every class `part` may have, how much BCSO speaks for the claimed links, averaged over what the others may be."""
        read, n = self.reading, len(self.reading.ids) + 1
        unseen, direct = defaultdict(list), []
        for a, sort, b in claimed:
            (unseen[a].append(sort) if b == UNSEEN else direct.append((a, sort, b)))
        out = np.ones(n)
        if unseen:
            there = read.prior("state").copy()                      # what the unseen thing may be
            for a, sorts in unseen.items():
                if a != part and self.odds(a) is not None:
                    there *= self._row(a, tuple(sorts))
            mine = _all(read.speaks[s] for s in unseen.get(part, ()))
            out = mine @ there if mine is not None else np.full(n, there.sum())
        for a, sort, b in direct:
            if sort == IS:                                  # what the record of a class says of its own way of behaving
                v = self.cards.speaks(*b.split("="))
                out = out * (v if part == a else float(v @ self.odds(a)) if self.odds(a) is not None else 1.0)
                continue
            if a == b:
                continue
            if part == a:
                o = self.odds(b)
                out = out * (read.speaks[sort] @ o if o is not None else 1.0)
            elif part == b:
                o = self.odds(a)
                out = out * (o @ read.speaks[sort] if o is not None else 1.0)
            elif self.odds(a) is not None and self.odds(b) is not None:
                out = out * float(self.odds(a) @ read.speaks[sort] @ self.odds(b))
        return out, part

    def _row(self, part, sorts):
        if (part, sorts) not in self._rows:
            self._rows[part, sorts] = self.odds(part) @ _all(self.reading.speaks[s] for s in sorts)
        return self._rows[part, sorts]

    # ---- what results say about the classes

    def after(self, asked, before, left):
        """The binding weighed again, now that of the explanations `before` only those in `left` fit what was seen.

        Each is (body, start, chosen, test). A class is judged by the share of what it staked that is still standing.
        """
        news = {}
        names = {p for x in before for p in (*x[2], asked)} & set(self.binding.odds)
        for p in names:
            staked, kept = 0.0, 0.0
            for group, still in ((before, False), (left, True)):
                total = 0.0
                for body, start, chosen, test in group:
                    total = total + self._staked_by(p, asked, body, start, chosen, test)
                if still:
                    kept = total
                else:
                    staked = total
            if np.all(np.asarray(kept) > 0):
                news[p] = np.asarray(kept) / np.asarray(staked)
        return self.binding.with_news(news)

    def _staked_by(self, part, asked, body, start, chosen, test):
        claimed = self._claimed(asked, body, start, chosen, test)
        if not claimed:
            return 1.0
        key = part, claimed
        if key not in self._staked:
            self._staked[key] = self._about(key[1], part)[0] if any(part in (a, b) for a, _, b in key[1]) else self._value(key[1])
        return self._staked[key]

    # ---- for people and for the record

    def candidate_links(self, part, least=0.02, most=8):
        """Links of BCSO that may hold for this part: both classes, the relation, its direction, and the odds that this is what the part is."""
        read, out = self.reading, []
        for c in self.binding.candidates(part, 5, least):
            for k in read.graph.links:
                if k.source == c["id"] and k.relation != "is_a":
                    out.append(dict(part=part, source=k.source, relation=k.relation, target=k.target, odds=c["odds"],
                                    target_label=read.graph.labels.get(k.target, k.target)))
        return sorted(out, key=lambda x: (-x["odds"], x["relation"], x["target"]))[:most]


def _all(arrays):
    out = None
    for a in arrays:
        out = a if out is None else out * a
    return out


class Stated:
    """The cards as weights: how much what a class states speaks for a way of behaving. A class that states nothing of the slot gets 1."""

    def __init__(self, reading, deal="as it is", seed=0, relied=0.0):
        """relied: how much more often than chance a card was right about such a way, from 0 to 1. Counted by practice/cards_fit.py."""
        self.reading, self.relied, self._held = reading, relied, {}
        self.ways = cards.dealt(deal, seed, {c: int(k) for c, k in zip(reading.ids, reading.kind)})

    def speaks(self, slot, way):
        if (slot, way) not in self._held:
            said = [self.ways[c][slot] for c in self.reading.ids]
            known = [s for s in said if s != cards.UNKNOWN]
            usual = sum(way in s for s in known) / len(known) if known else 0.0
            v = np.ones(len(said) + 1)
            if 0 < usual < 1:
                hit = usual + self.relied * (1 - usual)
                v[:-1] = [1.0 if s == cards.UNKNOWN else hit / usual if way in s else (1 - hit) / (1 - usual) for s in said]
            self._held[slot, way] = v
        return self._held[slot, way]

    def trace(self, odds, slot, way, most=5):
        """Which classes, and which rows of theirs, moved the weight of such a claim about a part with these odds, the largest first."""
        moved = odds * (self.speaks(slot, way) - 1)
        out = []
        for i in sorted(range(len(self.reading.ids)), key=lambda i: -abs(moved[i]))[:most]:
            if moved[i]:
                c = self.reading.ids[i]
                rows = cards.of(c)[slot]
                out.append(dict(id=c, moved=round(float(moved[i]), 5), says=sorted(self.ways[c][slot]),
                                rows=[(r["field"], r["words"]) for r in rows if r["says"] in cards.WAYS[slot]] if rows != cards.UNKNOWN else []))
        return out


# ---- how far to rely on them

START = 0.5               # the odds, before any case, that BCSO's forecasts are worth more than treating all explanations alike
MOST_BITS = 40.0


def trust(bits):
    """How far BCSO's forecasts are relied on, after what they have shown. `bits` is how much more they gave to what turned out to be so."""
    x = START * 2.0 ** max(-MOST_BITS, min(MOST_BITS, bits))
    return x / (x + 1 - START)


class Belief:
    """The weight of every explanation for one move's surprises: part BCSO's, part the same for all, by how far BCSO has earned it.

    So BCSO can never cost more than the share it is trusted with. Wrong forecasts take trust away, and right ones give it back.
    """

    def __init__(self, forecasts, asked, explanations, bits=0.0):
        """explanations: (body, start, chosen moves, test) for an unseen cause, or the name of a record for one in sight."""
        raw = [forecasts.in_sight(asked, x) if isinstance(x, str) else forecasts.weight(asked, *x) for x in explanations]
        usual = sum(raw) / len(raw) if raw else 1.0
        self.staked = dict(zip(explanations, (w / usual if usual else 1.0 for w in raw)))
        self.trust = trust(bits)

    def weight(self, x):
        return 1 - self.trust + self.trust * self.staked.get(x, 1.0)

    def shown(self, x):
        """How many bits BCSO's forecasts gained or lost, now that this explanation has proven right."""
        return float(np.log2(max(2.0 ** -MOST_BITS, self.staked.get(x, 1.0))))


class Believing:
    """What rivals.py asks for one live system. What it finds out goes back to the classes the parts may be, so results decide between them."""

    def __init__(self, system, graph, bits=0.0, cards=None):
        binding = bind(system, (), graph)
        self.system, self.bits, self.forecasts = system, bits, Forecasts(binding, Stated(binding.reading, **cards) if cards else None)

    def __call__(self, move, explanations):
        return Belief(self.forecasts, move, explanations, self.bits)

    def learned(self, move, before, left):
        """Of the explanations `before`, only those in `left` fit what was seen of this move."""
        unseen = [[x for x in group if not isinstance(x, str)] for group in (before, left)]
        if all(unseen):
            self.forecasts = Forecasts(self.forecasts.after(move, *unseen), self.forecasts.cards)

    def said(self, events=()):
        """What each part may be after all of it: the description, what was seen to happen, and which forecasts came true."""
        b = self.forecasts.binding
        return Binding(b.what, ties(self.system, events), b.reading, b.news).said()
