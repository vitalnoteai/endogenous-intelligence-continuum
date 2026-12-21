"""Independent answer checker. It shares no code with the runtime it checks.

The witness check re-reads the written sentences with its own evaluator and confirms
that the reported choice satisfies every Require/Forbid and scores exactly 'best'.
"""
from .sentences import parse as ind_parse, tabulate


def check_answer(project, change, answer):
    if not isinstance(answer, dict) or not {"feasible", "best", "optimal", "choice"} <= set(answer):
        return False, "answer lacks feasible/best/optimal/choice"
    names, domains, sents = ind_parse(project, change)
    if answer["feasible"] == 0:
        ok = answer["best"] is None and answer["choice"] is None and answer["optimal"] == 0
        return ok, "infeasible answer consistent" if ok else "infeasible answer carries a witness"
    choice = answer["choice"]
    if not isinstance(choice, dict) or set(choice) != set(names):
        return False, "witness does not assign every variable"
    if any(choice[n] not in domains[n] for n in names):
        return False, "witness value outside its domain"
    total = 0
    for s in sents:
        v = int(tabulate(s, {n: [choice[n]] for n in s.scope}).reshape(-1)[0]) if s.scope else int(tabulate(s, {}))
        if s.kind == "Require" and v == 0:
            return False, f"witness violates: Require {s.text}"
        if s.kind == "Forbid" and v != 0:
            return False, f"witness violates: Forbid {s.text}"
        if s.kind in ("Minimize", "Maximize"):
            total += v
    if total != answer["best"]:
        return False, f"witness scores {total}, answer claims best {answer['best']}"
    if not (1 <= answer["optimal"] <= answer["feasible"]):
        return False, "optimal count outside 1..feasible"
    return True, "witness verified"


def cross_check(project, change, time_limit=120):
    """Second opinion from standard tools (opt_einsum + OR-Tools CP-SAT)."""
    from .independent import solve
    answer, _ = solve(project, change, time_limit=time_limit)
    return {k: answer[k] for k in ("feasible", "best", "optimal")}
