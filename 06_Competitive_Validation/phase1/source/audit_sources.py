"""Match owner-supplied archives against the research branch's execution registry."""

import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
REGISTRY = HERE.parents[1] / "provenance/domain_smoke/execution_registry.csv"
CROSSWALK = HERE.parents[2] / "03_Data/Domain_Source_Crosswalk.csv"
REPACK = "BCSO_UBSRL_Municipal_Wastewater_Executed_v1.zip"
REPACK_HASH = "df541b99e05dc66fca2cb5f521c72d196daa9268803f678611a489a4e2f08056"
HOSPITAL = "Cody_Burgamy_BCSO_UBSRL_Prospective_Hospital_Research_v4.zip"
HOSPITAL_MEMBER = ("Hospital_Operating_Model_v4/history/original_source_artifacts/"
                   "BCSO_UBSRL_Hospital_Nervous_System_v1_1_CDI_Executed.zip")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {row["domain_id"]: row for row in csv.DictReader(stream)}


def inspect(path, registry):
    """Use ZIP directories in memory, without running or unpacking any source."""
    outer = path.read_bytes()
    container = [path.name]
    if path.name == HOSPITAL:
        with zipfile.ZipFile(io.BytesIO(outer)) as envelope:
            archive = envelope.read(HOSPITAL_MEMBER)
        container.append(HOSPITAL_MEMBER)
    else:
        archive = outer
    archive_hash = digest(archive)
    matches = {}
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        names = z.namelist()
        for domain_id, row in registry.items():
            exact = archive_hash == row["archive_sha256"]
            kernel = row["kernel"]
            if not exact:
                if domain_id != "D24" or archive_hash != REPACK_HASH:
                    continue
                kernel = next(n for n in names if n.endswith("/primary_executed_engine/src/wastewater_engine.py"))
            if names.count(kernel) != 1 or digest(z.read(kernel)) != row["kernel_sha256"]:
                raise ValueError(f"{domain_id}: missing, duplicate, or mismatched registered kernel")
            matches[domain_id] = {
                "status": "archive_and_kernel_verified" if exact else "kernel_verified_in_identified_repack",
                "container": container, "container_sha256": digest(outer),
                "verified_archive_sha256": archive_hash, "verified_kernel_member": kernel,
            }
    return matches


def audit(inputs):
    registry = load_rows(REGISTRY)
    crosswalk = load_rows(CROSSWALK)
    if set(registry) != set(crosswalk) or len(registry) != 30:
        raise ValueError("Expected thirty domains in both source records")
    candidates = {row["archive"] for row in registry.values()} | {REPACK, HOSPITAL}
    files = set()
    for input_path in inputs:
        path = input_path.resolve()
        if path.is_dir():
            files.update(p for p in path.rglob("*.zip") if p.name in candidates)
        elif path.is_file():
            files.add(path)
        else:
            raise FileNotFoundError(path)
    seen = {}
    unmatched = []
    for path in sorted(files):
        matches = inspect(path, registry)
        if not matches:
            unmatched.append({"file": path.name, "sha256": digest(path.read_bytes())})
        for domain_id, match in matches.items():
            if match not in seen.setdefault(domain_id, []):
                seen[domain_id].append(match)
    rows = []
    for domain_id, row in sorted(registry.items()):
        rows.append({
            "domain_id": domain_id, "domain": row["domain"],
            "atlas_source": crosswalk[domain_id]["archived_source_filename"],
            "registered_archive": row["archive"], "registered_archive_sha256": row["archive_sha256"],
            "registered_kernel": row["kernel"], "registered_kernel_sha256": row["kernel_sha256"],
            "historical_smoke_invocation": row["invocation"],
            "verified_source_locations": sorted(seen.get(domain_id, []), key=lambda m: m["container"]),
        })
    return {
        "registry_sha256": digest(REGISTRY.read_bytes()),
        "atlas_crosswalk_sha256": digest(CROSSWALK.read_bytes()),
        "scope": "An empty location list means none of the supplied files matched. A source match verifies bytes only.",
        "mapped_domain_count": len(rows), "locally_verified_domain_count": len(seen),
        "unmatched_inputs": unmatched, "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path, help="ZIP files or folders containing registered names")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(audit(args.inputs), indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
