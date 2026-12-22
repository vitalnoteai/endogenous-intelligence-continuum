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

from .laws import ITSELF, NOTHING, PAST, SIGHT, WAITED, WHETHER, Frame, Law, _otherwise, placed, plain, refusals, telling, unfolded
from .procedure import runner

REACH = 7             # steps a trial may take to get to a question
LOOKED = 400          # places looked at for one trial
MOST = 6              # a hidden count is compared with numbers up to this
AT_ONCE = 6000        # explanations kept in mind for one surprise


class Rivals:
    """What may be behind one move's surprises."""

    def __init__(self, memory, move, role, known=(), believe=None):
        """believe: a Believing, see forecasts.py: how likely each explanation is beforehand. Without it all are alike."""
        self.memory, self.move, self.role = memory, move, role
        self.believe, self.belief, self.told = believe, None, {}          # told: for each hidden value, how it is kept and by which moves
        self.names = (*memory.moves, WAITED)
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
                self.told[here] = body, start, tuple(self.names[i] for i in chosen)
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
        if self.believe and self.belief is None:
            self.belief = self.believe(self.move, [self.about(w) for w in own + self.all])
        held = []                                              # what each hidden value was at each case
        for g, _ in cases:
            values = self._starts()
            for x in g["h"]:
                values = self._after(values, x)
            held.append(values)
        self.open = [w for w in own + self.all if all(
            (self._says(w, sight[i], held[i])) == came for i, (_, came) in enumerate(cases)) and self.source(w) not in wrong]
        return self.open

    def about(self, w):
        """An explanation as what it claims: how the unseen thing is kept, by which moves, and the test; or the record in sight."""
        level, at, test = w
        return (*self.told[at], test) if level == PAST else self.role[0] if at == "e" else self.memory.sights(self.move)[int(at[1:])][0]

    def worth(self, group):
        """How likely it is, before looking, that one of these is right. A plain count when nothing speaks for any of them."""
        return sum(self.belief.weight(self.about(w)) for w in group) if self.belief else len(group)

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
        best, line, been, total = None, [(start, values, None, 1, self.open)], set(), self.worth(self.open)
        for s, values, first, n, left in line:
            if best and total / 2 / n <= best[0]:      # nothing further off can be worth more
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
                    heavy = {k: self.worth(v) for k, v in sides.items()}
                    worth = min(heavy.values()) / n
                    if worth and (best is None or worth > best[0]):
                        best = worth, way
                    likely = not any(sides.values()) or heavy[True] >= heavy[False]            # further on, as most of them would have it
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
        """The likeliest explanation left as a proposal, the simplest of those alike, with the others as its rivals; None before both results were seen."""
        if self.belief:
            self.open.sort(key=lambda w: -self.belief.weight(self.about(w)))
        w = self.open[0]
        cases = self.memory.cases(seen, self.move, self.role, Frame(w[0], WHETHER))
        if len({o for _, o in cases}) < 2:
            return None
        if self.belief:
            self.believe.learned(self.move, list(map(self.about, self.all)), list(map(self.about, self.open)))
        text, hidden = unfolded(self.source(w))
        return Law(self.move, self.role, text, tuple(sorted({n for given, _ in cases for n in given})), w[0], hidden,
                   tuple(map(self.source, self.open[1:4])), 0, source=self.source(w), refusal=self.refused, shown=self.belief.shown(self.about(w)) if self.belief else 0.0,
                   value=self.memory.engine.system.store(self.role[0]).value)
