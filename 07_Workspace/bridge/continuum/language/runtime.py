"""Checked interpreter for discovered operators. No Python generated or evaluated."""
from math import isfinite
from operator import add, mul, sub

from ...kit.engine import digest, need

FIELDS = ("hit", "setting", "query", "size", "unit")
OPS = {"add": add, "sub": sub, "mul": mul, "max": max, "min": min,
       "equal": lambda a, b: float(a == b), "gap": lambda a, b: abs(a - b)}
LIMIT = 1_000_000.0


def nodes(tree):
    return 1 if isinstance(tree, str) else 1 + sum(nodes(t) for t in tree[1:])


def generalize(tree):
    """Lambda-lift an expression. Repeated occurrences share one formal parameter."""
    args = []

    def abstract(term):
        if isinstance(term, list):
            return [term[0], *map(abstract, term[1:])]
        if term not in FIELDS or term == "unit":
            return term
        if term not in args:
            args.append(term)
        return "$" + str(args.index(term))

    body = abstract(tree)
    spec = dict(arity=len(args), body=body)
    key = "F" + digest(spec)[:12]
    return dict(name=key, **spec), [key, *args]


def expand(tree, library):
    """Resolve argument bindings against earlier definitions only, checking expanded cost."""
    remaining = 256
    names = list(library)

    def visit(term, parameters, scope, depth, bound):
        nonlocal remaining
        remaining -= 1
        need(remaining >= 0 and depth <= 24, "Operator expansion limit.")
        if type(term) is str:
            if term in parameters:
                remaining -= nodes(parameters[term])
                need(remaining >= 0, "Operator expansion limit.")
                return parameters[term]
            need(term in FIELDS or (bound and term == "prior"), "Unbound input.")
            return term
        need(type(term) is list and 2 <= len(term) <= 5 and type(term[0]) is str, "Invalid expression.")
        op, *args = term
        if op == "scan":
            need(len(args) == 1, "Invalid register update.")
            return [op, visit(args[0], parameters, scope, depth + 1, True)]
        if op in OPS:
            need(len(args) == 2, "Invalid scalar operator.")
            return [op, *(visit(a, parameters, scope, depth + 1, bound) for a in args)]
        need(op in scope, "Unknown, circular or forward operator reference.")
        entry = library[op]
        definition = dict(arity=entry["arity"], body=entry["body"])
        need("F" + digest(definition)[:12] == op and len(args) == entry["arity"], "Invalid operator binding.")
        values = {"$" + str(i): visit(a, parameters, scope, depth + 1, bound) for i, a in enumerate(args)}
        return visit(entry["body"], values, scope[:scope.index(op)], depth + 1, False)

    return visit(tree, {}, names, 0, False)


def definitions(records):
    library = {}
    need(len(records) <= 24, "Library limit exceeded.")
    for entry in records:
        name = entry["name"]
        need(name not in library and type(entry["arity"]) is int and 1 <= entry["arity"] <= 4,
             "Duplicate or invalid operation.")
        library[name] = entry
        expand([name, *FIELDS[:entry["arity"]]], library)
    return library


def compile_steps(program, library):
    """Compile to arithmetic and register copies only. Registers are local to each call site."""
    code = []
    slots = len(FIELDS)

    def emit(term, prior=None):
        nonlocal slots
        if isinstance(term, str):
            return prior if term == "prior" else FIELDS.index(term)
        op, *children = term
        dst = slots
        slots += 1
        if op == "scan":
            value = emit(children[0], dst)
            code.append((dst, None, value, value))
        else:
            a, b = (emit(child, prior) for child in children)
            code.append((dst, OPS[op], a, b))
        return dst

    root = emit(expand(program, library))
    return code, root, slots


def rank(masses, recent):
    """Use the latest observation among tied classes. Unseen labels have equal prior mass."""
    return max(range(len(masses)), key=lambda j: (masses[j], recent[j]))


def run(compiled, sequence, query, classes):
    code, root, slots = compiled
    memory = [[0.] * slots for _ in range(classes)]
    recent = [-1] * classes
    for i, (answer, setting, size) in enumerate(sequence):
        recent[answer] = i
        masses = []
        for label, cells in enumerate(memory):
            cells[:5] = (float(label == answer), setting, query, size, 1.)
            for dst, fn, a, b in code:
                v = cells[a] if fn is None else fn(cells[a], cells[b])
                cells[dst] = max(-LIMIT, min(LIMIT, v))
            masses.append(max(0., cells[root]) + .25)
        total = sum(masses)
        need(isfinite(total), "Nonfinite prediction.")
        yield rank(masses, recent), [m / total for m in masses]


def predict(compiled, sequence, query, classes=3):
    need(bool(sequence), "Missing history.")
    for result in run(compiled, sequence, query, classes):
        pass
    return result


def evaluate(compiled, sequences, start, classes=3):
    """One-step-ahead loss. A target's setting is known but its label is excluded."""
    n = correct = 0
    loss = 0.
    for rows in sequences:
        for q in sorted({r[1] for r in rows[start:]}):
            for t, (guess, probabilities) in enumerate(run(compiled, rows[:-1], q, classes), 1):
                if t < start or q != rows[t][1]:
                    continue
                target = rows[t][0]
                n += 1
                correct += guess == target
                loss += sum((p - (target == j)) ** 2 for j, p in enumerate(probabilities))
    need(n > 0, "Empty development check.")
    return dict(n=n, correct=correct, brier=round(loss / n, 10))
