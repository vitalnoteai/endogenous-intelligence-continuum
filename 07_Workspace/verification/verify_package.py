"""Audit the owner-supplied archive without installing generators in the learner."""
import argparse
import csv
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "bridge/kit"
EVIDENCE = ROOT / "verification/continuum"
ARCHIVE = "75092ac74fd3f611489b01346aa7e8b96686323a464e8451800b6bd223464d63"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check(archive, tmp):
    from pypdf import PdfReader

    data = archive.read_bytes()
    require(sha(data) == ARCHIVE, "Archive differs from the reviewed edition.")
    with zipfile.ZipFile(BytesIO(data)) as parent:
        for entry in json.loads(parent.read("INTEGRITY.json"))["contents"]:
            value = parent.read(entry["file"])
            require(len(value) == entry["bytes"] and sha(value) == entry["sha256"], entry["file"])
        with zipfile.ZipFile(BytesIO(parent.read("EIC-Vector-Cut-Handoff.zip"))) as assets:
            for name in assets.namelist():
                if name.startswith("brand/") or name == "EIC-Reference.html":
                    target = ROOT / name if name.startswith("brand/") else ROOT / "reference" / name
                    require(assets.read(name) == target.read_bytes(), name)
        with zipfile.ZipFile(BytesIO(parent.read("EIC-Engineering-Kit.zip"))) as kit:
            kit.extractall(tmp)
        base = tmp / "EIC-Engineering-Kit"
        book = json.loads((base / "blueprint.json").read_bytes())
        pdf = PdfReader(BytesIO(parent.read("EIC-Global-Architecture.pdf")))
        require(len(book) == len(pdf.pages) == 112, "Page count")
        for i, (spec, page) in enumerate(zip(book, pdf.pages), 1):
            require(page.extract_text() == spec["body"] and spec["requirement"] == f"R{i:02}", str(i))
        require(len(PdfReader(BytesIO(parent.read("EIC-60-Verification.pdf"))).pages) == 6, "Report")
    for file in VENDOR.rglob("*"):
        if not file.is_file() or "__pycache__" in file.parts:
            continue
        name = file.relative_to(VENDOR).as_posix()
        original = base / ("integrated/engine.py" if name == "engine.py" else name)
        expected = original.read_bytes()
        if name in ("engine.py", "connections.py", "runtime.py"):
            expected = expected.replace(b"sys.path.insert(0,str(Path(__file__).resolve().parents[1]))\n", b"")
            for mod in (b"logic", b"runtime", b"connections"):
                expected = expected.replace(b"from " + mod + b" import", b"from ." + mod + b" import")
        require(expected == file.read_bytes(), name)
    for src in ("traceability.csv", "integrated/evidence/mechanisms.csv"):
        require((base / src).read_bytes() == (EVIDENCE / Path(src).name).read_bytes(), src)
    sys.path.insert(0, str(ROOT))
    from bridge.kit import engine
    with (EVIDENCE / "mechanisms.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(engine.OPS) == 60, "Operation count")
    for r in rows:
        attr = getattr(engine.System, r["implementation"].split(".")[-1])
        require(f"OP{attr.op:02}" == r["id"] and int(r["calls"]) > 0 and
                r["contract"] == engine.OPS[r["id"]]["acceptance_test"], r["id"])
    # Run the shipped adversarial contracts on the package-relative imports used in the workspace.
    script = ("import sys, unittest; sys.path.insert(0,sys.argv[1]); "
              "from bridge.kit import engine; sys.modules['engine']=engine; "
              "sys.argv=['test_contracts']; unittest.main(module='test_contracts')")
    subprocess.run([sys.executable, "-B", "-c", script, str(ROOT)], cwd=base / "integrated", check=True)
    subprocess.run([sys.executable, "-B", "verify.py"], cwd=base, check=True)
    return base


def compare(base, replay, fresh):
    saved = base / "integrated/evidence"
    verified = []
    for f in sorted(saved.glob("*.json")):
        require(json.loads(f.read_bytes()) == json.loads((replay / f.name).read_bytes()), f.name)
        verified.append(f.name)
    results = dict(archive_sha256=ARCHIVE, reproduced=verified)
    for label, directory in (("saved", replay), ("fresh", fresh)):
        get = lambda name: json.loads((directory / (name + ".json")).read_bytes())
        summary = get("summary")
        trace = get("integrated-trace")
        require(trace["first"]["receipts"] == trace["reopened"]["receipts"] == 1, "Duplicate")
        require(trace["first"]["result"]["withdrawn"] and not trace["reopened"]["result"]["effects"], "Retry")
        results[label] = dict(summary=summary, exceptions=[w for w in get("fresh-worlds") if not w["optimal"]])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--runs", type=Path, help="Parent of replay/ and fresh/ outputs from the original kit")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        base = check(args.archive, Path(work))
        if args.runs:
            report = compare(base, args.runs / "replay", args.runs / "fresh")
            text = json.dumps(report, indent=2, sort_keys=True) + "\n"
            if args.out:
                args.out.write_text(text, encoding="utf-8", newline="\n")
            else:
                print(text)
    print("Verified archive, 112 architecture records, Vector Cut, 60 adapted contracts and kit baseline.")
