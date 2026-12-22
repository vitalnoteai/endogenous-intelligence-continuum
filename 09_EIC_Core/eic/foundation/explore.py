"""Follow a system through every situation it can reach and report the first broken limit and each lost purpose."""
import ast
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from .systems import FIXED, members, reference, tree

MOST = 60000          # situations looked at before the answer is "unknown"


class TooLarge(Exception):
    pass


@dataclass(frozen=True)
class Broken:
    limit: str
    where: tuple          # (name, member) pairs of the limit
    steps: tuple          # (move, ((param, member), ...)) from the start to the breach


def apart(move, a):
    """Members who act together, or copy from one to another, are different members."""
    for group in (move.by, move.copies):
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
def compiled(move, stores, sizes):
    """The ways to make one move, and a function that adds what follows from a situation to a list."""
    slot = layout(stores, sizes)
    calls = [a for a in members(sizes, move.params) if apart(move, a)]
    body = ["def after(s, out, first):"]
    for i, a in enumerate(calls):
        test = " and ".join(source(tree(f), a, slot) for f in move.needs) or "True"
        new = ",".join(f"({k},{v})" for k, v in changes(move, a, stores, slot).items())
        body += [f" if {test}:", "  t=list(s)", f"  for k,v in ({new},): t[k]=v", f"  out.append((first+{i},tuple(t)))"]
    space = {}
    exec("\n".join(body) + "\n pass", space)      # built here from checked formulas, never taken from outside
    return calls, space["after"]


@lru_cache(maxsize=4096)
def ruled(limits, stores, sizes):
    slot = layout(stores, sizes)
    rules = [(x, a) for x in limits for a in members(sizes, x.params)]
    body = [f" if not {source(tree(x.holds), a, slot)}: return {i}" for i, (x, a) in enumerate(rules)]
    space = {}
    exec("\n".join(["def broken(s):", *body, " return -1"]), space)
    return rules, space["broken"]


def changes(m, a, stores, slot):
    new, by_name = {}, {s.name: s for s in stores}
    if m.copies:
        src, dst = (a[p] for p in m.copies)
        for (name, where), k in slot.items():
            s = by_name[name]
            if s.held != FIXED and s.index[s.held] == m.kinds[m.copies[0]] and where[s.held] == dst:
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
    word = "==" if isinstance(node.ops[0], ast.Eq) else "!="
    return f"({source(node.left, a, slot)} {word} {source(node.comparators[0], a, slot)})"


@lru_cache(maxsize=20000)
def tested(formula, a, stores, sizes):
    return eval("lambda s: " + source(tree(formula), dict(a), layout(stores, sizes)), {})


class Engine:
    """A system compiled to plain tuples. Moves that did not change between two designs are compiled once."""

    def __init__(self, system):
        self.system, shape = system, (system.stores, system.sizes)
        self.slot = layout(*shape)
        named = {s.name: s for s in system.stores}
        self.start = tuple(named[name].begins(where) for name, where in self.slot)
        self.calls, self.parts = [], []
        for m in system.moves:
            calls, after = compiled(m, *shape)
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

    def breach(self, most=MOST):
        """The shortest way to break a limit, or None when no reachable situation breaks one."""
        came, queue = {self.start: None}, deque([self.start])
        at = self.broken(self.start)
        if at >= 0:
            return self.said(at, ())
        while queue:
            s = queue.popleft()
            for i, t in self.after(s):
                if t not in came:
                    came[t] = (s, i)
                    at = self.broken(t)
                    if at >= 0:
                        return self.said(at, self.way(came, t))
                    queue.append(t)
            if len(came) > most:
                raise TooLarge(self.system.name)
        self.reached = came
        return None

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

    def within(self, alone=None, most=MOST):
        """Every situation reachable by the members in `alone`, or by anyone. Things that just happen are left out."""
        fit = [bool(m.by) and (alone is None or {(m.kinds[p], a[p]) for p in m.by} <= alone) for m, a in self.calls]
        found, queue = {self.start}, deque([self.start])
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
        return out

    def replay(self, steps):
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
        return False

    def view(self, s, m, a):
        """What the ones making this move can see just before it."""
        out = []
        for (name, where), k in self.slot.items():
            st = self.system.store(name)
            if st.held == FIXED or any(st.index[st.held] == m.kinds[p] and where[st.held] == a[p] for p in m.by):
                out.append(s[k])
        return tuple(out)
