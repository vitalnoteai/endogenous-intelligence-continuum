"""What a word is about, from a dictionary: its part of speech, its broad sort, how common it is, and which words mean
something near. The tables come from WordNet 3.0 (see tools/build_lexicon.py). No language model is involved.
"""
from functools import lru_cache
import gzip
from operator import mul
from pathlib import Path
import re

HOME, SIZE = Path(__file__).parent, 96
TOKEN = re.compile(r"[a-zà-ÿ][a-zà-ÿ'’-]*|\d[\d,.]*\d|\d", re.I)
SMALL = set("""a an the of or and to in for with by that is are be as on at from it its which who not into was were has have had been being this these
those their his her your you he she they etc i me my mine we our ours us them him so if but no nor do does did can could should would will may might must shall what
how why when where than then there here just am too also very both each any all some such only up down out off over again yes please about because since while
until before after between through without within whether even ever never still yet however within more most much many less few own same other another i'm i've
don't can't won't isn't it's let's keep""".split())
PLAIN = set("find way use make help get let give want need thing one two three new good tell put go come take know think work works working".split())
ENDINGS = ((r"ies$", "y"), (r"s$", ""), (r"es$", ""), (r"(.)\1(ing|ed|er|est)$", r"\1"), (r"(ing|ed)$", ""), (r"(ing|ed)$", "e"), (r"(er|est|ly)$", ""),
           (r"(er|est)$", "e"), (r"(ier|iest)$", "y"))
FORMS = dict(children="child", people="person", men="man", women="woman", mice="mouse", feet="foot", teeth="tooth", went="go", gone="go", wrote="write",
             written="write", built="build", made="make", broke="break", broken="break", fell="fall", kept="keep", left="leave", lost="lose", meant="mean",
             ran="run", said="say", sent="send", spent="spend", stolen="steal", taught="teach", told="tell", took="take", thought="think", bought="buy")


@lru_cache(1)
def _tables():
    rows = gzip.open(HOME / "words.tsv.gz", "rt", encoding="utf-8").read().splitlines()
    place, seen, kinds = {}, [], []
    for i, row in enumerate(rows):
        word, often, parts = row.split("\t")
        place[word] = i
        seen.append(float(often))
        kinds.append(tuple((p, s, float(x)) for p, s, x in (t.split(":") for t in parts.split())))
    return place, seen, kinds, memoryview(gzip.open(HOME / "words.bin.gz").read()).cast("b")


def base(word):
    """The dictionary form, or None for a word the dictionary does not have."""
    place, w = _tables()[0], word.lower().replace("’", "'").removesuffix("'s").strip("'-")
    if w in FORMS:
        return FORMS[w]
    if w in place:
        return w
    return next((c for a, b in ENDINGS if (c := re.sub(a, b, w)) != w and c in place), None)


def common(word):
    """0 for a word never seen in the tagged texts, about 9 for the most common ones."""
    place, seen, *_ = _tables()
    return seen[place[word]] if word in place else 0.0


def sorts(word, part=None):
    """Broad sort -> share of use, such as {"person": 0.9}. `part` keeps one part of speech: n, v, a or r."""
    place, _, kinds, _ = _tables()
    out = {}
    for p, s, x in kinds[place[word]] if word in place else ():
        if part in (None, p):
            out[s] = out.get(s, 0) + x
    return out


def share(word, part):
    return sum(sorts(word, part).values())


@lru_cache(20000)
def row(word):
    place, _, _, rows = _tables()
    if word not in place:
        return None
    r = rows[place[word] * SIZE:(place[word] + 1) * SIZE].tolist()
    length = sum(map(mul, r, r)) ** 0.5 or 1.0
    return [x / length for x in r]


def near(a, b):
    """How alike two rows are: 1 for the same direction, about 0 for unrelated."""
    return sum(map(mul, a, b)) if a and b else 0.0


def content(text):
    """The dictionary forms of the words that carry meaning, in order."""
    out = []
    for t in TOKEN.findall(text):
        w = t.lower().replace("’", "'")
        if w in SMALL or w[0].isdigit():
            continue
        b = base(w)
        if b and b not in SMALL and b not in PLAIN:
            out.append(b)
    return out


def rarity(word):
    return 1 / (1 + common(word) / 4)


def meaning(text):
    """One row for a whole text, in which rare words weigh more."""
    total = [0.0] * SIZE
    for w in content(text) if isinstance(text, str) else text:
        r, x = row(w), rarity(w)
        if r:
            total = [a + x * b for a, b in zip(total, r)]
    length = sum(map(mul, total, total)) ** 0.5
    return [x / length for x in total] if length else None


def background():
    """Ordinary words to compare a likeness with."""
    place = _tables()[0]
    return list(place)[100:12100:40]
