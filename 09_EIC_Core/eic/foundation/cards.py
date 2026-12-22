"""What BCSO's records state about a class: what drives it, what ends it, how much, at what level, how long and under what condition.

    of("BCSO:0508")            {slot: rows}, or UNKNOWN for a slot nothing was read about
    ways("BCSO:0508")          the same in the few general ways a hidden thing can behave, for forecasts

The table cards.csv is read out of the records by cards/read_records.py, with the words each fact stands in. UNKNOWN means nothing
was read; it is not a statement that nothing is so, and nothing is put in its place. Examples (one organ, one trial) are kept apart and never
count as facts about the class. The rules that read, and the grouping in WAYS, are the engineer's. Nothing here came from EIC.
"""
import csv
from functools import lru_cache
from pathlib import Path
import random

TABLE = Path(__file__).with_name("cards.csv")
UNKNOWN, CONFLICT = "unknown", "conflict"
SLOTS = ("driven by", "ended by", "amount", "level", "time", "condition")

# slot -> what the rows say -> the way a hidden thing then behaves
WAYS = {
    "ended by": {"ends by itself": "itself", "taken away by something else": "other", "used up by": "other", "held back by": "other", "countered by": "other", "made good by": "other",
                 "reversed by stopping": "itself", "goes on until": "other", "does not end": "never"},
    "amount": {"adds up with each": "each", "only adds up": "each", "adds up with time": "time", "levels off": "limit"},
    "condition": {"comes first": "before", "needs first": "before", "needs some of": "before", "let through by": "before", "past a limit": "limit", "limited by": "limit", "goes on": "during"},
}


@lru_cache(maxsize=1)
def table():
    """class -> slot -> rows"""
    out = {}
    with open(TABLE, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["class"], {}).setdefault(r["slot"], []).append(r)
    return out


def of(id, examples=False):
    held = table().get(id, {})
    rows = {s: [r for r in held.get(s, ()) if examples or r["scope"] != "example"] for s in SLOTS}
    return {s: v or UNKNOWN for s, v in rows.items()}


def ways(id):
    """slot -> the set of ways its rows speak of, or UNKNOWN. A row that says nothing about ways, such as what has to be declared, does not count."""
    out = {}
    for slot, names in WAYS.items():
        rows = of(id)[slot]
        said = {names[r["says"]] for r in rows if r["says"] in names} if rows != UNKNOWN else set()
        out[slot] = frozenset(said) or UNKNOWN
    return out


# what a statement leaves for the case to say, because the record names it without a value
OPEN = {"starts after a delay": "how long the delay is", "lasts for a time": "how long it lasts", "limited by": "what the limit is now", "past a limit": "what the limit is now",
        "comes first": "whether it has happened, and when", "needs first": "whether it holds, and since when", "comes after": "whether that has happened, and when",
        "needs some of": "how much of it there is now", "let through by": "whether it has been let through"}


def asks(id):
    """What a case has to say before the statements about this class can be checked: (question, the row it comes from). Never answered from here."""
    return [(OPEN[r["says"]], r) for rows in of(id).values() if rows != UNKNOWN for r in rows if r["says"] in OPEN]


def state(id, slot, way):
    """True, False, UNKNOWN or CONFLICT: whether the class is said to behave so. False only where its record says something else instead."""
    said = ways(id)[slot]
    if said == UNKNOWN:
        return UNKNOWN
    if "never" in said and len(said) > 1:                   # it does not end, and it ends
        return CONFLICT
    return way in said


def rivals(binding, part, most=5):
    """The card of every class a part may be, each with its odds, and the odds that none of them fits. Nothing is chosen here."""
    return dict(part=part, none=round(binding.none(part), 4), candidates=[dict(c, card=of(c["id"]), asks=asks(c["id"])) for c in binding.candidates(part, most)])


def dealt(how, seed, kinds):
    """The ways of every class as a control sees them. `kinds`: class -> what sort of thing it is.

    "classes": whole cards go to other classes. "same kind": only among classes of one kind. "values": each class keeps the slots that
    are known for it, and what stands in them is dealt out again within the slot. "as it is": the real ones.
    """
    real, rng = {c: ways(c) for c in sorted(kinds)}, random.Random(seed)
    if how == "as it is":
        return real
    if how in ("classes", "same kind"):
        out = {}
        for k in sorted(set(kinds.values())) if how == "same kind" else (None,):
            some = [c for c in real if k is None or kinds[c] == k]
            to = some[:]
            rng.shuffle(to)
            out.update({c: real[d] for c, d in zip(some, to)})
        return out
    if how == "values":
        out = {c: dict(v) for c, v in real.items()}
        for slot in WAYS:
            some = [c for c in real if real[c][slot] != UNKNOWN]
            what = [real[c][slot] for c in some]
            rng.shuffle(what)
            for c, w in zip(some, what):
                out[c][slot] = w
        return out
    raise ValueError(how)
