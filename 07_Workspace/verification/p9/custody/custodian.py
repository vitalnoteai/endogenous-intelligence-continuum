"""One-use P9 custody controller. The two worker launches are the only scored submissions."""
import argparse
import datetime
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HOME = Path(__file__).resolve().parent
P9 = Path("07_Workspace/verification/p9")
TRIAL = P9 / "trial.py"
AUTHOR_LOCK = "d8da6602590bacbb4ffff92b79f80dc6c7b7c26cdb6fccd7a330cee987a7030f"
FILES = {"packets.json.gz", "answers.json.gz", "meters.json", "seal.json"}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(encode(value))


def filehash(path):
    with path.open("rb") as item:
        return hashlib.file_digest(item, "sha256").hexdigest()


def hashes(path):
    return {p.relative_to(path).as_posix(): filehash(p)
            for p in sorted(path.rglob("*")) if p.is_file()}


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def write(path, obj):
    with path.open("xb") as handle:
        handle.write(encode(obj) + b"\n")
        handle.flush()
        os.fsync(handle.fileno())


def extract(repo, commit, work):
    check(re.fullmatch("[0-9a-f]{40}", commit), "Expected full commit")
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()
    check(git("rev-parse", commit+"^{commit}") == commit, "Unknown commit")
    archive = work / "candidate.zip"
    git("archive", "--format=zip", "-o", str(archive), commit)
    with zipfile.ZipFile(archive) as book:
        check(book.comment.decode() == commit, "Wrong git archive")
        book.extractall(work / "archive")
    return filehash(archive)


def inputs(home, g, location):
    check(filehash(home / "author-lock.json") == AUTHOR_LOCK, "Unregistered authors")
    roster = load(home / "author-lock.json")
    seeds = load(home / "seed-lock.json")
    expected = dict(roster["author"])
    expected["seed-lock.json"] = roster["seed-lock.json"]
    expected["author-lock.json"] = AUTHOR_LOCK
    for f in (*"ABCDE", "order"):
        name = f + "-" + str(g) + ".hex"
        expected["seeds/" + name] = seeds[name]
    check(all(filehash(home / name) == key for name, key in expected.items()), "Author drift")
    rows = load(location / "projects.json.gz")
    check(len(rows) == 640 and {(p["family"], p["group"]) for p in rows} ==
          {(f, i) for f in "ABCDE" for i in range(128)}, "Missing or repeated project")
    check(all(set(t["first"]) == {"goal", "files"} and set(t["later"]) == {"change", "added"}
              for t in rows), "Metadata in worker payload")
    draw = dict(projects=digest(rows), count=640, generation=g, author_lock=AUTHOR_LOCK,
                first=digest([t["first"] for t in rows]), later=digest([t["later"] for t in rows]))
    check(load(location / f"draw-{g}.json") == draw, "Uncommitted draw")
    return rows, draw, expected


def snapshot(archive):
    workspace = archive / "07_Workspace"
    paths = [archive / TRIAL, workspace / "verification/p1/sandbox.py",
             workspace / "bridge/continuum/synthesis.py", workspace / "pilot_contract.py",
             *sorted((workspace / "bridge/continuum/briefs").glob("*.py"))]
    return {p.relative_to(archive).as_posix(): filehash(p) for p in paths}


def prepare(repo, commit, g):
    location = HOME / "custody" / str(g)
    work = HOME / ("private-" + str(g))
    rows, draw, expected = inputs(HOME, g, location)
    check(not (location / "READY.json").exists(), "Already sealed")
    work.mkdir()
    archive_hash = extract(repo, commit, work)
    archive = work / "archive"
    p9 = archive / P9
    check(filehash(p9 / "seed-lock.json") == expected["seed-lock.json"], "Seed manifest")
    check(filehash(p9 / "planning" / "author-lock.json") == AUTHOR_LOCK, "Source manifest")
    name = f"draw-{g}.json"
    draw_hash = filehash(location / name)
    check(filehash(p9 / "planning" / name) == draw_hash, "Draw commitment")
    check((archive / TRIAL).is_file(), "Missing entrypoint")
    check(not (p9 / "author" / "seeds" / f"A-{g}.hex").exists(), "Leaked seed")
    source = hashes(archive)
    snap = snapshot(archive)
    stage = work / "author"
    for name, code in expected.items():
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HOME / name, target)
    check(hashes(stage) == expected, "Incorrect disclosure")
    with (work / "first.json").open("xb") as f:
        f.write(encode([t["first"] for t in rows]))
    check(filehash(work / "first.json") == draw["first"], "Initial wire")
    receipt = dict(generation=g, commit=commit, archive=archive_hash, files=len(source),
                   source=digest(source), snapshot=snap, projects_gz=filehash(location / "projects.json.gz"),
                   author=expected, controller=filehash(Path(__file__)), draw=draw, draw_hash=draw_hash,
                   utc=stamp(), python=sys.version.split()[0])
    write(location / "READY.json", receipt)
    print("Ready", filehash(location / "READY.json"), "archive", archive_hash, flush=True)


def run(g, permit):
    location = HOME / "custody" / str(g)
    work = HOME / ("private-" + str(g))
    result = HOME / "results" / str(g)
    check(filehash(location / "READY.json") == permit, "Preflight hash")
    ready = load(location / "READY.json")
    rows, draw, expected = inputs(work / "author", g, location)
    check(ready["controller"] == filehash(Path(__file__)) and ready["generation"] == g and
          ready["author"] == expected == hashes(work / "author") and ready["draw"] == draw and
          ready["snapshot"] == snapshot(work / "archive") and
          ready["projects_gz"] == filehash(location / "projects.json.gz") and
          ready["source"] == digest(hashes(work / "archive")) and
          ready["archive"] == filehash(work / "candidate.zip"), "Prelaunch source drift")
    result.mkdir(parents=True)
    write(location / "STARTED.json", dict(utc=stamp(), generation=g, ready=permit, commit=ready["commit"]))
    previous = None
    receipts = {}
    for stage in ("first", "later"):
        message = work / (stage + ".json")
        if stage == "later":
            check(filehash(location / "FIRST.json") == receipts["first"], "Original seal")
            check(load(location / "FIRST.json")["answers"] == digest(previous), "Answer drift")
            # No revision request exists before the immutable first answer array is bound.
            with message.open("xb") as f:
                f.write(encode([dict(t["first"], **t["later"], previous=a)
                                for t, a in zip(rows, previous, strict=True)]))
        else:
            check(filehash(message) == draw["first"], "Initial packet")
        wire = filehash(message)
        out = result / stage
        pre = filehash(location / ("STARTED.json" if stage == "first" else "FIRST.json"))
        write(location / (stage.upper() + "-CLAIM.json"), dict(utc=stamp(), stage=stage, prior=pre, packets=wire))
        log = location / (stage + ".log")
        with log.open("xb") as capture:
            proc = subprocess.run([sys.executable, "-IB", str(TRIAL), "--stage", stage, "--input",
                                   str(message), "--out", str(out)], cwd=work / "archive",
                                  stdout=capture, stderr=subprocess.STDOUT, check=False)
        claim = filehash(location / (stage.upper() + "-CLAIM.json"))
        output = hashes(out)
        receipt = dict(utc=stamp(), generation=g, stage=stage, ready=permit, claim=claim,
                       code=proc.returncode, log=filehash(log), output=output, packets=wire)
        write(location / (stage.upper() + "-RETURN.json"), receipt)
        check(proc.returncode == 0, "Worker failed, preserve attempt")
        check(set(output) == FILES and filehash(message) == wire ==
              digest(load(out / "packets.json.gz")), "Mutated packets or absent receipts")
        answers = load(out / "answers.json.gz")
        check(isinstance(answers, list) and len(answers) == len(rows), "Incomplete answer vector")
        seal = load(out / "seal.json")
        check(seal["stage"] == stage and seal["count"] == 640 and
              seal["packets"] == wire and seal["answers"] == digest(answers) and
              seal["meters"] == digest(load(out / "meters.json")), "Stage binding")
        receipt.update(answers=digest(answers), returned=filehash(location / (stage.upper() + "-RETURN.json")),
                       sealed_utc=stamp())
        write(location / (stage.upper() + ".json"), receipt)
        receipts[stage] = filehash(location / (stage.upper() + ".json"))
        previous = answers
        print(stage, "sealed", flush=True)
    for stage in ("first", "later"):
        check(hashes(result / stage) == load(location / (stage.upper() + ".json"))["output"], "Result drift")
    check(ready["source"] == digest(hashes(work / "archive")) and
          ready["author"] == hashes(work / "author") and ready["snapshot"] == snapshot(work / "archive"),
          "Postlaunch source drift")
    write(location / "RETIRED.json", dict(generation=g, commit=ready["commit"], utc=stamp(), ready=permit,
          stages=receipts, source=ready["source"], output=hashes(result),
          started=filehash(location / "STARTED.json"), projects_gz=filehash(location / "projects.json.gz")))
    print("Retired", filehash(location / "RETIRED.json"), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("prepare", "run"))
    cli.add_argument("--generation", type=int, choices=(1, 2, 3), required=True)
    cli.add_argument("--repo", type=Path)
    cli.add_argument("--commit")
    cli.add_argument("--permit")
    args = cli.parse_args()
    if args.mode == "prepare":
        prepare(args.repo, args.commit, args.generation)
    else:
        run(args.generation, args.permit)
