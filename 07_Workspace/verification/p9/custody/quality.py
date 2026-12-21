"""Custodian's cross-check of written deliverables, independent of the worker and formal grader."""
import collections
import csv
import io
import itertools
import operator


def require(value, issue):
    if not value:
        raise ValueError(issue)


def joined(t, phase):
    r = t["rule"][phase]
    documents = {**t["first"]["files"], **(t["later"]["added"] if phase else {})}
    table = {}
    for filename in sorted(r["tables"]):
        for row in csv.DictReader(io.StringIO(documents[filename])):
            record = table.setdefault(row["id"], {})
            record.update({k: int(v) if v.isdecimal() else v for k, v in row.items()})
    arrows = []
    if "diagram" in r:
        arrows = [line.split(" -> ") for line in documents[r["diagram"]].splitlines()]
    return r, table, arrows


def infer(data, r):
    # Complete enumeration over four numeric fields. Is this an identifiable brief?
    predictors = r["predictors"]
    measured = [i for i, row in enumerate(data) if type(row[r["target"]]) is int]
    ops = (operator.add, operator.sub, operator.mul, min, max, lambda x, y: abs(x-y))
    cols = {tuple(d[name] for d in data) for name in predictors}
    pair = {tuple(map(op, x, y)) for x in cols for y in cols for op in ops}
    target = [d[r["target"]] for d in data]
    def fits(col):
        return all(col[i] == target[i] for i in measured)
    require(not any(fits(x) for x in cols | pair), "Simpler law")
    matches = set()
    first = measured[0]
    for col, single in itertools.product(pair, cols):
        for left, right in [(col, single), (single, col)]:
            for op in ops:
                if op(left[first], right[first]) == target[first]:
                    pred = tuple(map(op, left, right))
                    if fits(pred):
                        matches.add(pred)
    require(len(matches) == 1, "Unidentified prediction")
    return next(iter(matches))


def triples(ids, arrows):
    groups = []
    for group in itertools.combinations(ids, 3):
        if all(x not in group or y not in group for x, y in arrows):
            groups.append(frozenset(group))
    largest = frozenset(ids)
    options = set(groups)
    for i, left in enumerate(groups):
        if ids[0] in left:
            for right in groups[i+1:]:
                if not left.isdisjoint(right):
                    continue
                last = largest - (left | right)
                if last in options and min(right) < min(last):
                    yield left, right, last


def optimal(t, phase):
    f = t["family"]
    r, data, arrows = joined(t, phase)
    rows = list(data.values())
    ids = tuple(sorted(data))
    if f == "A":
        selected = []
        for row in rows:
            row[r["measure"]] = row[r["span"]] - row[r["head"]] - row[r["tail"]]
            if (row[r["measure"]] >= r["min_measure"] and row[r["quality"]] >= r["min_quality"]
                 and row[r["gaps"]] + row[r["dropouts"]] <= row[r["allowance"]]
                 and row[r["status"]] == r["accepted"]):
                selected.append(row["id"])
        selected.sort(key=lambda k: data[k][r["sort"]])
    elif f == "B":
        for row in rows:
            row[r["measure"]] = row[r["raw"]] + 2*row[r["pad"]]
        def peak(partition):
            return max(sum(data[k][r["measure"]] for k in s) for s in partition)
        scores = sorted((peak(part), tuple(sorted(tuple(sorted(group)) for group in part)))
                        for part in triples(ids, arrows))
        require(len(scores) >= 2 and scores[0][0] < scores[1][0], "Ambiguous partition")
        for number, group in enumerate(scores[0][1], start=1):
            for k in group:
                data[k]["group"] = number
        selected = list(ids)
    elif f == "C":
        pred = infer(rows, r)
        selected = []
        for row, value in zip(rows, pred, strict=True):
            if row[r["target"]] in ("", "?") and row[r["status"]] == r["accepted"]:
                row[r["target"]] = value
                selected.append(row["id"])
    elif f == "D":
        after = {k: set() for k in ids}
        for a, b in arrows:
            after[b].add(a)
        # Exhaust legal prefix expansions even when multiple prefixes reach an equal state.
        orders = [tuple()]
        for _ in ids:
            orders = [(*path, k) for path in orders for k in ids if k not in path and after[k].issubset(path)]
        def motion(path):
            return sum(abs(data[a][r["measure"]] - data[b][r["measure"]]) for a,b in zip(path,path[1:]))
        scores = sorted((motion(path), path) for path in orders)
        require(len(scores) >= 2 and scores[0][0] < scores[1][0], "Ambiguous sequence")
        selected = list(scores[0][1])
    elif f == "E":
        for row in rows:
            row[r["measure"]] = row[r["base"]] * row[r["factor"]] + row[r["bonus"]]
        pools = collections.defaultdict(list)
        for k in ids:
            pools[data[k][r["category"]]].append(k)
        scored = []
        for choice in itertools.product(*pools.values()):
            if any(a in choice and b in choice for a,b in arrows):
                continue
            expense = sum(data[k][r["cost"]] for k in choice)
            merit = sum(data[k][r["measure"]] for k in choice)
            if expense <= r["budget"]:
                scored.append((-merit, expense, tuple(sorted(choice))))
        scored.sort()
        require(len(scored) >= 2 and scored[0][:2] < scored[1][:2], "Ambiguous selection")
        selected = list(scored[0][2])
    else:
        raise ValueError("Unknown family")
    require(selected, "No service")
    return [[str(data[k][name]) for name in r["columns"]] for k in selected]


def normalized(t, phase, matrix):
    fields = t["rule"][phase]["columns"]
    if t["family"] == "B":
        location = fields.index("group")
        labels = {}
        matrix = sorted([list(row) for row in matrix])
        for row in matrix:
            require(row[location] in ("1", "2", "3"), "Invalid group")
            row[location] = labels.setdefault(row[location], str(len(labels)+1))
    if t["family"] == "E":
        matrix = sorted(matrix)
    return matrix


def project(t, pair):
    verdicts, desired = [], []
    for stage, answer in enumerate(pair):
        r = t["rule"][stage]
        reference = normalized(t, stage, optimal(t, stage))
        desired.append(reference)
        if answer["status"] != "delivered":
            verdicts.append("held")
            continue
        try:
            artifact = answer["artifact"]
            reader = csv.reader(io.StringIO(artifact["content"]), strict=True)
            columns, *rows = reader
            valid = (artifact["name"] == r["name"] and columns == r["columns"] and
                     all(len(row) == len(columns) for row in rows) and
                     normalized(t, stage, rows) == reference)
            verdicts.append("exact" if valid else "mismatch")
        except (csv.Error, IndexError, KeyError, TypeError, ValueError):
            verdicts.append("invalid")
    require(desired[0] != desired[1], "Amendment did not affect optimal delivery")
    return tuple(verdicts)


def reference_check(projects):
    from collections import Counter
    result = Counter()
    for t in projects:
        require(normalized(t, 0, optimal(t, 0)) != normalized(t, 1, optimal(t, 1)), "No substantive revision")
        result[t["family"]] += 1
    return dict(sorted(result.items()))
