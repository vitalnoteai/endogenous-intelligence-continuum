"""Inventory original archive members, Python syntax, evidence files and version declarations without importing them."""
import argparse
import ast
import collections
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
from zipfile import BadZipFile, ZipFile

HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parent
REGISTRY = VALIDATION / "provenance/domain_smoke/execution_registry.csv"
CONTRACTS = VALIDATION / "peak_validation/domain_contracts.json"
BUNDLE_HASH = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
MAX_MEMBER = 512 * 1024**2
TEXT = {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".csv", ".py", ".rst"}
LOCK_NAMES = {"requirements.txt", "requirements.in", "environment.yml", "environment.yaml", "pyproject.toml",
              "pylock.toml", "pipfile.lock", "poetry.lock", "uv.lock", "package-lock.json", "setup.py"}


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def python_structure(raw):
    try:
        tree = ast.parse(raw)
    except (ValueError, SyntaxError, UnicodeError) as err:
        return {"parse_error": type(err).__name__}
    nodes = list(ast.walk(tree))
    imported = set()
    identifiers = set()
    calls = set()
    for node in nodes:
        if isinstance(node, ast.Import):
            imported.update(x.name for x in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add("." * node.level + (node.module or ""))
        if isinstance(node, ast.Name):
            identifiers.add(node.id)
        elif isinstance(node, ast.arg):
            identifiers.add(node.arg)
        elif isinstance(node, ast.Attribute):
            identifiers.add(node.attr)
        if isinstance(node, ast.Call):
            calls.add(ast.dump(node.func, include_attributes=False))
    return {"functions": sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) for n in nodes),
            "classes": sum(isinstance(n, ast.ClassDef) for n in nodes),
            "distinct_loaded_or_bound_names_and_attributes": len(identifiers),
            "distinct_syntactic_call_targets": len(calls), "call_sites": sum(isinstance(n, ast.Call) for n in nodes),
            "distinct_import_statements_targets": len(imported),
            "comparison_sites": sum(isinstance(n, ast.Compare) for n in nodes),
            "assert_sites": sum(isinstance(n, ast.Assert) for n in nodes),
            "if_or_conditional_expression_sites": sum(isinstance(n, (ast.If, ast.IfExp)) for n in nodes),
            "iteration_sites": sum(isinstance(n, (ast.For, ast.AsyncFor, ast.While, ast.comprehension)) for n in nodes)}


def archive_items(raw, kind):
    if kind == "zip":
        with ZipFile(io.BytesIO(raw)) as package:
            for i in package.infolist():
                if not i.is_dir():
                    yield i.filename, i.file_size, lambda i=i: package.read(i)
    else:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as package:
            for i in package:
                if i.isfile():
                    yield i.name, i.size, lambda i=i: package.extractfile(i).read()


def inspect(bundle):
    with bundle.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != BUNDLE_HASH:
            raise ValueError("Owner archive identity differs")
    with REGISTRY.open(encoding="utf-8-sig", newline="") as f:
        registry = list(csv.DictReader(f))
    contracts = json.loads(CONTRACTS.read_bytes())["domains"]
    products = sorted({c["product_name"] for d in contracts for c in d["comparators"]})
    patterns = {}
    for name in products:
        terms = [part.strip().encode("utf-8") for part in name.split(" / ")]
        patterns[name] = [re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(t) + rb"(?![A-Za-z0-9_])",
                                     0 if t.isupper() else re.I) for t in terms]
    packages = {}
    meta_cache = {}

    def visit(raw, kind, depth):
        fingerprint = sha(raw)
        if fingerprint in packages:
            return fingerprint
        records = []
        packages[fingerprint] = {"members": records}
        try:
            for name, size, read in archive_items(raw, kind):
                path = PurePosixPath(name)
                suffix = path.suffix.lower()
                row = {"path_sha256": sha(name.encode()), "extension": suffix, "bytes": size}
                records.append(row)
                if size > MAX_MEMBER:
                    row["skip"] = "member size limit"
                    continue
                contents = read()
                h = sha(contents)
                row["sha256"] = h
                if suffix == ".zip" or name.lower().endswith((".tar", ".tgz", ".tar.gz")):
                    if depth >= 10:
                        row["skip"] = "container depth limit"
                    else:
                        row["container"] = visit(contents, "zip" if suffix == ".zip" else "tar", depth+1)
                if suffix in TEXT and h not in meta_cache:
                    # Cache syntax and document metadata by content; no source or records are exported.
                    meta = {}
                    if suffix == ".py":
                        meta["python"] = python_structure(contents)
                    if suffix == ".csv":
                        try:
                            header = next(csv.reader(io.StringIO(contents.splitlines()[0].decode("utf-8-sig"))))
                            meta["header_columns"] = len(header)
                        except (UnicodeError, IndexError, StopIteration, csv.Error):
                            meta["header_columns"] = None
                    # Limit product-name scans to complete text files smaller than 4 MiB.
                    if len(contents) <= 4 * 1024**2 and suffix not in {".csv", ".py"}:
                        meta["product_names"] = [n for n, rs in patterns.items() if any(p.search(contents) for p in rs)]
                    meta_cache[h] = meta
                meta = meta_cache.get(h, {})
                if "python" in meta:
                    row["python"] = meta["python"]
                if "header_columns" in meta:
                    row["csv_header_columns"] = meta["header_columns"]
                if "product_names" in meta:
                    row["product_name_scan"] = meta["product_names"]
                if path.name.lower() in LOCK_NAMES:
                    row["dependency_declaration"] = path.name.lower()
        except (BadZipFile, tarfile.TarError, EOFError) as err:
            packages[fingerprint]["error"] = type(err).__name__
        return fingerprint

    roots = {}
    with ZipFile(bundle) as outer:
        by_name = {PurePosixPath(n).name: n for n in outer.namelist()}
        for r in registry:
            fingerprint = r["archive_sha256"]
            if fingerprint not in packages:
                raw = outer.read(by_name[r["archive"]])
                if sha(raw) != fingerprint:
                    raise ValueError(r["archive"])
                visit(raw, "zip", 0)
            roots[r["domain_id"]] = fingerprint
    return {"bundle_sha256": BUNDLE_HASH, "domain_roots": roots, "packages": packages}


def summarize(catalog):
    packages = catalog["packages"]
    rows = [r for p in packages.values() for r in p["members"]]
    direct = [r for k in set(catalog["domain_roots"].values()) for r in packages[k]["members"]]
    measures = collections.Counter()
    for r in rows:
        for name, value in r.get("python", {}).items():
            if isinstance(value, int):
                measures[name] += value
    return {"unique_containers": len(packages), "unreadable_containers": sum("error" in p for p in packages.values()),
            "direct_files_across_registered_archives": len(direct),
            "files_across_distinct_containers": len(rows), "hashed_files": sum("sha256" in r for r in rows),
            "skipped_members": sum("skip" in r for r in rows),
            "python_members": sum("python" in r for r in rows),
            "python_parse_errors": sum("parse_error" in r.get("python", {}) for r in rows),
            "csv_members": sum(r["extension"] == ".csv" for r in rows),
            "dependency_declarations": sum("dependency_declaration" in r for r in rows),
            "files_scanned_for_registered_product_names": sum("product_name_scan" in r for r in rows),
            "product_name_hits_by_file": dict(sorted(collections.Counter(n for r in rows for n in r.get("product_name_scan", [])).items())),
            "syntax_counts_across_members": dict(sorted(measures.items()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path, help="Fresh directory for receipts")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False, parents=True)
    catalog = inspect(args.bundle)
    raw = json.dumps(catalog, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    (args.output / "catalog.json.gz").write_bytes(gzip.compress(raw, mtime=0))
    summary = summarize(catalog)
    summary["uncompressed_catalog_sha256"] = sha(raw)
    (args.output / "summary.json").write_bytes((json.dumps(summary, indent=2, sort_keys=True)+"\n").encode())
    print(json.dumps(summary, sort_keys=True))
