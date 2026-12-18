#!/usr/bin/env python3
"""Check written BCSO records module by module.

Usage:
  python tools/check_module.py M01            # one module
  python tools/check_module.py M01 M02 M03    # several
  python tools/check_module.py --all-written  # every module that has records

Exit status 0 only if every checked module passes.
"""
import argparse
import sys
from collections import defaultdict

import build_graph
import re

from bcso_records import (ALWAYS_REQUIRED, AXIOMS, CHECK, CITATION, CONNECTIONS, EVIDENCE_SECTION,
                          EVIDENCE_TAG, FACT_SECTIONS, GRAPH, JUDGMENT, NOT_WARRANTED, PARAMETERS,
                          MAX_TIER, PREDICATES, REGISTER_ENTRY, SECTIONS, SOURCES, STATUS, all_records,
                          load_classes, load_constraints, load_predicates, load_relations,
                          parse_record, record_path, split_ids)

MIN_REASON_WORDS = 8


def check_record(record, classes, relations, constraints, predicates):
    problems = list(record["errors"])
    fields = record.get("fields", {})
    cid = fields.get("id")
    if cid not in classes:
        return [f"unknown class id {cid!r}"]
    row = classes[cid]
    for key in ("label", "module", "parent"):
        if fields.get(key) != row[key]:
            problems.append(f"front matter {key} {fields.get(key)!r} != release {row[key]!r}")
    sections = record["sections"]
    if record["order"] != list(range(1, len(SECTIONS) + 1)):
        problems.append(f"section order {record['order']} != 1..{len(SECTIONS)}")
    filled = {}
    for number, title in enumerate(SECTIONS, start=1):
        if number not in sections:
            problems.append(f"section {number} ({title}) missing")
            continue
        got_title, body = sections[number]
        if got_title != title:
            problems.append(f"section {number} titled {got_title!r}, expected {title!r}")
        if not body:
            problems.append(f"section {number} is empty")
            continue
        nw = NOT_WARRANTED.match(body)
        if nw:
            if number in ALWAYS_REQUIRED:
                problems.append(f"section {number} ({title}) is required core and may not be 'not warranted'")
            elif len(nw.group(1).split()) < MIN_REASON_WORDS:
                problems.append(f"section {number} 'not warranted' reason under {MIN_REASON_WORDS} words")
        else:
            filled[number] = body

    # identity
    if 1 in sections and " ".join(row["definition"].split()) not in " ".join(sections[1][1].split()):
        problems.append("section 1 does not quote the release definition verbatim")

    # sources: every citation resolves, every register entry is cited, filled fact sections are grounded
    register = {m.group(1): m.group(2) for m in REGISTER_ENTRY.finditer(filled.get(SOURCES, ""))}
    cited = {}
    for number, body in filled.items():
        if number == SOURCES:
            continue
        for m in CITATION.finditer(body):
            cited.setdefault(m.group(1), set()).add(number)
            if not m.group(2):
                problems.append(f"section {number} cites {m.group(1)} without a confidence grade (high/moderate/low)")
        if number in FACT_SECTIONS and not CITATION.search(body) and JUDGMENT not in body:
            problems.append(f"section {number} makes claims with no [S#, grade] citation and no {JUDGMENT} marker")
    for sid in sorted(cited):
        if sid not in register:
            problems.append(f"citation {sid} (sections {sorted(cited[sid])}) is not in the source register")
    for sid in register:
        if sid not in cited:
            problems.append(f"source register entry {sid} is never cited")

    if EVIDENCE_SECTION in filled and not EVIDENCE_TAG.search(filled[EVIDENCE_SECTION]):
        problems.append(f"section {EVIDENCE_SECTION} has claims but no [Evidence: ...] type tag")
    if PARAMETERS in filled:
        rows = [l for l in filled[PARAMETERS].splitlines() if l.strip().startswith("-")]
        if not rows:
            problems.append(f"section {PARAMETERS} has no parameter rows")
        for line in rows:
            cells = [c.strip() for c in line.lstrip(" -").split("|")]
            if len(cells) != 5 or not all(cells):
                problems.append(f"parameter row needs 5 filled cells (name | symbol | value or range | unit | basis): {line.strip()[:60]}")
    if CHECK in filled and not re.search(r"\brefus", filled[CHECK], re.I):
        problems.append(f"section {CHECK} has no refusal case")
    if STATUS in filled and not re.search(r"\bCM[0-5]\b", filled[STATUS]):
        problems.append(f"section {STATUS} states no CM level")

    # registry bindings
    if "constraints" not in fields or "predicates" not in fields:
        problems.append("front matter needs constraints: and predicates: (use none if empty)")
    bound_c, bound_p = split_ids(fields.get("constraints")), split_ids(fields.get("predicates"))
    for aid in bound_c:
        if aid not in constraints:
            problems.append(f"constraint {aid} is not an A-axiom in this release")
        elif aid not in filled.get(AXIOMS, ""):
            problems.append(f"section {AXIOMS} does not explain constraint {aid}")
    for pid in bound_p:
        if pid not in predicates:
            problems.append(f"predicate {pid} is not a UBSRL predicate in this release")
        elif pid not in filled.get(PREDICATES, ""):
            problems.append(f"section {PREDICATES} does not give the role of predicate {pid}")
    for pid, prow in predicates.items():
        if cid in prow["source_basis"] and pid not in bound_p:
            problems.append(f"predicate {pid} {prow['name']} names this class in its source basis but is not bound")

    # links
    seen = set()
    for link in record["links"]:
        key = (link["relation"], link["target"])
        if link["relation"] not in relations:
            problems.append(f"relation {link['relation']} is not a BCSOR relation in this release")
        if link["target"] not in classes:
            problems.append(f"link target {link['target']} is not a real BCSO class")
        if link["target"] == cid:
            problems.append(f"self link via {link['relation']}")
        if key in seen:
            problems.append(f"duplicate link {link['relation']} {link['target']}")
        seen.add(key)
        rel_label = relations.get(link["relation"], {}).get("label", "")
        if " / " in rel_label:
            readings = [r.strip().lower() for r in rel_label.split(" / ")]
            if not any(link["note"].lower().startswith(r + ":") for r in readings):
                problems.append(f"link {link['relation']} -> {link['target']}: two-way relation '{rel_label}' needs the note to start with the reading used ({' or '.join(r + ':' for r in readings)})")
        if link["target"] not in filled.get(CONNECTIONS, ""):
            problems.append(f"section {CONNECTIONS} does not explain link {link['relation']} -> {link['target']}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("modules", nargs="*")
    parser.add_argument("--all-written", action="store_true")
    args = parser.parse_args()
    classes, relations = load_classes(), load_relations()
    constraints, predicates = load_constraints(), load_predicates()
    records = {}
    for path in all_records():
        rec = parse_record(path)
        records[rec.get("fields", {}).get("id")] = rec
    modules = sorted({r["fields"]["module"] for r in records.values() if r.get("fields")}) if args.all_written else args.modules
    if not modules:
        parser.error("name at least one module or use --all-written")

    degree = defaultdict(int)
    for cid, rec in records.items():
        for link in rec["links"]:
            if link["target"] in classes and link["target"] != cid:
                degree[cid] += 1
                degree[link["target"]] += 1

    failed = False
    for module in modules:
        members = [row for row in classes.values() if row["module"] == module]
        problems = defaultdict(list)
        for row in members:
            rec = records.get(row["id"])
            if rec is None:
                problems[row["id"]].append(f"no record (expected {record_path(row).relative_to(GRAPH.parents[1])})")
                continue
            problems[row["id"]].extend(check_record(rec, classes, relations, constraints, predicates))
            if degree[row["id"]] == 0:
                problems[row["id"]].append("unconnected: no link to or from any other BCSO class")
        bad = {k: v for k, v in problems.items() if v}
        nw = sum(1 for row in members if row["id"] in records for n, (t, b) in records[row["id"]]["sections"].items() if NOT_WARRANTED.match(b))
        links = sum(len(records[row["id"]]["links"]) for row in members if row["id"] in records)
        status = "FAIL" if bad else "PASS"
        if not members:
            print(f"{module}: no classes in scope at tier {MAX_TIER}")
            continue
        print(f"{module} {members[0]['module_name']}: {status} ({len(members)} classes, {links} links, {nw} sections marked not warranted)")
        for cid, msgs in sorted(bad.items()):
            for msg in msgs:
                print(f"  {cid} {classes[cid]['label']}: {msg}")
        failed |= bool(bad)

    try:
        graph_text = build_graph.json.dumps(build_graph.build(), indent=2, ensure_ascii=False) + "\n"
        in_sync = GRAPH.exists() and GRAPH.read_text(encoding="utf-8") == graph_text
    except Exception as error:  # report rather than crash
        in_sync, graph_text = False, str(error)
    print("Graph file: " + ("in sync" if in_sync else "OUT OF DATE (run tools/build_graph.py)"))
    failed |= not in_sync
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
