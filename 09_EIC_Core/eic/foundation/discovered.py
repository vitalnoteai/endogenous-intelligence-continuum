"""What became of a discovery: kept for later work, and written into descriptions so that designs can be built on it.

A rule EIC found while operating may keep values the description never had. Written as formulas they are of no use to
the search for a design, which works on descriptions. Here such values become one more record in the description: all
histories that lead to the same future are one state of it, and each move says how it changes. From then on the search
can put conditions on it, and a design can come out that watches something nobody had described.

Where a discovery comes from is kept with it. The operations it is composed of were supplied by the engineer; which of
them are needed, how they go together and that anything is missing at all is EIC's own finding. A form that BCSO already
states is marked as BCSO's, not as EIC's.
"""
import ast
import random
import re

from .explore import Engine
from .laws import SIGHT, WAITED, Memory
from .mechanisms import explained
from .procedure import runner
from .rules import TRUE
from .systems import Move, Unfit, dump, load

KEPT_AS, STATE = "mechanism:", "past"
MODES, AHEAD, CHECKS = 12, 5, 400        # states of the past at most; steps by which two pasts are told apart; random pasts checked
WIDEST = 5000                             # pasts looked at to tell two states apart


# ---- kept for later work

def form(body):
    """The way of keeping something in mind, with the moves it looked at left open."""
    at = {}
    return re.sub(r"\b([xp])\[(\d+)\]", lambda m: f"{m[1]}[@{at.setdefault(m[2], len(at))}]", body)


def origin(hidden):
    said = explained(hidden)
    return dict(origin="BCSO", detail=said["says"], relations=sorted(set(said["relations"]))) if said else dict(
        origin="EIC", detail="composed from operations the engineer supplied")


def keep(own, law, case):
    """Remember each hidden value of a rule that has foreseen what the description had wrong.

    The same change from another start is another behavior, so the start is part of what it is.
    """
    for hidden in law.hidden:
        shape = form(hidden[0])
        old = next((c for c in own.claims() if c.name.startswith(KEPT_AS) and (c.value["body"], c.value["start"]) == (shape, hidden[1])), None)
        name = old.name if old else f"{KEPT_AS}{sum(c.name.startswith(KEPT_AS) for c in own.claims()) + 1}"
        worked = sorted({*(old.value["worked"] if old else ()), case})
        own.learn(name, dict(body=shape, start=hidden[1], worked=worked, **origin(hidden)), "measured", "EIC")


def kept(own):
    """What served before, the most often useful first."""
    all_ = [c.value for c in own.claims() if c.name.startswith(KEPT_AS) and own.status(c.name) == TRUE]
    return [(v["body"], v["start"]) for v in sorted(all_, key=lambda v: -len(v["worked"]))]


# ---- written into a description

class Past:
    """The hidden values of some rules as a small number of states, found by what they lead to."""

    def __init__(self, laws, moves, several=False):
        self.hidden = list(dict.fromkeys(tuple(h) for law in laws for h in law.hidden))
        self.keeps = [runner(b, ["s", "x", "p"]) for b, _ in self.hidden]
        self.moves = (*moves, WAITED)
        none = (0,) * len(moves) if several else ()
        self.rows = {m: tuple(int(m == n) for n in self.moves) + none for m in self.moves}
        self.others = [(0,) * len(self.moves) + tuple(int(m == n) for n in moves) for m in moves] if several else []
        self.laws = laws
        first = (tuple(ast.literal_eval(s) for _, s in self.hidden), None)
        self.states, line, self.goes = [first], [first], {}
        marks = {self.mark(first): 0}
        for s in line:
            here = marks[self.mark(s)]
            for m in self.moves:
                t = self.step(s, m)
                mark = self.mark(t)
                if mark not in marks:
                    if len(marks) >= MODES:
                        raise Unfit("what it depends on has too many states to write down")
                    marks[mark] = len(marks)
                    self.states.append(t)
                    line.append(t)
                self.goes[here, m] = marks[mark]
        self.check()

    def step(self, s, m):
        values, last = s
        row = self.rows[m]
        return tuple(k(v, row, last or row) for k, v in zip(self.keeps, values)), row

    def outcome(self, s):
        """What the rules say for this past, as text with the hidden values filled in."""
        return tuple(law.text if not law.hidden else self.filled(law, s) for law in self.laws)

    def filled(self, law, s):
        values = {f"f{i}": s[0][self.hidden.index(tuple(h))] for i, h in enumerate(law.hidden)}
        return ast.unparse(settle(ast.parse(law.text, mode="eval").body, values))

    def mark(self, s):
        """Two pasts are the same if the rules say the same after them, now and after every few steps more."""
        level, out = [s], []
        for _ in range(AHEAD):
            out += [self.outcome(a) for a in level]
            if len(level) * len(self.moves) > WIDEST:
                break
            level = [self.step(a, m) for a in level for m in self.moves]
        return tuple(out)

    def check(self):
        rng = random.Random(0)
        for _ in range(CHECKS):
            s, at = self.states[0], 0
            for _ in range(rng.randint(1, 30)):
                m = rng.choice(self.moves)
                s, at = self.step(s, m), self.goes[at, m]
            for row in self.others:
                values, last = s
                then = tuple(k(v, row, last or row) for k, v in zip(self.keeps, values))
                if then != values and self.mark((then, row)) != self.mark(s):
                    raise Unfit("what others do changes it, and they cannot write in its record")
            if self.outcome(s) != self.outcome(self.states[at]):
                raise Unfit("what it depends on reaches further back than a few states can hold")


def settle(node, values):
    """An expression with some names filled in, worked out as far as that allows."""
    class In(ast.NodeTransformer):
        def visit_Name(self, n):
            return ast.Constant(values[n.id]) if n.id in values else n

        def visit_IfExp(self, n):
            test = self.visit(n.test)
            if isinstance(test, ast.Constant):
                return self.visit(n.body if test.value else n.orelse)
            return ast.IfExp(test, self.visit(n.body), self.visit(n.orelse))

        def generic_visit(self, n):
            n = super().generic_visit(n)
            if isinstance(n, ast.expr) and not isinstance(n, ast.Constant) and not any(isinstance(x, (ast.Name, ast.Call)) for x in ast.walk(n)):
                return ast.Constant(eval(compile(ast.fix_missing_locations(ast.Expression(n)), "rule", "eval"), {"__builtins__": {}}))
            return n
    return In().visit(node)


def cases_of(node):
    """(conditions, result) for every way through a result that depends on something in sight."""
    node = apart(node)
    if isinstance(node, ast.IfExp):
        test = ast.unparse(either(node.test))
        yes, no = test, f"not ({test})"
        return [([c, *cs], r) for c, part in ((yes, node.body), (no, node.orelse)) for cs, r in cases_of(part)]
    if any(isinstance(x, (ast.IfExp, ast.Call, ast.Mult)) for x in ast.walk(node)):
        raise Unfit(f"a description has no words for {ast.unparse(node)}")
    return [([], ast.unparse(node))]


def apart(node):
    """The same with every choice on the outside, the smaller or larger of two said as a choice."""
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("min", "max") and len(node.args) == 2:
        a, b = node.args
        return apart(ast.IfExp(ast.Compare(a, [ast.Lt() if node.func.id == "min" else ast.Gt()], [b]), a, b))
    if isinstance(node, ast.IfExp):
        return ast.IfExp(node.test, apart(node.body), apart(node.orelse))
    if isinstance(node, ast.BinOp):
        a, b = apart(node.left), apart(node.right)
        for side, other in ((a, b), (b, a)):
            if isinstance(side, ast.IfExp):
                join = (lambda x: ast.BinOp(x, node.op, other)) if side is a else (lambda x: ast.BinOp(other, node.op, x))
                return apart(ast.IfExp(side.test, join(side.body), join(side.orelse)))
        if isinstance(node.op, ast.Sub) and ast.dump(a) == ast.dump(b):
            return ast.Constant(0)
        return ast.BinOp(a, node.op, b)
    return node


def written(system, laws):
    """The description with what the rules found in it. What nobody had described is one more record.

    With several members of a kind each keeps a record of its own past. Anything that cannot be said raises Unfit.
    """
    many = {k for k, n in system.sizes if n > 1}
    d, acting = dump(system), [m for m in system.moves if m.by]
    past = Past(laws, [m.name for m in acting], bool(many))
    keeper = next((k for k in dict(system.sizes) if all(any(m.kinds[p] == k for p in m.by) for m in acting)), None)
    if keeper is None:
        raise Unfit("nobody takes part in every step, so nobody could keep track")
    if many and keeper in many:
        if any([k for _, k in m.params].count(keeper) > 1 for m in acting):
            raise Unfit(f"a step with two of {keeper} does not say whose past it belongs to")
    for law in laws:
        kinds = system.store(law.entry[0]).index
        if law.hidden and {k for k in kinds if k in many} - {keeper}:
            raise Unfit("what it depends on belongs to someone who does not take part in every step")
        if any(not isinstance(w, str) for w, k in zip(law.entry[1], kinds) if k in many):
            raise Unfit("the rule was found for one member only")
    name = STATE
    while any(s.name == name for s in system.stores):
        name += "_"
    n = len(past.states)
    if n > 1:
        d["stores"].append(dict(name=name, index=[keeper], value=f"0..{n - 1}", held=0, start=0))
    d["moves"], names = [m for m in d["moves"] if not m["by"]], {}
    kinds = dict.fromkeys([keeper, *(k for w in laws if w.move == WAITED for k in system.store(w.entry[0]).index)])
    idle = Move(WAITED, tuple((f"k{i}", k) for i, k in enumerate(kinds)), (), sure=True)       # what happens while nobody does anything
    for m in (*acting, idle):
        me = f"{name}[{next(p for p in m.by or m.kinds if m.kinds[p] == keeper)}]"
        told = next((x for x in dump(system)["moves"] if x["name"] == m.name), None) or dict(
            name="time passes", params=dict(m.params), by=[], needs=[], sets={}, sure=True)
        mine, parts = [w for w in laws if w.move == m.name], {}
        for i, s in enumerate(past.states):
            ways = [([], dict(told["sets"]))]
            for law in mine:
                entry = _entry(system, m, law.entry)
                node = settle(ast.parse(law.text, mode="eval").body, {**{f"f{j}": s[0][past.hidden.index(tuple(h))] for j, h in enumerate(law.hidden)},
                                                                    **{f"a_{p}": 0 for p, _ in m.params}})
                words = {"e": entry, "d": f"({told['sets'].get(entry, entry)})", **_sights(system, m, law)}
                ways = [(cs + [_words(c, words) for c in more], {**sets, entry: _words(r, words)}) for cs, sets in ways for more, r in cases_of(node)
                        if not (law.refusal and r == "e")]           # refused there: it cannot be made
            to = past.goes[i, m.name]
            for cs, sets in ways:
                if _never([*told["needs"], *cs]):
                    continue
                sets = {k: v for k, v in sets.items() if _bare(v) != _bare(k)}
                if n > 1 and to != i:
                    sets[me] = str(to)
                if m is idle and not sets:
                    continue
                parts.setdefault((tuple(cs), tuple(sets.items())), []).append(i)
        for j, ((cs, sets), at) in enumerate(parts.items()):
            needs = [*told["needs"], *cs]
            if len(at) < n:
                needs.append(" or ".join(f"{me} == {i}" for i in at))
            new = told["name"] if len(parts) == 1 else f"{told['name']}, case {j + 1}"
            names[new] = dict(move=m.name, when=needs[len(told["needs"]):], does=dict(sets))
            d["moves"].append({**told, "name": new, "needs": needs, "sets": dict(sets)})
    d["exact"] = sorted({*d["exact"], *(k for k in dict(system.sizes) if k not in many)})
    load(d)
    return d, dict(record=name if n > 1 else None, states=n, cases=names)


def either(node):
    """A condition that depends on another one, said with `and`, `or` and `not` only."""
    class Out(ast.NodeTransformer):
        def visit_IfExp(self, n):
            c, a, b = map(self.visit, (n.test, n.body, n.orelse))
            return ast.BoolOp(ast.Or(), [ast.BoolOp(ast.And(), [c, a]), ast.BoolOp(ast.And(), [ast.UnaryOp(ast.Not(), c), b])])
    return Out().visit(node)


def _never(needs):
    """Conditions that plainly cannot hold together."""
    return any(f"not({_bare(x)})" == y or f"not{_bare(x)}" == y for x in needs for y in map(_bare, needs))


def _bare(text):
    text = text.replace(" ", "")
    return text[1:-1] if text.startswith("(") and text.endswith(")") and ")" not in text[1:-1] else text


def _entry(system, m, entry):
    s, found = system.store(entry[0]), []
    for kind, w in zip(s.index, entry[1]):
        p = w if isinstance(w, str) else next((p for p, k in m.params if k == kind), None)
        if p is None:
            raise Unfit(f"{m.name} does not say whose {s.name} it is about")
        found.append(p)
    return f"{s.name}[{','.join(found)}]"


def _sights(system, m, law):
    if law.level != SIGHT:
        return {}
    keys = Memory(Engine(system)).sights(m.name)
    used = {x.id for x in ast.walk(ast.parse(law.text, mode="eval")) if isinstance(x, ast.Name)}
    return {f"v{i}": _entry(system, m, k) for i, k in enumerate(keys) if f"v{i}" in used}


def _words(text, words):
    tree = ast.parse(text, mode="eval").body

    class Out(ast.NodeTransformer):
        def visit_Name(self, n):
            return ast.parse(words[n.id], mode="eval").body if n.id in words else n
    return ast.unparse(Out().visit(tree))
