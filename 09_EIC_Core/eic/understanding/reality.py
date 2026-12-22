"""Which sides of reality matter for this request, out of a list that never closes.

A dimension is a name with words that lie in it. How much one matters is judged from what the words of the request are
about, and from how often it has mattered to this user. Only the few that stand out get attention; the others stay
unlooked at and are named as such. Three things add a dimension: the user names one, a mechanism adds one, or EIC makes
one itself out of outcomes that none of the known ones account for.
"""
from functools import lru_cache
import json
import math

from .words import HOME, background, content, meaning, near, rarity, row, sorts

LOOK, ENOUGH, LEARN = 5, 1.4, 1.0            # most to look at, how far one must stand out, weight of past attention
ALIKE, STRANGE, CASES = 0.45, 1.0, 2         # outcomes this alike, that no dimension covers, seen this often, make a new one


@lru_cache(1)
def supplied():
    return tuple(json.loads((HOME / "dimensions.json").read_text(encoding="utf-8"))["dimensions"])


@lru_cache(256)
def _usual(words):
    """How near ordinary words are to these, so that a dimension with broad words does not win everywhere."""
    rows = [r for w in words.split() if (r := row(w))]
    if not rows:
        return None
    seen = [_top(row(w), rows) for w in background()]
    mean = sum(seen) / len(seen)
    return rows, mean, (sum((x - mean) ** 2 for x in seen) / len(seen)) ** 0.5


def _top(r, rows):
    return sum(sorted((near(r, x) for x in rows), reverse=True)[:2]) / min(2, len(rows))


def pull(words, dimension):
    """How strongly each word points to a dimension, strongest first."""
    usual, kinds, out = _usual(dimension["near"]), dimension.get("sorts", "").split(), []
    for w in dict.fromkeys(words):
        r = row(w)
        lean = max(0.0, (_top(r, usual[0]) - usual[1]) / usual[2]) if usual and r else 0.0
        kind = sum(sorts(w).get(k, 0) for k in kinds)
        out.append((rarity(w) * (lean / 2 + 2 * kind), w))
    return sorted(out, reverse=True)


class Reality:
    def __init__(self, own):
        """own: the case that keeps what was learned with this user."""
        self.own = own

    def dimensions(self):
        added = self.own.value("dimensions") or []
        return [*supplied(), *added]

    def add(self, name, near_words, by, why):
        """Add a dimension, or return the one there is under that name."""
        for d in self.dimensions():
            if d["name"].lower() == name.strip().lower():
                return d
        words = " ".join(dict.fromkeys(w for w in content(f"{name} {near_words}")))
        d = dict(name=name.strip()[:60], considers=why[:300], near=words, sorts="", raises={}, usual=0.3, by=by)
        self.own.learn("dimensions", [*(self.own.value("dimensions") or []), d], "measured", "dimensions")
        return d

    def _weight(self, d):
        """How often it mattered: the starting share, moved by what the user kept and removed."""
        yes, no = (self.own.value("attention") or {}).get(d["name"], (0, 0))
        return (6 * d["usual"] + yes) / (6 + yes + no)

    def assess(self, text, kept=(), removed=()):
        """The dimensions that matter here, with the words that point to each, and the names of the rest."""
        words, scored = content(text), []
        for d in self.dimensions():
            pulls = pull(words, d)
            strength = sum(x for x, _ in pulls[:2]) / 2 if pulls else 0.0
            scored.append(dict(name=d["name"], considers=d["considers"], strength=strength + LEARN * self._weight(d), from_words=strength,
                               words=[w for x, w in pulls[:3] if x > 0.5], by=d.get("by", "supplied"), kept=d["name"] in kept))
        scored.sort(key=lambda x: (x["kept"], x["strength"]), reverse=True)
        inside = [s for s in scored if s["kept"]]
        for s in scored:
            if not s["kept"] and s["name"] not in removed and len(inside) < max(LOOK, len(kept)) and s["from_words"] > 0.3 and s["strength"] >= ENOUGH / 2:
                inside.append(s)
        names = {s["name"] for s in inside}
        return dict(looked=inside, rest=[s["name"] for s in scored if s["name"] not in names])

    def mark(self, name, mattered):
        """The user kept or removed it, or an outcome turned on it."""
        seen = dict(self.own.value("attention") or {})
        yes, no = seen.get(name, (0, 0))
        seen[name] = [yes + bool(mattered), no + (not mattered)]
        self.own.learn("attention", seen, "measured", "attention")

    def raised(self, looked):
        """What the dimensions looked at make more likely: setting -> {value: how much}."""
        known, out = {d["name"]: d for d in self.dimensions()}, {}
        for s in looked:
            for setting, value in known[s["name"]].get("raises", {}).items():
                more = 1 - math.exp(-s["from_words"])
                out.setdefault(setting, {})[value] = max(more, out.get(setting, {}).get(value, 0))
        return out

    def discover(self, note):
        """An outcome nobody foresaw. When several alike lie outside every known dimension, they become one of their own."""
        words = content(note)
        r = meaning(words)
        if not r:
            return None
        best = max(sum(x for x, _ in pull(words, d)[:2]) / 2 for d in self.dimensions())
        notes = [*(self.own.value("unexplained") or []), dict(note=note, best=round(best, 3))]
        self.own.learn("unexplained", notes, "measured", "outcomes")
        alike = [n for n in notes if n["best"] < STRANGE and near(r, meaning(n["note"])) >= ALIKE] if best < STRANGE else []
        if len(alike) < CASES:
            return None
        count = {}
        for n in alike:
            for w in set(content(n["note"])):
                count[w] = count.get(w, 0) + rarity(w)
        chosen = sorted(count, key=count.get, reverse=True)[:6]
        d = self.add(" and ".join(chosen[:2]).capitalize(), " ".join(chosen), "EIC", f"Made by EIC from {len(alike)} outcomes that no known dimension covered")
        self.own.learn("unexplained", [n for n in notes if n not in alike], "measured", "outcomes")
        return d
