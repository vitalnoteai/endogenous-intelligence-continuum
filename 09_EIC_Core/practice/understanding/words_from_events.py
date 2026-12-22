"""Does the language learner work, and how much language does it need? With made-up languages, so no language model is involved.

    python practice/understanding/words_from_events.py carry     whether word meanings carry over to systems never seen
    python practice/understanding/words_from_events.py amount    how many lessons a vocabulary needs
    python practice/understanding/words_from_events.py amount 3000 60000 0.8    one size, with a fifth of the utterances about something else

Every word is random letters and which word goes with what is drawn by lot, so nothing about English or any earlier
knowledge can help. The systems are drawn at random as well. The languages are simple: real ones are harder.
"""
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from eic.foundation.systems import load  # noqa: E402
from eic.understanding.language import Event, Lexicon, disconnected, observed  # noqa: E402


def word(rng, used):
    while True:
        w = "".join(rng.choice("bdfgklmnprstvz") + rng.choice("aeiou") for _ in range(rng.randint(2, 3)))
        if w not in used:
            used.add(w)
            return w


def world(rng, n):
    """A random system: records that are amounts or yes and no, and moves that change some and wait for others."""
    amounts, flags = [f"a{i}" for i in range(3)], [f"f{i}" for i in range(3)]
    moves = []
    for i in range(7):
        sets, needs = {}, []
        for a in rng.sample(amounts, rng.choice((0, 1, 1))):
            sets[f"{a}[p]"] = rng.choice((f"{a}[p] - 1", f"{a}[p] + 1"))
        for f in rng.sample(flags, rng.choice((0, 1)) if sets else 1):
            sets[f"{f}[p]"] = rng.choice(("True", "False"))
        for f in rng.sample(flags, rng.choice((0, 0, 1))):
            needs.append(rng.choice((f"{f}[p]", f"not {f}[p]")))
        moves.append(dict(name=f"m{i}", params=dict(p="x"), by=["p"], needs=needs, sets=sets))
    stores = [dict(name=a, index=["x"], value="0..3", start=1, held=0) for a in amounts] + [dict(name=f, index=["x"], value="bool", held=0) for f in flags]
    return load(dict(name=f"w{n}", kinds=dict(x=1), stores=stores, moves=moves, limits=[], purposes=[]))


def events(rng, n, wrong):
    """The events of one system. wrong: relations are swapped by lot in each system, so that they say nothing across systems."""
    s = world(rng, n)
    out = {}
    for m in s.moves:
        e = observed(s, m.name)
        out.setdefault(frozenset(c for c in e.concepts if c[0] != "name"), e)
    out = list(out.values())                                   # two that cannot be told apart are one
    if wrong:
        seen = sorted({c for e in out for c in e.concepts if c[0] == "relation"})
        to = dict(zip(seen, rng.sample(RELATIONS, len(seen))))
        out = [Event(e.id, frozenset(to.get(c, c) for c in e.concepts)) for e in out]
    return out


def talk(rng, event, about, speech, names, used):
    """An utterance about an event: most of what is there is mentioned, some is not, among words that mean nothing here."""
    said = [rng.choice(speech["of"][c]) for c in about[event.id] if rng.random() < .7]
    said += [names.setdefault(event.id, word(rng, used))] * (rng.random() < .5)
    said += rng.choices(speech["plain"], k=rng.randint(2, 4))
    rng.shuffle(said)
    return " ".join(said)


GROUPS = {r: g for g in (("BCSOR:015", "BCSOR:016", "BCSOR:023"), ("BCSOR:017",), ("BCSOR:105", "BCSOR:044"), ("BCSOR:111",), ("BCSOR:126", "BCSOR:021"),
                         ("-BCSOR:126", "-BCSOR:021"), ("BCSOR:041", "BCSOR:018", "-BCSOR:115")) for r in g}
RELATIONS = [("relation", r) for r in GROUPS]


def carry(seed, lessons, way):
    """Right answers on systems never seen, among all the events of each. way: relations, swapped, or names."""
    rng, used = random.Random(seed), set()
    speech = dict(of={g[0]: [word(rng, used), word(rng, used)] for g in set(GROUPS.values())}, plain=[word(rng, used) for _ in range(12)])
    lexicon, names, about = Lexicon(), {}, {}              # about: what the speakers mean. The learner is never given it

    def meet(n):
        state = rng.getstate()
        real = events(rng, n, False)
        for e in real:
            about[e.id] = sorted({GROUPS[c[1]][0] for c in e.concepts if c[0] == "relation"})
        if way == "swapped":
            rng.setstate(state)
            return events(rng, n, True)
        return [Event(e.id, frozenset(c for c in e.concepts if c[0] == "name")) for e in real] if way == "names" else real
    met = [e for e in (meet(n) for n in range(40)) if len(e) > 2]
    for _ in range(lessons):
        here = rng.choice(met)
        i = rng.randrange(len(here))
        lexicon.learn(talk(rng, here[i], about, speech, names, used), here, i)
    right = chance = asked = 0
    with disconnected():
        for n in range(100, 160):
            here = meet(n)
            if len(here) < 3:
                continue
            for i, e in enumerate(here):
                p = lexicon.predict(talk(rng, e, about, speech, names, used), here)
                right, chance, asked = right + (p.index(max(p)) == i), chance + 1 / len(here), asked + 1
    return right / asked, chance / asked, lexicon


def ceiling(seed):
    """The same test for a listener who knows the language already: what is left unsaid cannot be understood by anyone."""
    rng, right, asked = random.Random(seed), 0, 0
    for n in range(100, 160):
        here = [{GROUPS[c[1]][0] for c in e.concepts if c[0] == "relation"} for e in events(rng, n, False)]
        for i, there in enumerate(here if len(here) > 2 else ()):
            said = {g for g in there if rng.random() < .7}
            logs = [.7 ** len(said) * .3 ** len(x - said) if said <= x else 0 for x in here]
            best = max(logs)
            right, asked = right + (logs[i] == best) / logs.count(best), asked + 1
    return right / asked


def amount(seed, vocabulary, lessons, there=4, among=8, truthful=1.0):
    """The share of right answers and of words held, for a vocabulary used as unevenly as real ones are."""
    rng, used = random.Random(seed), set()
    says = [word(rng, used) for _ in range(vocabulary)]
    plain = [word(rng, used) for _ in range(60)]
    weight = [1 / (i + 3) for i in range(vocabulary)]
    lexicon, right, last = Lexicon(), 0, 1500

    def draw():
        return Event("", frozenset(("class", c) for c in rng.choices(range(vocabulary), weight, k=there)))
    for n in range(lessons + last):
        here = [draw() for _ in range(among)]
        e = here[0] if rng.random() < truthful else draw()
        text = " ".join([says[c] for _, c in e.concepts if rng.random() < .7] + rng.choices(plain, k=5))
        if n < lessons:
            lexicon.learn(text, here, 0)
        else:
            p = lexicon.predict(text, here)
            right += p.index(max(p)) == 0
    good = sum(1 for c, w in enumerate(says) if (m := lexicon.means(w, 1)) and m[0][0] == ("class", c))
    false = sum(lexicon.words[w].state == "held" for w in plain)
    return dict(vocabulary=vocabulary, lessons=lessons, right=round(right / last, 3), words_right=round(good / vocabulary, 3), empty_words_held=false)


if __name__ == "__main__":
    if sys.argv[1] == "carry":
        print(json.dumps(dict(way="a listener who knows the language", mean=round(sum(ceiling(s) for s in range(5)) / 5, 3))))
        for lessons in (0, 100, 400, 1600):
            for way in ("relations", "swapped", "names"):
                got = [carry(seed, lessons, way) for seed in range(5)]
                print(json.dumps(dict(lessons=lessons, way=way, right=[round(g[0], 2) for g in got], mean=round(sum(g[0] for g in got) / 5, 3),
                                      chance=round(sum(g[1] for g in got) / 5, 3))), flush=True)
    else:
        for v, n in ((200, 1000), (200, 4000), (1000, 5000), (1000, 20000), (1000, 60000)) if len(sys.argv) < 3 else [tuple(map(int, sys.argv[2:4]))]:
            print(json.dumps(amount(1, v, n, truthful=float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)), flush=True)
