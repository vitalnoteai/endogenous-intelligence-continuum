"""Work that consists of many cases, such as fifty pairs of clouds or forty patients.

Nobody treats the average of a ward. Every case is read by itself. Whoever has responded keeps what he has, whatever is tried on the
others, and whoever has not gets something else. So what one way of working has got right is never given up for what another one gets right.
"""
import ast
from textwrap import indent

GAP, SMALL = 2.0, 0.25              # how many times more those have to read who have not responded, and how much of a plain guess may be left in those who have
TINY = 1e-5                         # as little of a plain guess's error as this is no difference between cases any more, but only how the numbers were rounded
CUT = (".npy", ".csv", ".json")     # files whose contents can be taken apart into cases

KEEPER = '''"""Several ways of doing this work, one after the other. Every case keeps the result that fits its data best."""
import json

import numpy as np
import pandas as pd


{ways}


def read_by_case():
{measure}
    return [float(x) for x in np.ravel(measure())]


def taken_apart(name, n):
    if name.endswith(".npy"):
        held = list(np.load(name))
    elif name.endswith(".csv"):
        table = pd.read_csv(name)
        key = None if len(table) == n else next((c for c in table if table[c].nunique() == n), None)
        held = [part for _, part in table.groupby(key, sort=False)] if key else [table.iloc[[i]] for i in range(len(table))]
    else:
        held = json.load(open(name))
        held = list(held.items()) if isinstance(held, dict) else held
    if len(held) != n:
        raise ValueError(f"{{name}} does not hold {{n}} cases")
    return held


def put_together(name, some):
    if name.endswith(".npy"):
        np.save(name, np.stack(some))
    elif name.endswith(".csv"):
        pd.concat(some).to_csv(name, index=False)
    else:
        json.dump(dict(some) if isinstance(some[0], tuple) else some, open(name, "w"))


def main():
    files, tried = {files}, []
    for way in ({names}):
        try:
            way()
        except SystemExit:
            pass
        read = read_by_case()
        tried.append((read, {{name: taken_apart(name, len(read)) for name in files}}))
    best = [min(range(len(tried)), key=lambda k: tried[k][0][i]) for i in range(len(tried[0][0]))]
    for name in files:
        put_together(name, [tried[k][1][name][i] for i, k in enumerate(best)])
    print("Cases that keep the result of each way:", [best.count(k) for k in range(len(tried))])


if __name__ == "__main__":
    main()
'''

EXAMINE = r'''
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, rankdata

ORDER = ("first", "second", "third", "fourth", "fifth", "sixth")


def read(path):
    """(numbers in rows and columns, the names of the columns) of one file, or None."""
    try:
        if path.suffix == ".npy":
            held = np.load(path)
            return (held, None) if held.dtype.kind in "biuf" else None
        if path.suffix in (".csv", ".tsv"):
            table = pd.read_csv(path, sep="," if path.suffix == ".csv" else "\t")
            return table, list(table.columns)
        if path.suffix == ".json":
            held = json.loads(path.read_text())
            some = list(held.values()) if isinstance(held, dict) else held
            return np.array(some, float), None
    except (ValueError, TypeError, OSError):
        pass
    return None


def plain(held, name, columns=None):
    """The plain numbers of one case: how much there is, where it lies, how far it spreads and in which directions."""
    a = np.asarray(held, float)
    a = a.reshape(len(a), -1) if a.ndim > 1 else a.reshape(-1, 1)
    whole = a[~np.isnan(a).any(axis=1)]
    out = {f"the number of rows of {name}": len(a), f"the share of missing values in {name}": float(np.isnan(a).mean()) if a.size else 1.0}
    if not len(whole) or a.shape[1] > 12:
        return out
    for k in range(a.shape[1]):
        column = f"{columns[k]} in {name}" if columns else name if a.shape[1] == 1 else f"column {k} of {name}"
        out[f"the mean of {column}"], out[f"the spread of {column}"] = whole[:, k].mean(), whole[:, k].std()
        if len(whole) > 7 and whole[:, k].std() > 0:
            out[f"how much neighbouring rows of {column} resemble each other"] = float(np.corrcoef(whole[1:, k], whole[:-1, k])[0, 1]) if whole[1:, k].std() * whole[:-1, k].std() > 0 else 0.0
    if 2 <= a.shape[1] <= 6 and len(whole) > a.shape[1]:
        wide = np.sqrt(np.clip(np.linalg.eigvalsh(np.cov(whole.T))[::-1], 0, None))
        for k in range(1, len(wide)):
            out[f"the extent of {name} along its {ORDER[k]} main direction, as a share of that along its first"] = wide[k] / wide[0] if wide[0] else 0.0
    return out


def of_cases(n):
    """The plain numbers of every case, out of whatever the data hold for each of them."""
    kinds, out, clouds = {}, [{} for _ in range(n)], []
    for path in Path("data").rglob("*"):
        if path.is_file():
            kinds.setdefault(re.sub(r"\d+", "#", path.as_posix()), []).append(path)
    for kind, paths in sorted(kinds.items()):
        paths.sort(key=lambda p: [int(x) for x in re.findall(r"\d+", p.as_posix())])
        if len(paths) == n:
            held = [read(p) for p in paths]
            if any(h is None for h in held):
                continue
            name, each = paths[0].name if len({p.name for p in paths}) == 1 else kind.split("/")[-1], [(h[0].select_dtypes("number"), [c for c in h[0].select_dtypes("number")]) if h[1] else h for h in held]
        elif len(paths) == 1 and (held := read(paths[0])) is not None:
            name = paths[0].name
            if held[1]:
                table = held[0]
                key = None if len(table) == n else next((c for c in table if table[c].nunique() == n), None)
                if key is None and len(table) != n:
                    continue
                numbers = table.select_dtypes("number").columns.drop([key] if key in table.select_dtypes("number") else [])
                if key is None:
                    for i in range(n):
                        out[i].update({f"{c} in {name}": float(table[c].iloc[i]) for c in numbers})
                    continue
                each = [(part[numbers], list(numbers)) for _, part in table.groupby(key, sort=False)]
            elif held[0].ndim and len(held[0]) == n:
                each = [(x, None) for x in held[0]]
            else:
                continue
        else:
            continue
        for i, (a, columns) in enumerate(each):
            out[i].update(plain(a, name, columns))
        if all(np.ndim(a) == 2 for a, _ in each):
            clouds.append((name, [np.asarray(a, float) for a, _ in each]))
    for i, (one, a) in enumerate(clouds):
        for other, b in clouds[i + 1:]:
            if a[0].shape[1] == b[0].shape[1]:
                for case, x, y in zip(out, a, b):
                    case[f"the distance between the middles of {one} and {other}"] = float(np.linalg.norm(np.nanmean(x, axis=0) - np.nanmean(y, axis=0)))
                    case[f"the spread of {other} as a share of that of {one}"] = float(np.nanstd(y) / (np.nanstd(x) or 1.0))
                    case[f"the rows of {other} as a share of those of {one}"] = len(y) / max(1, len(x))
    return out


def apart(cases, good):
    """What goes with having responded or not. Every number is tried by itself. How likely chance alone would do as well is multiplied by how many were tried, and two that say the same count once."""
    names = [k for k in cases[0] if all(k in c and np.isfinite(c[k]) for c in cases)]
    table, found = {k: np.array([c[k] for c in cases], float) for k in names}, []
    table = {k: x for k, x in table.items() if np.ptp(x) > 0}
    for k, x in table.items():
        test = mannwhitneyu(x[good], x[~good], method="asymptotic")
        found.append((max(share := test.statistic / good.sum() / (~good).sum(), 1 - share), min(1.0, float(test.pvalue) * len(table)), k))
    kept = []
    for share, chance, k in sorted(found, reverse=True):
        if chance < 0.01 and all(abs(np.corrcoef(rankdata(table[k]), rankdata(table[o["what"]]))[0, 1]) < 0.9 for o in kept):
            three = lambda x: [float(q) for q in np.percentile(x, [25, 50, 75])]
            kept.append({"what": k, "tells": float(share), "chance": chance, "good": three(table[k][good]), "bad": three(table[k][~good])})
    return kept[:3]


good = np.zeros(n, bool)
good[responded] = True
answer = apart(of_cases(n), good)
'''


class Inside(ast.NodeTransformer):
    """What is global in a program of its own belongs to one way in a program that holds several."""

    def __init__(self):
        self.names = set()

    def visit_Global(self, node):
        self.names |= set(node.names)
        return ast.copy_location(ast.Nonlocal(node.names), node)


def inside(source):
    """A program as the body of a function."""
    shift = Inside()
    tree = shift.visit(ast.parse(source))
    return indent("\n".join([*(f"{n} = None" for n in sorted(shift.names)), ast.unparse(tree)]), "    ")


def joined(sources, measure, files):
    """A program that does the work in each of these ways and lets every case keep what fits its data best, or None if that cannot be put together. measure: the program whose measure() reads every case by itself."""
    if len(sources) < 2 or not files or not all(f.endswith(CUT) for f in files):
        return None
    try:
        names = [f"way_{i}" for i, _ in enumerate(sources, 1)]
        ways = "\n\n\n".join(f"def {n}():\n{inside(s)}" for n, s in zip(names, sources))
        made = KEEPER.format(ways=ways, measure=inside(measure), files=repr(list(files)), names=", ".join(names))
        compile(made, "joined", "exec")
    except SyntaxError:
        return None
    return made


def promised(one, other):
    """What the reading would be if every case kept the better of two results."""
    return sum(map(min, one, other)) / len(one) if one and len(one) == len(other) else None


def merged(one, other):
    """The better of two results for every case. Either of them may be missing."""
    return list(map(min, one, other)) if one and other and len(one) == len(other) else list(one or other or ())


def mean(each):
    return sum(each) / len(each)


def moved(old, new, most=8):
    """Which cases a change has helped and which it has harmed, in words."""
    if not old or len(old) != len(new):
        return ""
    floor = 1e-9 + 1e-3 * max(*old, *new)
    say = lambda some: f"{', '.join(map(str, some[:most]))}{' and others' if len(some) > most else ''}"
    better, worse = ([i for i, (x, y) in enumerate(zip(a, b)) if x + floor > GAP * (y + floor)] for a, b in ((old, new), (new, old)))
    return " ".join(x for x in (f"It has helped {len(better)} cases: {say(better)}." if better else "", f"It has harmed {len(worse)}: {say(worse)}." if worse else "") if x)


def responded(each):
    """The cases that have come as far as the data let them, or None if they do not fall into two groups. The two are told apart by the first wide gap behind the best ones, and not by a limit that somebody has set."""
    order = sorted(range(len(each)), key=lambda i: each[i])
    if len(order) < 4:
        return None
    floor = max(TINY, 1e-3 * each[order[-1]])           # below this, one reading is as good as the other
    k = next((i for i, (a, b) in enumerate(zip(order, order[1:]), 1) if i > 1 and each[b] + floor >= GAP * (each[a] + floor)), None)
    return sorted(order[:k]) if k and each[order[k - 1]] <= SMALL else None


def allowed(each, most):
    """What these data allow a case to read, as those show that have responded, but at most this."""
    good = responded(each)
    return max(1e-9, min(most, sum(each[i] for i in good) / len(good))) if good else most


def told(each, most=8):
    """Who has responded and who has not, in words for whoever goes on with the work. "" if there is nothing to tell apart."""
    if (good := responded(each)) is None:
        return ""
    others = sorted((i for i in range(len(each)) if i not in set(good)), key=lambda i: -each[i])
    usual = sum(each[i] for i in good) / len(good)
    return (f"It was read for every one of the {len(each)} cases by itself, counted from 0. {len(good)} have responded and read about {usual:.2g}, so that is what these data allow. {len(others)} have not: "
            f"{', '.join(f'{i} ({each[i]:.2g})' for i in others[:most])}{' and others' if len(others) > most else ''}. For these the program gives a wrong result.\n")


def factors(found):
    """What goes with not responding, in words."""
    line = lambda f: f"- {f['what']}: {f['bad'][1]:.3g} in the middle of those that have not responded (half of them from {f['bad'][0]:.3g} to {f['bad'][2]:.3g}), {f['good'][1]:.3g} in the middle of those that have ({f['good'][0]:.3g} to {f['good'][2]:.3g})"
    return "This goes with not having responded, worked out from the data of all cases:\n" + "\n".join(map(line, found)) + "\n" if found else ""
