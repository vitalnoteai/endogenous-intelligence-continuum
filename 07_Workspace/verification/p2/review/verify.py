"""Validate the retired P2 grading packet. Optional frozen replay from local Git."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
REV = "e2ab397bf6dff38f54c30a8df8d5854cf6942e95"


def check(value, message):
    if not value:
        raise ValueError(message)


def run(name, *args):
    subprocess.run([sys.executable, "-I", "-B", str(HERE/name), *map(str, args)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    signed = json.loads((HERE/"record.json").read_bytes())
    check(signed["revision"] == REV, "wrong revision")
    for key, val in signed["sha256"].items():
        check(hashlib.sha256((HERE / key).read_bytes()).hexdigest() == val, "changed " + key)
    run("preflight.py")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        receipt = root / "custody.json"
        run("custody_review.py", args.repo / "07_Workspace/verification/p2", "--out", receipt)
        check(receipt.read_bytes() == (HERE / "custody-regrade.json").read_bytes(), "custody disagreement")
        if args.replay:
            data = subprocess.check_output(["git", "-C", str(args.repo), "archive", "--format=zip", REV,
                                            "--", "07_Workspace/bridge", "07_Workspace/pilot_contract.py"])
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                check(z.comment.decode() == REV, "wrong snapshot")
                z.extractall(root)
            output = root/"replayed.json"
            run("p2_review.py", root/"07_Workspace", "--out", output)
            check(output.read_bytes() == (HERE/"p2-results-e2ab397.json").read_bytes(), "replay differs")
    print("P2 grading evidence verified.")


if __name__ == "__main__":
    main()
