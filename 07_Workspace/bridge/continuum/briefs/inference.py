"""Synthesize a missing measurement from independent example rows."""
from ..synthesis import programs, OPS
from .materials import ensure, number


class Effort:
    def __init__(self, trace, cap=1_000_000):
        self.trace = trace
        self.cap = cap

    def spend(self):
        if self.trace["visited"] >= self.cap:
            raise ValueError("The project exhausted its search budget.")
        self.trace["visited"] += 1


def complete(rows, target, effort):
    """Reuse EIC's feature grammar, keeping every simplest consistent prediction."""
    values = list(rows.values())
    blank = {k for k, r in rows.items() if r[target] is None}
    ensure(blank and len(rows) - len(blank) >= 3, "Need blanks and completed examples for inference.")
    features = sorted(h for h in values[0] if h != target and all(type(r[h]) is int for r in values))
    ensure(1 <= len(features) <= 5, "Use one to five complete numeric evidence fields.")
    target_values = [row[target] for row in values]
    operations = {**OPS, "distance": lambda a, b: abs(a-b)}
    observations = [tuple(row[h] for row in values) for h in features]
    winners, differing, first = {}, 0, None
    start = effort.trace["visited"]
    for code in programs(len(features), tuple(operations), (), 2):
        if first is not None and len(code) > first:
            break
        effort.spend()
        stack = []
        for token in code:
            if type(token) is int:
                stack.append(observations[token])
            else:
                b, a = stack.pop(), stack.pop()
                op = operations[token]
                stack.append(tuple(op(x, y) for x, y in zip(a, b)))
        result = stack[0]
        if any(y is not None and x != y for x, y in zip(result, target_values)):
            differing += 1
            continue
        first = len(code)
        winners[result] = winners.get(result, 0) + 1
        if len(winners) == 1 and winners[result] == 1:
            effort.trace["expression"] = [features[t] if type(t) is int else t for t in code]
    effort.trace["experiment"] = dict(field=target, inputs=features, examples=len(rows)-len(blank),
                                      trials=effort.trace["visited"]-start, rejected=differing,
                                      distinct_predictions=len(winners), consistent=sum(winners.values()))
    ensure(winners, "No expression explains the examples.")
    ensure(len(winners) == 1, "Equally simple explanations disagree. Supply another example.")
    for row, value in zip(values, next(iter(winners))):
        row[target] = number(value)
    return blank
