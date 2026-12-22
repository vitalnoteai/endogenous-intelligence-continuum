"""How well the Grounder names roles and the Problem finder sees trouble, on practice cases with known answers.

    python3 practice/roles.py <service|hemorrhage folder, or synthetic> <first seed> <last seed>
            [--after ticks since onset] [--practice <folder, synthetic or none>] [--arm intact|scrambled|reworded|swapped]
            [--shown] [--problems]

Roles are scored on every signal of every case whose cause is not "none". `--practice` never includes the case
being scored. `--shown` lists what each role was named as. A role counts as decidable when its signal left rest,
or rests at nothing, or is the only role left once those are known.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import pickle, statistics, sys, time

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from eic.compiler import LAWS
from eic.contracts import Settings
from eic.grounder import ground
from eic.ontology import load
from eic.problem_finder import BASE, clean, find, noise
from develop import STAKE, practice
from real import STAKES

LEFT_REST = 3.0           # standard errors a three-reading mean must leave rest by


def cases(source, first, last):
    if source == "none":
        return ()
    if source == "synthetic":
        return practice(last - first + 1, first)
    files = [Path(source) / f"{seed}.pickle" for seed in range(first, last + 1)]
    return tuple(pickle.loads(f.read_bytes()) for f in files if f.exists())


def decidable(e, readings):
    """Signals whose role the readings can tell, whatever the method."""
    series, bad = clean(readings, e.brief["signals"])
    known = set()
    for name, (_, v) in series.items():
        if name in bad or len(v) < BASE + 3:
            continue
        rest, s = v[:BASE].mean(), noise(v)
        means = [v[i:i + 3].mean() for i in range(BASE, len(v) - 2)]
        if rest == 0 or max(abs(m - rest) for m in means) > LEFT_REST * s * (1 / 3 + 1 / BASE) ** 0.5:
            known.add(name)
    left = {e.key["roles"][n] for n in series if n not in known}
    return known | {n for n in series if len(left) == 1}


def roles(episodes, after, taught, arm, stake):
    known, said, count, spent = load(), Counter(), Counter(), []
    for e in episodes:
        if e.key["cause"] == "none":
            continue
        # A reading is one tick old, so trouble that began at the onset is first seen one tick later.
        seen = e.readings if after is None else tuple(r for r in e.readings if r.tick <= e.key["onset"] + 1 + after)
        seed = int(e.case)
        ontology = dict(scrambled=lambda: known.scrambled(seed), reworded=lambda: known.reworded(LAWS, seed),
                        swapped=lambda: known.swapped(filter(None, e.key["roles"].values()), seed)).get(arm, lambda: known)()
        others = tuple(p for p in taught if p.case != e.case)
        began = time.process_time()
        found = ground(ontology, e.brief, stake, seen, Settings(), others).roles
        spent.append(time.process_time() - began)
        can = decidable(e, seen)
        for s, role in e.key["roles"].items():
            named = found[s].role
            said[known.labels.get(role), known.labels.get(named)] += 1
            count.update(total=1, right=named == role, misnamed=named not in (None, role), decidable=s in can,
                         right_there=s in can and named == role)
    return said, count, spent


def problems(episodes, taught, stake):
    late, missed, early, false = [], 0, 0, Counter()
    for e in episodes:
        others, onset = tuple(p for p in taught if p.case != e.case), e.key["onset"]
        quiet, fault = e.key["cause"] == "none", e.key["cause"] not in ("none", "surge", "strain", "stress")
        seen = [r.tick for i, r in enumerate(e.readings)
                if find(e.brief, stake, e.readings[:i + 1], others, Settings()).present is True]
        early += not quiet and any(t <= onset + 1 for t in seen)
        after = [t for t in seen if t > onset + 1]
        if fault:
            late += [after[0] - onset - 1] if after else []
            missed += not after
        else:
            false[e.key["cause"], bool(seen)] += 1
    print(f"trouble seen after {statistics.median(late)} ticks (median), {sorted(late)}; missed {missed}; "
          f"alarm before onset in {early} of {sum(e.key['cause'] != 'none' for e in episodes)}")
    print("cases without a fault, and whether any alarm was given:", dict(false))


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("source"), p.add_argument("first", type=int), p.add_argument("last", type=int)
    p.add_argument("--after", type=int), p.add_argument("--practice", default="none"), p.add_argument("--arm", default="intact")
    p.add_argument("--taught", type=int, nargs=2, default=(10_000, 10_044))
    p.add_argument("--shown", action="store_true"), p.add_argument("--problems", action="store_true")
    o = p.parse_args()
    stake = STAKE if o.source == "synthetic" else STAKES[Path(o.source).name]
    episodes, taught = cases(o.source, o.first, o.last), cases(o.practice, *o.taught)
    if o.problems:
        problems(episodes, taught, stake)
        sys.exit()
    said, n, spent = roles(episodes, o.after, taught, o.arm, stake)
    print(f"{n['right']} of {n['total']} right ({n['right'] / n['total']:.3f}), {n['misnamed']} misnamed; "
          f"of {n['decidable']} decidable {n['right_there']} right ({n['right_there'] / max(n['decidable'], 1):.3f}); "
          f"seconds a call: median {statistics.median(spent):.2f}, most {max(spent):.2f}")
    if o.shown:
        for (true, named), k in sorted(said.items(), key=lambda x: (str(x[0][0]), -x[1])):
            print("  ", true, "->", named, k)
