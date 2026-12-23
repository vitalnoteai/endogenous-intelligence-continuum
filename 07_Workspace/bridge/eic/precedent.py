"""Start from a rule that worked for something related.

Little is invented from nothing. A rule that solved a sister situation, that almost solves this one,
or that was proved on an earlier kind of request is taken as a draft. `adapt` exchanges one part of
it: an amount, a quantity, an operation or a whole piece. `repair` asks which part is to blame, works
out what that part should have been in each failing case, and makes finding what decides it a goal of
its own. A change that gets more cases right becomes the next draft. Every draft must still reproduce
the examples, so a misleading precedent costs time and nothing else.
"""
from collections import Counter
from itertools import count, islice, product
from math import log2
from time import monotonic

from .language import FNS, OPS, SPECIAL, attempt, bits, children, constant_bits, free, substitute, with_children
from .search import Solution, agree, past
from .solve import shares, tactic
from .values import typeof

STEPS = 20000
AMOUNTS = (*range(-1, 37), 50, 60, 90, 100, 180, 360, 1000)


def kind_of(value):
    try:
        return typeof(value)
    except TypeError:                       # items that have no common kind
        return None


def alike():
    """Operations that can stand in for each other because they take and give the same kinds."""
    out = {}
    for name, f in OPS.items():
        out[name] = [m for m, g in OPS.items() if m != name and any(len(a) == len(b) and r == s for a, r in f.forms for b, s in g.forms)]
    for name in FNS:
        out[name] = [m for m in FNS if m != name]
    return out


STANDINS = alike()
SINGLE = [n for n, f in OPS.items() if any(len(a) == 1 for a, _ in f.forms)]


def spots(expr, bound=frozenset(), path=()):
    """Every place in a program, with the names bound there."""
    yield path, expr, bound
    if expr[0] in SPECIAL:
        return
    inner = bound | set(expr[1]) if expr[0] == "fn" else bound
    for i, k in enumerate(children(expr)):
        yield from spots(k, inner, (*path, i))


def put(expr, path, new):
    if not path:
        return new
    kids = list(children(expr))
    kids[path[0]] = put(kids[path[0]], path[1:], new)
    return with_children(expr, kids)


def leaves(goal, kind):
    """Quantities and amounts of one kind, likelier ones first."""
    out = [("var", n) for n in goal.names if goal.kinds[n] == kind]
    stated = [c[1] for c in goal.consts if c[0] == kind]
    if kind == "int":
        stated += [a for a in AMOUNTS if a not in stated]
    elif kind == "bool":
        stated = [True, False]
    return out + [("const", v) for v in stated]


def changes(solver, node, expr):
    """Programs one change away: first amounts and quantities, then operations, then whole pieces."""
    goal, places = node.goal, list(spots(expr))
    kinds = {}
    for path, e, bound in places:
        if e[0] == "const":
            kinds[path] = kind_of(e[1])
        elif e[0] == "var" and e[1] not in bound:
            kinds[path] = goal.kinds.get(e[1])
    for path, e, bound in places:
        for new in leaves(goal, kinds[path]) if kinds.get(path) is not None else ():
            if new != e:
                yield put(expr, path, new)
    for path, e, bound in places:
        if e[0] in STANDINS:
            for name in STANDINS[e[0]]:
                yield put(expr, path, (name, *e[1:]))
            for k in children(e):
                if k[0] != "fn":
                    yield put(expr, path, k)
    whole = [(path, e) for path, e, bound in places if path not in kinds and e[0] != "fn" and not set(free(e)) & bound]
    for path, e in whole:
        ok, value = next((t for t in (attempt(e, goal.env(r), solver.library, STEPS) for r in range(min(4, goal.known))) if t[0]), (False, None))
        if ok:
            kinds[path] = kind_of(value)
    for path, e in whole:
        if kinds.get(path) is not None and path:
            for new in leaves(goal, kinds[path]):
                yield put(expr, path, new)
            for _, _, new in node.bank.entries(kinds[path], 250) if node.bank else ():
                yield put(expr, path, new)
    for path, e, bound in places:
        if e[0] != "fn":
            for name in SINGLE:
                yield put(expr, path, (name, e))
    # Two amounts or quantities at once, for situations that differ in both.
    ends = [p for p in kinds if any(p == q and e[0] in ("var", "const") for q, e, _ in places)]
    for i, p in enumerate(ends):
        for q in ends[i + 1:]:
            for a, b in product(leaves(goal, kinds[p])[:24], leaves(goal, kinds[q])[:24]):
                yield put(put(expr, p, a), q, b)


def renamed(goal, precedent, most=12):
    """A rule from elsewhere with its quantities matched to the ones here, kind by kind."""
    kinds, kind, expr = precedent
    if kind != goal.kind:
        return
    needs = free(expr)
    options = [[n for n in goal.names if goal.kinds[n] == kinds.get(v)] for v in needs]
    if all(options):
        for names in islice(product(*options), most):
            if len(set(names)) == len(names) or len(needs) > len(goal.names):
                yield substitute(expr, {v: ("var", n) for v, n in zip(needs, names)})


class Desk:
    """Drafts waiting to be worked on, and the one being changed now."""

    def __init__(self, goal):
        chosen = list(goal.view[0]) if goal.known > 12 else list(range(goal.known))
        self.rows = [r for r in chosen if r < goal.known][:12]
        self.drafts, self.seen, self.taken, self.read = [], set(), 0, False
        self.open, self.score, self.first = None, 0, 0           # the draft being changed now, kept across time limits
        self.parts, self.fine = [], ()                           # parts of a draft still to be questioned, and the cases it gets right


def marks(goal, expr, rows, library):
    out = []
    for r in rows:
        ok, value = attempt(expr, goal.env(r), library, STEPS)
        out.append(ok and agree(value, goal.out[r]))
    return out


def gather(solver, node, desk):
    """Collect drafts: rules that came close before, near misses on this goal, rules found for sister goals, then methods proved earlier."""
    goal, fresh, names = node.goal, [], set(node.goal.names)
    if not desk.read:
        fresh += [e for kind, e in solver.own if kind == goal.kind and e[0] not in SPECIAL and set(free(e)) <= names]
        if fresh:
            right = [marks(goal, e, range(goal.known), solver.library) for e in fresh[:3]]
            against = [r for r in range(goal.known) if r not in desk.rows and not all(m[r] for m in right)]
            if against:                                         # whatever speaks against them has to be in view
                desk.rows = sorted({*desk.rows[:12 - min(6, len(against))], *against[:6]})
            solver.lead(node, max(map(sum, right)) / goal.known)
    fresh += [e for _, e in node.memory.get("nearly", ())]
    sisters, desk.taken = solver.proved[desk.taken:], len(solver.proved)
    fresh += [e for kind, e in reversed(sisters[-30:]) if kind == goal.kind and set(free(e)) <= names]
    if not desk.read:
        desk.read = True
        for precedent in solver.precedents:
            fresh += renamed(goal, precedent)
    for expr in fresh:
        key = repr(expr)
        if key not in desk.seen and expr[0] not in SPECIAL:
            desk.seen.add(key)
            right = marks(goal, expr, desk.rows, solver.library)
            desk.drafts.append((-sum(right), len(desk.seen), expr, right))
    desk.drafts.sort(key=lambda d: d[:2])
    del desk.drafts[40:]


def closest(solver, goal, most=3):
    """The rules that came nearest without explaining every case, with the share each gets right: (rule, size, how, share).

    An exception costs as many bits as its answer and its place in the list, so a rule does not come
    out ahead by growing special cases.
    """
    node, held, toll = solver.node(goal), {}, goal.evidence() / goal.known + log2(goal.known + 1)
    drafts = [e for _, e in node.memory.get("nearly", ())]
    for name in ("adapting", "repairing"):
        drafts += [d[2] for d in node.memory[name].drafts[:4]] if name in node.memory else []
    for expr in drafts:
        if expr[0] not in SPECIAL and repr(expr) not in held:
            held[repr(expr)] = (expr, bits(expr), ("approximation",), sum(marks(goal, expr, range(goal.known), solver.library)) / goal.known)
    return sorted((h for h in held.values() if h[3] > 0.2), key=lambda h: h[1] + (1 - h[3]) * goal.known * toll)[:most]


def desk_of(node, name):
    if name not in node.memory:
        node.memory[name] = Desk(node.goal)
    return node.memory[name]


@tactic("adapt", lambda g: g.known >= 1, "change one part of a rule that worked for something related")
def adapt(solver, node, deadline):
    goal, desk = node.goal, desk_of(node, "adapting")
    gather(solver, node, desk)
    while not past(deadline):
        if desk.open is None:
            if not desk.drafts:
                return
            score, _, expr, right = desk.drafts.pop(0)
            desk.score = -score
            desk.first = next((i for i, x in enumerate(right) if not x), 0)
            desk.open = changes(solver, node, expr)
            if all(right):
                yield Solution(expr, bits(expr))
        first = desk.rows[desk.first]
        for n in count(1):
            if n % 16 == 0 and past(deadline):          # before the next change is taken up, so none is skipped
                return
            expr = next(desk.open, None)
            if expr is None:
                break
            ok, value = attempt(expr, goal.env(first), solver.library, STEPS)
            if not ok or not agree(value, goal.out[first]):
                continue
            key = repr(expr)
            if key in desk.seen:
                continue
            desk.seen.add(key)
            right = marks(goal, expr, desk.rows, solver.library)
            if all(right):
                yield Solution(expr, bits(expr))
            elif sum(right) > desk.score:
                desk.drafts.append((-sum(right), len(desk.seen), expr, right))
        desk.drafts.sort(key=lambda d: d[:2])
        desk.open = None


# ---------------------------------------------------------------- which part is to blame, and what should it have been

class Unfinished(Exception):
    pass


def held(goal, kind, row):
    """Values of one kind that a part could plausibly have had in one case."""
    if kind == "bool":
        return [True, False]
    out = [goal.columns[n][row] for n in goal.names if goal.kinds[n] == kind]
    out += [c[1] for c in goal.consts if c[0] == kind]
    if kind == "int":
        out += AMOUNTS
        out += [len(goal.columns[n][row]) for n in goal.names if isinstance(goal.columns[n][row], (str, tuple))]
    return list(dict.fromkeys(out))


def blame(solver, goal, expr, right, path, kind, part, deadline):
    """The goal this part should have met: its own value where the rule is right, the value that would have been right elsewhere."""
    wanted, rows = {}, []
    choices = {}
    for r in range(goal.known):
        if past(deadline):
            raise Unfinished
        env = goal.env(r)
        if right[r]:
            ok, value = attempt(part, env, solver.library, STEPS)
            if ok:
                wanted[r] = value
            continue
        fits = []
        for value in held(goal, kind, r):
            ok, got = attempt(put(expr, path, ("const", value)), env, solver.library, STEPS)
            if ok and agree(got, goal.out[r]):
                fits.append(value)
        if fits and len(fits) < 12:
            choices[r] = fits
    if not choices:
        return None
    votes = Counter(v for fits in choices.values() for v in fits)       # one value that explains many failures beats many values
    for r, fits in choices.items():
        wanted[r] = max(fits, key=lambda v: votes[v])
    rows = sorted(wanted) + list(range(goal.known, goal.size))
    sub = goal.part({n: [goal.columns[n][r] for r in rows] for n in goal.names}, [wanted[r] for r in sorted(wanted)], kind)
    # The values worked out are amounts in their own right, ready to be used as they stand.
    worked_out = [v for v, _ in Counter(wanted[r] for r in choices).most_common(6)]
    sub.consts = (*((kind, v, constant_bits(v)) for v in worked_out if (kind, v) not in {c[:2] for c in goal.consts}), *goal.consts)
    return len(choices), sub


@tactic("repair", lambda g: g.known >= 3, "find which part of a nearly right rule is to blame and what it should have been")
def repair(solver, node, deadline):
    goal, desk = node.goal, desk_of(node, "repairing")
    gather(solver, node, desk)
    plans = node.memory.setdefault("repairs", [])
    now = monotonic()
    until = now + 0.4 * (deadline - now) if plans else deadline     # with something to go on, most of the time goes to that
    while (desk.parts or desk.drafts) and len(plans) < 60 and not past(until):
        if not desk.parts:
            score, _, expr, right = desk.drafts.pop(0)
            if -score >= max(1, 0.25 * len(right)):
                desk.fine = marks(goal, expr, range(goal.known), solver.library)
                desk.parts = [(expr, path, e) for path, e, bound in spots(expr) if path and e[0] != "fn" and not set(free(e)) & bound]
            if all(right):
                yield Solution(expr, bits(expr))
            continue
        (expr, path, e), fine = desk.parts[0], desk.fine
        ok, value = next((t for t in (attempt(e, goal.env(r), solver.library, STEPS) for r in range(goal.known) if fine[r]) if t[0]), (False, None))
        kind = kind_of(value) if ok else None
        if kind in ("int", "bool", "str", "dec"):
            try:
                found = blame(solver, goal, expr, fine, path, kind, e, until)
            except Unfinished:                                  # this part is questioned again next time
                break
            if found:
                plans.append((-(sum(fine) + found[0]), bits(expr), expr, path, sum(fine), found[1]))
        desk.parts.pop(0)
    plans.sort(key=lambda p: p[:2])
    for plan, seconds in shares(solver, plans[:8], deadline, 0.06, lambda p: p[-1]):
        _, _, expr, path, before, sub = plan
        # Few cases speak for a rare situation, so several explanations are gathered and the shortest is preferred.
        for s in sorted(solver.solve(sub, seconds, want=3), key=lambda s: s.bits)[:2] if seconds > 0.1 else ():
            made = put(expr, path, s.expr)
            key = repr(made)
            if key in desk.seen:
                continue
            desk.seen.add(key)
            right = marks(goal, made, range(goal.known), solver.library)
            if all(right):
                yield Solution(made, bits(made), s.how)
            elif sum(right) > before:                       # better than it was: worth repairing further
                shown = [right[r] for r in desk.rows]
                desk.drafts.insert(0, (-max(1, sum(shown)), len(desk.seen), made, shown if not all(shown) else [False, *shown[1:]]))
                node.memory["nearly"] = [(sum(right) / goal.known, made), *node.memory.get("nearly", ())][:8]
                solver.lead(node, sum(right) / goal.known)
                plans.remove(plan)
                return
