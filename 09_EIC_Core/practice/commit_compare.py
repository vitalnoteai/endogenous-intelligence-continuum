"""Does what BCSO's records state help EIC where it has to commit to a course before it can try anything? Declared in practice/COMMIT_DECLARED.md.

    python practice/commit_compare.py cases.json out.json [--deals 200] [--classes labels.json]

Every arm gets the same systems, the same candidate courses, the same number of questions, and the same true answers from evaluator/commit.py, which
also judges the course. The arms differ in one thing: how likely each possibility is taken to be before the first question.
"""
import argparse
from collections import defaultdict
from itertools import permutations
import json
import multiprocessing
from pathlib import Path
import random
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]

from eic.foundation import doubts                                      # noqa: E402
from eic.foundation.binding import bind                                # noqa: E402
from eic.foundation.systems import load                                # noqa: E402
from evaluator import commit                                           # noqa: E402

QUESTIONS, ORDERS = 3, 5


def dealt(sorts, kinds, seed):
    """The card of every class given to another class of the same kind."""
    rng, out = random.Random(seed), {}
    for k in sorted(set(kinds.values())):
        some = sorted(c for c in sorts if kinds[c] == k)
        to = some[:]
        rng.shuffle(to)
        out.update({c: sorts[d] for c, d in zip(some, to)})
    return out


def given(binding, classes):
    """The classes the author of the case named, in place of EIC's own matches. A part with none named fits none."""
    for p in binding.odds:
        v = np.zeros_like(binding.odds[p])
        v[[binding.reading.at[c] for c in classes.get(p, ())] or [-1]] = 1
        binding.odds[p] = v / v.sum()
    return binding


def one(job):
    case, classes, deals = job
    system = load(case["description"])
    it = doubts.Commitment(system, case["wanted"], case["steps"])
    h = case.get("hidden")

    def ask(part, sort):
        said = commit.answer(case, part, sort)
        return said and doubts.Left(part, sort, **said)

    def score(lean):
        """How often the course holds after 0, 1, 2 and 3 questions, over a few orders of questions that are worth the same."""
        out = np.zeros(QUESTIONS + 1)
        for order in range(ORDERS):
            rank = {q: random.Random(f"{case['name']}/{order}/{q}").random() for q in it.asked}
            p, but, done = it.odds(lean), [], False
            for n in range(QUESTIONS + 1):
                out[n] += commit.holds(case, it.course(p))
                q = None if n == QUESTIONS or done else it.question(p, but, rank.get)
                if q is None:
                    done = True
                    continue
                p = it.told(p, q, ask(*q))
                but.append(q)
        return (out / ORDERS).tolist()

    out = dict(name=case["name"], hidden=h, possible=commit.holds(case, it.course(np.eye(len(it.left))[[x and vars(x) == h or x is h for x in it.left].index(True)])),
               courses=len(it.courses), questions=len(it.asked), arms={"absent": score(None)})
    if h:
        out["arms"]["what is so"] = score({(h["part"], h["sort"]): 1000.0})
    of = doubts.stated()
    ways = {"own matches": bind(system)}
    if classes is not None:
        ways["classes named"] = given(bind(system), classes)
    ids = ways["own matches"].reading.ids
    sorts, kinds = {c: of(c) for c in ids}, dict(zip(ids, map(int, ways["own matches"].reading.kind)))
    share = [sum(s in v for v in sorts.values()) for s in doubts.SORTS]
    rates = [score({q: dict(zip(doubts.SORTS, x))[q[1]] * len(x) / sum(x) for q in it.asked}) for x in permutations(share)]        # the first is the real one
    out["arms"]["intact, how often stated"], out["arms"]["dealt, how often stated"] = rates[0], rates[1:]
    for name, b in ways.items():
        out["arms"][f"intact, {name}"] = score(doubts.leaning(b, sorts.get))
        out["arms"][f"dealt, {name}"] = [score(doubts.leaning(b, dealt(sorts, kinds, s).get)) for s in range(deals)]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cases")
    p.add_argument("out")
    p.add_argument("--deals", type=int, default=200)
    p.add_argument("--classes")
    a = p.parse_args()
    cases = json.loads(Path(a.cases).read_text(encoding="utf-8"))
    named = json.loads(Path(a.classes).read_text(encoding="utf-8")) if a.classes else None
    with multiprocessing.get_context("fork").Pool(4) as pool:
        rows = pool.map(one, [(c, named and named.get(c["name"], {}), a.deals) for c in cases], chunksize=1)
    left_out = [r for r in rows if r["hidden"]]
    arms = defaultdict(dict)
    for name in left_out[0]["arms"]:
        got = np.array([r["arms"][name] for r in left_out])               # case, (deal,) questions
        mean = got.mean(0)
        if mean.ndim == 2:
            real = np.array([r["arms"][name.replace("dealt", "intact")] for r in left_out]).mean(0)[1:].mean()
            each = mean[:, 1:].mean(1)
            arms[name] = dict(by_questions=mean.mean(0).round(3).tolist(), one_to_three=round(float(each.mean()), 4),
                              deals_as_good_as_intact=round((1 + int((each >= real - 1e-9).sum())) / (1 + len(each)), 4))
        else:
            arms[name] = dict(by_questions=mean.round(3).tolist(), one_to_three=round(float(mean[1:].mean()), 4))
    whole = [r for r in rows if not r["hidden"]]
    out = dict(cases=len(rows), with_something_left_out=len(left_out), solvable_when_known=sum(r["possible"] for r in left_out),
               arms=arms, nothing_left_out={n: np.mean([np.array(r["arms"][n]).reshape(-1, QUESTIONS + 1).mean(0) for r in whole], 0).round(3).tolist()
                                            for n in whole[0]["arms"]} if whole else {}, rows=rows)
    Path(a.out).write_text(json.dumps(out), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
