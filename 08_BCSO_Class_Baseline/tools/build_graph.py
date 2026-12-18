#!/usr/bin/env python3
"""Collect parents and links from every written record into graph/bcso_graph.json.

The records are the source of truth for links; this file is generated so the whole
connection layer can be read, diffed and loaded in one place.
"""
import argparse
import json
import sys

from bcso_records import GRAPH, all_records, load_classes, load_relations, parse_record


def build():
    classes = load_classes()
    relations = load_relations()
    labels = {row["label"] for row in classes.values()}
    nodes, edges = [], []
    for path in all_records():
        record = parse_record(path)
        fields = record.get("fields", {})
        cid = fields.get("id")
        if cid not in classes:
            continue
        row = classes[cid]
        nodes.append({"id": cid, "label": row["label"], "module": row["module"], "record": path.relative_to(GRAPH.parents[1]).as_posix()})
        parent = row["parent"]
        parent_id = parent if parent in classes else next((k for k, v in classes.items() if v["label"] == parent), None)
        edges.append({"source": cid, "relation": "is_a", "target": parent_id or f"UPPER:{parent}", "note": "registry parent"})
        for link in record["links"]:
            edges.append({"source": cid, "relation": link["relation"], "relation_label": relations.get(link["relation"], {}).get("label", "UNKNOWN"), "target": link["target"], "note": link["note"]})
    upper = sorted({e["target"] for e in edges if e["target"].startswith("UPPER:")})
    return {
        "description": "BCSO development-layer connection graph generated from records/. Non-normative; built over the canonical RC-3.0 release in release/RC-3.0/.",
        "release": "BCSO-UBSRL-RC-3.0",
        "supersedes": "BCSO-UBSRL-RC-2.2 (archived in archive/RC-2.2/)",
        "release_layer": "RC-3.0",
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": nodes,
        "upper_level_parents": upper,
        "edges": edges,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the graph file is out of date")
    args = parser.parse_args()
    graph = build()
    text = json.dumps(graph, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        current = GRAPH.read_text(encoding="utf-8") if GRAPH.exists() else ""
        if current != text:
            sys.exit("graph/bcso_graph.json is out of date: run tools/build_graph.py")
        print("Graph in sync")
        return
    GRAPH.parent.mkdir(parents=True, exist_ok=True)
    GRAPH.write_text(text, encoding="utf-8")
    print(f"Wrote {GRAPH.name}: {graph['node_count']} nodes, {graph['edge_count']} edges")


if __name__ == "__main__":
    main()
