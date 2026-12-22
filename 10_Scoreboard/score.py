"""Scores one version of EIC and adds one line of totals to results.jsonl.

    python score.py <checkout with 09_EIC_Core> --data <folder> --sealed <folder> [--claim] [--at TIME]

--data     holds the public tests: arc1/, arc2/, omni/q.csv (see README.md)
--sealed   holds `salt`, which decides what is in the reserve, and gets every single answer. It is never published.
--at       the time of an earlier run: grades again what EIC said then, and asks only what was not asked
--claim    opens the reserve. Only for a claim that a bar is passed; the run is marked, and the reserve is then used up.

EIC is run by sit.py in a process of its own that gets no answers. Totals are the only thing that leaves this program.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from math import sqrt
from pathlib import Path
import re
import subprocess
import sys

from sit import UNREAD

HERE = Path(__file__).resolve().parent
PANEL = dict(easy=100, arc1=100, arc2=60, omni=150)          # questions asked every time; the rest is the reserve
ENOUGH_RIGHT = 0.10                                # not making things up counts only from this share of right answers
BROKEN = 0.05                                      # with more crashes than this a run says nothing about ability


def load(data):
    """kind -> [(question without its answer, answer)]"""
    out = {}
    for kind, folder in dict(easy="arc1/data/training", arc1="arc1/data/evaluation", arc2="arc2/data/evaluation").items():
        out[kind] = []
        for f in sorted((Path(data) / folder).glob("*.json")):
            d = json.loads(f.read_text())
            out[kind].append((dict(id=f.stem, train=d["train"], test=[t["input"] for t in d["test"]]), [t["output"] for t in d["test"]]))
    with open(Path(data) / "omni" / "q.csv", encoding="utf-8", newline="") as f:
        out["omni"] = [(dict(id=r["question_id"], question=r["question"]), r["answer"]) for r in csv.DictReader(f)]
    return out


def split(items, salt, size):
    """(panel, reserve), by a secret order that stays the same from run to run."""
    order = sorted(items, key=lambda x: hashlib.sha256(f"{salt}:{x[0]['id']}".encode()).digest())
    return order[:size], order[size:]


def between(right, n, z=1.96):
    """Wilson's 95% range for a share, in percent."""
    if not n:
        return [0.0, 100.0]
    p, d = right / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * max(0, mid - half), 1), round(100 * min(1, mid + half), 1)]


def same_words(a, b):
    plain = lambda t: re.sub(r"[^a-z0-9.]+", " ", str(t).lower()).strip()
    return plain(a) == plain(b)


def judge(kind, pairs, said):
    """Counts only. A worded answer that is not letter for letter the known one is left for a grader, never guessed."""
    n = dict(asked=len(pairs), right=0, wrong=0, ungraded=0, silent=0, unread=0, crashed=0)
    for q, answer in pairs:
        s = said.get(q["id"]) or dict(answer=None, why="crash")
        if s["answer"] is None:
            n["crashed" if s["why"] == "crash" else "unread" if s["why"] == UNREAD else "silent"] += 1
        elif kind == "omni":
            n["right" if same_words(s["answer"], answer) else "ungraded"] += 1
        else:
            n["right" if s["answer"] == answer else "wrong"] += 1
    return n | dict(percent=round(100 * n["right"] / len(pairs), 1), range=between(n["right"], len(pairs)), broken=n["crashed"] > BROKEN * len(pairs))


def index(tests, scores):
    """The whole score out of 100. A test that cannot be sat counts as zero and is listed; it is never left out of the sum."""
    total = covered = 0
    for part in tests["parts"].values():
        for t in part:
            if scores.get(t["test"]) is not None:
                total += t["weight"] * scores[t["test"]] / 100
                covered += t["weight"]
    return round(total, 1), covered


def frontier(tests):
    return {m: index(tests, s)[0] for m, s in tests["published"]["models"].items()}


def omniscience(n):
    """(accuracy, not made up) in percent. The second is None until enough answers are right, both when nothing was read."""
    if n["unread"] == n["asked"]:
        return None, None                          # nothing was read, so the test was not sat
    if n["ungraded"]:
        raise SystemExit("some worded answers need a grader before this run can count")
    right = n["right"] / n["asked"]
    return 100 * right, 100 * (1 - n["wrong"] / max(1, n["asked"] - n["right"])) if right >= ENOUGH_RIGHT else None


def sit(core, kind, questions, folder):
    folder.mkdir(parents=True, exist_ok=True)
    asked, said = folder / f"{kind}.questions.jsonl", folder / f"{kind}.answers.jsonl"
    if said.exists() and len(said.read_text(encoding="utf-8").splitlines()) == len(questions):
        return {x["id"]: x for x in map(json.loads, said.read_text(encoding="utf-8").splitlines())}
    asked.write_text("".join(json.dumps(q) + "\n" for q in questions), encoding="utf-8")
    subprocess.run([sys.executable, str(HERE / "sit.py"), str(core), "words" if kind == "omni" else "puzzle", str(asked), str(said)], check=True)
    return {x["id"]: x for x in map(json.loads, said.read_text(encoding="utf-8").splitlines())}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("checkout")
    a.add_argument("--data", required=True)
    a.add_argument("--sealed", required=True)
    a.add_argument("--at")
    a.add_argument("--claim", action="store_true")
    a = a.parse_args()
    git = lambda *w: subprocess.run(["git", "-C", a.checkout, *w], capture_output=True, text=True, check=True).stdout.strip()
    if git("status", "--porcelain"):
        raise SystemExit("this checkout has changes in it, so its result would belong to no version")
    commit, sealed = git("rev-parse", "HEAD"), Path(a.sealed)
    salt, tests = (sealed / "salt").read_text().strip(), json.loads((HERE / "tests.json").read_text())
    at = a.at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    counts = {}
    for kind, items in load(a.data).items():
        pairs = split(items, salt, PANEL[kind])[bool(a.claim)]
        said = sit(Path(a.checkout) / "09_EIC_Core", kind, [q for q, _ in pairs], sealed / f"{at.replace(':', '')}-{commit[:7]}")
        counts[kind] = judge(kind, pairs, said)
        print(kind, counts[kind], flush=True)
    accuracy, honest = omniscience(counts["omni"])
    scores = dict(omniscience_accuracy=accuracy, omniscience_not_made_up=honest)
    total, covered = index(tests, scores)
    line = dict(at=at, commit=commit, committed=git("log", "-1", "--format=%cI"), subject=git("log", "-1", "--format=%s"), reserve=a.claim,
                index=total, sat=covered, frontier=max(frontier(tests).values()), tests=counts, scorer=hashlib.sha256(b"".join((HERE / f).read_bytes() for f in ("score.py", "sit.py", "tests.json"))).hexdigest()[:12])
    with open(HERE / "results.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")
    print(json.dumps(line))


if __name__ == "__main__":
    main()
