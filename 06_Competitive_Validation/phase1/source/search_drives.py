"""Read-only Windows basename inventory of unresolved registered source archives and kernels."""

import argparse
import hashlib
import json
import os
import stat
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath


HERE = Path(__file__).resolve().parent
NAME_SURROGATE = 0x20000000
RECALL_ON_OPEN = 0x40000
RECALL_ON_DATA_ACCESS = 0x400000


def search(roots):
    source = json.loads((HERE / "source_map.json").read_bytes())
    missing = [r for r in source["rows"] if not r["verified_source_locations"]]
    expected = defaultdict(set)
    for r in missing:
        expected[r["registered_archive"].casefold()].add(r["registered_archive_sha256"])
        expected[PurePosixPath(r["registered_kernel"]).name.casefold()].add(r["registered_kernel_sha256"])
    counts = Counter()
    errors = Counter()
    by_name = Counter()
    hashed = Counter()
    exact, unavailable, archive_mismatches = [], [], []
    one_drive = os.environ.get("OneDrive")
    cloud = ("\\\\?\\" + str(Path(one_drive).resolve())).casefold() if one_drive else ""
    for root in roots:
        directory = "\\\\?\\" + str(root.resolve())
        pending = [directory]
        while pending:
            folder = pending.pop()
            in_cloud = bool(cloud and (folder.casefold() == cloud or folder.casefold().startswith(cloud + "\\")))
            try:
                with os.scandir(folder) as entries:
                    counts["directories_enumerated"] += 1
                    if in_cloud:
                        counts["onedrive_directories_enumerated"] += 1
                    for entry in entries:
                        try:
                            if entry.is_symlink() or entry.is_junction():
                                counts["junctions_or_symlinks_skipped"] += 1
                                continue
                            if entry.is_dir(follow_symlinks=False):
                                info = entry.stat(follow_symlinks=False)
                                if info.st_reparse_tag & NAME_SURROGATE:
                                    counts["other_name_surrogate_dirs_skipped"] += 1
                                else:
                                    pending.append(entry.path)
                                continue
                            counts["non_directory_entries_seen"] += 1
                            if in_cloud:
                                counts["onedrive_non_directory_entries_seen"] += 1
                            key = entry.name.casefold()
                            if key not in expected:
                                continue
                            by_name[key] += 1
                            info = entry.stat(follow_symlinks=False)
                            if info.st_file_attributes & (stat.FILE_ATTRIBUTE_OFFLINE | RECALL_ON_OPEN | RECALL_ON_DATA_ACCESS):
                                unavailable.append({"basename": entry.name, "reason": "online-only placeholder"})
                                continue
                            if info.st_reparse_tag & NAME_SURROGATE:
                                unavailable.append({"basename": entry.name, "reason": "name surrogate"})
                                continue
                            try:
                                with open(entry.path, "rb") as f:
                                    digest = hashlib.file_digest(f, "sha256").hexdigest()
                            except OSError as error:
                                unavailable.append({"basename": entry.name, "reason": f"Windows error {error.winerror}"})
                                continue
                            hashed[key] += 1
                            if digest in expected[key]:
                                exact.append({"path": entry.path.removeprefix("\\\\?\\"), "sha256": digest})
                            elif key.endswith(".zip"):
                                archive_mismatches.append({"basename": entry.name, "sha256": digest})
                        except OSError as error:
                            errors[f"entry metadata / {error.winerror}"] += 1
            except OSError as error:
                # Keep private directory names out of the receipt. Report the top-level area and error number.
                area = os.path.relpath(folder, directory).split(os.sep, 1)[0]
                errors[f"{area} / {error.winerror}"] += 1
    return {
        "roots": [str(p.resolve()) for p in roots], "unresolved_domains_at_start": [r["domain_id"] for r in missing],
        "method": "Exact case-insensitive basenames, including hidden names. Recurses into cloud directories, skips junctions/symlinks and leaves online-only file data unhydrated. Compares locally readable candidate bytes by SHA-256.",
        "scope": "Current mounted Windows volume tree under the executing account. Bounded nested-container search is recorded separately.",
        "counts": dict(sorted(counts.items())), "windows_errors_by_area_and_code": dict(sorted(errors.items())),
        "candidate_names": [{"basename": k, "named_entries": by_name[k], "hashed_files": hashed[k]}
                            for k in sorted(expected)],
        "exact_digest_matches": exact, "unread_candidate_files": unavailable,
        "same_name_different_archive_digest": archive_mismatches,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", action="append", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if os.name != "nt":
        p.error("This inventory uses Windows reparse-point and hydration flags.")
    args.output.write_text(json.dumps(search(args.root), indent=2) + "\n", encoding="utf-8")
