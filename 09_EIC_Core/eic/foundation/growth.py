"""Give a system an ability its description does not contain.

When a limit is broken, find the move that broke it and ask whether the one making it could have known. If two
situations look the same to that member and only one of them is safe, no rule over what is already recorded can tell
them apart: a distinction is missing and has to be made. When a purpose is lost, work backwards from what it needs.
Each change is one step of the shared loop, and every failure found is kept and tried against later candidates.
"""
import ast
import random
import re
from collections import Counter
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product

from .explore import MAKE, Engine, TooLarge, passes
from .loop import Step
from .rules import holds
from .split import pieces
from .systems import BOOL, FIXED, NUMBER, Move, Purpose, Store, System, Unfit, reference, references, seen, sketch, top, tree


@dataclass(frozen=True)
class Edit:
    """One change to a system. Kept as data so that it can be explained, generalised and undone."""
    do: str                      # "store", "need", "set", "move", "kind", "join" or "act"
    move: str = ""
    what: str = ""               # the formula needed, or the entry set
    to: str = ""                 # the value it is set to
    item: object = None          # the new Store or Move

    def apply(self, system, change=replace):
        """change: how the new system is put together; `sketch` leaves out the check."""
        if self.do == "store":
            return change(system, stores=system.stores + (self.item,), made=system.made + (self.item.name,))
        if self.do == "move":
            return change(system, moves=system.moves + (self.item,), made=system.made + (self.item.name,))
        if self.do == "kind":         # a new sort of member, of which there is one
            return change(system, sizes=system.sizes + ((self.what, 1),), made=system.made + (self.what,))
        m = system.move(self.move)
        if self.do == "join":         # the move is now made together with another member
            if not m.open or len(m.by) > 2:
                raise Unfit(f"{m.name} cannot be shared with {self.to}")
            new = replace(m, params=m.params + ((self.what, self.to),), by=m.by + (self.what,))
        elif self.do == "act":        # someone the move was only about now takes part in it
            if not m.open or self.what in m.by or len(m.by) > 2:
                raise Unfit(f"{self.what} cannot take part in {m.name}")
            new = replace(m, by=m.by + (self.what,))
        elif self.do == "need":
            if not m.open or self.what in m.needs:
                raise Unfit(f"{m.name} cannot take that condition")
            new = replace(m, needs=m.needs + (self.what,))
        else:
            if self.what in dict(m.sets):
                raise Unfit(f"{m.name} already sets {self.what}")
            new = replace(m, sets=m.sets + ((self.what, self.to),))
        return change(system, moves=tuple(new if x is m else x for x in system.moves))

    def licence(self, system):
        """The BCSO relation this change claims, and whether UBSRL lets the claim stand in this system."""
        if self.do == "store":
            s = self.item
            return ("BCSOR:006", dict(state_time=True, state_owner=s.held == FIXED or 0 <= s.held < len(s.index)))
        if self.do == "kind":
            return ("BCSOR:001", dict(boundary=True, membership=True))
        if self.do in ("join", "act"):
            return ("BCSOR:003", dict(participant_role=self.to in dict(system.sizes)))
        if self.do == "need":
            m = system.move(self.move)
            return ("BCSOR:010", dict(sensor_channel=all(seen(system, m, *r) for r in references(tree(self.what)))))
        if self.do == "set":
            name, where = reference(tree(self.what))
            m = system.move(self.move)
            return ("BCSOR:013", dict(effector_interface=system.store(name).held != FIXED and seen(system, m, name, where)))
        if len(self.item.by) > 1:
            return ("BCSOR:058", dict(recipient=True, handoff=bool(self.item.sets)))
        return ("BCSOR:054", dict(actor=bool(self.item.by)))

    def __str__(self):
        if self.do == "store":
            s = self.item
            who = "agreed in advance" if s.held == FIXED else f"held by each {s.index[s.held]}"
            kind = "yes or no" if s.value == BOOL else s.value if s.sort == NUMBER else f"a {s.value}"
            return f"record {s.name} for every {' and '.join(s.index)}: {kind}, {who}, starts {s.start}" + (", a clock that runs " + s.runs if s.runs else "")
        if self.do == "move":
            return f"new move {self.item.name} by {' and '.join(self.item.by)}: " + \
                "; ".join(f"{a} becomes {b}" for a, b in self.item.sets)
        if self.do == "kind":
            return f"add one member of a new kind, {self.what}"
        if self.do == "join":
            return f"{self.move} is made together with a {self.to}, so they must be in reach of each other"
        if self.do == "act":
            return f"{self.move} is made together with the {self.to} it is about, so they must be in reach of each other"
        return f"{self.move} needs {self.what}" if self.do == "need" else f"{self.move} sets {self.what} to {self.to}"


@dataclass(frozen=True)
class Design:
    system: System
    edits: tuple = ()
    engine: object = None
    owed: int = 0                 # changes in a row that have not paid off yet
    origin: tuple = ()            # for each edit, where it came from: "built here" or the name of a kept method

    def __post_init__(self):
        if self.engine is None:
            object.__setattr__(self, "engine", Engine(self.system))


@dataclass(frozen=True)
class Picture:
    broken: object            # a Broken, or None
    lost: tuple               # (purpose, where) pairs
    engine: object = None     # the size of the system the limit was broken at


@dataclass(frozen=True)
class Problem:
    kind: str                 # "limit" or "purpose"
    what: object
    blind: bool = False       # the one who acted could not have known

    def __str__(self):
        if isinstance(self.what, str):
            return self.what
        if self.kind == "purpose":
            return f"{self.what[0]} can no longer happen for {dict(self.what[1])}"
        if getattr(self.what, "dead", False):
            return f"{self.what.limit} becomes impossible after {[s[0] for s in self.what.steps]}"
        return f"{self.what.limit} is broken by {[s[0] for s in self.what.steps]}" + \
            (", and the one who acted could not have known" if self.blind else "")


MOST_UNFINISHED, ALIKE = 60, 2


class Growth:
    """The loop's words for redesigning a system."""
    lasting = False

    def __init__(self, library=None, look=True, mend=1.0, lost=3.0, seed=0, patience=0):
        self.failures = []          # every way of breaking a limit found so far
        self.library, self.look = library, look
        self.mend, self.weight = mend, lost         # what mending an added part costs, and what a lost purpose weighs
        self.rng = random.Random(seed) if seed else None
        self.met = set()
        self.kept = Counter()       # unfinished designs kept so far, by what they changed about what can happen
        self.patience = patience    # how many changes in a row may wait for others before they pay off
        self.tried = Counter()

    # ---- current state and underlying problem

    def picture(self, design, control):
        control.spend(2)
        try:
            lost = self._lost(design)
            engine, broken = self._known(design)
            if broken is None:
                engine = design.engine
                broken = engine.breach()
            for sizes in wider(design.system) if not broken and not lost else ():
                engine = Engine(replace(design.system, sizes=sizes))      # a rule can hold for two and fail for three
                broken, lost = engine.breach(), tuple(engine.lost())
                if broken or lost:
                    break
        except TooLarge:
            apart = self._in_pieces(design)
            if apart is None:
                return Picture("too many situations to check", ())
            engine, broken, lost = apart
        if broken and broken.steps:
            failure = (tuple(x for x in engine.system.sizes if x[0] not in design.system.made), broken)
            if failure not in self.failures:
                self.failures.append(failure)
        return Picture(broken, lost, engine)

    @staticmethod
    def _in_pieces(design):
        """What is wrong with a system too large to follow whole, from following each part that has nothing to do with the
        rest: (engine, broken, lost), or None when that is too much as well."""
        parts, lost, engine = pieces(design.system), (), design.engine
        if len(parts) < 2:
            return None
        try:
            for part in parts:
                for sizes in (part.sizes, *wider(part)):
                    engine = Engine(replace(part, sizes=sizes))
                    broken, lost = engine.breach(), tuple(engine.lost())
                    if broken or lost:
                        return engine, broken, lost
        except TooLarge:
            return None
        return engine, None, ()

    @staticmethod
    def _lost(design):
        if design.engine.gone is None:
            design.engine.gone = tuple(design.engine.lost())
        return design.engine.gone

    def problem(self, design, picture):
        if picture.broken:
            blind = not isinstance(picture.broken, str) and self.blind(picture.engine, picture.broken)
            return Problem("limit", picture.broken, blind)
        return Problem("purpose", picture.lost[0]) if picture.lost else None

    def blind(self, e, broken):
        """Whether some safe situation looks the same, to the one who acted, as the one where acting broke the limit."""
        steps = [(m.name, tuple(a.items())) for m, a in e.calls]
        at = steps.index(broken.steps[-1]) if broken.steps else None
        if at is None or not e.calls[at][0].by or broken.dead:
            return True
        s = e.start
        for step in broken.steps[:-1]:
            s = dict(e.after(s))[steps.index(step)]
        view = e.view(s, *e.calls[at])
        try:
            there = e.within()
        except TooLarge:
            return True                     # not looked at to the end, so it cannot be said that they could have known
        for t in there:
            if e.broken(t) < 0 and e.view(t, *e.calls[at]) == view:
                then = dict(e.after(t)).get(at)
                if then is not None and e.broken(then) < 0:
                    return True
        return False

    @staticmethod
    def _fails(design, there, broken):
        """The engine in which this design still goes wrong in a way seen before, at the size it was seen at; or None."""
        if not passes(design.system, broken.steps):
            return None
        old, added = dict(there.sizes), [x for x in design.system.sizes if x[0] in design.system.made]
        sizes = tuple((k, old.get(k, n)) for k, n in design.system.sizes if (k, n) not in added) + tuple(added)
        engine = design.engine if sizes == design.system.sizes else Engine(replace(design.system, sizes=sizes))
        return engine if engine.replay(broken.steps, (broken.limit, broken.where) if broken.dead else None) else None

    def _known(self, design):
        """The first way of going wrong already known that this design still has. It saves following the whole system."""
        for i, (sizes, broken) in enumerate(self.failures):
            engine = self._fails(design, replace(design.system, sizes=sizes + tuple(
                x for x in design.system.sizes if x[0] in design.system.made)), broken)
            if engine:
                self.failures.insert(0, self.failures.pop(i))
                steps = tuple((n, tuple(engine_params(design.system, n, a))) for n, a in broken.steps)
                return engine, replace(broken, steps=steps)
        return None, None

    # ---- routes

    def routes(self, design, picture, problem):
        if isinstance(problem.what, str):
            return
        for step in self._all(design, picture, problem):
            yield step

    def _all(self, design, picture, problem):
        if self.library:
            for says, edits, cost in self.library.fits(design, problem):
                yield replace(_step(says, cost, edits), expects=says)
        if problem.kind == "limit":
            yield from self._block(design, problem)
        if problem.kind == "purpose" or problem.what.dead:
            yield from self._enable(design, picture, problem)

    def _block(self, design, problem):
        """Changes that could stop the failure: a condition, a record kept up to date, or a new distinction."""
        system, steps = design.system, problem.what.steps
        for name in dict.fromkeys(s[0] for s in reversed(steps)):
            m, last = system.move(name), name == steps[-1][0]
            if not m.by:
                continue
            for s in system.stores:
                ours = s.name in system.made
                price = self.mend if ours and name in system.made else 1 if ours else 3 if last and problem.blind and self.look else 2
                if m.open:
                    for atom in atoms(system, m, s):
                        edits = (Edit("need", name, atom),)
                        yield replace(_step("", price + length(atom), edits), mends=ours and name in system.made)
                if ours and s.held != FIXED:
                    for what in entries(system, m, s):
                        for to in values(system, m, s, what):
                            yield replace(_step("", (self.mend if name in system.made else 2) + length(to),
                                                (Edit("set", name, what, to),)), mends=name in system.made)
            if m.open and name not in system.made and (problem.blind or not self.look):
                for edits in concepts(system, m):
                    try:
                        grown = build(system, edits, sketch)          # checked when the change is really tried
                    except Unfit:
                        continue
                    new = grown.stores[-1]
                    for atom in atoms(grown, grown.move(name), new):
                        if new.value == BOOL and atom.startswith("not "):
                            continue               # the opposite record with the opposite start says the same
                        price, made = (3 if last else 4) + len(edits) + length(atom), (*edits, Edit("need", name, atom))
                        yield _step("", price, made)
                        if new.held == FIXED:
                            continue
                        entry = atom.split("]")[0] + "]"           # and the move may leave its own trace in the record
                        for to in values(grown, grown.move(name), new, entry):
                            more = (*made, Edit("set", name, entry, to))
                            yield _step("", price + 1 + length(to), more)

    @staticmethod
    def _useless(system, edits, broken):
        """Run on the very failure it is for: a condition that lets all of it happen again cannot be what stops it."""
        return not broken.dead and all(e.do in ("store", "need") for e in edits) and passes(system, broken.steps)

    def _enable(self, design, picture, problem):
        """Work backwards from the purpose: which condition stands in the way, and what could bring it about?"""
        system = design.system
        dead = problem.kind == "limit"
        name, where = (problem.what.limit, problem.what.where) if dead else problem.what
        e = picture.engine or design.engine
        if name.startswith(MAKE):
            stuck = self._blockers(e, aim=name[len(MAKE):])
            purpose = Purpose(name, (), (), "")
        else:
            purpose = next(p for p in system.purposes if p.name == name)
            stuck = self._blockers(e, purpose, dict(where), problem.what.steps if dead else ())
        for m, atom in stuck:
            for name, where, to in wanted(atom):
                s = system.store(name)
                if name not in system.made or s.held == FIXED:
                    continue
                used = {n.id for n in ast.walk(tree(to)) if isinstance(n, ast.Name) and n.id in m.kinds}
                params = {w: m.kinds[w] for w in (*where, *sorted(used - {*where}))}
                holder, what = where[s.held], f"{name}[{','.join(where)}]"
                fresh = f"move{sum(x.startswith('move') for x in system.made) + 1}"
                yield _step("", 2, (Edit("move", item=Move(fresh, tuple(params.items()), (holder,), (), ((what, to),))),))
                if purpose.alone is None:
                    for kind, _ in system.sizes:            # or together with one more member, of any kind
                        both = {"w": kind, **{k: v for k, v in params.items() if k != "w"}}
                        if "w" not in params:
                            yield _step("", 3, (Edit("move", item=Move(fresh, tuple(both.items()), ("w", holder), (),
                                                                       ((what, to),))),))
                for x in system.moves:
                    if x is not m and x.by:
                        for entry in entries(system, x, s):
                            for value in values(system, x, s, entry):
                                yield _step("", 2 + length(value), (Edit("set", x.name, entry, value),))
                        if s.index[s.held] not in {x.kinds[p] for p in x.by} and x.open:
                            yield from self._shared(system, x, s)

    @staticmethod
    def _shared(system, move, store):
        """The move made together with the one who holds this record, so that it can change it."""
        joined = Edit("join", move.name, joiner(move), store.index[store.held])
        try:
            m = joined.apply(system).move(move.name)
        except Unfit:
            return
        for entry in entries(system, m, store):
            for value in values(joined.apply(system), m, store, entry):
                yield _step("", 3 + length(value), (joined, Edit("set", move.name, entry, value)))

    @staticmethod
    def _blockers(e, purpose=None, each=(), steps=(), aim=None):
        """The conditions that stop the moves which could bring the purpose about, or that stop one move itself."""
        alone, found, aims = None, {}, {name for name, _ in references(tree(purpose.reach))} if purpose else {None}
        kinds = dict(purpose.each + purpose.some) if purpose else {}
        if purpose and purpose.alone is not None:       # any one of the possible members will do, so look at the first
            here = {**{n: 0 for n, _ in purpose.some}, **each}
            alone = {(kinds[x], here[x]) for x in purpose.alone}
        reached, looked = e.within(alone, after=steps), set()
        while aims:                         # what stands in the way, and then what stands in the way of that
            looked |= aims
            further = set()
            for m, a in e.calls:
                if not m.counted or not (m.name == aim if aims == {None} else
                                         aims & {reference(tree(t))[0] for t, _ in m.sets}):
                    continue
                if alone is not None and not {(m.kinds[p], a[p]) for p in m.by} <= alone:
                    continue
                tests = [(f, e.test(f, a)) for f in m.needs]
                fewest = min(([f for f, t in tests if not t(s)] for s in reached), key=len, default=[])
                for f in fewest:
                    found[m.name, f] = (m, f)
                    further |= {name for name, _ in references(tree(f))}
            aims = further - looked
        return found.values()

    # ---- taking a step

    def act(self, design, step, picture, problem):
        system, edits = design.system, design.edits
        mark = (frozenset(edits + step.do), problem.kind)
        if mark in self.met:                # the same changes in another order
            return None
        self.met.add(mark)
        self.tried.update(map(sort_of, step.do))
        try:
            for e in step.do:
                if not holds(*e.licence(system)):
                    return None
                system, edits = e.apply(system), edits + (e,)
        except Unfit:
            return None
        if problem.kind == "limit" and self._useless(system, step.do, problem.what):
            return None
        new = Design(system, edits, origin=design.origin + (step.expects or "built here",) * len(step.do))
        if problem.kind == "limit" and self._fails(new, picture.engine.system, problem.what):
            return self._unfinished(design, new, problem)        # it leaves the failure it was meant to stop
        try:
            lost = {x[0] for x in self._lost(new)}
        except TooLarge:
            return None
        if problem.kind == "purpose" and (problem.what[0] in lost or not lost <= {x[0] for x in picture.lost}):
            return self._unfinished(design, new, problem)        # not back yet, or paid for with another purpose
        return new

    def _unfinished(self, design, new, problem):
        """A change that does not pay off by itself, kept in private when it opens something that was not possible before.

        Only so many are kept, spread over designs that behave differently, and only so many in a row. Nothing
        unfinished is ever an answer: an answer has passed every check there is.
        """
        if not self.patience or design.owed >= self.patience or sum(self.kept.values()) >= MOST_UNFINISHED:
            return None
        try:
            before, after = self._ways(design), self._ways(new)
        except TooLarge:
            return None
        if after[0] <= before[0] and after[1] <= before[1]:
            return None                     # it opened nothing
        behaviour = (str(problem), after)
        if self.kept[behaviour] >= ALIKE:
            return None
        self.kept[behaviour] += 1
        return replace(new, owed=design.owed + 1)

    @staticmethod
    def _ways(design):
        """What can happen in a design, told in the owner's own records, and how many situations it tells apart."""
        e, made = design.engine, set(design.system.made)
        ours = [i for (name, _), i in e.slot.items() if name not in made]
        there = e.within(most=4000)
        return frozenset(tuple(s[i] for i in ours) for s in there), len(there)

    def tie(self, n):
        """Which of two equally good steps comes first: the older one, or for a seeded search a drawn one."""
        return self.rng.random() if self.rng else n

    def key(self, design):
        return frozenset(design.edits)

    @staticmethod
    def told(step):
        return told(step)

    def hope(self, picture):
        """How far this still looks from the end."""
        if isinstance(picture.broken, str):
            return 1000
        shut = picture.broken and picture.broken.dead and not picture.broken.steps      # out of reach from the start
        return self.weight * (len(picture.lost) + bool(shut))

    def distance(self, picture):
        return 3 * bool(picture.broken) + len(picture.lost)


@lru_cache(maxsize=65536)
def sort_of(e):
    """A change with every name taken out, so that what was learned about it holds for other subjects."""
    def bare_words(text):
        return re.sub(r"\b\d+\b", "n", re.sub(r"\b(?!and\b|or\b|not\b|None\b|True\b|False\b)[A-Za-z_]\w*\b", "x",
                      re.sub(r"\w+\[[^\]]*\]", "entry", text))).replace("entry", "e")
    if e.do == "store":
        s = e.item
        start = str(s.start).split(":")[0] if not isinstance(s.start, int) else "n"
        return f"store {s.sort if s.sort in (BOOL, NUMBER) else 'member'} {s.held if isinstance(s.held, str) else 'held'} {start} {len(s.index)}" + (" runs " + s.runs if s.runs else "")
    if e.do == "move":
        return f"move {len(e.item.by)} " + ";".join(bare_words(b) for _, b in e.item.sets)
    return e.do + (" " + bare_words(e.what if e.do == "need" else e.to) if e.do in ("need", "set") else "")


def engine_params(system, move, a):
    """The members of a step as this design's own version of the move names them."""
    a = dict(a)
    return [(p, 0 if k in system.made else a.get(p, 0)) for p, k in system.move(move).params]


def _step(says, cost, edits):
    return Step(says, cost, edits)


def told(step):
    """A step in words. Most steps are never taken, so the words are only made when they are asked for."""
    return step.says or "; ".join(map(str, step.do))


# ---- the small language changes are written in

def entries(system, move, store):
    """Every entry of a store that the ones making this move can see and name."""
    kinds = move.kinds
    out = []
    for where in product(*([p for p, k in kinds.items() if k == kind] for kind in store.index)):
        if seen(system, move, store.name, where):
            out.append(f"{store.name}[{','.join(where)}]")
    return out


# What the language can say and the search leaves out on purpose. Everything else of up to two terms is tried.
LEFT_OUT = {
    "and, or inside one condition": "a move takes several conditions, and a second move with other conditions says the rest",
    "arithmetic on more than two entries": "too many to try; a record that is kept up to date can hold the sum",
    "comparing a yes or no with another": "said by two moves with one condition each",
}


def terms(system, move, sort, value):
    """Everything of one type that the ones making a move can see or name: params first, then entries."""
    if sort != NUMBER:
        yield from [p for p, k in move.params if k == value]
    for s in system.stores:
        if s.sort == sort:
            yield from entries(system, move, s)


def atoms(system, move, store):
    """Conditions on what this record holds, simplest first."""
    for ref in entries(system, move, store):
        if store.value == BOOL:
            yield from (ref, f"not {ref}")
        elif store.sort == NUMBER:
            for n in range(1, top(store.value) + 1):
                yield from (f"{ref} < {n}", f"{ref} >= {n}")
            yield from (f"{ref} {sign} {other}" for other in terms(system, move, NUMBER, None) if other != ref
                        for sign in ("<", "<=", ">", ">=", "==", "!="))
            for n in range(1, top(store.value) + 1):
                yield from (f"{ref} + {other} {sign}" for other in terms(system, move, NUMBER, None) if other > ref
                            for sign in (f"< {n + 1}", f">= {n}"))
        else:
            yield from (f"{ref} == None", f"{ref} != None")
            for other in terms(system, move, store.sort, store.value):
                if other != ref:
                    yield from (f"{ref} == {other}", f"{ref} != {other}")


def length(formula):
    """How many entries beyond the first a formula reads, which is what makes it a less likely guess."""
    return max(0, formula.count("[") - 1)


def values(system, move, store, entry):
    """What an entry can be set to, simplest first."""
    others = [t for t in terms(system, move, store.sort, store.value) if t != entry]
    if store.value == BOOL:
        return ["True", "False"]
    if store.sort == NUMBER:
        return ["0", f"{entry} + 1", f"{entry} - 1", *others, *(f"{entry} {sign} {t}" for t in others for sign in "+-")]
    return ["None", *others]


def concepts(system, move):
    """New records that would let the one making this move know something it cannot know now.

    Any member can be the one that keeps the record: one who makes the move, one of another kind, or a kind that does
    not exist yet. If the keeper is not already part of the move, it has to take part in it.
    """
    here = list(dict.fromkeys(k for _, k in move.params))
    amounts = sorted({s.value for s in system.stores if s.sort == NUMBER})       # counting is of use where things are counted
    clocks = sorted({(s.value, runs) for s in system.stores if s.runs for runs in ("up", "down")})       # and timing where time counts
    actors = {move.kinds[p] for p in move.by}
    name = f"mark{sum(x.startswith('mark') for x in system.made) + 1}"
    fresh = f"kind{sum(x.startswith('kind') for x in system.made) + 1}"
    for size in (1, 2):
        for index in product([k for k, _ in system.sizes] + [fresh], repeat=size):
            if len(set(index)) < size:
                continue
            away = [k for k in index if k not in here]           # at most one stranger, and it is the keeper
            if len(away) > 1 or away and size == 1 and away[0] == fresh:
                continue
            holders = [index.index(away[0])] if away else [FIXED, *range(size)]
            for held in holders:
                for value, runs in [(v, "") for v in [BOOL] + [k for k in here if k not in index] + amounts] + clocks * (held != FIXED):
                    asked = () if away or held == FIXED or index[held] in actors else next(
                        (Edit("act", move.name, p, k),) for p, k in move.params if k == index[held])
                    starts = [f"at:{i}" for i in range(size)] + ["all", "empty"] if value == BOOL else [0, top(value)] if runs else list(range(top(value) + 1)) if value in amounts \
                        else ["first", "empty"]
                    for start in starts:
                        if held == FIXED and start in ("all", "empty"):
                            continue               # the same for everyone and for good: it tells nobody anything
                        edits = (Edit("store", item=Store(name, index, value, held, start, runs)),) + asked
                        if away:
                            edits += (Edit("join", move.name, joiner(move), away[0]),)
                        if fresh in index:
                            edits = (Edit("kind", what=fresh),) + edits
                        yield edits


def joiner(move):
    """A name for one more member of a move."""
    return next(n for n in ("w", "w2", "w3", "w4") if n not in move.kinds)


def wanted(formula):
    """The changes to one entry that would bring a blocking condition nearer to being true."""
    node = tree(formula)
    if isinstance(node, ast.Subscript):
        yield (*reference(node), "True")
    elif isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Subscript):
        yield (*reference(node.operand), "False")
    elif isinstance(node, ast.Compare):
        left, right, sign = node.left, node.comparators[0], type(node.ops[0])
        if sign is ast.Eq:
            for here, there in ((left, right), (right, left)):
                if isinstance(here, ast.Subscript):
                    yield (*reference(here), ast.unparse(there))
        elif sign is not ast.NotEq:
            for side, up in ((left, sign in (ast.Gt, ast.GtE)), (right, sign in (ast.Lt, ast.LtE))):
                for n in ast.walk(side):
                    if isinstance(n, ast.Subscript):
                        yield (*reference(n), f"{ast.unparse(n)} {'+' if up else '-'} 1")


def trim(design, control):
    """Take out every change the result does not need. What is left fails without any one of its parts."""
    edits, start = list(design.edits), bare(design)
    for e in list(reversed(design.edits)):
        rest = [x for x in edits if x is not e]
        control.spend()
        if works(start, rest):
            edits = rest
    came = dict(zip(map(id, design.edits), design.origin))
    return Design(build(start, edits), tuple(edits), origin=tuple(came.get(id(e), "built here") for e in edits))


def careful(system):
    """The system with what it could already do written down as purposes, so that a repair does not quietly take it away:
    every move someone can make stays of use, and what could always still happen goes on being so."""
    parts = pieces(system)
    if len(parts) > 1:                      # each by itself, which says the same and is far less to follow
        each = [careful(p) for p in parts]
        named = {p.name: p for x in each for p in x.purposes}
        return replace(system, purposes=tuple(named[p.name] for p in system.purposes), keep=tuple(m.name for m in system.moves if any(m.name in x.keep for x in each)))
    free = replace(system, limits=())
    e = Engine(free)
    try:
        used = {e.calls[i][0].name for s in e.within() for i, _ in e.after(s)}
    except TooLarge:                        # what it could do cannot be told, so only what was asked for is kept
        return system
    purposes = []
    for p in system.purposes:
        lasting = replace(p, always=True)
        if p.always or p.alone is None and Engine(replace(free, purposes=(lasting,))).breach() is None:
            p = lasting
        purposes.append(p)
    return replace(system, purposes=tuple(purposes), keep=tuple(m.name for m in system.moves if m.by and m.name in used))


def wider(system):
    """The same system with one more member of each kind in turn."""
    return [tuple((k, n + (k == more)) for k, n in system.sizes) for more, _ in system.sizes
            if more not in system.made and more not in system.exact]


def bare(design):
    made = set(design.system.made)
    moves = []
    for m in design.system.moves:
        if m.name not in made:
            needs = {e.what for e in design.edits if e.do == "need" and e.move == m.name}
            sets = {e.what for e in design.edits if e.do == "set" and e.move == m.name}
            joined = {e.what for e in design.edits if e.do == "join" and e.move == m.name}
            asked = {e.what for e in design.edits if e.do == "act" and e.move == m.name}
            moves.append(replace(m, params=tuple(p for p in m.params if p[0] not in joined),
                                 by=tuple(p for p in m.by if p not in joined | asked), needs=tuple(f for f in m.needs if f not in needs),
                                 sets=tuple(x for x in m.sets if x[0] not in sets)))
    return replace(design.system, moves=tuple(moves), made=(),
                   sizes=tuple(x for x in design.system.sizes if x[0] not in made),
                   stores=tuple(s for s in design.system.stores if s.name not in made))


def build(system, edits, change=replace):
    for e in edits:
        system = e.apply(system, change)
    return system


def works(start, edits):
    """Whether the system with these changes keeps every limit and purpose, at its own size and with one more of each."""
    try:
        system = build(start, edits)
        return all(e.breach() is None and not e.lost() for e in (
            Engine(replace(system, sizes=sizes)) for sizes in (system.sizes, *wider(system))))
    except (Unfit, TooLarge):
        return False
