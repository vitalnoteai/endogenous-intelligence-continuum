"""Replay the P1 through P4 engineering decisions. No network or new test draws."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import zlib

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
P4 = HERE/"p4"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def run(script, *args):
    command = [sys.executable,"-IB",str(HERE/script),*map(str,args)]
    result = subprocess.run(command, cwd=REPO, capture_output=True)
    if result.returncode:
        sys.stderr.buffer.write(result.stdout+result.stderr)
        result.check_returncode()
    print("OK",script,flush=True)


def load(path):
    blob = path.read_bytes()
    return json.loads(zlib.decompress(blob) if path.suffix == ".zlib" else blob)


def reproduce():
    sys.path.insert(0,str(P4))
    from statistics_check import assess
    from arms import configure
    from bridge.continuum.construction import fit_job
    from bridge.continuum.procedures import prepare
    from bridge.kit.engine import digest
    sources, keys, submissions, signatures, templates = [],[],[],set(),set()
    args = []
    for letter in "ABC":
        a, b = P4/"author"/letter, P4/"results"/letter
        args.extend(["--partition",letter,a/"input.json",a/"keys.json",b/"parents.json",b/"decisions.json"])
        partition = load(a/"input.json")
        saved = load(b/"training.zlib")
        fits = load(b/"full-fit.zlib")
        for g,history,fit in zip(partition,saved,fits,strict=True):
            rebuilt = prepare(g["sources"])
            check(rebuilt == history,"Changed history or rejected proposal.")
            fresh = fit_job(dict(rows=g["target"],spec=configure("full",rebuilt)))
            check(fresh == fit,"Changed derivation.")
            method = fit["evidence"]["method"]
            check(method["origin"] == digest(history["rule"]) and
                  method["program"] not in [s["program"] for s in history["support"]],
                  "Missing derivation or repeated earlier procedure.")
            signatures.add(digest(method["program"]))
            templates.add(digest(history["rule"]["pattern"]))
        sources.extend(partition)
        keys.extend(load(a/"keys.json"))
        submissions.extend(load(b/"decisions.json"))
    report = assess(sources,keys,submissions)
    check(report == load(P4/"assessment.json") and len(submissions) == 576 and
          all(c["accepted"] for r in report.values() for c in r["comparisons"].values()),
          "Service comparison does not qualify.")
    print("Rebuilt 576 programs.",len(signatures),"distinct bodies and",len(templates),"rule patterns.",flush=True)
    run("p4/review/verify_controls.py","--repo",REPO,*args)


def main():
    run("plan/check_plan.py")
    run("p1/approval.py")
    run("p2/author/verify_receipt.py",HERE/"p2")
    run("p2/trial.py")
    run("p2/review/verify.py","--repo",REPO)
    run("p3/trial.py")
    run("p3/author/verify_receipt.py",HERE/"p3/results")
    with TemporaryDirectory() as tmp:
        out = Path(tmp)/"p3.json"
        run("p3/review/p3_grade.py",HERE/"p3/author/input.json",HERE/"p3/results/decisions.json","--out",out)
        check(load(out) == load(HERE/"p3/review/report.json"), "P3 grading report changed.")
    run("p4/author/verify_custody.py")
    reproduce()
    with TemporaryDirectory() as tmp:
        out = Path(tmp)/"receipts.json"
        run("p4/review/receipt_checks.py",P4/"author",P4/"results","--out",out)
        check(load(out) == load(P4/"review/receipt-audit.json"),"Production or resource report changed.")
    print("P1 through P4 checks reproduced for the registered scope.")


if __name__ == "__main__":
    main()
