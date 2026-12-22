"""Learns what words mean from events it can observe, by predicting which event an utterance is about.

Each lesson has four steps, always in this order:
1. EIC gets an utterance and several events that could be meant, and says how likely each one is.
2. It is told which event it was. That prediction is scored, so a lesson counts as a test before it counts as teaching.
3. The words are tied to what was there in that event. Nobody says which word goes with which part of it.
4. Each word is judged by whether it has made the predictions better than they were without it.

What can be there in an event are BCSO relations and classes, as the foundation places the parts of a system in them
(matching.py), and the parts' own names. No list says which word belongs to which: a relationship starts from nothing,
stands only while it predicts, and is given up when it stops. Names of parts help in one system only; what a word has in
common across systems is what carries over to a new one.

Utterances come from outside: people, or a language model used as a source of practice only. This module takes text from
files and never asks a model for anything. See `disconnected` for the proof that understanding runs without one.
"""
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from math import exp, log, sqrt
import re
import sys

from ..foundation.matching import ties

PLAIN = 0.3                       # the share of words that tell nothing about the event; a starting value, learned after
SOFT = 1.0                        # how many sightings the general use of a word counts for under each concept
ENOUGH = 6                        # predictions a word must have taken part in before it is judged
LATELY = 0.08                     # weight of the newest prediction in a word's recent record
SURE = 1.64                       # how many standard errors above zero its help must lie: about 1 in 20 by luck


@dataclass(frozen=True)
class Event:
    """Something that was observed to happen, as the concepts that were there."""
    id: str
    concepts: frozenset


@dataclass
class Word:
    """The record of one word: how often it was judged, how much it helped, and what became of it."""
    seen: int = 0
    judged: int = 0
    total: float = 0.0
    squares: float = 0.0
    lately: float = 0.0
    state: str = "new"            # new, held, or dropped
    past: list = field(default_factory=list)


def observed(system, move, placed=None, world=""):
    """The event of this move happening in a system: its relations to other parts, its class if known, and its own name.

    placed: part -> BCSO class, only where the foundation's match is better than chance. Without it no class is used.
    """
    relations = {("relation", r) for t in ties(system) if t.source == move for r in t.relations}
    classes = {("class", placed[move])} if placed and move in placed else set()
    return Event(f"{world or system.name}:{move}", frozenset(relations | classes | {("name", world or system.name, move)}))


def words(text):
    return re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*|\d+", text.lower())


class Lexicon:
    """What EIC takes words to mean, with the record of how well each has predicted."""

    def __init__(self):
        self.tied = defaultdict(lambda: defaultdict(float))       # concept -> word -> how often they went together
        self.size = defaultdict(float)
        self.common, self.all = defaultdict(float), 0.0
        self.words, self.plain, self.lessons, self.score = defaultdict(Word), PLAIN, 0, 0.0
        self.at = defaultdict(set)                                # word -> the concepts it is tied to
        self.bold = 1.0                                           # how much to make of the words together; learned, since words repeat each other

    # ---- predicting

    def _usual(self, w):
        return (self.common.get(w, 0) + .5) / (self.all + .5 * (len(self.common) + 1))

    def _under(self, w, c):
        tied = self.tied.get(c)
        return ((tied.get(w, 0) if tied else 0) + SOFT * self._usual(w)) / (self.size.get(c, 0) + SOFT)

    def _fit(self, w, event):
        """How much more likely this word is when this is the event than in general, as a logarithm."""
        if self.words[w].state == "dropped" or w not in self.common or not event.concepts:
            return 0.0
        usual = self._usual(w)
        here = sum(self._under(w, c) for c in event.concepts) / len(event.concepts)
        return log(self.plain + (1 - self.plain) * here / usual)

    def predict(self, text, events, none=False):
        """The chance that each of these events is the one the text is about. none: with "none of these" as one more, at the end."""
        return _shares([self.bold * sum(self._fit(w, e) for w in set(words(text))) for e in events] + [0.0] * none)

    # ---- learning

    def learn(self, text, events, actual):
        """One lesson: predict, be told, score, tie, judge. Returns the chance it had given to what happened."""
        said = sorted(set(words(text)))
        fits = {w: [self._fit(w, e) for e in events] for w in said}
        whole = [sum(f[i] for f in fits.values()) for i in range(len(events))]
        shares = _shares([self.bold * x for x in whole])
        gave = shares[actual]
        for w in said:
            if w in self.common:
                without = _shares([self.bold * (x - y) for x, y in zip(whole, fits[w])])[actual]
                self._judge(w, log(gave) - log(without), events[actual])
        self.lessons += 1
        self.score += log(gave * len(events))
        lean = whole[actual] - sum(p * x for p, x in zip(shares, whole))          # which way boldness would have helped
        self.bold = min(2.0, max(.1, self.bold + .003 * max(-5, min(5, lean))))
        self._tie(said, events[actual])
        return gave

    def _tie(self, said, event):
        told = 0.0
        for w in said:
            usual, share = self._usual(w), {c: self._under(w, c) for c in event.concepts}
            about = sum(share.values()) / max(1, len(share))
            is_about = (1 - self.plain) * about / ((1 - self.plain) * about + self.plain * usual)
            told += is_about
            for c, x in share.items():
                part = is_about * x / (about * len(share))
                self.tied[c][w] += part
                self.at[w].add(c)
                self.size[c] += part
        for w in said:
            self.common[w] += 1
            self.words[w].seen += 1
        self.all += len(said)
        if said:
            self.plain = min(.95, max(.05, self.plain + .01 * ((1 - told / len(said)) - self.plain)))

    def _judge(self, w, help, event):
        """Keep, revise or drop what the word is taken to mean, by what it did to predictions made before the answer was known."""
        r = self.words[w]
        r.judged, r.total, r.squares = r.judged + 1, r.total + help, r.squares + help * help
        r.lately += LATELY * (help - r.lately)
        if r.judged < ENOUGH or r.state == "dropped":
            if r.state == "dropped" and r.judged >= 2 * ENOUGH:
                self._again(w, "tried again")
            return
        mean = r.total / r.judged
        error = sqrt(max(1e-9, r.squares / r.judged - mean * mean) / r.judged)
        spread = sqrt(max(1e-9, r.squares / r.judged - mean * mean) * LATELY / (2 - LATELY))
        if r.state == "held" and r.lately < -SURE * spread:
            self._again(w, "it used to predict and no longer does")
        elif mean > SURE * error:
            r.state = "held"
        elif mean < -SURE * error:
            r.state, r.judged, r.total, r.squares = "dropped", 0, 0.0, 0.0
            r.past.append("dropped: it made predictions worse")

    def _again(self, w, why):
        """Start over with a word. Its old ties are let go, the reason is kept."""
        r = self.words[w]
        r.past.append(f"{why}: was {self.means(w)[:1]}")
        for c in self.at.pop(w, ()):
            self.size[c] -= self.tied[c].pop(w, 0)
        self.words[w] = Word(seen=r.seen, past=r.past)

    # ---- keeping it

    def saved(self):
        """All of it as plain data, for a claim in EIC's record."""
        return dict(tied=[[list(c), dict(t)] for c, t in self.tied.items()], common=dict(self.common), plain=self.plain, bold=self.bold, lessons=self.lessons,
                    score=self.score, words={w: vars(r) for w, r in self.words.items()})

    @classmethod
    def restored(cls, data):
        new = cls()
        for c, t in data["tied"]:
            new.tied[tuple(c)].update(t)
            new.size[tuple(c)] = sum(t.values())
            for w in t:
                new.at[w].add(tuple(c))
        new.common.update(data["common"])
        new.all, new.plain, new.bold = sum(new.common.values()), data["plain"], data["bold"]
        new.lessons, new.score = data["lessons"], data["score"]
        new.words.update({w: Word(**r) for w, r in data["words"].items()})
        return new

    # ---- reading it

    def means(self, w, most=3):
        """The concepts a word points to beyond its general use: (concept, how many times likelier), strongest first."""
        if w not in self.common:
            return []
        usual = self._usual(w)
        out = [(self._under(w, c) / usual, c) for c in self.at.get(w, ()) if self.tied[c].get(w, 0) >= 1]
        return [(c, round(x, 1)) for x, c in sorted(out, key=lambda y: (-y[0], y[1]))[:most] if x > 1.5]

    def held(self):
        return {w: self.means(w) for w, r in self.words.items() if r.state == "held"}


def _shares(logs):
    top = max(logs)
    out = [exp(x - top) for x in logs]
    total = sum(out)
    return [x / total for x in out]


def lesson(row):
    """A line of a practice file, checked. A line that gives away the answer is refused, whoever wrote it."""
    if set(row) != {"text", "event", "among", "source"} or set(row["source"]) != {"kind", "name", "date"}:
        raise ValueError("a lesson has a text, an event, the events it is among and a source")
    if row["source"]["kind"] not in ("person", "model", "made-up language"):
        raise ValueError("say what kind of source wrote it")
    if re.search(r"\bBCSOR?[:_ ]?\d", row["text"], re.I):
        raise ValueError("the text names a BCSO entry, so it would hand over the relationship instead of letting EIC find it")
    if row["event"] not in row["among"] or len(set(row["among"])) != len(row["among"]) or len(row["among"]) < 2:
        raise ValueError("the event has to be one of at least two different ones")
    return row


class Connected(RuntimeError):
    """Something tried to reach outside while EIC's own understanding was being checked."""


_watch = dict(on=False, added=False)
OUTSIDE = ("socket.connect", "socket.getaddrinfo", "socket.sendto", "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec", "ctypes.dlopen")


@contextmanager
def disconnected():
    """While this is open no connection can be made and no program started, by any code in this process. It is how a check
    of understanding shows that no language model took part. The block sits in Python itself, below every library."""
    def hook(event, args):
        if _watch["on"] and (event in OUTSIDE or event == "import" and str(args[0]).split(".")[-1] in ("llm_partner", "remote", "anthropic", "openai")):
            raise Connected(event)
    if not _watch["added"]:
        sys.addaudithook(hook)
        _watch["added"] = True
    if {"eic.llm_partner", "eic.remote"} & set(sys.modules):
        raise Connected("the language model partner is already loaded in this process")
    _watch["on"] = True
    try:
        yield
    finally:
        _watch["on"] = False
