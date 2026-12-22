"""One way to describe any system that has parts, moves and limits, whatever its subject.

A system has kinds of members, stores that hold its state, moves its actors can make, limits that must hold in
every situation it can reach, and purposes that must stay possible. An actor sees only the stores held by it and
the ones fixed in advance, so a rule that needs knowledge the actor cannot have is refused.
"""
import ast
from dataclasses import dataclass, field, replace
from functools import lru_cache
from itertools import product

FIXED = "fixed"        # agreed before anyone separates; nobody can change it afterwards
BOOL = "bool"


class Unfit(ValueError):
    """The description, or a change to it, asks for something the system cannot do."""


@dataclass(frozen=True)
class Store:
    name: str
    index: tuple                  # kinds
    value: str                    # a kind, which may also be empty, or "bool"
    held: object                  # position in `index` of the member that holds it, or FIXED
    start: str = "empty"          # "empty", "all", "first" (value member 0), or "one" (true for holder 0 only)

    def begins(self, where):
        if self.value == BOOL:
            if self.start == "one":
                return where[0 if self.held == FIXED else self.held] == 0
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

    @property
    def kinds(self):
        return dict(self.params)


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


@dataclass(frozen=True)
class System:
    name: str
    sizes: tuple                  # (kind, how many) pairs
    stores: tuple
    moves: tuple
    limits: tuple
    purposes: tuple = ()
    made: tuple = field(default=())      # names of stores and moves that EIC added

    def __post_init__(self):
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

    def sized(self, **sizes):
        return replace(self, sizes=tuple((k, sizes.get(k, n)) for k, n in self.sizes))


@lru_cache(maxsize=None)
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


def _typed(system, node, params):
    """The type of a formula: "bool", a kind, or "empty". Anything outside the small language is refused."""
    def of(n):
        return _typed(system, n, params)
    if isinstance(node, ast.Constant) and (node.value is None or type(node.value) is bool):
        return "empty" if node.value is None else BOOL
    if isinstance(node, ast.Name):
        if node.id not in params:
            raise Unfit(f"unknown name {node.id}")
        return params[node.id]
    if isinstance(node, ast.Subscript):
        name, where = reference(node)
        store = system.store(name)
        if tuple(params.get(w) for w in where) != store.index:
            raise Unfit(f"{name} is not indexed that way")
        return store.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not) and of(node.operand) == BOOL:
        return BOOL
    if isinstance(node, ast.BoolOp) and all(of(v) == BOOL for v in node.values):
        return BOOL
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
        a, b = of(node.left), of(node.comparators[0])
        if a == b or "empty" in (a, b) and BOOL not in (a, b):
            return BOOL
    raise Unfit(f"does not fit: {ast.unparse(node)}")


def seen(system, move, name, where):
    """Whether the ones making a move can see this entry."""
    held = system.store(name).held
    return not move.by or held == FIXED or where[held] in move.by


def check(system):
    kinds = dict(system.sizes)
    names = [x.name for x in system.stores + system.moves]
    if len(set(names)) != len(names) or any(n < 1 for n in kinds.values()):
        raise Unfit("names must differ and every kind needs a member")
    for s in system.stores:
        if not set(s.index) <= set(kinds) or s.value not in (*kinds, BOOL):
            raise Unfit(f"{s.name} uses an unknown kind")
        if s.held != FIXED and not 0 <= s.held < len(s.index):
            raise Unfit(f"nobody holds {s.name}")
    for m in system.moves:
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
            if store.held == FIXED or not seen(system, m, name, where):
                raise Unfit(f"{m.name} cannot change {target}")
            if not all(seen(system, m, *r) for r in references(node)):
                raise Unfit(f"whoever makes {m.name} cannot see {f}")
            if kind != store.value and not (kind == "empty" and store.value != BOOL):
                raise Unfit(f"{target} cannot hold {f}")
    for x in system.limits:
        if _typed(system, tree(x.holds), dict(x.params)) != BOOL:
            raise Unfit(f"{x.name} is neither true nor false")
    for p in system.purposes:
        if _typed(system, tree(p.reach), dict(p.each + p.some)) != BOOL:
            raise Unfit(f"{p.name} is neither true nor false")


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
        tuple(Store(s["name"], tuple(s["index"]), s["value"], s["held"], s.get("start", "empty")) for s in data["stores"]),
        tuple(Move(m["name"], pairs(m["params"]), tuple(m.get("by", ())), tuple(m.get("needs", ())),
                   pairs(m.get("sets", {})), tuple(m.get("copies", ())), m.get("open", True)) for m in data["moves"]),
        tuple(Limit(x["name"], pairs(x["params"]), x["holds"]) for x in data["limits"]),
        tuple(Purpose(p["name"], pairs(p.get("each", {})), pairs(p.get("some", {})), p["reach"],
                      tuple(p["alone"]) if "alone" in p else None) for p in data.get("purposes", ())),
        tuple(data.get("made", ())))


def dump(system):
    moves = [dict(name=m.name, params=dict(m.params), by=list(m.by), needs=list(m.needs), sets=dict(m.sets),
                  copies=list(m.copies), open=m.open) for m in system.moves]
    purposes = [dict(name=p.name, each=dict(p.each), some=dict(p.some), reach=p.reach,
                     **({} if p.alone is None else {"alone": list(p.alone)})) for p in system.purposes]
    return dict(name=system.name, kinds=dict(system.sizes),
                stores=[dict(name=s.name, index=list(s.index), value=s.value, held=s.held, start=s.start)
                        for s in system.stores],
                moves=moves, limits=[dict(name=x.name, params=dict(x.params), holds=x.holds) for x in system.limits],
                purposes=purposes, made=list(system.made))
