"""Induce conditional procedures by measured regret on anonymous development contrasts."""
from ...kit.engine import need
from .terms import PROGRAMS, context


def measure(case, target):
    symbols, history = context(case)
    need(target in symbols and len(symbols) >= 2, "Each example needs alternatives and an observed target.")
    answers = [history.evaluate(program)[0] for program in PROGRAMS]
    return history.features, [int(x == symbols.index(target)) for x in answers]


def table(observations):
    import numpy as np
    features, hits = zip(*observations)
    names = sorted(features[0])
    return names, np.array([[f[key] for key in names] for f in features]), np.array(hits, dtype=np.int32)


def induce(data, rows, *, depth=5, floor=12, penalty=4, allowed=None):
    """Search all observed splits and all pairs of terminal procedures via prefix counts."""
    import numpy as np
    names, x, y = data
    choices = np.asarray(allowed if allowed is not None else range(len(PROGRAMS)), dtype=int)
    need(choices.size > 0, "Empty method grammar.")
    scores = y[:, choices]
    trace = []

    def grow(group, level):
        rewards = scores[group]
        totals = rewards.sum(axis=0)
        terminal = int(totals.argmax())
        hits = int(totals[terminal])
        best_score, split = hits + penalty - 1, None
        if level < depth and len(group) >= 2 * floor and hits + penalty <= len(group):
            for col, key in enumerate(names):
                values = x[group, col]
                order = np.argsort(values, kind="stable")
                seq = values[order]
                cuts = np.flatnonzero(seq[:-1] < seq[1:]) + 1
                cuts = cuts[(cuts >= floor) & (len(group) - cuts >= floor)]
                if not len(cuts):
                    continue
                left = rewards[order].cumsum(axis=0)[cuts-1]
                win = left.max(axis=1) + (totals - left).max(axis=1)
                j = int(win.argmax())
                if win[j] > best_score:
                    best_score = int(win[j])
                    i = int(cuts[j])
                    bound = float(seq[i-1] + (seq[i] - seq[i-1])/2)
                    split = key, bound if bound < seq[i] else float(seq[i-1]), group[order[:i]], group[order[i:]]
        method = list(PROGRAMS[choices[terminal]])
        if split is None:
            return dict(use=method)
        key, bound, left_rows, right_rows = split
        trace.append(dict(feature=key, at=bound, n=len(group), incumbent=method,
                          before=hits, after=best_score, left=len(left_rows), right=len(right_rows)))
        return dict(feature=key, at=bound, left=grow(left_rows, level+1), right=grow(right_rows, level+1))

    return grow(np.asarray(rows, dtype=int), 0), trace


def select(tree, features):
    path = []
    while "use" not in tree:
        key = tree["feature"]
        branch = "left" if features[key] <= tree["at"] else "right"
        path.append(dict(feature=key, observed=features[key], at=tree["at"], branch=branch))
        tree = tree[branch]
    return tuple(tree["use"]), path


def evaluate(data, tree, rows):
    names, x, y = data
    return [int(y[i, PROGRAMS.index(select(tree, dict(zip(names, x[i])))[0])]) for i in rows]


def predict(tree, data):
    symbols, history = context(data)
    if len(symbols) < 2:
        return dict(state="abstained", output=None, reason="Only one symbol observed.")
    term, path = select(tree, history.features)
    need(term in PROGRAMS, "Method is outside the checked grammar.")
    tag, tied = history.evaluate(term)
    return dict(state="prediction", output=symbols[tag], procedure=list(term), tied=tied, path=path)
