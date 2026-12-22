"""Separate a method from the answer it came from, and find where else it fits.

A method is kept as roles: which kinds, moves and records it needs, by the part they play. Names are thrown away.
It fits another system wherever that system has parts that can play every role, whatever they are called and
in whatever order they are listed.
"""
import ast
from itertools import permutations, product

from .growth import Edit
from .systems import BOOL, FIXED, NUMBER, SIGNS, Move, Store, reference, top, tree


def told(formula):
    """A condition on one entry as (store, index names, test, other): the test is "filled", "empty", "is" or "isnt"."""
    node = tree(formula)
    if isinstance(node, ast.Subscript):
        return (*reference(node), "filled", None)
    if isinstance(node, ast.UnaryOp):
        return (*reference(node.operand), "empty", None)
    other, same = ast.unparse(node.comparators[0]), isinstance(node.ops[0], ast.Eq)
    if other.isdigit():
        return (*reference(node.left), SIGNS[type(node.ops[0])] + other, None)
    if other == "None":
        return (*reference(node.left), "empty" if same else "filled", None)
    return (*reference(node.left), "is" if same else "isnt", other)


def write(name, where, test, other, value):
    ref = f"{name}[{','.join(where)}]"
    if value == BOOL:
        return ref if test == "filled" else f"not {ref}"
    if test in ("filled", "empty"):
        return f"{ref} {'!=' if test == 'filled' else '=='} None"
    if test not in ("is", "isnt"):
        return f"{ref} {test}"
    return f"{ref} {'==' if test == 'is' else '!='} {other}"


def amount(entry, value):
    """What an entry is set to, without naming the entry: "+ 1", "- 1", or the value itself."""
    return value[len(entry):].strip() if value.startswith(entry) else value


def generalise(system, edits):
    """The method in a set of changes, with every name of the system it was made in replaced by a role."""
    kinds, stores, moves, made, added = {}, {}, {}, {}, {}

    def kind(k):
        return k if k == BOOL or top(k) is not None else added[k] if k in added else kinds.setdefault(k, f"K{len(kinds) + 1}")

    def shape(s):
        return dict(index=[kind(k) for k in s.index], held=s.held, value=kind(s.value))

    grown, out = system, []
    new_moves = {e.item.name for e in edits if e.do == "move"}
    params = {}
    for e in edits:
        if e.do == "kind":
            added[e.what] = f"W{len(added) + 1}"
            out.append(dict(do="kind", role=added[e.what], name=e.what))
        elif e.do == "store":
            made[e.item.name] = f"N{len(made) + 1}"
            out.append(dict(do="store", role=made[e.item.name], start=e.item.start, **shape(e.item)))
        else:
            m = e.item if e.do == "move" else grown.move(e.move)
            if m.name not in moves:
                moves[m.name] = f"M{len(moves) + 1}"
                params[m.name] = {}
            used = params[m.name]

            def param(p):
                return used.setdefault(p, f"{moves[m.name]}p{len(used) + 1}")

            def entry(name, where):
                if name not in made and name not in stores:
                    stores[name] = f"S{len(stores) + 1}"
                return [made.get(name) or stores[name], [param(w) for w in where]]

            for p in m.by:
                param(p)
            if e.do == "join":
                out.append(dict(do="join", move=moves[m.name], param=param(e.what), kind=kind(e.to), name=e.what))
            elif e.do == "act":
                out.append(dict(do="act", move=moves[m.name], param=param(e.what), kind=kind(e.to)))
            elif e.do == "need":
                name, where, test, other = told(e.what)
                out.append(dict(do="need", move=moves[m.name], entry=entry(name, where), test=test,
                                other=param(other) if other else None))
            else:
                pairs = e.item.sets if e.do == "move" else ((e.what, e.to),)
                sets = [[entry(*reference(tree(a))), param(b) if b in m.kinds else amount(a, b)] for a, b in pairs]
                out.append(dict(do=e.do, move=moves[m.name], sets=sets))
        grown = e.apply(grown)
    roles = []
    for name, role in moves.items():
        m = grown.move(name)
        joined = {e.what for e in edits if e.do == "join" and e.move == name}
        roles.append(dict(role=role, new=name in new_moves,
                          params={v: kind(m.kinds[p]) for p, v in params[name].items() if p not in joined},
                          by=[params[name][p] for p in m.by if p not in joined | {
                              e.what for e in edits if e.do == "act" and e.move == name}]))
    return dict(kinds=list(kinds.values()), moves=roles, edits=out,
                stores=[dict(role=r, sort=system.store(n).sort if system.store(n).sort in (BOOL, NUMBER) else "member",
                             **{k: v for k, v in shape(system.store(n)).items() if k != "value"}) for n, r in stores.items()])


def fits(form, system):
    """Every way the method's roles can be played in this system, as the changes that would result."""
    names = [k for k, _ in system.sizes]
    old = [m for m in form["moves"] if not m["new"]]
    for chosen in permutations(names, len(form["kinds"])):
        kinds = dict(zip(form["kinds"], chosen)) | {BOOL: BOOL}
        plays = [[(m, dict(zip(role["params"], ps))) for m in system.moves if m.open and m.by
                  for ps in permutations([p for p, _ in m.params], len(role["params"]))
                  if all(m.kinds[p] == kinds[k] for p, k in zip(ps, role["params"].values()))
                  and {dict(zip(role["params"], ps))[b] for b in role["by"]} == set(m.by)] for role in old]
        holds = [[(s, order) for s in system.stores for order in permutations(range(len(s.index)))
                  if len(s.index) == len(role["index"]) and [s.index[i] for i in order] == [kinds[k] for k in role["index"]]
                  and (s.sort == NUMBER) == (role["sort"] == NUMBER)
                  and s.held == (role["held"] if type(role["held"]) is str else order[role["held"]])] for role in form["stores"]]
        for moves in product(*plays):
            if len({m.name for m, _ in moves}) < len(moves):
                continue
            for stores in product(*holds):
                yield _write(form, system, kinds, dict(zip((r["role"] for r in old), moves)),
                             dict(zip((r["role"] for r in form["stores"]), stores)))


def _write(form, system, kinds, moves, stores):
    roles, made, out = {m["role"]: m for m in form["moves"]}, {}, []
    count = {w: sum(x.startswith(w) for x in system.made) for w in ("mark", "move")}

    joined = {}

    def params(move):
        return (moves[move][1] if move in moves else {p: p for p in roles[move]["params"]}) | joined.get(move, {})

    def entry(move, ref):
        role, where = ref
        here = [params(move)[w] for w in where]
        if role in made:
            return made[role].name, here, made[role].value
        s, order = stores[role]
        placed = [None] * len(here)
        for i, at in enumerate(order):
            placed[at] = here[i]
        return s.name, placed, s.value

    fresh = {}
    for e in form["edits"]:
        if e["do"] == "kind":
            name = e["name"]
            while name in dict(system.sizes):
                name += "_"
            kinds = kinds | {e["role"]: name}
            out.append(Edit("kind", what=name))
            continue
        if e["do"] == "store":
            count["mark"] += 1
            made[e["role"]] = Store(f"mark{count['mark']}", tuple(kinds[k] for k in e["index"]), kinds.get(e["value"], e["value"]),
                                    e["held"], e["start"])
            out.append(Edit("store", item=made[e["role"]]))
            continue
        role = e["move"]
        if e["do"] == "move":
            count["move"] += 1
            fresh[role] = f"move{count['move']}"
        name = moves[role][0].name if role in moves else fresh[role]
        if e["do"] == "join":
            joined.setdefault(role, {})[e["param"]] = e["name"]
            out.append(Edit("join", name, e["name"], kinds[e["kind"]]))
            continue
        if e["do"] == "act":
            out.append(Edit("act", name, params(role)[e["param"]], kinds[e["kind"]]))
            continue
        if e["do"] == "need":
            store, where, value = entry(role, e["entry"])
            out.append(Edit("need", name, write(store, where, e["test"], e["other"] and params(role)[e["other"]], value)))
            continue
        sets = []
        for ref, to in e["sets"]:
            store, where, _ = entry(role, ref)
            here = f"{store}[{','.join(where)}]"
            sets.append((here, f"{here} {to}" if to[0] in "+-" else params(role).get(to, to)))
        if e["do"] == "move":
            shape = roles[role]
            out.append(Edit("move", item=Move(name, tuple((p, kinds[k]) for p, k in shape["params"].items()),
                                              tuple(shape["by"]), (), tuple(sets))))
        else:
            out += [Edit("set", name, a, b) for a, b in sets]
    return tuple(out)


def says(form):
    """The method in words that do not mention where it came from."""
    out = []
    for e in form["edits"]:
        if e["do"] == "kind":
            out.append(f"{e['role']}: one member of a new kind")
        elif e["do"] == "join":
            out.append(f"{e['move']} made together with one more {e['kind']}")
        elif e["do"] == "act":
            out.append(f"{e['move']} made together with the {e['kind']} it is about")
        elif e["do"] == "store":
            who = "agreed in advance" if e["held"] == FIXED else f"held by each {e['index'][e['held']]}"
            out.append(f"{e['role']}: a record for every {' and '.join(e['index'])}, {who}, starting {e['start']}")
        elif e["do"] == "need":
            out.append(f"{e['move']} only when {e['entry'][0]}[{', '.join(e['entry'][1])}] is {e['test']}"
                       + (f" {e['other']}" if e["other"] else ""))
        else:
            out.append(f"{e['move']} makes " + ", ".join(f"{r[0]}[{', '.join(r[1])}] {to}" for r, to in e["sets"]))
    return out
