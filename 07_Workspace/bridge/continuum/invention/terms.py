"""Pure, finite expressions over anonymous observations. There is no caller-supplied code."""
from collections import Counter, defaultdict
from functools import cached_property
from itertools import product
from math import ceil, fsum

from ..language.application import event_rows
from ...kit.engine import need


def grammar():
    """Compose type-compatible projections, orderings, restrictions and reductions."""
    for scope in ("all", "match"):
        for tail in (1, 3):
            for field in ("age", "x", "dx", "sign", "phase", "lag"):
                for take in ((0, 1, 3, 7) if field != "age" else (0, 1, 3)):
                    for reduce in ("count", "sum", "mean", "fit"):
                        if take == 1 and reduce != "count":
                            continue
                        yield scope, tail, field, take, reduce


PROGRAMS = tuple(grammar())


def context(data):
    query, symbols, rows = event_rows(data)
    need(4 <= len(rows) <= 128, "Use 4 to 128 chronological observations for a research case.")
    return symbols, History(rows, query)


def consistency(keys, values):
    groups = defaultdict(Counter)
    for key, value in zip(keys, values, strict=True):
        groups[key][value] += 1
    # Pair agreement excludes self-matches. Singletons contribute no evidence.
    pairs = sum(g.total() * (g.total() - 1) for g in groups.values())
    hits = sum(n * (n - 1) for g in groups.values() for n in g.values())
    return hits / pairs if pairs else 0.


def neighbors(keys, values):
    ordered = [s for _, s in sorted(zip(keys, values, strict=True), key=lambda p: p[0])]
    return sum(a == b for a, b in zip(ordered, ordered[1:])) / max(1, len(ordered)-1)


def lag_fit(values):
    """Infer a lag locally. A lag must have at least two complete repetitions."""
    n = len(values)
    return max(((sum(a == b for a, b in zip(values, values[k:])) / (n-k), -k)
                for k in range(1, n // 2 + 1)), default=(0., -1))


def variation(keys, values):
    """Total variation between early and late outcomes conditional on each key."""
    cells = defaultdict(list)
    for key, value in zip(keys, values, strict=True):
        cells[key].append(value)
    loss = seen = 0
    for labels in cells.values():
        middle = len(labels) // 2
        if middle:
            first, last = Counter(labels[:middle]), Counter(labels[-middle:])
            loss += sum((first - last).values())
            seen += middle
    return loss / max(seen, 1)


class History:
    def __init__(self, rows, q):
        self.rows = rows
        self.q = q
        self.views = {}

    def view(self, scope, tail):
        key = scope, tail
        if key not in self.views:
            sample = self.rows
            if scope == "match":
                sample = [r for r in self.rows if r[1] == self.q] or self.rows
            self.views[key] = View(sample[-ceil(len(sample) / tail):], self.q)
        return self.views[key]

    @cached_property
    def features(self):
        # All decisions use observable, scale-free relationships, never literal symbol IDs.
        q = self.q
        x = [r[1] for r in self.rows]
        features = {"support": x.count(q) / len(x),
                    "outside": float(q < min(x) or q > max(x)),
                    "repeated": 1. - len(set(x)) / len(x)}
        for scope, tail in product(("all", "match"), (1, 3)):
            view = self.view(scope, tail)
            s = view.s
            stats = {"concentration": max(Counter(s).values()) / len(s),
                     "persistence": neighbors(range(len(s)), s),
                     "recurrence": view.lag[0],
                     "value_order": neighbors(view.z, s)}
            for field in ("x", "dx", "sign"):
                keys = view.field(field)
                seen = s if field == "x" else s[1:]
                stats[field + "_order"] = neighbors(keys[:-1], seen)
                stats[field + "_group"] = consistency(keys[:-1], seen)
                stats[field + "_change"] = variation(keys[:-1], seen)
            for name, value in stats.items():
                features[f"{scope}/{tail}/{name}"] = value
        # New typed contrasts are candidate expressions, never mandatory tests.
        base = sorted(key for key in features if "/" in key)
        for i, first in enumerate(base):
            space, window, stat = first.split("/")
            for second in base[:i]:
                other, size, measure = second.split("/")
                comparable = stat == measure and (space == other or window == size)
                paired = (space == other and window == size and stat.endswith("_order")
                          and measure == stat.replace("_order", "_group"))
                if comparable or paired:
                    features[first + " - " + second] = features[first] - features[second]
        return features

    def evaluate(self, term):
        scope, tail, field, take, reduce = term
        view = self.view(scope, tail)
        chosen = view.subset(field, take)
        if not chosen:
            chosen = self.view("all", 1).subset("age", 0)
            view = self.view("all", 1)
        values = []
        for tag, indices in chosen.items():
            if reduce == "count":
                mass = len(indices)
            else:
                z = [view.z[i] for i in indices]
                mass = fsum(z)
                if reduce != "sum":
                    mass /= len(z)
                if reduce == "fit":
                    x = [view.x[i] for i in indices]
                    mean = fsum(x) / len(x)
                    var = fsum((t - mean)**2 for t in x)
                    if var > 0:
                        cov = fsum((t - mean) * (v - mass) for t, v in zip(x, z))
                        mass += (self.q - mean) * (cov / var)
            values.append((mass, max(indices), tag))
        values.sort(reverse=True)
        return values[0][2], len(values) > 1 and values[0][0] == values[1][0]


class View:
    def __init__(self, sample, q):
        self.s, x, self.z = zip(*sample)
        self.x = x + (q,)
        self.columns, self.orders, self.subsets = {}, {}, {}

    @cached_property
    def lag(self):
        return lag_fit(self.s)

    def field(self, name):
        if name not in self.columns:
            if name == "x":
                col = self.x
            elif name == "age":
                col = tuple(range(len(self.x)))
            elif name == "phase":
                col = tuple(i % -self.lag[1] for i in range(len(self.x)))
            elif name == "lag":
                col = self.x[:-1]
            elif name == "dx":
                col = tuple(b - a for a, b in zip(self.x, self.x[1:]))
            elif name == "sign":
                col = tuple((d > 0) - (d < 0) for d in self.field("dx"))
            else:
                raise ValueError("Unknown projection.")
            self.columns[name] = col
        return self.columns[name]

    def subset(self, field, take):
        spec = field, take
        if spec not in self.subsets:
            if field not in self.orders:
                col = self.field(field)
                offset = len(self.x) - len(col)
                self.orders[field] = sorted((abs(k-col[-1]), -i)
                                            for i, k in enumerate(col[:-1], offset))
            ordered = self.orders[field]
            selected = ordered[:take] if take else ordered
            groups = defaultdict(list)
            for distance, pos in selected:
                if not take and field != "age" and distance > ordered[0][0]:
                    break
                groups[self.s[-pos]].append(-pos)
            self.subsets[spec] = groups
        return self.subsets[spec]
