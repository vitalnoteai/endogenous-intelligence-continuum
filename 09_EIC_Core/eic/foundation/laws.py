"""An ability to foresee what the description cannot, built from what EIC itself did and saw.

Nobody supplies examples. When a move does not do what was expected and no simple correction explains it, EIC lacks the
ability to foresee that move. It writes down what it was able to see at the time and what it only learned afterwards;
that is the specification, and every further step adds a case to it. The search for the ability starts from the move's
own record, then takes in everything in sight, then what has happened so far. A rule that needs what has happened is a
claim that something is there which the description leaves out: it keeps a value nobody can see and says how each step
changes it. It is used as soon as it explains everything seen, some of it held back, and stays a proposal until it has
foreseen new results that the description had wrong. One wrong forecast takes it out again.
"""
import ast
from dataclasses import dataclass
from itertools import combinations, product

from .procedure import fold, make, runner

LEAST = 8                 # cases before a rule is looked for
PROOF = 2                 # new results foreseen, where the description was wrong, before a rule is more than a proposal
LUCK = 0.02                # and how likely it may be, at most, that the same results came by luck where there is no rule


def plain(v):
    return -1 if v is None else v


@dataclass
class Law:
    """What one move does to one entry."""
    move: str
    entry: tuple                      # (record, members)
    text: str                         # over the names below, with what has happened already folded into f0, f1, ...
    names: tuple
    level: str                        # what it had to look at
    hidden: tuple = ()                # (body, start) for each value it keeps that nobody can see
    rivals: tuple = ()
    kept_back: int = 0                # results that helped to choose it; what counts for it is only what it foresaw later
    foreseen: int = 0                 # new results it had right and the description had wrong
    source: str = ""                  # the rule as it was built
    value: str = ""                   # "bool", "number" or a kind: how to read the result back

    chance: float = 1.0               # how likely its forecasts so far would have come true if the results followed no rule
    tries: int = 1                    # rules made for the same thing, this one included: the more, the sooner one fits by luck

    shown: float = 0.0                # bits by which BCSO's forecasts did better than treating all explanations alike, if this one is right
    refusal: bool = False             # every time it did not do what it is said to, it was refused

    def bears_out(self, usual):
        """One more forecast came true; `usual` is how often that result comes anyway."""
        self.chance *= usual

    def supported(self):
        return self.foreseen >= PROOF and self.chance * self.tries <= LUCK

    def says(self):
        what = f"{self.move} leaves {self.entry[0]}{list(self.entry[1])} at {self.text}" + (
            f", and is refused where that is not what it is said to do" if self.refusal else "")
        for i, (body, start) in enumerate(self.hidden):
            what += f"; f{i} is not in the description: it starts at {start} and each step makes it {body}"
        return what


def placed(role, a):
    """The entry a role stands for in one step: params are filled in, members named outright stay."""
    return role[0], tuple(a[w] if isinstance(w, str) else w for w in role[1])


def role_of(entry, params, kinds, a):
    """The entry told by the part each member plays in the step, so that it holds for whoever plays it next time."""
    out = []
    for kind, member in zip(kinds, entry[1]):
        out.append(next((p for p, k in params if k == kind and a[p] == member and p not in out), member))
    return entry[0], tuple(out)


class Memory:
    """Everything done so far, as rows a rule can go through, and the cases that follow from it.

    A step is told as seen from the members the question is about: whether it was made with them, or with others.
    """

    def __init__(self, engine):
        self.engine, self.moves = engine, [m.name for m in engine.system.moves if m.by]
        self.keys, self.sizes = list(engine.slot), dict(engine.system.sizes)
        self.params = {WAITED: (), **{m.name: m.params for m in engine.system.moves}}
        self.rows, self.seen = {}, {}
        self.several = any(n > 1 for n in self.sizes.values())

    def subject(self, entry):
        """The members an entry is about, where there is more than one of the kind."""
        return tuple((k, w) for k, w in zip(self.engine.system.store(entry[0]).index, entry[1]) if self.sizes[k] > 1)

    def row(self, name, a=None, subject=()):
        """One step: which move it was, or that EIC only waited. What a rule keeps in mind is built from these."""
        key = name, tuple(a.items()) if subject and a else (), subject
        if key not in self.rows:
            self.rows[key] = self._row(name, a, subject)
        return self.rows[key]

    def told(self, x, subject=()):
        """A step from the record as a row. One that was refused is a step in which nothing was done, not even waiting."""
        return self.row(NOTHING if x.get("refused") else x["move"], x["with"], subject)

    def _row(self, name, a, subject):
        there = {}
        for p, k in self.params.get(name, ()) if subject else ():
            there.setdefault(k, set()).add(a[p])
        mine = all(member in there[k] for k, member in subject if k in there)
        own = tuple(int(mine and name == m) for m in (*self.moves, WAITED))
        return own + tuple(int(not mine and name == m) for m in self.moves) if self.several else own

    def cases(self, seen, move, role, frame):
        """What a frame makes of everything seen: what was there to go on, and what has to be foreseen."""
        out = []
        for n, x in enumerate(seen):
            entry = placed(role, x["with"]) if x["move"] == move else None
            if entry in x["before"] and entry in x["after"]:
                said, came = x["said"].get(entry), plain(x["after"][entry])
                if frame.asks == WHETHER and len(said or ()) != 1:
                    continue
                described = plain(said[0]) if said else plain(x["before"][entry])
                given = self.given(move, x["with"], x["before"], role, frame.sees, described)
                if frame.sees == PAST:
                    who = self.subject(entry)
                    given["h"] = [list(self.told(y, who)) for y in seen[:n]]
                if frame.asks == WHETHER:
                    out.append((given, came == described))
                else:
                    out.append((given, came))
        return out

    def given(self, move, a, before, role, sees, described):
        given = {f"a_{p}": v for p, v in a.items() if self.many(p)}
        given |= {"e": plain(before[placed(role, a)]), "d": described}
        if sees == SIGHT:
            for i, r in enumerate(self.sights(move)):
                k = placed(r, a)
                if k in before and r != role and k != placed(role, a):
                    given[f"v{i}"] = plain(before[k])
        return given

    def sights(self, move):
        """The entries a step can be told by: those its own members have a part in, then the rest where there is one of each."""
        if move not in self.seen:
            self.seen[move] = self._sights(move)
        return self.seen[move]

    def _sights(self, move):
        params, out = self.params[move], []
        for s in self.engine.system.stores:
            out += [(s.name, where) for where in product(*([p for p, k in params if k == kind] for kind in s.index))]
        named = {r[0] for r in out}
        return out + [k for k in self.keys if k[0] not in named and all(self.sizes[i] == 1 for i in self.engine.system.store(k[0]).index)]

    def many(self, param):
        return any(q == param and self.sizes[k] > 1 for m in self.engine.system.moves for q, k in m.params)


ITSELF, SIGHT, PAST = "the record itself", "everything in sight", "what happened before"
WHETHER, VALUE = "whether the description comes true", "what it will be"
WAITED = "(waited)"
NOTHING = "(refused)"


@dataclass(frozen=True)
class Frame:
    """One way to pose the question. When it leads nowhere, the question is posed another way, and it is said why."""
    sees: str
    asks: str

    def __str__(self):
        return f"foresee {self.asks} from {self.sees}"


FRAMES = tuple(Frame(sees, asks) for sees in (ITSELF, SIGHT, PAST) for asks in (WHETHER, VALUE))


def learn(memory, seen, move, entry, control, wrong=(), known=(), note=None, most=None):
    """A rule for what `move` does to `entry` that fits everything seen; or None.

    `wrong` are rules a later result refuted, `known` are ways of keeping something in mind that served before, and
    `note(old, new, why)` is told each time the question itself is posed anew. `most` limits the effort for each way of posing it.
    """
    kind, last, why = memory.engine.system.store(entry[0]), None, ""
    for frame in FRAMES:
        if note and last:
            note(last, frame, why)
        last = frame
        cases = memory.cases(seen, move, entry, frame)
        other = _otherwise(memory, seen, move, entry) if frame.asks == WHETHER else None
        if frame.asks == WHETHER and other is None:
            why = "when the description fails, no one thing happens instead"
            continue
        cases = telling(cases, other) if other else cases
        results = [repr(o) for _, o in cases]
        if len(cases) < LEAST:
            return None                          # nothing wrong with the question yet: there is too little to go on
        if len(set(results)) < 2 or min(results.count(r) for r in set(results)) < 2:
            why = "too few cases that differ when it is asked this way"
            continue
        if _contradict(cases):
            why = "the same in every way this looks at, and a different result"
            continue
        part = control.part(0.35)
        part.effort = min(part.effort, most or part.effort)
        made = make(cases, part, deepest=4 if frame.sees != PAST else 5, known=known)
        control.spend(part.spent)
        rules = [f"(d if {t} else {other})" if other else t for t in made.fits]
        rules = [t for t in rules if t not in wrong]
        if rules:
            text, hidden = unfolded(rules[0])
            return Law(move, entry, text, tuple(sorted({n for given, _ in cases for n in given})), frame.sees, hidden, tuple(rules[1:]), made.held_back,
                       source=rules[0], value=kind.value, refusal=refusals(seen, move, entry))
        why = made.why if not made.fits else "every rule found this way was refuted later"
    return None


def _otherwise(memory, seen, move, entry):
    """What happens to the entry when the description does not come true: nothing, or always the same."""
    steps = [(placed(entry, x["with"]), x) for x in seen if x["move"] == move]
    came = [(plain(x["before"][k]), plain(x["after"][k])) for k, x in steps if k in x["before"]
            and k in x["after"] and len(x["said"].get(k) or ()) == 1 and x["after"][k] != x["said"][k][0]]
    if all(a == b for a, b in came):
        return "e"
    return repr(came[0][1]) if len({b for _, b in came}) == 1 else None


def refusals(seen, move, role):
    """Whether the move was refused each time the entry did not become what the description says."""
    odd = [x for x in seen if x["move"] == move and (k := placed(role, x["with"])) in x["after"] and x["after"][k] not in x["said"].get(k, ())]
    return bool(odd) and all(x.get("refused") for x in odd)


def telling(cases, other):
    """Without the cases where it makes no difference: what the description says and what happens instead are the same there."""
    return [(g, o) for g, o in cases if g["d"] != (g["e"] if other == "e" else ast.literal_eval(other))]


def _contradict(cases):
    told = {}
    return any(told.setdefault(repr(sorted(i.items())), o) != o for i, o in cases)


def unfolded(text):
    """The rule with every pass over the past replaced by a value kept up to date, and how each of those is kept."""
    hidden = []

    class Out(ast.NodeTransformer):
        def visit_Call(self, n):
            if isinstance(n.func, ast.Name) and n.func.id == "fold":
                one = (ast.unparse(n.args[0].body), ast.unparse(n.args[1]))
                if one not in hidden:
                    hidden.append(one)
                return ast.Name(f"f{hidden.index(one)}")
            return self.generic_visit(n)
    return ast.unparse(Out().visit(ast.parse(text, mode="eval")).body), tuple(hidden)


class Foresight:
    """The rules in use, and the hidden values they keep, as an extension of every situation."""

    def __init__(self, memory, laws=()):
        self.memory, self.laws = memory, list(laws)
        self.hidden, self.keeps = [], []                 # (how it is kept, the members it is kept for)
        for law in self.laws:
            kinds = memory.engine.system.store(law.entry[0]).index
            for where in product(*(range(memory.sizes[k]) if isinstance(w, str) else (w,) for w, k in zip(law.entry[1], kinds))):
                for h in law.hidden:
                    one = (h, memory.subject((law.entry[0], where)))
                    if one not in self.hidden:
                        self.hidden.append(one)
                        self.keeps.append(runner(h[0], ["s", "x", "p"]))
        self.at = {one: i for i, one in enumerate(self.hidden)}
        waited = len(memory.moves)                       # its place in a row
        self.timed = any(w.move == WAITED for w in self.laws) or any(f"x[{waited}]" in body for (body, _), _ in self.hidden)
        self.needs_last = any("p[" in body for (body, _), _ in self.hidden)
        self.rules = {}
        for law in self.laws:
            names = [*(n for n in law.names if n != "h"), *(f"f{i}" for i in range(len(law.hidden)))]
            self.rules.setdefault(law.move, []).append((law, runner(law.text, names)))

    def tail(self, seen):
        """The hidden values after everything done so far."""
        steps = [(NOTHING if x.get("refused") else x["move"], tuple(sorted(x["with"].items()))) for x in seen]
        out = tuple(fold(k, ast.literal_eval(start), [self.memory.row(m, dict(a), who) for m, a in steps])
                    for k, ((_, start), who) in zip(self.keeps, self.hidden))
        return (*out, steps[-1] if steps else None) if self.needs_last else out

    def after(self, m, a, s, t, width):
        """What a step really leads to: `t` is what the description says it leads to from `s`."""
        slot, tail = self.memory.engine.slot, s[width:]
        t = list(t[:width])
        for law, rule in self.rules.get(m.name, ()):
            before, entry = {k: s[i] for k, i in slot.items()}, placed(law.entry, a)
            who = self.memory.subject(entry)
            given = self.memory.given(m.name, a, before, law.entry, law.level, plain(t[slot[entry]]))
            given |= {f"f{i}": tail[self.at[h, who]] for i, h in enumerate(law.hidden)}
            try:
                v = rule(**given)
            except (OverflowError, TypeError, IndexError):
                continue
            t[slot[entry]] = bool(v) if law.value == "bool" else None if v == -1 and not _number(law) else v
        if self.hidden:
            now = (m.name, tuple(sorted(a.items())))
            last = tail[-1] if self.needs_last and tail[-1] is not None else now
            new = []
            for k, v, (_, who) in zip(self.keeps, tail, self.hidden):
                new.append(k(v, self.memory.row(m.name, a, who), self.memory.row(last[0], dict(last[1]), who)))
            tail = (*new, now) if self.needs_last else new
        return tuple(t) + tuple(tail)


def _number(law):
    return ".." in law.value


def together(law, cases):
    """Pairs of things that decide the result only jointly: there is a case where changing either alone does nothing and
    changing both does. Found by asking the rule, over the values that have been seen."""
    names = [n for n in law.names if n != "h"] + [f"f{i}" for i in range(len(law.hidden))]
    rule, out = runner(law.text, names), set()
    at = [{n: c[n] for n in names if n in c} for c in cases][:40]
    for a, b in combinations(names, 2):
        for here in at:
            for there in at:
                if a not in here or b not in here or here[a] == there[a] or here[b] == there[b]:
                    continue
                try:
                    base = rule(**here)
                    if rule(**{**here, a: there[a]}) == base == rule(**{**here, b: there[b]}) != rule(**{**here, a: there[a], b: there[b]}):
                        out.add((a, b))
                except (OverflowError, TypeError, IndexError):
                    continue
    return sorted(out)
