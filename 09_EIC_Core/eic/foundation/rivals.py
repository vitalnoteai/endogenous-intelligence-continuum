"""Several explanations at once for a move that surprised, and the trial that tells most of them apart.

A first surprise is too little to make a rule from, and it is when a good next step is worth the most. So before any
rule is searched for, every explanation of a few simple forms is written down that fits what was seen: that something
in sight decides, or that something out of sight does, which changes with the steps in one of the ways it was found or
stated to change before. The next step is the one towards the nearest question on which they disagree the most. Every
answer rules some out. What cannot be told apart any more becomes a proposal, which later results have to bear out.
It can happen that none is left: then the cause has another form, and that is worth knowing too.

The forms are supplied by engineers, or come from what EIC found before; which of them holds is settled by results alone.
"""
import ast
import re
from itertools import permutations

from .laws import ITSELF, NOTHING, PAST, SIGHT, WHETHER, Frame, Law, _otherwise, placed, plain, refusals, telling, unfolded
from .procedure import runner

REACH = 7             # steps a trial may take to get to a question
LOOKED = 400          # places looked at for one trial
MOST = 6              # a hidden count is compared with numbers up to this
AT_ONCE = 6000        # explanations kept in mind for one surprise


class Rivals:
    """What may be behind one move's surprises."""

    def __init__(self, memory, move, role, known=()):
        self.memory, self.move, self.role = memory, move, role
        self.width, self.other = len(memory.keys), None
        self.keeps, self.all = [], []
        slots = range(len(memory.moves) + 1)              # every move, and doing nothing
        for body, start in known:
            parts = sorted(set(re.findall(r"@\d+", body)))
            if re.search(r"\bp\[", body):                     # looks at two steps at once: left to the search
                continue
            for chosen in permutations(slots, len(parts)):
                text = re.sub(r"@\d+", lambda m: str(chosen[parts.index(m[0])]), body)
                here = len(self.keeps)
                self.keeps.append((text, start, runner(text, ["s", "x"])))
                tests = ("{}", "not {}") if start in ("True", "False") else [f"{o.format(n)}" for n in range(1, MOST + 1) for o in ("{{}} >= {}", "{{}} < {}")]
                self.all += [(PAST, here, t) for t in tests]
        self.all = self.all[:AT_ONCE]
        self.open = None

    def _starts(self):
        return tuple(k[1] == "True" if k[1] in ("True", "False") else int(k[1]) for k in self.keeps)

    def _after(self, values, row):
        return tuple(k[2](v, row) for k, v in zip(self.keeps, values))

    def fit(self, seen, wrong=()):
        """The explanations that still fit everything seen, simplest first."""
        self.other = _otherwise(self.memory, seen, self.move, self.role)
        cases = self.memory.cases(seen, self.move, self.role, Frame(PAST, WHETHER))
        self.refused = refusals(seen, self.move, self.role)
        if self.other is None or all(o for _, o in cases):
            self.open = []
            return self.open
        sight = [g for g, _ in telling(self.memory.cases(seen, self.move, self.role, Frame(SIGHT, WHETHER)), self.other)]
        cases = telling(cases, self.other)
        own = [(ITSELF if n == "e" else SIGHT, n, f"{{}} {o} {int(v)}") for n in sight[0] if n == "e" or n[0] == "v"
               for v in sorted({g[n] for g in sight if n in g}) for o in ("==", "!=")]
        held = []                                              # what each hidden value was at each case
        for g, _ in cases:
            values = self._starts()
            for x in g["h"]:
                values = self._after(values, x)
            held.append(values)
        self.open = [w for w in own + self.all if all(
            (self._says(w, sight[i], held[i])) == came for i, (_, came) in enumerate(cases)) and self.source(w) not in wrong]
        return self.open

    @staticmethod
    def _says(w, given, held):
        level, at, test = w
        v = held[at] if level == PAST else given.get(at)
        if test in ("{}", "not {}"):
            return bool(v) if test == "{}" else not v
        o, n = test.split()[1:]
        return {"==": v == int(n), "!=": v != int(n), ">=": v is not None and v >= int(n), "<": v is not None and v < int(n)}[o]

    def source(self, w):
        level, at, test = w
        what = f"fold(lambda s, x, p: {self.keeps[at][0]}, {self.keeps[at][1]}, h)" if level == PAST else at
        return f"(d if {test.format(what)} else {self.other})"

    def step(self, seen, start, able, harmless, call):
        """The first step towards the question that rules out the most for the steps it takes; None when nothing would."""
        if not self.open or len(self.open) < 2:
            return None
        slot = self.memory.engine.slot
        entries = {self.memory.subject(k) for k in self.memory.keys if k[0] == self.role[0]}
        values = {who: self._starts() for who in entries}
        for x in seen:
            values = {who: self._after(v, self.memory.told(x, who)) for who, v in values.items()}
        best, line, been = None, [(start, values, None, 1, self.open)], set()
        for s, values, first, n, left in line:
            if best and len(self.open) / 2 / n <= best[0]:      # nothing further off can be worth more
                break
            for i, t in able(s).items():
                if first is None and not harmless(i):
                    continue
                m, a = call(i)
                way, still, made = i if first is None else first, left, m.name
                if m.name == self.move:
                    at = placed(self.role, a)
                    who, before = self.memory.subject(at), {k: s[j] for k, j in slot.items()}
                    given = self.memory.given(m.name, a, before, self.role, SIGHT, plain(t[slot[at]]))
                    sides = {True: [], False: []}
                    for w in left if telling([(given, None)], self.other) else ():       # else any result would say nothing
                        sides[self._says(w, given, values[who])].append(w)
                    worth = min(map(len, sides.values())) / n
                    if worth and (best is None or worth > best[0]):
                        best = worth, way
                    likely = not any(sides.values()) or len(sides[True]) >= len(sides[False])            # further on, as most of them would have it
                    still = sides[likely] or left
                    if not likely:
                        t = list(t)
                        t[slot[at]] = s[slot[at]] if self.other == "e" else self._value(self.other)
                        t = tuple(t)
                        made = NOTHING if self.refused else made
                if n < REACH and len(line) < LOOKED:
                    then = {who: self._after(v, self.memory.row(made, a, who)) for who, v in values.items()}
                    there = t[:self.width], tuple(then.values())
                    if there not in been:
                        been.add(there)
                        line.append((t, then, way, n + 1, still))
        return best and best[1]

    def _value(self, text):
        kind, v = self.memory.engine.system.store(self.role[0]), int(ast.literal_eval(text))
        return bool(v) if kind.value == "bool" else v if ".." in kind.value or v >= 0 else None

    def law(self, seen):
        """The simplest explanation left as a proposal, with the others as its rivals; None before both results were seen."""
        w = self.open[0]
        cases = self.memory.cases(seen, self.move, self.role, Frame(w[0], WHETHER))
        if len({o for _, o in cases}) < 2:
            return None
        text, hidden = unfolded(self.source(w))
        return Law(self.move, self.role, text, tuple(sorted({n for given, _ in cases for n in given})), w[0], hidden,
                   tuple(map(self.source, self.open[1:4])), 0, source=self.source(w), refusal=self.refused,
                   value=self.memory.engine.system.store(self.role[0]).value)
