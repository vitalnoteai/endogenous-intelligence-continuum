#!/usr/bin/env python3
"""Build the canonical BCSO-UBSRL RC-3.0 tables.

RC-2.2 was the frozen authority until 2026-12-18, when the owner released it:
RC-3.0 is now canonical and RC-2.2 is archived, byte for byte, in archive/RC-2.2/
so the published manuscript's checksums still verify.

The build is deterministic and has three inputs:

  1. archive/RC-2.2/*.csv            the superseded release, read only
  2. release/RC-3.0/source/*.csv     what RC-3.0 adds and what it corrects
  3. reports/rc23_changes.csv        the 124-item change proposal, used only to
                                     check that every proposed change is either
                                     applied or deferred on the record

and it writes the canonical tables into release/RC-3.0/, plus a change log and a
SHA-256 manifest.

    python3 tools/build_release.py            # write the tables
    python3 tools/build_release.py --check    # fail if the committed tables differ
"""

import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ARCHIVE = BASE / "archive" / "RC-2.2"
RELEASE = BASE / "release" / "RC-3.0"
SOURCE = RELEASE / "source"
PROPOSAL = BASE / "reports" / "rc23_changes.csv"

VERSION = "RC-3.0"
SUPERSEDES = "RC-2.2"

# canonical table name -> (archive file, key column)
TABLES = {
    "BCSO_classes": ("BCSO_classes_v2.2.csv", "id"),
    "BCSOR_relations": ("BCSOR_relations_v2.2.csv", "id"),
    "UBSRL_predicates": ("UBSRL_predicates_v2.2.csv", "id"),
    "A_constraints": ("A_constraints_v2.2.csv", "id"),
    "CM_levels": ("CM_levels_v2.2.csv", None),
    "TM_levels": ("TM_levels_v2.2.csv", None),
    "Mapping_kinds": ("Mapping_kinds_v2.2.csv", None),
}

# which table each change target belongs to
TARGET_TABLE = {
    "class": "BCSO_classes",
    "relation": "BCSOR_relations",
    "predicate": "UBSRL_predicates",
    "axiom": "A_constraints",
}


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)


def write_rows(path, fieldnames, rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in fieldnames})
    return buf.getvalue()


def applied_changes():
    """Field-level application of the RC-2.3 proposal, with every change accounted for."""
    path = SOURCE / "rc23_applied.csv"
    if not path.exists():
        return []
    _, rows = read_rows(path)
    return rows


def build():
    out = {}
    changelog = []

    # --- start from the archived release -------------------------------------
    tables = {}
    for name, (fname, key) in TABLES.items():
        fields, rows = read_rows(ARCHIVE / fname)
        tables[name] = {"fields": list(fields), "rows": rows, "key": key}

    deferred = [ch for ch in applied_changes() if (ch.get('status') or '').strip() != 'applied']

    # --- added classes --------------------------------------------------------
    add_fields, add_rows = read_rows(SOURCE / "class_additions.csv")
    class_spec = tables["BCSO_classes"]
    extra_cols = [c for c in ("tier", "module", "module_name") if c in add_fields]
    for row in add_rows:
        new = {k: row.get(k, "") for k in class_spec["fields"]}
        new["tier"] = row.get("tier", "")
        class_spec["rows"].append(new)
        changelog.append({
            "change_id": "ADD", "target_kind": "class", "target_id": row["id"],
            "field": "(new row)", "rc22_value": "", "rc30_value": row["label"],
            "rationale": row.get("why_needed", "")[:300],
        })
    if "tier" not in class_spec["fields"]:
        class_spec["fields"].append("tier")
    for row in class_spec["rows"]:
        row.setdefault("tier", "0")
        if not row["tier"]:
            row["tier"] = "0"

    # a parent correction may point an inherited class at an added one
    _, overrides = read_rows(SOURCE / "class_overrides.csv")
    for row in overrides:
        hit = next((r for r in class_spec["rows"] if r["id"] == row["id"]), None)
        if hit is None:
            raise SystemExit("override for unknown class " + row["id"])
        before = hit[row["field"]]
        if before != row["value"]:
            hit[row["field"]] = row["value"]
            changelog.append({
                "change_id": row.get("origin", "override"), "target_kind": "class",
                "target_id": row["id"], "field": row["field"],
                "rc22_value": before, "rc30_value": row["value"],
                "rationale": "parent moved to a class added in RC-3.0",
            })

    # --- added relations ------------------------------------------------------
    rel_fields, rel_rows = read_rows(SOURCE / "relation_additions.csv")
    rel_spec = tables["BCSOR_relations"]
    for row in rel_rows:
        rel_spec["rows"].append({k: row.get(k, "") for k in rel_spec["fields"]})
        changelog.append({
            "change_id": row.get("origin", "ADD"), "target_kind": "relation",
            "target_id": row["id"], "field": "(new row)", "rc22_value": "",
            "rc30_value": row["label"], "rationale": row.get("semantics", "")[:300],
        })

    # --- predicate table ------------------------------------------------------
    # predicate_edits_rc3.csv is a whole corrected table; take it as the canonical
    # predicate table and log every row that differs from the archive.
    ped = SOURCE / "predicate_edits_rc3.csv"
    if ped.exists():
        pfields, prows = read_rows(ped)
        pred_spec = tables["UBSRL_predicates"]
        old = {r["id"]: r for r in pred_spec["rows"]}
        for row in prows:
            was = old.get(row["id"])
            if was:
                for field in pred_spec["fields"]:
                    if was.get(field, "") != row.get(field, ""):
                        changelog.append({
                            "change_id": "RC-2.3", "target_kind": "predicate",
                            "target_id": row["id"], "field": field,
                            "rc22_value": was.get(field, ""), "rc30_value": row.get(field, ""),
                            "rationale": "RC-2.3 correction to the predicate table",
                        })
        pred_spec["rows"] = [{k: r.get(k, "") for k in pred_spec["fields"]} for r in prows]

    # --- corrections to inherited and added rows -------------------------------
    written = {}
    for ch in applied_changes():
        status = (ch.get("status") or "").strip()
        if status != "applied":
            # "already": the change is realized elsewhere in this release (an added
            # class, an added relation, or the corrected predicate table).
            # "deferred": not made, with the reason on the record.
            deferred.append(ch)
            continue
        table = TARGET_TABLE.get(ch["target_kind"])
        if table is None:
            raise SystemExit("unknown target_kind in rc23_applied.csv: " + ch["target_kind"])
        spec = tables[table]
        hit = next((r for r in spec["rows"] if r[spec["key"]] == ch["target_id"]), None)
        if hit is None:
            raise SystemExit("%s: no %s row with id %s" % (ch["change_id"], table, ch["target_id"]))
        field = ch["field"]
        if field not in spec["fields"]:
            raise SystemExit("%s: %s has no column %s" % (ch["change_id"], table, field))
        before = hit[field]
        if before == ch["new_value"]:
            raise SystemExit("%s: %s %s %s already holds that value"
                             % (ch["change_id"], table, ch["target_id"], field))
        if (table, ch["target_id"], field) in written:
            raise SystemExit(
                "%s writes %s %s %s, which %s already wrote. Two applied changes on one cell make the "
                "second silently revert the first: merge them into a single row."
                % (ch["change_id"], table, ch["target_id"], field,
                   written[(table, ch["target_id"], field)]))
        written[(table, ch["target_id"], field)] = ch["change_id"]
        hit[field] = ch["new_value"]
        changelog.append({
            "change_id": ch["change_id"], "target_kind": ch["target_kind"],
            "target_id": ch["target_id"], "field": field,
            "rc22_value": before, "rc30_value": ch["new_value"],
            "rationale": ch.get("rationale", ""),
        })

    # --- write ----------------------------------------------------------------
    for name, spec in tables.items():
        out["%s_v3.0.csv" % name] = write_rows(None, spec["fields"], spec["rows"])

    seen = set()
    log_rows = []
    for row in changelog:
        key = (row["change_id"], row["target_id"], row["field"])
        if key in seen:
            continue
        seen.add(key)
        log_rows.append(row)
    log_fields = ["change_id", "target_kind", "target_id", "field",
                  "rc22_value", "rc30_value", "rationale"]
    out["CHANGES_FROM_RC2.2.csv"] = write_rows(None, log_fields, log_rows)

    # --- accounting against the proposal ---------------------------------------
    if PROPOSAL.exists():
        _, proposal = read_rows(PROPOSAL)
        by_status = {}
        for c in applied_changes():
            by_status.setdefault(c.get("status", "?"), set()).add(c["change_id"])
        seen_ids = set().union(*by_status.values()) if by_status else set()
        unaccounted = [r["change_id"] for r in proposal if r["change_id"] not in seen_ids]
        acct = {
            "proposal_items": len(proposal),
            "accounted": len(seen_ids),
            "unaccounted_count": len(unaccounted),
        }
        for status, ids in sorted(by_status.items()):
            acct[status] = sorted(ids)
        acct["unaccounted"] = unaccounted
        out["change_accounting.json"] = json.dumps(acct, indent=1) + "\n"

    return out


def manifest(files):
    lines = []
    for name in sorted(files):
        if name == "manifest-sha256.txt":
            continue
        digest = hashlib.sha256(files[name].encode("utf-8")).hexdigest()
        lines.append("%s  %s" % (digest, name))
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="compare with the committed tables instead of writing")
    args = ap.parse_args()

    files = build()
    files["manifest-sha256.txt"] = manifest(files)

    if args.check:
        bad = []
        for name, text in files.items():
            path = RELEASE / name
            if not path.exists():
                bad.append(name + ": missing")
            elif path.read_text(encoding="utf-8") != text:
                bad.append(name + ": differs from a fresh build")
        if bad:
            print("RC-3.0 tables out of date:")
            for b in bad:
                print("  " + b)
            return 1
        print("RC-3.0 tables: in sync with archive/RC-2.2 plus release/RC-3.0/source")
        return 0

    RELEASE.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (RELEASE / name).write_text(text, encoding="utf-8")
        print("wrote release/RC-3.0/" + name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
