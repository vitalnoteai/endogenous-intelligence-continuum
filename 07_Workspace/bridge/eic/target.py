"""Treating to a target: how good the results of a piece of work are, read off the given data by a program.

Nobody knows the right result of a piece of research beforehand. But the data mostly demand something of a right one: that two
clouds of points come to lie on each other, that what was held back is foretold, that whatever goes in comes out again. At the
bedside this is a target such as the mean arterial pressure. It is written down before the treatment begins, by somebody who does
not carry it out, and from then on every step is judged by its reading and not by how sensible it sounded.

An instrument is calibrated before anybody trusts it. It is first tried on a plain guess, by somebody who has done none of the
work: that is the baseline, and every later reading is a share of it. Then, on the first finished version, the results are spoiled
on purpose, one file after the other, and the reading has to become worse. An instrument that does not notice is sent back, and one
that never learns it is laid aside: then there is no target for this work, which is said, and it is judged in other ways.
"""
import ast
import math
import re
import shutil
from pathlib import Path

from . import program as P, thoughts as T

ROOM, SECONDS = 3_000_000_000, 90           # bytes of memory and seconds for one reading
CLEAR = 1.05                                # times by which a spoiled result has to read worse
MEND = 3                                    # replies in which the instrument is put right

MEASURE = """Your part: before anybody begins with this work, settle how its results are measured, although nobody knows the right ones. Somebody else does the work, in several ways, and your measure decides which version is kept and whether a change has helped.
Look for what the given data demand of a right result: that it brings together what belongs together, that it gives back what was observed, that it foretells one part of the data from the others, that a law, a balance or a sum is kept, that it agrees with examples or checks that came with the data. Take the one that a wrong result can least hide from.
Reply with one line that says what is measured, and then with one ```python block of at most fifty lines, without comments: the imports, and two functions without parameters. They run in the folder that holds data/.
- `guess()` writes the files that the request asks for, with exactly the names and the form that it asks for, as somebody would who does none of the work: with the plainest values there are, such as zeros, averages or no change at all. Leave out analysis.py and pictures.
- `measure()` reads data/ and these files, works out what the results in them imply for the data, and returns one number that says how far off they are, in the units in which that comes out: the smaller the better, for whatever results are in the files. Do not divide it by anything that is worked out from the results, do not go by what the work says about its own quality, and do not set limits of your own that a result only has to pass. If the work consists of several cases of one kind, such as pairs, curves, patients or places, return a list with this number for every case, in their order, so that everybody sees which ones go wrong.
If these data hold nothing that a result could be measured by, reply with NONE and one line that says why."""

CALLED = "The request asks for functions. When `measure()` runs, they are there under their names, so call them. If there are no files to be measured besides, leave out `guess()`."

UNREAD = """It was tried out on {on}, and it stopped: {error}
Find the cause in your program, and reply with the whole corrected program in one ```python block."""

USELESS = """One measure has been proposed already and put right once, and it still does not work: {what}
It was tried out on a plain guess, and it stopped: {error}
So this way of measuring leads nowhere. Take something else that the data demand, or reply with NONE."""

BLIND = """It was tried out on a finished version of the work, where it gives {reading:.4g}{base}. Then the results were spoiled on purpose, one file after the other, and it should have given clearly more:
{rows}
So it does not see whether the results are right. Find out why, and reply with a better measure: one line that says what is measured, and then the whole program in one ```python block. If these data hold nothing that could be measured by, reply with NONE."""

PLAIN, DONE = "a plain guess", "a finished version of the work"

TAKEN = """held = measure()
import numpy
answer = [float(x) for x in numpy.ravel(held)] if numpy.ndim(held) and 1 < numpy.size(held) <= 2000 else float(numpy.mean(held))"""

MIXED = r'''
import numpy as np
rng = np.random.default_rng(5)

def mixed(a):
    """The same values in another order, so that nothing fits together any more. What is all the same is changed in size."""
    a = np.array(a)
    if a.ndim == 0 or a.shape[0] < 3 or a.size and a.dtype.kind in "iuf" and np.ptp(a) == 0:
        return a * 1.5 + (0.5 if a.dtype.kind == "f" and not a.any() else 0) if a.dtype.kind in "iuf" else a
    return a[np.roll(np.arange(len(a)), len(a) // 3)] if len(a) < 6 else a[rng.permutation(len(a))]

def tree(v):
    if isinstance(v, dict):
        return {k: tree(x) for k, x in v.items()}
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, (int, float)):
        return v * 1.5
    if isinstance(v, list) and len(v) > 2 and all(isinstance(x, (int, float)) for x in v):
        return mixed(v).tolist()
    if isinstance(v, np.ndarray):
        return mixed(v)
    if hasattr(v, "iloc"):
        return v.iloc[rng.permutation(len(v))].set_axis(v.index)
    return type(v)(tree(x) for x in v) if isinstance(v, (list, tuple)) else v
'''

SPOIL = MIXED + r'''
import json, os
import pandas as pd
given = set()
for home, _, names in os.walk("data", followlinks=True):                # a column that only repeats the data, such as the time, stays as it is
    for n in names:
        if n.endswith(".csv"):
            try:
                given |= {(len(c), round(float(c.sum()), 6)) for _, c in pd.read_csv(os.path.join(home, n)).select_dtypes("number").items()}
            except Exception:
                pass
kind = path.rsplit(".", 1)[-1].lower()
if kind == "csv":
    t = pd.read_csv(path)
    order, columns = rng.permutation(len(t)), list(t.select_dtypes("number"))
    repeats = lambda v: (len(v), round(float(np.nansum(v)), 6)) in given or len(v) > 2 and v.dtype.kind in "iu" and (np.diff(v) == 1).all()
    for c in [c for c in columns if not repeats(t[c].to_numpy())] or columns[1:] or columns:          # results that agree with the data to the last digit are results all the same
        v = t[c].to_numpy()
        t[c] = v[order] if len(v) > 2 and np.ptp(v) > 0 else v * 1.5 + 0.5
    t.to_csv(path, index=False)
    answer = bool(columns)
elif kind == "npy":
    np.save(path, mixed(np.load(path, allow_pickle=False)))
    answer = True
elif kind == "npz":
    with np.load(path, allow_pickle=False) as z:
        held = {k: z[k] for k in z.files}
    np.savez(path, **{k: mixed(a) for k, a in held.items()})
    answer = True
elif kind == "json":
    with open(path) as f:
        v = json.load(f)
    new = tree(v)
    with open(path, "w") as f:
        json.dump(new, f)
    answer = new != v
else:
    answer = False
'''


WRAPPED = MIXED + r'''
def wrapped(f):
    def g(*a, **k):
        return tree(f(*a, **k))
    return g
NAME = wrapped(NAME)
'''


AGREE = r'''
import json
import numpy as np
import pandas as pd

def columns(path):
    """{name: values} of whatever a file holds."""
    kind = path.rsplit(".", 1)[-1].lower()
    if kind == "csv":
        t = pd.read_csv(path)
        return {c: t[c].to_numpy() for c in t}
    if kind == "npy":
        return {"its values": np.load(path, allow_pickle=False)}
    if kind == "npz":
        with np.load(path, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}
    out = {}
    def walk(v, at):
        if isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{at}.{k}" if at else str(k))
        elif isinstance(v, (int, float, str)) or isinstance(v, list) and v and all(isinstance(x, (int, float)) for x in v):
            out[at or "its values"] = np.array(v)
    if kind == "json":
        with open(path) as f:
            walk(json.load(f), "")
    return out

def apart(a, b):
    """How two columns differ, in words, or None if they say the same: most of the spread is common to both, or they typically lie within a tenth of each other."""
    if a.shape != b.shape:
        return f"{a.size} values against {b.size}"
    if a.dtype.kind not in "biuf" or b.dtype.kind not in "biuf" or {a.dtype.kind, b.dtype.kind} == {"b"}:
        same = float(np.mean(a.astype(str) == b.astype(str)))
        return None if same >= 0.9 else f"{same:.0%} are the same"
    a, b = a.astype(float).ravel(), b.astype(float).ravel()
    good = np.isfinite(a) & np.isfinite(b)
    if good.mean() < 0.9:
        return f"numbers in both for {good.mean():.0%} only"
    a, b = a[good], b[good]
    gap, size, spread = float(np.median(np.abs(a - b))), float(np.median(np.abs(np.r_[a, b]))), float(np.sum((b - b.mean()) ** 2))
    if gap <= 0.1 * size or spread > 0 and 1 - float(np.sum((a - b) ** 2)) / spread >= 0.9 or np.allclose(a, b, atol=1e-9):
        return None
    return f"typically {gap:.3g} apart, where the values are around {size:.3g}"

answer = {}
for name in names:
    try:
        first, second = columns(name), columns("other/" + name)
    except Exception as error:
        continue
    for k in first:
        if k in second:
            answer[f"{name}: {k}"] = apart(first[k], second[k])
'''


def agreement(folder, other, files):
    """{"file: column": None if two versions of the work say the same there, or else how they differ}. Two who came to it by different ways and say the same are seldom both wrong, and where they differ at least one of them is."""
    room = copied(folder, Path(folder) / "beside")
    shutil.copytree(Path(other) / "work", room / "work" / "other", symlinks=True, ignore=lambda at, names: {"data"} & set(names) if Path(at) == Path(other) / "work" else set())
    out = P.run(AGREE, seconds=60, memory=ROOM, folder=room, given={"names": list(files)})
    shutil.rmtree(room, ignore_errors=True)
    return out["value"] if out["ok"] and isinstance(out.get("value"), dict) else {}


def definitions(program):
    """What a finished program defines, without anything that it does when it is run."""
    keep = lambda n: isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)) or isinstance(n, (ast.Assign, ast.AnnAssign)) and not any(isinstance(x, ast.Call) for x in ast.walk(n))
    try:
        return "\n\n".join(ast.unparse(n) for n in ast.parse(program).body if keep(n))
    except (SyntaxError, ValueError):
        return ""


def called(source, program):
    """The functions of a finished program that an instrument tries out itself."""
    made = {n.name for n in ast.parse(definitions(program)).body if isinstance(n, ast.FunctionDef)}
    own = {n.name for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)}
    return sorted({n.func.id for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)} & made - own)


def has(source, name):
    try:
        return any(isinstance(n, ast.FunctionDef) and n.name == name for n in ast.parse(source).body)
    except SyntaxError:
        return False


class Read(float):
    """A reading, and what it is for every single case, if the work consists of several."""
    each = ()


def whole(each):
    """The reading of a piece of work in which every case has read this."""
    read = Read(sum(each) / len(each) if each else 0.0)
    read.each = tuple(each)
    return read


def number(out, base=1.0):
    """(the number a run came to as a share of base, or None, why there is none)."""
    if not out["ok"]:
        return None, out.get("error") or "it said nothing"
    held = out.get("value")
    each = held if isinstance(held, list) else []
    for i, value in enumerate(each or [held]):
        at = f" for case {i}" if each else ""
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            return None, f"it gave {str(value)[:60]} instead of a number{at}"
        if value < 0:
            return None, f"it gave {value:.4g}{at}, and what says how far off something is cannot be below 0"
    read = Read((sum(each) / len(each) if each else held) / base)
    read.each = tuple(x / base for x in each)
    return read, None


def plainly(source):
    """The plain guess of an instrument as a program of its own, without the measuring."""
    return ast.unparse(ast.Module([n for n in ast.parse(source).body if getattr(n, "name", "") != "measure"], [])) + "\n\n\nguess()\n"


def baseline(folder, source, functions=False, seconds=SECONDS):
    """(what the instrument gives for somebody who has done none of the work, or None, what is wrong with it). folder: an empty room that holds nothing but data/."""
    if not has(source, "guess"):
        return None, None if functions else "there is no function guess()"
    value, error = number(P.run(f"{source}\n\n\nguess()\n{TAKEN}", seconds=seconds, memory=ROOM, folder=folder))
    return (float(value), None) if error is None and value > 0 else (None, error or "it gave 0 for a plain guess, as if nothing could be better")


def reading(folder, aim, program="", seconds=SECONDS, change=""):
    """(what the instrument reads in this folder or None, why there is no reading). It is a share of what a plain guess gets, if that is known. change: lines that spoil one of the functions of the work before it is measured."""
    source = aim["source"]
    try:
        known = definitions(program) if called(source, program) else ""         # what it does not use cannot get in its way
    except SyntaxError as error:
        return None, f"SyntaxError: {error}"
    return number(P.run("\n\n\n".join(x for x in (known, change, source, TAKEN) if x), seconds=seconds, memory=ROOM, folder=folder), aim.get("base") or 1.0)


def copied(folder, into):
    """A room of its own with the same results, so that nothing that is tried out touches the work."""
    folder, into = Path(folder), Path(into)
    if into.exists():
        shutil.rmtree(into)
    into.mkdir(parents=True)
    shutil.copytree(folder / "work", into / "work", symlinks=True, ignore=lambda at, names: {"data"} & set(names) if Path(at) == folder / "work" else set())
    (into / "data").symlink_to((folder / "data").resolve(), target_is_directory=True)
    return into


def spoiled(folder, aim, files, program="", seconds=SECONDS):
    """{file: what the instrument reads when only this file is spoiled}. A file that cannot be spoiled, such as a picture, is left out."""
    out = {}
    for i, name in enumerate(files):
        room = copied(folder, Path(folder) / "spoiled" / str(i))
        if not (room / "work" / name).is_file():
            continue
        if P.run(SPOIL, seconds=60, memory=ROOM, folder=room, given={"path": name}).get("value") is True:
            out[name] = reading(room, aim, program, seconds)[0]             # None: it stopped, so it has noticed
    for name in called(aim["source"], program):
        out[f"{name}()"] = reading(folder, aim, program, seconds, WRAPPED.replace("NAME", name))[0]
    shutil.rmtree(Path(folder) / "spoiled", ignore_errors=True)
    return out


def sees(value, others):
    """Which files does the instrument look at? Those whose spoiling makes the reading worse or impossible."""
    return [n for n, x in others.items() if x is None or x > value * CLEAR and x - value > 1e-9]


def blind(value, others):
    """What an instrument has not noticed, in words, or "" if at least one spoiled file reads clearly worse. One that could not be tried out at all is not trusted either."""
    return "" if sees(value, others) else "\n".join(f"- {n} spoiled: {x:.4g}" for n, x in others.items()) or "- There is no file of results that could be spoiled."


def understood(model, said, stop):
    """What a reply holds: {"source", "what"} or {"none": why}."""
    words, source = re.split(r"```", said)[0].strip(), T.stitched(model, T.code_in(said), stop) if T.blocks(said) else ""
    if not has(source, "measure"):
        return {"none": T.brief(re.sub(r"^\W*NONE\W*", "", words), 300) or "No measure was found."}
    return {"source": source, "what": T.brief(" ".join(words.split()), 300)}


def proposed(model, asked, room, stop, functions=False, words=2600, think=1000, seconds=1200):
    """An instrument, before there is anything to measure, and what it gives for a plain guess: {"source", "what", "base"} or {"none": why}.
    asked: the dialogue that ends with the task to propose one. room: gives an empty room that holds nothing but data/.
    If the same is wrong again after it was put right, somebody else is asked for another measure. Whoever has given a drug twice without any effect does not give it a third time."""
    talk, why, was = list(asked), "", ""
    for turn in range(MEND + 1):
        said = model.say(talk, None, words, 0.2 + 0.2 * (turn > 1), stop, seconds, think=think if not turn else 400)
        held = understood(model, said, stop)
        if "none" in held:
            return held if not turn else {"none": f"The measure that was tried does not work: {why}."}
        held["what"] = was = was or held["what"]        # what is measured stands in the first reply, and the later ones say what was wrong with the program
        held["base"], error = baseline(room(), held["source"], functions)
        if error is None:
            return held
        if stop.is_set() or error == why and len(talk) == 1 + len(asked):
            break
        if error == why:
            talk, was = [*asked, {"role": "user", "content": USELESS.format(what=was, error=error)}], ""
        else:
            talk += [{"role": "assistant", "content": str(said)}, {"role": "user", "content": UNREAD.format(on=PLAIN, error=error)}]
        why = error
    return {"none": f"The measure that was tried does not work: {why}."}


def calibrated(model, asked, held, folder, files, program, room, stop, functions=False, seconds=1200):
    """The instrument after it has been tried out on a finished version and on spoiled copies of it: {"source", "what", "base", "reading", "spoiled"} or {"none": why}."""
    talk, why = [*asked, {"role": "assistant", "content": f"{held['what']}\n\n```python\n{held['source']}\n```"}], ""
    for turn in range(MEND + 1):
        on, value, others, unseen = DONE, None, {}, ""
        if "base" not in held:
            held["base"], error = baseline(room(), held["source"], functions)
            on = PLAIN if error else on
        else:
            error = None
        if error is None:
            value, error = reading(folder, held, program)
        if error is None:
            others = spoiled(folder, held, files, program)
            unseen = blind(value, others)
        if error is None and not unseen:
            return {**held, "reading": value, "spoiled": others}
        why = f"it stopped: {error}" if error else "it does not notice when the results are spoiled"
        if turn == MEND or stop.is_set():
            break
        talk.append({"role": "user", "content": UNREAD.format(on=on, error=error) if error else BLIND.format(reading=value, base=", where a plain guess gets 1" if held.get("base") else "", rows=unseen)})
        said = model.say(talk, None, 2400, 0.2 + 0.2 * turn, stop, seconds, think=600)
        talk.append({"role": "assistant", "content": str(said)})
        new = understood(model, said, stop)
        if "none" in new:
            return new
        held = {"source": new["source"], "what": held["what"] if error else new["what"] or held["what"]}
    return {"none": f"The measure that was tried could not be trusted: {why}."}
