"""The examiner's side of the learning trial: rows of requests in which the same kinds of case come back, mixed by chance.

    python streams.py can_it_show --cases ddx.parquet                                           how fast a plain memory of told cases rises
    python streams.py diagnoses --cases ddx.parquet --kinds 12 --each 4 --seed 101 --out told.jsonl     made-up patients, one of 49 diagnoses
    python streams.py hard --kinds gcd,leg_counting --each 12 --seed 101 --out hard.jsonl          hard puzzles, made fresh

What comes out is asked with `evaluation/ordinary.py ask --in ...`, once with --tell and once without, and read with `learnt`.
Keys go into the file and are never printed.

The patients come from StreamBench (https://huggingface.co/datasets/appier-ai-research/StreamBench, revision a387d5d, configuration ddxplus, split test: 1,764 cases).
The puzzles come from the package reasoning-gym 0.1.25, at the hard settings printed in its paper (arXiv 2505.24760), kept in hard_settings.json. They are scored
by the package's own scorer, for which `evaluation/ordinary.py` has to know the settings of a puzzle. unfinished/learning_step.patch adds that line.

`can_it_show` and `diagnoses` need pyarrow, `hard` needs reasoning-gym.
"""
import argparse
import contextlib
import io
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]
LAST = "\n\nEnd with a line that holds only the final answer, like this: Answer: …"
LETTERS, ANSWER = 3000, 300             # longer problems and longer answers are passed over
SEEN = {"Acute pulmonary edema", "Anaphylaxis", "Bronchiectasis", "Chagas", "Croup", "Panic attack"}         # EIC met these six in a pilot, so no trial may use them


def patients(path):
    import pyarrow.parquet as pq
    by = {}
    for i, r in enumerate(pq.read_table(path).to_pylist()):
        said = re.sub(r"^\s*patient profile:\s*", "", r["PATIENT_PROFILE"]).strip().strip('"').strip()
        by.setdefault(r["PATHOLOGY"], []).append((i, said))
    return by


def can_it_show(args):
    """Nothing is asked. The nearest earlier case, found by EIC's own measure of likeness, is taken for the answer: what a system could reach that only keeps its cases and uses them."""
    sys.path.insert(0, str(WORKSPACE))
    from bridge.eic.experience import Experience, words
    by = patients(args.cases)
    for kinds, each in ((6, 4), (8, 8), (12, 6), (12, 8)):
        met = {}
        for seed in range(20):
            dice = random.Random(f"design{seed}")
            order = [(d, said) for d in dice.sample(sorted(by), kinds) for _, said in dice.sample(by[d], each)]
            dice.shuffle(order)
            seen, times = [], Counter()
            for d, said in order:
                times[d] += 1
                near = Experience.near(said, seen, lambda e: words(e[0]), 0.0)[:1] if seen else []
                met.setdefault(times[d], []).append(bool(near) and near[0][1][1] == d)
                seen.append((said, d))
        print(f"{kinds} diagnoses, {each} cases each. Right by how often the diagnosis had come:", ", ".join(f"{n}: {100 * sum(v) / len(v):.0f}%" for n, v in sorted(met.items())))


def diagnoses(args):
    by = patients(args.cases)
    names = sorted(by)
    used = SEEN | {json.loads(l)["set"] for f in args.without for l in open(f)}
    dice = random.Random(f"stream{args.seed}")
    cases = [(n, i, said) for n in dice.sample([n for n in names if n not in used], int(args.kinds)) for i, said in dice.sample(by[n], args.each)]
    dice.shuffle(cases)
    with open(args.out, "w") as f:
        for at, (name, i, said) in enumerate(cases):
            ask = f"This is what a patient tells you:\n{said}\n\nWhich one of these diagnoses fits best? {'; '.join(names)}.{LAST}"
            f.write(json.dumps({"id": f"ddx-{args.seed}-{at}", "set": name, "question": ask, "key": [name], "how": "text", "truth": name, "row": i}, ensure_ascii=False) + "\n")
    print(f"{len(cases)} cases, {args.kinds} of {len(names)} diagnoses, {len(used)} left out")


def hard(args):
    with contextlib.redirect_stdout(io.StringIO()):
        from reasoning_gym.factory import DATASETS
    settings, rows = json.loads((HERE / "hard_settings.json").read_text()), []
    for kind in args.kinds.split(","):
        made, conf = DATASETS[kind][:2]
        known, size, mine = {k: v for k, v in settings[kind].items() if k in conf.__dataclass_fields__}, args.each * 6, []
        with contextlib.redirect_stdout(io.StringIO()):
            data = made(conf(seed=args.seed, size=size, **known))
            for at in range(size):
                e = data[at]
                if len(e["question"]) <= LETTERS and len(str(e["answer"])) <= ANSWER and len(mine) < args.each:
                    mine.append({"set": kind, "question": e["question"] + LAST, "key": {"kind": kind, "seed": args.seed, "size": size, "at": at, "settings": known}, "how": "puzzle", "truth": str(e["answer"])})
        rows += mine
    random.Random(f"hard{args.seed}").shuffle(rows)
    with open(args.out, "w") as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({"id": f"hard-{args.seed}-{i}", **r}, ensure_ascii=False) + "\n")
    print(f"{len(rows)} problems of {len(args.kinds.split(','))} kinds")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=("can_it_show", "diagnoses", "hard"))
    p.add_argument("--cases", help="the patients of StreamBench, a .parquet file")
    p.add_argument("--kinds", help="how many diagnoses, or the names of the puzzles with commas between them")
    p.add_argument("--each", type=int, default=4)
    p.add_argument("--seed", type=int, default=101)
    p.add_argument("--without", nargs="*", default=[], help="earlier streams whose diagnoses are left out as well")
    p.add_argument("--out")
    args = p.parse_args()
    {"can_it_show": can_it_show, "diagnoses": diagnoses, "hard": hard}[args.do](args)
