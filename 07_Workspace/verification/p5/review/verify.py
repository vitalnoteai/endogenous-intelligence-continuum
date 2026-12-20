"""Verify the independent P5 review using the published packet and two local Git commits."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ORIGINAL = "530d74d576a3181dbbeaaa6957083b2b0dfd8307"
CORRECTED = "362aabb0eda6a0c43d9cc77b6d6f6450f3071a12"
STRICT_FAILURE = "ValueError: A/D05/14/fresh duplicate-stage assignment"


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def archive(repo, revision, dest, p4):
    paths = ["07_Workspace/bridge", "07_Workspace/pilot_contract.py"]
    if p4:
        paths += [f"07_Workspace/verification/p4/results/{letter}/full-fit.zlib" for letter in "ABC"]
    result = dest.with_suffix(".tar")
    with result.open("wb") as out:
        subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", revision, *paths],
                       stdout=out, check=True)
    with tarfile.open(result) as tar:
        tar.extractall(dest, filter="data")
    return dest/"07_Workspace"


def command(script, *args, expected=0, final_line=None):
    task = subprocess.run([sys.executable, "-I", "-B", str(HERE/script), *(str(x) for x in args)],
                          text=True, capture_output=True)
    if task.returncode != expected or (final_line and task.stderr.strip().splitlines()[-1] != final_line):
        raise RuntimeError(task.stdout + task.stderr)
    print(script.name if isinstance(script, Path) else script, final_line or task.stdout.strip(), flush=True)


def verify(packet, repo, temp):
    recorded = HERE/"evidence"
    score_args = []
    for letter in "ABC":
        authored = packet/"author"/letter
        command(authored/"validate.py", authored, "--groups", 96)
        score_args += ["--set", letter, authored/"input.json", authored/"key.json",
                       packet/"results"/letter/"decisions.json"]
    command("p5_grade.py", *score_args, "--out", temp/"strict", expected=1, final_line=STRICT_FAILURE)
    command("registered.py", packet, temp/"assessment")
    command(packet/"author"/"B"/"author.py", "--entropy", packet/"pilot-B.hex",
            "--groups", 16, "--out", temp/"pilot")
    pilot = temp/"pilot"/"input.json"
    command("selftest.py", pilot)
    before = archive(repo, ORIGINAL, temp/"before", True)
    after = archive(repo, CORRECTED, temp/"after", False)
    command("challenge.py", before, pilot, temp/"diagnostic.json", expected=1)
    command("challenge.py", after, pilot, temp/"amended.json")
    command("repeated.py", before, pilot, temp/"original-duplicates.json")
    command("repeated.py", after, pilot, temp/"amended-duplicates.json")
    command("audit.py", before, packet, temp/"audit.json")
    evidence = list(recorded.rglob("*.json"))
    check(len(evidence) == 16, "missing study artifacts")
    for file in evidence:
        rel = file.relative_to(recorded)
        check(file.read_bytes() == (temp/rel).read_bytes(), f"replay differs at {rel}")
    print(f"Reproduced {len(evidence)} evidence files, including the original checker flag and release defect.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path, help="Published 07_Workspace/verification/p5 directory")
    parser.add_argument("--repo", type=Path, help="Local checkout root when the packet is external")
    args = parser.parse_args()
    packet = args.packet.resolve()
    repo = args.repo.resolve() if args.repo else packet.parents[2]
    manifest = json.loads((HERE/"sha256.json").read_bytes())
    for name, expected in manifest.items():
        check(hashlib.sha256((HERE/name).read_bytes()).hexdigest() == expected, f"review file drift {name}")
    with TemporaryDirectory() as tmp:
        verify(packet, repo, Path(tmp))
