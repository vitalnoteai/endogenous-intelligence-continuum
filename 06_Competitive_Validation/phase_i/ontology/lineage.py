"""Link content-addressed package descendants to separately identified ontology artifacts."""

import argparse
from collections import Counter, deque
import csv
import gzip
import io
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile
import json

sys.dont_write_bytecode = True
from assess import CANON, HERE, REGISTRY, require, sha, write_receipt

CATALOG = HERE.parent / "package_inventory/catalog.json.gz"
BUNDLE = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
CATALOG_HASH = "1451b0270ec53a26b352a0b9efe3b3128744e49f1ce60d8e089dfab1ed65d15f"
# Name, exact hash. A matching name is never sufficient for a witness.
ARTIFACTS = {
    "rc22_payload": ("BCSO_UBSRL_RC_2.2_semantic_payload.jcs.json", CANON),
    "rc22_readable": ("BCSO_UBSRL_RC_2.2_complete_normative.pretty.json", "a02f74e3be93d5ea34f26e965b8770a54e60450c3e99e77b0270bf5fc1546de6"),
    "rc22_release_zip": ("BCSO_UBSRL_RC_2.2_Canonical_Machine_Release.zip", "051ac6241ddcd1d2c9af6ee501559d6359a2b85743fe991bdea4aaac42e4952f"),
    "rc22_class_export": ("BCSO_classes_v2.2.csv", "128d65635fc826a6a2eeb9de45e9c8b7c62ea685e334c555a5583df2d8379ec3"),
    "rc22_relation_export": ("BCSOR_relations_v2.2.csv", "f6b0f39505861517635bd05dcaa1879927827e24d35f2e2f46cdf69b856784ee"),
    "rc22_constraint_export": ("A_constraints_v2.2.csv", "53fae4a81066479bcd17fe6589e1eb57a513d254b48e4be22a183a29c0a618ba"),
    "rc22_predicate_export": ("UBSRL_predicates_v2.2.csv", "d76a4413c877b6d01660db46a4654c6a953327905be033d00d9bfeb4d635fc44"),
    "v3_release_zip": ("BCSO_UBSRL_v3_Living_Scientific_Ontology.zip", "f422f50286584c740312dba8a361ca2bc0d6dac2ecc64ed1e40e375fe1ae6270"),
    "v3_records": ("ontology_records.jsonl", "254ad6a91617601877064a22fe11efe294daa814968a4b656768345ae0799874"),
    "dev0040_release_zip": ("BCSO_UBSRL_Healthcare_Knowledge_Integration_DEV0040.zip", "3520a3103bcbe1a111eeab01fb7abd77c8fe7a98171d18ef1a9ced2165b822e2"),
    "dev0040_links": ("INTEGRATED_ONTOLOGY_LINKS.csv", "f6c1cdc2b01da0733fef5eec21a3610e5d59d9c6d1ad7095a625eb2519f9424c"),
    "dev0040_mathematical_relationships": ("MATHEMATICAL_RELATIONSHIPS.csv", "2eaed274920788ae4563ec4768a6b96ec768d98db81f29b03bf2b5577ad13513"),
    "dev0040_mechanism_crosswalk": ("MECHANISM_CANONICAL_CROSSWALK.csv", "d366c7378caf9a4c70cb9b3c04509dfa37f1e1a308bc81b73c1f24eb90a47956"),
    "aquatic_concepts": ("ontology_concepts.json", "c6b9fc3131e26c3f438e13c1c900b6d6e5e97ac3aea0fbfb5dd28459dbfc0c2b")}


def catalog():
    data = CATALOG.read_bytes()
    require(sha(data) == CATALOG_HASH, "Package catalog differs")
    index = json.loads(gzip.decompress(data))
    require(index["bundle_sha256"] == BUNDLE and len(index["domain_roots"]) == 30, "Wrong inventory scope")
    return index


def lineage(index):
    packages = index["packages"]
    by_digest = {s: k for k, (_, s) in ARTIFACTS.items()}
    rows = []
    for domain, root in sorted(index["domain_roots"].items()):
        pending = deque([(root, [root])])
        visited = set()
        matches = {}
        while pending:
            parent, chain = pending.popleft()
            if parent in visited:
                continue
            visited.add(parent)
            for member in packages[parent]["members"]:
                h = member["sha256"]
                if h in by_digest:
                    matches.setdefault(by_digest[h], {"container_chain_sha256": chain,
                                                      "member_path_sha256": member["path_sha256"]})
                if h in packages and h not in visited:
                    pending.append((h, [*chain, h]))
        rows.append({"domain": domain, "registered_archive_sha256": root, "cataloged_containers_reached": len(visited),
                     "exact_payload_present": "rc22_payload" in matches, "exact_readable_present": "rc22_readable" in matches,
                     "exact_artifact_witnesses": dict(sorted(matches.items())), "native_predicate_execution": "UNKNOWN",
                     "native_semantic_mapping": "UNKNOWN"})
    return {"source_package_catalog_sha256": CATALOG_HASH, "registered_owner_bundle_sha256": BUNDLE,
            "interpretation": "Exact bytes anywhere reachable under the registered domain archive count as present. A reference, inherited ZIP or export is not evidence that the registered kernel loaded it or evaluated any given predicate. Absence denotes absence of that exact artifact in this catalog.",
            "artifacts": {k: {"identified_member_name": n, "sha256": s} for k, (n,s) in ARTIFACTS.items()},
            "counts": dict(sorted(Counter(key for row in rows for key in row["exact_artifact_witnesses"]).items())),
            "domains": rows}


def reference_check(owner, ontology):
    # Verify the distinct named files against actual input bytes. Hashes are
    # computed one opened container at a time; package code is never imported.
    import hashlib
    with owner.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == BUNDLE, "Wrong source bundle")
    require(sha(ontology.read_bytes()) == ARTIFACTS["rc22_release_zip"][1], "Wrong machine release")
    wanted = {n: (k, s) for k, (n, s) in ARTIFACTS.items()}
    visited = set()
    found = set()
    concepts = {}
    source = {}

    def walk(archive):
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            name = PurePosixPath(entry.filename).name
            is_zip = name.lower().endswith(".zip")
            if name not in wanted and not is_zip:
                continue
            content = archive.read(entry)
            h = sha(content)
            if name in wanted:
                key, expected = wanted[name]
                if h == expected:
                    found.add(key)
                    if key == "aquatic_concepts":
                        concepts.update(json.loads(content))
                    if key == "rc22_payload":
                        source.update(json.loads(content))
            if is_zip and h not in visited:
                visited.add(h)
                with ZipFile(io.BytesIO(content)) as child:
                    walk(child)

    with ZipFile(owner) as z:
        walk(z)
    require(found == set(ARTIFACTS), "Missing named artifact proof")
    require(concepts["normative_core_semantic_sha256"] == CANON, "Aquatic projection references a different core")
    records = {r["id"]:r for kind in ("classes","relations","constraints","predicates") for r in source[kind]}
    matching = sum(k in records and r.get("label") == records[k].get("label")
                   and "definition" in r and r["definition"] == records[k].get("definition")
                   for k,r in concepts["records"].items())
    absent = sum(k not in records for k in concepts["records"])
    require((matching, absent, len(concepts["records"])) == (19, 2, 21), "Aquatic projection evidence differs")
    # These three registered roots have no nested container in the catalog.
    # Test alternate whole-document JSON encodings in every .json in each.
    with REGISTRY.open(encoding="utf-8-sig") as f:
        registry = {r["domain_id"]: r for r in csv.DictReader(f)}
    with ZipFile(owner) as outer:
        entries = {PurePosixPath(name).name: name for name in outer.namelist()}
        for domain, count in (("D05", 5), ("D18", 6), ("D22", 8)):
            row = registry[domain]
            content = outer.read(entries[row["archive"]])
            require(sha(content) == row["archive_sha256"], "Reference source mismatch")
            with ZipFile(io.BytesIO(content)) as inner:
                members = [n for n in inner.namelist() if n.lower().endswith(".json")]
                require(len(members) == count and not any(n.lower().endswith(".zip") for n in inner.namelist()), "Unexpected alternate-encoding search scope")
                require(all(json.loads(inner.read(n)) != source for n in members), "Discovered another semantically equal rendering")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--owner", type=Path)
    p.add_argument("--ontology", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    require(bool(args.owner) == bool(args.ontology) and (not args.write or args.owner), "Supply both private files for named reference checks or regeneration")
    index = catalog()
    report = lineage(index)
    for pkg, expected in (("v3_release_zip", ["v3_records"]), ("dev0040_release_zip", [
            "dev0040_links", "dev0040_mathematical_relationships", "dev0040_mechanism_crosswalk"])):
        contained = {m["sha256"] for m in index["packages"][ARTIFACTS[pkg][1]]["members"]}
        require(all(ARTIFACTS[k][1] in contained for k in expected), "Variant member provenance differs")
    if args.owner:
        reference_check(args.owner, args.ontology)
    report["verified_aquatic_projection"] = {"input_artifact": "aquatic_concepts", "reference": CANON,
                                            "total_records": 21, "exact_canonical_id_label_definition": 19,
                                            "ids_absent_from_canonical_class_relation_constraint_predicate_tables": 2,
                                            "scope": "Digest reference and selected record fields, not full payload or native predicate execution."}
    report["alternate_whole_json_encodings_checked"] = {"D05": 5, "D18": 6, "D22": 8,
                                                       "equal_canonical_objects_found": 0,
                                                       "scope": "Every .json in these three registered roots parsed successfully. None equals the entire canonical object. All three roots have no nested ZIP. Derived partial representations are a separate question."}
    path = HERE / "native_lineage.json"
    if args.write:
        write_receipt(path, report)
    else:
        require(report == json.loads(path.read_bytes()), "Lineage receipt differs")
    print(json.dumps(report["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
