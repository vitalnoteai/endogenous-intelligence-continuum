"""Takes a source of language in, checks it, sets part of it aside, and learns from the rest in an order EIC chooses.

A source is a folder with `source.json` (what it is, who made it, under which license) and `lessons.jsonl`, one row for
each utterance: `text`, `event` (what it was about), `among` (the events it could have been about), `group` (the system or
scene it comes from) and `by` (person, model or made-up language). `events.jsonl` holds what was observed in each event.

The order never changes: check, set aside, learn, test with every connection blocked. What is set aside is whole systems,
so a test is always about something that was never seen, and it is chosen by a fingerprint before any lesson is given.

Several sources can be taken in side by side (`gather`). Each names in `part` what it trains, and keeps its own license
record and its own share set aside. Only a source for "words" has to tie each line to an event.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re
import time

from .language import Event, Lexicon, disconnected, words

# Licenses that allow use and keeping what is learned. Others are not refused for good: the owner has to decide.
FREE = {"CC0-1.0", "CC-BY-4.0", "CC-BY-3.0", "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ODC-BY-1.0", "PDDL-1.0", "public domain"}
PRIVATE = {"an e-mail address": r"[\w.+-]+@[\w-]+\.\w{2,}", "a phone number": r"(?<!\d)(?:\+?\d{1,3}[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\d)",
           "a card number": r"\b(?:\d[ -]?){15,16}\b", "a social security number": r"\b\d{3}-\d{2}-\d{4}\b"}
ANSWER = r"\bBCSOR?[:_ ]?\d"      # a text that names a BCSO entry hands over what EIC should find
TIED = {"words"}                  # parts whose lessons mean nothing without the event they are about
BLOCK, POOL = 200, 12             # lessons between two looks at progress, and lessons to choose from each time
ASIDE = {"held": .15, "practice": .1}      # share of systems for the final test, and for seeing progress while learning


# ---- 1. checking a source

def check(about, events, rows):
    """What stands against using a source, line by line and as a whole. Rows that fail are left out, never repaired."""
    stops, good, bad, seen, tied = [], [], Counter(), set(), about.get("part", "words") in TIED
    for k in ("name", "made by", "license", "link", "date"):
        if not about.get(k):
            stops.append(f"It does not say its {k}.")
    if about.get("license") and about["license"] not in FREE:
        stops.append(f"The license {about['license']} is not one that is known to allow this. The owner has to decide.")
    if about.get("by a model") and not about.get("model terms allow training"):
        stops.append("A model wrote it, and nothing says that the provider's terms allow training with it.")
    for r in rows:
        text, among = r.get("text"), r.get("among") or []
        why = ("no text" if not isinstance(text, str) or not words(text) else "nobody said who wrote it" if r.get("by") not in ("person", "model", "made-up language")
               else "no system or conversation it comes from" if not r.get("group")
               else None if not tied else "not tied to an event" if r.get("event") not in events else "no other event it could be about" if len(set(among)) < 2 or r["event"] not in among
               else "an event is missing" if any(e not in events for e in among) else None)
        why = why or ("hands over the answer" if re.search(ANSWER, text, re.I) else next((f"has {k}" for k, p in PRIVATE.items() if re.search(p, text)), None))
        key = (" ".join(words(text)) if isinstance(text, str) else "", r.get("event") or r.get("group"))
        why = why or ("the same line again" if key in seen else None)
        seen.add(key)
        if why:
            bad[why] += 1
        else:
            good.append(r)
    count = Counter(w for r in good for w in set(words(r["text"])))
    facts = dict(rows=len(good) + sum(bad.values()), usable=len(good), left_out=dict(bad), systems=len({r["group"] for r in good}), words=len(count),
                 often_enough=sum(n >= 20 for n in count.values()), different_events=len({r.get("event") for r in good} - {None}), by=dict(Counter(r["by"] for r in good)))
    if good and facts["systems"] < 10:
        stops.append("It has fewer than 10 systems, so nothing can be tested on one never seen.")
    if not good:
        stops.append("No line can be used.")
    return dict(ready=not stops, stops=stops, facts=facts), good


def read(folder):
    """(about, events, rows) of a source folder."""
    folder = Path(folder)
    lines = lambda name: [json.loads(x) for x in (folder / name).read_text(encoding="utf-8").splitlines() if x.strip()] if (folder / name).exists() else []
    events = {e["id"]: Event(e["id"], frozenset(tuple(c) for c in e["concepts"])) for e in lines("events.jsonl")}
    return json.loads((folder / "source.json").read_text(encoding="utf-8")), events, lines("lessons.jsonl")


# ---- 2. setting aside

def split(rows, salt="eic"):
    """Whole systems go to the final test and to the look at progress, by a fingerprint of their name and nothing else."""
    out = dict(held=[], practice=[], learn=[])
    for r in rows:
        x = int(hashlib.sha256(f"{salt}:{r['group']}".encode()).hexdigest()[:8], 16) / 16 ** 8
        out["held" if x < ASIDE["held"] else "practice" if x < sum(ASIDE.values()) else "learn"].append(r)
    prints = {k: hashlib.sha256("\n".join(sorted(json.dumps(r, sort_keys=True) for r in v)).encode()).hexdigest() for k, v in out.items()}
    return out, prints


def gather(folders):
    """Take in several sources at once: part -> events, and the rows to learn from, to see progress on and to test on.
    Returns that and one record for each source, refused ones included. Two sources can hold the same line, so a line that
    is set aside in one of them is taken out of what is learned from every other."""
    parts, records, names = {}, [], set()
    for folder in folders:
        about, events, rows = read(folder)
        verdict, good = check(about, events, rows)
        name, part = about.get("name") or str(folder), about.get("part")
        stops = [*verdict["stops"], *([] if part else ["It does not say which part it trains."]), *(["Another source has the same name."] if name in names else [])]
        names.add(name)
        aside, prints = split(good, salt=name)
        records.append(dict(source=name, part=part, ready=not stops, stops=stops, facts=verdict["facts"], prints=prints, set_aside={k: len(v) for k, v in aside.items()},
                            **{k: about.get(k) for k in ("made by", "license", "link", "date", "changes made")}))
        if stops:
            continue
        here = parts.setdefault(part, dict(events={}, held=[], practice=[], learn=[]))
        tag = lambda x: f"{name}/{x}"                          # two sources may use the same names for different things
        here["events"].update({tag(k): Event(tag(k), e.concepts) for k, e in events.items()})
        for k, some in aside.items():
            here[k] += [r | dict(source=name, group=tag(r["group"])) | (dict(event=tag(r["event"]), among=[tag(e) for e in r["among"]]) if "among" in r else {}) for r in some]
    kept = {" ".join(words(r["text"])) for p in parts.values() for r in p["held"]}
    for p in parts.values():
        for k in ("learn", "practice"):
            before = len(p[k])
            p[k] = [r for r in p[k] if " ".join(words(r["text"])) not in kept]
            p["taken out of " + k] = before - len(p[k])
    return parts, records


# ---- 3. learning in an order of its own

class Chooser:
    """Picks the next lesson. Which way of picking is used most is learned from what each did for progress on systems set
    aside for that. Picking by lot always keeps a share, so that a wrong turn shows."""
    WAYS = ("by lot", "new words", "unsure")
    LOT = 0.2

    def __init__(self, rng):
        self.rng, self.gain = rng, {w: [1.0, 1.0] for w in self.WAYS}      # way -> [progress, blocks]

    def way(self):
        if self.rng.random() < self.LOT:
            return "by lot"
        return max(self.WAYS, key=lambda w: self.gain[w][0] / self.gain[w][1] + self.rng.gauss(0, .5 / self.gain[w][1] ** .5))

    def learned(self, way, progress):
        self.gain[way][0] += progress
        self.gain[way][1] += 1

    def pick(self, way, lexicon, pool, events):
        if way == "by lot":
            return self.rng.choice(pool)
        if way == "new words":
            return max(pool, key=lambda r: sum(1 / (1 + lexicon.words[w].seen) for w in set(words(r["text"]))) / (1 + len(words(r["text"])) ** .5))
        return max(pool, key=lambda r: 1 - max(lexicon.predict(r["text"], [events[e] for e in r["among"]])))


def train(events, rows, practice, lessons, seconds=600, seed=0, way=None, lexicon=None, patience=8):
    """Learn from rows until the lessons, the time or the progress runs out. way: only this way of picking, for comparison."""
    rng, lexicon, start = random.Random(seed), lexicon or Lexicon(), time.monotonic()
    chooser, curve, best, idle = Chooser(rng), [], 0.0, 0
    left = list(rows)
    rng.shuffle(left)
    look = practice if len(practice) <= 300 else rng.sample(practice, 300)
    before, done, why = measure(lexicon, events, look)["bits"], 0, "lessons"
    while done < lessons:
        if time.monotonic() - start > seconds:
            why = "time"
            break
        now = way or chooser.way()
        for _ in range(min(BLOCK, lessons - done)):
            if not left:
                left = list(rows)
                rng.shuffle(left)
            at = [rng.randrange(len(left)) for _ in range(1 if now == "by lot" else POOL)]
            i = at[0] if now == "by lot" else (lambda r: next(j for j in at if left[j] is r))(chooser.pick(now, lexicon, [left[j] for j in at], events))
            left[i], left[-1] = left[-1], left[i]
            r = left.pop()
            lexicon.learn(r["text"], [events[e] for e in r["among"]], r["among"].index(r["event"]))
            done += 1
        after = measure(lexicon, events, look)["bits"]
        chooser.learned(now, after - before)
        curve.append(dict(lessons=done, way=now, bits=round(after, 3)))
        idle = 0 if after > best + .002 else idle + 1
        best, before = max(best, after), after
        if idle >= patience:
            why = "no more progress"
            break
    return lexicon, dict(lessons=done, seconds=round(time.monotonic() - start, 1), stopped=why, curve=curve,
                         ways={w: dict(progress=round(g[0] - 1, 3), blocks=int(g[1] - 1)) for w, g in chooser.gain.items()})


# ---- 4. testing

def measure(lexicon, events, rows):
    """How well utterances are understood: right answers, bits gained over guessing, and whether its certainty is honest."""
    right, bits, chance, bins = 0, 0.0, 0.0, [[0, 0.0, 0] for _ in range(10)]
    for r in rows:
        p = lexicon.predict(r["text"], [events[e] for e in r["among"]])
        i, top = r["among"].index(r["event"]), max(p)
        ok = p[i] == top and p.count(top) == 1
        right, chance = right + ok, chance + 1 / len(p)
        bits += _log2(p[i] * len(p))
        b = bins[min(9, int(top * 10))]
        b[0], b[1], b[2] = b[0] + 1, b[1] + top, b[2] + ok
    n = max(1, len(rows))
    return dict(asked=len(rows), right=right / n, chance=chance / n, bits=bits / n, off=sum(abs(b[1] - b[2]) for b in bins) / n)


def _log2(x):
    from math import log2
    return log2(max(x, 1e-12))


def final(lexicon, events, held, seed=0):
    """The one test at the end: whole systems never seen, every connection blocked, and half the time the right event is
    taken away, to see whether it says "none of these"."""
    rng = random.Random(seed)
    with disconnected():
        out = measure(lexicon, events, held)
        said = Counter()
        for r in held:
            gone = rng.random() < .5
            among = [events[e] for e in r["among"] if not (gone and e == r["event"])]
            p = lexicon.predict(r["text"], among, none=True)
            said[gone, p.index(max(p)) == len(among)] += 1
        out["says none when none fits"] = said[True, True] / max(1, said[True, True] + said[True, False])
        out["says none when one fits"] = said[False, True] / max(1, said[False, True] + said[False, False])
        out["bits per 1,000 lessons"] = 1000 * out["bits"] / max(1, lexicon.lessons)
        out["language model connected"] = False
    return out
