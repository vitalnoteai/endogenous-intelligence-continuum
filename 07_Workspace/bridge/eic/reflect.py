"""Using the ability to learn as a step inside an answer.

Some requests carry their own examples: a list of cases with results and one case without. The rule
then differs from request to request, so the answer is a small investigation of its own, run by the
same solver under a tight limit and remembered by its content.
"""
from collections import OrderedDict
from contextlib import closing

from .values import fill, known, typeof, unify

SECONDS = [1.5]                 # how long to look for the rule inside one request
MEMORY = OrderedDict()          # what was found in given examples, and how long it was looked for: {content: (answer or None, seconds)}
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
    if key in MEMORY and (MEMORY[key][0] is not None or MEMORY[key][1] >= SECONDS[0]):
        answer = MEMORY[key][0]
        if answer is None:
            raise NoRule("I find no rule in the cases it shows")
        return answer[0]
    from .search import ENOUGH
    answer = investigate(pairs, query, library)
    if answer is not None or not ENOUGH[0]:         # a search that was called off has not shown that there is no rule
        MEMORY[key] = answer, SECONDS[0]
    while len(MEMORY) > 4000:
        MEMORY.popitem(last=False)
    if answer is None:
        raise NoRule("I find no rule in the cases it shows")
    return answer[0]


def investigate(pairs, query, library=None):
    """(result, program, spare evidence in bits), or None when nothing earns belief."""
    from . import tactics  # noqa: F401  (a worker that has only given answers so far knows no way of searching yet)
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
    INSIDE[0] += 1
    try:
        with closing(Solver(policy=POLICY[0], library=library or {})) as solver:
            best = min(solver.solve(goal, SECONDS[0]), key=lambda s: s.bits, default=None)
    finally:
        INSIDE[0] -= 1
    if best is None:
        return None
    ok, value = attempt(best.expr, goal.env(goal.known), library)
    return (value, best.expr, goal.evidence() - best.bits) if ok else None


def confirm(pairs, query, value, run):
    """Does the rule behind an answer reproduce every given pair, and the answer itself, when another interpreter runs it?"""
    rule = MEMORY[repr((pairs, query))][0][1]
    return all(run(rule, {"q": a, "k": len(a) if isinstance(a, (tuple, str)) else 0}) == b for a, b in (*pairs, (query, value)))


like_these.bits = lambda payload: 10
like_these.describe = lambda payload, parts: f"whatever rule turns each case in {parts[0]} into its result, applied to {parts[1]}"
