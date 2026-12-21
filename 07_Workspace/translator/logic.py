"""Four evidence states. Syntax comes only from pinned, whitelisted circuit tables."""
import ast
from functools import lru_cache
from .records import registry, require


TRUE, FALSE, UNKNOWN, CONFLICT = "true", "false", "unknown", "conflict"
BITS = {TRUE:(1,0), FALSE:(0,1), UNKNOWN:(0,0), CONFLICT:(1,1)}
STATE = {v:k for k,v in BITS.items()}
GAPS = {"missing", "stale", "low_confidence", "unknown"}


def status(value):
    if type(value) is bool:
        return TRUE if value else FALSE
    if value is None or (type(value) is str and value in GAPS):
        return UNKNOWN
    require(type(value) is str and value in BITS, "Expected evidence status")
    return value


def negate(a):
    return STATE[BITS[a][::-1]]


def both(a, b):
    p,n = BITS[a]
    q,m = BITS[b]
    return STATE[p & q,n | m]


def either(a, b):
    return negate(both(negate(a), negate(b)))


def conjunction(states):
    value = TRUE
    for x in states:
        value = both(value, x)
    return value


@lru_cache(maxsize=512)
def parse(formula):
    # No evaluation of Python source. Translate into a small postfix instruction set.
    instructions = []
    def emit(node):
        if isinstance(node, ast.Name):
            instructions.append(("read", node.id))
        elif isinstance(node, ast.UnaryOp) and type(node.op) is ast.Invert:
            emit(node.operand)
            instructions.append(("not", None))
        elif isinstance(node, ast.BinOp) and type(node.op) in (ast.BitAnd, ast.BitOr):
            emit(node.left)
            emit(node.right)
            instructions.append(("and" if type(node.op) is ast.BitAnd else "or", None))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
              and node.func.id == "known" and len(node.args) == 1 and not node.keywords):
            emit(node.args[0])
            instructions.append(("known", None))
        else:
            raise ValueError("Unsupported circuit")
    emit(ast.parse(formula, mode="eval").body)
    return tuple(instructions)


def evaluate(formula, facts):
    stack = []
    for opcode, key in parse(formula):
        if opcode == "read":
            stack.append(status(facts.get(key)))
        elif opcode == "not":
            stack.append(negate(stack.pop()))
        elif opcode == "known":
            stack.append(TRUE if stack.pop() == TRUE else FALSE)
        else:
            b, a = stack.pop(), stack.pop()
            stack.append(both(a,b) if opcode == "and" else either(a,b))
    return stack[0]


def inputs(formula):
    return {k for op,k in parse(formula) if op == "read"}


def expression(row):
    if "when" in row:
        return "~(" + row["when"] + ") | (" + row["require"] + ")"
    return row["require"]


@lru_cache(maxsize=1)
def vocabulary():
    data = registry()
    return frozenset().union(*(inputs(expression(row)) for key in ("axioms","predicates","relations")
                         for row in data[key].values())) - data["predicates"].keys()


def interpret(facts):
    data = registry()
    require(type(facts) is dict, "Supply a fact object")
    extra = facts.keys() - vocabulary()
    require(not extra, "Unknown or derived facts " + ", ".join(sorted(extra)))
    results = {k:status(v) for k,v in facts.items()}
    for key, row in sorted(data["predicates"].items()):
        results[key] = evaluate(row["require"], results)
    checks = {}
    for key,row in data["axioms"].items():
        trigger = evaluate(row["when"], results)
        result = either(negate(trigger), evaluate(row["require"], results))
        checks[key] = dict(trigger=trigger, state=result, mode=row["mode"])
    events = []
    if results["P004"] == TRUE:
        events.append("compensation_failed")
    if results["P010"] == TRUE:
        events.append("recovery_unconfirmed")
    if results["P017"] == TRUE:
        events.append("reopen_differential")
    if results.get("deadline_breached") == TRUE:
        events.append("escalate")
    if results["P016"] == TRUE:
        events.append("withhold_or_escalate")
    return dict(predicates={k:results[k] for k in data["predicates"]}, axioms=checks, events=events,
                uncertainty={k:v for k,v in facts.items() if status(v) in (CONFLICT,UNKNOWN)})


def supported(v):
    return type(v) is str and bool(v.strip())


def evidence(e, revision):
    """Only local attestations. Trust in an external witness is never inferred."""
    require(type(e) is dict and set(e) <= {"source","revision","status"}, "Bad evidence shape")
    if not supported(e.get("source")) or e.get("revision") != revision:
        return UNKNOWN
    return status(e.get("status"))


def instance(item, checks):
    """Validate one scoped assertion against its own declaration and numbered obligations."""
    data = registry()
    require(type(item) is dict and set(item) <= {"type","id","context","time","origin","fields","evidence","roles"},
            "Bad instance declaration")
    key = item.get("type")
    require(supported(key) and key in data["classes"], "Unknown class")
    row = data["classes"][key]
    fields, attestations = item.get("fields",{}), item.get("evidence",{})
    require(type(fields) is dict and fields.keys() <= set(row["slots"]), "Unknown field")
    require(type(attestations) is dict and attestations.keys() <= row["clauses"].keys(), "Unknown obligation")
    terms = {k:TRUE if supported(item.get(k)) else UNKNOWN for k in ("context","time","origin","id")}
    roles = item.get("roles", {})
    require(type(roles) is dict and all(supported(k) and supported(v) for k,v in roles.items()),
            "Each declared role needs an evidence reference")
    for name in row["slots"]:
        v = fields.get(name)
        if type(v) is dict and "excluded" in v:
            ok = supported(v.get("excluded")) and supported(v.get("source"))
        else:
            ok = v is not None and (type(v) is not str or bool(v.strip()))
            if name.endswith("[]"):
                ok = type(v) is list
        terms["slot " + name] = TRUE if ok else UNKNOWN
    for name in row["clauses"]:
        terms[name] = evidence(attestations.get(name,{}),row["sha256"])
    for key in row["axioms"]:
        if checks[key]["mode"] == "must":
            terms[key] = checks[key]["state"]
    return dict(state=conjunction(terms.values()), type=row["id"], roles=roles,
                open={k:v for k,v in terms.items() if v != TRUE})


def edge(item, instances):
    """A schema link alone cannot assert the existence of a connection in a case."""
    keys = {"type","from","to","domain","range","context","origin","facts"}
    require(type(item) is dict and set(item) == keys, "Incomplete directed assertion")
    source, target, key = item["from"], item["to"], item["type"]
    require(all(supported(x) for x in (source,target,key)), "Use named endpoints")
    require(key in registry()["relations"], "Unknown relation")
    require(source in instances and target in instances, "Unresolved endpoint")
    row = registry()["relations"][key]
    require(item["domain"] in row["domain"] and item["range"] in row["range"],
            "Incompatible domain or range")
    require(item["domain"] in instances[source]["roles"] and item["range"] in instances[target]["roles"],
            "Endpoint lacks the declared role")
    require(supported(item["origin"]) and supported(item["context"]), "Missing origin or context")
    require(type(item["facts"]) is dict and item["facts"].keys() <= inputs(row["require"]),
            "Unexpected relation input")
    state = conjunction([instances[source]["state"],instances[target]["state"],
                         evaluate(row["require"],item["facts"])])
    return dict(source=source,target=target,relation=key,state=state)


def case(facts, records=(), links=()):
    result = interpret(facts)
    instances = {}
    contexts = set()
    for record in records:
        v = instance(record,result["axioms"])
        require(supported(record.get("id")) and record["id"] not in instances, "Invalid or repeated instance id")
        instances[record["id"]] = v
        if supported(record.get("context")):
            contexts.add(record["context"])
    directed = [edge(item,instances) for item in links]
    contexts.update(item["context"] for item in links)
    require(len(contexts) <= 1, "Use one system context or an explicit separate translation")
    result.update(instances=instances, links=directed)
    terms = [item["state"] for item in [*instances.values(),*directed]] + [
        check["state"] for check in result["axioms"].values()
        if check["mode"]=="must" and check["trigger"] != UNKNOWN]
    result["contract"] = conjunction(terms) if terms else UNKNOWN
    result["unresolved_applicability"] = [
        k for k,v in result["axioms"].items() if v["mode"]=="must" and v["trigger"] == UNKNOWN]
    return result


def paths(links, start, relations):
    """Boolean product of witnessed matrices. No symmetry or causality is inferred."""
    frontier = {start}
    for r in relations:
        require(r in registry()["relations"], "Unknown path relation")
        frontier = {link["target"] for link in links if link["source"] in frontier and
                    link["relation"] == r and link["state"] == TRUE}
    return sorted(frontier)
