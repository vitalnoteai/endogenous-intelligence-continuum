"""Anonymous observation graphs. New states expose endpoints reachable through measured links."""
from .language.induction import encode, LABELS
from ..kit.engine import need, digest


def graph_check(graph):
    need(type(graph) is dict and set(graph) == {"values", "links"}, "Unregistered sensor fields.")
    values, links = graph["values"], graph["links"]
    need(type(values) is list and 7 <= len(values) <= 14 and
         all(type(row) is list and len(row) == 3 and all(type(x) is int for x in row)
             and 0 <= row[0] <= 2 and 1 <= row[1] <= 20 and 1 <= row[2] <= 20 for row in values),
         "Invalid observation or unit.")
    n = len(values)
    need(type(links) is list and len(links) == 2 and
         all(type(vector) is list and len(vector) == n and
             all(type(x) is int and 0 <= x < n for x in vector) for vector in links),
         "Unresolved or ambiguous relation.")


def project_stream(graph):
    graph_check(graph)
    return [encode(dict(response=LABELS[s], dose=d, size=z)) for s,d,z in graph["values"]]


def walk(links, depth):
    state = list(range(len(links)))
    for _ in range(depth):
        state = [links[i] for i in state]
    return state


def local_type(program):
    definition = dict(inputs=["response:class3", "dose:grid", "size:grid", "links:2*map(node,node)"],
                      initial="indices(values)", update="state[i] := links[state[i]]",
                      repeat=program["hop"], read=[program["a"], program["b"]],
                      invariant="two total maps over 7..14 nodes",
                      conversion="project_stream discards the maps", effects=[])
    return dict(id="local/"+digest(definition), **definition)
