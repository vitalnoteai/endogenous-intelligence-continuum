"""Give a system an ability its description does not contain.

When a limit is broken, find the move that broke it and ask whether the one making it could have known. If two
situations look the same to that member and only one of them is safe, no rule over what is already recorded can tell
them apart: a distinction is missing and has to be made. When a purpose is lost, work backwards from what it needs.
Each change is one step of the shared loop, and every failure found is kept and tried against later candidates.
"""
import ast
from dataclasses import dataclass, replace
from itertools import product

from .explore import Engine, TooLarge, passes
from .loop import Step
from .rules import holds
from .systems import BOOL, FIXED, NUMBER, Move, Store, System, Unfit, reference, references, seen, top, tree


LOST = 3                 # what a lost purpose weighs against the cost of a change, chosen on the practice problems


@dataclass(frozen=True)
class Edit:
    """One change to a system. Kept as data so that it can be explained, generalised and undone."""
    do: str                      # "store", "need", "set", "move", "kind" or "join"
    move: str = ""
    what: str = ""               # the formula needed, or the entry set
    to: str = ""                 # the value it is set to
    item: object = None          # the new Store or Move

    def apply(self, system):
        if self.do == "store":
            return replace(system, stores=system.stores + (self.item,), made=system.made + (self.item.name,))
        if self.do == "move":
            return replace(system, moves=system.moves + (self.item,), made=system.made + (self.item.name,))
        if self.do == "kind":         # a new sort of member, of which there is one
            return replace(system, sizes=system.sizes + ((self.what, 1),), made=system.made + (self.what,))
        m = system.move(self.move)
        if self.do == "join":         # the move is now made together with another member
            if not m.open or len(m.by) > 2:
                raise Unfit(f"{m.name} cannot be shared with {self.to}")
            new = replace(m, params=m.params + ((self.what, self.to),), by=m.by + (self.what,))
        elif self.do == "need":
            if not m.open or self.what in m.needs:
                raise Unfit(f"{m.name} cannot take that condition")
            new = replace(m, needs=m.needs + (self.what,))
        else:
            if self.what in dict(m.sets):
                raise Unfit(f"{m.name} already sets {self.what}")
            new = replace(m, sets=m.sets + ((self.what, self.to),))
        return replace(system, moves=tuple(new if x is m else x for x in system.moves))

    def licence(self, system):
        """The BCSO relation this change claims, and whether UBSRL lets the claim stand in this system."""
        if self.do == "store":
            s = self.item
            return ("BCSOR:006", dict(state_time=True, state_owner=s.held == FIXED or 0 <= s.held < len(s.index)))
        if self.do == "kind":
            return ("BCSOR:001", dict(boundary=True, membership=True))
        if self.do == "join":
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
            return f"record {s.name} for every {' and '.join(s.index)}: {kind}, {who}, starts {s.start}"
        if self.do == "move":
            return f"new move {self.item.name} by {' and '.join(self.item.by)}: " + \
                "; ".join(f"{a} becomes {b}" for a, b in self.item.sets)
        if self.do == "kind":
            return f"add one member of a new kind, {self.what}"
        if self.do == "join":
            return f"{self.move} is made together with a {self.to}, so they must be in reach of each other"
        return f"{self.move} needs {self.what}" if self.do == "need" else f"{self.move} sets {self.what} to {self.to}"


@dataclass(frozen=True)
class Design:
    system: System
    edits: tuple = ()
    engine: object = None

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
        if self.kind == "purpose":
            return f"{self.what[0]} can no longer happen for {dict(self.what[1])}"
        if getattr(self.what, "dead", False):
            return f"{self.what.limit} becomes impossible after {[s[0] for s in self.what.steps]}"
        return f"{self.what.limit} is broken by {[s[0] for s in self.what.steps]}" + \
            (", and the one who acted could not have known" if self.blind else "")


class Growth:
    """The loop's words for redesigning a system."""
    lasting = False

    def __init__(self, library=None, look=True):
        self.failures = []          # every way of breaking a limit found so far
        self.library, self.look = library, look
        self.met = set()

    # ---- current state and underlying problem

    def picture(self, design, control):
        control.spend(2)
        try:
            engine, lost = design.engine, self._lost(design)
            broken = engine.breach()
            for sizes in wider(design.system) if not broken and not lost else ():
                engine = Engine(replace(design.system, sizes=sizes))      # a rule can hold for two and fail for three
                broken, lost = engine.breach(), tuple(engine.lost())
                if broken or lost:
                    break
        except TooLarge:
            return Picture("too many situations to check", ())
        if broken:
            sizes = tuple(x for x in engine.system.sizes if x[0] not in design.system.made)
            failure = (sizes, broken.steps, (broken.limit, broken.where) if broken.dead else None)
            if failure not in self.failures:
                self.failures.append(failure)
        return Picture(broken, lost, engine)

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
        for t in e.within():
            if e.broken(t) < 0 and e.view(t, *e.calls[at]) == view:
                then = dict(e.after(t)).get(at)
                if then is not None and e.broken(then) < 0:
                    return True
        return False

    # ---- routes

    def routes(self, design, picture, problem):
        if isinstance(problem.what, str):
            return
        if self.library:
            for says, edits, cost in self.library.fits(design, problem):
                yield _step(says, cost, edits)
        if problem.kind == "limit":
            yield from self._block(design, problem)
        if problem.kind == "purpose" or problem.what.dead:
            yield from self._enable(design, problem)

    def _block(self, design, problem):
        """Changes that could stop the failure: a condition, a record kept up to date, or a new distinction."""
        system, steps = design.system, problem.what.steps
        for name in dict.fromkeys(s[0] for s in reversed(steps)):
            m, last = system.move(name), name == steps[-1][0]
            if not m.by:
                continue
            for s in system.stores:
                ours = s.name in system.made
                price = 1 if ours else 3 if last and problem.blind and self.look else 2
                if m.open:
                    for atom in atoms(system, m, s):
                        yield _step("", price, (Edit("need", name, atom),))
                if ours and s.held != FIXED:
                    for what in entries(system, m, s):
                        for to in values(m, s, what):
                            yield _step("", 1 if name in system.made else 2, (Edit("set", name, what, to),))
            if m.open and name not in system.made and (problem.blind or not self.look):
                for edits in concepts(system, m):
                    grown = build(system, edits)
                    new = grown.stores[-1]
                    for atom in atoms(grown, grown.move(name), new):
                        if new.value == BOOL and atom.startswith("not "):
                            continue               # the opposite record with the opposite start says the same
                        yield _step("", (3 if last else 4) + len(edits), (*edits, Edit("need", name, atom)))

    def _enable(self, design, problem):
        """Work backwards from the purpose: which condition stands in the way, and what could bring it about?"""
        system = design.system
        dead = problem.kind == "limit"
        name, where = (problem.what.limit, problem.what.where) if dead else problem.what
        purpose = next(p for p in system.purposes if p.name == name)
        for m, atom in self._blockers(design, purpose, dict(where), problem.what.steps if dead else ()):
            for name, where, to in wanted(atom):
                s = system.store(name)
                if name not in system.made or s.held == FIXED:
                    continue
                params = {w: m.kinds[w] for w in where} | ({to: m.kinds[to]} if to in m.kinds else {})
                holder, what = where[s.held], f"{name}[{','.join(where)}]"
                to = to if to in m.kinds or to in ("True", "False") or to.isdigit() else what + to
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
                            for value in values(x, s, entry):
                                yield _step("", 2, (Edit("set", x.name, entry, value),))
                        if s.index[s.held] not in {x.kinds[p] for p in x.by} and x.open:
                            yield from self._shared(system, x, s)

    @staticmethod
    def _shared(system, move, store):
        """The move made together with the one who holds this record, so that it can change it."""
        joined = Edit("join", move.name, joiner(move), store.index[store.held])
        m = joined.apply(system).move(move.name)
        for entry in entries(system, m, store):
            for value in values(m, store, entry):
                yield _step("", 3, (joined, Edit("set", move.name, entry, value)))

    def _blockers(self, design, purpose, each, steps=()):
        """The conditions that stop the moves which could bring the purpose about."""
        e, system = design.engine, design.system
        aims = {name for name, _ in references(tree(purpose.reach))}
        alone, kinds, found = None, dict(purpose.each + purpose.some), {}
        if purpose.alone is not None:       # any one of the possible members will do, so look at the first
            here = {**{n: 0 for n, _ in purpose.some}, **each}
            alone = {(kinds[x], here[x]) for x in purpose.alone}
        reached, looked = e.within(alone, after=steps), set()
        while aims:                         # what stands in the way, and then what stands in the way of that
            looked |= aims
            further = set()
            for m, a in e.calls:
                if not m.by or not aims & {reference(tree(t))[0] for t, _ in m.sets}:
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
        try:
            for e in step.do:
                if not holds(*e.licence(system)):
                    return None
                system, edits = e.apply(system), edits + (e,)
        except Unfit:
            return None
        added = tuple(x for x in system.sizes if x[0] in system.made)
        for i, (sizes, steps, dead) in enumerate(self.failures):
            if not passes(system, steps):
                continue
            if Engine(replace(system, sizes=sizes + added)).replay(steps, dead):      # it breaks in a way already seen
                self.failures.insert(0, self.failures.pop(i))      # what catches one candidate often catches the next
                return None
        new = Design(system, edits)
        try:
            lost = {x[0] for x in self._lost(new)}
        except TooLarge:
            return None
        if problem.kind == "purpose" and (problem.what[0] in lost or not lost <= {x[0] for x in picture.lost}):
            return None                     # it does not bring this purpose back, or it pays for it with another one
        return new

    def key(self, design):
        return frozenset(design.edits)

    def hope(self, picture):
        """How far this still looks from the end."""
        if isinstance(picture.broken, str):
            return 1000
        return LOST * len(picture.lost)

    def distance(self, picture):
        return 3 * bool(picture.broken) + len(picture.lost)


def _step(says, cost, edits):
    return Step(says or "; ".join(map(str, edits)), cost, edits)


# ---- the small language changes are written in

def entries(system, move, store):
    """Every entry of a store that the ones making this move can see and name."""
    kinds = move.kinds
    out = []
    for where in product(*([p for p, k in kinds.items() if k == kind] for kind in store.index)):
        if seen(system, move, store.name, where):
            out.append(f"{store.name}[{','.join(where)}]")
    return out


def atoms(system, move, store):
    for ref in entries(system, move, store):
        if store.value == BOOL:
            yield from (ref, f"not {ref}")
        elif store.sort == NUMBER:
            yield from (f"{ref} > 0", f"{ref} == 0", f"{ref} < {top(store.value)}", f"{ref} == {top(store.value)}")
        else:
            yield from (f"{ref} == None", f"{ref} != None")
            for p, k in move.params:
                if k == store.value:
                    yield from (f"{ref} == {p}", f"{ref} != {p}")


def values(move, store, entry=None):
    if store.value == BOOL:
        return ["True", "False"]
    if store.sort == NUMBER:
        return ["0", f"{entry} + 1", f"{entry} - 1"]
    return ["None"] + [p for p, k in move.params if k == store.value]


def concepts(system, move):
    """New records that would let the one making this move know something it cannot know now.

    Any member can be the one that keeps the record: one who makes the move, one of another kind, or a kind that does
    not exist yet. If the keeper is not already part of the move, it has to take part in it.
    """
    here = list(dict.fromkeys(k for _, k in move.params))
    amounts = sorted({s.value for s in system.stores if s.sort == NUMBER})       # counting is of use where things are counted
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
            holders = [index.index(away[0])] if away else [FIXED] + [i for i, k in enumerate(index) if k in actors]
            for held in holders:
                for value in [BOOL] + [k for k in here if k not in index] + amounts:
                    starts = [f"at:{i}" for i in range(size)] + ["all", "empty"] if value == BOOL else [0, top(value)] if value in amounts \
                        else ["first", "empty"]
                    for start in starts:
                        if held == FIXED and start in ("all", "empty"):
                            continue               # the same for everyone and for good: it tells nobody anything
                        edits = (Edit("store", item=Store(name, index, value, held, start)),)
                        if away:
                            edits += (Edit("join", move.name, joiner(move), away[0]),)
                        if fresh in index:
                            edits = (Edit("kind", what=fresh),) + edits
                        yield edits


def joiner(move):
    """A name for one more member of a move."""
    return next(n for n in ("w", "w2", "w3", "w4") if n not in move.kinds)


def wanted(formula):
    """The entry values that would make a blocking condition true."""
    node = tree(formula)
    if isinstance(node, ast.Subscript):
        yield (*reference(node), "True")
    elif isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Subscript):
        yield (*reference(node.operand), "False")
    elif isinstance(node, ast.Compare) and isinstance(node.ops[0], (ast.Lt, ast.Gt)) and isinstance(node.left, ast.Subscript):
        yield (*reference(node.left), " - 1" if isinstance(node.ops[0], ast.Lt) else " + 1")
    elif isinstance(node, ast.Compare) and isinstance(node.left, ast.Subscript) and isinstance(node.ops[0], ast.Eq):
        yield (*reference(node.left), ast.unparse(node.comparators[0]))


def trim(design, control):
    """Take out every change the result does not need. What is left fails without any one of its parts."""
    edits, start = list(design.edits), bare(design)
    for e in list(reversed(design.edits)):
        rest = [x for x in edits if x is not e]
        control.spend()
        if works(start, rest):
            edits = rest
    return Design(build(start, edits), tuple(edits))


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
            moves.append(replace(m, params=tuple(p for p in m.params if p[0] not in joined),
                                 by=tuple(p for p in m.by if p not in joined), needs=tuple(f for f in m.needs if f not in needs),
                                 sets=tuple(x for x in m.sets if x[0] not in sets)))
    return replace(design.system, moves=tuple(moves), made=(),
                   sizes=tuple(x for x in design.system.sizes if x[0] not in made),
                   stores=tuple(s for s in design.system.stores if s.name not in made))


def build(system, edits):
    for e in edits:
        system = e.apply(system)
    return system


def works(start, edits):
    """Whether the system with these changes keeps every limit and purpose, at its own size and with one more of each."""
    try:
        system = build(start, edits)
        return all(e.breach() is None and not e.lost() for e in (
            Engine(replace(system, sizes=sizes)) for sizes in (system.sizes, *wider(system))))
    except (Unfit, TooLarge):
        return False
