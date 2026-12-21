"""Typed acyclic realization. AST is a parser only. No dynamic Python execution."""
import ast
from fractions import Fraction
from functools import lru_cache
from operator import add, sub, mul, truediv, eq, ne, lt, le, gt, ge
import re

from .records import registry, require

ARITH = {ast.Add:add, ast.Sub:sub, ast.Mult:mul, ast.Div:truediv}
COMPARE = {ast.Eq:eq, ast.NotEq:ne, ast.Lt:lt, ast.LtE:le, ast.Gt:gt, ast.GtE:ge}
EXTREMA = {"min": min, "max":max}


def label(s):
    require(type(s) is str and re.fullmatch("[a-z][a-z0-9_]{0,63}",s) and s not in EXTREMA,
            "Use unique lowercase port names")
    return s


def scalar(x):
    if type(x) is bool:
        return x
    if type(x) is str:
        require(0 < len(x) <= 128, "Use a short category")
        return x
    require(type(x) is int and abs(x) <= 2**53-1, "Use safe integers or an explicit ratio")
    return Fraction(x)


def numeric(v):
    require(type(v) is Fraction, "Numeric port required")
    return v


def logical(v):
    require(type(v) is bool, "Boolean port required")
    return v


@lru_cache(maxsize=1024)
def tree(text):
    require(type(text) is str and 1 <= len(text) <= 384 and text.isascii(), "Invalid expression")
    try:
        expr = ast.parse(text, mode="eval").body
    except (SyntaxError, ValueError, RecursionError):
        raise ValueError("Malformed expression") from None
    require(len(list(ast.walk(expr))) <= 80, "Split this expression into intermediate ports")
    return expr


def evaluate(node, ports):
    if type(node) is ast.Name:
        require(node.id in ports, "Unbound input " + node.id)
        return ports[node.id]
    if type(node) is ast.Constant:
        return scalar(node.value)
    if type(node) is ast.IfExp:
        choose = logical(evaluate(node.test, ports))
        yes, no = evaluate(node.body, ports), evaluate(node.orelse, ports)
        require(type(yes) is type(no), "Incompatible branches")
        return yes if choose else no
    if type(node) is ast.UnaryOp:
        x = evaluate(node.operand, ports)
        if type(node.op) is ast.USub:
            return -numeric(x)
        if type(node.op) is ast.Invert:
            return not logical(x)
    if type(node) is ast.BinOp:
        x, y = evaluate(node.left, ports), evaluate(node.right, ports)
        op = type(node.op)
        if op in (ast.BitAnd, ast.BitOr):
            x, y = logical(x), logical(y)
            return (x and y) if op is ast.BitAnd else (x or y)
        if op in ARITH:
            require(op is not ast.Div or y != 0, "Undefined ratio")
            z = ARITH[op](numeric(x), numeric(y))
            require(max(z.numerator.bit_length(),z.denominator.bit_length()) <= 256, "Ratio out of scope")
            return z
    if type(node) is ast.Compare and len(node.ops) == 1:
        op = type(node.ops[0])
        x, y = evaluate(node.left, ports), evaluate(node.comparators[0],ports)
        require(type(x) is type(y) and op in COMPARE, "Incompatible comparison")
        require(op in (ast.Eq,ast.NotEq) or type(x) is Fraction, "Order requires quantities")
        return COMPARE[op](x,y)
    if (type(node) is ast.Call and type(node.func) is ast.Name and node.func.id in EXTREMA
            and not node.keywords and len(node.args) >= 2):
        return EXTREMA[node.func.id](numeric(evaluate(arg,ports)) for arg in node.args)
    raise ValueError("Expression outside the profile algebra")


def compile_laws(laws):
    require(type(laws) is list and 1 <= len(laws) <= 2048, "Use 1 to 2048 equations")
    rows = []
    for law in laws:
        require(type(law) is list and len(law)==3 and type(law[1]) is str,
                "Each equation needs output, class, and expression")
        port, key, text = law
        require(key in registry()["classes"], "Unknown binding "+key)
        if type(text) is dict:
            from .operators import inventory
            rule = inventory()[key]
            require(text.keys()==rule["ports"].keys(), "Missing or extra "+key+" operator input")
            mapping = {p:label(v) for p,v in text.items()}
            rows.append((label(port),key,(tree(rule["condition"]),mapping)))
        else:
            require(type(text) is str, "Expected a formula or port map")
            rows.append((label(port),key,(tree(text),None)))
    return rows


def realize(rows, *sources):
    ports = {}
    for source in sources:
        require(type(source) is dict, "Supply named inputs")
        for k,v in source.items():
            require(label(k) not in ports, "Conflicting inputs for "+k)
            ports[k] = scalar(v)
    trace = {}
    for k,key,(expr,mapping) in rows:
        require(k not in ports, "Repeated output "+k)
        try:
            local = ports
            if mapping is not None:
                require(all(v in ports for v in mapping.values()), "Unbound operator input")
                local = {p:ports[v] for p,v in mapping.items()}
            value = evaluate(expr,local)
        except ValueError as exc:
            raise ValueError(f"{key} {k} / {exc}") from None
        ports[k] = value
        # Fractions retain full precision in saved JSON and browser renders.
        trace[k] = str(value) if type(value) is Fraction else value
    return ports, trace
