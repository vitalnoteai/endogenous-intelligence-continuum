"""EIC's command for an outside exam (interface version 2): one JSON object in, exactly one out.

    python3 -m eic.exam [<BCSO graph file>]

  {"packet": ..., "llm_reply": ... or null}  ->  EIC's plan, suspects and prediction (exam_plans.py)
  {"describe": true}                         ->  the BCSO links in use and what is concluded from them

No LLM is called. BCSO is read from the one file and nowhere else, and whether it looks right is never checked: a
wrong graph is used as it stands. Anything unreadable ends in a valid plan that does nothing, with the reason on
standard error.
"""
import json
import sys

from .behaviours import MEANS, REGULATED, rules
from .equations import MEANS as SHOWS, equations
from .ontology import GRAPH, Ontology, load

IDLE = dict(id="idle", move="wait", wait=0, then="end", **{"if": None, "else": "end"})


def number(value, low=-1e15, high=1e15):
    """A finite number in range, or None."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if low <= value <= high else None


def nothing(packet):
    """The safe answer when the packet cannot be used: valid, and it touches nothing."""
    low = high = 0.0
    try:
        key = next(s["id"] for s in packet["signals"] if s.get("key") is True)
        known = [v for v in map(number, packet["history"]["readings"][key]) if v is not None]
        low, high = min(known), max(known)
    except Exception:                                      # whatever is wrong with it, the answer stays valid
        pass
    return dict(suspects=[dict(part="none", chance=1.0)], plan=dict(nodes=[dict(IDLE)]), prediction=dict(low=low, high=high))


def describe(ontology):
    """The links in use here, and each separate thing concluded from them. Nothing else of BCSO is used.

    Two mechanisms read links: the Grounder, for how each role behaves under strain, and the Compiler, for the equations
    of every role the Grounder can give and of the signal that must not fail. An equation that is true by definition,
    such as a store's own, stands on no link and is not listed."""
    found = rules(ontology)
    said = [(f"A signal playing {role} {MEANS[way]}.", links) for (role, way), links in found.items()]
    for role in dict.fromkeys([REGULATED, *(role for role, _ in found)]):
        said += [(f"A signal playing {role} may {'rise' if e.sign > 0 else 'fall'} with {SHOWS[e.shape]}.", e.path)
                 for e in equations(ontology, role) if e.path]
    used = dict.fromkeys(k for _, links in said for k in links)
    return dict(links_used=[[k.source, k.relation, k.target] for k in used], rules=[text for text, _ in said])


def known(graph):
    """BCSO from the file, or no links at all if it cannot be read: the rest still answers."""
    try:
        return load(graph), []
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as fault:
        return Ontology({}, ()), [f"BCSO cannot be read, so no signal gets a role: {type(fault).__name__}: {fault}"]


def answer(text, ontology):
    """(answer, reasons) for the raw input. Never raises."""
    packet = None
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("the input is not one object")
        if data.get("describe") is True:
            return describe(ontology), []
        packet = data.get("packet")
        from .exam_plans import decide                     # only now: a description needs none of the arithmetic
        return decide(packet, data.get("llm_reply"), ontology)
    except Exception as fault:                             # a fault in any part ends in the safe state
        return nothing(packet), [f"doing nothing: {type(fault).__name__}: {fault}"]


def main(graph=GRAPH):
    out, sys.stdout = sys.stdout, sys.stderr               # a stray print must not enter the answer
    ontology, faults = known(graph)
    found, notes = answer(sys.stdin.buffer.read().decode("utf-8", "replace"), ontology)
    for line in faults + notes:
        print(line, file=sys.stderr)
    out.write(json.dumps(found, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:2])
