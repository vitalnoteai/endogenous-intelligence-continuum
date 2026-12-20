"""Isolated vector search over anonymous traces and a typed, growing vocabulary."""
import json
import sys
from itertools import product

import numpy as np


OPS = dict(add=np.add, sub=np.subtract, mul=np.multiply, min=np.minimum, max=np.maximum,
           gap=lambda a, b: np.abs(a - b), equal=lambda a, b: (a == b).astype(float))
BOUND = 1_000_000.


def combine(op, a, b):
    return np.clip(OPS[op](a, b), -BOUND, BOUND)


def register(op, stream, outer=None, right=None):
    out = np.empty_like(stream)
    state = np.zeros_like(stream[0])
    for i in range(len(stream)):
        state = combine(op, state, stream[i])
        if outer is not None:
            state = combine(outer, state, right[i])
        out[i] = state
    return out


def invoke(body, args, library):
    if isinstance(body, str):
        return args[body]
    op, *xs = body
    if op == "scan":
        update, left, right = xs[0]
        value = invoke(right, args, library)
        if left == "prior":
            return register(update, value)
        inner, prior, term = left
        assert prior == "prior"
        return register(inner, invoke(term, args, library), update, value)
    values = [invoke(x, args, library) for x in xs]
    if op in OPS:
        return combine(op, *values)
    local = {"$" + str(i): v for i, v in enumerate(values)}
    return invoke(library[op]["body"], dict(local, unit=args["unit"]), library)


def size(expr):
    return 1 if isinstance(expr, str) else 1 + sum(size(x) for x in expr[1:])


def search(rows, definitions, classes):
    # All prefixes for a given query are evaluated together. No value at time
    # i+1 except the requested setting enters a prediction at time i.
    data = np.asarray(rows, dtype=float).transpose(1, 0, 2)
    targets = data[:, :, 0].astype(int)
    settings, inverse = np.unique(data[:, :, 1], return_inverse=True)
    inverse = inverse.reshape(targets.shape)
    shape = (len(data) - 1, len(rows), len(settings), classes)
    query = settings[None, None, :, None]
    hit = targets[:-1, :, None, None] == np.arange(classes)
    channels = dict(hit=hit, setting=data[:-1, :, 1, None, None], query=query,
                    size=data[:-1, :, 2, None, None], unit=np.ones(1))
    env = {k: np.broadcast_to(v, shape).astype(float) for k, v in channels.items()}
    ts, samples = np.indices((len(data) - 3, len(rows)))
    ts = ts + 2
    keys = (ts, samples, inverse[3:])
    labels = targets[3:]
    truth = labels[..., None] == np.arange(classes)
    recent = np.maximum.accumulate(np.where(hit, np.arange(len(hit))[:, None, None, None], -1), axis=0)
    times = recent[ts, samples, 0]
    visited, board = set(), {}
    counts = {"base": 0, "reuse": 0}
    library = {entry["name"]: entry for entry in definitions}

    def consider(tree, values, origin):
        counts[origin] += 1
        mass = np.maximum(0., values[keys])
        if not np.any(np.ptp(mass, axis=-1)):
            return
        mass += .25
        maxima = mass == mass.max(axis=-1, keepdims=True)
        guesses = np.where(maxima, times, -2).argmax(axis=-1)
        correct = int((guesses == labels).sum())
        p = mass / mass.sum(axis=-1, keepdims=True)
        brier = round(float(np.square(p - truth).sum() / labels.size), 10)
        key = (origin, correct, brier)
        row = dict(tree=tree, cost=size(tree), origin=origin,
                   fit=dict(n=labels.size, correct=correct, brier=brier))
        if key not in board or board[key]["cost"] > row["cost"]:
            board[key] = row

    features = []
    def include(expr, values):
        signature = hash(values.tobytes())
        if signature not in visited:
            visited.add(signature)
            features.append((expr, values))
            consider(expr, values, "base")

    for token, values in env.items():
        include(token, values)
    for op, a, b in product(OPS, env, env):
        include([op, a, b], combine(op, env[a], env[b]))
    # Search update expressions. The operator, inputs and grouping are unknown.
    for expr, values in features:
        for op in OPS:
            tree = ["scan", [op, "prior", expr]]
            consider(tree, register(op, values), "base")
    for op, inner, a, b in product(OPS, OPS, env, env):
        tree = ["scan", [op, [inner, "prior", a], b]]
        consider(tree, register(inner, env[a], op, env[b]), "base")

    # A previously invented scan is now callable on new expressions and can
    # feed another scan. Synthesis has no fixed list of learned operators.
    for entry in definitions[-6:]:
        name, arity = entry["name"], entry["arity"]
        combinations = [(f,) for f in features] if arity == 1 else [
            (a, b) for a, b in product(features, repeat=2) if isinstance(a[0], str) or isinstance(b[0], str)]
        if arity > 2:
            basis = [(x, env[x]) for x in entry["inputs"]]
            combinations = [basis[:i] + [f] + basis[i+1:] for i in range(arity) for f in features]
        for parts in combinations:
            args = {"$" + str(i): v for i, (_, v) in enumerate(parts)}
            stream = invoke(entry["body"], dict(args, unit=env["unit"]), library)
            expr = [name, *(x for x, _ in parts)]
            consider(expr, stream, "reuse")
            if all(isinstance(x, str) for x, _ in parts):
                for op in OPS:
                    consider(["scan", [op, "prior", expr]], register(op, stream), "reuse")
                    for token, values in env.items():
                        consider([op, expr, token], combine(op, stream, values), "reuse")

    def rank(row):
        fit = row["fit"]
        return (fit["brier"] + 1 - fit["correct"] / fit["n"], row["cost"])

    finalists = []
    for group in counts:
        ordered = sorted((r for r in board.values() if r["origin"] == group), key=rank)
        finalists.extend(ordered[:8])
    return dict(tried=counts, finalists=finalists)


if __name__ == "__main__":
    json.dump(search(**json.load(sys.stdin)), sys.stdout, allow_nan=False)
