"""Has the part of a rule that a case depends on ever been put to use?

A rule may hold a part that made no difference in any known case: a branch never taken, a limit never
reached. Such a part can say anything and the rule still explains all that is known, so nothing speaks
for an answer that depends on it. Here every fork in a program is noted while it runs, and the forks
one request takes are looked up among those the known cases took.

A question such as "is it minutes?" has a second trap. If hours was the only other word so far, the way
for all others is really the way for hours, and a rule that sends days along it knows nothing about days.
Only different words that took this way with success show that it is open to any.
"""
from collections import defaultdict
from time import monotonic

from .language import OPS, SPECIAL, attempt, children, with_children
from .steps import exact, parse

ENOUGH = 2              # known cases that must have used a part before it counts as tried
TAKEN = []              # forks taken by the program running now. A worker runs one at a time.


# What counts as a different way through each fork, given what went in, what came out and the steps the rule knows.
# An operation that changes nothing is not in use.
WAYS = {"condition": lambda args, value, known: {value},
        "each step": lambda args, value, known: {exact(x) if exact(x) in known else parse(x)[0] for x in value},
        "lesser": lambda args, value, known: {args[0] < args[1]} if args[0] != args[1] else (),
        "greater": lambda args, value, known: {args[0] < args[1]} if args[0] != args[1] else (),
        "same": lambda args, value, known: () if value else {("unlike", args[known])},
        "holds": lambda args, value, known: () if value else {("unlike", args[known])},
        "size_of": lambda args, value, known: {"sign"} if args[0] < 0 else (),
        "rem": lambda args, value, known: {"wraps"} if value != args[0] else ()}


def _noted(payload, args, library):
    mark, name, known = payload
    value = OPS[name].run(*args) if name in OPS else args[0]
    TAKEN[-1].update((mark, way) for way in WAYS[name](args, value, known))
    return value


SPECIAL["noted"] = _noted


def marked(expr, library):
    """The same program and library, made to note every fork."""
    marks = {}

    def note(e, name, *args, known=()):
        return ("noted", (marks.setdefault((name, repr(e)), len(marks)), name, known), *args)

    def go(e):
        head, kids = e[0], [go(k) for k in children(e)]
        if head in ("lesser", "greater", "size_of", "rem"):
            return note(e, head, *kids)
        if (tested := compared(e)) is not None:
            return note(e, head, *kids, known=tested)
        if head == "choose":
            return (head, note(e[1], "condition", kids[0]), *kids[1:])
        if head in ("both", "some"):
            return (head, *(note(k, "condition", new) for k, new in zip(e[1:], kids)))
        if head == "carry_out":
            return (head, e[1], kids[0], note(e, "each step", kids[1], known=frozenset(k for k, _ in e[1])))
        return with_children(e, kids)

    program, parts = go(expr), {name: (names, go(body)) for name, (names, body) in (library or {}).items()}
    return program, parts


def compared(e):
    """Which operand is held against a fixed value, or against a fixed list of them. None if this is no such question."""
    if e[0] == "same" and (e[1][0] == "const") != (e[2][0] == "const"):
        return int(e[1][0] == "const")
    return 1 if e[0] == "holds" and e[1][0] == "const" and e[2][0] != "const" else None


def forked(expr, library=None):
    """Does a program have more than one way through?"""
    todo, met = [expr], set()
    while todo:
        e = todo.pop()
        if e[0] in ("lesser", "greater", "size_of", "rem", "choose", "both", "some", "carry_out") or compared(e) is not None:
            return True
        if e[0] in (library or {}) and e[0] not in met:
            met.add(e[0])
            todo.append(library[e[0]][1])
        todo += children(e)
    return False


def _taken(program, env, library):
    TAKEN.append(set())
    try:
        attempt(program, env, library, 400000)
    finally:
        ways = TAKEN.pop()
    return ways


def support(expr, env, known, library=None, seconds=3.0):
    """How many known cases used the least used of all parts this case needs, counted until ENOUGH is certain. None if that cannot be said."""
    if expr[0] == "like_these" or not forked(expr, library):
        return None                                     # learned anew for each case, or only one way through
    program, parts = marked(expr, library)
    other = lambda way: isinstance(way, tuple) and way[:1] == ("unlike",)
    taken, end = _taken(program, env, parts), monotonic() + seconds
    needs, new = {way: 0 for way in taken if not other(way[1])}, {way for way in taken if other(way[1])}         # new: not yet met in a known case
    unlike = defaultdict(set)                           # by question: what else it was asked about when the answer was no
    for case in known:
        new = {way for way in new if len(unlike[way[0]]) <= ENOUGH}
        if min(needs.values(), default=ENOUGH) >= ENOUGH and not new:
            break
        if monotonic() > end:
            return None
        for way in _taken(program, case, parts):
            if way in needs:
                needs[way] += 1
            elif other(way[1]):
                unlike[way[0]].add(way[1][1])
                new.discard(way)
    # One other value explains its own success. Each further one is a case for the way being open to all.
    return min([*needs.values(), *(max(0, len(unlike[mark]) - 1) for mark, _ in new)], default=ENOUGH)
