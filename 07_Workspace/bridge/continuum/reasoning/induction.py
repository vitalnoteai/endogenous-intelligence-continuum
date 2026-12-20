"""Isolated relational program induction. The wire format uses positional facts only.

No domain keys, feature names, file paths, verification cases, test code or
arbitrary Python expressions enter this process.
"""
import itertools
import json
import sys


def mask(ids):
    value = 0
    for i in ids:
        value |= 1 << i
    return value


def members(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def structure(raw):
    n, facts, edges = raw
    adjacency = []
    for links in edges:
        forward, reverse = [[] for _ in range(n)], [[] for _ in range(n)]
        for u, v in links:
            forward[u].append(v)
            reverse[v].append(u)
        adjacency.append((forward, reverse))
    return (1 << n) - 1, list(map(mask, facts)), adjacency


def evaluate(code, scene, root, current=0):
    universe, facts, adjacency = scene
    op, *args = code
    if op == "start":
        return root
    if op == "all":
        return universe
    if op == "none":
        return 0
    if op == "field":
        return facts[args[0]]
    if op == "current":
        return current
    if op == "step":
        relations, reverse, base = args
        indices = list(members(evaluate(base, scene, root, current)))
        return mask(j for k in relations for i in indices for j in adjacency[k][reverse][i])
    left = evaluate(args[0], scene, root, current)
    if op == "repeat":
        # Execute the supplied update on each newly produced set. Only new
        # members can enter the next round, so at most n rounds are possible.
        part = left
        while part:
            part = evaluate(args[1], scene, root, part) & ~left
            left |= part
        return left
    if op == "exists":
        return universe if left else 0
    right = evaluate(args[1], scene, root, current)
    if op == "when":
        return right if left else 0
    if op == "union":
        return left | right
    if op == "intersect":
        return left & right
    if op == "except":
        return left & ~right
    raise ValueError("Unknown instruction")


def unite(fields):
    if len(fields) == 1:
        return fields[0]
    half = len(fields) // 2
    return ["union", unite(fields[:half]), unite(fields[half:])]


def size(code):
    return 1 + sum(size(a) for a in code[1:] if isinstance(a, list) and a and isinstance(a[0], str))


def transitions(rows, fields):
    """Search one-step updates, loops, input filters and output projections.

    A category inferred from the discovery labels is just another proposal.
    No edge group, direction, seed, loop condition or return set is required.
    """
    width = len(rows[0][0][2])
    if not width:
        return
    hits = [f for f in fields if any(scene[1][f[1]] & answer for scene, _, answer in rows)]
    predicates = ([unite(hits)] if 1 < len(hits) <= 14 else []) + hits[:10]
    links = [(list(subset), direction) for direction in (0, 1)
             for n in range(1, width + 1) for subset in itertools.combinations(range(width), n)]
    for seed in [["start"], *fields]:
        for subset, direction in links:
            yield ["step", subset, direction, seed]
            yield ["repeat", seed, ["step", subset, direction, ["current"]]]
        for predicate in predicates:
            for subset, direction in links:
                for test in (None, "except", "intersect"):
                    source = [test, ["current"], predicate] if test else ["current"]
                    update = ["step", subset, direction, source]
                    loop = ["repeat", seed, update]
                    if test:
                        yield loop
                    for project in ("intersect", "except"):
                        yield [project, loop, predicate]


def fit(rows, library, budget):
    """Search over sets, conditionals and graph operations with a semantic chart.

    Every complete program is tested on development cases. A counterexample
    eliminates all equivalent partial programs on these cases. Disagreements
    are retained to make failure and later improvement inspectable.
    """
    fields = [["field", i] for i in range(len(rows[0][0][1]))]
    target = tuple(y for _, _, y in rows)
    universe = tuple(scene[0] for scene, _, _ in rows)
    layers = [[] for _ in range(7)]
    attempts, seen, repairs = 0, set(), []
    best, error = None, float("inf")
    cover, covered = [], (0,) * len(rows)
    exact = False

    def consider(program, values, level, refine=True):
        nonlocal best, error, attempts, exact, covered
        attempts += 1
        if values in seen:
            return
        seen.add(values)
        layers[level].append((program, values))
        cost = sum((v ^ y).bit_count() for v, y in zip(values, target))
        if cost < error:
            best, error = program, cost
            exact = cost == 0
            if not exact and len(repairs) < 10:
                i = max(range(len(target)), key=lambda j: (values[j] ^ target[j]).bit_count())
                repairs.append(dict(candidate=program, difference=cost, example=i,
                                    missing=(target[i] & ~values[i]).bit_count(),
                                    extra=(values[i] & ~target[i]).bit_count()))
        # Keep fragments that solve at least one remaining error without
        # introducing a false positive. Test the combined proposal as usual.
        if (refine and not exact and attempts < budget
                and all(not (v & ~y) for v, y in zip(values, target))
                and any(v & ~c for v, c in zip(values, covered))):
            combined = unite(cover + [program])
            if size(combined) <= 63:
                cover.append(program)
                covered = tuple(c | v for c, v in zip(covered, values))
                if len(cover) > 1:
                    consider(combined, covered, level, False)

    def candidates():
        yield from (["none"], ["all"], ["start"])
        yield from library
        yield from fields
        # Leave room for set expressions even when the inputs have many edges.
        yield from itertools.islice(transitions(rows, fields), budget // 3)

    for code in candidates():
        if attempts >= budget or exact:
            break
        values = tuple(evaluate(code, scene, root) for scene, root, _ in rows)
        consider(code, values, 0)
    # Compose discovered fragments as atoms. Track semantic duplicates including
    # ones not caught by syntactic commutativity. No case constants are available.
    def expand(level):
        for a, left in layers[level-1]:
            yield ["exists", a], tuple(u if v else 0 for u, v in zip(universe, left))
        for i in range(level):
            for a, left in layers[i]:
                for b, right in layers[level-1-i]:
                    if left < right:
                        yield ["intersect", a, b], tuple(x & y for x, y in zip(left, right))
                        yield ["union", a, b], tuple(x | y for x, y in zip(left, right))
                    yield ["except", a, b], tuple(x & ~y for x, y in zip(left, right))
                    yield ["when", a, b], tuple(y if x else 0 for x, y in zip(left, right))

    for level in range(1, len(layers)):
        if exact or attempts >= budget:
            break
        for code, values in expand(level):
            if size(code) <= 63:
                consider(code, values, level)
            if exact or attempts >= budget:
                break
    return dict(graph=best, exact=exact, difference=error, visits=attempts, unique=len(seen),
                counterexamples=repairs, nodes=size(best))


def learn(packet):
    scenes = [structure(scene) for scene in packet["structures"]]
    examples = [(scenes[i], mask(start), list(map(mask, answers))) for i, start, answers in packet["examples"]]
    library = list(packet.get("library", []))
    problems = [[(scene, root, ys[i]) for scene, root, ys in examples]
                for i in range(len(examples[0][2]))]
    baseline = [fit(rows, [], packet["budget"]) for rows in problems]
    # Discover the order of work from independent attempts. Earlier,
    # cheaper exact methods become building blocks for unresolved problems.
    def priority(i):
        arm = baseline[i]
        return (not arm["exact"], arm["visits"], arm["nodes"], arm["difference"])

    reports = [None] * len(problems)
    for rank, goal in enumerate(sorted(range(len(problems)), key=priority), start=1):
        rows, cold = problems[goal], baseline[goal]
        warm = fit(rows, library, packet["budget"]) if library else None
        pool = [cold, warm] if warm else [cold]
        # Decisions here use discovery examples only. Both arms are sealed.
        choice = min(pool, key=lambda r: (r["difference"], r["visits"], r["nodes"]))
        if choice["exact"] and choice["graph"] not in library and len(library) < 12:
            library.append(choice["graph"])
        reports[goal] = dict(cold=cold, warm=warm, order=rank,
                             preferred="warm" if choice is warm else "cold")
    return reports


if __name__ == "__main__":
    json.dump(learn(json.load(sys.stdin)), sys.stdout, allow_nan=False)
