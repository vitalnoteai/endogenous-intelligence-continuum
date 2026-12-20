"""Admit user-defined problems without exposing labels or identifiers as predicates."""
from collections import defaultdict
import re

from ...kit.engine import digest, need
from ..sources import parse_object
from .evidence import Example, Study, measured

TOKEN = r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,63}"


def names(values, low, high):
    need(type(values) is list and low <= len(values) <= high and
         all(type(v) is str and re.fullmatch(TOKEN, v) for v in values)
         and len(values) == len(set(values)), f"Provide {low}–{high} distinct names.")
    return values


def example(data, study, labeled=False):
    keys = {"nodes", "facts", "links", "start"}
    if labeled:
        keys.update(("group", "answers"))
    need(type(data) is dict and set(data) == keys, "Required case keys are " + ", ".join(sorted(keys)))
    nodes = names(data["nodes"], 1, 128)
    lookup = {node: i for i, node in enumerate(nodes)}

    def refs(items):
        need(type(items) is list and len(items) <= len(nodes) and
             all(type(v) is str and v in lookup for v in items) and len(set(items)) == len(items),
             "Provide distinct members from this case.")
        return sorted(lookup[v] for v in items)

    def table(key, schema):
        need(type(data[key]) is dict and set(data[key]) == set(schema),
             f"Supply exactly the {key} columns " + ", ".join(schema))
        return [data[key][v] for v in schema]

    facts = list(map(refs, table("facts", study.fields)))
    edges = []
    for links in table("links", study.relations):
        need(type(links) is list and len(links) <= 512 and
             all(type(pair) is list and len(pair) == 2 and
                 all(type(v) is str and v in lookup for v in pair) for pair in links), "Invalid links.")
        mapped = sorted({(lookup[a], lookup[b]) for a, b in links})
        need(len(mapped) == len(links), "Duplicate link.")
        edges.append([list(pair) for pair in mapped])
    answers = list(map(refs, table("answers", study.goals))) if labeled else []
    group = names([data["group"]], 1, 1)[0] if labeled else ""
    return Example(group, "", "", [len(nodes), facts, edges], refs(data["start"]), answers, dict(nodes=nodes))


def fingerprint(row):
    """Conservative overlap check invariant to node names, index order and link order.

    Equal color histograms may reject distinct graphs. No labels or group names
    are included, so renamed copies cannot buy additional evaluation evidence.
    """
    n, facts, edges = row.scene
    colors = [digest([i in row.start, *[i in field for field in facts]]) for i in range(n)]
    for _ in range(4):
        neighbors = defaultdict(list)
        for j, pairs in enumerate(edges):
            for a, b in pairs:
                neighbors[a].append((j, 0, colors[b]))
                neighbors[b].append((j, 1, colors[a]))
        colors = [digest([color, sorted(neighbors[i])]) for i, color in enumerate(colors)]
    return digest(sorted(colors))


def collection(raw):
    data = parse_object(raw)
    need(set(data) == {"fields", "relations", "goals", "examples"}, "Supply fields, relations, goals and examples.")
    study = Study(names(data["fields"], 0, 12), names(data["relations"], 0, 3),
                  names(data["goals"], 1, 5), [])
    need(study.fields or study.relations, "Provide observations or relations.")
    need(type(data["examples"]) is list and 8 <= len(data["examples"]) <= 96, "Supply 8–96 labeled cases.")
    cases = set()
    for i, item in enumerate(data["examples"]):
        row = example(item, study, True)
        row.key = str(i + 1)
        key = fingerprint(row)
        need(key not in cases, "Repeated or indistinguishable cases. Supply distinct evidence.")
        cases.add(key)
        study.rows.append(row)
    groups = {row.group for row in study.rows}
    need(len(groups) >= 8, "Supply at least eight independent source groups.")
    return study, sorted(cases)


def comparison(data):
    need(set(data) == {"measures"} and type(data["measures"]) is list and 1 <= len(data["measures"]) <= 128,
         "Supply an array named measures.")
    rows = data["measures"]
    need(all(type(m) is dict and set(m) == {"endpoint", "reference", "probe", "direction"} and
             all(type(m[k]) in (float, int, bool) and abs(m[k]) <= 1e100 for k in ("reference", "probe"))
             for m in rows), "Each measurement needs an endpoint, a reference, a probe and a direction.")
    names([m["endpoint"] for m in rows], 1, 128)
    return Example("", "", "", measured(rows), [], [], data)
