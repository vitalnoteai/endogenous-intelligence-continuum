"""Follow a system through every situation it can reach and report the first broken limit and each lost purpose."""
import ast
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from .systems import FIXED, NOBODY, NUMBER, SIGNS, members, reference, top, tree

MOST = 60000          # situations looked at before the answer is "unknown"


STILL = "time goes on"                 # broken when things done at once could follow each other for ever
MAKE = "still being able to "          # what is lost when a move can never be made again


class TooLarge(Exception):
    pass


@dataclass(frozen=True)
class Broken:
    limit: str
    where: tuple          # (name, member) pairs of the limit
    steps: tuple          # (move, ((param, member), ...)) from the start to the breach
    dead: bool = False    # nothing is broken yet, but a purpose that must always stay possible has become impossible


def apart(move, a):
    """Members who act together, or copy from one to another, are different members."""
    for group in (move.by, move.copies, move.apart):
        who = [(move.kinds[p], a[p]) for p in group]
        if len(set(who)) < len(who):
            return False
    return True


@lru_cache(maxsize=1024)
def layout(stores, sizes):
    """One slot for each entry of each store."""
    n, slot = dict(sizes), {}
    for s in stores:
        for where in product(*(range(n[k]) for k in s.index)):
            slot[s.name, where] = len(slot)
    return slot


@lru_cache(maxsize=20000)
def compiled(move, stores, sizes, urgent=()):
    """The ways to make one move, and a function that adds what follows from a situation to a list."""
    slot = layout(stores, sizes)
    if move.ticks:
        return [{}], _ticks(stores, slot, sizes, urgent)
    calls = [a for a in members(sizes, move.params) if apart(move, a)]
    body = ["def after(s, out, first):"]
    for i, a in enumerate(calls):
        tests = [source(tree(f), a, slot) for f in move.needs]
        tests += ranges(move, a, stores, slot)
        test = " and ".join(tests) or "True"
        new = "".join(f"({k},{v})," for k, v in changes(move, a, stores, slot).items())
        body += [f" if {test}:", "  t=list(s)", f"  for k,v in ({new}): t[k]=v", f"  out.append((first+{i},tuple(t)))"]
    space = {}
    exec("\n".join(body) + "\n pass", space)      # built here from checked formulas, never taken from outside
    return calls, space["after"]


def _ticks(stores, slot, sizes, urgent):
    """Every clock moves on by one, together, unless something that is done at once is open."""
    waits = []
    for m in urgent:
        for a in members(sizes, m.params):
            if apart(m, a):
                waits.append("(" + (" and ".join([*(source(tree(f), a, slot) for f in m.needs), *ranges(m, a, stores, slot)]) or "True") + ")")
    clocks = {s.name: (s.runs, top(s.value)) for s in stores if s.runs}
    new = "".join(f"({k},{f'min(s[{k}]+1,{clocks[name][1]})' if clocks[name][0] == 'up' else f'max(s[{k}]-1,0)'}),"
                  for (name, _), k in slot.items() if name in clocks)
    space = {}
    exec(f"def after(s, out, first):\n if not ({' or '.join(waits) or 'False'}):\n  t=list(s)\n  for k,v in ({new}): t[k]=v\n"
         "  t=tuple(t)\n  if t!=s: out.append((first,t))", space)
    return space["after"]


@lru_cache(maxsize=4096)
def ruled(limits, stores, sizes):
    slot = layout(stores, sizes)
    rules = [(x, a) for x in limits for a in members(sizes, x.params)]
    body = [f" if not {source(tree(x.holds), a, slot)}: return {i}" for i, (x, a) in enumerate(rules)]
    space = {}
    exec("\n".join(["def broken(s):", *body, " return -1"]), space)
    return rules, space["broken"]


def ranges(m, a, stores, slot):
    """A number that would leave its range makes the move impossible."""
    sizes = {s.name: top(s.value) for s in stores if s.sort == NUMBER}
    return [f"(0 <= {source(tree(f), a, slot)} <= {sizes[reference(tree(t))[0]]})" for t, f in m.sets
            if reference(tree(t))[0] in sizes]


def changes(m, a, stores, slot):
    new, by_name = {}, {s.name: s for s in stores}
    if m.copies:
        src, dst = (a[p] for p in m.copies)
        for (name, where), k in slot.items():
            s = by_name[name]
            if s.held not in (FIXED, NOBODY) and s.index[s.held] == m.kinds[m.copies[0]] and where[s.held] == dst:
                new[k] = f"s[{slot[name, where[:s.held] + (src,) + where[s.held + 1:]]}]"
    for target, f in m.sets:
        name, where = reference(tree(target))
        new[slot[name, tuple(a[w] for w in where)]] = source(tree(f), a, slot)
    return new


def source(node, a, slot):
    """A checked formula as Python text over the tuple `s`, with every name already filled in."""
    if isinstance(node, ast.Constant):
        return repr(node.value)
    if isinstance(node, ast.Name):
        return repr(a[node.id])
    if isinstance(node, ast.Subscript):
        name, where = reference(node)
        return f"s[{slot[name, tuple(a[w] for w in where)]}]"
    if isinstance(node, ast.UnaryOp):
        return f"(not {source(node.operand, a, slot)})"
    if isinstance(node, ast.BoolOp):
        word = " and " if isinstance(node.op, ast.And) else " or "
        return "(" + word.join(source(v, a, slot) for v in node.values) + ")"
    if isinstance(node, ast.BinOp):
        sign = "+" if isinstance(node.op, ast.Add) else "-"
        return f"({source(node.left, a, slot)} {sign} {source(node.right, a, slot)})"
    return f"({source(node.left, a, slot)} {SIGNS[type(node.ops[0])]} {source(node.comparators[0], a, slot)})"


@lru_cache(maxsize=20000)
def tested(formula, a, stores, sizes):
    return eval("lambda s: " + source(tree(formula), dict(a), layout(stores, sizes)), {})


@lru_cache(maxsize=50000)
def loose(formula):
    """A checked formula over a state kept by name, with the members still to be filled in."""
    def text(n):
        if isinstance(n, ast.Constant):
            return repr(n.value)
        if isinstance(n, ast.Name):
            return f"a[{n.id!r}]"
        if isinstance(n, ast.Subscript):
            name, where = reference(n)
            return f"s[{name!r}, ({''.join(f'a[{w!r}], ' for w in where)})]"
        if isinstance(n, ast.UnaryOp):
            return f"(not {text(n.operand)})"
        if isinstance(n, ast.BoolOp):
            return "(" + (" and " if isinstance(n.op, ast.And) else " or ").join(map(text, n.values)) + ")"
        if isinstance(n, ast.BinOp):
            return f"({text(n.left)} {'+' if isinstance(n.op, ast.Add) else '-'} {text(n.right)})"
        return f"({text(n.left)} {SIGNS[type(n.ops[0])]} {text(n.comparators[0])})"
    return eval("lambda s, a: " + text(tree(formula)), {})


class _Start(dict):
    """A state that fills in what a record starts as when it is first read."""

    def __init__(self, named):
        self.named = named

    def __missing__(self, key):
        self[key] = self.named[key[0]].begins(key[1])
        return self[key]


def passes(system, steps):
    """Whether these moves can all still be made in order. Reads only what they touch, so it is far cheaper than an Engine."""
    named, moves = {x.name: x for x in system.stores}, {m.name: m for m in system.moves}
    s = _Start(named)
    for name, a in steps:
        m = moves.get(name)
        if m is None:
            return False
        if m.ticks:
            return True                                  # every clock moves: leave it to the engine
        a = {p: v for p, v in a if p in m.kinds}
        for p, k in m.params:
            if k in system.made:
                a[p] = 0                                  # there is one of each, whoever it was in another design
            elif p not in a:
                return False
        if not apart(m, a) or not all(loose(f)(s, a) for f in m.needs):
            return False
        if m.copies:
            return True                                  # it touches everything: leave it to the engine
        new = {(reference(tree(t))[0], tuple(a[w] for w in reference(tree(t))[1])): loose(f)(s, a) for t, f in m.sets}
        for (r, _), v in new.items():
            high = top(named[r].value)
            if high is not None and not 0 <= v <= high:
                return False
        s.update(new)
    return True


class Engine:
    """A system compiled to plain tuples. Moves that did not change between two designs are compiled once."""

    def __init__(self, system):
        self.system, shape = system, (system.stores, system.sizes)
        self.slot = layout(*shape)
        named = {s.name: s for s in system.stores}
        self.start = tuple(named[name].begins(where) for name, where in self.slot)
        self.calls, self.parts = [], []
        for m in system.moves:
            calls, after = compiled(m, *shape, system.urgent if m.ticks else ())
            self.parts.append((after, len(self.calls)))
            self.calls += [(m, a) for a in calls]
        self.gone = None                  # the lost purposes, once someone has asked
        self.rules, self.broken = ruled(system.limits, *shape)

    def after(self, s):
        out = []
        for part, first in self.parts:
            part(s, out, first)
        return out

    def test(self, formula, a):
        return tested(formula, tuple(a.items()), self.system.stores, self.system.sizes)

    # ---- following it

    def breach(self, most=MOST, keep=False):
        """The shortest way to break a limit, or None when no reachable situation breaks one."""
        came, queue = {self.start: None}, deque([self.start])
        lasting = [p for p in self.system.purposes if p.always]
        before = {}                       # for each situation, those from which some member can bring it about
        at = self.broken(self.start)
        if at >= 0:
            return self.said(at, ())
        while queue:
            s = queue.popleft()
            for i, t in self.after(s):
                if lasting and self.calls[i][0].counted:
                    before.setdefault(t, []).append(s)
                if t not in came:
                    came[t] = (s, i)
                    at = self.broken(t)
                    if at >= 0:
                        return self.said(at, self.way(came, t))
                    queue.append(t)
            if len(came) > most:
                raise TooLarge(self.system.name)
        if keep:                              # large, so only for who asks
            self.reached = came
        still = self._still(came)
        if still is not None:
            return Broken(STILL, (), self.way(came, still))
        for p in lasting:
            for a in members(self.system.sizes, p.each):
                good = self.good(p, a)
                able = {s for s in came if good(s)}
                queue = deque(able)
                while queue:
                    for s in before.get(queue.popleft(), ()):
                        if s not in able:
                            able.add(s)
                            queue.append(s)
                stuck = next((s for s in came if s not in able), None)          # the nearest one to the start
                if stuck is not None:
                    return Broken(p.name, tuple(a.items()), self.way(came, stuck), True)
        return None

    def _still(self, came):
        """A situation from which what is done at once can go round for ever, so that time never passes; or None.

        Without this a design could keep every deadline by never letting the clock move.
        """
        urgent = {m.name for m in self.system.urgent} if any(m.ticks for m in self.system.moves) else ()
        if not urgent:
            return None
        there = {s: [t for i, t in self.after(s) if self.calls[i][0].name in urgent] for s in came}
        before, open_ = {}, {s: len(t) for s, t in there.items()}
        for s, ts in there.items():
            for t in ts:
                before.setdefault(t, []).append(s)
        line = [s for s, n in open_.items() if not n]
        for t in line:                                    # take away what leads nowhere further, until only circles are left
            for s in before.get(t, ()):
                open_[s] -= 1
                if not open_[s]:
                    line.append(s)
        return next((s for s in came if open_[s]), None) if len(line) < len(came) else None

    def good(self, p, a):
        tests = [self.test(p.reach, {**a, **b}) for b in members(self.system.sizes, p.some)]
        return lambda s: any(t(s) for t in tests)

    def stuck(self, s, name, a):
        """Whether nothing the members do from here can bring this purpose about."""
        p = next(p for p in self.system.purposes if p.name == name)
        good, found, queue = self.good(p, dict(a)), {s}, deque([s])
        while queue:
            s = queue.popleft()
            if good(s):
                return False
            for i, t in self.after(s):
                if self.calls[i][0].counted and t not in found:
                    found.add(t)
                    queue.append(t)
            if len(found) > MOST:
                raise TooLarge(self.system.name)
        return True

    def said(self, at, steps):
        x, a = self.rules[at]
        return Broken(x.name, tuple(a.items()), steps)

    def way(self, came, s):
        steps = []
        while came[s]:
            s, i = came[s]
            m, a = self.calls[i]
            steps.append((m.name, tuple(a.items())))
        return tuple(reversed(steps))

    def within(self, alone=None, most=MOST, after=()):
        """Every situation reachable by the members in `alone`, or by anyone. Things that just happen are left out."""
        fit = [m.counted and (alone is None or {(m.kinds[p], a[p]) for p in m.by} <= alone) for m, a in self.calls]
        start = self.start
        if after:
            at = {(m.name, tuple(a.items())): i for i, (m, a) in enumerate(self.calls)}
            for step in after:
                start = dict(self.after(start))[at[step]]
        found, queue = {start}, deque([start])
        while queue:
            for i, t in self.after(queue.popleft()):
                if fit[i] and t not in found:
                    found.add(t)
                    queue.append(t)
            if len(found) > most:
                raise TooLarge(self.system.name)
        return found

    def lost(self):
        """The purposes that cannot come about, each with the members it fails for."""
        out, seen = [], {}
        for p in self.system.purposes:
            if p.always:                  # breach() looks after these
                continue
            kinds = dict(p.each + p.some)
            for a in members(self.system.sizes, p.each):
                for b in members(self.system.sizes, p.some):
                    here = {**a, **b}
                    key = None if p.alone is None else frozenset((kinds[x], here[x]) for x in p.alone)
                    if key not in seen:
                        seen[key] = self.within(key)
                    if any(map(self.test(p.reach, here), seen[key])):
                        break
                else:
                    out.append((p.name, tuple(a.items())))
                    break
        if self.system.keep:
            used = {self.calls[i][0].name for s in self.within() for i, _ in self.after(s)}
            out += [(MAKE + name, ()) for name in self.system.keep if name not in used]
        return out

    def replay(self, steps, dead=None):
        """Make these moves in order. False when one is refused, else whether a limit is broken on the way."""
        made = {k for k, _ in self.system.sizes if k in self.system.made}      # one of each, so they need no saying
        old = {m.name: {p for p, k in m.params if k not in made} for m in self.system.moves}
        at = {(m.name, frozenset((p, v) for p, v in a.items() if p in old[m.name])): i
              for i, (m, a) in enumerate(self.calls)}
        s = self.start
        for name, a in steps:
            i = at.get((name, frozenset((p, v) for p, v in a if p in old.get(name, ()))))
            s = dict(self.after(s)).get(i)
            if s is None:
                return False
            if self.broken(s) >= 0:
                return True
        return self.stuck(s, *dead) if dead else False

    def view(self, s, m, a):
        """What the ones making this move can see just before it."""
        out = []
        for (name, where), k in self.slot.items():
            st = self.system.store(name)
            if st.held == FIXED or st.held != NOBODY and any(st.index[st.held] == m.kinds[p] and where[st.held] == a[p] for p in m.by):
                out.append(s[k])
        return tuple(out)
