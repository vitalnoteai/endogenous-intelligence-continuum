"""Builds the table of what tends to go with what in people's lives, from ATOMIC 2020.

    python tools/build_consequences.py <folder with train.tsv, dev.tsv and test.tsv>

ATOMIC 2020 (Hwang and others, 2021, CC BY 4.0) holds 1.3 million short statements written by people: what somebody does or
a thing is, and what they want, need, feel, use it for, or what follows and gets in the way. From these each word gets two
rows of numbers: one for the word as the situation, one for the word as what comes of it. A word whose first row points the
same way as the second row of "hurt" is one that people connect with getting hurt. Counting and linear algebra only, no
language model, and the models published with the dataset are not used. Needs numpy and scipy; reading does not.
Writes eic/understanding/follows.tsv.gz (words) and follows.bin.gz (rows).
"""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from pathlib import Path
import re
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import svds

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eic.understanding.words import SMALL, base  # noqa: E402

SIZE, SEEN = 96, (2, 3)           # numbers in a row, and how often a word has to be seen as situation and as consequence
SKIP = SMALL | set("personx persony personz none x y z person get go make have".split())


@lru_cache(None)
def tokens(text):
    return tuple(sorted({b for w in re.findall(r"[a-z][a-z'-]+", text.lower()) if w not in SKIP and (b := base(w)) and b not in SKIP}))


def main(folder):
    said = defaultdict(set)
    for name in ("train", "dev", "test"):
        for line in (Path(folder) / f"{name}.tsv").read_text(encoding="utf-8").splitlines():
            head, how, tail = (line.split("\t") + ["", ""])[:3]
            if how != "isFilledBy" and tail.strip() not in ("", "none"):
                said[head].add((how, tail))
    count, first, second = Counter(), Counter(), Counter()
    for head, tails in said.items():
        a = tokens(head)
        for _, tail in tails:
            b = tokens(tail)
            for x in a:
                for y in b:
                    count[x, y] += 1 / len(a) / len(b) ** .5
    for (x, y), n in count.items():
        first[x] += n
        second[y] += n
    heads, tails = [[w for w, n in sorted(c.items(), key=lambda t: (-t[1], t[0])) if n >= least] for c, least in ((first, SEEN[0]), (second, SEEN[1]))]
    at, to = {w: i for i, w in enumerate(heads)}, {w: i for i, w in enumerate(tails)}
    rows, cols, n = map(np.array, zip(*((at[x], to[y], n) for (x, y), n in sorted(count.items()) if x in at and y in to)))
    whole, usual = np.bincount(rows, n, len(heads)), np.bincount(cols, n, len(tails)) ** .75
    more = np.maximum(0, np.log(n / (whole[rows] * (usual / usual.sum())[cols]))) * n / (n + 1)       # how much more often than by chance
    u, s, v = svds(csr_matrix((more, (rows, cols)), (len(heads), len(tails))), SIZE, v0=np.ones(min(len(heads), len(tails))))
    out = np.vstack([u * s ** .5, v.T * s ** .5])
    out = np.round(out / np.maximum(1e-9, np.abs(out).max(1, keepdims=True)) * 127).astype(np.int8)
    text = "\n".join([f"{w}\ts\t{min(9.9, np.log1p(first[w])):.1f}" for w in heads] + [f"{w}\tf\t{min(9.9, np.log1p(second[w])):.1f}" for w in tails]) + "\n"
    for name, body in (("follows.tsv.gz", text.encode()), ("follows.bin.gz", out.tobytes())):
        with open(ROOT / "eic/understanding" / name, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as f:
            f.write(body)
    print(len(said), "situations,", sum(map(len, said.values())), "statements,", len(heads), "words as situation,", len(tails), "as consequence")


if __name__ == "__main__":
    main(sys.argv[1])
