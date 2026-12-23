"""Has the part of a rule that a case depends on ever been put to use?

A rule may hold a part that made no difference in any known case: a branch never taken, a limit never
reached. Such a part can say anything and the rule still explains all that is known, so nothing speaks
for an answer that depends on it. Here every fork in a program is noted while it runs, and the forks
one request takes are looked up among those the known cases took.

A question such as "is it minutes?" has a second trap. If hours was the only other word so far, the way
for all others is really the way for hours, and a rule that sends days along it knows nothing about days.
Only different words that took this way with success show that it is open to any.

A rule may also leave two ways apart that nothing has brought together. "Remove" goes one way and "keep" another, and
of those to keep it matters whether the smaller or the larger are meant. If nobody has yet asked to remove the smaller
ones, no case has shown the way for "remove" what to do with them, whatever it says about them.

Two more things pass in silence. A limit tells the amounts below it from those above, and says nothing about an
amount further out than any so far: "severe up to 8, moderate from there on" was never asked about a 15. And a
ranking has to put equals in some order. If that decides the answer, and no known case turned on it, it is a guess.
The same goes for the largest of several pairs, "58 hours, Ann" and "58 hours, Dora", where the name breaks the tie,
for whatever takes the first of those it finds, if so far there never was more than one to find, and for a list
without repeats, which keeps the first of each.
"""
from collections import defaultdict
from decimal import Decimal
from time import monotonic

from .language import OPS, SPECIAL, attempt, children, free, substitute, with_children
from .steps import exact, parse

SPLITTING = ("lesser", "greater", "size_of", "rem", "cut")          # operations that go one of two ways by themselves
ENOUGH = 2              # known cases that must have used a part before it counts as tried
LATE = -1
TAKEN = []              # forks taken by the program running now. A worker runs one at a time.


# What counts as a different way through each fork, given what went in, what came out and the steps the rule knows.
# An operation that changes nothing is not in use.
WAYS = {"condition": lambda args, value, known: {value},
        "each step": lambda args, value, known: {exact(x) if exact(x) in known else parse(x)[0] for x in value},
        "lesser": lambda args, value, known: {args[0] < args[1]} if args[0] != args[1] else (),
        "greater": lambda args, value, known: {args[0] < args[1]} if args[0] != args[1] else (),
        "same": lambda args, value, known: () if value else {("unlike", args[known])},
        "holds": lambda args, value, known: () if value else {("unlike", args[known])},
        "less": lambda args, value, known: {("far", 1 if value == known else -1, args[known])} if type(args[known]) in (int, Decimal) else (),
        "size_of": lambda args, value, known: {"sign"} if args[0] < 0 else (),
        "cut": lambda args, value, known: {len(value) > 1},                     # was there anything to cut at?
        "rem": lambda args, value, known: {"wraps"} if value != args[0] else ()}


def _noted(payload, args, library):
    mark, name, known = payload
    value = OPS[name].run(*args) if name in OPS else args[0]
    TAKEN[-1].update((mark, way) for way in WAYS[name](args, value, known))
    return value


SPECIAL["noted"] = _noted


def _turned(name, args, library):
    """The largest, the smallest, or all in order, with those that begin alike in the opposite order. For anything but records it changes nothing.
    Whatever takes the first of several that are alike takes the last of them instead."""
    items, *sought = args
    if name in ENDS:
        return OPS[ENDS[name]].run(items)
    if name == "distinct":
        return OPS[name].run(items[::-1])[::-1]
    if name == "where":
        return items.rindex(*sought) if isinstance(items, str) else len(items) - 1 - items[::-1].index(*sought)
    if name == "lookup":
        return OPS["lookup"].run(items[::-1], *sought)
    if not items or not all(isinstance(x, tuple) and x for x in items):
        return OPS[name].run(items)
    if name == "sort":
        return tuple(sorted(sorted(items, reverse=True), key=lambda x: x[0]))
    best = OPS[name].run([x[0] for x in items])
    return OPS["smallest" if name == "largest" else "largest"].run([x for x in items if x[0] == best])


SPECIAL["turned"] = _turned
ENDS = {"first": "last", "last": "first"}
RANKED = ("largest", "smallest", "sort", "where", "lookup", "distinct", *ENDS)
CHOOSING = ("most", "least", "order", "pick", "spot")        # those that look at the items by a question or a measure of their own


def marked(expr, library):
    """The same program and library, made to note every fork."""
    marks = {}

    def note(e, name, *args, known=()):
        return ("noted", (marks.setdefault((name, repr(e)), len(marks)), name, known), *args)

    def limits(e):
        """Inside a question that decides between two ways: every amount that is held against a fixed limit."""
        if e[0] == "less" and (e[1][0] == "const") != (e[2][0] == "const"):
            return note(e, "less", *children(e), known=int(e[1][0] == "const"))
        return with_children(e, [limits(k) for k in children(e)]) if e[0] in ("both", "some", "no", "noted") else e

    def go(e):
        head, kids = e[0], [go(k) for k in children(e)]
        if head in SPLITTING:
            return note(e, head, *kids)
        if (tested := compared(e)) is not None:
            return note(e, head, *kids, known=tested)
        if head == "choose":
            return (head, note(e[1], "condition", limits(kids[0])), *kids[1:])
        if head in ("both", "some"):
            return (head, *(note(k, "condition", new) for k, new in zip(e[1:], kids)))
        if head == "carry_out":
            return (head, e[1], kids[0], note(e, "each step", kids[1], known=frozenset(k for k, _ in e[1])))
        return with_children(e, kids)

    # A rule whose answer is yes or no is a question from top to bottom, and its limits decide just as those inside a choice do.
    program, parts = limits(go(expr)), {name: (names, go(body)) for name, (names, body) in (library or {}).items()}
    return program, parts


def compared(e):
    """Which operand is held against a fixed value, or against a fixed list of them. None if this is no such question."""
    if e[0] == "same" and (e[1][0] == "const") != (e[2][0] == "const"):
        return int(e[1][0] == "const")
    return 1 if e[0] == "holds" and e[1][0] == "const" and e[2][0] != "const" else None


def turned(expr, library=None):
    """The same program and library once for every place that puts equals in some order, and there the last of them goes first."""
    library, out = library or {}, []

    def other(e):
        if e[0] in RANKED:
            return ("turned", e[0], *children(e))
        if e[0] not in CHOOSING:
            return None
        (_, names, body), items = children(e)
        if len(names) > 1 and set(names) & set(free(items)):
            return None
        across = lambda spot: ("sub", ("sub", ("count", items), ("const", 1)), spot)                       # counted from the other end now
        new = (e[0], ("fn", names, substitute(body, {n: across(("var", n)) for n in names[1:]})), ("reverse", items))
        return across(new) if e[0] == "spot" else new

    def each(e):
        """The expression with one such place turned, for every one of them."""
        new = other(e)
        if new is not None:
            yield new
        kids = list(children(e))
        for i, k in enumerate(kids):
            yield from (with_children(e, [*kids[:i], one, *kids[i + 1:]]) for one in each(k))

    out += [(one, library) for one in each(expr)]
    out += [(expr, {**library, name: (names, one)}) for name, (names, body) in library.items() for one in each(body)]
    return out


def forked(expr, library=None):
    """Does a program have more than one way through?"""
    todo, met = [expr], set()
    while todo:
        e = todo.pop()
        if e[0] in (*SPLITTING, "choose", "both", "some", "less", "carry_out", *CHOOSING, *RANKED) or compared(e) is not None:
            return True
        if e[0] in (library or {}) and e[0] not in met:
            met.add(e[0])
            todo.append(library[e[0]][1])
        todo += children(e)
    return False


def _questions(e, names):
    """Every question about the case itself that decides between two ways through a program."""
    own = [e[1]] if e[0] == "choose" and set(free(e[1])) <= names else []
    return [*own, *(q for k in children(e) for q in _questions(k, names))]


def _path(e, env, library):
    """The questions about the case itself that led to its answer, each with how it came out."""
    met = {}
    if e[0] == "choose" and set(free(e[1])) <= set(env):
        ok, yes = attempt(e[1], env, library)
        if ok:
            return {e[1]: yes, **_path(e[1], env, library), **_path(e[2] if yes else e[3], env, library)}
    for k in children(e):
        met |= _path(k, env, library)
    return met


def apart(expr, env, known, library=None, seconds=1.0):
    """Does this case bring together what no known case did, though each of it matters on some way through the program?"""
    every, end = set(_questions(expr, set(env))), monotonic() + seconds
    if len(every) < 2:
        return False
    path = _path(expr, env, library)
    rest = {q: yes for q in every - set(path) for ok, yes in [attempt(q, env, library)] if ok}
    for case in known:
        if not rest or monotonic() > end:
            return False
        if path.items() <= _path(expr, case, library).items():
            rest = {q: yes for q, yes in rest.items() if attempt(q, case, library) != (True, yes)}
    return bool(rest)


def _taken(program, env, library):
    TAKEN.append(set())
    try:
        attempt(program, env, library, 400000)
    finally:
        ways = TAKEN.pop()
    return ways


def support(expr, env, known, library=None, seconds=3.0):
    """How many known cases used the least used of all parts this case needs, counted until ENOUGH is certain. None if that is no question, LATE if there was no time to tell."""
    if expr[0] == "like_these" or not forked(expr, library):
        return None                                     # learned anew for each case, or only one way through
    program, parts = marked(expr, library)
    other = lambda way: isinstance(way, tuple) and way[:1] == ("unlike",)
    far = lambda way: isinstance(way, tuple) and way[:1] == ("far",)
    taken, end = _taken(program, env, parts), monotonic() + seconds
    differs = lambda one, case: attempt(one[0], case, one[1], 400000) != attempt(expr, case, library, 400000)
    swapped = {("equals", i): one for i, one in enumerate(turned(expr, library)) if differs(one, env)}      # where the order of equals decides this very case
    needs, new = {way: 0 for way in taken if not other(way[1]) and not far(way[1])}, {way for way in taken if other(way[1])}         # new: not yet met in a known case
    outer = {way for way in taken if far(way[1])}       # amounts further from a limit than any so far
    needs |= dict.fromkeys(swapped, 0)
    unlike = defaultdict(set)                           # by question: what else it was asked about when the answer was no
    for case in known:
        new = {way for way in new if len(unlike[way[0]]) <= ENOUGH}
        if min(needs.values(), default=ENOUGH) >= ENOUGH and not new and not outer:
            break
        if monotonic() > end:
            return LATE
        for place, one in swapped.items():
            needs[place] += needs[place] < ENOUGH and differs(one, case)
        for way in _taken(program, case, parts):
            if way in needs:
                needs[way] += 1
            elif other(way[1]):
                unlike[way[0]].add(way[1][1])
                new.discard(way)
            elif far(way[1]):
                mark, (_, side, amount) = way
                outer = {o for o in outer if not (o[0] == mark and o[1][1] == side and side * amount >= side * o[1][2])}
    # One other value explains its own success. Each further one is a case for the way being open to all.
    # Being a little further out than all so far is less of a leap than taking a way that nothing has taken.
    return min([*needs.values(), *(max(0, len(unlike[mark]) - 1) for mark, _ in new), *(ENOUGH - 1 for _ in outer)], default=ENOUGH)
