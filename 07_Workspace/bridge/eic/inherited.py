"""The learning mechanisms EIC already had, offered as ways to reach a goal.

Each was built for one kind of evidence and kept its findings in a format of its own. Here they work
on the same goals as every other tactic. Whatever they find is restated in the shared language, so
it is checked by both interpreters, explained, stored and reused like any other discovery.
"""
from decimal import Decimal
from math import log2
from time import monotonic

import numpy as np

from ..continuum import automata, synthesis
from ..continuum.reasoning import induction
from ..continuum.self_repair import search as repair
from .language import FAULTS, attempt, bits
from .search import Solution
from .solve import tactic
from .values import weight

ARITHMETIC = {"+": "add", "-": "sub", "*": "mul", "/": "div", "min": "lesser", "max": "greater", "//": "quot", "%": "rem",
              "<": "less", "==": "same", "abs": "size_of", "sqrt": "root", "exp": "exp", "log": "log"}


def quantities(solver, node, deadline, top, count, kinds=("int", "dec")):
    """Numbers known for every example, cheapest first, as (expression, price, values on all known rows)."""
    goal, out, seen = node.goal, [], set()
    bank = solver.bank(node, deadline, top)
    found = sorted([e for k in kinds for e in bank.entries(k, 80, top)], key=lambda t: t[0])
    for price, _, expr in found:
        if expr[0] == "const" or len(out) >= count:
            continue
        column = []
        for r in range(goal.known):
            ok, v = attempt(expr, goal.env(r), solver.library)
            if not ok:
                break
            column.append(v)
        key = tuple(map(str, column))
        if len(column) == goal.known and len(set(column)) > 1 and key not in seen:
            seen.add(key)
            out.append((expr, price, column))
    return out


def places(values):
    return max((-v.as_tuple().exponent if isinstance(v, Decimal) else 0) for v in values)


def shorter(value):
    """The same number said with more and more digits, starting from none at all."""
    yield Decimal(0)
    for digits in range(1, 10):
        yield Decimal(f"{value:.{digits - 1}e}").normalize()


def closest(table, wanted):
    """Weights whose largest error is as small as possible. Rounded measurements err by a bounded amount, so the worst case is what counts."""
    from scipy.optimize import linprog
    if not table.shape[1]:
        return np.zeros(0), float(np.abs(wanted).max()) if wanted.size else 0.0
    scale = np.maximum(np.abs(table).max(axis=0), 1e-12)
    m, ones = table / scale, np.ones((len(wanted), 1))
    unit = max(1e-9, float(np.abs(wanted).max()))
    done = linprog([0.0] * m.shape[1] + [1.0], A_ub=np.vstack([np.hstack([m, -ones]), np.hstack([-m, -ones])]), b_ub=np.concatenate([wanted, -wanted]) / unit,
                   bounds=[(None, None)] * m.shape[1] + [(0, None)], method="highs")
    return (done.x[:-1] * unit / scale, float(done.x[-1]) * unit) if done.success else (np.zeros(m.shape[1]), float("inf"))


def literal(d):
    return ("const", int(d)) if d == d.to_integral_value() and abs(d) < 10 ** 12 else ("const", d)


# ---------------------------------------------------------------- weighted sums of measured quantities

@tactic("measured_formula", lambda g: g.kind in ("int", "dec") and g.known >= 5 and len(set(g.out)) > 3, "a weighted sum that fits measured amounts")
def measured_formula(solver, node, deadline):
    goal, turn = node.goal, node.rounds.get("measured_formula", 0)
    if turn > 3:
        node.closed.add("measured_formula")
        return
    known = quantities(solver, node, deadline, 6 + turn, 5)
    if not known or goal.known < len(known) + 2 and turn == 0:
        return
    known = known[:max(1, goal.known - 2)]
    xs = np.array([[float(v) for v in column] for _, _, column in known]).T
    ys = np.array([float(y) for y in goal.out])
    if not np.isfinite(xs).all() or not np.isfinite(ys).all() or np.abs(xs).max() > 1e12 or np.abs(ys).max() > 1e12:
        return
    slack = 0.5000001 * 10.0 ** -places(goal.out) if goal.kind == "dec" else 1e-6
    for rounding in ((False,) if goal.kind == "dec" else (False, True)):
        tolerance = 0.4999999 if rounding else slack
        spread = max(1.0, float(np.abs(ys).max()))
        allowed = max(2.5 * tolerance, 1e-9 * spread)       # least squares misses the best worst case by a little
        found = synthesis.fit([(tuple(x), float(y)) for x, y in zip(xs.tolist(), ys)], 60 * 4 ** turn, 1 + min(2, turn), allowed, ("*", "+", "-", "min", "max"), [])
        if found["train_error"] > allowed or len(found["program"]["terms"]) + 1 >= goal.known:
            if monotonic() > deadline:
                return
            continue
        yield from said_shortly(found["program"], known, xs, ys, tolerance, rounding, goal)


def said_shortly(program, known, xs, ys, tolerance, rounding, goal):
    """Restate fitted weights with as few digits as the measurements allow, refitting the others each time."""
    codes = [code for _, code in program["terms"]]
    inside = np.ones(len(ys), bool)
    for name, limit in program.get("readout", ()):
        inside &= ys > limit if name == "max" else ys < limit
    table = np.array([[synthesis.feature(code, x) for code in codes] + [1.0] for x in xs.tolist()])[inside]
    goal_values, fixed = ys[inside], {}
    weights, _ = closest(table, goal_values)
    for j in range(len(weights)):
        for value in shorter(weights[j]):
            trial = {**fixed, j: value}
            rest = [i for i in range(len(weights)) if i not in trial]
            left = goal_values - sum(table[:, i] * float(v) for i, v in trial.items())
            solved, gap = closest(table[:, rest], left)
            if gap <= tolerance * (1 + 1e-9) + 1e-9 * max(1.0, float(np.abs(ys).max())):
                fixed = trial
                for i, w in zip(rest, solved):
                    weights[i] = float(w)
                break
        else:
            return
    expr, price = None, 0
    for j, code in enumerate(codes):
        if not fixed[j]:
            continue
        stack = []
        for token in code:
            if type(token) is int:
                stack.append(known[token][0])
                price += known[token][1]
            else:
                right = stack.pop()
                stack[-1] = (ARITHMETIC[token], stack[-1], right)
                price += 4
        term, size = stack[0], fixed[j]
        negative = size < 0 and expr is not None
        size = -size if negative else size
        if size != 1:
            term, price = ("mul", term, literal(size)), price + 4 + bits(literal(size))
        expr = term if expr is None else ("sub" if negative else "add", expr, term)
        price += 4
    bias = fixed[len(codes)] + (Decimal("0.5") if rounding else 0)
    if expr is None:
        return
    if bias:
        expr, price = ("add" if bias > 0 else "sub", expr, literal(abs(bias))), price + 4 + bits(literal(abs(bias)))
    if rounding:
        expr, price = ("floor", expr), price + 8
    for name, limit in program.get("readout", ()):
        limit = literal(Decimal(repr(limit)).normalize())
        expr, price = (ARITHMETIC[name], expr, limit), price + 6 + bits(limit)
    yield Solution(expr, price)


# ---------------------------------------------------------------- one quantity follows another by a curve

@tactic("scalar_law", lambda g: g.kind == "dec" and g.known >= 6 and len(set(g.out)) > 4, "one quantity follows another by a curve")
def scalar_law(solver, node, deadline):
    from ..continuum.discovery import fit as fitting, grammar, graph, search as discovery
    goal = node.goal
    if node.rounds.get("scalar_law", 0) > 1:
        node.closed.add("scalar_law")
        return
    slack = 0.5 * 10.0 ** -places(goal.out)
    for expr, price, column in quantities(solver, node, deadline, 6, 3):
        points = dict(zip(map(float, column), map(float, goal.out)))
        xs = sorted(points)
        if len(xs) < 6 or any(abs(points[float(x)] - float(y)) > 2 * slack for x, y in zip(column, goal.out)):
            continue            # something else matters too
        packet = dict(x=xs, y=[points[x] for x in xs], w=[1 / slack] * len(xs), limits=dict(ops=12, constants=4, unary=2))
        x, y, w = discovery.arrays(packet)
        facts, options = grammar.analyze(x, y), []
        with np.errstate(all="ignore"):
            for phi in grammar.projections(facts):
                for z in grammar.abscissas(facts, packet["limits"]):
                    for d in grammar.transforms(facts, packet["limits"]):
                        if monotonic() > deadline + 0.5:
                            break
                        data = discovery.coordinates(packet, facts, phi, z, d)
                        if data is None:
                            continue
                        for p, q in (((0, 1), (0,)), ((0, 1, 2), (0,)), ((0,), (0, 1)), ((0, 1), (0, 1)), ((1,), (0, 1)), ((1,), (0,)), ((0,), (0,)), ((0, 2), (0,)), ((2,), (0,))):
                            if phi.fixed is not None or len(p) + len(q) > len(xs) - 2:
                                continue
                            coeff = fitting.fit(data[0], data[1], data[2], p, q, None)
                            if coeff is None:
                                continue
                            nodes = graph_of(grammar, phi, z, d, p, q, coeff)
                            if nodes and discovery.score(nodes, packet) <= 1.0:
                                options.append((len(p) + len(q), graph.cost(nodes)["ops"], phi, z, d, p, q, coeff))
        options.sort(key=lambda t: t[:2])
        for _, _, phi, z, d, p, q, coeff in options[:4]:
            made = settled(lambda c: graph_of(grammar, phi, z, d, p, q, c), list(coeff), packet, discovery)
            if made:
                law = restated(made, expr)
                yield Solution(law, bits(law) - bits(expr) + price)
        if monotonic() > deadline:
            return


def graph_of(grammar, phi, z, d, p, q, coeff):
    try:
        return grammar.build(phi, z, d, p, q, coeff)
    except (FAULTS, FloatingPointError):
        return None


def settled(make, coeff, packet, discovery):
    """Fewest digits for each constant that keep the curve within every measurement."""
    held = list(coeff)
    for sweep in range(2):
        for j in range(len(held)):
            for value in shorter(coeff[j]):
                trial = held[:j] + [float(value)] + held[j + 1:]
                nodes = make(trial)
                if nodes and discovery.score(nodes, packet) <= 1.0:
                    held = trial
                    break
    nodes = make(held)
    return nodes if nodes and discovery.score(nodes, packet) <= 1.0 else None


def restated(nodes, x):
    made = []
    for op, *args in nodes:
        if op == "x":
            made.append(x)
        elif op == "c":
            made.append(literal(Decimal(repr(args[0])).normalize()))
        else:
            made.append((ARITHMETIC[op], *(made[i] for i in args)))
    return made[-1]


# ---------------------------------------------------------------- procedures with memory

def symbols(kind):
    return kind == "str" or isinstance(kind, tuple) and kind[0] == "list" and kind[1] in ("str", "int", "bool")


@tactic("state_machine", lambda g: g.known >= 5 and len(set(g.out)) > 1 and (g.kind in ("int", "str", "bool") or symbols(g.kind)), "walk through a sequence while remembering a situation")
def state_machine(solver, node, deadline):
    """Induce a machine with memory from sequences, then write it as two learned tables."""
    goal = node.goal
    if node.rounds.get("state_machine", 0) > 2:
        node.closed.add("state_machine")
        return
    bank = solver.bank(node, deadline, 6)
    for kind in [k for k in list(bank.levels) if symbols(k)]:
        for price, _, expr in bank.entries(kind, 4, 6):
            if monotonic() > deadline:
                return
            runs = []
            for r in range(min(goal.known, 80)):
                ok, v = attempt(expr, goal.env(r), solver.library)
                if not ok:
                    break
                runs.append(tuple(v))
            alphabet = sorted({x for run in runs for x in run}, key=repr)
            if len(runs) < min(goal.known, 80) or not 1 < len(alphabet) <= 24 or sum(map(len, runs)) > 900:
                continue
            code = {x: i for i, x in enumerate(alphabet)}
            aligned = (goal.kind == kind or symbols(goal.kind)) and all(len(y) == len(x) for x, y in zip(runs, goal.out))
            samples = ([([code[x] for x in run], list(y)) for run, y in zip(runs, goal.out)] if aligned else
                       [([code[x] for x in run] + [-1], [None] * len(run) + [y]) for run, y in zip(runs, goal.out)] if len(set(goal.out)) <= 12 else None)
            if samples is None:
                continue
            samples = [(s, [repr(a) for a in answers]) for s, answers in samples]
            values = {repr(a): a for y in goal.out for a in (y if aligned else (y,))}
            try:
                machine = automata.induce(samples, 1200)
            except ValueError:
                continue
            if machine["conflicts"] or machine["states"] > 12:
                continue
            made = walk(machine["edges"], alphabet, values, expr, aligned, goal.kind == "str")
            if made:
                states, said = machine["states"], set(values)
                size = 20 + sum(map(weight, alphabet)) + len(machine["edges"]) * (log2(states) + (log2(len(said)) if aligned else 0))
                size += sum(weight(values[a]) for a in said) + (0 if aligned else states * log2(len(said)))
                yield Solution(made, price + size)


def walk(edges, alphabet, values, xs, aligned, text):
    state, item = ("var", "a"), ("var", "x")
    moves = {(s, alphabet[k]): n for s, k, _, n, _ in edges if k >= 0}
    if any(s != n for (s, _), n in moves.items()):
        table = ("table", tuple(sorted(moves.items(), key=repr)), ("pair", state, item))
    else:
        return None                 # no memory needed, so a plainer tactic will say it better
    if aligned:
        says = tuple(sorted((((s, alphabet[k]), values[a]) for s, k, a, _, _ in edges), key=repr))
        before = ("fold", ("fn", ("a", "x"), table), ("const", 0), ("take", xs, ("var", "i")))
        made = ("map", ("fn", ("x", "i"), ("table", says, ("pair", before, item))), xs)
        return ("glue", made, ("const", "")) if text else made
    says = tuple(sorted(((s, values[a]) for s, k, a, _, _ in edges if k < 0), key=repr))
    return ("table", says, ("fold", ("fn", ("a", "x"), table), ("const", 0), xs)) if len(says) > 1 else None


# ---------------------------------------------------------------- sets and relations

@tactic("relations", lambda g: g.known >= 3 and any(isinstance(k, tuple) and k[0] == "list" and isinstance(k[1], tuple) and k[1][0] == "tup" and len(k[1]) == 3 and k[1][1] == k[1][2]
                                                    for k in g.kinds.values()), "follow connections between things")
def relations(solver, node, deadline):
    """Search programs over sets of things and the links between them."""
    goal = node.goal
    turn = node.rounds.get("relations", 0)
    if turn > 2:
        node.closed.add("relations")
        return
    links = [n for n in goal.names if isinstance(goal.kinds[n], tuple) and goal.kinds[n][0] == "list" and isinstance(goal.kinds[n][1], tuple)
             and goal.kinds[n][1][0] == "tup" and len(goal.kinds[n][1]) == 3 and goal.kinds[n][1][1] == goal.kinds[n][1][2]]
    thing = goal.kinds[links[0]][1][1]
    links = [n for n in links if goal.kinds[n][1][1] == thing]
    groups = [n for n in goal.names if goal.kinds[n] == ("list", thing)]
    single = [n for n in goal.names if goal.kinds[n] == thing] or [None]
    listed = goal.kind == ("list", thing)
    if not listed and goal.kind not in ("bool", "int"):
        node.closed.add("relations")
        return
    for start in single[:3]:
        rows, names = [], []
        for r in range(min(goal.known, 60)):
            env = goal.env(r)
            seen = dict.fromkeys(x for n in links for p in env[n] for x in p)
            seen.update(dict.fromkeys(x for n in groups for x in env[n]))
            if start:
                seen.setdefault(env[start])
            if listed:
                seen.update(dict.fromkeys(goal.out[r]))
            ids = {x: i for i, x in enumerate(seen)}
            if not ids or len(ids) > 200:
                break
            scene = induction.structure([len(ids), [[ids[x] for x in env[n]] for n in groups], [[[ids[a], ids[b]] for a, b in env[n]] for n in links]])
            everything = scene[0]
            answer = induction.mask(ids[x] for x in goal.out[r]) if listed else everything if goal.out[r] else 0
            if goal.kind == "int":
                return
            rows.append((scene, 1 << ids[env[start]] if start else everything, answer))
            names.append(ids)
        if len(rows) < min(goal.known, 60):
            continue
        found = induction.fit(rows, [], 400 * 5 ** turn)
        if not found["exact"]:
            node.partial = max(node.partial, 0.0)
            continue
        made = as_sets(found["graph"], links, groups, start)
        if made is None:
            continue
        if goal.kind == "bool":
            made = ("less", ("const", 0), ("count", made)) if found["graph"][0] != "exists" else made
            yield Solution(made, 5 * found["nodes"] + 6)
        else:
            yield Solution(made, 5 * found["nodes"])
            yield Solution(("sort", made), 5 * found["nodes"] + 5)


def as_sets(code, links, groups, start, now=None):
    """A set program in the shared language, with sets held as lists without repeats."""
    op, *args = code
    go = lambda c, n=now: as_sets(c, links, groups, start, n)
    ends = lambda n: ("flat", ("map", ("fn", ("p",), ("join", ("alone", ("one", ("var", "p"))), ("alone", ("two", ("var", "p"))))), ("var", n)))
    if op == "start":
        return ("alone", ("var", start)) if start else go(["all"])
    if op == "all":
        made = ends(links[0])
        for n in links[1:]:
            made = ("join", made, ends(n))
        for n in groups:
            made = ("join", made, ("var", n))
        return ("distinct", ("join", ("alone", ("var", start)), made) if start else made)
    if op == "none":
        return None
    if op == "field":
        return ("var", groups[args[0]])
    if op == "current":
        return ("var", now)
    if op == "step":
        which, back, base = args
        source, made = go(base), None
        if source is None:
            return None
        near_, far = ("two", "one") if back else ("one", "two")
        for k in which:
            part = ("map", ("fn", ("p",), (far, ("var", "p"))), ("keep", ("fn", ("p",), ("holds", source, (near_, ("var", "p")))), ("var", links[k])))
            made = part if made is None else ("join", made, part)
        return ("distinct", made)
    if op == "repeat":
        first, update = go(args[0]), as_sets(args[1], links, groups, start, "s")
        return None if first is None or update is None else ("settle", ("fn", ("s",), ("distinct", ("join", ("var", "s"), update))), first)
    left = go(args[0])
    if op == "exists":
        return None if left is None else ("less", ("const", 0), ("count", left))
    right = go(args[1])
    if left is None or right is None:
        return None
    if op == "union":
        return ("distinct", ("join", left, right))
    if op == "when":
        return ("take", right, ("choose", ("less", ("const", 0), ("count", left)), ("count", right), ("const", 0)))
    test = ("holds", right, ("var", "x"))
    return ("keep", ("fn", ("x",), test if op == "intersect" else ("no", test)), left)


# ---------------------------------------------------------------- whole-number rules, ranked by how close they come

@tactic("near_misses", lambda g: g.kind == "int" and g.known >= 4 and len(set(g.out)) > 1, "improve on rules that almost work")
def near_misses(solver, node, deadline):
    """Population search that breeds from the closest rules so far, and splits cases when two rules cover them."""
    goal, turn = node.goal, node.rounds.get("near_misses", 0)
    order = ("closeness", "matches", "alignment", "spread", "offset")
    if turn >= len(order):
        node.closed.add("near_misses")
        return
    known = quantities(solver, node, deadline, 7 + turn, 5, ("int",))
    rows = list(zip(*[c for _, _, c in known], goal.out))[:64]
    if not known or any(abs(v) > 10 ** 6 for row in rows for v in row) or len(rows) < 4:
        return
    try:
        _, receipt = repair.solve({"train": [list(r) for r in rows], "test": [list(rows[0][:-1])]}, order[turn], 16, 3 + (turn > 1))
    except (ValueError, KeyError):
        node.closed.add("near_misses")
        return
    made = as_numbers(receipt["candidate"], [e for e, _, _ in known])
    if made is not None:
        yield Solution(made, bits(made))


def as_numbers(node, leaves):
    if isinstance(node, str):
        return leaves[int(node[1:])]
    if type(node) is int:
        return ("const", node)
    op, *args = node
    made = [as_numbers(a, leaves) for a in args]
    if op in ("<", "=="):
        return ("choose", (ARITHMETIC[op], *made), ("const", 1), ("const", 0))
    if op == "if":
        test = made[0]
        test = test[1] if test[0] == "choose" and test[2:] == (("const", 1), ("const", 0)) else ("no", ("same", test, ("const", 0)))
        return ("choose", test, made[1], made[2])
    return (ARITHMETIC[op], *made)
