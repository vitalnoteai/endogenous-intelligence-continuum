"""Scalar reference for the finite researcher language at 14daf41.

Only predict(model, case) is public. Symbols stay as strings. Time indices refer
to the chosen slice of history, with a final index reserved for the query.
"""
from collections import Counter
from math import fsum
import re


_FIELDS = {"age", "x", "dx", "sign", "phase", "lag"}
_STATS = {"concentration", "persistence", "recurrence", "value_order"} | {
    f"{key}_{op}" for key in ("x", "dx", "sign") for op in ("order", "group", "change")
}


def _number(value):
    if type(value) not in (int, float) or not -1e9 <= value <= 1e9:
        raise ValueError("Invalid measurement")
    return float(value) or 0.0


def _feature_name(name):
    if type(name) is not str:
        return False
    if name in ("support", "outside", "repeated"):
        return True
    parts = name.split(" - ")
    if len(parts) > 2:
        return False
    fields = [text.split("/") for text in parts]
    for item in fields:
        if (len(item) != 3 or item[0] not in ("all", "match")
                or item[1] not in ("1", "3") or item[2] not in _STATS):
            return False
    if len(parts) == 1:
        return True
    (a, i, u), (b, j, v) = fields
    return parts[0] > parts[1] and (
        (u == v and (a == b or i == j)) or
        (a == b and i == j and u.endswith("_order") and v == u[:-6] + "_group"))


def _check(node, depth=0):
    if type(node) is not dict or depth > 6:
        raise ValueError("Invalid tree")
    if set(node) == {"use"}:
        expression = node["use"]
        if type(expression) is not list or len(expression) != 5:
            raise ValueError("Invalid expression")
        scope, window, field, limit, rule = expression
        if (scope not in ("all", "match") or type(window) is not int or window not in (1, 3)
                or type(field) is not str or field not in _FIELDS
                or type(limit) is not int or limit not in (0, 1, 3, 7)
                or (field == "age" and limit == 7) or (limit == 1 and rule != "count")
                or rule not in ("count", "sum", "mean", "fit")):
            raise ValueError("Unknown expression")
        return
    if (set(node) != {"feature", "at", "left", "right"} or not _feature_name(node["feature"])
            or type(node["at"]) not in (int, float) or not -1 <= node["at"] <= 1):
        raise ValueError("Invalid split")
    _check(node["left"], depth + 1)
    _check(node["right"], depth + 1)


def _period(labels):
    n = len(labels)
    best = 0.0
    period = 1
    for p in range(1, n // 2 + 1):
        same = sum(labels[i] == labels[i - p] for i in range(p, n))
        fraction = same / (n - p)
        if fraction > best:
            period, best = p, fraction
    return period, best


def _agreement(labels):
    return sum(labels[i] == labels[i - 1] for i in range(1, len(labels))) / max(1, len(labels) - 1)


def _conditional(points, kind):
    if kind == "order":
        return _agreement([s for _, s in sorted(points, key=lambda pair: pair[0])])
    if kind == "group":
        # Count unordered pairs online. Each new point closes all earlier
        # same-key pairs and a subset of same-key, same-response pairs.
        amounts, identical = Counter(), Counter()
        correct = total = 0
        for k, s in points:
            total += amounts[k]
            correct += identical[k, s]
            amounts[k] += 1
            identical[k, s] += 1
        return correct / max(1, total)
    groups = {}
    for k, s in points:
        groups.setdefault(k, []).append(s)
    unmatched = total = 0
    for labels in groups.values():
        half = len(labels) // 2
        if half:
            remaining = Counter(labels[:half])
            remaining.subtract(labels[-half:])
            unmatched += sum(abs(v) for v in remaining.values()) // 2
            total += half
    return unmatched / max(1, total)


def _coordinates(rows, query, field):
    n = len(rows)
    if field == "age":
        return list(enumerate(range(n + 1)))
    if field == "phase":
        period, _ = _period([s for s, _, _ in rows])
        return [(i, i % period) for i in range(n + 1)]
    xs = [x for _, x, _ in rows] + [query]
    if field == "x":
        return list(enumerate(xs))
    # A previous setting or change predicts the response at the *later*
    # observation. There is no coordinate at time zero in these projections.
    result = []
    for i in range(1, n + 1):
        delta = xs[i] - xs[i - 1]
        value = xs[i - 1] if field == "lag" else delta
        if field == "sign":
            value = (delta > 0) - (delta < 0)
        result.append((i, value))
    return result


def _statistic(rows, query, name):
    labels = [s for s, _, _ in rows]
    if name == "concentration":
        return max(Counter(labels).values()) / len(rows)
    if name == "persistence":
        return _agreement(labels)
    if name == "recurrence":
        return _period(labels)[1]
    if name == "value_order":
        return _agreement([s for s, _, _ in sorted(rows, key=lambda row: row[2])])
    field, kind = name.split("_")
    positions = _coordinates(rows, query, field)[:-1]
    return _conditional([(x, labels[i]) for i, x in positions], kind)


def _mass(sample, query, rule):
    n = len(sample)
    if rule == "count":
        return n
    value = fsum(z for _, _, z in sample)
    if rule == "sum":
        return value
    value /= n
    if rule == "fit":
        center = fsum(x for _, x, _ in sample) / n
        denominator = fsum((x - center) ** 2 for _, x, _ in sample)
        if denominator:
            slope = fsum((x - center) * (z - value) for _, x, z in sample) / denominator
            value += (query - center) * slope
    return value


def _vote(rows, query, original, field, limit, rule):
    coordinates = _coordinates(rows, query, field)
    goal = coordinates[-1][1]
    nearest = sorted((abs(x - goal), -i) for i, x in coordinates[:-1])
    if not nearest:
        rows = original
        indices = list(range(len(rows)))
    elif limit:
        indices = [-t for _, t in nearest[:limit]]
    else:
        indices = [-t for gap, t in nearest if field == "age" or gap == nearest[0][0]]
    groups = {}
    for i in indices:
        groups.setdefault(rows[i][0], []).append(i)
    return max(groups, key=lambda s: (_mass([rows[i] for i in groups[s]], query, rule), max(groups[s])))


def predict(model, case):
    """Return the observed symbol selected by the ensemble, or None for a single symbol."""
    if (type(case) is not dict or set(case) != {"events", "query"} or type(case["events"]) is not list
            or not 4 <= len(case["events"]) <= 128):
        raise ValueError("Invalid case")
    q = _number(case["query"])
    rows = []
    last = {}
    for event in case["events"]:
        if (type(event) is not list or len(event) != 3 or type(event[0]) is not str
                or not re.fullmatch(r"[A-Za-z0-9_+.~-]{1,40}", event[0])):
            raise ValueError("Invalid event")
        last[event[0]] = len(rows)
        rows.append((event[0], _number(event[1]), _number(event[2])))
    if len(last) > 32:
        raise ValueError("Too many symbols")
    if len(last) == 1:
        return None
    if (type(model) is not dict or set(model) != {"trees"} or type(model["trees"]) is not list
            or not 1 <= len(model["trees"]) <= 21):
        raise ValueError("Invalid ensemble")

    match = [row for row in rows if row[1] == q]
    windows = {}
    for scope, data in (("all", rows), ("match", match or rows)):
        windows[scope, 1] = data
        windows[scope, 3] = data[-((len(data) + 2) // 3):]
    xs = [x for _, x, _ in rows]
    features = {"outside": float(not min(xs) <= q <= max(xs)), "support": len(match) / len(rows),
                "repeated": 1.0 - len(set(xs)) / len(rows)}

    def feature(name):
        if name not in features:
            if " - " in name:
                a, b = name.split(" - ")
                features[name] = feature(a) - feature(b)
            else:
                scope, window, statistic = name.split("/")
                features[name] = _statistic(windows[scope, int(window)], q, statistic)
        return features[name]

    votes = Counter()
    for node in model["trees"]:
        _check(node)
        while "use" not in node:
            node = node["left"] if feature(node["feature"]) <= node["at"] else node["right"]
        scope, window, field, limit, rule = node["use"]
        votes[_vote(windows[scope, window], q, rows, field, limit, rule)] += 1
    return max(votes, key=lambda symbol: (votes[symbol], last[symbol]))
