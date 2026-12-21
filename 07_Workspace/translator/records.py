"""Cross-check the canonical registry, the secondary graph and each authored source."""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "08_BCSO_Class_Baseline"
RELEASE = SOURCE / "release" / "RC-3.0"
MANIFEST = "ed36d2c6d677f5cc623b5a14abe4cebb414de6e1bcf104d2282f4ccafab2b75e"
GRAPH = "8e545a0a9fb03a426398533e54fa4bd5275c9789f28c6f97d515bf95b54b297f"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(b):
    return sha256(b).hexdigest()


def signature(body):
    return digest(json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def table(path, sep=",", expected=None):
    b = path.read_bytes()
    require(not expected or digest(b) == expected, f"Source changed at {path.name}")
    rows = list(csv.DictReader(io.StringIO(b.decode("utf-8")), delimiter=sep))
    data = {r["id"]: r for r in rows}
    require(len(data) == len(rows), f"Duplicate id in {path.name}")
    return data


def role_set(label):
    return [v.strip().casefold() for v in re.split(r',\s*(?:or\s+|including\s+)?|\s+or\s+', label)]


def bindings(text):
    return [] if text.lower() == "none" else [s.strip() for s in text.split(",")]


def read_record(node, row, parents, edges):
    key = row["id"]
    path = SOURCE / node["record"]
    raw = path.read_bytes()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    start, front, body = text.split("---\n", 2)
    fields = dict(re.findall(r"^([a-z]+): (.+)$", front, re.M))
    require(not start and all(row[k] == fields[k] == node[k] for k in ("id", "label", "module")),
            f"Record header disagrees with registry at {key}")
    require(parents.get(row["parent"], "UPPER:" + row["parent"]) == edges[0]["target"]
            and edges[0]["relation"] == "is_a", f"Parent disagreement at {key}")
    links = re.findall(r"^\s*-\s*(BCSOR:\d+)\s+(BCSO:\d+)\s*\|\s*(.+?)\s*$", front, re.M)
    require(links == [(e["relation"], e["target"], e["note"]) for e in edges[1:]],
            f"Graph lost a relation or reversed it at {key}")
    parts = re.split(r"^## (\d+)\. (.+?)\s*$", body, flags=re.M)
    require(list(map(int, parts[1::3])) == list(range(1, 26)), f"Incomplete sections for {key}")
    sections = {str(i): parts[i*3].strip() for i in range(1, 26)}
    require(all(sections.values()), f"Empty section at {key}")
    slots = list(dict.fromkeys(re.findall(r"`([^`]+)`", sections["5"])))
    require(slots, f"Cannot extract slot declarations for {key}")
    # A slot is an evidence obligation about a declaration, never a value inferred from prose.
    clauses = {}
    for n in (4, 19):
        for i, s in enumerate(re.split(r"\n(?=- )", sections[str(n)]), 1):
            clauses[f"{n}.{i}"] = s.removeprefix("- ").strip()
    return dict(**row, record=node["record"], sha256=digest(raw), slots=slots, clauses=clauses,
                axioms=bindings(fields["constraints"]), predicates=bindings(fields["predicates"]),
                sections=sections, edges=edges)


def compile_sources():
    manifest = (RELEASE / "manifest-sha256.txt").read_bytes()
    require(digest(manifest) == MANIFEST, "Unrecognized RC-3.0 manifest")
    pins = {name: h for h, name in (line.split(maxsplit=1) for line in manifest.decode().splitlines())}

    def canonical(name, count):
        path = RELEASE / (name + "_v3.0.csv")
        out = table(path, expected=pins[path.name])
        require(len(out) == count, f"Partial table {name}")
        return out

    classes = canonical("BCSO_classes", 880)
    tables = dict(relations=canonical("BCSOR_relations", 126),
                  axioms=canonical("A_constraints", 60), predicates=canonical("UBSRL_predicates", 18))
    rules = {}
    for name, items in tables.items():
        circuits = table(HERE / (name + ".tsv"), "\t")
        require(items.keys() == circuits.keys(), f"Missing or extra formulas in {name}")
        for key, row in items.items():
            row.update(circuits[key])
            rules[key] = row
    for r in tables["relations"].values():
        src, tgt = r["domain_range"].split(" -> ")
        r.update(domain=role_set(src), range=role_set(tgt))
    for p in tables["predicates"].values():
        p["basis"] = [k.strip() for k in p["source_basis"].split(";")]
        require(set(p["basis"]) <= classes.keys(), f"Missing basis {p['id']}")
    raw = (SOURCE / "graph" / "bcso_graph.json").read_bytes()
    require(digest(raw) == GRAPH, "Unrecognized graph revision")
    graph = json.loads(raw)
    nodes = {n["id"]: n for n in graph["nodes"]}
    require(nodes.keys() == classes.keys() and len(nodes) == len(graph["nodes"]), "Class graph mismatch")
    require({str(p.relative_to(SOURCE).as_posix()) for p in (SOURCE/"records").glob("M*/BCSO_*.md")}
            == {n["record"] for n in nodes.values()}, "Unindexed record")
    parents = {v["label"]: k for k, v in classes.items()} | {k: k for k in classes}
    edges = defaultdict(list)
    counts = Counter()
    for e in graph["edges"]:
        r = e["relation"]
        if r != "is_a":
            require(r in tables["relations"] and e["target"] in nodes and
                    e["relation_label"] == rules[r]["label"], "Dangling edge")
            counts[r] += 1
        edges[e["source"]].append(e)
    for k, r in tables["relations"].items():
        r["links"] = counts[k]
    require(edges.keys() == nodes.keys(), "Missing or orphaned edges")
    for k, row in classes.items():
        item = read_record(nodes[k], row, parents, edges[k])
        require(set(item["axioms"]) <= tables["axioms"].keys() and
                set(item["predicates"]) <= tables["predicates"].keys(), f"Bad binding at {k}")
        classes[k] = item
    modules = Counter(c["module"] for c in classes.values())
    require(set(modules) == {f"M{i:02}" for i in range(1,29)}, "Missing module")
    for c in classes.values():
        path = []
        target = c["edges"][0]["target"]
        while target in classes:
            require(target not in path, "Cyclic inheritance")
            path.append(target)
            target = classes[target]["edges"][0]["target"]
        c["ancestors"] = path + [target]
    identity = dict(release=MANIFEST, graph=GRAPH, records=signature({k:c["sha256"] for k,c in classes.items()}),
                    rules=signature(rules))
    return dict(classes=classes, **tables, modules=dict(sorted(modules.items())), identity=identity,
                revision=signature(identity))


@lru_cache(maxsize=1)
def registry():
    result = compile_sources()
    expected = json.loads((HERE / "profile.json").read_text("utf-8"))
    require(result["identity"] == expected, "Translator source differs from the derived profile")
    return result
