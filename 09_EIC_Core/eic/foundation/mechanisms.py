"""What BCSO knows about how things come to fail and recover, as mechanisms that make forecasts.

When a move stops doing what it is said to do, something nobody described may be behind it. BCSO states what such
hidden things do: they are used up, filled again, take time, are set off, are held back. Each of those relations is
one way a hidden value can change with a step. Which of them go together is read from BCSO: only where one class, or a
class and one it is linked to, states both. The result is a proposal with a forecast for every step. It is tried on
what was seen before a rule is searched for from nothing, and it falls with the first forecast that is wrong.
"""
from collections import Counter
from functools import lru_cache

from .. import ontology
from . import uses

# relation -> how one step changes the hidden value `s`; @0 is the step that works on it, @1 the one that answers
RISES = {"BCSOR:023": ("used up a little by each such step", "s + x[@0]"),
         "BCSOR:015": ("used up a little by each such step", "s + x[@0]"),
         "BCSOR:071": ("grows with every step that passes", "s + 1"),
         "BCSOR:070": ("grows with every step that passes", "s + 1")}
FALLS = {"BCSOR:017": ("made whole again by another step", "0 if 0 < x[@1] else {}"),
         "BCSOR:021": ("made good bit by bit by another step", "max(0, {} - x[@1])"),
         "BCSOR:105": ("starts over when it is set off", "0 if 0 < x[@1] else {}"),
         "BCSOR:044": ("starts over when what comes before is done", "0 if 0 < x[@1] else {}")}
HOLDS = {"BCSOR:111": ("held back by one step until another frees it", "(True if 0 < x[@0] else False if 0 < x[@1] else s)", "False"),
         "BCSOR:126": ("two steps work against each other", "(True if 0 < x[@0] else False if 0 < x[@1] else s)", "False"),
         "BCSOR:121": ("turned over by each such step", "((not s) if 0 < x[@0] else s)", "False")}


def _known():
    return _known_in(uses.graph(uses.PROPOSALS))


@lru_cache(maxsize=8)
def _known_in(graph):
    return proposals(graph)


def proposals(graph):
    """(body, start, what BCSO says, how often) for every mechanism BCSO supports, the best supported first."""
    states, near = {}, {}
    for k in graph.links:
        if k.relation != "is_a":
            states.setdefault(k.source, set()).add(k.relation)
            near.setdefault(k.source, set()).add(k.target)
    often = Counter()
    for c, own in states.items():
        around = own.union(*(states.get(d, ()) for d in near[c]))
        for up in own & RISES.keys():
            for down in around & FALLS.keys():
                often[up, down] += 1
        for one in own & HOLDS.keys():
            often[one, None] += 1
    out, bodies = [], {}
    for (a, b), n in often.most_common():
        if b:
            body, start, says = f"({FALLS[b][1].format(RISES[a][1])})", "0", f"{RISES[a][0]}, and {FALLS[b][0]}"
        else:
            says, body, start = HOLDS[a]
        if (body, start) in bodies:
            bodies[body, start][3] += n
            bodies[body, start][4].append((a, b))
            continue
        bodies[body, start] = [body, start, says, n, [(a, b)]]
        out.append(bodies[body, start])
    return sorted(out, key=lambda x: -x[3])


def known(graph=None):
    return [(body, start) for body, start, *_ in (proposals(graph) if graph else _known())]


def explained(hidden):
    """What a hidden value a rule keeps means in BCSO's terms, when it is one of these mechanisms; else None."""
    import re
    for body, start, says, n, relations in _known_in(ontology.load()):         # where a form comes from does not depend on what is switched off
        form = re.escape(body.strip("()").replace(" ", "")).replace("@0", r"\d+").replace("@1", r"\d+")
        if re.fullmatch(form, hidden[0].strip("()").replace(" ", "")) and hidden[1] == start:
            return dict(says=says, relations=[r for pair in relations for r in pair if r], stated_by=n)
    return None
