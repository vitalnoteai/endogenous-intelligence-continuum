"""Builds the table of what a thing is a kind of, from the WordNet 3.0 dictionary.

    python tools/build_kinds.py <folder with WordNet's dict files>

For each noun and verb, two-word verbs such as "set up" included: the words above it in the dictionary, each with the share of
the word's uses in which it holds. A nurse is a professional in most uses, a file is a document in some. Counting only, no
language model. Writes eic/understanding/kinds.tsv.gz (word, n or v, then ancestor:share).
"""
from collections import Counter, defaultdict
import gzip
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
LEAST, NAMES, WIDE = .12, 3, .22   # the smallest share kept, names kept of one meaning, and how many words a kind may hold before it says nothing


def main(folder):
    folder, seen, synsets, order = Path(folder), {}, {}, defaultdict(list)
    for line in (folder / "index.sense").read_text().splitlines():
        key, offset, number, count = line.split()
        lemma, rest = key.split("%")
        if rest[0] in "12":
            order[lemma, "nv"[int(rest[0]) - 1]].append((int(number), offset, int(count)))
    for name, p in (("noun", "n"), ("verb", "v")):
        for line in (folder / f"data.{name}").read_text(encoding="latin-1").splitlines():
            if line.startswith("  "):
                continue
            f = line.split(" | ", 1)[0].split()
            n, at = int(f[3], 16), 4 + 2 * int(f[3], 16)
            links = [(f[at + 1 + 4 * i], f[at + 2 + 4 * i], f[at + 3 + 4 * i]) for i in range(int(f[at]))]
            synsets[f[0], p] = ([f[4 + 2 * i].lower() for i in range(n)], [o for k, o, q in links if k in ("@", "@i") and q == p])

    def above(offset, p):
        """The words of this meaning and of every meaning above it. The dictionary has a circle in it, so none is visited twice."""
        if (offset, p) not in seen:
            words, visited, left = set(), set(), [offset]
            while left:
                o = left.pop()
                if o not in visited:
                    visited.add(o)
                    words.update(synsets[o, p][0][:NAMES])
                    left += synsets[o, p][1]
            seen[offset, p] = words
        return seen[offset, p]
    rows = []
    for (lemma, p), senses in sorted(order.items()):
        if not re.fullmatch(r"[a-z][a-z'-]*" if p == "n" else r"[a-z][a-z'-]*(?:_[a-z]+){0,2}", lemma):
            continue
        weights = {o: (c + 1) / number for number, o, c in senses}      # a rare sense still counts a little, a later one less
        whole, share = sum(weights.values()), defaultdict(float)
        for o, w in weights.items():
            for a in above(o, p):
                share[a] += w / whole
        rows.append((lemma, p, sorted(((x, a) for a, x in share.items() if x >= LEAST and a != lemma), reverse=True)))
    held = Counter(a for *_, kept in rows for _, a in kept)
    rows = [f"{w}\t{p}\t" + " ".join(f"{a}:{x:.2f}".rstrip("0").rstrip(".") for x, a in kept if held[a] < WIDE * len(rows)) for w, p, kept in rows]
    out = ROOT / "eic/understanding/kinds.tsv.gz"
    with open(out, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as f:
        f.write(("\n".join(rows) + "\n").encode())
    print(len(rows), out.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1])
