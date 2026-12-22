"""The language EIC writes its own rules in, for which of many open ideas to take up next.

A rule is a small formula over what can be read off an idea; the idea with the lowest result comes first. What can be read
and the operations are supplied by the engineer and listed here. Which of them matter, how they are joined and what they
are weighed with is not: that is for EIC to find out, by comparing (see contest.py and advance.py).
"""
from dataclasses import dataclass
from functools import lru_cache
import ast
import random

# What can be read off an idea, in the order the search keeps it in. The first nine are what the hand-set ways use.
READS = dict(cost="what its changes are said to cost", mends="changes that finish a part EIC added", lost="purposes missing",
             unfinished="changes in a row that have not paid off", habit="how seldom such changes were of use", bcso="what BCSO says against it",
             cause="whether it leaves out what caused the failure", tried="how often such a change was tried", chance="a drawn number",
             changes="changes in it so far", size="changes it would add now", records="records it adds", moves="moves it adds",
             members="members it adds to a move", entries="entries its conditions and settings read", far="how far the design it changes is from the aim",
             trace="steps in the failure it answers", alike="ideas like it that wait with it", age="ideas that were there before it")
NAMES = tuple(READS)
TWO = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}
CALLS = ("min", "max")
NUMBERS = ("0.25", "0.5", "1", "2", "4")
MOST = 25                      # parts in a rule
AGAIN = " again on "           # what follows says when ideas that wait are judged anew with what is known by then
WHEN = {"a new failure": "something went wrong that had not been seen before", "coming closer": "a design came nearer to the aim than any before",
        "twice the effort": "as much effort again was spent as when they were last judged"}


class Wrong(ValueError):
    """This is not a rule of the language."""


def both(text):
    """A way as it is written: the rule, and when waiting ideas are judged again (None: never)."""
    text, _, when = text.partition(AGAIN)
    if when and when not in WHEN:
        raise Wrong(when)
    return text, when or None


@lru_cache(maxsize=4096)
def rule(text):
    """The rule as a function of what was read. Only the language above is accepted, so nothing else can be run."""
    try:
        node = ast.parse(text, mode="eval").body
    except SyntaxError:
        raise Wrong(text) from None
    if size(node) > MOST:
        raise Wrong("too long")
    return eval("lambda f: " + _python(node), {"__builtins__": {}, "min": min, "max": max})


def _python(n):
    if isinstance(n, ast.Constant) and type(n.value) in (int, float):
        return repr(n.value)
    if isinstance(n, ast.Name) and n.id in READS:
        return f"f[{NAMES.index(n.id)}]"
    if isinstance(n, ast.BinOp) and type(n.op) in TWO:
        return f"({_python(n.left)} {TWO[type(n.op)]} {_python(n.right)})"
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in CALLS and len(n.args) == 2 and not n.keywords:
        return f"{n.func.id}({_python(n.args[0])}, {_python(n.args[1])})"
    if isinstance(n, ast.IfExp) and isinstance(n.test, ast.Compare) and len(n.test.ops) == 1 and isinstance(n.test.ops[0], ast.Lt):
        return f"({_python(n.body)} if {_python(n.test.left)} < {_python(n.test.comparators[0])} else {_python(n.orelse)})"
    raise Wrong(ast.unparse(n))


def _written(text, when):
    return text + AGAIN + when if when else text


def size(node):
    return sum(isinstance(x, (ast.Constant, ast.Name, ast.BinOp, ast.Call, ast.IfExp)) for x in ast.walk(node)) \
        - sum(isinstance(x, ast.Call) for x in ast.walk(node))


def reads(text):
    text = both(text)[0]
    return sorted({x.id for x in ast.walk(ast.parse(text, mode="eval")) if isinstance(x, ast.Name) and x.id in READS})


def parts(text):
    """Every part of a rule that is more than one word, largest first."""
    text = both(text)[0]
    out = [ast.unparse(x) for x in ast.walk(ast.parse(text, mode="eval").body) if isinstance(x, (ast.BinOp, ast.Call, ast.IfExp))]
    return sorted(set(out), key=lambda x: (-len(x), x))


# ---- making them

@dataclass
class Maker:
    """Writes rules it has no opinion about: at random, by changing one, or by joining two. `kept` are parts that were in
    several good rules, which from then on are used like words of the language."""
    rng: random.Random
    kept: tuple = ()
    used: float = 0.0

    def word(self):
        if self.kept and self.rng.random() < 0.3:
            return f"({self.rng.choice(self.kept)})"
        return self.rng.choice(NAMES)

    def some(self, deep=2):
        r = self.rng.random()
        if deep == 0 or r < 0.25:
            return self.word()
        if r < 0.4:
            return f"({self.word()} * {self.rng.choice(NUMBERS)})"
        a, b = self.some(deep - 1), self.some(deep - 1)
        if r < 0.8:
            return f"({a} {self.rng.choice('++-*')} {b})"
        if r < 0.9:
            return f"{self.rng.choice(CALLS)}({a}, {b})"
        return f"({a} if {self.word()} < {self.rng.choice(NUMBERS)} else {b})"

    def changed(self, text):
        """The rule with one of its parts replaced, taken out, or joined to something new."""
        r = self.rng.random()
        if r < 0.35:
            return f"(({text}) {self.rng.choice('++-')} {self.some(1)})"
        tree = ast.parse(text, mode="eval")
        spots = [x for x in ast.walk(tree) if isinstance(x, (ast.BinOp, ast.Call, ast.IfExp, ast.Name, ast.Constant))
                 and not (isinstance(x, ast.Name) and x.id in CALLS)]
        at = self.rng.choice(spots)
        if r < 0.6 and isinstance(at, ast.BinOp):
            new = self.rng.choice((at.left, at.right))
        elif isinstance(at, ast.Constant):
            new = ast.Constant(float(self.rng.choice(NUMBERS)))
        else:
            new = ast.parse(self.some(1), mode="eval").body

        class Put(ast.NodeTransformer):
            def visit(self, n):
                return new if n is at else self.generic_visit(n)
        return ast.unparse(Put().visit(tree).body)

    def joined(self, a, b):
        return f"(({a}) + ({b}))" if self.rng.random() < 0.6 else f"{self.rng.choice(CALLS)}({a}, {b})"

    def next(self, good):
        """One way that can be used: from the good ones so far, or out of nothing."""
        r, whens = self.rng.random(), [both(g)[1] for g in good]
        when = self.rng.choice(whens) if good and r < 0.7 else self.rng.choice((None, None, None, *WHEN))
        good = [both(g)[0] for g in good]
        if good and self.rng.random() < 0.1:                 # the same rule, and only the moment to judge again is another
            return _written(self.rng.choice(good), self.rng.choice((None, *WHEN)))
        for _ in range(200):
            r = self.rng.random()
            text = self.some() if not good or r < 0.3 else self.changed(self.rng.choice(good)) if r < 0.75 or len(good) < 2 else \
                self.joined(*self.rng.sample(good, 2))
            try:
                rule(text)
                if reads(text) and reads(text) != ["chance"]:
                    return _written(ast.unparse(ast.parse(text, mode="eval")), when)
            except Wrong:
                continue
        raise Wrong("no rule could be made")
