"""Independent interpreter of the bounded two-link P4 language. No EIC imports."""
import itertools

REDUCERS = ("sum", "min", "max")
OPS = ("abs", "mul", "sub", "lt", "eq")
OPS_IMPL = {
    "abs": lambda x, y: abs(x - y),
    "mul": lambda x, y: x*y,
    "sub": lambda x, y: x-y,
    "lt": lambda x, y: int(x < y),
    "eq": lambda x, y: int(x == y),
}
REDUCE = {"sum": sum, "min": min, "max": max}


def require(condition, why):
    if not condition:
        raise ValueError(why)


def exact(obj, fields):
    require(type(obj) is dict and all(type(key) is str for key in obj)
            and set(obj) == set(fields), "wrong field set")


def number(value, lo, hi):
    require(type(value) is int and lo <= value <= hi, "integer outside declared range")


def vector(values, size):
    require(type(values) is list and len(values) == size, "wrong vector shape")


def programs():
    for red, op, hop, a, b in itertools.product(REDUCERS, OPS, range(1, 5), range(3), range(3)):
        yield dict(reduce=red, op=op, hop=hop, a=a, b=b)


def validate_program(program):
    exact(program, ("reduce", "op", "hop", "a", "b"))
    for key, legal in (("reduce", REDUCERS), ("op", OPS)):
        require(type(program[key]) is str and program[key] in legal, "unknown " + key)
    number(program["hop"], 1, 4)
    number(program["a"], 0, 2)
    number(program["b"], 0, 2)


def validate_graph(graph):
    exact(graph, ("values", "links"))
    values = graph["values"]
    require(type(values) is list and 7 <= len(values) <= 14, "bad node count")
    n = len(values)
    for row in values:
        vector(row, 3)
        number(row[0], 0, 2)
        number(row[1], 1, 20)
        number(row[2], 1, 20)
    vector(graph["links"], 2)
    for arc in graph["links"]:
        vector(arc, n)
        for to in arc:
            number(to, 0, n-1)
    return n


def interpret(program, graph, limit=225):
    validate_program(program)
    n = validate_graph(graph)
    hops, a, b = program["hop"], program["a"], program["b"]
    steps = 2*n*(hops+4)+1
    require(type(limit) is int and limit >= steps, "invalid or insufficient budget")
    values = graph["values"]
    combine, fold = OPS_IMPL[program["op"]], REDUCE[program["reduce"]]
    terms, paths, scores = [], [], []
    for link in graph["links"]:
        arrived, row = [], []
        for i in range(n):
            dest = i
            for _ in range(hops):
                dest = link[dest]
            arrived.append(dest)
            row.append(combine(values[i][a], values[dest][b]))
        paths.append(arrived)
        terms.append(row)
        scores.append(fold(row))
    chosen = None if scores[0] == scores[1] else int(scores[1] > scores[0])
    return dict(scores=scores, label=chosen, paths=paths, terms=terms, steps=steps)
