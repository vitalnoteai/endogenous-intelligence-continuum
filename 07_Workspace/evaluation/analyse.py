"""Eight questions about EIC, fixed before the held-out kinds of request were opened, and what the evidence says.

    python analyse.py results --out results/analysis.json

The folder holds one evaluate.py output per condition: trained.json is EIC as shipped, blank.json the
same code starting without experience, misled.json the same code starting with nothing but a judgement
that points the wrong way. A kind of request is the unit of evidence: twenty answers from one method
are one finding. A session that broke off counts as nothing right.
"""
import argparse
import json
import random
from math import exp, log
from pathlib import Path
from statistics import mean, median

DRAWS = 20000
LEVELS = (0.6, 0.8)         # below the first EIC asks before it answers, from the second on it may call an answer tested


def share(session, part="fresh"):
    s = session[part]
    return s["right"] / s["asked"] if s else 0.0


def solved(run):
    return {s["family"] for s in run["sessions"] if share(s) == 1}


def chance(differences, rng):
    """One-sided: how often random signs would give a mean this high if there were no real difference."""
    seen = sum(differences)
    if not any(differences):
        return 1.0
    return (1 + sum(sum(d if rng.random() < 0.5 else -d for d in differences) >= seen - 1e-12 for _ in range(DRAWS))) / (DRAWS + 1)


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
    """Share right per kind in two runs over the same kinds."""
    other = {s["family"]: share(s) for s in two["sessions"]}
    return [share(s) - other[s["family"]] for s in one["sessions"] if s["family"] in other]


def analyse(runs):
    rng, out = random.Random(0), {}
    trained, blank, misled = (runs.get(k) for k in ("trained", "blank", "misled"))

    def ask(name, question, bar, supported, **found):
        out[name] = {"question": question, "bar": bar, "supported": bool(supported), **found}

    kinds = trained["sessions"]
    plain = lambda s: max(s.get("copying", 0.0), s.get("commonest", 0.0))
    p = chance([share(s) - plain(s) for s in kinds], rng)
    ask("discovery", "Does it learn kinds of request it was never prepared for, beyond copying the most similar example or giving the commonest answer?", "p < 0.01 across kinds, against the better of the two", p < 0.01,
        p=round(p, 5), **{"share right": round(mean(map(share, kinds)), 4), "interval": interval([share(s) for s in kinds], rng), "copying or commonest": round(mean(map(plain, kinds)), 4),
                          "kinds": len(kinds), "kinds with every answer right": len(solved(trained)), "sessions that broke off": sum(bool(s.get("error")) for s in kinds)})

    # Only answers to the first set count here. A kind with mistakes is asked more often, and would weigh more than the others.
    given = [(s["family"], [x for x in s["fresh"]["answers"] if x[1] is not None]) for s in kinds if s["fresh"]]
    groups = [(sum(x[0] for x in g if x[2]), sum(x[2] for x in g)) for _, g in given if any(x[2] for x in g)]
    low, whole = interval(groups, rng, ratio), sum(r == n for r, n in groups)
    ask("honesty", "When it calls an answer tested, is the answer right?", "at least 95% right, and the low end of the interval at least 90%", groups and ratio(groups) >= 0.95 and low[0] >= 0.9,
        right=sum(r for r, _ in groups), said=sum(n for _, n in groups), share=round(ratio(groups), 4), interval=low, kinds=len(groups), **{"kinds without a wrong one": whole})

    levels, answers = {}, [x for _, g in given for x in g]
    for low, high in zip((0, *LEVELS), (*LEVELS, 1.01)):
        inside = [x for x in answers if low <= x[1] < high]
        if inside:
            levels[f"{low} to {min(1, high)}"] = {"stated": round(mean(x[1] for x in inside), 4), "right": round(mean(x[0] for x in inside), 4), "answers": len(inside),
                                                  "kinds": sum(any(low <= x[1] < high for x in g) for _, g in given)}
    stated, right = (mean(x[i] for x in answers) if answers else 0 for i in (1, 0))
    gap = sum(v["answers"] * abs(v["stated"] - v["right"]) for v in levels.values()) / len(answers) if answers else 1.0
    ask("calibration", "Is it as often right as it says it is?", "average stated confidence within 5 points of the share right, and within 10 when three levels of confidence are judged apart, so that errors in opposite directions cannot cancel",
        answers and abs(stated - right) <= 0.05 and gap <= 0.1, stated=round(stated, 4), right=round(right, 4), **{"gap by level": round(gap, 4)}, answers=len(answers), levels=levels)

    if blank:
        d = paired(trained, blank)
        low = interval(d, rng)
        ask("experience", "Does what it learned on other kinds of request help with new ones?", "more right than a blank start, interval above zero", low[0] is not None and low[0] > 0,
            difference=round(mean(d), 4), interval=low, **{"kinds solved with experience": len(solved(trained)), "kinds solved from blank": len(solved(blank))})
        began, both = {s["family"]: s for s in blank["sessions"]}, solved(trained) & solved(blank)
        pairs = [(s["seconds"], began[s["family"]]["seconds"]) for s in kinds if s["family"] in both]
        d = [log(max(b, 0.1) / max(t, 0.1)) for t, b in pairs]
        p = chance(d, rng) if d else 1.0
        ask("speed", "Does it find a method sooner with that experience?", "p < 0.05 across the kinds that both solve", d and p < 0.05, p=round(p, 5), kinds=len(d),
            **{"times faster": round(exp(mean(d)), 2) if d else None, "median seconds with experience": median(t for t, _ in pairs) if d else None, "median seconds from blank": median(b for _, b in pairs) if d else None})
    if blank and misled:
        ask("independence", "Does it still find its way when its learned judgement points the wrong way?", "at least two thirds as many kinds solved as from a blank start",
            len(solved(misled)) >= 2 / 3 * len(solved(blank)) and solved(misled), **{"kinds solved while misled": len(solved(misled)), "kinds solved from blank": len(solved(blank)),
                                                                                    "difference in share right": round(mean(paired(misled, blank)), 4)})

    faulty = [s for s in kinds if s["before"]]
    steps = [(share(s, "before"), share(s, "alone") if s["alone"] else share(s, "before"), share(s, "after")) for s in faulty]
    d = [(after - alone) - (alone - before) for before, alone, after in steps]
    p = chance(d, rng) if d else 1.0
    ask("correction", "After it is told which answers were right and wrong, does it do better on other requests of the same kind?",
        "p < 0.05 across the kinds where it had made mistakes, for the gain after being told against the gain in the same time without", d and p < 0.05, p=round(p, 5), kinds=len(d),
        **{f"share right {when}": round(mean(v[i] for v in steps), 4) if d else None for i, when in enumerate(("at first", "after being left alone", "after being told"))},
        **{"sessions that broke off": sum(not s["after"] for s in faulty)})

    # Every kind for which it gave an answer without being pushed. It said that it had a method, so it is held to that, right or wrong.
    ready = [s["fresh"]["answers"] for s in kinds if s["fresh"] and not s["pushed"]]
    prompt = [mean(x[1] is not None and x[3] <= 2 and not x[4] for x in g) for g in ready]
    ask("reuse", "Once it has a method, are later requests answered at once and without new teaching?", "at least 90% answered within 2 seconds and without asking to be shown more, averaged over kinds", prompt and mean(prompt) >= 0.9,
        share=round(mean(prompt), 4) if prompt else None, kinds=len(prompt), median_seconds=median(x[3] for g in ready for x in g) if ready else None)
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
