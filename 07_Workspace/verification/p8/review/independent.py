"""Exact P8 black-box solver. Inputs consist solely of paid simulator replies.

For every pair of triples build the bipartite graph of their projected inputs
on the fixed design. Two functions agreeing on observed rows have the same
output on each edge, hence on each connected component. verify_design checks
that every possible input corresponds to endpoints in the same component.
Any function of at most three controls may be extended to a function on a
triple by ignoring the other controls. A consistent model therefore exists
and any choice of consistent model predicts every output exactly.
"""
from itertools import combinations

DESIGN = (0, 2, 3, 4, 9, 12, 15, 22, 24, 26, 29, 33, 39, 40, 45, 50, 52, 55, 57, 59, 62)
ADAPTIVE_START = (63, 4, 9, 18, 37, 11, 23, 46, 28, 56, 49, 34)
TRIPLES = tuple(sum(bits) for bits in combinations((1, 2, 4, 8, 16, 32), 3))


def schedule():
    return list(DESIGN)


def verify_design():
    if len(set(DESIGN)) != 21 or not set(DESIGN) <= set(range(64)):
        raise ValueError("design")
    for s in TRIPLES:
        for points in (DESIGN, ADAPTIVE_START):
            if len({s & p for p in points}) != 8:
                raise ValueError("coverage")
    for a, b in combinations(TRIPLES, 2):
        # Compute connectivity using the transitive closure of right neighborhoods.
        reach = {p & a: set() for p in DESIGN}
        for p in DESIGN:
            reach[p & a].add(p & b)
        for origin, vertices in reach.items():
            while True:
                n = len(vertices)
                for others in reach.values():
                    if vertices & others:
                        vertices.update(others)
                if n == len(vertices):
                    break
            if any(p & b not in vertices for p in range(64) if p & a == origin):
                raise ValueError(("ambiguous", a, b, origin))
    return {"triples": len(TRIPLES), "pairs_checked": 190,
            "paid_settings": len(DESIGN), "minimum_general_lower_bound": 16}


def _row(row):
    if type(row) is not list or len(row) != 6:
        raise ValueError("six readings required")
    for pair in row:
        if not (type(pair) is list and len(pair) == 2
                and type(pair[0]) is int and pair[0] >= 0
                and type(pair[1]) is int and pair[1] in (0, 1)):
            raise ValueError("malformed service reading")
    return row


def _fits(points, answers, block):
    for mask in TRIPLES:
        table = {}
        for point, response in zip(points, answers, strict=True):
            key = point & mask
            value = response[block]
            if table.setdefault(key, value) != value:
                break
        else:
            if len(table) != 8:
                raise ValueError("partial design")
            yield [table[i & mask] for i in range(64)]


def _finish(columns):
    if any(c is None for c in columns):
        raise ValueError("inconsistent service")
    forecast = [list(row) for row in zip(*columns, strict=True)]
    choices = [(sum(y[0] for y in row), p)
               for p, row in enumerate(forecast)
               if not any(y[1] for y in row)]
    if not choices:
        raise ValueError("no complete plan")
    return {"setting": min(choices)[1], "forecast": forecast}


def solve(answers):
    if type(answers) is not list or len(answers) != len(DESIGN):
        raise ValueError("wrong number of replies")
    for row in answers:
        _row(row)
    return _finish([next(_fits(DESIGN, answers, block), None) for block in range(6)])


def adaptive(read):
    """Secondary sensitivity only. Calls read one setting at a time."""
    observed = [_row(read(i)) for i in ADAPTIVE_START]
    points = list(ADAPTIVE_START)
    models = [list(_fits(points, observed, k)) for k in range(6)]
    if any(not group for group in models):
        raise ValueError("inconsistent observations")
    while True:
        disagreement = next((p for group in models for model in group[1:]
                             for p in range(64) if model[p] != group[0][p]), None)
        if disagreement is None:
            return dict(_finish([group[0] for group in models]), probes=points)
        if disagreement in points or len(points) == 64:
            raise ValueError("repeated question")
        response = _row(read(disagreement))
        points.append(disagreement)
        for k, group in enumerate(models):
            models[k] = [m for m in group if m[disagreement] == response[k]]
            if not models[k]:
                raise ValueError("inconsistent observations")


if __name__ == "__main__":
    print(verify_design())

