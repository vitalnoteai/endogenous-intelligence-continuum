"""Learning what each kind of step does, then carrying out new sequences of steps.

A request may hold a starting state and a list of instructions of varying length. No single rule maps
one to the other, because the instructions are the rule. This mechanism works out the meaning of each
instruction from before and after: first from cases where only one instruction is unknown and the rest
are understood, then from the cases those make readable, and so on.
"""
from collections import Counter
from time import monotonic

from . import search          # as a module: the language loads this file while search is still loading
from .language import SPECIAL, Lacking, Undefined, _figures, _wording, attempt, bits, describe

BREAKS = ("\n", "; ", ", ", ". ", " then ")


def parse(item):
    """A step's identity, and the values it carries."""
    if isinstance(item, str):
        return _wording(item).strip(), _figures(item)
    if isinstance(item, tuple):
        return " ".join(str(v) for v in item if isinstance(v, (str, bool))) or str(len(item)), tuple(v for v in item if type(v) is int)
    return "step", (item,)


def exact(item):
    """A step whose number is part of its name, such as "rotate 90 degrees" among a few fixed turns."""
    return " ".join(item.split()) if isinstance(item, str) else ""


def setting(state, values):
    return {"s": state, **{f"k{i}": v for i, v in enumerate(values)}}


def carry_out(payload, args, library):
    """Apply a list of steps to a starting state, using what has been learned about each kind of step."""
    known, (state, items) = dict(payload), args
    for item in items:
        key, values = parse(item)
        if not key and not values:
            continue
        if exact(item) in known:
            key, values = exact(item), ()
        if key not in known:
            raise Lacking(f"no rule yet for the step {str(item).strip()!r}", str(item).strip())
        ok, state = attempt(known[key], setting(state, values), library, 200000)
        if not ok:
            raise Undefined(f"the step {str(item).strip()!r} failed: {state}")
    return state


def second(payload, args, library=None):
    from .second import Fault, run
    state, items = args
    for item in items:
        key, values = parse(item)
        if key or values:
            named = " ".join(str(item).split())
            whole = [e for k, e in payload if k == named and isinstance(item, str)]
            found, values = (whole, ()) if whole else ([e for k, e in payload if k == key], values)
            if len(found) != 1:
                raise Fault("unknown step")
            state = run(found[0], setting(state, values), library)
    return state


carry_out.bits = lambda payload: 10 + sum(6 + bits(e) for _, e in payload)
carry_out.describe = lambda payload, parts: f"starting from {parts[0]}, carry out each step of {parts[1]} in order, where " + "; ".join(
    f"“{key.lstrip('-* ')}” means {describe(e, {'s': 'the state so far', 'k0': 'its number', 'k1': 'its second number'})}" for key, e in payload)
SPECIAL["carry_out"] = carry_out


def sources(goal, solver):
    """Quantities that could be read as a list of steps, with the starting states they could act on."""
    for name in goal.names:
        kind, column = goal.kinds[name], goal.columns[name][:goal.known]
        if kind == ("list", "str") or isinstance(kind, tuple) and kind[0] == "list" and isinstance(kind[1], tuple) and kind[1][0] == "tup":
            yield ("var", name), column
        elif kind == "str":
            for mark in BREAKS:
                if sum(v.count(mark) for v in column) >= 0.7 * len(column):
                    yield ("cut", ("var", name), ("const", mark)), [tuple(v.split(mark)) for v in column]


def plans(goal, solver):
    for steps, column in sources(goal, solver):
        read = [[parse(x) for x in items] for items in column]
        settings = {}
        for items in read:
            for k, v in items:
                settings.setdefault(k, Counter())[v] += 1
        few = {k for k, c in settings.items() if () not in c and len(c) <= 6 and min(c.values()) > 1 and sum(c.values()) >= 3 * len(c)}
        read = [[(exact(x), ()) if k in few and isinstance(x, str) else (k, v) for (k, v), x in zip(items, raw) if k or v] for items, raw in zip(read, column)]
        counts = Counter(k for items in read for k, _ in items)
        if not 1 < len(counts) <= 60 or sum(counts.values()) < 1.6 * len(counts) or len({len(i) for i in read}) < 2 and len(read[0]) < 2:
            continue
        for start in goal.names:
            if goal.kinds[start] != goal.kind or ("var", start) in (steps, steps[1]):
                continue
            if all(items or search.agree(goal.columns[start][r], goal.out[r]) for r, items in enumerate(read)):      # no steps must mean no change
                yield steps, start, read


class Study:
    """What is known so far about each kind of step in one goal, and how firmly."""

    def __init__(self, goal, steps, start, read):
        self.goal, self.steps, self.start, self.read = goal, steps, start, read
        self.kinds = {k for items in read for k, _ in items}
        self.known, self.support, self.refused = {}, {}, set()      # known: kind of step -> possible meanings, the present one first
        self.tries, self.doubts = Counter(), Counter()

    def walk(self, state, items, library):
        for key, values in items:
            ok, state = attempt(self.known[key][0], setting(state, values), library, 200000)
            if not ok:
                return False, state
        return True, state

    def survey(self, library):
        """Cases readable but for one step, and complete cases that come out right or wrong."""
        ready, wrong, right = {}, [], []
        for r, items in enumerate(self.read):
            blank = [i for i, (key, _) in enumerate(items) if key not in self.known]
            if len(blank) > 1:
                continue
            j = blank[0] if blank else len(items)
            ok, state = self.walk(self.goal.columns[self.start][r], items[:j], library)
            if blank:
                if ok:
                    ready.setdefault(items[j][0], []).append((r, j, state))
            else:
                (right if ok and search.agree(state, self.goal.out[r]) else wrong).append(r)
            if not ok and blank:
                wrong.append(r)
        return ready, wrong, right

    def soft(self, r, but=None):
        """Steps in a case whose meaning rests on a single observation."""
        return {k for k, _ in self.read[r] if k != but and self.support.get(k, 9) < 2}

    def doubt(self, rows, right=()):
        """Something in these cases is misunderstood. Try another reading of the weakest step, or forget it."""
        proven = Counter(k for r in right for k in {k for k, _ in self.read[r]})
        votes = Counter(k for r in rows for k in {k for k, _ in self.read[r]} if k in self.known)
        if not votes:
            return False
        key = min(votes, key=lambda k: (self.support[k] + 2 * proven[k], self.doubts[k], -votes[k]))
        self.doubts[key] += 1
        options = self.known[key]
        if len(options) > 1 and self.doubts[key] % (len(options) + 1):
            options.append(options.pop(0))
        else:
            self.refused.add((key, options[0]))
            del self.known[key]
        return True

    def learn(self, solver, key, cases, seconds):
        """Look for what a step does. Cases that rest only on firm knowledge count first."""
        clean = [c for c in cases if not self.soft(c[0], key)]
        alike = sorted(self.known, key=lambda k: -len(set(k.split()) & set(key.split())))      # what a similar step means is worth trying first
        found = [e for k in alike for e in self.known[k] if (key, e) not in self.refused and all(self.fits(e, key, c, solver.library) for c in clean or cases)][:3]
        found = found if len(clean or cases) > 1 and found else found + meaning(solver, self, key, clean or cases, seconds)
        if not found:
            return False
        fit = lambda e, some: sum(self.fits(e, key, c, solver.library) for c in some)
        if clean and len(cases) > len(clean):
            found.sort(key=lambda e: -fit(e, cases))
        self.known[key], self.support[key] = found[:5], fit(found[0], clean or cases)
        return True

    def fits(self, expr, key, case, library):
        r, j, state = case
        ok, state = attempt(expr, setting(state, self.read[r][j][1]), library, 200000)
        if ok:
            ok, state = self.walk(state, self.read[r][j + 1:], library)
        return ok and search.agree(state, self.goal.out[r])


def study(solver, node, deadline):
    """Extend what is known about each kind of step for as long as time allows. Yields a method once every step seen is understood."""
    goal, turn = node.goal, node.rounds.get("follow_steps", 0)
    options = node.memory.get("step studies")
    if options is None:
        options = node.memory["step studies"] = [Study(goal, *plan) for plan in list(plans(goal, solver))[:4]]
    if not options or turn > 60 or solver.depth > 2:
        node.closed.add("follow_steps")
        return
    options[:] = [s for s in options if s.known or s.survey(solver.library)[0]]      # a reading that gives no way in is no use
    options.sort(key=lambda s: (-len(s.known) / len(s.kinds), sum(s.tries.values())))
    for s in options[:1 + turn % 2]:
        stuck = 0
        while not search.past(deadline) and stuck < 3:
            ready, wrong, right = s.survey(solver.library)
            node.partial = max(node.partial, len(right) / goal.known)
            if wrong and s.doubt(wrong, right):
                continue
            if not ready or search.past(deadline - 0.01):       # a try without time would count against a step
                break
            key = min(ready, key=lambda k: (s.tries[k], -sum(j == len(s.read[r]) - 1 for r, j, _ in ready[k]), -len(ready[k])))
            if s.learn(solver, key, ready[key], min(deadline - monotonic(), 0.25 * 1.5 ** min(9, s.tries[key]))):
                stuck = 0
                continue
            s.tries[key] += 1
            stuck += 1
            if s.tries[key] % 2 == 0:
                s.doubt([r for r, _, _ in ready[key] if s.soft(r, key)], right)
        if s is options[0]:             # any list can be taken for a list of steps, so nothing is said before one of them has held in several cases
            node.memory["unknown steps"] = sorted(s.kinds - set(s.known)) if any(n > 1 for k, n in s.support.items() if k in s.known) else []
        if s.kinds <= set(s.known) and not s.survey(solver.library)[1]:
            payload = tuple(sorted((k, e[0]) for k, e in s.known.items()))
            yield search.Solution(("carry_out", payload, ("var", s.start), s.steps), carry_out.bits(payload) + 6)


def meaning(solver, study, key, cases, seconds):
    """Meanings that explain every given case, likeliest first."""
    goal, count = study.goal, min(len(study.read[r][j][1]) for r, j, _ in cases)
    names, kinds = ("s", *(f"k{i}" for i in range(count))), (goal.kind, *("int" for _ in range(count)))
    fine = lambda e: (key, e) not in study.refused and all(study.fits(e, key, c, solver.library) for c in cases)
    direct, end = [c for c in cases if c[1] == len(study.read[c[0]]) - 1], monotonic() + seconds
    table = lambda some: {"s": [c[2] for c in some], **{f"k{i}": [study.read[c[0]][c[1]][1][i] for c in some] for i in range(count)}}
    if direct:
        inner = goal.part(table(direct), [goal.out[c[0]] for c in direct], goal.kind, names, kinds)
        want = 1 + len(solver.node(inner).solutions) if len(direct) > 2 else 4
        made = sorted(solver.solve(inner, seconds, want=want), key=lambda s: s.bits) + solver.node(inner).guesses[:12]
        return [e for e in dict.fromkeys(s.expr for s in made) if fine(e)]
    # Only cases where understood steps follow: try meanings one by one and look at where they lead.
    bank = solver.explore(goal.part(table(cases), (), None, names, kinds, (list(range(min(6, len(cases)))), [])), goal, 20000)
    top, seen, found = 4, 0, []
    while not search.past(end) and top < 26 and not bank.full and len(found) < 4:
        top += 2
        bank.grow(end, top)
        entries = bank.entries(goal.kind, None, top)
        for _, _, expr in entries[seen:]:
            if fine(expr):
                found.append(expr)
            if search.past(end) or len(found) > 3:
                break
        seen = len(entries)
    return found
