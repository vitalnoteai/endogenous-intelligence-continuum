"""Pure-numpy sentence reader for the independent checker (same text as the clean-room rival)."""
import ast

import numpy as np

KINDS = ("Require", "Forbid", "Minimize", "Maximize")
ALLOWED_CALLS = {"abs", "min", "max"}


class Sentence:
    def __init__(self, kind, text, names):
        self.kind = kind
        self.text = text
        self.tree = ast.parse(text, mode="eval").body
        self.scope = sorted({n.id for n in ast.walk(self.tree) if isinstance(n, ast.Name)
                             and n.id not in ALLOWED_CALLS}, key=names.index)


def sentences(goal, names):
    out = []
    for line in goal.splitlines():
        line = line.strip()
        if not line:
            continue
        kind, _, rest = line.partition(" ")
        if kind not in KINDS or not rest.endswith("."):
            raise ValueError(f"unrecognised sentence: {line!r}")
        out.append(Sentence(kind, rest[:-1], names))
    return out


def evaluate(node, env):
    """Evaluate an expression tree on numpy int64 arrays (or scalars) with Python integer semantics."""
    t = type(node)
    if t is ast.Constant:
        if type(node.value) is not int:
            raise ValueError("only integer literals are allowed")
        return np.int64(node.value)
    if t is ast.Name:
        return env[node.id]
    if t is ast.UnaryOp:
        v = evaluate(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
        if isinstance(node.op, ast.Not):
            return (v == 0).astype(np.int64) if isinstance(v, np.ndarray) else np.int64(v == 0)
    if t is ast.BinOp:
        a, b = evaluate(node.left, env), evaluate(node.right, env)
        op = type(node.op)
        if op is ast.Add: return a + b
        if op is ast.Sub: return a - b
        if op is ast.Mult: return a * b
        if op is ast.FloorDiv: return np.floor_divide(a, b)
        if op is ast.Mod: return np.mod(a, b)
    if t is ast.BoolOp:
        vals = [np.asarray(evaluate(v, env)) != 0 for v in node.values]  # all operands evaluated
        acc = vals[0]
        for v in vals[1:]:
            acc = (acc & v) if isinstance(node.op, ast.And) else (acc | v)
        return acc.astype(np.int64)
    if t is ast.Compare:
        if len(node.ops) != 1:
            raise ValueError("comparisons take exactly two arguments")
        a, b = evaluate(node.left, env), evaluate(node.comparators[0], env)
        op = type(node.ops[0])
        r = {ast.Eq: np.equal, ast.NotEq: np.not_equal, ast.Lt: np.less, ast.LtE: np.less_equal,
             ast.Gt: np.greater, ast.GtE: np.greater_equal}[op](a, b)
        return np.asarray(r).astype(np.int64)
    if t is ast.Call and isinstance(node.func, ast.Name) and node.func.id in ALLOWED_CALLS and not node.keywords:
        args = [evaluate(a, env) for a in node.args]
        if node.func.id == "abs" and len(args) == 1:
            return np.abs(args[0])
        if len(args) == 2:
            return (np.minimum if node.func.id == "min" else np.maximum)(*args)
    raise ValueError(f"unsupported syntax: {ast.dump(node)[:80]}")


def tabulate(sentence, domains):
    """Exact table of a sentence over its own scope, shape = domain sizes in scope order."""
    k = len(sentence.scope)
    env = {}
    for i, name in enumerate(sentence.scope):
        shape = [1] * k
        shape[i] = len(domains[name])
        env[name] = np.asarray(domains[name], dtype=np.int64).reshape(shape)
    shape = tuple(len(domains[n]) for n in sentence.scope)
    return np.broadcast_to(np.asarray(evaluate(sentence.tree, env), dtype=np.int64), shape).copy()


def parse(project, change=None):
    domains = {k: list(v) for k, v in project["domains"].items()}
    names = list(domains)
    goal = project["goal"] + ("\n" + change["goal"] if change else "")
    return names, domains, sentences(goal, names)


