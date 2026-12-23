"""Using the ability to learn as a step inside an answer.

Some requests carry their own examples: a list of cases with results and one case without. The rule
then differs from request to request, so the answer is a small investigation of its own, run by the
same solver under a tight limit and remembered by its content.
"""
from collections import OrderedDict
from time import monotonic

from .values import fill, known, typeof, unify

SECONDS = [1.5]
MEMORY = OrderedDict()
POLICY = [None]
INSIDE = [0]


class NoRule(ValueError):
    """The given examples did not reveal a rule."""


def common(values):
    kind = None
    for v in values:
        kind = unify(kind, typeof(v))
    return fill(kind)


def like_these(payload, args, library=None):
    """Learn from (case, result) pairs, then apply what was learned to one more case."""
    pairs, query = args
    if INSIDE[0]:
        raise NoRule("already learning")
    key = repr((pairs, query))
    if key in MEMORY:
        answer = MEMORY[key]
        if answer is None:
            raise NoRule("no rule found in the given examples")
        return answer[0]
    answer = investigate(pairs, query, library)
    MEMORY[key] = answer
    while len(MEMORY) > 4000:
        MEMORY.popitem(last=False)
    if answer is None:
        raise NoRule("no rule found in the given examples")
    return answer[0]


def investigate(pairs, query, library=None):
    """(result, program, spare evidence in bits), or None when nothing earns belief."""
    from .language import attempt
    from .search import Goal
    from .solve import Solver
    if len(pairs) < 2:
        return None
    try:
        given, wanted = common([a for a, _ in pairs] + [query]), common([b for _, b in pairs])
        assert known(given) and known(wanted)
    except (TypeError, AssertionError, ValueError):
        return None
    columns = {"q": [a for a, _ in pairs] + [query]}
    kinds = {"q": given}
    if isinstance(given, tuple) and given[0] == "list":
        columns["k"], kinds["k"] = [len(a) for a in columns["q"]], "int"
    goal = Goal(tuple(columns), kinds, columns, [b for _, b in pairs], wanted, (("int", 0, 3), ("int", 1, 3), ("int", 2, 4)))
    solver = Solver(policy=POLICY[0], library=library or {})
    INSIDE[0] += 1
    try:
        end, found = monotonic() + SECONDS[0], []
        found = solver.solve(goal, SECONDS[0])
    finally:
        INSIDE[0] -= 1
    best = min(found, key=lambda s: s.bits) if found else None
    if best is None:
        return None
    ok, value = attempt(best.expr, goal.env(goal.known), library)
    return (value, best.expr, goal.evidence() - best.bits) if ok else None


like_these.bits = lambda payload: 10
like_these.describe = lambda payload, parts: f"whatever rule turns each case in {parts[0]} into its result, applied to {parts[1]}"
