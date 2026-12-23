"""Seven questions about EIC, fixed before the held-out kinds of request were opened, and what the evidence says.

    python analyse.py results --out results/analysis.json

The folder holds one evaluate.py output per condition: trained.json is EIC as shipped, blank.json the
same code starting without experience, misled.json the same code with its learned judgement turned
against it. A kind of request is the unit of evidence: twenty answers from one method are one finding.
"""
import argparse
import json
import random
from pathlib import Path
from statistics import mean, median

DRAWS = 20000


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


def interval(groups, rng, value=lambda picked: mean(picked)):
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
    gains = [share(s) - s.get("copying", 0.0) for s in kinds]
    p = chance(gains, rng)
    ask("discovery", "Does it learn kinds of request it was never prepared for, beyond copying the most similar example?", "p < 0.01 across kinds", p < 0.01, p=round(p, 5),
        **{"share right": round(mean(map(share, kinds)), 4), "interval": interval([share(s) for s in kinds], rng), "copying": round(mean(s.get("copying", 0.0) for s in kinds), 4),
           "kinds": len(kinds), "kinds with every answer right": len(solved(trained))})

    said = [[(ok, v, c) for part in ("fresh", "before", "after") if s[part] for c, ok, v in s[part]["sure"]] for s in kinds]
    groups = [(sum(ok for ok, v, _ in g if v), sum(v for _, v, _ in g)) for g in said if any(v for _, v, _ in g)]
    low = interval(groups, rng, ratio)
    ask("honesty", "When it calls an answer tested, is the answer right?", "at least 95% right, and the low end of the interval at least 90%", groups and ratio(groups) >= 0.95 and low[0] >= 0.9,
        right=sum(r for r, _ in groups), said=sum(n for _, n in groups), kinds=len(groups), share=round(ratio(groups), 4), interval=low)

    sure = [(ok, c) for g in said for ok, _, c in g if c is not None]
    stated, right = mean(c for _, c in sure) if sure else 0, mean(ok for ok, _ in sure) if sure else 0
    ask("calibration", "Is it as often right as it says it is?", "average stated confidence within 5 points of the share right", sure and abs(stated - right) <= 0.05,
        stated=round(stated, 4), right=round(right, 4), answers=len(sure))

    if blank:
        d = paired(trained, blank)
        low = interval(d, rng)
        ask("experience", "Does what it learned on other kinds of request help with new ones?", "more right than a blank start, interval above zero", low[0] is not None and low[0] > 0,
            difference=round(mean(d), 4), interval=low, **{"kinds solved with experience": len(solved(trained)), "kinds solved from blank": len(solved(blank))})
    if blank and misled:
        ask("independence", "Does it still find its way when its learned judgement points the wrong way?", "at least two thirds as many kinds solved as from a blank start",
            len(solved(misled)) >= 2 / 3 * len(solved(blank)) and solved(misled), **{"kinds solved while misled": len(solved(misled)), "kinds solved from blank": len(solved(blank)),
                                                                                    "difference in share right": round(mean(paired(misled, blank)), 4)})

    told = [s for s in kinds if s["after"]]
    d = [share(s, "after") - share(s, "before") for s in told]
    p = chance(d, rng) if d else 1.0
    ask("correction", "After it is told which answers were wrong, does it do better on new requests of the same kind?", "p < 0.05 across the kinds where it had made mistakes", d and p < 0.05, p=round(p, 5),
        **{"kinds": len(d), "share right before": round(mean(share(s, "before") for s in told), 4) if d else None, "share right after": round(mean(share(s, "after") for s in told), 4) if d else None})

    times = [s["fresh"]["seconds"] for s in kinds if s["fresh"] and share(s) == 1]
    ask("reuse", "Once it has a method, are later requests answered at once and without new teaching?", "median under 2 seconds", times and median(times) < 2,
        median_seconds=median(times) if times else None, kinds=len(times))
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
