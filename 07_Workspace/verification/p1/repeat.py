"""Second, independent P1 draw. The first frozen worker stays available for historical replay."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trial
import verify
from trial import HERE, box, contract, require, digest, sha

BOUNDS = box.CANDIDATE.with_name("feasible.py")
FIRST = box.CANDIDATE
COMMITMENT = HERE / "second-commitment.json"
INPUT = "14ba6ccc69ebba44fc1809e1090f81dd85e49fd5390387858f1d300903ceb1eb"


class Program:
    """A closed source bundle with two registered files. No caller-provided executable text."""
    @staticmethod
    def read_text(encoding):
        return (FIRST.read_text(encoding=encoding) + "\n" + BOUNDS.read_text(encoding=encoding)
                + "\nadvance = bounded(advance)\n")


def configure():
    require(sha(COMMITMENT.read_bytes()) == "9b08416cc81301428ea838454eff5b4978f07eb0502798c57249c7aa95201a41",
            "Second commitment changed.")
    require(box.CANDIDATE is FIRST, "Use a clean process for a different trial generation.")
    trial.FILES = [*trial.FILES, BOUNDS, Path(__file__).resolve(), COMMITMENT, HERE / "repeat.md"]
    trial.SECRET = INPUT
    trial.PIN = HERE / "second-freeze.json"
    box.CANDIDATE = Program
    verify.worker.advance = trial.load(BOUNDS).bounded(verify.worker.advance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exam", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--write-summary", action="store_true")
    args = parser.parse_args()
    configure()
    if args.verify:
        data = verify.validate_all(args.out)
        summary = args.out / "summary.json"
        if args.write_summary:
            with summary.open("xb") as f:
                f.write(trial.json.dumps(data, sort_keys=True, indent=2).encode()+b"\n")
        require(digest(data) == digest(contract.loads(summary.read_bytes())), "Changed summary.")
        print("Second protocol verified. All 1,620 submissions and all three log chains reproduced.")
        print("Complete service by split", {k: r["service"] for k, r in data["trials"].items()})
    elif args.exam:
        trial.run(args.out, "exam", args.exam)
    else:
        a = trial.run(args.out, "public1")
        b = trial.run(args.out, "public2")
        require(digest(a["evidence"]) == digest(b["evidence"]), "Different public outputs.")


if __name__ == "__main__":
    main()
