"""Beta, role-blind per-project scoring. Attested time and status are checked at intake."""
import json

def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("Repeated JSON key")
    return d

def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)

def judge(answer, truth, domains, evaluate):
    """evaluate(choice) -> exact score if all goals hold, None if any goal fails."""
    if type(answer) is not dict or set(answer) != {"feasible","optimal","best","choice"}:
        return False, "missing or invalid fields"
    for key in ("feasible","optimal"):
        if type(answer[key]) is not int or answer[key] != truth[key]:
            return False, key
    if truth["feasible"] == 0:
        if answer["best"] is not None or answer["choice"] is not None:
            return False, "empty instance requires null best and choice"
    else:
        if type(answer["best"]) is not int or answer["best"] != truth["best"]:
            return False, "best"
        w = answer["choice"]
        if type(w) is not dict or set(w) != set(domains):
            return False, "choice keys"
        if any(type(x) is not int or x not in domains[k] for k,x in w.items()):
            return False, "choice value"
        if evaluate(w) != truth["best"]:
            return False, "choice fails an obligation or misses the optimum"
    return True, "pass"

def result(initial, change):
    return int(initial[0] is True and change[0] is True)
