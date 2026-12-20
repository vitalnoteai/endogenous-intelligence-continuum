"""Reconstruct the study and rescore saved predictions, optionally replaying Git revisions."""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
PINNED = {
    "make_cases.py": "8e63d193f1a01a0f8155e1aa0b4c15cc6ff5519e901eff088d0204ccd85a6a7c",
    "score.py": "3f29376e624c0a03b40d2415060a765507f1c86d4c04da31760d117da5cbacc6",
}
BASELINE = "d70e8e14ab050c483cdae46daaf9c58056285e39"
PRIVATE_DIGEST = "083691dbcc58ca8265e4418acfa2794dcf0cd2a598d8a787c0b0232691b3c404"
MODEL = "07_Workspace/verification/continuum/language-study.json.gz"
ENTRY = "bridge.continuum.invention:predict_many"
CANDIDATE = "14daf4154094e43ead1feed91bcb4b6ef02a6b88"
SNAPSHOT = "27421a612660a6debfca875cb83d0cc72edf518186ea1a110a6f5479069fbf95"
CHILD = r"""
import importlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
module, fn = sys.argv[1].split(":")
predict_many = getattr(importlib.import_module(module), fn)
pred = predict_many(json.load(sys.stdin))
if type(pred) is not list or any(type(x) is not str for x in pred):
    raise ValueError("expected a list of strings")
print(json.dumps(pred, ensure_ascii=True))
"""


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def load_source(filename):
    path = ROOT / filename
    check(digest(path) == PINNED[filename], "changed " + filename)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def snapshot(repo, revision, folder):
    """Extract the bridge package and, for frozen EIC only, its language model."""
    check(re.fullmatch("[0-9a-f]{40}", revision) is not None, "expected a full Git commit")
    files = ["07_Workspace/bridge"]
    if revision == BASELINE:
        files.append(MODEL)
    data = subprocess.check_output([
        "git", "-C", str(repo), "archive", "--format=zip", revision, "--", *files
    ])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        check(z.comment.decode("ascii") == revision, "archive revision mismatch")
        z.extractall(folder)
    workspace = folder / "07_Workspace"
    if revision == CANDIDATE:
        check(digest(workspace / "bridge/continuum/invention/candidate.json") == SNAPSHOT,
              "archived candidate digest differs")
    return workspace


def run_candidate(workspace, cases):
    """Pass only unlabeled histories and settings to a fresh interpreter."""
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, ENTRY],
        input=json.dumps(cases, ensure_ascii=True).encode("ascii"),
        cwd=workspace, stdout=subprocess.PIPE, check=True
    )
    answers = json.loads(proc.stdout)
    check(len(answers) == len(cases), "expected one output for every input")
    return answers


def verify_split(split, scratch, scorer, generator, replay=False, candidate=None):
    shutil.copyfile(ROOT / (split + ".seed"), scratch / (split + ".seed"))
    generator.HERE = scorer.HERE = scratch
    generator.produce(split)
    rows = scorer.read_split(split)
    outputs = read(ROOT / (split + "-references.json"))
    check(tuple(outputs) == scorer.REFERENCES, "unexpected reference names")
    for i, row in enumerate(rows):
        actual = tuple(outputs[key][i] for key in scorer.REFERENCES[:3])
        check(scorer.simple(row["case"]) == actual, "simple vote mismatch")
    if replay:
        check(scorer.frozen_reference(rows) == outputs, "baseline replay mismatch")
    name = "baseline"
    if split == "private":
        outputs["candidate"] = read(ROOT / "private-candidate.json")
        if replay:
            cases = [row["case"] for row in rows]
            check(run_candidate(candidate, cases) == outputs["candidate"], "candidate replay mismatch")
        name = "assessment"
    result = scorer.assess(rows, outputs)
    result.update({"split": split, "case_sha256": scorer.DIGEST[split], "baseline": BASELINE,
                   "scorer_sha256": PINNED["score.py"]})
    expected = read(ROOT / (split + "-" + name + ".json"))
    check(result == expected, split + " report mismatch")
    print(split, "correct", result["counts"]["all"]["correct"])
    if split == "private":
        print("Exam passed" if result["pass"] else "Exam did not pass")
    return result


def find_repo():
    for parent in ROOT.parents:
        if (parent / ".git").exists() and (parent / "07_Workspace").is_dir():
            return parent
    raise ValueError("supply --repo with the repository root")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="replay the recorded Git revisions")
    parser.add_argument("--repo", type=Path, help="repository root used for --replay only")
    opts = parser.parse_args()
    manifest = read(ROOT / "record.json")
    for name, expected in manifest["sha256"].items():
        check(digest(ROOT / name) == expected, "file mismatch for " + name)
    check(manifest["baseline"] == BASELINE, "baseline revision mismatch")
    check(manifest["candidate"] == CANDIDATE, "candidate revision mismatch")
    check(manifest["candidate_snapshot_sha256"] == SNAPSHOT, "snapshot digest mismatch")
    check(manifest["entry"] == ENTRY, "candidate entry point mismatch")
    scorer = load_source("score.py")
    generator = load_source("make_cases.py")
    check(scorer.FROZEN == BASELINE and scorer.DIGEST["private"] == PRIVATE_DIGEST,
          "scorer does not match the original commitment")
    with tempfile.TemporaryDirectory() as name, tempfile.TemporaryDirectory() as candidate_path:
        scratch = Path(name)
        candidate = None
        if opts.replay:
            repo = opts.repo or find_repo()
            snapshot(repo, BASELINE, scratch / "baseline")
            candidate = snapshot(repo, manifest["candidate"], Path(candidate_path))
        for split in ("development", "private"):
            verify_split(split, scratch, scorer, generator, opts.replay, candidate)
    print("Evidence verified.")


if __name__ == "__main__":
    main()
