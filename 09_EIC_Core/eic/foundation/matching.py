"""Which BCSO classes the parts of an unknown system behave like, all parts together, and whether that says anything.

A part is known by what it does to the others, never by its name. What a description or a found rule shows about two
parts is written as the BCSO relations it could be a case of: a move that lowers an amount consumes or depletes it, one
that makes another possible triggers or precedes it. Then classes are looked for whose own links in BCSO run between
them in the same way. One part alone fits very many classes, so all parts are placed at once.

There is nearly always something that fits, so a fit by itself is no evidence. The same is asked of BCSO with its links
shuffled. Only a fit that the shuffled ones do not reach is reported as a match, and rivals that fit as well stay listed.
"""
import ast
import random
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from math import exp, log

from ..ontology import Link, Ontology, load
from .systems import NUMBER, reference, references, tree

# What can be seen between two parts, and the relations it can be a case of. The engineer's reading of BCSO's definitions.
LOWERS = ("BCSOR:015", "BCSOR:016", "BCSOR:023")          # consumes, draws on reserve, depletes
RAISES = ("BCSOR:017",)                                   # replenishes
OPENS = ("BCSOR:105", "BCSOR:044")                        # triggers, precedes
SHUTS = ("BCSOR:111",)                                    # inhibits
UNDOES = ("BCSOR:126", "BCSOR:021")                       # counteracts, compensates for
NEEDS = ("BCSOR:041", "BCSOR:018", "-BCSOR:115")          # requires precondition, constrained by, and gated by: the other way round
WAITS = ("BCSOR:071", "BCSOR:070")                        # has latency, persists for

BEAM, SHUFFLES = 1500, 19


@dataclass(frozen=True)
class Tie:
    """Something one part does to another."""
    source: str
    relations: tuple
    target: str


def ties(system):
    """What the description shows between its parts."""
    out, stores = [], {s.name: s for s in system.stores}
    sets = {m.name: [(reference(tree(a))[0], tree(b), b) for a, b in m.sets] for m in system.moves if m.by}
    needs = {m.name: [_wants(tree(f)) for f in m.needs] for m in system.moves if m.by}
    for m, changes in sets.items():
        for s, node, _ in changes:
            if stores[s].sort == NUMBER and isinstance(node, ast.BinOp):
                out.append(Tie(m, LOWERS if isinstance(node.op, ast.Sub) else RAISES, s))
        for f in system.move(m).needs:
            for s, _ in references(tree(f)):
                out.append(Tie(m, WAITS if stores[s].runs else NEEDS, s))
        for n, wants in needs.items():
            if n == m:
                continue
            for s, _, text in changes:
                for w in wants:
                    if w and w[0] == s:
                        out.append(Tie(m, OPENS if w[1](text) else SHUTS, n))
        for n, others in sets.items():
            if n < m and any(s == t and _against(a, b) for s, a, _ in changes for t, b, _ in others):
                out.append(Tie(m, (*UNDOES, *("-" + r for r in UNDOES)), n))
    return list(dict.fromkeys(out))


def _wants(node):
    """(record, whether a new value satisfies the condition) for a plain condition on one entry, else None."""
    if isinstance(node, ast.Subscript):
        return reference(node)[0], lambda v: v == "True"
    if isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Subscript):
        return reference(node.operand)[0], lambda v: v == "False"
    if isinstance(node, ast.Compare) and isinstance(node.left, ast.Subscript) and isinstance(node.comparators[0], ast.Constant):
        up = isinstance(node.ops[0], (ast.Gt, ast.GtE))
        same, value = isinstance(node.ops[0], ast.Eq), ast.unparse(node.comparators[0])
        if isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
            return reference(node.left)[0], lambda v: (v == value) == same
        return reference(node.left)[0], lambda v: (" + " in v) == up if (" + " in v or " - " in v) else (v == "0") != up
    return None


def _against(a, b):
    """Whether two changes to one record undo each other."""
    if isinstance(a, ast.BinOp) and isinstance(b, ast.BinOp):
        return type(a.op) is not type(b.op)
    return isinstance(a, ast.Constant) and isinstance(b, ast.Constant) and a.value is not b.value


@lru_cache(maxsize=64)
def _pairs(graph):
    """relation -> the pairs of classes it runs between."""
    out = defaultdict(set)
    for k in graph.links:
        if k.relation != "is_a":
            out[k.relation].add((k.source, k.target))
            out["-" + k.relation].add((k.target, k.source))
    return dict(out)


def shuffled(graph, seed):
    """Every link keeps its relation and its source, and gets the target of another link of the same relation.

    So each class says as much as before, and each relation points at the same classes as often. Only who is linked to
    whom is lost.
    """
    rng, by = random.Random(seed), defaultdict(list)
    for k in graph.links:
        by[k.relation].append(k)
    out = []
    for r, links in by.items():
        ends = [k.target for k in links]
        if r != "is_a":
            rng.shuffle(ends)
        out += [Link(k.source, r, t) for k, t in zip(links, ends)]
    return Ontology(graph.labels, tuple(out))


def _fits(found, graph):
    """The best ways to place all parts at once: [(score, {part: class})], the best first."""
    pairs, n = _pairs(graph), len(graph.labels)
    held, line = [], list(found)
    names = set()
    while line:                                   # start where there is least choice, then go on from what is placed
        size = lambda t: len(set().union(*(pairs.get(r, ()) for r in t.relations)))
        t = min(line, key=lambda t: (not {t.source, t.target} & names if names else False, size(t), t.source, t.target))
        line.remove(t)
        names |= {t.source, t.target}
        both = set().union(*(pairs.get(r, ()) for r in t.relations))
        out, into = defaultdict(list), defaultdict(list)
        for a, b in sorted(both):
            out[a].append(b)
            into[b].append(a)
        held.append((t, both, out, into, log(n * n / (len(both) or 1))))
    beam = [(0.0, ())]
    for t, both, out, into, weight in held:
        new = {}
        for score, placed in beam:
            at = dict(placed)
            new[placed] = max(new.get(placed, -1), score)           # this tie may be one BCSO does not state
            a, b = at.get(t.source), at.get(t.target)
            ways = ([(a, b)] if (a, b) in both else []) if a and b else [(a, y) for y in out.get(a, ())] if a else \
                [(x, b) for x in into.get(b, ())] if b else both
            for x, y in ways:
                if x == y or not a and x in at.values() or not b and y in at.values():
                    continue
                more = tuple(sorted({**at, t.source: x, t.target: y}.items()))
                new[more] = max(new.get(more, -1), score + weight)
        beam = sorted(((s, p) for p, s in new.items()), key=lambda x: (-x[0], x[1]))[:BEAM]
    return [(s, dict(p)) for s, p in beam]


def match(system, graph=None, shuffles=SHUFFLES):
    """The classes the parts of this system behave like, and how often shuffled links fit it as well."""
    graph, found = graph or load(), ties(system)
    if not found:
        return dict(ties=0, score=0.0, by_chance=1.0, parts={})
    fits = _fits(found, graph)
    best = fits[0][0]
    reached = sum(_fits(found, _shuffled(graph, i))[0][0] >= best for i in range(shuffles))
    weight, total = defaultdict(lambda: defaultdict(float)), 0.0
    for s, placed in fits:
        w = exp(s - best)
        total += w
        for part, c in placed.items():
            weight[part][c] += w
    parts = {p: [dict(id=c, label=graph.labels[c], share=round(w / total, 3)) for c, w in sorted(x.items(), key=lambda y: (-y[1], y[0]))[:5]]
             for p, x in weight.items()}
    return dict(ties=len(found), score=round(best, 1), by_chance=(reached + 1) / (shuffles + 1), parts=parts)


@lru_cache(maxsize=64)
def _shuffled(graph, seed):
    return shuffled(graph, seed)
