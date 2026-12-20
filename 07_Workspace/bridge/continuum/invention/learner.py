"""Build a prediction procedure from evidence. No family, control or exam IDs enter training."""
from collections import Counter
from math import isfinite

from ...kit.engine import need, digest
from .. import control
from .terms import PROGRAMS, context
from .synthesis import induce, measure, select, table


def examples(rows):
    need(isinstance(rows, list) and 48 <= len(rows) <= 1200, "Use 48 to 1,200 development examples.")
    sample, seen = [], set()
    for i, row in enumerate(rows):
        if i % 50 == 0:
            control.checkpoint(f"Testing compositions · {i} of {len(rows)} histories")
        need(isinstance(row, dict) and set(row) == {"case", "target"}, "Use case and target only.")
        key = digest(row["case"])
        need(key not in seen, "Repeated case.")
        seen.add(key)
        sample.append(measure(row["case"], row["target"]))
    return table(sample)


def fit(data, indices, *, count=11):
    """Construct independent development trees over subsamples of histories and contrasts."""
    import numpy as np
    names, x, hits = data
    rng = np.random.default_rng(91773)
    idx = np.asarray(indices)
    base = [i for i, key in enumerate(names) if " - " not in key]
    trees, gains = [], []
    for i in range(count):
        control.checkpoint(f"Inducing conditional methods · {i+1} of {count}")
        if not i:
            use = idx
            cols = list(range(len(names)))
        else:
            use = rng.choice(idx, max(24, len(idx) * 4 // 5), replace=False)
            pool = base if i % 2 == 0 else range(len(names))
            cols = sorted(rng.choice(pool, max(2, len(pool)*2//3), replace=False))
        view = [names[j] for j in cols], x[:, cols], hits
        tree, trace = induce(view, use, depth=6, floor=max(4, len(use)//64), penalty=max(2, len(use)//200))
        trees.append(tree)
        gains.append(trace)
    return dict(trees=trees), gains


def methods(tree):
    if "use" in tree:
        yield tuple(tree["use"])
        return
    yield from methods(tree["left"])
    yield from methods(tree["right"])


def validate(model, keys):
    """Reject arbitrary operations, unrecognized features and unbounded routing."""
    def visit(t, depth):
        need(type(t) is dict and depth <= 6, "Malformed decision tree.")
        if set(t) == {"use"}:
            need(type(t["use"]) is list and tuple(t["use"]) in PROGRAMS
                 and type(t["use"][1]) is type(t["use"][3]) is int, "Invalid learned expression.")
        else:
            need(set(t) == {"feature", "at", "left", "right"} and type(t["feature"]) is str
                 and t["feature"] in keys and type(t["at"]) in (int, float)
                 and -1 <= t["at"] <= 1 and isfinite(t["at"]), "Invalid learned distinction.")
            visit(t["left"], depth+1)
            visit(t["right"], depth+1)
    need(type(model) is dict and set(model) == {"trees"} and type(model["trees"]) is list
         and 1 <= len(model["trees"]) <= 21, "Invalid candidate.")
    for t in model["trees"]:
        visit(t, 0)


def apply_model(model, case, *, detail=False):
    symbols, history = context(case)
    if len(symbols) < 2:
        return dict(state="abstained", output=None, reason="Only one symbol observed.")
    keys = history.features
    validate(model, keys)
    votes, paths = Counter(), []
    for tree in model["trees"]:
        term, path = select(tree, keys)
        tag, tied = history.evaluate(term)
        votes[tag] += 1
        if detail:
            paths.append(dict(procedure=list(term), path=path, forecast=symbols[tag], tied=tied))
    # Categorical exams require an answer. Disclose ties, using observation order only.
    winner = max((r[0] for r in reversed(history.rows)), key=lambda k: votes[k])
    return dict(state="prediction", output=symbols[winner], paths=paths,
                tied=list(votes.values()).count(votes[winner]) > 1,
                votes={s: votes[i] for i, s in enumerate(symbols)})
