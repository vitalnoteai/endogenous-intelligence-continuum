"""Canonical straight-line expressions. There is no host-language interpreter for input."""
import hashlib
import json
import operator

import numpy as np

X = ("x",)
OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,
       "sqrt": np.sqrt, "exp": np.exp, "log": np.log}


def content(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def identity(value):
    return hashlib.sha256(content(value)).hexdigest()


def const(value):
    return ("c", float(value))


def join(op, a, b):
    if op in ("+", "-") and b == const(0):
        return a
    if op == "+" and a == const(0):
        return b
    if op in ("*", "/") and b == const(1):
        return a
    if op == "*" and a == const(1):
        return b
    if op == "*" and (a == const(0) or b == const(0)):
        return const(0)
    if op == "/" and a == b:
        return const(1)
    if a[0] == b[0] == "c":
        return const(OPS[op](a[1],b[1]))
    return op, a, b


def power(v, k):
    if k == 0:
        return const(1)
    if k == 1:
        return v
    if k < 0:
        return join("/", const(1), power(v,-k))
    if k % 2:
        return join("*", v, power(v,k-1))
    half = power(v,k//2)
    return join("*", half, half)


def polynomial(variable, degrees, coeffs):
    terms = sorted(zip(degrees,coeffs,strict=True),reverse=True)
    previous, leading = terms[0]
    result = const(leading)
    for k, coefficient in terms[1:]:
        result = join("+", const(coefficient), join("*", power(variable,previous-k), result))
        previous = k
    return join("*", power(variable,previous), result)


def serialize(tree):
    nodes, seen = [], {}
    def put(expr):
        if expr in seen:
            return seen[expr]
        node = list(expr) if expr[0] in ("c","x") else [expr[0], *[put(arg) for arg in expr[1:]]]
        seen[expr] = len(nodes)
        nodes.append(node)
        return seen[expr]
    put(tree)
    return nodes


def cost(nodes):
    labels = [node[0] for node in nodes]
    return {"ops":len(nodes)-labels.count("x")-labels.count("c"),
            "constants":labels.count("c"), "divides":labels.count("/"),
            "roots":labels.count("sqrt"),"trans":labels.count("exp")+labels.count("log"),
            "unary":sum(labels.count(k) for k in ("sqrt","exp","log"))}


def eligible(nodes, limits):
    counts = cost(nodes)
    return all(counts[k] <= cap for k,cap in limits.items())


def evaluate(nodes, x, dtype=np.float64):
    if not isinstance(nodes,list) or not 1 <= len(nodes) <= 128:
        raise ValueError("Invalid graph size.")
    values = []
    with np.errstate(all="ignore"):
        for node in nodes:
            op, *args = node
            if op == "x" and not args:
                value = np.asarray(x,dtype=dtype)
            elif op == "c" and len(args)==1 and type(args[0]) in (int,float) and np.isfinite(args[0]):
                value = dtype(args[0])
            elif (op in OPS and len(args) == (1 if op in ("exp","log","sqrt") else 2)
                  and all(type(i) is int and 0 <= i < len(values) for i in args)):
                value = OPS[op](*(values[i] for i in args))
            else:
                raise ValueError("Invalid expression edge.")
            values.append(value)
    return values[-1]
