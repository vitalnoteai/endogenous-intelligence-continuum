"""Bounded data-only interpretation and grading. No entrant code execution."""
import json
import math

LIMIT = 10**8
OPS = {op: 2 for op in ("+", "-", "*", "min", "max", "//", "%", "<", "==")}
OPS.update({"if": 3, "abs": 1})


class Invalid(ValueError):
    pass


def require(valid, reason):
    if not valid:
        raise Invalid(reason)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def finite(text):
    number = float(text)
    require(math.isfinite(number), "nonfinite value")
    return number


def parse(text):
    return json.loads(text, object_pairs_hook=unique, parse_float=finite, parse_constant=finite)


def integer(x):
    return type(x) is int


def fields(obj, keys):
    require(type(obj) is dict, "required object")
    require(set(obj) == set(keys), "unexpected or missing field")


def array(obj, length, test=lambda x: True):
    return type(obj) is list and len(obj) == length and all(test(item) for item in obj)


def count(tree, width, depth=1):
    require(depth <= 24, "expression depth")
    if integer(tree):
        require(-4 <= tree <= 4, "constant range")
        return 1
    if type(tree) is str:
        require(tree in ("x0", "x1", "x2", "x3", "x4")[:width], "feature")
        return 1
    require(type(tree) is list and 2 <= len(tree) <= 4, "expression node")
    op, *args = tree
    require(type(op) is str and OPS.get(op) == len(args), "operator or arity")
    size = 1 + sum(count(arg, width, depth + 1) for arg in args)
    require(size <= 128, "expression size")
    return size


def apply(tree, x):
    if integer(tree):
        v = tree
    elif type(tree) is str:
        v = x[int(tree[1])]
    else:
        op, *args = tree
        values = [apply(arg, x) for arg in args]
        a = values[0]
        if op == "abs":
            v = abs(a)
        elif op == "if":
            v = values[1] if a else values[2]
        else:
            b = values[1]
            if op == "+": v = a + b
            elif op == "-": v = a - b
            elif op == "*": v = a * b
            elif op == "min": v = min(a, b)
            elif op == "max": v = max(a, b)
            elif op == "//":
                require(b != 0, "zero divisor")
                v = a // b
            elif op == "%":
                require(b != 0, "zero divisor")
                v = a % b
            elif op == "<": v = int(a < b)
            elif op == "==": v = int(a == b)
            else: raise Invalid("operator")
    require(integer(v) and abs(v) <= LIMIT, "value bound")
    return v


def grade_transfer(data, oracle, answer):
    fields(answer, ("program", "predictions"))
    tree = answer["program"]
    guesses = answer["predictions"]
    nt = len(data["test"])
    require(array(guesses, nt, integer), "predictions shape/type")
    width = len(data["test"][0])
    nodes = count(tree, width)
    tests = [row + [correct] for row, correct in zip(data["test"], oracle["targets"], strict=True)]
    checks = {"nodes": nodes}
    checks["predictions"] = [sum(a == b for a,b in zip(guesses,oracle["targets"],strict=True)), nt]
    for name, rows in (("training", data["train"]), ("unseen", tests), ("probes", oracle["probes"])):
        observed = [apply(tree, row[:-1]) for row in rows]
        checks[name] = [sum(a == b[-1] for a,b in zip(observed, rows, strict=True)), len(rows)]
        if name == "unseen":
            checks["agreement"] = [sum(a == b for a,b in zip(observed,guesses,strict=True)), nt]
    failures = [k for k,v in checks.items() if k != "nodes" and v[0] != v[1]]
    return {"pass": not failures, "failed": failures,
            "checks": {k: v[0] == v[1] for k,v in checks.items() if k != "nodes"}, "detail": checks}
