"""Replay independent P4 controls against the frozen revision, using local Git only."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
REVISION = "f9e634f2e8034fe12019e2c08f8f2e5a77a86f17"


def check(value, message):
    if not value:
        raise ValueError(message)


def run(script, *args):
    subprocess.run([sys.executable, "-I", "-B", str(HERE / script), *map(str,args)], check=True)


def frozen(repo, name):
    return subprocess.check_output(["git", "-C", str(repo), "show",
                                    REVISION + ":07_Workspace/verification/p4/" + name])


def compare(result, filename):
    check(result.read_bytes() == (HERE / filename).read_bytes(), "changed " + filename)


def controls(repo, temp):
    raw = subprocess.check_output(["git", "-C", str(repo), "archive", "--format=zip", REVISION,
                                   "--","07_Workspace/bridge","07_Workspace/pilot_contract.py"])
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(z.comment.decode() == REVISION, "unexpected candidate revision")
        z.extractall(temp)
    ws = temp / "07_Workspace"
    out = temp / "control.json"
    run("test_grading.py")
    run("test_interpreter.py","--out",out)
    compare(out,"reference-self-check.json")
    run("test_interpreter.py","--workspace",ws,"--out",out)
    compare(out,"candidate-interpreter.json")
    run("diagnostic_checks.py",ws,"--out",out)
    compare(out,"candidate-diagnostics.json")


def score(repo, sources, temp):
    names = ("input","keys","parents","decisions")
    arguments, seen = [], set()
    for name,*paths in sources:
        check(name in ("A","B","C") and name not in seen,"specified partitions")
        seen.add(name)
        suffix = "" if name == "A" else "-" + name
        frozen_input = json.loads(frozen(repo,"commitment" + suffix + ".json"))
        for kind, source in zip(names,paths,strict=True):
            if kind in ("input","keys"):
                data = Path(source).read_bytes()
                if data.startswith(b"\x1f\x8b"):
                    import gzip
                    data = gzip.decompress(data)
                check(hashlib.sha256(data).hexdigest() == frozen_input["files"][kind+".json"],
                      "commitment mismatch for " + name + "/" + kind)
        arguments.extend(["--partition",name,*paths])
    check(seen == set("ABC"), "all three registered partitions required")
    out = temp / "pooled.json"
    run("p4_grade.py",*arguments,"--out",out)
    expected = json.loads((HERE / "pooled.json").read_bytes())
    actual = json.loads(out.read_bytes())
    # Compare hashes of the original bytes even if distribution adds gzip compression.
    for name,*paths in sources:
        for kind,path in zip(names,paths,strict=True):
            data = Path(path).read_bytes()
            if data.startswith(b"\x1f\x8b"):
                import gzip
                data = gzip.decompress(data)
            actual["sha256"][name][kind] = hashlib.sha256(data).hexdigest()
    check(expected == actual, "independent score changed")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--skip-controls", action="store_true")
    locations = ap.add_mutually_exclusive_group()
    locations.add_argument("--partition", nargs=5, action="append",
                           metavar=("NAME","INPUT","KEYS","PARENTS","DECISIONS"))
    locations.add_argument("--root", type=Path, help="directory with A/B/C subdirectories")
    locations.add_argument("--study", type=Path, help="directory with author/A and results/A, and similarly B and C")
    args = ap.parse_args()
    sources = args.partition
    if args.root:
        sources = [[name,*[args.root / name / (kind+".json") for kind in ("input","keys","parents","decisions")]]
                   for name in "ABC"]
    if args.study:
        sources = []
        for name in "ABC":
            paths = []
            for kind in ("input","keys","parents","decisions"):
                region = "author" if kind in ("input","keys") else "results"
                path = args.study / region / name / (kind+".json")
                paths.append(path if path.exists() else path.with_suffix(".json.gz"))
            sources.append([name,*paths])
    check(sources or not args.skip_controls, "nothing selected")
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        if not args.skip_controls:
            controls(args.repo,temp)
            print("Frozen interpreter and diagnostic controls reproduced.")
        if sources:
            score(args.repo,sources,temp)
            print("Registered inputs and pooled score verified.")
        if args.study:
            outcome = temp / "receipt-audit.json"
            run("receipt_checks.py",args.study/"author",args.study/"results","--out",outcome)
            compare(outcome,"receipt-audit.json")
            print("Recorded proposals, production, traces and resource totals reproduced.")


if __name__ == "__main__":
    main()
