"""Fingerprint relevant local ZIP/TAR deposits and embedded source without extracting files."""

import argparse
import hashlib
import io
import json
import re
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

from audit_sources import REGISTRY, load_rows


TOP_NAME = re.compile(r"^(BCSO|Cody_.*(?:BCSO|Ontology)|DEV\d|AGENT[1-9]|SGE_|"
                      r"OCRIR|OSRIR|EIC_|eic-v|Endogenous_|(?:endogenous|exogenous)-intelligence|"
                      r"dataverse_files|Physenic|dc_current)", re.I)
FORMATS = (".zip", ".tar.gz", ".tgz", ".tar")
MAX_BYTES = 160 * 1024 * 1024
MAX_DEPTH = 8
AUXILIARY_NAMES = {"run_fao_case.py", "run_fao_case_v3.py", "OCRIR.py", "physenic.py"}


def entries(blob):
    stream = io.BytesIO(blob)
    if zipfile.is_zipfile(stream):
        with zipfile.ZipFile(stream) as archive:
            for entry in archive.infolist():
                if not entry.is_dir():
                    yield entry.filename, entry.file_size, lambda e=entry: archive.read(e)
    else:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as archive:
            for entry in archive:
                if entry.isfile():
                    yield entry.name, entry.size, lambda e=entry: archive.extractfile(e).read()


def search(roots):
    registry = load_rows(REGISTRY)
    archive_ids = {}
    kernel_ids = {}
    for domain_id, row in registry.items():
        archive_ids.setdefault(row["archive_sha256"], []).append(domain_id)
        kernel_ids.setdefault(row["kernel_sha256"], []).append(domain_id)
    kernel_names = {PurePosixPath(row["kernel"]).name for row in registry.values()}
    seen, matched_domains = set(), set()
    top, matches, skips, auxiliary = [], [], [], []
    counts = {"unique_containers": 0, "candidate_python_members_hashed": 0}

    def visit(blob, chain, level):
        sha = hashlib.sha256(blob).hexdigest()
        if level == 0:
            top.append({"file": chain, "sha256": sha})
        if sha in seen:
            return
        seen.add(sha)
        counts["unique_containers"] += 1
        if sha in archive_ids:
            matches.append({"archive": chain, "archive_sha256": sha, "domains": archive_ids[sha]})
        try:
            for name, size, read in entries(blob):
                nested = name.lower().endswith(FORMATS)
                basename = PurePosixPath(name).name
                candidate = basename in kernel_names or basename in AUXILIARY_NAMES
                if not nested and not candidate:
                    continue
                location = chain + "!" + name
                if size > MAX_BYTES or (nested and level >= MAX_DEPTH):
                    skips.append({"entry": location, "reason": "per-member size or nesting limit"})
                    continue
                data = read()
                if nested:
                    visit(data, location, level + 1)
                else:
                    h = hashlib.sha256(data).hexdigest()
                    counts["candidate_python_members_hashed"] += 1
                    if basename in AUXILIARY_NAMES:
                        auxiliary.append({"member": location, "sha256": h})
                    if h in kernel_ids:
                        matches.append({"kernel": location, "kernel_sha256": h, "domains": kernel_ids[h]})
                        matched_domains.update(kernel_ids[h])
        except (zipfile.BadZipFile, tarfile.TarError, OSError, RuntimeError) as exc:
            skips.append({"entry": chain, "reason": type(exc).__name__})

    for label, folder in sorted(roots.items()):
        if not folder.is_dir():
            raise NotADirectoryError(folder)
        for path in sorted(folder.iterdir()):
            if not path.is_file() or not TOP_NAME.match(path.name) or not path.name.lower().endswith(FORMATS):
                continue
            location = f"{label}/{path.name}"
            if path.stat().st_size > MAX_BYTES:
                skips.append({"entry": location, "reason": "top-level size limit"})
                continue
            visit(path.read_bytes(), location, 0)
    return {"per_file_limit_bytes": MAX_BYTES, "max_depth": MAX_DEPTH, "root_labels": sorted(roots),
            "matching_domains": sorted(matched_domains), "counts": counts, "skipped": skips,
            "auxiliary_source_names": sorted(AUXILIARY_NAMES), "auxiliary_members": auxiliary,
            "top_level_files": top, "first_unique_container_matches": matches}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", action="append", required=True, metavar="LABEL=FOLDER")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    roots = {label: Path(path).resolve() for label, path in (x.split("=", 1) for x in args.root)}
    args.output.write_text(json.dumps(search(roots), indent=2) + "\n", encoding="utf-8")
