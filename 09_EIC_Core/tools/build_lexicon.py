"""Builds the word tables EIC reads requests with, from the WordNet 3.0 dictionary.

    python tools/build_lexicon.py <folder with WordNet's dict files>

This is counting and linear algebra over dictionary entries. There is no language model in it. Each word gets a row of 96
small numbers such that words explained alike in the dictionary point the same way. Needs numpy and scipy; reading does not.
Writes eic/understanding/words.tsv.gz (word, parts of speech, broad sort, how common) and words.bin.gz (the rows).
"""
from collections import Counter, defaultdict
import gzip
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import svds

ROOT = Path(__file__).resolve().parents[1]
SIZE, MOST = 96, 40000
SORTS = ("adj.all adj.pert adv.all noun.Tops noun.act noun.animal noun.artifact noun.attribute noun.body noun.cognition noun.communication "
         "noun.event noun.feeling noun.food noun.group noun.location noun.motive noun.object noun.person noun.phenomenon noun.plant noun.possession "
         "noun.process noun.quantity noun.relation noun.shape noun.state noun.substance noun.time verb.body verb.change verb.cognition "
         "verb.communication verb.competition verb.consumption verb.contact verb.creation verb.emotion verb.motion verb.perception verb.possession "
         "verb.social verb.stative verb.weather adj.ppl").split()
POS = dict(noun="n", verb="v", adj="a", adv="r")
WORD = re.compile(r"[a-z][a-z'-]+")
STOP = set("a an the of or and to in for with by that is are be as on at from it its which who whose used having one not into been was were has have "
           "this these those their his her your you he she they etc e g i usually especially something someone some any other such made being than when "
           "where can may more most very often if but also so no all each both".split())


def main(folder):
    folder = Path(folder)
    common = Counter()                                     # (offset, pos, lemma) -> how often it was seen in tagged text
    for line in (folder / "index.sense").read_text().splitlines():
        key, offset, _, count = line.split()
        lemma, rest = key.split("%")
        common[offset, {"1": "n", "2": "v", "3": "a", "4": "r", "5": "a"}[rest[0]], lemma] = int(count)
    synsets = {}
    for name, p in POS.items():
        for line in (folder / f"data.{name}").read_text(encoding="latin-1").splitlines():
            if line.startswith("  "):
                continue
            head, gloss = line.split(" | ", 1)
            f = head.split()
            n = int(f[3], 16)
            lemmas = [re.sub(r"\(.*", "", f[4 + 2 * i]).lower() for i in range(n)]
            k = int(f[4 + 2 * n])
            links = [(f[5 + 2 * n + 4 * i], f[6 + 2 * n + 4 * i], f[7 + 2 * n + 4 * i].replace("s", "a")) for i in range(k)]
            synsets[f[0], p] = (SORTS[int(f[1])], lemmas, links, gloss.split('; "')[0], gloss)
    senses = defaultdict(list)
    for (o, p), (sort, lemmas, *_ ) in synsets.items():
        for w in lemmas:
            senses[w].append((common[o, p, w], o, p, sort))
    rank = Counter({w: sum(c for c, *_ in s) for w, s in senses.items()})
    single = [w for w, _ in rank.most_common() if re.fullmatch(r"[a-z][a-z'-]*[a-z]", w) and "_" not in w and w not in STOP]
    words = single[:MOST]
    place = {w: i for i, w in enumerate(words)}
    counts = defaultdict(float)

    def tokens(text):
        out = []
        for t in WORD.findall(text.lower()):
            t = t if t in place else re.sub(r"(ies)$", "y", t) if re.sub(r"(ies)$", "y", t) in place else re.sub(r"(es|s|ed|ing)$", "", t)
            if t in place:
                out.append(t)
        return out
    for (o, p), (sort, lemmas, links, short, gloss) in synsets.items():
        own = [w for w in lemmas if w in place]
        if not own:
            continue
        near = Counter()
        for t in tokens(short):
            near[t] += 1.0
        for t in tokens(gloss):
            near[t] += 0.3
        for w in lemmas:
            for t in tokens(w.replace("_", " ")):
                near[t] += 1.5
        for kind, o2, p2 in links:
            other = synsets.get((o2, p2))
            if other and kind[0] in "@~#%=+;-\\&^*>!":
                share = {"@": 1.0, "+": 1.0, ";": 1.2, "\\": 1.0, "&": 1.0, "^": .5}.get(kind[0], .4)
                for w in other[1]:
                    for t in tokens(w.replace("_", " ")):
                        near[t] += share
                if kind[0] in "@;":
                    for t in tokens(other[3]):
                        near[t] += share * .3
        for w in own:
            weight = (1 + common[o, p, w]) / (sum(1 + c for c, *_ in senses[w]))
            for t, x in near.items():
                counts[place[w], place[t]] += weight * x
                counts[place[t], place[w]] += .5 * weight * x
    n = len(words)
    m = csr_matrix((list(counts.values()), tuple(zip(*counts))), shape=(n, n))
    row, col, total = np.asarray(m.sum(1)).ravel() + 1e-9, np.asarray(m.sum(0)).ravel() ** .75 + 1e-9, m.sum()
    m = m.tocoo()
    pmi = np.log(m.data * (np.asarray(m.sum(0)).ravel() ** .75).sum() / (row[m.row] * col[m.col]))
    m = csr_matrix((np.maximum(pmi, 0), (m.row, m.col)), shape=(n, n))
    u, s, _ = svds(m, k=SIZE, random_state=0)
    v = u * np.sqrt(s)
    v -= v.mean(0)
    v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
    v = v / np.abs(v).max(1, keepdims=True).clip(1e-9) * 127
    out = ROOT / "eic/understanding"
    with gzip.GzipFile(out / "words.bin.gz", "wb", 9, mtime=0) as f:
        f.write(v.round().astype(np.int8).tobytes())
    lines = []
    for w in words:
        by = defaultdict(float)
        for c, _, p, sort in senses[w]:
            by[p, sort] += c + .3
        whole = sum(by.values())
        best = sorted(by.items(), key=lambda x: -x[1])[:4]
        lines.append(f"{w}\t{math.log1p(rank[w]):.1f}\t" + " ".join(f"{p}:{s.split('.')[1]}:{x / whole:.2f}" for (p, s), x in best))
    with gzip.GzipFile(out / "words.tsv.gz", "wb", 9, mtime=0) as f:
        f.write(("\n".join(lines) + "\n").encode())
    print(n, "words;", *(f"{p.name} {p.stat().st_size:,}" for p in out.glob("words.*")))


if __name__ == "__main__":
    main(sys.argv[1])
