"""Make a procedure EIC does not have, from what it should do.

What is known is a set of cases: what goes in and what should come out. The search builds forward from the inputs with a
few general operations, and backward from the wanted result: what would have to be added, taken away, or decided for a
piece it already has to become the answer. Pieces that behave the same on every case seen are kept once, the shortest.
Some cases are held back from the search and used to choose among what it found; having helped to choose, they are no
evidence afterwards. When there are enough, others are set aside until the choice is made and looked at once: only those
are evidence. If the choice fails there, they join the search and nothing is left that could confirm the next one, which
is said. When two that fit everything disagree elsewhere, the input on which they disagree is the next thing to ask about.
"""
from dataclasses import dataclass, field
from itertools import permutations, product
import random
import re

BIG = 10 ** 9
KEPT = 4                                         # what one pass over a list counts for at most when it is built upon
INT, YES, ROW = "number", "yes or no", "list"
OPS = {                                          # name -> (types in, type out, text)
    "+": ((INT, INT), INT, "({} + {})"), "-": ((INT, INT), INT, "({} - {})"), "*": ((INT, INT), INT, "({} * {})"),
    "min": ((INT, INT), INT, "min({}, {})"), "max": ((INT, INT), INT, "max({}, {})"),
    "<": ((INT, INT), YES, "({} < {})"), "==": ((INT, INT), YES, "({} == {})"),
    "and": ((YES, YES), YES, "({} and {})"), "not": ((YES,), YES, "(not {})"),
}
LONGEST = 400                                    # steps something may go on for
FRESH_FROM = 12                                  # with fewer cases than this all are needed to find it, and none is set aside
EITHER_WAY = {"+", "*", "min", "max", "==", "and"}


class Unclear(ValueError):
    """The cases contradict each other or are not of a kind that can be worked with."""


@dataclass(frozen=True)
class Piece:
    text: str                                    # built here from the operations above and nothing else
    sort: str
    cost: int
    uses: frozenset = frozenset()


@dataclass
class Made:
    text: str = None
    why: str = ""
    tried: int = 0
    held_back: int = 0                           # cases that helped to choose it, though the search never saw them
    fresh: int = 0                               # cases it was right on that had no part in finding or choosing it
    ask: object = None                           # an input on which two fitting procedures disagree
    rival: str = None
    fits: list = field(default_factory=list)     # every procedure of about the same size that gives all the results
    uses: list = field(default_factory=list)     # kept procedures it was built from


def sort_of(v):
    if type(v) is bool:
        return YES
    if type(v) is int:
        return INT
    if isinstance(v, (list, tuple)) and all(type(x) is int or isinstance(x, (list, tuple)) and all(type(y) is int for y in x) for x in v):
        return ROW
    raise Unclear("only whole numbers, yes or no, and lists of whole numbers or of rows of them")


def fold(body, start, items):
    """Go through a list once, keeping one thing in mind. `x` is the item, `p` the one before it, `s` what is kept."""
    s, p = start, None                           # the first item has none before it, so it is compared with itself
    for x in items:
        x = x if isinstance(x, (list, tuple)) else (x,)
        s = body(s, x, p or x)
        if type(s) is int and abs(s) > BIG:
            raise OverflowError
        p = x
    return s


def repeat(step, start, times):
    """Do it that many times. `k` counts from 0."""
    if times > LONGEST:
        raise OverflowError
    s = start
    for k in range(times):
        s = step(s, k)
        if abs(s) > BIG:
            raise OverflowError
    return s


def _going(step, start, test):
    s, n = start, 0
    while test(s):
        s, n = step(s), n + 1
        if n > LONGEST or abs(s) > BIG:
            raise OverflowError
    return s, n


def settle(step, start, test):
    """Go on for as long as the test holds: where it ends."""
    return _going(step, start, test)[0]


def count(step, start, test):
    """The same: how many steps it took."""
    return _going(step, start, test)[1]


GOING = dict(repeat=repeat, settle=settle, count=count)


def operations(skills):
    """What EIC made that can be used on any two things of its sorts, in the form of OPS."""
    return {n: (tuple(k["sorts"]), k["gives"], n + "({}, {})") for n, k in (skills or {}).items() if k.get("operation")}


def running(body, start, lists):
    """`fold` over each list. Lists that are beginnings of one another are gone through together."""
    whole = max(lists, key=len, default=[])
    if len(lists) < 2 or any(x != whole[:len(x)] for x in lists):
        return [fold(body, start, x) for x in lists]
    s, p, at = start, None, [start]
    for x in whole:
        x = x if isinstance(x, (list, tuple)) else (x,)
        s = body(s, x, p or x)
        if type(s) is int and abs(s) > BIG:
            raise OverflowError
        at.append(s)
        p = x
    return [at[len(x)] for x in lists]


def runner(text, names, skills=None):
    return eval(f"lambda {', '.join(names)}: {text}", _space() | (skills or {}))


def _space():
    return {"__builtins__": {}, "min": min, "max": max, "fold": fold, **GOING}


def compiled(skills):
    """Kept procedures as functions; each may use others, in whatever order they are given."""
    space = _space()
    for name, k in (skills or {}).items():
        space[name] = eval(f"lambda {', '.join(k['names'])}: {k['text']}", space)
    return {name: space[name] for name in skills or {}}


def grown(leaves, points, control, most, ops=OPS):
    """Every distinct piece up to `most` in cost: distinct on the points it is looked at with."""
    seen, by = set(), {}

    def add(piece):
        try:
            f = runner(piece.text, list(points[0]))
            key = piece.sort, tuple(f(**p) for p in points)
        except (OverflowError, TypeError, IndexError):
            return False
        if key in seen or piece.sort == INT and any(abs(v) > BIG for v in key[1]):
            return False
        seen.add(key)
        by.setdefault((piece.sort, piece.cost), []).append(piece)
        return True
    for p in leaves:
        add(p)
    for cost in range(2, most + 1):
        for name, (ins, out, form) in ops.items():
            for split in ([(cost - 1,)] if len(ins) == 1 else [(i, cost - 1 - i) for i in range(1, cost - 1)]):
                if name in EITHER_WAY and len(split) == 2 and split[0] > split[1]:
                    continue
                for parts in product(*(by.get((t, c), ()) for t, c in zip(ins, split))):
                    if control.refuses():
                        return [p for v in by.values() for p in v]
                    control.spend()
                    add(Piece(form.format(*(p.text for p in parts)), out, cost))
    return sorted((p for v in by.values() for p in v), key=lambda p: p.cost)


def make(cases, control, skills=None, deepest=5, seed=0, known=(), confirm=False):
    """cases: ({name: value}, result) pairs. Returns a `Made`; `text` is None when nothing was found, and `why` says so.

    known: (body, start) pairs, ways of going through a list that were part of a good procedure before.
    confirm: set some cases aside until the choice is made, for one that is not going to be tried on later results.
    """
    cases = list(cases)
    if len(cases) < 6:
        return Made(why="at least six cases are needed, so that some can be held back")
    names = sorted(cases[0][0])
    try:
        sorts = {n: sort_of(cases[0][0][n]) for n in names}
        goal_sort = sort_of(cases[0][1])
        if any(sorted(i) != names or {n: sort_of(i[n]) for n in names} != sorts or sort_of(o) != goal_sort for i, o in cases):
            raise Unclear("the cases are not all of one form")
        told = {}
        for i, o in cases:
            if told.setdefault(repr(sorted(i.items())), o) != o:
                raise Unclear("the same input is said to give two different results")
        if goal_sort == ROW:
            raise Unclear("a list as the result is not supported yet")
    except Unclear as e:
        return Made(why=str(e))
    rng = random.Random(seed)
    rng.shuffle(cases)
    aside = cases[: len(cases) // 4] if confirm and len(cases) >= FRESH_FROM else []
    cases = cases[len(aside):]
    held = cases[: max(2, len(cases) // 3)]
    work = cases[len(held):]
    tools = compiled(skills)
    judge = lambda text, some: _right(text, names, tools, some)
    found, tried, before = [], 0, control.spent
    for size in range(3, deepest + 1):
        pieces = _pieces(names, sorts, work, skills or {}, tools, control, size, known)
        found = _joined(pieces, [o for _, o in work], goal_sort)
        good = [p for p in found if judge(p.text, held)]
        tried = control.spent - before
        if good:
            best = good[0]
            if aside and not judge(best.text, aside):        # seen once and wrong: they are ordinary cases from now on
                part = control.part(1.0)
                again = make(cases + aside, part, skills, deepest, seed + 1, known)
                control.spend(part.spent)
                again.tried += tried
                return again
            ask, rival = _apart(best, good[1:], names, tools, cases + aside, rng)
            near = [p.text for p in good if p.cost <= best.cost + 2][:6]
            return Made(best.text, "it gives every result asked for, the ones held back included", tried, len(held), len(aside), ask, rival, near,
                        sorted(best.uses))
        if control.refuses():
            break
    why = "every procedure that fitted the cases shown failed on the ones held back" if found else \
        control.refuses() or "nothing of this size, from these operations, gives the results asked for"
    return Made(why=why, tried=tried, held_back=len(held))


def _right(text, names, tools, cases):
    try:
        f = runner(text, names, tools)
        return all(f(**i) == o and type(f(**i)) is type(o) for i, o in cases)
    except (OverflowError, TypeError, IndexError):
        return False


def _pieces(names, sorts, work, skills, tools, control, size, known=()):
    """(piece, what it gives on every case) for all distinct pieces, shortest first."""
    out, seen, ops = [], set(), {**OPS, **operations(skills)}

    def add(piece, body=None, start=None, n=None):
        try:
            if body:
                gives = tuple(running(runner(body, ["s", "x", "p"]), start == "True" if start in ("True", "False") else int(start),
                                      [i[n] for i, _ in work]))
            else:
                f = runner(piece.text, names, tools)
                gives = tuple(f(**i) for i, _ in work)
        except (OverflowError, TypeError, IndexError):
            return
        if (piece.sort, gives) in seen or piece.sort == INT and any(abs(v) > BIG for v in gives):
            return
        seen.add((piece.sort, gives))
        out.append((piece, gives))
    for n in names:
        if sorts[n] != ROW:
            add(Piece(n, sorts[n], 1))
    for v in ("True", "False"):
        add(Piece(v, YES, 1))
    for n in range(4):
        add(Piece(str(n), INT, 1 + (n > 1)))
    for skill, k in skills.items():                          # what was made before is one more thing to build with
        fits = [[n for n in names if sorts[n] == s] for s in k["sorts"]]
        for chosen in product(*fits):
            add(Piece(f"{skill}({', '.join(chosen)})", k["gives"], 1, frozenset([skill])))
    for n in names:
        if sorts[n] == ROW:
            for body, start in known:                        # what served before, with its places taken by other items
                for text in _placed(body, n, work):
                    add(Piece(f"fold(lambda s, x, p: {text}, {start}, {n})", YES if start in ("True", "False") else INT, 3), text, start, n)
            for body, start, sort in _bodies(n, names, sorts, work, control, size):
                add(Piece(f"fold(lambda s, x, p: {body.text}, {start}, {n})", sort, min(body.cost + 1, KEPT)), body.text, start, n)
    at = {}
    for piece, _ in out:
        at.setdefault((piece.sort, piece.cost), []).append(piece)
    for cost in range(2, size + 3):
        for name, (ins, sort, form) in ops.items():
            for split in ([(cost - 1,)] if len(ins) == 1 else [(i, cost - 1 - i) for i in range(1, cost - 1)]):
                if name in EITHER_WAY and len(split) == 2 and split[0] > split[1]:
                    continue
                for parts in product(*(at.get((t, c), ()) for t, c in zip(ins, split))):
                    if len(out) > 6000 or control.refuses():
                        return sorted(out, key=lambda x: x[0].cost)
                    control.spend()
                    old = len(out)
                    add(Piece(form.format(*(p.text for p in parts)), sort, cost, frozenset({name} - OPS.keys()).union(*(p.uses for p in parts))))
                    if len(out) > old:
                        at.setdefault((sort, cost), []).append(out[-1][0])
    return sorted(out, key=lambda x: x[0].cost)


def _placed(body, n, work):
    """A kept way of going through a list, for every choice of which parts of an item play its roles."""
    width = min((len(x) if isinstance(x, (list, tuple)) else 1 for i, _ in work for x in i[n]), default=0)
    roles = sorted(set(re.findall(r"@\d+", body)))
    for chosen in permutations(range(width), len(roles)):
        yield re.sub(r"@\d+", lambda m: str(chosen[roles.index(m[0])]), body)


def _bodies(n, names, sorts, work, control, size):
    """What can be done at each item of a list, given what is kept in mind so far."""
    items = [x if isinstance(x, (list, tuple)) else (x,) for i, _ in work for x in i[n]]
    if not items:
        return
    width = min(map(len, items))
    rng = random.Random(1)
    for sort, starts in ((INT, ("0", "1")), (YES, ("False", "True"))):
        points = []
        for _ in range(24):
            s = rng.randint(-6, 6) if sort == INT else rng.random() < 0.5
            points.append(dict(s=s, x=rng.choice(items), p=rng.choice(items)))
        leaves = [Piece("s", sort, 1), *(Piece(f"x[{i}]", INT, 1) for i in range(width)), Piece("0", INT, 1), Piece("1", INT, 1),
                  *(Piece(f"p[{i}]", INT, 1) for i in range(width))]
        for body in grown(leaves, points, control.part(0.3), size):
            control.spend()
            if body.sort != sort:
                continue
            for start in starts:
                yield body, start, sort
        amounts = sorted({v for x in items for v in x})
        steps = [Piece(str(v), INT, 1) for v in amounts[:: max(1, len(amounts) // 12)] if v not in (0, 1)]
        changes = [p for p in grown(leaves, points, control.part(0.3), 3) if p.sort == sort and p.text != "s"]
        if size > 4:                                                          # one thing at some items, another at the rest
            often = [p for p in changes if "s" in p.text]
            for i, rare in product(range(width), [p for p in changes if p.cost == 1]):
                for other in often:
                    if control.refuses():
                        break
                    for start in starts:
                        control.spend()
                        yield Piece(f"({rare.text} if 0 < x[{i}] else {other.text})", sort, other.cost + 5), start, sort
        for test in grown(leaves + steps, points, control.part(0.3), 3):              # carry on as before unless something is so
            if test.sort == YES:
                for change in changes:
                    if control.refuses() or test.cost + change.cost > size + 1:
                        break
                    for start in starts:
                        control.spend()
                        yield Piece(f"({change.text} if {test.text} else s)", sort, test.cost + change.cost + 1), start, sort


def _joined(pieces, goal, sort):
    """Pieces that give the goal, alone or joined: worked out backward from the goal."""
    goal, found = tuple(goal), []
    by = {}
    for p, gives in pieces:
        by.setdefault((p.sort, gives), p)
        if p.sort == sort and gives == goal:
            found.append(p)
    if sort == INT:
        for p, gives in pieces:
            if p.sort != INT:
                continue
            for need, form in ((tuple(g - v for g, v in zip(goal, gives)), "({0} + {1})"),
                               (tuple(v - g for g, v in zip(goal, gives)), "({0} - {1})")):
                other = by.get((INT, need))
                if other:
                    found.append(Piece(form.format(p.text, other.text), INT, p.cost + other.cost + 1, p.uses | other.uses))
    full = (1 << len(goal)) - 1
    mask = lambda bits: sum(1 << i for i, b in enumerate(bits) if b)
    part, tests = {}, {}
    for p, gives in pieces:
        if p.sort == sort:
            part.setdefault(mask(v == g for v, g in zip(gives, goal)), p)
        if p.sort == YES:
            tests.setdefault(mask(gives), p)
    parts = sorted(((m, p) for m, p in part.items() if m), key=lambda x: x[1].cost)
    best = None
    for where, test in tests.items():                       # a decision: one piece where the test holds, another where not
        if where in (0, full):
            continue
        yes = next((p for m, p in parts if where & ~m == 0), None)
        no = next((p for m, p in parts if full & ~where & ~m == 0), None) if yes else None
        if no:
            joined = Piece(f"({yes.text} if {test.text} else {no.text})", sort, yes.cost + no.cost + test.cost + 1, yes.uses | no.uses | test.uses)
            best = joined if best is None or joined.cost < best.cost else best
            found.append(joined)
    return sorted(dict.fromkeys(found), key=lambda p: (p.cost, len(p.text)))[:40]


def _apart(best, others, names, tools, cases, rng):
    """An input of the same form on which the best procedure and another that fits everything disagree."""
    f = runner(best.text, names, tools)
    for other in others:
        if other.cost > best.cost + 2:
            break                                # far more roundabout: not a serious rival
        g = runner(other.text, names, tools)
        for _ in range(300):
            i = {n: _shaken(rng.choice(cases)[0][n], rng) for n in names}
            try:
                if f(**i) != g(**i):
                    return i, other.text
            except (OverflowError, TypeError, IndexError):
                continue
    return None, None


def _shaken(v, rng):
    if type(v) is bool:
        return rng.random() < 0.5
    if type(v) is int:
        return v + rng.randint(-3, 3)
    v = [_shaken(x, rng) if isinstance(x, (list, tuple)) else x + rng.randint(-2, 2) for x in v]
    return v[: rng.randint(0, len(v))] if rng.random() < 0.5 else v
