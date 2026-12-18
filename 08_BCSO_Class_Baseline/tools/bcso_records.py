"""Shared parsing for BCSO class records (standard library only)."""
import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
FROZEN = BASE / "frozen_core"
RECORDS = BASE / "records"
GRAPH = BASE / "graph" / "bcso_graph.json"

SECTIONS = [
    "Identity",                                    # 1  core
    "Ontological category",                        # 2
    "Scope and distinctions",                      # 3  core
    "Necessary conditions",                        # 4
    "Required attributes",                         # 5
    "Connections",                                 # 6  core
    "Domain profile bindings",                     # 7
    "Physiological exemplar",                      # 8
    "Failure and pathophysiology",                 # 9
    "Observables and measurement",                 # 10
    "Temporal behaviour",                          # 11
    "Clinical reasoning use",                      # 12
    "Intervention and pharmacological evidence",   # 13
    "Non-biological realization",                  # 14
    "Mathematical representation",                 # 15 core
    "Parameters and ranges",                       # 16
    "Computational realization",                   # 17 core
    "Predicate roles",                             # 18
    "Executable check",                            # 19
    "Falsifier",                                   # 20 core
    "Competency questions",                        # 21
    "Axiom bindings",                              # 22
    "Source register",                             # 23
    "Known gaps and limitations",                  # 24
    "Status and claim maturity",                   # 25 core
]
CORE = {1, 3, 6, 15, 17, 20, 25}
ALWAYS_REQUIRED = CORE
(CONNECTIONS, EVIDENCE_SECTION, PARAMETERS, PREDICATES, CHECK, AXIOMS, SOURCES, STATUS) = (6, 13, 16, 18, 19, 22, 23, 25)
FACT_SECTIONS = set(range(7, 15)) | {16}   # filled ones must cite a source or declare authoring judgment
NOT_WARRANTED = re.compile(r"^\s*Not warranted:\s*(.*)$", re.S | re.I)
CITATION = re.compile(r"\[(S\d+)(?:,\s*(high|moderate|low))?\]")
JUDGMENT = "[authoring judgment]"
REGISTER_ENTRY = re.compile(r"^\s*-\s*(S\d+):\s*(.+)$", re.M)
EVIDENCE_TAG = re.compile(r"\[Evidence: (guideline|RCT|observational|mechanistic|expert consensus)\]")
LINK = re.compile(r"^\s*-\s*(BCSOR:\d{3})\s+(BCSO:\d{4})\s*\|\s*(.+?)\s*$")


def load_classes():
    with open(FROZEN / "BCSO_classes_v2.2.csv", newline="", encoding="utf-8") as handle:
        return {row["id"]: row for row in csv.DictReader(handle)}


def load_constraints():
    with open(FROZEN / "A_constraints_v2.2.csv", newline="", encoding="utf-8") as handle:
        return {row["id"]: row for row in csv.DictReader(handle)}


def load_predicates():
    with open(FROZEN / "UBSRL_predicates_v2.2.csv", newline="", encoding="utf-8") as handle:
        return {row["id"]: row for row in csv.DictReader(handle)}


def split_ids(value):
    value = (value or "").strip()
    if not value or value.lower() == "none":
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def load_relations():
    with open(FROZEN / "BCSOR_relations_v2.2.csv", newline="", encoding="utf-8") as handle:
        return {row["id"]: row for row in csv.DictReader(handle)}


def record_path(class_row):
    slug = re.sub(r"[^A-Za-z0-9]+", "_", class_row["label"]).strip("_")
    return RECORDS / class_row["module"] / f"{class_row['id'].replace(':', '_')}_{slug}.md"


def parse_record(path):
    """Return dict with front matter fields, links, sections {n: (title, body)} and errors."""
    text = path.read_text(encoding="utf-8")
    errors = []
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        return {"path": path, "errors": ["missing front matter block"], "links": [], "sections": {}}
    front, body = match.groups()
    fields, links, in_links = {}, [], False
    for line in front.splitlines():
        if not line.strip():
            continue
        if line.startswith("links:"):
            in_links = True
            continue
        if in_links and line.lstrip().startswith("-"):
            link = LINK.match(line)
            if link:
                links.append({"relation": link.group(1), "target": link.group(2), "note": link.group(3)})
            else:
                errors.append(f"malformed link line: {line.strip()}")
            continue
        in_links = False
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    sections = {}
    parts = re.split(r"^## (\d+)\. (.+?)\s*$", body, flags=re.M)
    order = []
    for i in range(1, len(parts), 3):
        number, title, content = int(parts[i]), parts[i + 1].strip(), parts[i + 2].strip()
        order.append(number)
        sections[number] = (title, content)
    return {"path": path, "fields": fields, "links": links, "sections": sections, "order": order, "errors": errors}


def all_records():
    return sorted(RECORDS.glob("M*/BCSO_*.md"))
