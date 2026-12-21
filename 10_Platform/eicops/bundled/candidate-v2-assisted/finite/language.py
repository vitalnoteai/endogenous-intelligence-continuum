"""A small total expression language. Parsing never executes source text."""
import ast
from dataclasses import dataclass
from keyword import iskeyword
from math import prod
import re

import numpy as np

BOUND = 100_000_000
BINARY = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.FloorDiv: "//", ast.Mod: "%"}
COMPARE = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.Gt: ">", ast.LtE: "<=", ast.GtE: ">="}
OPS = {"+": np.add, "-": np.subtract, "*": np.multiply, "//": np.floor_divide,
       "%": np.remainder, "neg": np.negative, "abs": np.absolute, "min": np.minimum, "max": np.maximum,
       "==": np.equal, "!=": np.not_equal, "<": np.less, ">": np.greater, "<=": np.less_equal,
       ">=": np.greater_equal, "not": np.logical_not, "and": np.logical_and, "or": np.logical_or}


def require(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass(frozen=True)
class Clause:
    role: str
    expr: tuple
    scope: tuple


@dataclass(frozen=True)
class Problem:
    names: tuple
    domains: tuple
    clauses: tuple
    direction: int


def expression(text, names):
    require(len(text) <= 1500 and text.isascii() and re.fullmatch(r"[a-zA-Z_0-9 +*/%<>=!(),\-]+",text),
            "Use integer arithmetic and named choices only.")
    try:
        tree = ast.parse(text, mode="eval")
    except (SyntaxError, ValueError, RecursionError):
        raise ValueError("Cannot parse a requirement.") from None
    require(sum(1 for _ in ast.walk(tree)) <= 160, "Expression too complex.")
    used = set()

    def convert(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            require(abs(node.value) <= BOUND, "Integer literal is out of range.")
            return ("constant", node.value)
        if isinstance(node, ast.Name):
            require(node.id in names, "Undefined variable " + node.id)
            slot = names.index(node.id)
            used.add(slot)
            return ("variable", slot)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.Not)):
            return ("neg" if isinstance(node.op, ast.USub) else "not", convert(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            return (BINARY[type(node.op)], convert(node.left), convert(node.right))
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in COMPARE:
            return (COMPARE[type(node.ops[0])], convert(node.left), convert(node.comparators[0]))
        if isinstance(node, ast.BoolOp):
            result = convert(node.values[0])
            for v in node.values[1:]:
                result = ("and" if isinstance(node.op, ast.And) else "or", result, convert(v))
            return result
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            func = node.func.id
            if len(node.args) == {"abs":1, "min":2, "max":2}.get(func):
                return (func, *(convert(a) for a in node.args))
        raise ValueError("Unsupported operation in a requirement.")
    result = convert(tree.body)
    return result, tuple(sorted(used))


def parse(project, change=None):
    require(type(project) is dict and set(project) == {"domains","goal","context"}, "Invalid project fields.")
    raw = project["domains"]
    require(type(raw) is dict and 1 <= len(raw) <= 48, "Supply 1 to 48 variables.")
    names = tuple(raw)
    for key, values in raw.items():
        require(type(key) is str and re.fullmatch("[a-z][a-z0-9_]{0,23}",key) and not iskeyword(key)
                and key not in ("abs","min","max"), "Invalid variable name.")
        require(type(values) is list and 1 <= len(values) <= 12 and
                all(type(v) is int and abs(v) <= 10000 for v in values) and
                len(values)==len(set(values)), "Use distinct small integers for each domain.")
    domains = tuple(tuple(v) for v in raw.values())
    require(prod(map(len,domains)) <= 10**17, "Too many joint choices for exact accounting.")
    clauses = []
    direction = 0
    if change is not None:
        require(type(change) is dict and set(change)=={"context","goal"}, "Invalid change fields.")
    for part in [project] + ([change] if change is not None else []):
        require(all(type(part[k]) is str and 0 < len(part[k].strip()) <= 60000 for k in ("goal","context")),
                "Provide a short context and a written goal.")
        for line in part["goal"].strip().splitlines():
            match = re.fullmatch(r"(Require|Forbid|Minimize|Maximize) +(.+)\.", line.strip(), re.I)
            require(match, "Use one Require, Forbid, Minimize or Maximize sentence per line.")
            role = match[1].lower()
            if role in ("minimize","maximize"):
                sign = -1 if role=="minimize" else 1
                require(direction in (0,sign), "Conflicting objective directions.")
                direction = sign
            expr, scope = expression(match[2].strip(), names)
            require(prod(len(domains[i]) for i in scope) <= 256000, "A sentence references too many joint values.")
            clauses.append(Clause(role,expr,scope))
            require(len(clauses) <= 256, "Too many sentences.")
        require(direction, "The initial goal needs an objective.")
    return Problem(names,domains,tuple(clauses),direction)


def evaluate(expr, inputs):
    op = expr[0]
    if op=="variable":
        return inputs[expr[1]]
    if op=="constant":
        return np.int64(expr[1])
    args = tuple(evaluate(arg, inputs) for arg in expr[1:])
    if op in ("//","%"):
        require(not np.any(args[1]==0), "Undefined division on a domain value.")
    # Two bounded operands have a product below 10^16. Check every result before reuse.
    value = np.asarray(OPS[op](*args),dtype=np.int64)
    require(not np.any(np.abs(value)>BOUND), "Intermediate result outside the integer bound.")
    return value


def verify_choice(problem, choice):
    require(set(choice)==set(problem.names), "Incomplete witness.")
    values = {}
    for i,name in enumerate(problem.names):
        v = choice[name]
        require(type(v) is int and v in problem.domains[i], "Witness outside domain.")
        values[i] = np.int64(v)
    total = 0
    for clause in problem.clauses:
        value = int(evaluate(clause.expr,values))
        if clause.role in ("require","forbid"):
            require(bool(value)==(clause.role=="require"), "Witness violates a condition.")
        else:
            total += value
    return total
