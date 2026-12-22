"""The evaluator's own reading of a description, written from FORMAT.md and sharing no code with EIC.

A fault in how EIC reads a description would mislead every check EIC makes itself. Here the same words are read a
second time by other code, so such a fault shows as a disagreement.
"""
import ast
from itertools import product

BOOL, NUMBER, NONE = "bool", "number", "none"
FIXED, NOBODY, TICK = "fixed", "nobody", "(time passes)"
KEYS = dict(
    whole={"name", "kinds", "stores", "moves", "limits", "purposes", "made", "exact", "keep", "prompt"},
    stores={"name", "index", "value", "held", "start", "runs"},
    moves={"name", "params", "by", "needs", "sets", "copies", "open", "sure", "urgent"},
    limits={"name", "params", "holds"}, purposes={"name", "each", "some", "reach", "alone", "always"})


class Unreadable(ValueError):
    """The description does not follow FORMAT.md."""


def highest(value):
    """The top of a range such as "0..5", or None when the value is not a range."""
    low, dots, high = str(value).partition("..")
    return int(high) if dots and low == "0" and high.isdigit() else None


def sort_of(store):
    return NUMBER if highest(store["value"]) is not None else store["value"]


def parsed(text):
    try:
        return ast.parse(text.strip(), mode="eval").body
    except (SyntaxError, AttributeError, ValueError, RecursionError):
        raise Unreadable(f"cannot read {text!r}") from None


def entry(node):
    """The record and the index names of `record[a,b]`."""
    if not isinstance(node, ast.Subscript) or not isinstance(node.value, ast.Name):
        raise Unreadable(f"not an entry: {ast.unparse(node)}")
    inner = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
    if not all(isinstance(x, ast.Name) for x in inner):
        raise Unreadable("an index is always a param name")
    return node.value.id, tuple(x.id for x in inner)


def entries(text):
    return [entry(n) for n in ast.walk(parsed(text)) if isinstance(n, ast.Subscript)]


ORDER = {ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b}


class Formula:
    """One formula, with its type worked out; `ground` turns it into a function of the state."""

    def __init__(self, text, params, stores):
        self.text, self.params, self.stores = text, params, stores
        self.node = parsed(text)
        self.type = self._type(self.node)

    def _type(self, n):
        if isinstance(n, ast.Constant):
            if n.value is None:
                return NONE
            if type(n.value) in (bool, int):
                return BOOL if type(n.value) is bool else NUMBER
        elif isinstance(n, ast.Name):
            if n.id in self.params:
                return self.params[n.id]
        elif isinstance(n, ast.Subscript):
            name, where = entry(n)
            if name in self.stores and [self.params.get(w) for w in where] == list(self.stores[name]["index"]):
                return sort_of(self.stores[name])
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            if self._type(n.operand) == BOOL:
                return BOOL
        elif isinstance(n, ast.BoolOp):
            if all(self._type(v) == BOOL for v in n.values):
                return BOOL
        elif isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
            if self._type(n.left) == self._type(n.right) == NUMBER:
                return NUMBER
        elif isinstance(n, ast.Compare) and len(n.ops) == 1:
            a, b = self._type(n.left), self._type(n.comparators[0])
            if type(n.ops[0]) in ORDER:
                if a == b == NUMBER:
                    return BOOL
            elif isinstance(n.ops[0], (ast.Eq, ast.NotEq)) and (a == b or NONE in (a, b) and not {a, b} & {BOOL, NUMBER}):
                return BOOL
        raise Unreadable(f"{ast.unparse(n)!r} does not fit in {self.text!r}")

    def ground(self, a, slot):
        return _ground(self.node, a, slot)


def _ground(n, a, slot):
    if isinstance(n, (ast.Constant, ast.Name)):
        v = n.value if isinstance(n, ast.Constant) else a[n.id]
        return lambda s: v
    if isinstance(n, ast.Subscript):
        name, where = entry(n)
        i = slot[(name, *(a[w] for w in where))]
        return lambda s: s[i]
    if isinstance(n, ast.UnaryOp):
        f = _ground(n.operand, a, slot)
        return lambda s: not f(s)
    if isinstance(n, ast.BoolOp):
        parts = [_ground(v, a, slot) for v in n.values]
        if isinstance(n.op, ast.And):
            return lambda s: all(f(s) for f in parts)
        return lambda s: any(f(s) for f in parts)
    if isinstance(n, ast.BinOp):
        f, g = _ground(n.left, a, slot), _ground(n.right, a, slot)
        return (lambda s: f(s) + g(s)) if isinstance(n.op, ast.Add) else (lambda s: f(s) - g(s))
    f, g, op = _ground(n.left, a, slot), _ground(n.comparators[0], a, slot), n.ops[0]
    if isinstance(op, ast.Eq):
        return lambda s: f(s) == g(s)
    if isinstance(op, ast.NotEq):
        return lambda s: f(s) != g(s)
    test = ORDER[type(op)]
    return lambda s: test(f(s), g(s))


def faults(d):
    """What in a description breaks the rules of FORMAT.md, in words. An empty list means it can be worked with."""
    try:
        return _faults(d)
    except Unreadable as e:
        return [str(e)]
    except RecursionError:
        return ["a condition is nested too deeply to be read"]
    except (KeyError, TypeError, AttributeError, ValueError, IndexError) as e:
        return [f"badly formed: {type(e).__name__}: {e}"]


def _faults(d):
    out = [f"unknown field {k}" for k in set(d) - KEYS["whole"]]
    for part in ("stores", "moves", "limits", "purposes"):
        items = d.get(part, [])
        out += [f"unknown field {k} in {x['name']}" for x in items for k in set(x) - KEYS[part]]
        out += [f"two {part} are called {n}" for n in {x["name"] for x in items} if sum(x["name"] == n for x in items) > 1]
    kinds, stores = d["kinds"], {s["name"]: s for s in d["stores"]}
    if not all(type(n) is int and n > 0 for n in kinds.values()):
        out.append("every kind needs a member")
    for s in d["stores"]:
        out += _store(s, kinds)
    names = {m["name"] for m in d["moves"]}
    for m in d["moves"]:
        out += _move(m, kinds, stores)
    for x in d["limits"]:
        if Formula(x["holds"], x["params"], stores).type != BOOL or not set(x["params"].values()) <= set(kinds):
            out.append(f"limit {x['name']} is neither true nor false")
    for p in d.get("purposes", ()):
        params = {**p.get("each", {}), **p.get("some", {})}
        if Formula(p["reach"], params, stores).type != BOOL or not set(params.values()) <= set(kinds) or not set(p.get("alone") or ()) <= set(params):
            out.append(f"purpose {p['name']} is neither true nor false")
    if not set(d.get("keep", ())) <= names or not {*d.get("exact", ()), *d.get("prompt", ())} <= set(kinds):
        out.append("keep, exact or prompt names something that is not there")
    return out


def _store(s, kinds):
    high, start, held = highest(s["value"]), s.get("start", "empty"), s["held"]
    if not s["index"] or not set(s["index"]) <= set(kinds) or s["value"] not in (*kinds, BOOL) and high is None:
        return [f"{s['name']} uses an unknown kind"]
    out = []
    if held not in (FIXED, NOBODY) and not (type(held) is int and 0 <= held < len(s["index"])):
        out.append(f"nobody holds {s['name']}")
    if high is not None:
        good = start == "empty" or type(start) is int and 0 <= start <= high
    elif s["value"] == BOOL:
        good = start in ("empty", "all") or str(start).startswith("at:") and str(start)[3:].isdigit() and int(start[3:]) < len(s["index"])
    else:
        good = start in ("empty", "first")
    if not good:
        out.append(f"{s['name']} cannot start at {start}")
    if s.get("runs") and (s["runs"] not in ("up", "down") or high is None or held == FIXED):
        out.append(f"{s['name']} cannot be a clock")
    return out


def _move(m, kinds, stores):
    params, by, copies = m["params"], m.get("by", []), m.get("copies", [])
    if not set(params.values()) <= set(kinds) or not {*by, *copies} <= set(params) or len(copies) not in (0, 2) \
            or copies and params[copies[0]] != params[copies[1]]:
        return [f"{m['name']} uses an unknown name"]
    out = ["only what someone does can be done at once"] if m.get("urgent") and not by else []

    def sees(name, where):
        held = stores[name]["held"]
        return not by or held == FIXED or held != NOBODY and where[held] in by
    for f in m.get("needs", ()):
        if Formula(f, params, stores).type != BOOL:
            out.append(f"{f} in {m['name']} is neither true nor false")
        out += [f"whoever makes {m['name']} cannot see {name}" for name, where in entries(f) if not sees(name, where)]
    for target, f in m.get("sets", {}).items():
        want, got = Formula(target, params, stores).type, Formula(f, params, stores).type
        name, where = entry(parsed(target))
        held = stores[name]["held"]
        if held == FIXED or held != NOBODY and not sees(name, where):
            out.append(f"{m['name']} cannot change {target}")
        if got != want and not (got == NONE and want not in (BOOL, NUMBER)):
            out.append(f"{target} cannot hold {f}")
        out += [f"whoever makes {m['name']} cannot see {n}" for n, w in entries(f)
                if not sees(n, w) and not (held == NOBODY and (n, w) == (name, where))]
    return out


def fillings(params, sizes):
    for v in product(*(range(sizes[k]) for k in params.values())):
        yield dict(zip(params, v))


class Machine:
    """A description at given numbers of members, as something that can be stepped."""

    def __init__(self, d, sizes=None, made=()):
        """made: the moves a design added. Of those, the ones asked of a prompt kind are done at once."""
        self.d, self.sizes = d, dict(sizes or d["kinds"])
        self.stores = {s["name"]: s for s in d["stores"]}
        self.slot, start = {}, []
        for s in d["stores"]:
            for where in product(*(range(self.sizes[k]) for k in s["index"])):
                self.slot[(s["name"], *where)] = len(start)
                start.append(self._first(s, where))
        self.start = tuple(start)
        self.clocks = [(i, self.stores[k[0]]["runs"], highest(self.stores[k[0]]["value"])) for k, i in self.slot.items() if self.stores[k[0]].get("runs")]
        self.calls, prompt = [], set(d.get("prompt", ()))
        for m in d["moves"]:
            by = m.get("by", [])
            urgent = bool(m.get("urgent")) or bool(by) and m["name"] in made and {m["params"][p] for p in by} <= prompt
            for a in fillings(m["params"], self.sizes):
                call = self._call(m, a, urgent)
                if call:
                    self.calls.append(call)
        self.urgent = [c for c in self.calls if c["urgent"]]
        self.tick = dict(name=TICK, who=frozenset(), counted=True, free=False, urgent=False, a={}) if self.clocks else None
        self.rules = [(x["name"], a, self.formula(x["holds"], x["params"], a)) for x in d["limits"] for a in fillings(x["params"], self.sizes)]

    @staticmethod
    def _first(s, where):
        start = s.get("start", "empty")
        if highest(s["value"]) is not None:
            return start if type(start) is int else 0
        if s["value"] == BOOL:
            return where[int(start[3:])] == 0 if str(start).startswith("at:") else start == "all"
        return 0 if start == "first" else None

    def formula(self, text, params, a):
        return Formula(text, params, self.stores).ground(a, self.slot)

    def _call(self, m, a, urgent):
        by, params = m.get("by", []), m["params"]
        who = [(params[p], a[p]) for p in by]
        if len(set(who)) < len(who):
            return None
        writes, copies = {}, m.get("copies") or ()
        if copies:
            kind, giver, taker = params[copies[0]], a[copies[0]], a[copies[1]]
            if giver == taker:
                return None
            for (name, *where), i in self.slot.items():
                held = self.stores[name]["held"]
                if type(held) is int and self.stores[name]["index"][held] == kind and where[held] == taker:
                    there = self.slot[(name, *where[:held], giver, *where[held + 1:])]
                    writes[i] = (lambda s, j=there: s[j], None)
        for target, f in m.get("sets", {}).items():
            name, where = entry(parsed(target))
            writes[self.slot[(name, *(a[w] for w in where))]] = (self.formula(f, params, a), highest(self.stores[name]["value"]))
        return dict(name=m["name"], a=a, who=frozenset(who), urgent=urgent, counted=bool(by) or bool(m.get("sure")),
                    free=bool(by) and m.get("open", True),            # whether a design could forbid it
                    needs=[self.formula(f, params, a) for f in m.get("needs", ())], writes=[(i, f, top) for i, (f, top) in writes.items()])

    @staticmethod
    def made(call, s):
        """The situation after this call, or None when it cannot be made here."""
        if not all(f(s) for f in call["needs"]):
            return None
        new = list(s)
        for i, f, top in call["writes"]:
            v = f(s)
            if top is not None and not 0 <= v <= top:
                return None
            new[i] = v
        return tuple(new)

    def waited(self, s):
        """The situation one unit of time later, or None when time cannot pass here or nothing would change."""
        if not self.tick or any(self.made(c, s) is not None for c in self.urgent):
            return None
        new = list(s)
        for i, way, top in self.clocks:
            new[i] = min(s[i] + 1, top) if way == "up" else max(s[i] - 1, 0)
        return tuple(new) if tuple(new) != s else None

    def after(self, s):
        for c in self.calls:
            t = self.made(c, s)
            if t is not None:
                yield c, t
        t = self.waited(s)
        if t is not None:
            yield self.tick, t

    def broken(self, s):
        return next(((name, a) for name, a, f in self.rules if not f(s)), None)
