"""Validate a historical bundle without importing, extracting or executing its code."""

import argparse
import ast
from collections import defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

sys.dont_write_bytecode = True
from profiles import PROFILES

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REGISTRY = REPO / "06_Competitive_Validation/provenance/domain_smoke/execution_registry.csv"
CROSSWALK = REPO / "03_Data/Domain_Source_Crosswalk.csv"
ATLAS = REPO / "03_Data/Thirty_Domain_Atlas.csv"
PREVIOUS = REPO / "06_Competitive_Validation/phase1/source/source_map.json"
RECEIPT = HERE / "inventory.json"
PINNED_BUNDLE = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
PINNED_REGISTRY = "552e6d4c958d1032262ccf7c31dc3d03d8bf2afa81f4511f979b2ac55463d942"
PINNED_ONTOLOGY = "97a7d2e6c281f72383aee5110b48cb4c1f207703a03b1a3471217f84c1b465f1"
PINNED_HANDOFF = "f57bfb9a7c31371addff4b59cf399e3f71ad1a876058879f96f4f4c2200c5054"
PINNED_AUDIT = "f777851f6d7aa205fbf7ccb1ded3c535451700a83222a07f7c1dd7a86a7b01ef"
PREDICATES = {"BCSO:0004": "System boundary", "BCSO:0265": "Causal transport test",
              "P005": "ReserveAdequate", "P006": "EvidenceSufficient", "P009": "Recovered",
              "P013": "ReplayValid", "P018": "MechanismMatched"}
# Restricted views expose only the public workflow parameters that apply.
PUBLIC_PARAMETERS = set("design env trace seed days horizon scenario params d config config_name "
                        "return_trace return_series retain_series retain_events hours targets workload "
                        "architecture arch write_trace detail detailed keep_trace save_trace name "
                        "forcing stable design_name df seconds return_details".split())
BOUNDED = {"D08", "D09", "D10", "D11", "D12", "D18", "D19", "D20", "D21",
           "D23", "D24", "D25", "D26", "D27", "D28", "D29", "D30"}
EXT_MODULES = set("numpy scipy pandas sklearn networkx matplotlib openpyxl joblib PIL requests "
                  "numba statsmodels pydantic yaml torch".split())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def file_digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    keyed = {r["domain_id"]: r for r in rows}
    require(len(rows) == len(keyed) == 30, f"Expected 30 unique rows in {path.name}")
    return keyed


def packed_member(archive, name):
    matches = [entry for entry in archive.infolist() if entry.filename == name]
    require(len(matches) == 1, f"Missing or ambiguous registered member {name}")
    require(matches[0].file_size <= 40_000_000, "Registered member exceeds expected limit")
    return archive.read(matches[0])


def canonical_ontology(path):
    with zipfile.ZipFile(path) as z:
        members = [n for n in z.namelist() if n.endswith("BCSO_UBSRL_RC_2.2_semantic_payload.jcs.json")]
        require(len(members) == 1, "Expected one canonical ontology payload")
        raw = packed_member(z, members[0])
    require(digest(raw) == PINNED_ONTOLOGY, "Canonical ontology digest mismatch")
    data = json.loads(raw)
    terms = {v["id"]: v.get("label", v.get("name")) for group in ("classes", "predicates")
             for v in data[group] if v["id"] in PREDICATES}
    require(terms == PREDICATES, "Canonical term mismatch")
    return {"release": data["object_id"], "canonical_payload_sha256": PINNED_ONTOLOGY,
            "terms": terms, "use": "Reference vocabulary for evidence appraisal. No native binding, predicate execution, conformance or transfer follows from the association."}


def source_index(tree):
    functions = {}
    occurrences = defaultdict(dict)

    def record(name, kind, node):
        if isinstance(name, str) and (name.isidentifier() or "." in name):
            occurrences[name].setdefault(kind, node.lineno)

    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            record(node.id, "name", node)
        elif isinstance(node, ast.Attribute):
            record(node.attr, "attribute", node)
        elif isinstance(node, ast.arg):
            record(node.arg, "parameter", node)
        elif isinstance(node, ast.keyword):
            record(node.arg, "keyword_argument", node)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isidentifier():
            record(node.value, "string_key_or_label", node)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            functions[node.name] = node
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, ast.FunctionDef):
                    functions[f"{node.name}.{child.name}"] = child
                if isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
                    record(f"{node.name}.{child.target.id}", "declared_class_field", child)
    return functions, occurrences


def module_dependencies(tree, domain):
    modules = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            modules.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            modules.add("." * n.level + n.module)
    def visible(m):
        root = m.split(".")[0]
        return domain not in BOUNDED or root in sys.stdlib_module_names or root in EXT_MODULES
    return sorted(m for m in modules if visible(m))


def direct_calls(fn, functions, owner):
    names = set()
    for node in ast.walk(fn):
        if not isinstance(node, ast.Call):
            continue
        target = node.func
        if isinstance(target, ast.Name) and target.id in functions:
            names.add(target.id)
        if (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
                and target.value.id == "self" and owner):
            qualified = owner + "." + target.attr
            if qualified in functions:
                names.add(qualified)
    return sorted(names)


def shared_profile(tree, domain):
    if domain not in ("D02", "D03", "D04"):
        return {}
    position = int(domain[1:]) - 2
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "PROFILES" for t in n.targets))
    args = assignment.value.elts[position].args[:3]
    label, unit, mode = (ast.literal_eval(arg) for arg in args)
    require(unit == {"D02": "requests", "D03": "MWh", "D04": "m3"}[domain], "Shared profile mismatch")
    return {"shared_profile": {"index": position, "name": label, "unit": unit,
                               "mode": mode, "source_line": args[0].lineno}}


def kernel_inventory(raw, domain):
    tree = ast.parse(raw)
    profile = PROFILES[domain]
    functions, occurrences = source_index(tree)
    selected = set(profile["functions"])
    procedures = []
    for name in profile["functions"]:
        require(name in functions, f"{domain}: unavailable selected callable {name}")
        fn = functions[name]
        args = [a.arg for a in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)]
        if fn.args.vararg:
            args.append("*" + fn.args.vararg.arg)
        if fn.args.kwarg:
            args.append("**" + fn.args.kwarg.arg)
        if domain in BOUNDED:
            args = [a for a in args if a in PUBLIC_PARAMETERS]
        procedures.append({"name": name, "defined_line": fn.lineno, "visible_parameters": args,
                           "direct_calls_within_selection": direct_calls(fn, selected, name.rpartition(".")[0])})
    fields = []
    for role, selected_fields in profile["fields"].items():
        for name, unit in selected_fields.items():
            require(name in occurrences, f"{domain}: unavailable {role} identifier {name}")
            locations = occurrences[name]
            source_unit = ("shared native profile label; analyst mapping to quantity" if unit == "profile_unit" else
                           "unspecified in inventory" if unit == "-" else "unit indicated by source identifier")
            fields.append({"role": role, "identifier": name, "unit": None if unit == "-" else unit,
                           "unit_basis": source_unit, "occurrence_lines": dict(sorted(locations.items()))})
    return {"scope": profile["scope"], **shared_profile(tree, domain),
            "named_definitions_available_in_kernel": len(functions), "named_definitions_in_view": len(procedures),
            "procedures": procedures, "quantities": fields, "visible_imported_modules": module_dependencies(tree, domain),
            "evidence_gap": profile["evidence_gap"]}


def inspect_handoff(path, audit, previous, registrations):
    require(file_digest(path) == PINNED_HANDOFF, "Earlier handoff digest mismatch")
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    require(obj["canonical_rc22_semantic_sha256"] == PINNED_ONTOLOGY, "Earlier handoff ontology mismatch")
    refs = {loc["container_sha256"]: row["domain_id"] for row in previous["rows"]
            for loc in row["verified_source_locations"]}
    evidence = []
    for item in obj["files"]:
        if not item["path"].replace("\\", "/").startswith("04_ORIGINAL_SYSTEM_RELEASES/"):
            continue
        sha = item["sha256"]
        require(sha in refs, "Unreconciled earlier handoff archive")
        domain = refs[sha]
        evidence.append({"domain_id": domain, "archive_sha256": sha,
                         "matches_registered_archive": sha == registrations[domain]["archive_sha256"]})
    require(len(evidence) == obj["original_simulator_archives"] == 5, "Earlier handoff archive count mismatch")
    require(file_digest(audit) == PINNED_AUDIT, "Earlier research audit digest mismatch")
    audit_index = json.loads(audit.read_text(encoding="utf-8-sig"))
    return {"file_manifest_sha256": PINNED_HANDOFF, "declared_archives": sorted(evidence, key=lambda d: d["domain_id"]),
            "separate_master_audit_sha256": PINNED_AUDIT, "master_audit_sections": sorted(audit_index),
            "conclusion": "The earlier handoff identifies five simulator archives, including the D24 packaging variant. The separate master evidence audit indexes evidence. The newly supplied bundle establishes original archive and kernel identity for all 30 registrations."}


def inspect_bundle(path):
    require(file_digest(path) == PINNED_BUNDLE, "Owner-supplied outer ZIP digest mismatch")
    registry = csv_rows(REGISTRY)
    crosswalk = csv_rows(CROSSWALK)
    atlas = csv_rows(ATLAS)
    previous = json.loads(PREVIOUS.read_text(encoding="utf-8"))
    require(file_digest(REGISTRY) == PINNED_REGISTRY == previous["registry_sha256"], "Registry drift")
    require(file_digest(CROSSWALK) == previous["atlas_crosswalk_sha256"], "Crosswalk drift")
    require(registry.keys() == atlas.keys() == crosswalk.keys() == PROFILES.keys(), "Domain identity mismatch")
    rows = []
    with zipfile.ZipFile(path) as outer:
        names = [i.filename for i in outer.infolist() if not i.is_dir()]
        files = {PurePosixPath(n).name: n for n in names}
        require(len(names) == len(files) == 28, "Unexpected archive layout")
        for domain in sorted(registry):
            r = registry[domain]
            require(r["domain"] == atlas[domain]["domain"], f"Atlas label mismatch for {domain}")
            source = packed_member(outer, files[r["archive"]])
            require(digest(source) == r["archive_sha256"], f"{domain}: registered archive digest mismatch")
            with zipfile.ZipFile(io.BytesIO(source)) as inner:
                kernel = packed_member(inner, r["kernel"])
            require(digest(kernel) == r["kernel_sha256"], f"{domain}: registered kernel digest mismatch")
            rows.append({"domain_id": domain, "domain": r["domain"], "archive_member": files[r["archive"]],
                         "archive_sha256": r["archive_sha256"], "kernel_member": r["kernel"],
                         "kernel_sha256": r["kernel_sha256"], "atlas_source_document": crosswalk[domain]["archived_source_filename"],
                         **kernel_inventory(kernel, domain)})
    return rows


def build(args):
    rows = inspect_bundle(args.bundle)
    previous = json.loads(PREVIOUS.read_text(encoding="utf-8"))
    sources = {p.name: file_digest(p) for p in (REGISTRY, ATLAS, CROSSWALK)}
    datum = {"schema_version": 1, "evidence_kind": "Authenticated static source metadata. No simulation or competitor execution is performed.",
             "bundle_sha256": PINNED_BUNDLE, "bundle_bytes": args.bundle.stat().st_size,
             "public_inputs_sha256": sources, "ontology": canonical_ontology(args.ontology),
             "historical_handoff": inspect_handoff(args.handoff, args.audit, previous, csv_rows(REGISTRY)), "domains": rows}
    datum["counts"] = counts(datum["domains"])
    return datum


def counts(rows):
    return {"domains": len(rows), "distinct_archives": len({r["archive_sha256"] for r in rows}),
            "distinct_kernels": len({r["kernel_sha256"] for r in rows}),
            "procedure_entries": sum(len(r["procedures"]) for r in rows),
            "quantity_role_entries": sum(len(r["quantities"]) for r in rows),
            "direct_call_entries": sum(len(f["direct_calls_within_selection"]) for r in rows for f in r["procedures"])}


def validate(receipt):
    registry = csv_rows(REGISTRY)
    rows = receipt["domains"]
    require(file_digest(REGISTRY) == PINNED_REGISTRY and receipt["bundle_sha256"] == PINNED_BUNDLE, "Provenance mismatch")
    require(receipt["ontology"]["terms"] == PREDICATES and receipt["ontology"]["canonical_payload_sha256"] == PINNED_ONTOLOGY, "Ontology metadata mismatch")
    require(receipt["public_inputs_sha256"] == {p.name: file_digest(p) for p in (REGISTRY, ATLAS, CROSSWALK)}, "Public input digests differ")
    require([r["domain_id"] for r in rows] == sorted(registry), "Expected all 30 ordered domains")
    require(receipt["counts"] == counts(rows), "Receipt counts differ")
    for r in rows:
        domain = r["domain_id"]
        reg = registry[domain]
        require((r["kernel_member"], r["archive_sha256"], r["kernel_sha256"])
                == (reg["kernel"], reg["archive_sha256"], reg["kernel_sha256"]), f"{domain}: source identity mismatch")
        require(PurePosixPath(r["archive_member"]).name == reg["archive"], f"{domain}: archive name mismatch")
        p = PROFILES[domain]
        require([f["name"] for f in r["procedures"]] == p["functions"], f"{domain}: unexpected procedure")
        expected = [(role, n) for role, fs in p["fields"].items() for n in fs]
        require([(q["role"], q["identifier"]) for q in r["quantities"]] == expected, f"{domain}: unexpected quantity")
        require(r["scope"] == p["scope"] and r["named_definitions_in_view"] == len(p["functions"])
                and r["named_definitions_available_in_kernel"] >= len(p["functions"]), f"{domain}: invalid scope")
        require(all(q["unit"] == (None if p["fields"][q["role"]][q["identifier"]] == "-"
                                 else p["fields"][q["role"]][q["identifier"]]) for q in r["quantities"]),
                f"{domain}: wrong quantity units")
        require(all(set(f["direct_calls_within_selection"]).issubset(p["functions"]) for f in r["procedures"]), f"{domain}: unexpected call target")
        if domain in BOUNDED:
            require(all(set(f["visible_parameters"]).issubset(PUBLIC_PARAMETERS) for f in r["procedures"]), f"{domain}: unexpected parameter")
        require(all(q["occurrence_lines"] and all(isinstance(v, int) and v > 0 for v in q["occurrence_lines"].values()) for q in r["quantities"]), "Invalid location")
        require(r["evidence_gap"] == p["evidence_gap"], "Missing evidentiary bounds")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("bundle", "ontology", "handoff", "audit"):
        parser.add_argument("--" + key, type=Path)
    parser.add_argument("--check-public", action="store_true", help="Check the saved metadata against public inputs only")
    parser.add_argument("--write", action="store_true", help="Write inventory.json after all validations")
    args = parser.parse_args()
    if args.check_public:
        require(not args.write and not any((args.bundle, args.ontology, args.handoff, args.audit)), "Public-only mode takes no private files")
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        validate(receipt)
    elif args.bundle and not args.write and not any((args.ontology, args.handoff, args.audit)):
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        validate(receipt)
        require(receipt["domains"] == inspect_bundle(args.bundle), "Fresh owner-bundle inventory differs")
    else:
        if not all((args.bundle, args.ontology, args.handoff, args.audit)):
            parser.error("supply --bundle --ontology --handoff --audit or use --check-public")
        receipt = build(args)
        validate(receipt)
        encoded = (json.dumps(receipt, indent=2, ensure_ascii=True) + "\n").encode()
        if args.write:
            RECEIPT.write_bytes(encoded)
        else:
            require(RECEIPT.read_bytes().replace(b"\r\n", b"\n") == encoded, "Fresh inventory differs from saved receipt")
    print(json.dumps(receipt["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
