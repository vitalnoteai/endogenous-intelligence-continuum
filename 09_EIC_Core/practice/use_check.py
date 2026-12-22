"""Whether asking about the most valuable result first saves anything, against asking in order of age, by lot, or never.

    python3 practice/use_check.py [number that decides the lot]

A made-up world, written by the engineer: it checks the arithmetic in eic/use/lessons.py and says nothing about real use.
In each round four results go out, each resting on some conditions, and one person has time to answer about one of them.
The loss of a choice is how often the condition really happens if EIC lives with it, and the fixed price if it does not.
`starting guess holds`: how often things happen is drawn from what EIC assumes. `does not hold`: anything is as likely.
"""
from pathlib import Path
import random
import statistics
import sys

sys.path.insert(0, str(Path(__file__).parents[1]))
from eic.use.lessons import BEAR, HAPPENS, NOT, OTHER, SEEN, bearable, chance, per_answer  # noqa: E402

WHAT = [k for k in HAPPENS if k != OTHER]
ROUNDS, NEW, WORLDS = 25, 4, 400


def world(rng, holds, ways):
    rate = {k: rng.betavariate(SEEN, NOT) if holds else rng.random() for k in WHAT}
    often = {k: rng.random() ** 2 for k in WHAT}
    rounds = [[(tuple(k for k in WHAT if rng.random() < often[k]), rng.choice(list(BEAR))) for _ in range(NEW)] for _ in range(ROUNDS)]
    luck = [[{k: rng.random() < rate[k] for k in WHAT} for _ in range(NEW)] for _ in range(ROUNDS)]
    lost = {}
    for way in ways:
        pick, seen, reach, waiting, total = random.Random(1), {k: [0, 0] for k in WHAT}, dict.fromkeys(WHAT, 0), [], 0.0
        for new, what_happened in zip(rounds, luck):
            for (on, worst), happened in zip(new, what_happened):
                bear = bearable(worst)
                for k in on:
                    guard = way != "knows every rate" and chance(*seen[k]) >= bear or way == "knows every rate" and rate[k] >= bear
                    total += (bear if guard else rate[k]) - min(bear, rate[k])
                    reach[k] += 1
                waiting.append((on, bear, happened))
            if way in ("never", "knows every rate"):
                continue
            if way == "worth most":
                i = max(range(len(waiting)), key=lambda i: sum(reach[k] * per_answer(*seen[k], waiting[i][1]) for k in waiting[i][0]))
            else:
                i = 0 if way == "oldest" else pick.randrange(len(waiting))
            on, _, happened = waiting.pop(i)
            for k in on:
                seen[k][0] += happened[k]
                seen[k][1] += 1
        lost[way] = total
    return lost


if __name__ == "__main__":
    ways = ("never", "oldest", "by lot", "worth most", "knows every rate")
    for holds in (True, False):
        rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
        got = [world(rng, holds, ways) for _ in range(WORLDS)]
        print("starting guess", "holds" if holds else "does not hold")
        for way in ways:
            print(f"  {way:18} avoidable loss {statistics.mean(g[way] for g in got):6.2f}")
        for other in ("oldest", "by lot"):
            d = [g[other] - g["worth most"] for g in got]
            half = 1.96 * statistics.stdev(d) / len(d) ** .5
            print(f"  saved against {other:7} {statistics.mean(d):+.2f} (95% {statistics.mean(d) - half:+.2f} to {statistics.mean(d) + half:+.2f})")
