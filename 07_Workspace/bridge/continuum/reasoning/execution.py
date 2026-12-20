"""Independent set interpreter for checking, applying and explaining proposed graphs."""
from ...kit.engine import digest, need


def expression(graph, study):
    """Validate the entire tree, including unexecuted branches, before use."""
    count = 0

    def visit(code, inside=False):
        nonlocal count
        count += 1
        need(count <= 63 and type(code) is list and code and isinstance(code[0], str),
             "Invalid reasoning program.")
        op, *args = code
        arities = dict(start=0, all=0, none=0, field=1, exists=1, when=2, union=2,
                       intersect=2, step=3)
        if inside:
            arities["current"] = 0
        else:
            arities["repeat"] = 2
        arities["except"] = 2
        need(len(args) == arities.get(op), "Unsupported reasoning instruction or arity.")
        if not args:
            return op
        if op == "field":
            need(type(args[0]) is int and 0 <= args[0] < len(study.fields), "Invalid field.")
            return study.fields[args[0]]
        if op == "repeat":
            return "repeat(" + visit(args[0]) + ", " + visit(args[1], True) + ")"
        if op == "step":
            links, reverse, *children = args
            need(type(reverse) is int and reverse in (0, 1) and type(links) is list and links and
                 all(type(i) is int and 0 <= i < len(study.relations) for i in links)
                 and links == sorted(set(links)), "Invalid traversal.")
            edges = " + ".join(study.relations[i] for i in links)
            op += "[" + ("reverse " if reverse else "") + edges + "]"
            args = children
        return op + "(" + ", ".join(visit(a, inside) for a in args) + ")"

    return visit(graph)


class Scene:
    def __init__(self, raw):
        n, facts, links = raw
        self.universe = set(range(n))
        self.fields = list(map(set, facts))
        self.edges = []
        for pairs in links:
            forward, reverse = {}, {}
            for i, j in pairs:
                forward.setdefault(i, set()).add(j)
                reverse.setdefault(j, set()).add(i)
            self.edges.append((forward, reverse))

    def run(self, graph, start, trace=None):
        def execute(code, current=None):
            op, *args = code
            rounds = 0
            if op == "all":
                result = self.universe
            elif op == "none":
                result = set()
            elif op == "start":
                result = set(start)
            elif op == "field":
                result = self.fields[args[0]]
            elif op == "current":
                result = current
            elif op == "step":
                ids, direction, base = args
                nodes = execute(base, current)
                result = {v for k in ids for u in nodes for v in self.edges[k][direction].get(u, ())}
            elif op == "repeat":
                frontier = execute(args[0])
                result = set()
                while frontier:
                    result.update(frontier)
                    frontier = execute(args[1], frontier).difference(result)
                    rounds += 1
            elif op == "exists":
                result = self.universe if execute(args[0], current) else set()
            elif op == "when":
                result = execute(args[1], current) if execute(args[0], current) else set()
            else:
                combine = {"union": set.union, "except": set.difference, "intersect": set.intersection}
                result = combine[op](execute(args[0], current), execute(args[1], current))
            if trace is not None and current is None:
                ids = sorted(result)
                trace.append(dict(operation=op, slot=args[0] if op == "field" else None,
                                  rounds=rounds, count=len(ids), preview=ids[:10], sha256=digest(ids)))
            return result

        return execute(graph)


def evaluate(study, programs, rows, scenes):
    """No access to this scorer from the learner. Count exact sets, including omissions."""
    results = []
    for goal, program in enumerate(programs):
        expression(program, study)
        matches, diff, first = 0, 0, None
        for row in rows:
            actual = scenes[id(row.scene)].run(program, row.start)
            expected = set(row.answers[goal])
            if actual == expected:
                matches += 1
            else:
                diff += len(actual ^ expected)
                if not first:
                    first = dict(case=row.key, domain=row.domain, missing=len(expected - actual),
                                 extra=len(actual - expected))
        results.append(dict(n=len(rows), matches=matches, difference=diff, first_miss=first))
    return results
