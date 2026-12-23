#!/usr/bin/env python3
"""Create or verify the inventory of archived evidence, using the Python standard library.

It covers the records that must never change silently because the running system reads them as
evidence. Living software (the workspace, the development program, workflows and top-level
documents) is versioned by git and is not listed here.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", "__pycache__", ".venv", "venv"}
ARCHIVED = ("01_", "02_", "03_", "04_", "05_", "06_", "08_")


def inventory():
    entries = []
    for path in sorted(ROOT.rglob("*"), key=lambda p: p.relative_to(ROOT).as_posix()):
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS for part in relative.parts) or not relative.parts[0].startswith(ARCHIVED):
            continue
        if not path.is_file():
            continue
        if path.name in {".DS_Store", "Thumbs.db", ".env"} or path.name.startswith(".env.") or path.suffix in {".pyc", ".pyo"}:
            continue
        payload = path.read_bytes()
        entries.append({"path": relative.as_posix(), "sha256": hashlib.sha256(payload).hexdigest(), "bytes": len(payload)})
    return entries


def checksums(entries):
    return "".join(f"{entry['sha256']}  {entry['path']}\n" for entry in entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the inventory after intentional edits")
    args = parser.parse_args()
    entries = inventory()
    manifest_path = ROOT / "FILE_MANIFEST.json"
    checksum_path = ROOT / "SHA256SUMS.txt"
    if args.write:
        manifest = {"release": "1.2.0", "scope": "Archived evidence: folders 01 to 06 and 08", "file_count": len(entries), "files": entries}
        manifest_path.write_bytes((json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
        checksum_path.write_bytes(checksums(entries).encode("utf-8"))
        print(f"Wrote inventory for {len(entries)} files")
        return
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["file_count"] != len(entries) or manifest["files"] != entries:
            raise ValueError("Manifest differs from current file paths, sizes, or hashes")
        if checksum_path.read_text(encoding="utf-8") != checksums(entries):
            raise ValueError("SHA256SUMS.txt differs from current file hashes")
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Evidence integrity: FAIL: {error}")
    print(f"Evidence integrity: PASS ({len(entries)} files)")


if __name__ == "__main__":
    main()
