"""Box 13 of the flow map, the Inventor (stage 6, slow loop, between cases).

  did existing tools get a fair try? no: return them for use -> look for the same
  mechanism in distant fields -> build a new class, link, rule or tool -> run it ->
  works on unseen cases, and fails without it? no: discard and rebuild -> Claim

An invention is data: a bounded expression tree over the fixed operators below, and
for a class or link a record in BCSO form around it. No program text is written or
run, so the map's sandbox step is a trial of bounded data and nothing more.

trial(candidate, n, seed) -> n results on fresh cases, one dict each:
  seen    {name: number, or a list of numbers ending now}   what the candidate may use
  target  the number, or the class name, that turned out right. None if unknown
  got     what the candidate gave, or None. With candidate None, what is given today
  ok      True, False or None (cannot be judged). Giving nothing when there was a target is False
  roles   optional {name: BCSO class id}, with "target" for the thing asked about
  of      optional: the name in `seen` whose next value is the target
The trial runs a candidate with `run(candidate, seen)`. The same seed gives the same cases.

Failure behaviour: an unknown input gives an unknown result, a constant input is
ignored, and too few cases, contradictory cases or no lasting gain give None.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, count
import json
import math

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import beta

from .contracts import Claim
from .ontology import GRAPH

WORKS = 0.8              # a tool "works" if it is right in at least four cases of five
RISK = 0.05              # chance allowed of a wrong verdict, shared over every look and every rebuild
LOOKS = (60, 60, 120)    # to clear WORKS at this risk takes 93% right after 60 cases, 90% after 120, 87% after 240
LEARN = 240              # cases to learn from, per rebuild: about 20 for each constant of the largest tree fitted
MIN_ROWS = 40            # fewer than this cannot separate two rules of three constants
MAX_NODES, MAX_DEPTH, MAX_LAG = 80, 12, 12       # the bounds on any tree
TERMS, LEAVES, BEAM, ANALOGS = 3, 12, 30, 25     # search breadth
NODE = 0.5 * math.log(LEARN) + 1                 # price of one tree node in nats: a constant's precision, and its choice
SMALL = 1e-9


# --- the bounded form ---------------------------------------------------
def _divide(a, b):
    with np.errstate(all="ignore"):
        return np.where(np.abs(b) > SMALL, a / b, np.nan)


def _known(value, a, b=0.0):
    return np.where(np.isnan(a) | np.isnan(b), np.nan, value)


def _and(a, b):
    return np.where((a == 0) | (b == 0), 0.0, _known(1.0, a, b))


OPS = {
    "add": np.add, "sub": np.subtract, "mul": np.multiply, "div": _divide, "min": np.minimum, "max": np.maximum,
    "gt": lambda a, b: _known(np.greater(a, b) * 1.0, a, b),
    "and": _and, "or": lambda a, b: 1 - _and(1 - a, 1 - b),
    "gate": lambda c, a: np.where(c == 0, 0.0, _known(a, c)),        # a while c holds, otherwise nothing
}


def check(tree):
    """Refuse anything outside the form. Returns the number of nodes."""
    nodes = 0

    def visit(t, depth, top):
        nonlocal nodes
        nodes += 1
        if type(t) not in (list, tuple) or not t or depth > MAX_DEPTH or nodes > MAX_NODES:
            raise ValueError("not a bounded tree")
        head, rest = t[0], t[1:]
        if head == "in" and len(rest) == 2 and type(rest[0]) is str and type(rest[1]) is int and 0 <= rest[1] <= MAX_LAG:
            return
        if head == "const" and len(rest) == 1 and type(rest[0]) in (int, float) and math.isfinite(rest[0]):
            return
        if head == "label" and top and len(rest) == 1 and type(rest[0]) in (str, bool):
            return
        if head == "if" and top and len(rest) == 3:
            visit(rest[0], depth + 1, False)
            visit(rest[1], depth + 1, True)
            visit(rest[2], depth + 1, True)
        elif type(head) is str and head in OPS and len(rest) == 2:
            visit(rest[0], depth + 1, False)
            visit(rest[1], depth + 1, False)
        else:
            raise ValueError("unknown operator or wrong inputs")

    visit(tree, 1, True)
    return nodes


def _value(t, read):
    if t[0] == "in":
        return read(t[1], t[2])
    if t[0] == "const":
        return np.float64(t[1])
    return OPS[t[0]](_value(t[1], read), _value(t[2], read))


def _number(value):
    good = type(value) in (int, float) or isinstance(value, (np.floating, np.integer))
    return float(value) if good and math.isfinite(value) else math.nan


def _past(seen, name, lag):
    value = seen.get(name)
    if isinstance(value, (list, tuple)):
        return _number(value[-1 - lag]) if lag < len(value) else math.nan
    return _number(value) if lag == 0 else math.nan


def run(candidate, seen):
    """Apply a candidate to one case. None means it cannot tell."""
    t = candidate["tree"] if isinstance(candidate, dict) else candidate
    check(t)

    def read(name, lag):
        return np.float64(_past(seen, name, lag))

    while t[0] == "if":
        holds = _value(t[1], read)
        if np.isnan(holds):
            return None
        t = t[2] if holds else t[3]
    if t[0] == "label":
        return t[1]
    with np.errstate(all="ignore"):
        value = float(_value(t, read))
    return value if math.isfinite(value) else None


def _parts(tree, head):
    if tree[0] == head:
        yield tree
    if tree[0] not in ("in", "const", "label"):
        for part in tree[1:]:
            yield from _parts(part, head)


# --- the same mechanism in distant fields ---------------------------------
# What a BCSO relation does to a quantity, read from its definition in BCSOR_relations_v3.0.csv.
ACTS_AS = {
    "BCSOR:018": "min", "BCSOR:113": "sub",                                             # limits, measured against
    "BCSOR:015": "sub", "BCSOR:016": "sub", "BCSOR:023": "sub", "BCSOR:111": "sub", "BCSOR:126": "sub",
    "BCSOR:017": "add", "BCSOR:024": "add", "BCSOR:025": "add",
    "BCSOR:027": "mul", "BCSOR:121": "mul",                                             # changes the size of an effect
    "BCSOR:041": "gate", "BCSOR:105": "gate", "BCSOR:115": "gate",                      # must hold first
}


@lru_cache(maxsize=1)
def _modules():
    return {n["id"]: n["module"] for n in json.loads(GRAPH.read_text(encoding="utf-8"))["nodes"]}


class Analogy:
    """Finds links in other modules whose surroundings have the same shape. Labels are never read."""

    def __init__(self, ontology):
        self.links = [k for k in ontology.links if k.relation != "is_a"]
        self.around = defaultdict(list)                  # class -> (link number, relation and direction, other end)
        for i, k in enumerate(self.links):
            self.around[k.source].append((i, k.relation + ">", k.target))
            self.around[k.target].append((i, k.relation + "<", k.source))
        self.shapes = [self._shape(k.source, k.target) for k in self.links]
        seen = Counter(f for s in self.shapes for f in s)
        self.weight = {f: math.log(len(self.links) / n) for f, n in seen.items()}

    def _shape(self, a, b):
        """How a and b are tied to the rest, leaving out any link between the two of them."""
        ways = defaultdict(list)
        shape = Counter()
        for _, relation, other in self.around[a]:
            if other != b:
                shape["a", relation] += 1
                ways[other].append(relation)
        for _, relation, other in self.around[b]:
            if other != a:
                shape["b", relation] += 1
                for first in ways.get(other, ()):
                    shape["path", first, relation] += 1
        return shape

    def _size(self, shape):
        return math.sqrt(sum((self.weight.get(f, 0) * n) ** 2 for f, n in shape.items()))

    def like(self, a, b):
        """The most similar links between classes of other modules: [(likeness, Link)]."""
        home = {_modules().get(a), _modules().get(b)}
        shape = self._shape(a, b)
        size = self._size(shape)
        found = []
        for k, other in zip(self.links, self.shapes):
            if size and not home & {_modules().get(k.source), _modules().get(k.target)}:
                shared = sum(self.weight[f] ** 2 * n * other[f] for f, n in shape.items() if f in other)
                if shared:
                    found.append((shared / (size * self._size(other)), k))
        return sorted(found, key=lambda p: (-p[0], p[1].source, p[1].relation, p[1].target))[:ANALOGS]

    def relations(self, a, b):
        """Relations that hold in the like places, both directions, as [(share, relation, flipped, Link)]."""
        votes, best = Counter(), {}
        for flipped, pair in ((False, (a, b)), (True, (b, a))):
            for likeness, k in self.like(*pair):
                votes[k.relation, flipped] += likeness
                best.setdefault((k.relation, flipped), k)
        total = sum(votes.values())
        return [(v / total, relation, flipped, best[relation, flipped]) for (relation, flipped), v in votes.most_common()]


# --- cases as columns ------------------------------------------------------
class Table:
    def __init__(self, results, skip=()):
        rows = [r for r in results if r.get("target") is not None and r.get("seen")]
        self.target = [r["target"] for r in rows]
        self.classes = bool(rows) and all(type(t) in (str, bool) for t in self.target)
        if not self.classes:
            self.y = np.array([_number(t) for t in self.target])
        names = sorted({n for r in rows for n in r["seen"]} - set(skip))
        self.columns = {}
        self.history = False
        for name in names:
            depth = max((len(r["seen"][name]) for r in rows if isinstance(r["seen"].get(name), (list, tuple))), default=1)
            self.history |= depth > 1
            for lag in range(min(depth, MAX_LAG + 1)):
                column = np.array([_past(r["seen"], name, lag) for r in rows])
                good = column[np.isfinite(column)]
                if len(good) >= len(rows) / 2 and np.ptp(good) > SMALL * max(1.0, np.abs(good).max()):
                    self.columns[name, lag] = column
        self.n = len(rows)

    def read(self, name, lag):
        return self.columns.get((name, lag), np.full(self.n, np.nan))


def _match(features, r):
    """Squared correlation of each feature row with r, over the cases where both are known."""
    known = np.isfinite(features) & np.isfinite(r)
    f, v = np.where(known, features, 0.0), np.where(known, r, 0.0)
    n = known.sum(1).clip(1)
    sf, sv = f.sum(1), v.sum(1)
    top = (f * v).sum(1) - sf * sv / n
    below = ((f * f).sum(1) - sf * sf / n) * ((v * v).sum(1) - sv * sv / n)
    with np.errstate(all="ignore"):
        score = np.where((below > 0) & (n >= known.shape[1] / 2), top * top / below, 0.0)
    return np.nan_to_num(score, nan=0.0, posinf=0.0)


def _pool(table, ops, depth, only, extra):
    """Every feature the operators can make from the inputs up to `depth`, one tree for each distinct column."""
    trees, columns, known = [], [], set()

    def admit(tree):
        with np.errstate(all="ignore"):
            column = np.broadcast_to(np.asarray(_value(tree, table.read), float), (table.n,))
        good = column[np.isfinite(column)]
        if len(good) < table.n / 2 or np.ptp(good) <= SMALL * max(1.0, np.abs(good).max()):
            return
        centre, scale = good.mean(), good.std()
        key = np.round((column - centre) / scale, 6)
        for form in (key, -key):                              # a feature and its mirror image fit equally well
            if (form + 0.0).tobytes() in known:
                return
        known.add((key + 0.0).tobytes())
        trees.append(tree)
        columns.append(column)

    def join(a, b):
        x, y = (np.broadcast_to(np.asarray(_value(t, table.read), float), (table.n,)) for t in (a, b))
        for op in ops:
            if op == "mul":
                admit([op, a, b])
            elif op == "div":
                admit(["div", a, b])
                admit(["div", b, a])
            elif op in ("add", "sub", "min", "max"):          # the two may be in different units
                admit([op, a, b])
                ratio = _divide(x, y)
                if np.isfinite(ratio).any():
                    for q in np.nanquantile(ratio, (0.25, 0.5, 0.75)):
                        admit([op, a, ["mul", ["const", float(q)], b]])
            elif op == "gate":
                for t, u, v in ((a, b, y), (b, a, x)):
                    for q in np.nanquantile(v, (0.2, 0.35, 0.5, 0.65, 0.8)):
                        admit(["gate", ["gt", u, ["const", float(q)]], t])
                        admit(["gate", ["gt", ["const", float(q)], u], t])

    if table.classes:                                    # for ranking features, tell the largest class apart
        top = Counter(table.target).most_common(1)[0][0]
        goal = np.array([float(t == top) for t in table.target])
    else:
        goal = table.y

    def best(indices, k):
        if len(indices) <= k:
            return list(indices)
        block = np.array([columns[i] for i in indices])
        score = _match(block, goal)
        first = int(score.argmax())
        rest = _match(block, goal - _line(block[first], goal))
        order = [i for pair in zip(np.argsort(-score, kind="stable"), np.argsort(-rest, kind="stable")) for i in pair]
        return [indices[i] for i in dict.fromkeys(int(i) for i in order)][:k]

    for name, lag in table.columns:
        if only is None or name in only:
            admit(["in", name, lag])
    for tree in extra:
        if tree[0] not in ("if", "label") and (only is None or {t[1] for t in _parts(tree, "in")} <= only):
            admit(tree)
    leaves = best(range(len(trees)), LEAVES)
    layer = leaves
    for _ in range(depth - 1):
        start = len(trees)
        for i in layer:
            for j in leaves:
                if layer is leaves and j < i:
                    continue
                join(trees[i], trees[j])
        made = defaultdict(list)                              # keep some of each operator, or one crowds out the rest
        for i in range(start, len(trees)):
            made[trees[i][0]].append(i)
        layer = [i for group in made.values() for i in best(group, max(4, BEAM // len(made)))]
    return trees, np.array(columns).reshape(len(trees), table.n)


def _line(x, y):
    good = np.isfinite(x) & np.isfinite(y)
    slope, start = np.polyfit(x[good], y[good], 1)
    return start + slope * x


# --- building ----------------------------------------------------------------
def _with(tree, constants):
    """The same tree with its constants replaced in order."""
    if tree[0] == "const":
        return ["const", float(next(constants))]
    return list(tree) if tree[0] in ("in", "label") else [tree[0], *(_with(t, constants) for t in tree[1:])]


def refit(tree, table, quick=False):
    """The best constants for a numeric tree on these cases: smooth ones by least squares, thresholds by scanning."""
    def error(t):
        with np.errstate(all="ignore"):
            r = np.broadcast_to(np.asarray(_value(t, table.read), float), (table.n,)) - table.y
        good = np.isfinite(r)
        return np.where(good, r, 0.0), good

    def loss(t):
        r, good = error(t)
        return float(r @ r) / good.sum() if good.sum() >= table.n / 2 else math.inf

    for _ in range(2):
        start = [t[1] for t in _parts(tree, "const")]
        if not start or not math.isfinite(loss(tree)):
            return tree
        scale = [abs(c) or 1.0 for c in start]
        try:
            found = least_squares(lambda c: error(_with(tree, iter(c)))[0], start, x_scale=scale, max_nfev=10 if quick else 200).x
        except ValueError:
            return tree
        if np.isfinite(found).all() and loss(moved := _with(tree, iter(found))) <= loss(tree):
            tree = moved
        thresholds = [i for i, t in enumerate(_places(tree)) if t]
        if quick or not thresholds:
            break
        for i in thresholds:
            values = [t[1] for t in _parts(tree, "const")]
            against = np.asarray(_value(_places(tree)[i], table.read), float)
            cuts = np.unique(against[np.isfinite(against)])
            cuts = (cuts[1:] + cuts[:-1]) / 2
            for cut in cuts[::max(1, len(cuts) // LEARN)]:
                tried = _with(tree, iter([*values[:i], cut, *values[i + 1:]]))
                tree = tried if loss(tried) < loss(tree) else tree
    return tree


def _places(tree):
    """For each constant in order: what it is compared with, if it is a threshold, else None."""
    if tree[0] == "const":
        return [None]
    if tree[0] in ("in", "label"):
        return []
    if tree[0] == "gt" and "const" in (tree[1][0], tree[2][0]) and tree[1][0] != tree[2][0]:
        if tree[1][0] == "const":
            return [tree[2], *_places(tree[2])]
        return [*_places(tree[1]), tree[1]]
    return [p for t in tree[1:] for p in _places(t)]


def _prune(tree, table):
    """Replace any part by one of its own inputs while the saving in size is worth the loss in fit."""
    def total(t):
        with np.errstate(all="ignore"):
            left = _value(t, table.read) - table.y
        if np.isfinite(left).sum() < table.n / 3:
            return math.inf
        floor = 1e-12 * float(np.nanvar(table.y))
        return table.n * math.log(max(float(np.nanmean(left ** 2)), floor, 1e-300)) + NODE * check(t)

    def shorter(t):
        if t[0] in OPS:
            yield t[2]
            yield t[1]
            for i in (1, 2):
                for part in shorter(t[i]):
                    yield [*t[:i], part, *t[i + 1:]]

    best = total(tree)
    while options := [(total(t), i, t) for i, t in enumerate(refit(t, table, quick=True) for t in shorter(tree))]:
        tried = refit(min(options)[2], table)
        if (cost := total(tried)) > best:
            break
        tree, best = tried, cost
    return tree, best


def _formula(table, trees, columns):
    """A sum of at most TERMS features. Each term pays for the size of the search that found it, each node for itself."""
    price = 2 * math.log(max(2, len(trees)))
    size_of = [check(t) for t in trees]

    def solve(chosen):
        block = np.vstack([np.ones(table.n), columns[chosen]])
        good = np.isfinite(block).all(0) & np.isfinite(table.y)
        if good.sum() < max(MIN_ROWS, table.n / 3):
            return math.inf, None, None
        weights = np.linalg.lstsq(block[:, good].T, table.y[good], rcond=None)[0]
        left = table.y - weights @ block
        mean = float(np.mean(left[good] ** 2))
        floor = 1e-12 * float(np.var(table.y[good]))
        return table.n * math.log(max(mean, floor, 1e-300)) + price * len(chosen) + NODE * sum(size_of[i] + 4 for i in chosen), weights, left

    found = {}
    plain = [i for i, t in enumerate(trees) if t[0] == "in"]
    group = [(int(i),) for i in np.argsort(-_match(columns, table.y), kind="stable")[:BEAM]]
    group = list(dict.fromkeys([*group, *((i,) for i in plain), *combinations(plain, 2)]))
    for size in range(1, TERMS + 1):
        scored = {c: solve(list(c)) for c in group}
        scored = {c: s for c, s in scored.items() if s[1] is not None}
        found.update(scored)
        if size == TERMS or not scored:
            break
        leading = sorted(scored, key=lambda c: scored[c][0])[:BEAM // size]
        group = list(dict.fromkeys(tuple(sorted({*c, int(i)})) for c in leading
                                   for i in np.argsort(-_match(columns, scored[c][2]), kind="stable")[:3]))
        group = [c for c in group if len(c) > size]
    made = []
    for chosen in sorted(found, key=lambda c: found[c][0])[:5]:
        weights = found[chosen][1]
        tree = ["const", float(weights[0])]
        for w, i in zip(weights[1:], chosen):
            tree = ["add", tree, ["mul", ["const", float(w)], trees[i]]]
        tree, total = _prune(refit(tree, table), table)
        made.append((total + price * len(chosen), len(made), tree))
    return min(made)[2] if made else None


def _split(columns, order, inside, rows):
    """For each feature, the cut and side that best tell `inside` apart, counting only `rows`: (right, cut, above)."""
    sort = np.take_along_axis(columns, order, 1)
    use = rows[order] & np.isfinite(sort)
    yes = np.cumsum(use & inside[order], 1)
    no = np.cumsum(use & ~inside[order], 1)
    above = no + (yes[:, -1:] - yes)                 # right if "above the cut" means inside
    below = yes + (no[:, -1:] - no)
    with np.errstate(invalid="ignore"):
        gap = sort[:, 1:] > sort[:, :-1]             # false next to an unknown value
    high = np.where(gap, above[:, :-1], -1)
    low = np.where(gap, below[:, :-1], -1)
    both = np.maximum(high, low)
    at = both.argmax(1)
    line = np.arange(len(sort))
    return both[line, at], (sort[line, at] + sort[line, at + 1]) / 2, high[line, at] >= low[line, at]


def _membership(names, table, trees, columns):
    """A rule for one class, or a nested rule for several. Errors and conditions are priced in the same currency."""
    names = np.array([str(type(t).__name__) + str(t) for t in names])
    order = np.argsort(columns, 1, kind="stable")    # unknown values sort last
    label = dict(zip(names, table.target))
    unit = math.log(max(2, len(trees))) + math.log(table.n)

    def cost(right, rows, conditions):
        n = rows.sum()
        wrong = min(max(1 - right / n, 0.0), 0.5)
        spread = -sum(p * math.log(p) for p in (wrong, 1 - wrong) if p > 0)
        return n * spread + unit * conditions

    def condition(i, cut, above):
        c = ["const", float(cut)]
        return ["gt", trees[i], c] if above else ["gt", c, trees[i]]

    def holds(tree):
        return np.asarray(_value(tree, table.read), float)

    def search(inside, rows):
        right, cut, above = _split(columns, order, inside, rows)
        leading = np.argsort(-right, kind="stable")[:BEAM]
        one = condition(leading[0], cut[leading[0]], above[leading[0]])
        best = (cost(right[leading[0]], rows, 1), one)
        for i in leading:
            for op, side in (("and", 1.0), ("or", 0.0)):
                first = condition(i, cut[i], above[i])
                for _ in range(2):                   # find the second given the first, then the first given the second
                    part = rows & (holds(first) == side)
                    if not part.any():
                        break
                    r2, c2, a2 = _split(columns, order, inside, part)
                    j = int(r2.argmax())
                    second = condition(j, c2[j], a2[j])
                    tree = [op, first, second]
                    right_now = (holds(tree)[rows] == inside[rows]).sum()
                    best = min(best, (cost(right_now, rows, 2), tree), key=lambda p: p[0])
                    first = second
        return best

    def grow(rows, left):
        most = Counter(names[rows]).most_common()
        if len(most) == 1 or not left:
            return ["label", label[most[0][0]]]
        found = []
        for name, size in most:
            price, tree = search(names == name, rows)
            found.append((price - cost(max(size, rows.sum() - size), rows, 0), len(found), name, tree))
        gain, _, name, tree = min(found[:1] if len(most) == 2 else found)
        rest = rows & (holds(tree) == 0) if gain < 0 else rows & False
        if not rest.any():
            return ["label", label[most[0][0]]]
        return ["if", tree, ["label", label[name]], grow(rest, left - 1)]

    return grow(np.ones(table.n, bool), min(len(set(names)) - 1, 5))


def build(table, ops, depth, only=None, extra=()):
    """The best tree these operators give on the cases to learn from, and how many features were looked at."""
    if table.n < MIN_ROWS or not table.columns:
        return None, 0
    trees, columns = _pool(table, ops, depth, only, extra)
    if not trees:
        return None, 0
    tree = _membership(table.target, table, trees, columns) if table.classes else _formula(table, trees, columns)
    if tree is None or not any(True for _ in _parts(tree, "in")):
        return None, len(trees)
    try:
        check(tree)
    except ValueError:
        return None, len(trees)
    return tree, len(trees)


# --- judging -------------------------------------------------------------------
def _key(seen):
    return json.dumps(seen, sort_keys=True, default=str)


def judge(trial, candidate, seeds, risk, learned=frozenset()):
    """True: works. False: fails. None: not fairly tried, or too close to say. Also (right, judged)."""
    right = judged = answered = 0
    for n, seed in zip(LOOKS, seeds):
        for r in trial(candidate, n, seed):
            if r.get("ok") is None or _key(r["seen"]) in learned:
                continue
            judged += 1
            right += r["ok"] is True
            answered += r.get("got") is not None
        if judged < LOOKS[0] / 2 or (candidate is not None and answered < judged / 2):
            return None, (right, judged)
        share = risk / len(LOOKS)
        if right and beta.ppf(share, right, judged - right + 1) >= WORKS:
            return True, (right, judged)
        if right < judged and beta.ppf(1 - share, right + 1, judged - right) < WORKS:
            return False, (right, judged)
    return None, (right, judged)


# --- the record in BCSO form ------------------------------------------------------
def _words(tree):
    if tree[0] == "in":
        return tree[1] + (f" {tree[2]} steps ago" if tree[2] else "")
    if tree[0] == "const":
        return f"{tree[1]:.4g}"
    if tree[0] == "label":
        return str(tree[1])
    if tree[0] == "if":
        return f"{_words(tree[2])} if {_words(tree[1])}, otherwise {_words(tree[3])}"
    return f"({_words(tree[1])} {dict(gt='above', gate='allows').get(tree[0], tree[0])} {_words(tree[2])})"


def _effect(tree, table, name, lag):
    """Sign of the change in the result when one input rises by its usual spread."""
    column = table.read(name, lag)
    step = np.nanstd(column)
    with np.errstate(all="ignore"):
        moved = _value(tree, lambda n, k: table.read(n, k) + (step if (n, k) == (name, lag) else 0.0))
        return float(np.nansum(moved - _value(tree, table.read)))


def _candidate(tree, table, roles, of, analogy):
    """Name what was built: a class, a link, a rule or a tool, with its BCSO record where it has one."""
    used = sorted({(t[1], t[2]) for t in _parts(tree, "in")})
    made = dict(form="tool", tree=tree, words=_words(tree), record=None)
    if table.classes:
        links = [dict(source=roles[n], relation="BCSOR:102", target="self") for n in dict(used) if n in roles]
        made.update(form="class", record=dict(id="new", parent=roles.get("target"), definition=made["words"], links=links))
    elif of and any(n != of for n, _ in used):
        links = []
        for name in sorted({n for n, _ in used if n != of}):
            lag = max((k for n, k in used if n == name), key=lambda k: abs(_effect(tree, table, name, k)))
            falls = _effect(tree, table, name, lag) < 0
            # Prediction alone supports "contributes to" or "inhibits", unless a like place suggests a closer relation.
            relation = "BCSOR:111" if falls else "BCSOR:025"
            for _, r, flipped, _ in analogy.get(name, ()):
                if not flipped and ACTS_AS.get(r) == ("sub" if falls else "add"):
                    relation = r
                    break
            links.append(dict(source=roles.get(name, name), relation=relation, target=roles.get(of, of),
                              delay=lag + 1, falls=falls))
        made.update(form="link", record=dict(links=links))
    elif any(True for _ in _parts(tree, "gt")):
        made["form"] = "rule"
    return made


def _reuse(name, tool, score, state):
    return Claim("tool", dict(form="existing", name=name, tool=tool, right=score[0], judged=score[1], tried=state), 1.0)


def invent(problem, tools, ontology, trial):
    """tools: {name: candidate}. The Claim is an old tool to use (form "existing", before 1.0) or an invention."""
    if problem.present is None or problem.stuck != "missing_tool":
        return None
    seed = count(1)

    # Did existing tools get a fair try? As they are, and with their constants fitted to this problem.
    table = Table(learning := list(trial(None, LEARN, next(seed))), problem.untrusted)
    trees = {}
    for name, tool in tools.items():
        t = tool.get("tree") if isinstance(tool, dict) else tool
        try:
            check(t)
            trees[name] = t
        except (ValueError, TypeError):
            pass                                              # a tool of another form: the trial knows how to run it
    old = dict(tools)
    if not table.classes and table.n >= MIN_ROWS:
        for name, t in trees.items():
            if any(True for _ in _parts(t, "const")):
                old[name + ", refitted"] = dict(tree=refit(t, table))
    share = RISK / max(1, len(old))
    old_seeds = [next(seed) for _ in LOOKS]
    fair = {}
    for name, tool in old.items():
        works, fair[name] = judge(trial, tool, old_seeds, share)
        if works is not False:                                # it works, or it was never shown to fail
            return _reuse(name, tool, fair[name], "works" if works else "not settled")
    if table.n < MIN_ROWS:
        return None

    # Look for the same mechanism in distant fields.
    roles = next((r["roles"] for r in learning if r.get("roles")), {})
    of = next((r["of"] for r in learning if r.get("of")), None)
    analogy, votes = {}, Counter()
    if roles.get("target") in ontology.labels:
        find = Analogy(ontology)
        for name, role in sorted(roles.items()):
            if name != "target" and name not in problem.untrusted and role in ontology.labels:
                analogy[name] = find.relations(role, roles["target"])
                for v, relation, _, _ in analogy[name]:
                    votes[ACTS_AS.get(relation)] += v
    votes.pop(None, None)
    hinted = tuple(op for op, _ in votes.most_common(2))
    every = ("add", "sub", "mul", "div", "min", "max", "gate")

    # Build, run, and on failure discard and rebuild with more cases and a wider search.
    plans = [(every, 2, {of})] if of and table.history else []
    plans += [(hinted, 2, None)] if hinted else []
    plans += [(every, 2, None), (every, 3, None)]
    risk = RISK / len(plans)
    looked, discarded, own_past = 0, [], {}
    for ops, depth, only in plans:
        tree, size = build(table, ops, depth, only, trees.values())
        looked += size
        if tree is not None and not tree in discarded:
            made = _candidate(tree, table, roles, of, analogy)
            learned = frozenset(_key(r["seen"]) for r in learning)
            seeds = [next(seed) for _ in LOOKS]
            works, new = judge(trial, made, seeds, risk, learned)
            if works:
                # Take it away again, on the same unseen cases: every way of doing without it must fail.
                without = {"nothing": None, **old, **own_past}
                removed = {name: judge(trial, c, seeds, risk, learned) for name, c in without.items()}
                if all(state is False for state, _ in removed.values()):
                    made["evidence"] = dict(
                        fair_try=fair, unseen=new, removed={k: s for k, (_, s) in removed.items()}, seeds=seeds,
                        rebuilds=len(discarded), features=looked, hinted=hinted)
                    made["like"] = {n: [f"{k.source} {k.relation} {k.target}" for *_, k in found[:3]]
                                    for n, found in analogy.items()}
                    return _claim(made, roles, trees, ontology)
            discarded.append(tree)
            if only:                                          # a link is needed only if its target's own past is not enough
                own_past = {"own past": dict(tree=tree)}
        learning += trial(None, LEARN, next(seed))
        table = Table(learning, problem.untrusted)
    return None


def _claim(made, roles, trees, ontology):
    links = (made["record"] or {}).get("links", ()) if made["form"] == "link" else ()
    # If BCSO already holds every one of these links it is recall, not discovery.
    known = bool(links) and all(any(k.relation == n["relation"] and k.target == n["target"]
                                    for k in ontology.out(n["source"])) for n in links)
    used = {t[1] for t in _parts(made["tree"], "in")}
    needs = {roles[n] for n in used | {"target"} if n in roles}
    # The contract has no "link" kind, so a link travels as a "rule". statement["form"] says which it is.
    return Claim("rule" if made["form"] == "link" else made["form"], made, 1.0 if known else None, tuple(sorted(needs)))
