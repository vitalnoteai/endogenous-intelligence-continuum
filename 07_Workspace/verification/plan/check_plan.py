"""Check the P4–P7 design contract against local sources. No learner or scorer is run."""
import csv
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
ROOT = WORK.parent
ONTOLOGY = ROOT / "08_BCSO_Class_Baseline"
RC = ONTOLOGY / "release/RC-3.0"
MANIFEST = "ed36d2c6d677f5cc623b5a14abe4cebb414de6e1bcf104d2282f4ccafab2b75e"
RUBRIC = {"D": 15, "V": 20, "G": 15, "I": 20, "L": 20, "C": 10}


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def index(path, count, key="id"):
    values = [r[key] for r in rows(path)]
    need(len(values) == len(set(values)) == count and all(values), f"Invalid reference set in {path}")
    return set(values)


def references():
    manifest = RC / "manifest-sha256.txt"
    need(hashlib.sha256(manifest.read_bytes()).hexdigest() == MANIFEST, "Changed RC-3.0 manifest")
    for line in read(manifest).splitlines():
        expected, filename = line.split()
        need(hashlib.sha256((RC / filename).read_bytes()).hexdigest() == expected, filename)
    return {
        "classes": index(RC / "BCSO_classes_v3.0.csv", 880),
        "relations": index(RC / "BCSOR_relations_v3.0.csv", 126),
        "constraints": index(RC / "A_constraints_v3.0.csv", 60),
        "predicates": index(RC / "UBSRL_predicates_v3.0.csv", 18),
        "requirements": index(WORK / "verification/continuum/traceability.csv", 112, "requirement"),
        "operations": index(WORK / "bridge/kit/operations.csv", 60),
    }


def edge_sets():
    graph = json.loads(read(ONTOLOGY / "graph/bcso_graph.json"))
    need(graph["release"] == "BCSO-UBSRL-RC-3.0", "Wrong development graph")
    recorded = {(e["source"], e["relation"], e["target"]) for e in graph["edges"]}
    proposals = rows(HERE / "proposed_edges.csv")
    proposed = {(e["subject"], e["relation"], e["object"]) for e in proposals}
    need(len(proposed) == len(proposals) and not proposed & recorded, "Reconcile edge provenance")
    need(all(e["required_witness"] and e["negative_case"] for e in proposals), "Missing proposed edge test")
    return recorded, proposed


def check_bindings(bindings, refs, recorded, proposed):
    blueprint = read(WORK / "INVENTION.md")
    tests = read(HERE / "ACCEPTANCE.md")
    backlog = read(WORK / "ENGINEERING_BACKLOG.md")
    items = re.findall(r"^### (P[4-7]\.\d+) ", blueprint, re.M)
    need(len(items) == len(set(items)) == 11 and [r["item"] for r in bindings] == items, "Work item mismatch")
    need(re.findall(r"^\| (T\d+) \|", tests, re.M) == [r["test"] for r in bindings], "Test coverage mismatch")
    completed = {"P2", "P3"}
    used = {key: set() for key in refs}
    edges = set()
    for row in bindings:
        item = row["item"]
        need(None not in row and all(row.values()), f"{item} has an empty or unexpected field")
        dependencies = set(row["requires"].split())
        need(dependencies <= completed, f"Unresolved prerequisite for {item}")
        previous = items[items.index(item) - 1] if item != items[0] else "P2"
        need(previous in dependencies and (item != "P4.1" or "P3" in dependencies), f"Broken sequence at {item}")
        for key in refs.keys() - {"relations"}:
            values = set(row[key].split())
            need(values and values <= refs[key], f"{item} has unknown {key} {values - refs[key]}")
            used[key].update(values)
        for edge in row["directed_edges"].split():
            source, relation, target = triple = tuple(edge.split(">"))
            need({source, target} <= set(row["classes"].split()), f"Undeclared class in {edge}")
            need(relation in refs["relations"], f"Unknown relation {relation}")
            need(triple in recorded or triple in proposed, f"Unbound or reversed edge {edge}")
            edges.add(triple)
            used["relations"].add(relation)
        test = row["test"]
        need(test == "T" + item[1:].replace(".", ""), f"{item} points to the wrong exam")
        need(re.search(rf"^\| {re.escape(item)} \|.+\| {test} \|$", backlog, re.M), f"{item} missing in backlog")
        completed.add(item)
    need(proposed <= edges, "Unused proposed edge")
    return used, edges


def check_links(documents):
    count = 0
    for path in documents:
        body = read(path)
        for url in re.findall(r"\]\(([^)]+)\)", body):
            if url.startswith("https://"):
                continue
            filename, _, anchor = url.partition("#")
            target = path.parent / filename if filename else path
            need(target.exists(), f"Broken link from {path.name} to {url}")
            if anchor:
                headings = re.findall("^#+ (.+)$", read(target), re.M)
                slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                need(anchor in slugs, f"Missing section in {url}")
            count += 1
    return count


def check_review():
    review = read(HERE / "REVIEW.md")
    questions = re.findall(r"^\| ([DVGILC]\d+) \|", review, re.M)
    need(questions == [f"{k}{i}" for k, v in RUBRIC.items() for i in range(1, v // 5 + 1)], "Review questions")
    weights = re.findall(r"^\| [^|]+ \| (\d+) \| (\d+) \|", review, re.M)
    need([int(b) for a, b in weights] == [*RUBRIC.values(), 100], "Changed rubric weights")
    need(sum(int(a) for a, b in weights[:-1]) == int(weights[-1][0]) == 60, "Changed prior score")
    plan, backlog, domains = ROOT / "ENGINEERING_PLAN.md", WORK / "ENGINEERING_BACKLOG.md", WORK / "DOMAIN_PLAN.md"
    phases = [str(i) for i in range(13)]
    need(re.findall(r"^##+ P(\d+) ·", read(plan), re.M) == phases, "Program phase list")
    need(re.findall(r"^\| P(\d+) ·", read(backlog), re.M) == phases, "Work order phase list")
    catalog = json.loads(read(ROOT / "06_Competitive_Validation/phase_i/protocols/domains.json"))
    assigned = re.findall(r"^\| (D\d+) ·", read(domains), re.M)
    need(len(assigned) == 30 and assigned == [d["id"] for d in catalog["domains"]], "Domain assignments")
    return check_links([plan, backlog, domains, WORK / "INVENTION.md", HERE / "ACCEPTANCE.md", HERE / "REVIEW.md"])


def main():
    bindings = rows(HERE / "bindings.csv")
    recorded, proposed = edge_sets()
    used, edges = check_bindings(bindings, references(), recorded, proposed)
    links = check_review()
    print("Verified RC-3.0 manifest and design references.", {k: len(v) for k, v in used.items()})
    print(f"Directed edges: {len(edges & recorded)} in development graph, {len(proposed)} proposed.")
    print(f"Checked 13 phases, 30 domain assignments, {len(bindings)} work orders and tests, {links} local links.")
    print("Review coverage: 20 questions across 100 possible points. No score or capability awarded.")


if __name__ == "__main__":
    main()
