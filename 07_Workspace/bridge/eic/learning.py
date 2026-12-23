"""Turning solved work into reusable parts.

When the same shape keeps appearing inside different successful programs, naming it makes every later
program that needs it shorter, and shorter programs are found sooner. A part is proposed only if the
whole collection of programs becomes shorter once the part itself is paid for.
"""
import random
from collections import Counter

from .language import attempt, bits, children, count_nodes, free, with_children


def subtrees(expr):
    yield expr
    for k in children(expr):
        yield from subtrees(k)


def closed(expr):
    """No reference to a name bound outside the piece except as an ordinary argument."""
    return expr[0] not in ("var", "const", "fn", "table") and count_nodes(expr) >= 3


def shape(expr, limit=3):
    """The piece with its varying leaves replaced by arguments: (pattern, argument expressions)."""
    names = {}

    def go(e, bound):
        if e[0] == "var" and e[1] not in bound:
            if e[1] not in names:
                names[e[1]] = f"p{len(names) + 1}"
            return ("var", names[e[1]])
        if e[0] == "fn":
            return ("fn", e[1], go(e[2], bound | set(e[1])))
        return with_children(e, [go(k, bound) for k in children(e)]) if children(e) else e

    pattern = go(expr, frozenset())
    return (pattern, tuple(names)) if len(names) <= limit else None


def canonical(expr):
    """Bound names numbered in order, so equal pieces look equal wherever they were found."""
    counter = [0]

    def go(e, names):
        if e[0] == "var":
            return ("var", names.get(e[1], e[1]))
        if e[0] == "fn":
            fresh = []
            for _ in e[1]:
                counter[0] += 1
                fresh.append(f"n{counter[0]}")
            return ("fn", tuple(fresh), go(e[2], {**names, **dict(zip(e[1], fresh))}))
        return with_children(e, [go(k, names) for k in children(e)]) if children(e) else e

    return go(expr, {})


def abstractions(expr):
    """Pieces of a program worth considering, each with whole sub-expressions optionally lifted out."""
    for piece in subtrees(expr):
        if not closed(piece):
            continue
        made = shape(canonical(piece))
        if made and made[1]:
            yield made[0], len(made[1])
        # Lift one argument expression out, giving a more general piece.
        kids = children(piece)
        for i, k in enumerate(kids):
            if k[0] not in ("var", "const", "fn") and not _uses_bound(k, piece):
                general = with_children(piece, [("var", "hole") if j == i else c for j, c in enumerate(kids)])
                made = shape(canonical(general))
                if made and made[1] and count_nodes(made[0]) >= 3:
                    yield made[0], len(made[1])


def _uses_bound(e, _):
    return False


def compress(programs, library, signatures, most=3):
    """[(name, argument names, body, gain, uses)] for pieces that shorten the collection."""
    out, taken = [], {body for _, body in library.values()}
    seen_in, uses = {}, Counter()
    for owner, program in programs:
        here = set()
        for pattern, size in abstractions(program):
            uses[pattern] += 1
            here.add(pattern)
        for pattern in here:
            seen_in.setdefault(pattern, set()).add(owner)
    options = []
    for pattern, owners in seen_in.items():
        if len(owners) < 2 or pattern in taken:
            continue
        size = bits(pattern)
        args = len(free(pattern))
        gain = uses[pattern] * (size - 5 - 3 * args) - size - 8
        if gain > 0:
            options.append((gain, repr(pattern), pattern, args, uses[pattern], len(owners)))
    options.sort(key=lambda t: (-t[0], t[1]))
    for gain, _, pattern, args, count, owners in options:
        if any(pattern in list(subtrees(p)) or p in list(subtrees(pattern)) for _, _, p, _, _ in out):
            continue
        names = tuple(free(pattern))
        out.append((f"part{len(library) + len(out) + 1}", names, pattern, gain, count))
        if len(out) >= most:
            break
    return out


def settings(names, body, library, tries=160):
    """Argument values on which a new part gives results, of kinds that occur in real goals."""
    from .practice import invent_column
    rng = random.Random(1)
    kinds = ("int", "str", ("list", "int"), ("list", "str"), ("list", ("list", "int")), "dec", "bool", ("list", ("tup", "int", "int")), ("list", ("list", "str")))
    for _ in range(tries):
        columns = [invent_column(k, 6, rng) for k in [rng.choice(kinds) for _ in names]]
        envs = [dict(zip(names, row)) for row in zip(*columns)]
        if sum(attempt(body, e, library, 20000)[0] for e in envs) >= 3:
            yield envs


def signature(names, body, samples, library):
    """Argument and result kinds of a new part, read off from values it was used on."""
    from .values import fill, typeof, unify
    kinds, result = [None] * len(names), None
    for env in samples:
        ok, value = attempt(body, env, library, 50000)
        if not ok:
            continue
        try:
            kinds = [unify(k, typeof(env[n])) for k, n in zip(kinds, names)]
            result = unify(result, typeof(value))
        except TypeError:
            return None
    if result is None or None in kinds:
        return None
    return tuple(fill(k) for k in kinds), fill(result)
