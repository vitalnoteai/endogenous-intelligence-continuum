"""A shorter account of a case that does not lose what decides it.

What decides a case is found and not guessed: from what stands at the end of it, back along everything that rests on
something else, down to the sources. Those are kept in full, and with them the person's own words, everything that is
in dispute and everything still owed. The steps in between are kept as a line that says where to find them. The rest
goes in as long as there is room, newest first, and what was left out is named.

If the room is too small for what decides the case, there is no shorter account. It says how much room it needs.
Nothing is removed from the record, whatever the length asked for.
"""
from dataclasses import dataclass
import json

from ..foundation.duties import Duties
from ..foundation.rules import CONFLICT

ENDS = ("answer", "accepted", "judged", "goal", "asked", "messages", "steering", "outcome")          # what a case comes to, and what was asked
OPEN = ("held:", "outcome:", "review:", "review due:", "unclear:", "waiting:", "offer:", "result:", "met:")
FOREIGN = "content:"                                                                  # somebody else's words: named, and put in only when the case rests on them
WORDS = ("part:",)                                                                    # what the person was taken to mean


@dataclass(frozen=True)
class Brief:
    whole: bool                   # whether everything that decides the case is in it
    text: str
    needs: int                    # characters what decides the case takes
    kept: tuple = ()              # ids of the claims in it in full
    pointed: tuple = ()           # ids of those it only points to
    left_out: tuple = ()          # names of the rest


def decisive(case):
    """(claims that decide the case, the ids of those that are sources). A source rests on nothing further."""
    standing = {c.id: c for c in case.claims()}
    rests = {}
    for claim, upon in case.record.db.execute('SELECT claim, upon FROM rests JOIN claims ON claims.id=claim WHERE "case"=? AND stands=1', (case.id,)):
        rests.setdefault(claim, []).append(upon)
    names = {c.name for c in standing.values()}
    disputed = {n for n in names if case.status(n) == CONFLICT}
    open_ = [c.id for c in standing.values() if c.name in ENDS or c.name.startswith(OPEN + WORDS) or c.name in disputed]
    found = set()
    while open_:
        id = open_.pop()
        if id in standing and id not in found:
            found.add(id)
            open_ += rests.get(id, ())
    chosen = [standing[i] for i in sorted(found)]
    return chosen, {c.id for c in chosen if not rests.get(c.id) or c.name in disputed or c.name.startswith(OPEN)}


def _full(c):
    return f"{c.name} = {json.dumps(c.value, sort_keys=True, ensure_ascii=False)} [{c.kind}, {c.source}, {c.at}, claim {c.id}]"


def _pointer(c):
    return f"{c.name}: worked out from the sources here; in full as claim {c.id}"


def shortened(case, room):
    """The case in at most `room` characters, or a Brief that is not whole and says how much it needs."""
    chosen, sources = decisive(case)
    owed = [f"owed: {d['entity']} {d['field']}, due {d['due']}, ask {d['review_by']}" for d in Duties(case.record).open(case)]
    lines = [f"{case.id}, revision {case.rev}, {case.state}", "in the person's words: " + json.dumps(case.words, ensure_ascii=False), *owed,
             *(_full(c) if c.id in sources else _pointer(c) for c in chosen)]
    ids = {c.id for c in chosen}
    rest = [c for c in reversed(case.claims()) if c.id not in ids]
    foreign, rest = [c.name for c in rest if c.name.startswith(FOREIGN)], [c for c in rest if not c.name.startswith(FOREIGN)]
    size, extra, out = len("\n".join(lines)), [], foreign
    note = lambda names: "\nleft out, still in the record: " + ", ".join(names) if names else ""
    needs = size + len(note([*foreign, *(c.name for c in rest)]))
    if needs > room:
        return Brief(False, "", needs)
    for n, c in enumerate(rest):                     # what is named as left out takes room as well, so that is counted in
        line = _full(c)
        if size + 1 + len(line) + len(note([*out, *(x.name for x in rest[n + 1:])])) <= room:
            extra.append((c.id, line))
            size += 1 + len(line)
        else:
            out.append(c.name)
    return Brief(True, "\n".join([*lines, *(x for _, x in extra)]) + note(out), needs,
                 tuple(sorted(sources)) + tuple(i for i, _ in extra), tuple(sorted(ids - sources)), tuple(out))
