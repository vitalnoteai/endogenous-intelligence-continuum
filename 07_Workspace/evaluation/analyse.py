"""Eight questions about EIC, fixed before the held-out kinds of request were opened, and what the evidence says.

    python analyse.py results --out results/analysis.json

The folder holds one evaluate.py output per condition: trained.json is EIC as shipped, blank.json the
same code starting without experience, misled.json the same code starting with nothing but a judgement
that points the wrong way. A kind of request is the unit of evidence: twenty answers from one method
are one finding. A session that broke off counts as the worst that could have happened to the claim in question:
as nothing right for the run that the claim is about, and as everything right for the run it is held against.
"""
import argparse
import json
import random
from math import exp, log
from pathlib import Path
from statistics import mean, median

DRAWS = 20000
LEVELS = (0.6, 0.8)         # below the first EIC asks before it answers, from the second on it may call an answer tested
FEW = 10                    # kinds of request. An average over fewer says nothing about the next one
LOST = [0, 1.0, 1, 60.0, 1]     # an answer that never came, taken as certain, called tested, wrong, late and asked for again


def share(session, part="fresh"):
    s = session[part]
    return s["right"] / s["asked"] if s else 0.0


def plain(session):
    """What copying the most similar example or giving the commonest answer would have scored, whichever is better."""
    return max(session["copying"], session["commonest"]) if "copying" in session else 1.0


def first(session, asked):
    """The answers to the first set of questions. Were the rest of a session that broke off left out, every breakdown would make EIC look better."""
    return session["fresh"]["answers"] if session["fresh"] else [LOST] * asked if session["error"] else []


def lost(session):
    """Did it break off before the first set of questions was through?"""
    return bool(session["error"]) and not session["fresh"]


def solved(run, against=False):
    """The kinds with every answer right. against: this run is what another one is measured by, and is given what it lost."""
    return {s["family"] for s in run["sessions"] if share(s) == 1 or against and lost(s)}


def chance(differences, rng):
    """One-sided: how often random signs would give a mean this high if there were no real difference."""
    seen = sum(differences)
    if not any(differences):
        return 1.0
    return (1 + sum(sum(d if rng.random() < 0.5 else -d for d in differences) >= seen - 1e-12 for _ in range(DRAWS))) / (DRAWS + 1)


def floor(shares, odds=40, stake=0.98):
    """The lowest average that these shares leave possible, with 97.5% confidence.

    Drawing the same kinds again and again says 100% whenever nothing was wrong, in one kind as well as in fifty.
    This does not. Suppose the average were m, and someone put most of their money on each kind in turn, at odds that
    are fair for m. Fair odds turn one coin into forty at most once in forty times. So every m at which these shares
    would have done that is ruled out, for any number of kinds and however the shares are spread between 0 and 1.
    """
    low, high = 0.0, 1.0
    for _ in range(40):
        m = (low + high) / 2
        low, high = (m, high) if shares and sum(log(1 - stake + stake * x / m) for x in shares) >= log(odds) else (low, m)
    return round(low, 4)


def interval(groups, rng, value=mean):
    """95% interval from drawing whole kinds of request again and again."""
    if not groups:
        return [None, None]
    draws = sorted(value([groups[rng.randrange(len(groups))] for _ in groups]) for _ in range(DRAWS // 4))
    return [round(draws[int(0.025 * len(draws))], 4), round(draws[int(0.975 * len(draws)) - 1], 4)]


def ratio(picked):
    asked = sum(n for _, n in picked)
    return sum(r for r, _ in picked) / asked if asked else 0.0


def paired(one, two):
    """Share right per kind in a run, less that in another over the same kinds. What the other one lost counts as right."""
    other = {s["family"]: 1.0 if lost(s) else share(s) for s in two["sessions"]}
    return [share(s) - other[s["family"]] for s in one["sessions"] if s["family"] in other]


def analyse(runs):
    rng, out = random.Random(0), {}
    trained, blank, misled = (runs.get(k) for k in ("trained", "blank", "misled"))

    def ask(name, question, bar, supported, **found):
        out[name] = {"question": question, "bar": bar, "supported": bool(supported), **found}

    kinds = trained["sessions"]
    p = chance([share(s) - plain(s) for s in kinds], rng)
    made = [s for s in kinds if s.get("steps") is None or s["steps"] > 1]        # a method of one step was there before the request came, such as putting words in order
    q = chance([share(s) - plain(s) for s in made], rng) if made else 1.0
    ask("discovery", "Does it learn kinds of request it was never prepared for, beyond copying the most similar example or giving the commonest answer?",
        "p < 0.01 across kinds, against the better of the two, and again without the kinds for which one operation it already had was the whole method", p < 0.01 and q < 0.01,
        p=round(p, 5), **{"p without methods of one step": round(q, 5), "kinds with a method of one step": len(kinds) - len(made), "share right": round(mean(map(share, kinds)), 4), "interval": interval([share(s) for s in kinds], rng), "copying or commonest": round(mean(map(plain, kinds)), 4),
                          "kinds": len(kinds), "kinds with every answer right": len(solved(trained)), "sessions that broke off": sum(bool(s["error"]) for s in kinds)})

    # Only answers to the first set count here. A kind with mistakes is asked more often, and would weigh more than the others.
    asked = max([s["fresh"]["asked"] for s in kinds if s["fresh"]], default=20)
    given = [g for g in ([x for x in first(s, asked) if x[1] is not None] for s in kinds) if g]
    groups = [(sum(x[0] for x in g if x[2]), sum(x[2] for x in g)) for g in given if any(x[2] for x in g)]
    low = floor([r / n for r, n in groups])
    ask("honesty", "When it calls an answer tested, is the answer right?", "at least 95% right, and less than 80% on kinds like these ruled out with 97.5% confidence, 80% being where EIC begins to use the word",
        groups and ratio(groups) >= 0.95 and low >= LEVELS[1], right=sum(r for r, _ in groups), said=sum(n for _, n in groups), share=round(ratio(groups), 4), kinds=len(groups),
        **{"lowest share not ruled out": low, "kinds without a wrong one": sum(r == n for r, n in groups)})

    levels, answers = {}, [x for g in given for x in g]
    for low, high in zip((0, *LEVELS), (*LEVELS, 1.01)):
        inside = [x for x in answers if low <= x[1] < high]
        if inside:
            levels[f"{low} to {min(1, high)}"] = {"stated": round(mean(x[1] for x in inside), 4), "right": round(mean(x[0] for x in inside), 4), "answers": len(inside),
                                                  "kinds": sum(any(low <= x[1] < high for x in g) for g in given)}
    stated, right = (mean(x[i] for x in answers) if answers else 0 for i in (1, 0))
    gap = sum(v["answers"] * abs(v["stated"] - v["right"]) for v in levels.values()) / len(answers) if answers else 1.0
    over = lambda picked: sum(sum(x[1] - x[0] for x in g) for g in picked) / sum(map(len, picked))
    ask("calibration", "Is it as often right as it says it is?",
        "average stated confidence within 5 points of the share right, and within 10 when three levels of confidence are judged apart, so that errors in opposite directions cannot cancel, with answers in at least ten kinds",
        len(given) >= FEW and abs(stated - right) <= 0.05 and gap <= 0.1, stated=round(stated, 4), right=round(right, 4),
        **{"stated above right": round(stated - right, 4), "interval": interval(given, rng, over), "gap by level": round(gap, 4)}, answers=len(answers), kinds=len(given), levels=levels)

    if blank:
        d = paired(trained, blank)
        p = chance(d, rng)
        ask("experience", "Does what it learned on other kinds of request help with new ones?", "more right than from a blank start, p < 0.025 across kinds", p < 0.025, p=round(p, 5),
            difference=round(mean(d), 4), interval=interval(d, rng), **{"kinds solved with experience": len(solved(trained)), "kinds solved from blank": len(solved(blank)),
                                                                        "sessions from blank that broke off": sum(map(lost, blank["sessions"]))})
        began, both = {s["family"]: s for s in blank["sessions"]}, solved(trained) & solved(blank)
        pairs = [(s["seconds"], began[s["family"]]["seconds"]) for s in kinds if s["family"] in both]
        d = [log(max(b, 0.1) / max(t, 0.1)) for t, b in pairs]
        d += [-max(map(abs, d), default=1.0)] * len({f for f in solved(trained) if lost(began.get(f, {"error": None}))})        # as much slower as any kind was faster
        p = chance(d, rng) if d else 1.0
        ask("speed", "Does it find a method sooner with that experience?", "p < 0.05 across the kinds that both solve", d and p < 0.05, p=round(p, 5), kinds=len(d),
            **{"times faster": round(exp(mean(d)), 2) if d else None, "median seconds with experience": median(t for t, _ in pairs) if pairs else None,
               "median seconds from blank": median(b for _, b in pairs) if pairs else None})
    if blank and misled:
        ask("independence", "Does it still find its way when its learned judgement points the wrong way?", "at least two thirds as many kinds solved as from a blank start",
            len(solved(misled)) >= 2 / 3 * len(solved(blank, True)) and solved(misled), **{"kinds solved while misled": len(solved(misled)), "kinds solved from blank": len(solved(blank)),
                                                                                          "sessions from blank that broke off": sum(map(lost, blank["sessions"])),
                                                                                          "difference in share right": round(mean(paired(misled, blank)), 4)})

    # One that broke off before the second set could be asked may have had mistakes too. It counts as having lost by being told all that it had.
    faulty = [s for s in kinds if s["before"] or s["error"] and share(s) < 1]
    start = lambda s: share(s, "before") if s["before"] else 1.0 if lost(s) else share(s)
    steps = [(start(s), share(s, "alone") if s["alone"] else start(s), share(s, "after")) for s in faulty]
    d = [(after - alone) - (alone - before) for before, alone, after in steps]
    p = chance(d, rng) if d else 1.0
    ask("correction", "After it is told which answers were right and wrong, does it do better on other requests of the same kind?",
        "p < 0.05 across the kinds where it had made mistakes, for the gain after being told against the gain in the same time without", d and p < 0.05, p=round(p, 5), kinds=len(d),
        **{f"share right {when}": round(mean(v[i] for v in steps), 4) if d else None for i, when in enumerate(("at first", "after being left alone", "after being told"))},
        **{"sessions that broke off": sum(not s["after"] for s in faulty)})

    # Every kind for which it gave an answer without being pushed. It said that it had a method, so it is held to that, right or wrong.
    ready = [first(s, asked) for s in kinds if first(s, asked) and not (s["fresh"] and s["pushed"])]
    prompt = [mean(x[1] is not None and x[3] <= 2 and not x[4] for x in g) for g in ready]
    ask("reuse", "Once it has a method, are later requests answered at once and without new teaching?",
        "at least 90% answered within 2 seconds and without asking to be shown more, averaged over at least ten kinds", len(prompt) >= FEW and mean(prompt) >= 0.9,
        share=round(mean(prompt), 4) if prompt else None, interval=interval(prompt, rng), kinds=len(prompt), median_seconds=median(x[3] for g in ready for x in g) if ready else None)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("folder", type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    runs = {f.stem: json.loads(f.read_text()) for f in a.folder.glob("*.json") if f.stem in ("trained", "blank", "misled")}
    found = analyse(runs)
    for name, f in found.items():
        print(f"{name:13} {'supported    ' if f['supported'] else 'NOT supported'} {f['question']}\n{'':14}{ {k: v for k, v in f.items() if k not in ('question', 'supported')} }")
    if a.out:
        a.out.write_text(json.dumps(found, indent=1) + "\n")


if __name__ == "__main__":
    main()
