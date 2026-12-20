"""Learn a ranking rule for choosing which procedure to admit to a small search."""
from itertools import combinations
import operator

from ...kit.engine import need
from .. import control
from .synthesis import induce, evaluate

# This small language acts on training statistics, with no access to case names or audit targets.
ATOMS = ("correct", "rescued", "disagreed", "lost")
OPS = {"add": operator.add, "subtract": operator.sub, "multiply": operator.mul}


def proposals():
    yield from ATOMS
    for a, b in combinations(ATOMS, 2):
        for op in OPS:
            yield [op, a, b]
        yield ["subtract", b, a]


def shortlist(y, rows, score, limit):
    """Reacquire from empty memory using the rule. Each step sees only support-set behavior."""
    import numpy as np
    reward = y[rows].astype(bool)
    covered = np.zeros(len(rows), dtype=bool)
    selected = []
    for _ in range(limit):
        # Counts keep algebraically equivalent policies tied. Normalizing separately
        # before arithmetic can make floating-point rounding an accidental tie-break.
        stats = {
            "correct": reward.sum(axis=0, dtype=np.int64),
            "rescued": (reward & ~covered[:, None]).sum(axis=0, dtype=np.int64),
            "disagreed": (reward != covered[:, None]).sum(axis=0, dtype=np.int64),
            "lost": (~reward & covered[:, None]).sum(axis=0, dtype=np.int64),
        }
        if type(score) is str:
            priority = stats[score]
        else:
            op, a, b = score
            priority = OPS[op](stats[a], stats[b])
        priority[selected] = np.iinfo(np.int64).min
        index = int(priority.argmax())
        selected.append(index)
        covered |= reward[:, index]
    return selected


def acquire(data, train, rule, limit):
    chosen = shortlist(data[2], train, rule, limit)
    tree, trace = induce(data, train, depth=4, floor=max(3, len(train)//30), penalty=2, allowed=chosen)
    return dict(trees=[tree]), trace, chosen


def invent(data, train, selection, limit):
    """Develop a learner edit on the first episode. Equivalent shortlists share a replay."""
    cache, attempts = {}, []
    for rule in proposals():
        control.checkpoint("Comparing acquisition rules")
        chosen = tuple(shortlist(data[2], train, rule, limit))
        if chosen not in cache:
            tree, _ = induce(data, train, depth=4, floor=max(3, len(train)//30), penalty=2, allowed=chosen)
            cache[chosen] = sum(evaluate(data, tree, selection))
        attempts.append(dict(rule=rule, correct=cache[chosen], order=list(chosen)))
    best = max(attempts, key=lambda r: r["correct"])
    return dict(rule=best["rule"], before=attempts[0]["correct"], after=best["correct"],
                n=len(selection), attempts=attempts, distinct=len(cache), width=limit)


def next_probe(predictions, active, pool, price):
    """Value of one observed outcome under a uniform committee of possible predictors."""
    if not pool or len(active) < 2:
        return None
    from collections import Counter, defaultdict
    need(0 <= price <= 1, "Invalid probe cost.")

    def mistakes(index, members):
        counts = Counter(predictions[index][j] for j in members)
        return len(members) - max(counts.values())

    errors = {i: mistakes(i, active) for i in pool}
    best = None
    for i in pool:
        groups = defaultdict(list)
        for j in active:
            groups[predictions[i][j]].append(j)
        if len(groups) < 2:
            continue
        # Exclude the acquired item itself. Merely buying an answer earns nothing.
        gain = sum(errors[k] - sum(mistakes(k, group) for group in groups.values())
                   for k in pool if k != i) / (len(active) * max(len(pool)-1, 1))
        if gain > price and (best is None or gain > best["value"]):
            best = dict(index=i, value=gain, assumptions=len(active),
                        forecasts=[predictions[i][j] for j in active])
    return best


def probe(model, cases, observe, seal, budget, price):
    from .synthesis import select
    from .terms import context
    predictions = []
    for case in cases:
        symbols, h = context(case)
        predictions.append([symbols[h.evaluate(select(tree, h.features)[0])[0]] for tree in model["trees"]])
    active = list(range(len(model["trees"])))
    pool = list(range(len(cases)))
    log = []
    for _ in range(budget):
        candidate = next_probe(predictions, active, pool, price)
        if not candidate:
            break
        seal(**candidate)
        i = candidate["index"]
        answer = observe(i)
        pool.remove(i)
        if answer is not None:
            active = [j for j in active if predictions[i][j] == answer]
        log.append(dict(candidate, outcome=answer, remaining=len(active)))
    return log
