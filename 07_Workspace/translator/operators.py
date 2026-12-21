"""Row-specific finite questions and constructive witnesses of effective inputs."""
import ast
from functools import lru_cache
from itertools import product

from .algebra import ARITH, COMPARE, EXTREMA, evaluate, scalar, tree
from .records import HERE, registry, require, table

DOMAIN = (0,1,2,3,-1)


def infer(node, expected, types):
    if type(node) is ast.Name:
        require(types.setdefault(node.id,expected) == expected, "Port type conflict at "+node.id)
    elif type(node) is ast.Constant:
        require(expected == "number" and type(node.value) is int, "Invalid constant")
    elif type(node) is ast.UnaryOp:
        require((expected == "flag" and type(node.op) is ast.Invert) or
                (expected == "number" and type(node.op) is ast.USub), "Unary type conflict")
        infer(node.operand,expected,types)
    elif type(node) is ast.BinOp:
        require((expected == "number" and type(node.op) in ARITH) or
                (expected == "flag" and type(node.op) in (ast.BitAnd,ast.BitOr)), "Binary type conflict")
        infer(node.left,expected,types)
        infer(node.right,expected,types)
    elif type(node) is ast.Compare and len(node.ops)==1 and type(node.ops[0]) in COMPARE:
        require(expected=="flag", "Expected Boolean comparison")
        infer(node.left,"number",types)
        infer(node.comparators[0],"number",types)
    elif (type(node) is ast.Call and type(node.func) is ast.Name and node.func.id in EXTREMA
          and not node.keywords and len(node.args)>=2 and expected=="number"):
        for part in node.args:
            infer(part,"number",types)
    else:
        raise ValueError("Invalid operator")


@lru_cache(maxsize=1)
def inventory():
    from .records import digest
    require(digest((HERE/"operators.tsv").read_bytes()) ==
            (HERE/"operators.sha256").read_text("ascii").strip(), "Unreviewed operator revision")
    rules = table(HERE/"operators.tsv","\t")
    require(rules.keys()==registry()["classes"].keys(),"Missing or extra class operator")
    for row in rules.values():
        ports = {}
        infer(tree(row["condition"]),"flag",ports)
        row["ports"] = ports
    return rules


@lru_cache(maxsize=1)
def probes():
    results = {}
    for key,row in inventory().items():
        expr = tree(row["condition"])
        types = row["ports"]
        domains = [(False,True) if t=="flag" else DOMAIN for t in types.values()]
        outcomes, pairs = {}, {}
        for values in product(*domains):
            facts = {k:scalar(x) for k,x in zip(types, values)}
            state = evaluate(expr,facts)
            require(type(state) is bool,"Non-Boolean operator "+key)
            outcomes[values] = state
            for i,k in enumerate(types):
                if k in pairs:
                    continue
                for v in domains[i]:
                    other = values[:i]+(v,)+values[i+1:]
                    if outcomes.get(other) == (not state):
                        a,b = (values,other) if state else (other,values)
                        pairs[k] = [dict(zip(types,a)),dict(zip(types,b))]
                        break
        require(types and len(pairs)==len(types),f"{key} ineffective ports {set(types)-set(pairs)}")
        yes,no = pairs[next(iter(types))]
        results[key] = dict(positive=yes,negative=no,witnesses=pairs,valuations=len(outcomes),
                            passes=sum(outcomes.values()))
    return results
