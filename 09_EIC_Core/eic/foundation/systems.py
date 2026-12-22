"""One way to describe any system that has parts, moves and limits, whatever its subject.

A system has kinds of members, stores that hold its state, moves its actors can make, limits that must hold in
every situation it can reach, and purposes that must stay possible. An actor sees only the stores held by it and
the ones fixed in advance, so a rule that needs knowledge the actor cannot have is refused.
"""
import ast
from dataclasses import dataclass, field, fields, replace
from functools import lru_cache
from itertools import product

FIXED = "fixed"        # agreed before anyone separates; nobody can change it afterwards
NOBODY = "nobody"      # out in the world: moves change it, and no actor sees it
BOOL, NUMBER = "bool", "number"


def top(value):
    """The largest whole number a record written as "0..5" can hold, or None when it holds something else."""
    low, dots, high = str(value).partition("..")
    return int(high) if dots and low == "0" and high.isdigit() else None


class Unfit(ValueError):
    """The description, or a change to it, asks for something the system cannot do."""


@dataclass(frozen=True)
class Store:
    name: str
    index: tuple                  # kinds
    value: str                    # a kind, which may also be empty; "bool"; or a range such as "0..5"
    held: object                  # position in `index` of the member that holds it, FIXED or NOBODY
    start: object = "empty"       # "empty", "all", "first" (member 0), a number, or "at:1" (true where index 1 is member 0)
    runs: str = ""                # "up" or "down": a clock, which moves by one whenever time passes, until it is at its end

    @property
    def sort(self):
        return NUMBER if top(self.value) is not None else self.value

    def begins(self, where):
        if self.sort == NUMBER:
            return self.start if type(self.start) is int else 0
        if self.value == BOOL:
            if str(self.start).startswith("at:"):
                return where[int(self.start[3:])] == 0
            return self.start == "all"
        return 0 if self.start == "first" else None


@dataclass(frozen=True)
class Move:
    name: str
    params: tuple                 # (name, kind) pairs
    by: tuple                     # the params that act; empty for something that just happens
    needs: tuple = ()             # formulas that must all hold
    sets: tuple = ()              # (reference, formula) pairs, all taking effect together
    copies: tuple = ()            # (from, to): everything held by one member replaces what another holds
    open: bool = True             # may be given further needs
    sure: bool = False            # nobody makes it, and it can be counted on to come (time passing, water rising)
    urgent: bool = False          # made as soon as it can be: time does not pass while it is open
    ticks: bool = False           # time passing itself, for every clock at once
    apart: tuple = ()             # params that must be filled by different members, though none of them acts
    mishap: bool = False          # one of the things a design has to stand (see `mishaps`); never written by hand

    @property
    def kinds(self):
        return dict(self.params)

    @property
    def counted(self):
        """Whether a purpose may rely on it."""
        return bool(self.by) or self.sure


@dataclass(frozen=True)
class Limit:
    name: str
    params: tuple
    holds: str


@dataclass(frozen=True)
class Purpose:
    name: str
    each: tuple                   # for every one of these
    some: tuple                   # there is one of these
    reach: str                    # so that this can come about
    alone: tuple = None           # by moves of these members only
    always: bool = False          # from every situation that can arise, and not only from the start


TICK = Move("time passes", (), (), open=False, sure=True, ticks=True)


@dataclass(frozen=True)
class System:
    name: str
    sizes: tuple                  # (kind, how many) pairs
    stores: tuple
    moves: tuple
    limits: tuple
    purposes: tuple = ()
    made: tuple = field(default=())      # names of stores, moves and kinds that EIC added
    exact: tuple = ()                    # kinds of which there are never more than this
    keep: tuple = ()                     # moves that must not become useless
    prompt: tuple = ()                   # kinds that do at once what a move EIC adds asks of them
    stands: tuple = ()                   # what it has to stand when it happens: HALFWAY, or COPIED and a kind

    def __post_init__(self):
        if any(s.runs for s in self.stores) and TICK not in self.moves:
            object.__setattr__(self, "moves", self.moves + (TICK,))
        if self.stands or any(m.mishap for m in self.moves):       # they follow the parts there are now, so a change to a move changes them too
            object.__setattr__(self, "moves", (own := tuple(m for m in self.moves if not m.mishap)) + mishaps(self, own))
        check(self)

    def store(self, name):
        for s in self.stores:
            if s.name == name:
                return s
        raise Unfit(f"no store called {name}")

    def move(self, name):
        for m in self.moves:
            if m.name == name:
                return m
        raise Unfit(f"no move called {name}")

    @property
    def urgent(self):
        """The moves that time waits for."""
        return tuple(m for m in self.moves if m.urgent or m.by and m.name in self.made and {m.kinds[p] for p in m.by} <= set(self.prompt))

    def sized(self, **sizes):
        return replace(self, sizes=tuple((k, sizes.get(k, n)) for k, n in self.sizes))


@lru_cache(maxsize=50000)
def tree(formula):
    try:
        return ast.parse(formula, mode="eval").body
    except SyntaxError:
        raise Unfit(f"cannot read: {formula}") from None


def reference(node):
    """The store and the index names of `store[a,b]`."""
    parts = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
    if not isinstance(node.value, ast.Name) or not all(isinstance(p, ast.Name) for p in parts):
        raise Unfit("a store is read by the names of members")
    return node.value.id, tuple(p.id for p in parts)


def references(node):
    return [reference(n) for n in ast.walk(node) if isinstance(n, ast.Subscript)]


SIGNS = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}


def _typed(system, node, params):
    """The type of a formula: "bool", a kind, or "empty". Anything outside the small language is refused."""
    def of(n):
        return _typed(system, n, params)
    if isinstance(node, ast.Constant) and (node.value is None or type(node.value) is bool):
        return "empty" if node.value is None else BOOL
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return NUMBER
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)) and of(node.left) == of(node.right) == NUMBER:
        return NUMBER
    if isinstance(node, ast.Name):
        if node.id not in params:
            raise Unfit(f"unknown name {node.id}")
        return params[node.id]
    if isinstance(node, ast.Subscript):
        name, where = reference(node)
        store = system.store(name)
        if tuple(params.get(w) for w in where) != store.index:
            raise Unfit(f"{name} is not indexed that way")
        return store.sort
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not) and of(node.operand) == BOOL:
        return BOOL
    if isinstance(node, ast.BoolOp) and all(of(v) == BOOL for v in node.values):
        return BOOL
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in SIGNS:
        a, b = of(node.left), of(node.comparators[0])
        if isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
            if a == b or "empty" in (a, b) and BOOL not in (a, b) and NUMBER not in (a, b):
                return BOOL
        elif a == b == NUMBER:
            return BOOL
    raise Unfit(f"does not fit: {ast.unparse(node)}")


def seen(system, move, name, where):
    """Whether the ones making a move can see this entry."""
    held = system.store(name).held
    return not move.by or held == FIXED or held != NOBODY and where[held] in move.by


class _Around:
    """The stores and kinds a move is checked against."""

    def __init__(self, stores, sizes):
        self.stores, self.sizes, self.named = stores, sizes, {s.name: s for s in stores}

    def store(self, name):
        if name not in self.named:
            raise Unfit(f"no store called {name}")
        return self.named[name]


@lru_cache(maxsize=20000)
def check_move(m, stores, sizes):
    """Checked once for each move and surroundings: most changes to a system touch one move."""
    system, kinds = _Around(stores, sizes), dict(sizes)
    params = m.kinds
    if not set(params.values()) <= set(kinds) or not {*m.by, *m.copies} <= set(params):
        raise Unfit(f"{m.name} uses an unknown name")
    for f in m.needs:
        node = tree(f)
        if _typed(system, node, params) != BOOL:
            raise Unfit(f"{f} is neither true nor false")
        if not all(seen(system, m, *r) for r in references(node)):
            raise Unfit(f"whoever makes {m.name} cannot see {f}")
    for target, f in m.sets:
        name, where = reference(tree(target))
        store, node = system.store(name), tree(f)
        kind = _typed(system, node, params)
        _typed(system, tree(target), params)
        if store.held == FIXED or store.held != NOBODY and not seen(system, m, name, where):
            raise Unfit(f"{m.name} cannot change {target}")
        blind = [(name, where)] if store.held == NOBODY else []      # a push on something unseen starts from where it is
        if not all(r in blind or seen(system, m, *r) for r in references(node)):
            raise Unfit(f"whoever makes {m.name} cannot see {f}")
        if kind != store.sort and not (kind == "empty" and store.sort not in (BOOL, NUMBER)):
            raise Unfit(f"{target} cannot hold {f}")


def check(system):
    kinds = dict(system.sizes)
    names = [x.name for x in system.stores + system.moves]
    if len(set(names)) != len(names) or any(n < 1 for n in kinds.values()):
        raise Unfit("names must differ and every kind needs a member")
    for s in system.stores:
        if not s.index or not set(s.index) <= set(kinds) or s.value not in (*kinds, BOOL) and s.sort != NUMBER:
            raise Unfit(f"{s.name} uses an unknown kind")
        if s.sort == NUMBER and not 0 <= s.begins(()) <= top(s.value):
            raise Unfit(f"{s.name} starts outside its range")
        if str(s.start).startswith("at:") and (s.value != BOOL or int(s.start[3:]) >= len(s.index)):
            raise Unfit(f"{s.name} cannot start that way")
        if s.held not in (FIXED, NOBODY) and not 0 <= s.held < len(s.index):
            raise Unfit(f"nobody holds {s.name}")
        if s.runs and (s.runs not in ("up", "down") or s.sort != NUMBER or s.held == FIXED):
            raise Unfit(f"{s.name} cannot be a clock")
    if any(m.urgent and not m.by for m in system.moves) or not set(system.prompt) <= set(kinds):
        raise Unfit("only what someone does can be done at once")
    for m in system.moves:
        check_move(m, system.stores, system.sizes)
    if not set(system.keep) <= {m.name for m in system.moves}:
        raise Unfit("a move to keep is missing")
    for x in system.limits:
        if _sort(x.holds, x.params, system.stores) != BOOL:
            raise Unfit(f"{x.name} is neither true nor false")
    for p in system.purposes:
        if _sort(p.reach, p.each + p.some, system.stores) != BOOL:
            raise Unfit(f"{p.name} is neither true nor false")


@lru_cache(maxsize=20000)
def _sort(formula, params, stores):
    return _typed(_Around(stores, ()), tree(formula), dict(params))


HALFWAY, COPIED = "halfway", "copied "        # a joint move that takes effect for some of those who make it; all that one member holds copied to another


def mishaps(system, moves):
    """The moves nobody makes that stand for what a system has to stand."""
    out, stores, made = [], {s.name: s for s in system.stores}, set(system.made)
    for what in system.stands:
        if what.startswith(COPIED):
            kind = what[len(COPIED):]
            out.append(Move(f"copied_{kind}", (("a", kind), ("b", kind)), (), (), (), ("a", "b"), False, mishap=True))
            continue
        for m in moves if what == HALFWAY else ():
            if len(m.by) < 2 or not (m.name in made or {m.kinds[p] for p in m.by} & made):
                continue
            for dropped in m.by:
                kept = tuple(s for s in m.sets if holder(stores, s[0]) != dropped)
                if kept and len(kept) < len(m.sets):
                    out.append(Move(f"{m.name}_without_{dropped}", m.params, (), m.needs, kept, (), False, apart=m.by, mishap=True))
    return tuple(out)


def holder(stores, entry):
    """Which of a move's params holds the entry it changes, or None."""
    name, where = reference(tree(entry))
    held = stores[name].held
    return where[held] if isinstance(held, int) and held >= 0 else None


def sketch(system, **new):
    """The system with something changed and not checked yet: for looking at what could be said about it, never for use."""
    out = object.__new__(System)
    for f in fields(System):
        object.__setattr__(out, f.name, new.get(f.name, getattr(system, f.name)))
    return out


def members(sizes, params):
    """Every way to fill the params with members."""
    sizes = dict(sizes)
    for values in product(*(range(sizes[k]) for _, k in params)):
        yield dict(zip((n for n, _ in params), values))


# ---- plain data in and out, so a description can be saved, sent or written by hand

def load(data):
    pairs = lambda d: tuple((k, v) for k, v in dict(d).items())
    return System(
        data["name"], pairs(data["kinds"]),
        tuple(Store(s["name"], tuple(s["index"]), s["value"], s["held"], s.get("start", "empty"), s.get("runs", "")) for s in data["stores"]),
        tuple(Move(m["name"], pairs(m["params"]), tuple(m.get("by", ())), tuple(m.get("needs", ())),
                   pairs(m.get("sets", {})), tuple(m.get("copies", ())), m.get("open", True), m.get("sure", False), m.get("urgent", False)) for m in data["moves"]),
        tuple(Limit(x["name"], pairs(x["params"]), x["holds"]) for x in data["limits"]),
        tuple(Purpose(p["name"], pairs(p.get("each", {})), pairs(p.get("some", {})), p["reach"],
                      tuple(p["alone"]) if "alone" in p else None, p.get("always", False)) for p in data.get("purposes", ())),
        tuple(data.get("made", ())), tuple(data.get("exact", ())),
        tuple(data.get("keep", ())), tuple(data.get("prompt", ())), tuple(data.get("stands", ())))


def dump(system):
    moves = [dict(name=m.name, params=dict(m.params), by=list(m.by), needs=list(m.needs), sets=dict(m.sets),
                  copies=list(m.copies), open=m.open, sure=m.sure, **({"urgent": True} if m.urgent else {})) for m in system.moves if not m.ticks and not m.mishap]
    purposes = [dict(name=p.name, each=dict(p.each), some=dict(p.some), reach=p.reach, always=p.always,
                     **({} if p.alone is None else {"alone": list(p.alone)})) for p in system.purposes]
    return dict(name=system.name, kinds=dict(system.sizes),
                stores=[dict(name=s.name, index=list(s.index), value=s.value, held=s.held, start=s.start, **({"runs": s.runs} if s.runs else {}))
                        for s in system.stores],
                moves=moves, limits=[dict(name=x.name, params=dict(x.params), holds=x.holds) for x in system.limits],
                purposes=purposes, made=list(system.made), exact=list(system.exact), keep=list(system.keep),
                **({"prompt": list(system.prompt)} if system.prompt else {}), **({"stands": list(system.stands)} if system.stands else {}))
