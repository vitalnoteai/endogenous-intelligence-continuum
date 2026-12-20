"""Verify original trials, replacement trials and the two designated AI review records."""
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sandbox import require, sha, contract


def packet(folder, key):
    manifest = folder / "author" / "manifest.json"
    require(sha(manifest.read_bytes()) == key, "Wrong custodian manifest.")
    for path, expected in contract.loads(manifest.read_bytes())["files"].items():
        require(sha((folder/"author"/path).read_bytes()) == expected, "Changed "+path)
    require((folder/"retired.json").read_bytes() == (folder/"author"/"input.json").read_bytes(),
            "Retired inputs differ from exam.")


def decide():
    review = contract.loads((HERE / "approval.json").read_bytes())
    require(set(review["reviewers"]) == {"custody", "grading"}, "Both reviews required.")
    for path, digest in review["files"].items():
        require(sha((HERE/path).read_bytes()) == digest, "Changed release evidence "+path)
    require(all(x["decision"] == "pass" and x["report"] in review["files"]
                for x in review["reviewers"].values()), "Reviewer veto or missing record.")
    require(len({x["report"] for x in review["reviewers"].values()}) == 2, "Duplicate review.")
    first, second = [contract.loads((HERE/d/"summary.json").read_bytes())["trials"]
                     for d in ("receipts", "confirmation")]
    require(first["exam"]["service"] is False and first["exam"]["totals"]["default"]["unresolved"] == 6,
            "Historical failure changed.")
    require(all(x["service"] is True for x in second.values()), "Incomplete service.")
    for series in (first, second):
        require(series["public1"]["records"] == series["public2"]["records"], "Public mismatch.")
        require(series["exam"]["records"] != series["public1"]["records"], "Exam reused public cases.")
    require(len({x["trial"] for series in (first, second) for x in series.values()}) == 6, "Attempt reused.")
    return review["scope"]


if __name__ == "__main__":
    packet(HERE/"receipts", "94e48fb90726388f397edcbe6bfad7ef5fccccca14501fcbb4f18803e8494fb7")
    packet(HERE/"confirmation", "9b08416cc81301428ea838454eff5b4978f07eb0502798c57249c7aa95201a41")
    for script, args in [("verify.py", []), ("repeat.py", ["--out", str(HERE/"confirmation"), "--verify"])]:
        subprocess.run([sys.executable, "-IB", str(HERE/script), *args], capture_output=True, check=True)
    print("P1 pass under the owner's AI review procedure.", decide())
