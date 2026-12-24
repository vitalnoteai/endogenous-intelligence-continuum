"""Carrying out a whole piece of work: a goal, files to start from, files to hand over, and nobody who says how it is done.

EIC goes about it the way a good ward goes about a patient whom nobody has seen before. It takes the findings first: what the
files hold is measured by a program and not guessed. It writes down what is wanted and what is not known yet. Then it takes the
work apart into functions, and gives each of them the statements of the request that it has to follow, word for word. It
treats in small doses: each function is tried out on real values before the next one is written, and one that is too large to be
checked at once is taken apart further. As with a drug that can kill, two people work out every exact dose apart from each other,
and only where they do not come to the same does EIC stop and find out, with more thought, which of them is right. Then the
program is put together, run, and mended until its numbers can be true. A reader who did not write it goes through it point by
point. What they find decides what is changed next, and a change is only kept if the work is no worse for it. When the time is up
or nothing is left to mend, the best version is handed over, together with what is known to be weak in it.

Every version gets a room of its own, so a step that is called off can spoil nothing. Every step leaves its findings in the
shared state, so the controller weighs it like any other, and a restart loses none of them.
"""
import ast
import re
import shutil
from difflib import SequenceMatcher, unified_diff
from itertools import combinations, zip_longest
from pathlib import Path
from time import time

from pyflakes import checker, messages

from . import program as P, sources as Q, thoughts as T
from .model import Cut, Silent

FILE = r"(?<![\w/.])(?:\./)?((?:[\w-]+/)*[\w-]+\.(?:csv|tsv|json|npy|npz|png|svg|pdf|md|txt|html|xlsx|parquet))(?![\w/])"
KEPT = 7000                         # letters of what is known about the files that every step gets to see
RUN, ROOM = 150, 3_000_000_000      # seconds that one run may take, and bytes of memory
USUAL = ("numpy", "pandas", "scipy", "matplotlib", "sympy", "sklearn", "networkx")          # libraries that programs may use, as far as they are there
PLOT, PAUSE, DOUBT, NEXT, CARE = 900, 400, 900, 900, 2000       # word parts it may think before it takes the work apart, before the second person writes a function, where two people disagree, before every step that changes a program, and before it judges the work of another
OUTSET = 2500                               # and before it writes a whole program by itself
PIECES, REPAIRS = 18, 8             # replies in which a program is written, and in which it is changed
TRIALS, TRY = 7, 40                 # replies in which one function is written and tried out, and seconds that trying it out may take
TALK = 1800                         # letters after which whoever writes a function has to have come to the point
LARGEST, LARGEST_MAIN = 45, 70      # lines of a function that can still be checked at once
EXACT = re.compile(r"`[^`]*=[^`]*`|\$[^$]*=[^$]*\$|\b(?:must|should|do not|never|at least|at most|exactly|only)\b")         # statements that leave no choice
LEFT_OPEN = r"\b(?:placeholder|todo|fixme|dummy|stub|not implemented|for now|will be set|not used|hard-?coded|made up)\b"
SPEECH = 1200                       # seconds that the language model may take for one reply. Small machines write a long program slowly
MENDS, CHANGES = 5, 6               # times in a row that a piece may fail before the approach is given up, and improvements at most
LONGEST = 34000                     # letters of a dialogue with whoever writes the program, before it begins afresh from the last version

LOOK = r'''
import csv, json, os, re
import numpy as np
import pandas as pd

def short(v, most=60):
    s = f"{v:.6g}" if isinstance(v, float) else str(v)
    return s if len(s) <= most else s[:most] + "…"

def spread(a):
    a = np.asarray(a)
    if a.dtype.kind == "b":
        return f"{int(a.sum())} of {a.size} true"
    if a.dtype.kind == "c":
        return "complex numbers of size " + spread(abs(a))
    if a.dtype.kind in "iuf" and a.size:
        f = a[np.isfinite(a)]
        if not f.size:
            return "no finite number at all"
        lost = a.size - f.size
        return (f"all {short(float(f.min()))}" if f.min() == f.max() else f"from {short(float(f.min()))} to {short(float(f.max()))}, mean {short(float(f.mean()))}") + (f", {lost} not finite" if lost else "")
    return ""

def table(path):
    with open(path, newline="", errors="replace") as f:
        first = f.readline()
    parts = next(csv.reader([first]), [])
    bare = bool(parts) and all(re.fullmatch(r"\s*[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?\s*", p) for p in parts)
    t = pd.read_csv(path, header=None if bare else 0, sep="\t" if path.endswith(".tsv") else ",")
    out = [f"table with {len(t)} rows and {t.shape[1]} columns" + (", no header" if bare else "") + ":"]
    for c in list(t.columns)[:40]:
        v = t[c]
        if v.dtype.kind in "iufb":
            out.append(f"  {c}: {spread(v.to_numpy())}")
        else:
            kinds = v.dropna().astype(str).unique()
            out.append(f"  {c}: text, {len(kinds)} different, such as {', '.join(short(k, 30) for k in kinds[:6])}" + (f", {int(v.isna().sum())} missing" if v.isna().any() else ""))
    out.append("  first row: " + ", ".join(short(x, 24) for x in t.iloc[0].tolist()[:20]) if len(t) else "  no rows")
    return "\n".join(out)

def array(a):
    return f"array {'x'.join(map(str, a.shape)) or 'of one number'} of {a.dtype}, {spread(a)}"

def tree(v, deep=0):
    pad = "\n" + "  " * (deep + 1)
    if isinstance(v, dict):
        return "".join(f"{pad}{k}: {tree(x, deep + 1)}" for k, x in list(v.items())[:30]) + (f"{pad}… and {len(v) - 30} more" if len(v) > 30 else "")
    if isinstance(v, list):
        if len(json.dumps(v)) <= 160:
            return json.dumps(v)
        if all(isinstance(x, (int, float)) for x in v):
            return f"{len(v)} numbers, {spread(v)}"
        return f"list of {len(v)}, the first:{tree(v[0], deep + 1) if isinstance(v[0], dict) else ' ' + str(tree(v[0], deep + 1))}"
    return short(v, 200)

def look(path):
    kind, size = path.rsplit(".", 1)[-1].lower(), os.path.getsize(path)
    try:
        if kind in ("csv", "tsv"):
            return table(path)
        if kind == "json":
            with open(path) as f:
                return "JSON:" + str(tree(json.load(f)))
        if kind == "npy":
            return array(np.load(path, allow_pickle=False))
        if kind == "npz":
            with np.load(path, allow_pickle=False) as z:
                return "arrays:\n" + "\n".join(f"  {k}: {array(z[k])}" for k in z.files[:40])
        if kind in ("png", "jpg", "jpeg"):
            import matplotlib.image as I
            p = I.imread(path)
            return f"picture {p.shape[1]} x {p.shape[0]}" + (", all in one colour" if float(np.ptp(p)) == 0 else "")
        with open(path, "rb") as f:
            raw = f.read(20000)
        if b"\0" not in raw:
            text = raw.decode("utf-8", "replace")
            return f"text, {size} bytes:\n{text[:4200]}" + ("…" if len(text) > 4200 else "")
    except Exception as e:
        return f"cannot be read: {type(e).__name__}: {str(e)[:200]}"
    return f"{size} bytes"

seen = {}
for home, folders, names in os.walk(top, followlinks=True):
    folders[:] = sorted(d for d in folders if not d.startswith(".") and not (top == "." and d in ("data", "__pycache__")))
    for n in sorted(names):
        path = os.path.normpath(os.path.join(home, n))
        if not n.startswith(".") and path not in leave:
            seen.setdefault(re.sub(r"\d+", "#", path), []).append(path)
answer = [[some[0], look(some[0]), some[1:]] for some in list(seen.values())[:60]]
'''

LACKING = r'''
import json, os
import numpy as np
import pandas as pd

def entries(path):
    kind = path.rsplit(".", 1)[-1].lower()
    if kind in ("csv", "tsv"):
        return len(pd.read_csv(path))
    if kind == "npy":
        a = np.load(path, allow_pickle=False)
        return a.shape[0] if a.shape else None
    if kind == "json":
        with open(path) as f:
            v = json.load(f)
        return len(v) if isinstance(v, list) else None

def faults(d):
    path, out, n = d["file"], [], None
    if not os.path.isfile(path):
        return [f"{path} is missing"]
    if not os.path.getsize(path):
        return [f"{path} is empty"]
    kind = path.rsplit(".", 1)[-1].lower()
    if kind == "csv":
        t = pd.read_csv(path, header=0 if d["names"] else None)
        n, lost = len(t), [c for c in d["names"] if c not in t.columns]
        if lost:
            out.append(f"{path} lacks the columns {', '.join(lost)}. It has {', '.join(map(str, list(t.columns)[:20]))}")
        wrong = [str(c) for c in t.select_dtypes("number") if not np.isfinite(t[c]).all()]
        if wrong:
            out.append(f"{path} has missing or infinite numbers under {', '.join(wrong[:8])}")
    elif kind == "json":
        with open(path) as f:
            v = json.load(f)
        n = len(v) if isinstance(v, list) else None
        held = v if isinstance(v, dict) else v[0] if isinstance(v, list) and v and isinstance(v[0], dict) else {}
        lost = [k for k in d["names"] if k not in held]
        if lost and held:
            out.append(f"{path} lacks the keys {', '.join(lost)}. It has {', '.join(map(str, list(held)[:20]))}")
        if "NaN" in json.dumps(v) or "Infinity" in json.dumps(v):
            out.append(f"{path} holds numbers that are not finite")
    elif kind == "npy":
        a = np.load(path, allow_pickle=False)
        n = a.shape[0] if a.shape else None
        if a.dtype.kind == "f" and not np.isfinite(a).all():
            out.append(f"{path} holds {int((~np.isfinite(a)).sum())} numbers that are not finite")
    wanted = str(d.get("rows") or "").strip()
    wanted = int(wanted) if wanted.isdigit() else entries(wanted) if os.path.isfile(wanted) else None
    if wanted is not None and n is not None and n != wanted:
        out.append(f"{path} has {n} rows instead of {wanted}")
    return out

answer = []
for d in deliver:
    try:
        answer += faults(d)
    except Exception as e:
        answer.append(f"{d['file']} cannot be read: {type(e).__name__}: {str(e)[:200]}")
'''

PLAN = """Your part: take in this piece of work. Do not solve it yet. What the files hold is measured under <files>. Reply in JSON:
asks: what is to be found out or made, in at most twenty words
purpose: what it is needed for, in at most ten words
work: the kind of work in two to four words, as a teacher would file it
deliver: one entry for every file that has to be handed over, except the program. file: its name with its folder, exactly as the request wants it. holds: what has to be in it, in at most twenty words. names: the exact names of its columns if it is a table, or of its top keys if it is JSON, in order; [] if the request does not name them. rows: the number of rows, or the name of the data file whose rows it has to match, or ""
rules: what the request demands or forbids about the way it is done, each in at most twenty words
unknown: what has to be found out from the data because the request does not say it, each in at most fifteen words
look: up to two subjects whose laws, formulas or methods this work needs, each as the two to five words to search for in an encyclopedia. [] if there are none
harm: true only if a wrong result could really injure somebody or cost them much
"""

OUTLINE = """Your part: take this work apart, so that the program for it can be written and tried out one function after the other. Settle on the soundest method that can be carried out completely: a simple one done right is worth more than a clever one left unfinished.
The statements of the request have numbers in brackets. Reply in JSON:
method: how the work is done, in at most sixty words
parts: the functions of the program in the order in which they are needed, at most seven, the last one called main. For each one
  call: its name with the names of its parameters, such as f(a, b). Whatever stands in its formulas is a parameter, a constant that the request names, or worked out inside from these
  takes: what each parameter is, with its unit and whether it is a number, an array or a table, in at most thirty words
  gives: what it returns, in the same way. For main: the files that it writes
  does: what it works out, in at most thirty words
  rules: the numbers of all statements that it has to follow
Every formula and every rule of the request belongs to one of the functions. None is longer than thirty lines. Small formulas that are used together are one function, such as everything that follows from the same input. Every large step, such as solving, simulating, fitting or searching, is a function of its own that calls the smaller ones, so that main only reads the data, calls the others, prints the numbers that show whether the results are right, and writes every file.
"""

READ = """Your part: read these formulas of the request back, one after the other, as you would explain them to somebody who has to put them into a program:
{formulas}
Reply in JSON, with one entry for every formula. In each one, in one or two short sentences: what the formula works out and in which unit, and then for every name in it what it stands for, in which unit the formula needs it, and where its value comes from. That is a column or a parameter of the files, a formula before it, a sentence of the request, or something that the request takes for granted and does not say.
"""

NAMES = """Your part: say what these names in the formulas of the request stand for, since no formula there says it:
{names}
Columns and parameters of the files: {fields}
What the formulas work out: {worked}
How somebody has read the formulas:
{read}
Reply in JSON, with one entry for every name. what: what it stands for, in two to five words, as an encyclopedia would call it. comes: where its value comes from
  "files": it is a column or a parameter of the files under another name
  "formula": another formula or a number of the request, also at another temperature, time, place or in another unit
  "equation": an equation that the request takes for granted and does not write out
  "constant": a constant of nature that the request does not state
  "word": it is a unit, an index or an ordinary word
same: the column, the parameter or the result that comes closest to it
"""

PLACES = """Your part: these statements of the request belong to no function yet, so nobody would follow them:
{over}
Reply in JSON: places: one entry for every one of them. statement: its number. function: the name of the function that works out what it is about.
"""

DIVIDE = """Your part: the function `{name}` has turned out too large to be written and checked at once. This is as far as somebody got:
<draft>
{draft}
</draft>
Take the steps out of it that can be tried out by themselves, so that only a few lines are left that call them. What stands under <written> is there already and stays. Reply in JSON: parts: these new functions, one to three, in the order in which they are needed, each with
  call: its name with the names of its parameters, such as f(a, b)
  takes: what each parameter is, with its unit and whether it is a number, an array or a table, in at most thirty words
  gives: what it returns, in the same way
  does: what it works out, and which functions under <written> it calls for that, in at most thirty words
  rules: the numbers of all statements of the request that it has to follow
"""

PART = """Your part: write the function `{name}` of this program, and nothing else.
{piece}
What it has to follow, word for word from the request:
{rules}
The functions that are there already stand under <written>. Call them for whatever they work out, and never write their formulas a second time. {signature}{source}
First write one short line for every quantity in these formulas: the unit in which it comes in, the unit that the formula needs, and how the one becomes the other. At most eight lines, and none if there are no formulas.
{then}"""

PLAIN = """Then one ```python block with the imports it needs and this one function, without comments and in at most thirty lines. Follow the statements to the letter."""

MAIN = """Then one ```python block with the imports it needs and this one function, without comments and in at most fifty lines. It calls the functions under <written> with exactly the parameters that they have there. It runs in the folder that holds data/, on one processor core, for at most {seconds} seconds. It reads what stands in the files from the files, makes the folders first, writes every file in exactly the form that is asked for, and prints the few numbers by which a reader can judge the results. Available: the standard library, {libraries}."""

FROM_SOURCE = "\nWhat an encyclopedia writes about what the request leaves open stands under <source>. Take the equation from there instead of from memory, if it is the one that is needed, and mind its units."
OPEN_CALL = "If a formula needs something that is not among the parameters, add it as a parameter at the end, without a default value. Never write a value from the files into the function."
FIXED_CALL = "Others call it already, so it has to take exactly the parameters `{call}`, in this order."

TRYING = """Now try it out. Reply with one ```python block of at most ten lines and nothing else: it calls `{name}` for three different cases, with the values exactly as they stand in the files in data/ wherever these hold them, and prints every input and every result with its name and unit. Everything under <written> and the function itself are there already."""

TRIED = """It gives:
{printed}
Can these numbers be true? Write one short line for each kind of input and result: its size here, and the size that an expert would expect in this unit. If all of them fit, end with FINE. If not, name the cause, and reply with the whole corrected function, or with the corrected lines that try it out if the fault lies in these, in one ```python block."""

STOPPED = """It stopped: {error}
Find the cause. Reply with the whole corrected function if the fault lies in it, or else with the corrected lines that try it out, in one ```python block."""

AMISS = """That is not right yet: {fault}
Find the cause, and reply with the whole corrected function in one ```python block."""

ENOUGH = """That is enough thought. Whatever is still open becomes a parameter at the end. Now reply with nothing but the ```python block{fine}."""

DECIDE = """Your part: two people have written `{name}` apart from each other, and for the same input their functions do not give the same. Find out what is right.
{piece}
What it has to follow, word for word from the request:
{rules}

Input: {input}

<one>
{one}
</one>
gives {result_one}

<two>
{two}
</two>
gives {result_two}

Find the lines in which they differ, and hold each against the request and its units. Both can be wrong. Others call it already, so it has to take exactly the parameters `{call}`, in this order. Reply with one sentence that names the cause, and then the right function, whole and with its imports, in one ```python block without comments."""

WRITE = """Your part: carry out this work yourself.
Think it through first. Settle on the soundest method that can be carried out completely: a simple one done right is worth more than a clever one left unfinished. Go through the request rule by rule, formula by formula with its units, and file by file, and follow them to the letter.
Then reply with how you go about it, in at most eight short lines, and the whole program in one ```python block of at most 150 lines. It is run at once, and you see what it prints. After that you can change it piece by piece until everything is right.
It runs in the folder that holds data/, on one processor core, without network, for at most {seconds} seconds, so use arrays instead of slow loops over many points. Available: the standard library, {libraries}.
Write short functions and a `main()`. Read what stands in the files from the files, and never copy it. Make the folders first, and write every file in exactly the form that is asked for. Every number in a file has to come out of the computation. Leave nothing provisional, and write no comments.
Print the few numbers that show whether the results are right: how well they fit the data, whether they can be true, the main findings."""

WENT = """It printed:
{printed}
{state}Look at these numbers. Can they be true, and is every rule of the request kept? If something has to change, reply with one sentence that names the cause, and with what changes in one ```python block: a function that you write anew takes the place of the old one, and everything is run again. If everything is done and right, reply with FINISHED and nothing else."""

BROKEN = """It stopped: {error}
{printed}Find the cause. Reply with every function that changes, each one whole, in one ```python block. What you leave out stays as it is."""

SLOW = """It was stopped, because it did not finish within {seconds} seconds on one processor core.
{printed}Find out what takes so long and make it at least ten times faster: fewer or coarser steps, arrays instead of loops, a cheaper method. Reply with every function that changes, each one whole, in one ```python block. What you leave out stays as it is."""

UNDONE = """Not yet. {what}
Write what is still to be done in one ```python block. It is run after what is there already."""

ONCE = """Look at this once more before you finish: {what}
Write what has to change in one ```python block, or reply with FINISHED if it is right as it is."""

NOTHING = """There was no program in that reply. Reply with one ```python block, or with FINISHED if everything is done and right."""

BETTER = """The program ran through. Somebody who did not write it has looked at it and at the results:
{faults}
{change}Change it so that the results get better. Reply with one sentence that names the cause, and with every function that changes, each one whole, in one ```python block. What you leave out stays as it is, and everything is run again. When the results are right, reply with FINISHED and nothing else."""

REVIEW = """Your part: judge this work as a strict expert who did not do it. Under <program> is the program, under <printed> what it said, under <results> what is really in the files it wrote.
Go through the request rule by rule, formula by formula and column by column. For each one find the place in the program that does it, and see whether it does exactly that: the same formula, the same units and signs, the right quantity in the right column. Then look at the results: can these numbers be true, and do they answer the goal?
Reply with these four parts and nothing else:
FAULTS: one line for each thing that is wrong, the worst first, each beginning with "- ": which function or file, what it does, and what it has to do instead, so exactly that a programmer can change it. Only what you can point to in the program or in the results. "- none" if there is nothing.
BETTER: if the method itself should be replaced or refined, the one change that would improve the results most, said just as exactly, in at most sixty words. Otherwise "none".
VERDICT: in one sentence, how far these results can be trusted, and why.
SOUND: "yes" if an expert would accept this work as it is, otherwise "no".
{helped}"""

HELPED = """HELPED: under <change> stands what was changed last, and under <before> what the results were until then. "yes" if the work has come closer to what the request demands, "no" if it was better before.
"""

REPORT = """Your part: tell the person what came of their request, in at most 180 words and plain language. First the answer to their goal, with the main numbers and their units. Then, in two or three sentences, how it was found. Then what is uncertain or weak. Only state what stands in the material above. No headings, no praise, and no list of the files, which they get separately.
"""


# ---------------------------------------------------------------- what there is

def called(text):
    """The name under which the program itself is kept: the one that the request gives it, or an ordinary one."""
    return next(iter(re.findall(r"(?<![\w/.])((?:[\w-]+/)*[\w-]+\.py)\b", text)), "analysis.py")


def wanted(text, given=()):
    """The files that a request asks for, by the names in it. given: the files that came with it."""
    held = {g.rsplit("/", 1)[-1] for g in given}
    return [n for n in dict.fromkeys(re.findall(FILE, text)) if not n.startswith("data/") and n.rsplit("/", 1)[-1] not in held]


def seen(folder, top="data", leave=()):
    """What the files in a folder hold, measured by a program: [[name, what is in it, others of the same kind]]."""
    out = P.run(LOOK, seconds=60, memory=ROOM, folder=folder, given={"top": top, "leave": list(leave)})
    return out["value"] if out["ok"] and isinstance(out.get("value"), list) else [["(the files)", f"could not be looked over: {out.get('error')}", []]]


def told(files, most=KEPT):
    """The same in words, the longest entries shortened first."""
    entries, room = [[name, what, more] for name, what, more in files], most
    share = {}
    for i in sorted(range(len(entries)), key=lambda i: len(entries[i][1])):         # short ones are shown whole, and what they leave goes to the long ones
        share[i] = min(len(entries[i][1]), max(120, room // (len(entries) - len(share))))
        room -= share[i]
    return "\n".join(f"{name}: {what[:share[i]]}{'…' if len(what) > share[i] else ''}" + (f"\n  and {len(more)} more like it: {', '.join(more[:3])}{', …, ' + more[-1] if len(more) > 3 else ''}" if more else "")
                     for i, (name, what, more) in enumerate(entries))


def begun(r):
    """How every task about a piece of work begins, so that the model reads it only once."""
    return "\n".join([T.day(), T.tag("request", T.shown(statements(r["text"])[0], 26000)), *([T.tag("files", told(r["files"]))] if r.get("files") else []), *([w] if (w := T.wrong(r)) else [])])


def put(r, part, *material):
    return [{"role": "system", "content": T.SELF}, {"role": "user", "content": "\n\n".join([begun(r), *(m for m in material if m), part])}]


# ---------------------------------------------------------------- the steps

def plan(model, r, lessons, stop):
    """What is wanted, in which files, by which rules, and what is not known yet."""
    line = lambda most: {"type": "string", "maxLength": most}
    form = T.shape(asks=line(160), purpose=line(90), work=line(50), deliver={"type": "array", "maxItems": 24, "items": T.shape(file=line(120), holds=line(160), names={"type": "array", "maxItems": 40, "items": line(60)}, rows=line(80))},
                   rules=T.LIST(6), unknown=T.LIST(5, 120), look=T.LIST(2, 60), harm={"type": "boolean"})
    out = model.say(put(r, PLAN, T.taught(lessons)), form, 1800, 0.1, stop, SPEECH)
    known, given = r["text"] + "".join(f[1] for f in r.get("files") or ()), [f for name, _, more in r.get("files") or () for f in (name, *more)]
    listed, files = [], wanted(r["text"], given)
    for d in out["deliver"]:
        d["file"] = d["file"].strip().removeprefix("./")
        if re.fullmatch(FILE, d["file"]) and d["file"].rsplit("/", 1)[-1] in known and d["file"] not in given and d["file"] not in {x["file"] for x in listed}:
            listed.append({**d, "names": [n for n in d["names"] if n in known]})             # only what really stands in the request
    for name in files:                              # one that was overlooked
        if name.rsplit("/", 1)[-1] not in {d["file"].rsplit("/", 1)[-1] for d in listed}:
            listed.append({"file": name, "holds": "", "names": [], "rows": ""})
    return {**out, "deliver": listed}


def goals(plan):
    return "\n".join(["Files to hand over:", *(f"- {d['file']}{': ' + d['holds'] if d['holds'] else ''}{' (' + ', '.join(d['names']) + ')' if d['names'] else ''}" for d in plan["deliver"]), *(["Rules:", *(f"- {x}" for x in plan["rules"])] if plan["rules"] else [])])


def lacking(folder, plan):
    """Which files are missing or not in the form that was asked for."""
    out = P.run(LACKING, seconds=60, memory=ROOM, folder=folder, given={"deliver": plan["deliver"]})
    return [str(x) for x in out["value"]] if out["ok"] and isinstance(out.get("value"), list) else [f"The files could not be checked: {out.get('error')}"]


def placed(pieces, new):
    """The pieces of a program after one more reply. What it writes anew takes the place of the old, and what is new comes where it can be used."""
    try:
        fresh, held = ast.parse(new), [ast.parse(p) for p in pieces]
    except (SyntaxError, ValueError):
        return [*pieces, new]
    lines, defs = lambda text: [x.strip() for x in text.split("\n") if x.strip()], (ast.FunctionDef, ast.ClassDef)
    made = lambda tree: {n.name for n in tree.body if isinstance(n, defs)}
    acts = lambda n: isinstance(n, ast.If) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
    fixed = lambda n: n.targets[0].id if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and not any(isinstance(x, (ast.Name, ast.Call)) for x in ast.walk(n.value)) else None
    for i, tree in enumerate(held):                 # the whole of an earlier piece, written once more
        if SequenceMatcher(None, lines(pieces[i]), lines(new), autojunk=False).ratio() >= 0.6 or made(tree) and len(made(tree) & made(fresh)) >= 0.5 * len(made(tree)) and any(map(acts, tree.body)) and any(map(acts, fresh.body)):
            return [*pieces[:i], new, *pieces[i + 1:]]
    first = lambda n: min([n.lineno, *(d.lineno for d in getattr(n, "decorator_list", ()))]) - 1
    known = {n.name: (i, n) for i, tree in enumerate(held) for n in tree.body if isinstance(n, defs)}         # the latest of a name counts
    values = {}
    for i, tree in enumerate(held):
        for n in tree.body:
            for t in (t for t in getattr(n, "targets", ()) if isinstance(t, ast.Name)):
                values.setdefault(t.id, []).append((i, n))
    there, now = {ast.dump(n) for tree in held for n in tree.body}, new.split("\n")
    changed_too, swaps, top, rest = bool(made(fresh) & set(known)), [], [], []
    for n in fresh.body:
        text = now[first(n):n.end_lineno]
        if isinstance(n, defs) and n.name in known:
            swaps.append((*known[n.name], text))
        elif fixed(n) and len(values.get(fixed(n), ())) == 1 and fixed(values[fixed(n)][0][1]):
            swaps.append((*values[fixed(n)][0], text))
        elif (isinstance(n, (ast.Import, ast.ImportFrom)) or changed_too and acts(n)) and ast.dump(n) in there:
            pass
        elif pieces and (isinstance(n, (ast.Import, ast.ImportFrom)) or changed_too and (isinstance(n, defs) or fixed(n))):
            top += [*text, *([""] if isinstance(n, defs) else [])]          # an old function may need it, and that one runs earlier
        else:
            rest += text
    edits = [(i, first(n), n.end_lineno, text) for i, n, text in swaps]
    if top:
        begin = max((n.end_lineno for n in held[0].body if isinstance(n, (ast.Import, ast.ImportFrom))), default=0)
        edits.append((0, begin, begin, top))
    out = [p.split("\n") for p in pieces]
    for i, start, end, text in sorted(edits, key=lambda e: (e[0], -e[1], -e[2])):
        out[i][start:end] = text
    return [*("\n".join(x) for x in out), *(["\n".join(rest)] if rest else [])]


def statements(text):
    """A request in numbered statements, so that each step can point to the ones it has to follow. Returns (the text with numbers, {number: statement})."""
    out, held, fenced, open_ = [], {}, False, False
    for line in text.split("\n"):                    # lines that were only broken for their width are joined again
        fence = line.strip().startswith("```")
        if not line.strip() or fence or fenced or re.match(r"\s*(?:#|\||[-*+]\s|\d+[.)]\s|>)", line) or not open_:
            out.append(line.rstrip())
        else:
            out[-1] += " " + line.strip()
        fenced ^= fence
        open_ = bool(line.strip()) and not fence and not fenced and not line.lstrip().startswith(("#", "|"))
    told, fenced = [], False
    for line in out:
        if line.strip().startswith("```"):
            fenced ^= True
        if fenced or len(line.strip()) < 12 or line.strip().startswith(("#", "```")) or re.fullmatch(r"[\s|:-]+", line):
            told.append(line)
            continue
        parts = []
        for x in re.split(r"(?<=[.;])\s+(?=[A-Z`(])", line.strip()):
            if parts and (len(x) < 25 or len(parts[-1]) < 25):
                parts[-1] += " " + x
            else:
                parts.append(x)
        for x in parts:
            held[len(held) + 1] = x
        told.append(" ".join(f"[{n}] {held[n]}" for n in range(len(held) - len(parts) + 1, len(held) + 1)))
    return "\n".join(told), held


def function_form(most):
    line = lambda n: {"type": "string", "maxLength": n}
    return {"type": "array", "minItems": 1, "maxItems": most, "items": T.shape(call=line(160), takes=line(260), gives=line(220), does=line(240), rules={"type": "array", "maxItems": 14, "items": {"type": "integer"}})}


MATHS = frozenset("exp log ln log10 log2 sqrt sin cos tan arcsin arccos arctan asin acos atan atan2 sinh cosh tanh abs min max sum mean median std var prod int float round floor ceil sign det tr diag argmin argmax clip where pi np math and or not if else for in is of the dt dx dy dz".split())


def fields(files):
    """The columns and parameters of the files, by their names."""
    return [n for n in dict.fromkeys(n.strip() for _, what, _ in files for n in re.findall(r"(?m)^\s+([A-Za-z_][^:\n]{0,40}): ", what)) if n != "first row"][:60]


def formulas_in(text):
    return [x for pair in re.findall(r"`([^`\n]+)`|\$([^$\n]+)\$", text) for x in pair if re.search(r"[=*^]|\w\s*/\s*\w|\w\(.*[-+*/].*\)", x) and not re.fullmatch(FILE, x.strip())]


def formulas(text):
    """(what the formulas of a text work out, with what it depends on; the names that they use for it), in the order in which they stand there."""
    told, used = [], []
    for x in formulas_in(text):
        *left, last = re.split(r"(?<![<>=!])=(?!=)", x)
        told += [(m[1], re.findall(r"[A-Za-z_]\w*", m[2] or "")) for side in left if (m := re.search(r"([A-Za-z_]\w*)\s*(\([^()]*\))?\s*$", side))]
        used += re.findall(r"(?<![\w.])(?<!\d )[A-Za-z_]\w*", last)           # not the units after a number
    return told, list(dict.fromkeys(used))


def undefined(r):
    """Names that stand in the formulas of a request without being explained by one of them or by the files. What is missing is among them."""
    told, used = formulas(r["text"])
    held, known = {w.lower() for _, what, _ in r.get("files") or () for w in re.findall(r"[A-Za-z_]\w*", what)}, {n for name, on in told for n in (name, *on)}
    there = lambda n: any(t == n or len(n) > 1 and t.startswith(n) for t in known) or any(h == n.lower() or len(n) > 1 and h.startswith(n.lower() + "_") for h in held)
    return [n for n in used if n not in MATHS and not there(n)][:16]


KINDS = {"files": "it stands in the files", "formula": "the request says how it is worked out", "equation": "an equation that the request does not write out", "constant": "a constant of nature", "word": "", "unclear": "which is not certain, so go by the words of the request"}


def either(a, b):
    """Two readings of a name, neither of them certain."""
    return {"what": " or ".join(dict.fromkeys(x["what"].strip(" ,.;") for x in (a, b))), "comes": "unclear", "same": "none"}


def glossary(model, r, plan, stop):
    """What the names in the formulas stand for that no formula explains: {name: {"what", "comes", "same"}}. What nobody has given is among them, and has to be found out.

    The formulas are read back in their order first. Then only what comes back the same twice is taken for certain, and where the two differ, both stay open."""
    if not (names := undefined(r)):
        return {}
    columns, worked, written = fields(r.get("files") or ()), list(dict.fromkeys(name for name, _ in formulas(r["text"])[0])), formulas_in(r["text"])
    stands, called = lambda n, text: re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text), lambda n: any(re.search(rf"(?<!\w){re.escape(n)}\(", f) for f in written)
    say, words = lambda part, form, most, heat, seed: model.say(put(r, part, goals(plan)), form, most, heat, stop, SPEECH, seed=seed), lambda x: {w for w in T.norm(x["what"]).split() if len(w) > 2}
    here = [f for f in written if any(stands(n, f) for n in names)][:16]
    read = say(READ.format(formulas="\n".join(f"{i}. `{f}`" for i, f in enumerate(here, 1))), T.shape(**{str(i): {"type": "string", "maxLength": 420} for i in range(1, len(here) + 1)}), 150 * len(here), 0.1, 1)
    form = T.shape(**{n: T.shape(what={"type": "string", "maxLength": 60}, comes={"type": "string", "enum": [k for k in KINDS if k != "unclear"]}, same={"type": "string", "enum": list(dict.fromkeys([*columns, *worked, "none"]))}) for n in names})
    told = NAMES.format(names=", ".join(names), fields=", ".join(columns) or "none", worked=", ".join(worked) or "nothing", read="\n".join(f"- `{f}`: {read[str(i)]}" for i, f in enumerate(here, 1)))
    one, two, out = say(told, form, 50 * len(names) + 100, 0.1, 0), say(told, form, 50 * len(names) + 100, 0.7, 7), {}
    for n in names:
        a, b = one[n], two[n]
        if called(n):                               # it is used as a function that nobody has defined
            out[n] = {**a, "comes": "equation", "same": "none"}
        elif a["same"] == b["same"] != "none" and a["comes"] not in ("equation", "constant"):
            out[n] = a
        elif a["comes"] == b["comes"] and 2 * len(words(a) & words(b)) >= min(len(words(a)), len(words(b))):
            out[n] = {**a, "same": "none"}
        else:
            out[n] = either(a, b)
    for i, f in enumerate(here, 1):                 # what the request works out without giving it a name goes to the name that was read as just that
        if not re.search(r"(?<![<>=!])=(?!=)", f):
            for n in names:
                if not stands(n, f) and len(words(one[n])) > 1 and words(one[n]) <= set(T.norm(read[str(i)]).split()) and out[n]["comes"] not in ("constant", "equation"):
                    out[n] = {"what": f"{one[n]['what']}, what `{f}` gives", "comes": "formula", "same": "none"}
    for f in written:                               # two names in one formula that would be the same thing: one of them was misread
        for a, b in combinations([n for n in out if out[n]["same"] != "none" and stands(n, f)], 2):
            if out[a]["same"] == out[b]["same"]:
                out[a], out[b] = either(one[a], two[a]), either(one[b], two[b])
    return {n: {**x, "what": x["what"].strip()} for n, x in out.items() if x["comes"] != "word"}


def explained(names, text=None):
    """The same in words, for the names that stand in a text."""
    return "\n".join(f"- {n}: {x['what'].strip(' ,.;')}, {'which `' + x['call'] + '` works out' if x.get('call') else 'which is ' + x['same'] if x['same'] != 'none' else KINDS[x['comes']]}" for n, x in names.items() if text is None or re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text))


def named(parts, held, taken=()):
    """The functions of a reply by their names, with the statements that really exist."""
    out = {}
    for p in parts:
        name = re.sub(r"\W.*", "", p["call"].strip(" `"), flags=re.S)
        if name and name not in out and name not in taken:
            out[name] = {**p, "name": name, "rules": [n for n in dict.fromkeys(p["rules"]) if str(n) in held]}
    return out


def outline(model, r, plan, found, lessons, stop):
    """The work taken apart into functions, each with the statements of the request that it has to follow."""
    held, out, names = {str(n): x for n, x in statements(r["text"])[1].items()}, None, glossary(model, r, plan, stop)
    for attempt in range(2):
        try:
            out = model.say(put(r, OUTLINE, goals(plan), T.tag("names", explained(names)) if names else "", T.findings(found), T.taught(lessons)), T.shape(method={"type": "string", "maxLength": 500}, parts=function_form(7)), PLOT + 2000, (0.1, 0.5)[attempt], stop, SPEECH, think=PLOT)
            break
        except Silent:
            if attempt:
                return {"method": "", "parts": [], "statements": {}}
    parts = named(out["parts"], held)
    if not parts.keys() - {"main"}:                 # nothing to take apart
        return {"method": out["method"], "parts": [], "statements": {}}
    main = parts.pop("main", None) or {"name": "main", "gives": "the files", "does": "Reads the data, calls the others and writes every file.", "rules": []}
    parts["main"] = {**main, "call": "main()", "takes": ""}
    given = {n for p in parts.values() for n in p["rules"]}
    if over := [int(n) for n, x in held.items() if int(n) not in given and EXACT.search(x)][:12]:          # what belongs to nobody would be forgotten
        form = T.shape(places={"type": "array", "minItems": len(over), "maxItems": len(over), "items": T.shape(statement={"type": "integer", "enum": over}, function={"type": "string", "enum": list(parts)})})
        told = put(r, PLACES.format(over="\n".join(f"[{n}] {held[str(n)]}" for n in over)), goals(plan), T.tag("program", drawn({"method": out["method"], "parts": parts.values()})))
        places = {x["statement"]: x["function"] for x in model.say(told, form, 600, 0.1, stop, SPEECH)["places"]}
        for n in over:
            parts[places.get(n, "main")]["rules"].append(n)
    return {"method": out["method"], "parts": list(parts.values()), "statements": held, "names": names}


def drawn(made):
    return "\n".join([made["method"], *(piece(p) for p in made["parts"])])


def piece(p):
    return f"`{p['call'].strip(' `')}`" + (f"\n  takes {p['takes']}" if p["takes"] else "") + f"\n  gives {p['gives']}\n  {p['does']}"


def cited(passages):
    return [T.tag("source", f"{x['title']} ({x['date']})\n{x['text']}", number=i) for i, x in enumerate(passages, 1)]


def ruled(made, p):
    """What a function has to follow, and what the names in it stand for."""
    rules, names = "\n".join(f"- {made['statements'][str(n)]}" for n in p["rules"]) or "- nothing in particular", made.get("names") or {}
    there = [q for q in made["parts"][:[q["name"] for q in made["parts"]].index(p["name"])]] if names else []
    names = explained({n: {**x, "call": next((q["call"] for q in there if meant(q, n, x["what"])), "")} for n, x in names.items()}, rules)
    return f"{rules}\nWhat the names in it stand for:\n{names}" if names else rules


def meant(p, name, what):
    """Is this function there to work out what a name stands for? Then it is called like the name, or like what it stands for."""
    own, words = [re.findall(r"[a-z][a-z0-9]*", x.lower().replace("our", "or")) for x in (p["name"].replace("_", " "), what)]
    return len(name) > 1 and name.lower() in (p["name"].lower(), *own) or len(own) > 1 and set(own) <= set(words)


def wanting(made, p):
    """What a function needs that the request takes for granted and does not state, as words to search for, equations first. What has a function of its own is looked up for that one only."""
    text, out = "\n".join([p["call"], p["gives"], p["does"], *(made["statements"][str(n)] for n in p["rules"])]), []
    for n, x in sorted((made.get("names") or {}).items(), key=lambda i: i[1]["comes"] != "equation"):
        if p["name"] != "main" and x["comes"] in ("equation", "constant"):
            own = [q["name"] for q in made["parts"] if meant(q, n, x["what"])]
            if p["name"] in own or not own and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text):
                out.append(x["what"] + (" equation" if x["comes"] == "equation" and "equation" not in x["what"].lower() else ""))
    return out


def exact(made, p):
    """Does this function follow a formula, a number or a prohibition? Then a slip in it would spoil the result, and two people write it."""
    return bool(wanting(made, p)) or any(EXACT.search(made["statements"][str(n)]) for n in p["rules"])


def referred(made, p, most=3):
    """What a reference work writes out about the equations and constants that a function needs and the request does not state."""
    found = [Q.equations(x, f"{x} {p['does']}") for x in wanting(made, p)]
    return [x for turn in zip_longest(*found) for x in turn if x][:most]


def leaned(source, passages, r):
    """The passages from which a function has taken a number that the request does not hold."""
    number = lambda text: {x for x in re.findall(r"\d+\.\d+|\d{3,}", text)}
    own = number(source) - number(r["text"])
    return [{k: x[k] for k in ("title", "url", "date")} for x in passages if own & number(x["text"])]


def taken(source, name):
    """How a function that was written is called, or None."""
    try:
        return next((f"{name}({ast.unparse(n.args)})" for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name), None)
    except (SyntaxError, ValueError):
        return None


def bare(source, made, r):
    """Without the lines that import the functions of the program itself, which are there already."""
    try:
        tree, lines = ast.parse(source), source.split("\n")
    except (SyntaxError, ValueError):
        return source
    names, module = {p["name"] for p in made["parts"]}, Path(called(r["text"])).stem
    away = {i for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and (n.module == module or {a.name for a in n.names} <= names) or isinstance(n, ast.Import) and {a.name for a in n.names} == {module} for i in range(n.lineno, n.end_lineno + 1)}
    return "\n".join(x for i, x in enumerate(lines, 1) if i not in away)


def parted(source):
    """(the function with what it needs, the lines that try it out). The two may come in one piece, with or without a line that keeps them apart."""
    tree, lines = ast.parse(source), source.split("\n")
    made = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
    needed = set()
    for n in made:
        seen = [m for m in ast.walk(n) if isinstance(m, ast.Name)]
        needed |= {m.id for m in seen if isinstance(m.ctx, ast.Load)} - {m.id for m in seen if isinstance(m.ctx, ast.Store)} - {a.arg for a in ast.walk(n) if isinstance(a, ast.arg)}
    brought, trial = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))], []
    for n in tree.body:
        if n in made or n in brought or isinstance(n, (ast.Assign, ast.AnnAssign)) and needed & {m.id for m in ast.walk(n) if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store)}:
            continue
        if not made and isinstance(n, ast.Assign) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        trial.append(n)
    kept = "\n".join(x for i, x in enumerate(lines, 1) if not any(n.lineno <= i <= n.end_lineno for n in trial)).strip()
    inner = [m for n in trial for m in (n.body if isinstance(n, ast.If) and "__name__" in ast.dump(n.test) else [n])]
    return kept, "\n".join(ast.unparse(n) for n in [*brought, *inner]) if inner else ""


def amiss(source, made, p, call, r):
    """What a look at a function shows, before it is run: it is not there, it is called otherwise, or it does what another one is there for."""
    name = p["name"]
    if fault := P.vet(source, True):
        return fault
    if not (now := taken(source, name)):
        return f"There is no function {name} in it."
    if call and now != call:
        return f"It has to take exactly the parameters {call}."
    others = {q["name"] for q in made["parts"][:[q["name"] for q in made["parts"]].index(name)]}
    if twice := sorted({n.name for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name in others}):
        return f"{', '.join(twice)} {'is' if len(twice) == 1 else 'are'} there already, under <written>. Call what is there instead of writing it again."
    if copied := [x for x in looked_over(parted(source)[0], r)[1] if "copied" in x]:
        return f"{copied[0]} {'' if call else OPEN_CALL}"


def large(source, p):
    """Is this too much to be right at once? Then it holds steps of its own that nobody could try out apart."""
    n = next((n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == p["name"]), None)
    inner = [m for m in ast.walk(n) if isinstance(m, ast.FunctionDef) and m is not n and m.end_lineno - m.lineno >= 3] if n else []
    return bool(inner) or n is not None and n.end_lineno - n.lineno > (LARGEST_MAIN if p["name"] == "main" else LARGEST)


def part(model, r, plan, made, p, before, first, folder, lessons, stop, seconds, libraries):
    """One function of the program, tried out on real values. before: the functions that are there already. first: what the first person has written, if this is the second one, who is not shown it and thinks it through.

    Returns {"source", "trial": lines that try it out, "printed"}, for the second one also {"differ": where the two do not give the same}, or {"split": the functions that have to come before it} if it is too large."""
    main, call, passages = p["name"] == "main", taken(first["source"], p["name"]) if first else None, first["passages"] if first else referred(made, p)
    then = MAIN.format(seconds=seconds, libraries=libraries) if main else PLAIN
    said = put(r, PART.format(name=p["name"], piece=piece({**p, "call": call or p["call"]}), rules=ruled(made, p), signature=FIXED_CALL.format(call=call) if call else "" if main else OPEN_CALL, source=FROM_SOURCE if passages else "", then=then),
               goals(plan), T.taught(lessons), T.tag("program", drawn(made)), T.tag("written", "\n\n".join(before) or "nothing yet"), *cited(passages))
    say, body, trial, printed, given = lambda text: said.append({"role": "user", "content": text}), "", "", "", set()
    for attempt in range(TRIALS):
        thought, again = PAUSE if first and not attempt else 0, len(given) < attempt         # whoever repeats themselves needs a push
        reply = model.say(said, None, thought + 1900, 0.6 if first or again else 0.1, stop, SPEECH, seed=attempt + (7 if first else 0), think=thought, until="\n```\n", soon=("```", TALK))
        if stop.is_set():
            raise Cut("no longer needed")
        given.add(str(reply))
        if getattr(reply, "aimless", False):        # it goes round in circles
            said.append({"role": "assistant", "content": f"{reply} …"})
            say(ENOUGH.format(fine=", or with FINE if the function is right as it stands" if printed else ""))
            continue
        if printed and "```" not in reply:          # it holds what it gives to be true
            break
        source = bare(T.code_in(f"{reply}\n```"), made, r)
        said.append({"role": "assistant", "content": f"{reply}\n```" if reply.count("```") % 2 else str(reply)})
        good = not P.vet(source, True)
        if body and good and not taken(source, p["name"]):
            trial = source                          # the lines that try it out
        elif fault := amiss(source, made, p, call, r):
            if getattr(reply, "cut", False) and not first and not p.get("whole"):
                return {"split": split(model, r, plan, made, p, before, source, stop)}
            body = body or (source if attempt == TRIALS - 1 else "")
            say(AMISS.format(fault=fault))
            continue
        elif large(source, p) and not first and not p.get("whole"):
            return {"split": split(model, r, plan, made, p, before, source, stop)}
        else:
            body, own = parted(source)
            trial = own if own and not main else trial
        if main or first:
            break
        if not trial:
            say(TRYING.format(name=p["name"]))
            continue
        ran = run(folder, [*before, body, trial], "trial.py", r, TRY)
        printed = T.shown(ran["last"].strip(), 900) if ran["ok"] else ""
        if ran["ok"] and (not printed or not exact(made, p)):
            break
        say(TRIED.format(printed=printed) if ran["ok"] else STOPPED.format(error=ran["error"]))
    out = {"source": body, "trial": trial, "printed": printed, "replies": attempt + 1, "passages": passages, "sources": leaned(body, passages, r)}
    return {**out, "differ": compared(folder, before, first, body, p["name"])} if first else out


def split(model, r, plan, made, p, before, draft, stop):
    """The steps of a function that is too large, as functions of their own."""
    said = put(r, DIVIDE.format(name=p["name"], draft=T.shown(draft, 6000)), goals(plan), T.tag("program", drawn(made)), T.tag("written", "\n\n".join(before) or "nothing yet"))
    return list(named(model.say(said, T.shape(parts=function_form(3)), 1500, 0.2, stop, SPEECH)["parts"], made["statements"], {q["name"] for q in made["parts"]}).values())


def assembled(made, sources):
    """One program from functions that were written one by one. sources: {name: what was written for it}."""
    names, head, body, helpers = [p["name"] for p in made["parts"]], [], [], {}
    for name in names:
        text = sources[name]
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError):
            body.append(text)
            continue
        lines, first = text.split("\n"), lambda n: min([n.lineno, *(d.lineno for d in getattr(n, "decorator_list", ()))]) - 1
        for n in tree.body:
            own = "\n".join(lines[first(n):n.end_lineno])
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                head += [] if own in head else [own]
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef)) and (n.name == name or n.name not in names):         # not what others were to write
                if n.name == name or helpers.setdefault(n.name, own) is own:
                    body.append(own)
            elif isinstance(n, ast.Assign) and own not in body:
                body.append(own)
    return "\n".join(head) + "\n\n" + "\n\n\n".join(body) + "\n\n\nif __name__ == \"__main__\":\n    main()\n"


COMPARE = r'''
import contextlib, copy, io
import numpy as np
import pandas as pd

def short(v, most=420):
    if isinstance(v, (float, np.floating)):
        return f"{v:.8g}"
    if isinstance(v, np.ndarray):
        f = v.ravel()
        return f"array {'x'.join(map(str, v.shape))}: " + ", ".join(short(x) for x in f[:6]) + (f", …, {short(f[-1])}" if f.size > 6 else "")
    if isinstance(v, pd.DataFrame):
        return f"table with {len(v)} rows, first row " + short(v.iloc[0].to_dict() if len(v) else {})
    if isinstance(v, pd.Series):
        return short(v.to_dict())
    if isinstance(v, dict):
        return ("{" + ", ".join(f"{k}: {short(x, 90)}" for k, x in list(v.items())[:14]) + "}")[:most]
    if isinstance(v, (list, tuple)):
        return ("(" + ", ".join(short(x, 90) for x in v[:8]) + (", …" if len(v) > 8 else "") + ")")[:most]
    return str(v)[:most]

def same(a, b, near=1e-3):
    if isinstance(a, (pd.DataFrame, pd.Series)) and type(a) is type(b):
        return a.shape == b.shape and (isinstance(a, pd.Series) or list(a.columns) == list(b.columns)) and same(a.to_numpy(), b.to_numpy(), near)
    if isinstance(a, dict) and isinstance(b, dict):         # what only one of them gives as well is no contradiction
        both = a.keys() & b.keys()
        return (bool(both) or not a and not b) and all(same(a[k], b[k], near) for k in both)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, y, near) for x, y in zip(a, b))
    try:
        x, y = np.asarray(a), np.asarray(b)
        if x.dtype.kind in "iufbc" and y.dtype.kind in "iufbc":
            return x.shape == y.shape and bool(np.allclose(x, y, rtol=near, atol=near * (1e-9 + float(np.nanmax(np.abs(x))) if x.size else 1e-9), equal_nan=True))
        return x.shape == y.shape and bool(np.all(x == y))
    except Exception:
        return str(a) == str(b)

def tried(f, args):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return True, f(*copy.deepcopy(args[0]), **copy.deepcopy(args[1]))
    except Exception as e:
        return False, f"{type(e).__name__}: {str(e)[:200]}"

seen = []

def watch(f):
    def g(*a, **k):
        if len(seen) < 60:
            seen.append(copy.deepcopy((a, k)))
        return f(*a, **k)
    return g

one = {"__name__": "one"}
exec(compile(before + "\n\n" + first, "one", "exec"), one)
two = {**one}
exec(compile(second, "two", "exec"), two)
plain, other = one[name], two[name]
one[name] = watch(plain)
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(trial, "trial", "exec"), one)
answer = None
for args in seen:
    a, b = tried(plain, args), tried(other, args)
    if a[0] != b[0] or a[0] and not same(a[1], b[1]):
        answer = {"input": short(args[0]) + (short(args[1]) if args[1] else ""), "one": short(a[1]), "two": short(b[1])}
        break
'''


def compared(folder, before, first, second, name):
    """Where the functions of two people do not give the same, for the values with which the first one was tried out: {"input", "one", "two"}, or None."""
    out = P.run(COMPARE, seconds=2 * TRY, memory=ROOM, folder=folder, given={"before": "\n\n".join(before), "first": first["source"], "second": second, "trial": first["trial"], "name": name})
    return out.get("value") if out["ok"] else None


def decided(model, r, plan, made, p, one, two, stop):
    """What two people have written differently, held against the request once more, with more thought."""
    first, second, seen_ = one["source"], two["source"], two["differ"]
    said = put(r, DECIDE.format(name=p["name"], piece=piece(p), rules=ruled(made, p), call=taken(first, p["name"]), input=seen_["input"], one=first, two=second, result_one=seen_["one"], result_two=seen_["two"]),
               goals(plan), T.tag("program", drawn(made)), *cited(one["passages"]))
    reply = model.say(said, None, DOUBT + 1500, 0.2, stop, SPEECH, think=DOUBT, until="\n```\n") + "\n```"
    source = T.code_in(reply)
    if P.vet(source, True) or taken(source, p["name"]) != taken(first, p["name"]):
        return {"source": first, "why": "", "sources": one["sources"]}
    return {"source": parted(source)[0], "why": T.brief(re.split(r"```", reply)[0].strip(), 400), "sources": leaned(source, one["passages"], r)}


def looked_over(source, r):
    """What can be seen in a program without running it: (names that are never given a value, signs that something was left open or made up)."""
    tree, told = ast.parse(source), checker.Checker(ast.parse(source)).messages
    lost = [f"{m.message_args[0]} (line {m.lineno})" for m in told if isinstance(m, messages.UndefinedName)]
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    idle = [t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name) and t.id not in used and not t.id.startswith("_")]
    idle += [m.message_args[0] for m in told if isinstance(m, messages.UnusedVariable)]
    held = {x for name, what, _ in r.get("files") or () for x in re.findall(r"-?\d+\.?\d*(?:e[-+]?\d+)?", what) if len(x.replace(".", "").strip("-0")) >= (3 if "." in x else 5)} - set(re.findall(r"-?\d+\.?\d*(?:e[-+]?\d+)?", r["text"]))
    copied = sorted({repr(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool) and (repr(n.value) in held or f"{n.value:g}" in held)})
    copied = [next((f"{x} (it is {m[1].strip()} in {name})" for name, what, _ in r["files"] if (m := re.search(rf"(?m)^\s*([^:\n]{{1,60}}):.*(?<![\d.]){re.escape(x)}(?![\d.])", what))), x) for x in copied]
    open_ = [f"line {i}: {line.strip()[:120]}" for i, line in enumerate(source.split("\n"), 1) if re.search(LEFT_OPEN, line, re.I)]
    return lost, [*([f"These values are set but never used: {', '.join(dict.fromkeys(idle))}."] if idle else []), *([f"These numbers stand in the data and are copied into the program instead of being read: {', '.join(copied[:8])}."] if copied else []), *([f"Something was left open. {'; '.join(open_[:3])}"] if open_ else [])]


BETWEEN, SPLIT = "\n\n\n", "\x1e"         # what stands between two pieces, and what is printed there


def run(folder, pieces, name, r, seconds=RUN):
    """Run the pieces as one program in a clean folder. "last": what the last piece printed."""
    source = BETWEEN.join(pieces)
    fault = P.vet(source, True)
    lost, signs = ([], []) if fault else looked_over(source, r)
    if lost:                                        # all of them at once, instead of one with every run
        return {"ok": False, "error": f"These names are never given a value: {', '.join(lost)}", "out": "", "last": "", "signs": signs, "program": source}
    kept = Path(folder) / "work" / name
    if Path(folder, "work").exists():               # no result is left over from an earlier run
        shutil.rmtree(Path(folder, "work"))
    kept.parent.mkdir(parents=True)
    kept.write_text(source, encoding="utf-8")
    out = P.run(f"\nprint({SPLIT!r})\n\n".join(pieces), seconds=seconds, memory=ROOM, folder=folder, name=name)        # as many lines as BETWEEN, so that every line keeps its number
    parts = out["out"].split(SPLIT + "\n")
    return {"ok": out["ok"], "error": out.get("error"), "out": "".join(parts), "last": parts[-1] if out["ok"] or len(parts) == len(pieces) else "", "signs": signs, "program": source}


def write(model, r, plan, folder, lessons, talk, stop, left, change=None, found=(), draft=None, note=lambda *_: None):
    """Write the program, run it, look at what comes back, and change it until it is right. draft: (method, program), if it is there already. talk: the dialogue with whoever writes it, which goes on from step to step."""
    libraries, seconds, name = ", ".join(m for m in USUAL if m in P.WITH_FILES), int(min(RUN, max(20, left() / 4))), called(r["text"])
    pieces, out, method, slips = [change["program"]] if change else [], None, "", []               # pieces: the program as it last ran through
    broken, wrong, looked, count = None, 0, set(), 0                    # the pieces that stopped last, what was new in them and why they stopped, how often in a row, what was pointed out already
    if not talk:
        talk += put(r, WRITE.format(seconds=seconds, libraries=libraries), goals(plan), T.findings(found), T.taught(lessons))
    say = lambda text: talk.append({"role": "user", "content": text})
    if change:
        if sum(len(m["content"]) for m in talk) > LONGEST or len(talk) < 3:
            talk[:] = [*talk[:2], {"role": "assistant", "content": f"```python\n{change['program']}\n```"}]
        say(BETTER.format(faults="\n".join(f"- {x}" for x in change["faults"]) or "- There is nothing wrong with the form.", change=f"What they would change: {change['change']}\n" if change["change"] else ""))
    for turn in range(REPAIRS if change else PIECES):
        if sum(len(m["content"]) for m in talk) > LONGEST:                              # the dialogue has grown too long to be read again and again: it goes on from where things stand
            talk[2:-1] = [{"role": "assistant", "content": f"{method}\n\nThe program so far:\n```python\n{BETWEEN.join(broken[0] if broken else pieces)}\n```"}]
        thought = OUTSET if len(talk) <= 2 else NEXT
        reply = f"{draft[0]}\n\n```python\n{draft[1]}\n```" if draft and len(talk) <= 2 else model.say(talk, None, thought + 3200, 0.2 if wrong < 3 else 0.6, stop, SPEECH, seed=turn, think=thought, until="\n```\n")       # one piece, and not the next ones as well, which could only be guessed
        reply = f"{reply}\n```" if reply.count("```") % 2 else str(reply)
        talk.append({"role": "assistant", "content": reply})
        if stop.is_set():
            raise Cut("no longer needed")
        words, found_pieces = re.split(r"```", reply)[0].strip(), T.blocks(reply)
        method = method or T.brief(words, 900)
        note(reply)
        if not found_pieces:
            missing = lacking(folder, plan) if out and out["ok"] else [out["error"] if out else "There is no program yet."]
            if "FINISHED" not in reply.upper():
                say(NOTHING)
            elif missing and "missing" not in looked:
                looked |= {"missing"} if turn > PIECES - 4 else set()
                say(UNDONE.format(what=" ".join(f"{x}." for x in missing)))
            elif out["signs"] and "signs" not in looked:
                looked.add("signs")
                say(ONCE.format(what=" ".join(out["signs"])))
            else:
                break
            continue
        new, count = T.code_in(reply), count + 1
        ways, now, tries = [placed(broken[0] if broken else pieces, new), *([placed(pieces, new), [*pieces, new]] if pieces else [])], None, None
        for way in dict.fromkeys(map(tuple, ways)):                     # what it writes anew belongs where the old one stood. If that does not work, it comes last, as in a notebook
            got = run(folder, way, name, r, seconds)
            if stop.is_set():
                raise Cut("no longer needed")
            if now is None or got["ok"]:
                now, tries = got, way
            if got["ok"]:
                break
        printed = T.shown(now["last"].strip(), 1500)
        if now["ok"]:
            if broken and (put_right := changed(BETWEEN.join(broken[0]), BETWEEN.join(tries))):
                slips.append((broken[1], *put_right))
            pieces, out, broken, wrong = list(tries), now, None, 0
            missing = lacking(folder, plan)
            say(WENT.format(printed=printed or "nothing", state=f"Still to be done: {'; '.join(missing[:6])}.\n" if missing else "Every file is there in the form that was asked for.\n"))
        else:
            broken, wrong, out = (list(tries), now["error"]), wrong + 1, out or now
            printed = f"Before that it printed:\n{printed}\n" if printed else ""
            say(SLOW.format(seconds=seconds, printed=printed) if re.match(r"It (?:was stopped|did not finish|ran out)", now["error"] or "") else BROKEN.format(error=now["error"], printed=printed))
        if wrong > MENDS or left() < CLOSING + 30:
            break
    if not pieces:
        return {**(out or {"ok": False, "error": "There was no program in the replies.", "out": "", "signs": [], "program": ""}), "method": method, "attempts": count, "slips": slips, "room": Path(folder).name}
    if broken or not out:                           # what is handed over is what ran last
        out = run(folder, pieces, name, r, seconds)
    return {**out, **({"lacking": lacking(folder, plan), "results": seen(folder, ".", (name,))} if out["ok"] else {}), "method": method, "attempts": count, "slips": slips, "room": Path(folder).name}


def changed(old, new, most=3):
    """The lines that a small change took out and put in, or None if it was a large one."""
    a, b = ([x.strip() for x in s.split("\n") if x.strip()] for s in (old, new))
    edits = [(a[i:j], b[k:m]) for what, i, j, k, m in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if what != "equal"]
    was, now = [x for e in edits for x in e[0]], [x for e in edits for x in e[1]]
    return ("; ".join(was)[:300], "; ".join(now)[:300]) if was and now and len(was) <= most and len(now) <= 2 * most else None


def judged(out):
    """What speaks against a version of the work, in the order of its weight: it does not run, or files are missing or malformed."""
    return (not out["ok"], len(out.get("lacking") or ()))


def review(model, r, plan, out, tried, stop, before=None):
    """What somebody finds who did not write the program. tried: changes that did not help. before: the version from which this one was made."""
    material = [goals(plan), T.tag("program", T.shown(out["program"], 14000)), "\n".join(f"Seen in the program: {x}" for x in out.get("signs") or ()), T.tag("printed", T.shown(out["out"].strip(), 3000) or "nothing"), T.tag("results", told(out["results"], 5000)), f"What is wrong with the form: {'; '.join(out['lacking'])}" if out["lacking"] else "", "These changes were tried and did not help:\n" + "\n".join(f"- {x}" for x in tried) if tried else ""]
    if before:
        lines = [x for x in unified_diff(before["program"].split("\n"), out["program"].split("\n"), lineterm="", n=1) if not x.startswith(("---", "+++", "@@"))]
        material += [T.tag("change", T.shown("\n".join(lines), 4000)), T.tag("before", T.shown(before["out"].strip(), 1500) + "\n" + told(before["results"], 2500))]
    return opinion(model.say(put(r, REVIEW.format(helped=HELPED if before else ""), *material), None, CARE + 900, 0.2, stop, SPEECH, think=CARE))


def opinion(said):
    """The parts of what a reader says."""
    parts = dict(re.findall(r"(?ms)^[\s*#]*(FAULTS|BETTER|VERDICT|SOUND|HELPED)[\s*]*:[\s*]*(.*?)(?=^[\s*#]*(?:FAULTS|BETTER|VERDICT|SOUND|HELPED)[\s*]*:|\Z)", said))
    none = lambda x: re.fullmatch(r"[\s\"'*.-]*(?:none|no|nothing)?[\s\"'*.]*", x, re.I)
    faults = [" ".join(x.split())[:500] for x in re.split(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+", parts.get("FAULTS", "")) if not none(x)][:8]
    change = " ".join(parts.get("BETTER", "").split())
    return {"faults": faults, "change": "" if none(change) else change[:600], "verdict": " ".join(parts.get("VERDICT", "").split())[:400] or " ".join(said.split())[:400], "sound": bool(re.match(r"\W*yes\b", parts.get("SOUND", ""), re.I)) and not faults, "worse": bool(re.match(r"\W*no\b", parts.get("HELPED", ""), re.I))}


def report(model, r, plan, out, doubts, stop):
    """What the person is told."""
    material = [T.tag("method", out.get("method") or ""), T.tag("printed", T.shown(out["out"].strip(), 3000) or "nothing"), T.tag("results", told(out["results"], 4000)), T.tag("doubts", "\n".join(f"- {d}" for d in doubts)) if doubts else ""]
    return model.say(put(r, REPORT, *material), None, 500, 0.3, stop, SPEECH)


# ---------------------------------------------------------------- the piece of work in the hands of the controller

CLOSING, LATE = 150.0, 8.0          # seconds before the time is up from which on the account is written, and from which on everything is handed over as it stands
FIRST, SECOND, LAST = 0, 1, 2       # who wrote a function: the first person, the second one, or whoever decided between them
FRESH, TRIES = 2, 2                 # times a program is begun afresh that will not run at all, and changes tried on one version before it is left as it is
DIDNT = {"failed": "it did not run", "worse": "the results were better before", "nothing": "nothing was changed"}
OWN = re.compile(r"numpy|scipy|pandas|matplotlib|sympy|sklearn|networkx|has no attribute|unexpected keyword|cannot import|is not available|positional argument")


class Projects:
    """The steps of a piece of work, proposed one by one from what the shared state holds. The best version so far always lies ready in the folder."""

    def __init__(self, thinking):
        self.thinking, self.state, self.mind, self.talks = thinking, thinking.state, thinking.mind, {}

    # ---- the folder of a request

    def folder(self, rid):
        return self.state.root / "work" / rid

    def lay_out(self, rid, files):
        for name, body in files:
            path = self.folder(rid) / "data" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)

    def handed(self, r):
        """The files that were made for a request, once it is answered."""
        work = self.folder(r["id"]) / "work"
        if r["answer"] is None or not work.is_dir():
            return []
        return [{"name": p.relative_to(work).as_posix(), "bytes": p.stat().st_size} for p in sorted(work.rglob("*")) if p.is_file() and not p.is_symlink() and p.relative_to(work).parts[0] != "data"]

    def piece(self, rid, name):
        work = (self.folder(rid) / "work").resolve()
        path = (work / name).resolve()
        return path if path.is_file() and work in path.parents else None

    def room(self, rid):
        """An empty room for the next version, with the data in reach."""
        rooms = self.folder(rid) / "versions"
        rooms.mkdir(parents=True, exist_ok=True)
        room = rooms / f"{len(list(rooms.iterdir())) + 1}"
        (room / "work").mkdir(parents=True)
        (room / "data").symlink_to(Path("..", "..", "data"), target_is_directory=True)
        return room

    def lay_ready(self, rid, version):
        """The files of this version are the ones that would be handed over now."""
        work, made = self.folder(rid) / "work", self.folder(rid) / "versions" / version["body"]["room"] / "work"
        if work.exists():
            shutil.rmtree(work)
        shutil.copytree(made, work, ignore=lambda at, names: {"data"} & set(names) if Path(at) == made else set())

    # ---- what could be done next

    def steps(self, r, model):
        t, rid, meaning, need, trail = self.thinking, r["id"], r["meaning"] or {}, r["need"] or {}, self.thinking.trail(r["id"])
        mine = [w for w in self.mind.running.values() if w.subject == rid and not w.over]
        doing, folder = {w.action for w in mine}, self.folder(rid)
        left = lambda: (self.mind._request(rid)["deadline"] or 0) - time() if need.get("within") else 1e9
        survey = next((f for f in trail if f["way"] == "survey"), None)
        versions = [f for f in trail if f["way"] == "version"]
        best = self.best(versions)
        if left() < CLOSING:
            for w in mine:
                w.over |= w.action != "report"
            told = next((f for f in reversed(trail) if best and f["way"] == "draft" and f["body"].get("of") == best["id"]), None)
            if best and told is None and left() > LATE:
                if "report" not in doing:
                    yield self.reporting(r, best, trail, model)
                return
            yield t.work("deliver", r, None, lambda _: self.deliver(rid, best, told and told["answer"]), 0.05, worth=4.0, chance=0.99)
            return
        if survey is None:
            if not doing:
                yield t.work("survey", r, lambda stop: seen(folder), lambda out: self.surveyed(rid, out), 3.0, worth=4.0, chance=0.99)
            return
        r["files"] = survey["body"]["files"]
        if "deliver" not in need:
            if not doing:
                yield t.work("understand", r, lambda stop: plan(model, r, t.lessons(r), stop), lambda out: self.planned(rid, out), stage="work", worth=4.0)
            return
        goal = {k: need.get(k) or [] for k in ("deliver", "rules")}
        looks = list(t.planned(r, meaning, need, trail, mine, model))
        yield from looks
        if looks or doing:                          # one after the other, since the language model writes two things at once more slowly than one after the other
            return
        if need.get("again") and versions:          # the person says that it is wrong, and that weighs more than any test
            last = best or versions[-1]
            yield self.writing(r, goal, trail, model, left, last, [f"The person says: {x}" for x in (need.get("remarks") or ())[-2:]] or ["The person says that these results are wrong."], "")
        elif best is None:
            if len(versions) < FRESH:
                yield self.drafting(r, goal, trail, model, left) if goal["deliver"] and not versions else self.writing(r, goal, trail, model, left)
            else:
                yield t.work("deliver", r, None, lambda _: self.deliver(rid, None, None), 0.05, worth=4.0, chance=0.9)
        else:
            tried = [v for v in versions if v["body"].get("from") == best["id"]]
            seen_by = next((f for f in reversed(trail) if f["way"] == "check" and f["body"]["of"] == best["id"]), None)
            over = len(versions) > CHANGES or len(tried) >= TRIES or bool(tried and tried[-1]["status"] == "nothing")          # nothing: whoever writes it does not see the fault, and that is told
            if seen_by is None and left() > 2 * CLOSING or not over and tried and tried[-1]["seq"] > seen_by["seq"]:
                before = [f"{v['body'].get('change') or 'something else'}: {DIDNT.get(v['status'], 'files were missing')}" for v in tried]
                start = next((v["body"] for v in versions if v["id"] == best["body"].get("from")), None)
                yield t.work("check", r, lambda stop: review(model, r, goal, best["body"], before, stop, start), lambda out: self.reviewed(rid, best, out), stage="work", worth=2.0)
                return
            faults = self.faults(best, seen_by)
            if over or not faults or left() < 2 * CLOSING:
                told = next((f for f in reversed(trail) if f["way"] == "draft" and f["body"].get("of") == best["id"]), None)
                yield t.work("deliver", r, None, lambda _: self.deliver(rid, best, told["answer"]), 0.05, worth=4.0, chance=0.99) if told else self.reporting(r, best, trail, model)
            else:
                yield self.writing(r, goal, trail, model, left, best, faults, seen_by["body"]["change"])

    @staticmethod
    def best(versions):
        """The version that runs and is complete. Of equals, the latest."""
        return min((v for v in versions if v["status"] == "found"), key=lambda v: (*judged(v["body"]), -v["seq"]), default=None)

    @staticmethod
    def faults(version, seen_by):
        """What is known to be wrong with a version, the measured things first."""
        return [*version["body"]["lacking"], *((seen_by["body"]["faults"] or ([] if seen_by["body"].get("sound") else [seen_by["body"]["verdict"]])) if seen_by else ())]

    def drafting(self, r, goal, trail, model, left):
        """The next step towards a first version: the work is taken apart, and every function is written, tried out on real values, written again by somebody else, and settled before the next one begins."""
        t, rid, need = self.thinking, r["id"], r["need"] or {}
        plotted = next((f for f in reversed(trail) if f["way"] == "outline"), None)
        if plotted is None:
            return t.work("take apart", r, lambda stop: outline(model, r, goal, t.found(trail)[0], t.lessons(r), stop), lambda out: self.outlined(rid, out), worth=4.0, gone=("outline", None, None))
        if not plotted["body"].get("parts"):        # it could not be taken apart, so it is written in one piece
            return self.writing(r, goal, trail, model, left)
        made, written = plotted["body"], {}
        for f in trail:
            if f["way"] == "part":
                written.setdefault(f["what"], {})[f["body"]["turn"]] = f["body"]
        libraries, seconds = ", ".join(m for m in USUAL if m in P.WITH_FILES), int(min(RUN, max(20, left() / 4)))
        used, before = (need.get("within") or 0) - left(), []
        for p in made["parts"]:                     # each one is settled before the next one is written
            name, held = p["name"], written.get(p["name"], {})
            if FIRST not in held or SECOND not in held and name != "main" and exact(made, p) and held[FIRST]["trial"] and left() > used + 3 * CLOSING:        # the second writing is left out if there is no time for it
                turn, lessons = SECOND if FIRST in held else FIRST, [*t.lessons(r), *self.practice()]
                return t.work("write part", r, lambda stop: part(model, r, goal, made, p, before, held.get(FIRST), self.room(rid), lessons, stop, seconds, libraries), lambda out: self.wrote(rid, made, p, turn, out), stage="main" if name == "main" else str(turn), worth=4.0)
            if (held.get(SECOND) or {}).get("differ") and LAST not in held:
                return t.work("decide", r, lambda stop: decided(model, r, goal, made, p, held[FIRST], held[SECOND], stop), lambda out: self.wrote(rid, made, p, LAST, out), worth=4.0)
            before.append((held.get(LAST) or held[FIRST])["source"])
        return self.writing(r, goal, trail, model, left, draft=(made["method"], assembled(made, dict(zip((p["name"] for p in made["parts"]), before)))))

    def writing(self, r, goal, trail, model, left, start=None, faults=(), change="", draft=None):
        """The program for the whole work, from nothing, from the parts that were written, or as a change to a version that runs."""
        t, rid = self.thinking, r["id"]
        if start is None:
            self.talks.pop(rid, None)
        talk, found = self.talks.setdefault(rid, []), t.found(trail)[0]
        order = {"program": start["body"]["program"], "faults": list(faults), "change": change} if start else None
        before = [f"An earlier attempt did not work: {v['body'].get('method')}\nIt ended with: {v['body'].get('error')}\nChoose a simpler way." for v in trail if v["way"] == "version" and v["status"] != "found"][-1:] if start is None else []
        return t.work("carry out", r, lambda stop: write(model, r, goal, self.room(rid), [*t.lessons(r), *self.practice(), *before], talk, stop, left, order, found, draft), lambda out: self.carried(rid, out, start, change),
                      stage="change" if start else "draft" if draft else "", worth=4.0, gone=("version", None, None))

    def reporting(self, r, best, trail, model):
        goal, seen_by = {k: (r["need"] or {}).get(k) or [] for k in ("deliver", "rules")}, next((f for f in reversed(trail) if f["way"] == "check" and f["body"]["of"] == best["id"]), None)
        r.setdefault("files", next((f["body"]["files"] for f in trail if f["way"] == "survey"), []))
        return self.thinking.work("report", r, lambda stop: report(model, r, goal, best["body"], self.faults(best, seen_by), stop), lambda out: bool(self.thinking.note(r["id"], "draft", None, answer=out.strip(), body={"of": best["id"], "ground": "tried out", "from": [], "repeats": True})), worth=3.0)

    # ---- what came of it

    def outlined(self, rid, out, why=None):
        with self.state.together():
            missing = [f"{x['what'].rstrip('.')} ({n})" for n, x in (out.get("names") or {}).items() if x["comes"] in ("equation", "constant")]
            lacks = f"Knowledge that the request takes for granted: {', '.join(missing)}." if missing and not why else ""
            self.thinking.note(rid, "outline", f"{len(out['parts'])} functions: {', '.join(p['name'] for p in out['parts'])}", answer=why or f"{out['method']} {lacks}".strip(), body=out)
            if lacks:                               # named in the shared state, where the person sees it too
                change = self.mind._request(rid)["change"] or {}
                self.state.set("request", rid, change={**change, "missing": f"{change.get('missing') or ''} {lacks}".strip()})
        return True

    def wrote(self, rid, made, p, turn, out):
        if "split" in out:                          # it holds steps of its own, which have to come first
            i = [q["name"] for q in made["parts"]].index(p["name"])
            parts = [*made["parts"][:i], *out["split"], {**p, "whole": True}, *made["parts"][i + 1:]]
            self.outlined(rid, {**made, "parts": parts}, f"{p['name']} was too large to be checked at once. It gets {', '.join(q['name'] for q in out['split']) or 'no other function'} first.")
            return True
        said = out.get("why") or (None if turn != SECOND else "It gives something else than the first." if out["differ"] else "It gives the same as the first.")
        self.thinking.note(rid, "part", p["name"], step=turn, answer=said or out.get("printed") or None, body={**out, "turn": turn})
        return True

    def surveyed(self, rid, files):
        with self.state.together():
            self.thinking.note(rid, "survey", "the files", body={"files": files})
            for name, what, more in files[:8]:
                self.thinking.true(rid, f"{name}{f' and {len(more)} more like it' if more else ''}: {what}", "measuring the files")
        return True

    def planned(self, rid, out):
        """Write what the person means, needs and knows, what must change and how success will be judged into the shared state."""
        with self.state.together():
            if not self.thinking.going(rid):
                return False
            names = [d["file"] for d in out["deliver"]]
            self.state.amend("request", rid, "meaning", asks=out["asks"], purpose=out["purpose"], work=out["work"].strip().lower(), harm=out["harm"], one=False, follows=False)
            self.state.amend("request", rid, "need", result=f"{len(names)} files and an account of what was found" if names else "an account of what was found", format=None, deliver=out["deliver"], rules=out["rules"],
                             steps=[{"how": "look up", "what": x, "turn": 0} for x in out["look"] if x.strip() and self.thinking.places("look up") and self.helpful()], turn=0, measurable=False)
            self.state.set("request", rid, truth={**(self.mind._request(rid)["truth"] or {}), "still unknown": out["unknown"]}, change={"missing": " ".join(out["unknown"]) or "The work has to be done."},
                           success={"criteria": [*(f"{d['file']}: {d['holds']}" if d["holds"] else d["file"] for d in out["deliver"]), *out["rules"]] or ["It answers what was asked, and it is right."],
                                    "judged by": ["whether the program runs and every file is there in the form that was asked for", "two people writing each function apart from each other, and whether both give the same on your data", "a reader who did not write the program", "your report of what was right"]})
            self.thinking.note(rid, "understanding", out["asks"], body={"steps": [{"how": "look up", "what": x} for x in out["look"]]})
        return True

    def helpful(self):
        """Has looking things up mostly helped in such pieces of work? If not, it is left out."""
        rows = self.state.db.execute("SELECT status FROM finding WHERE way='look up' AND request IN (SELECT id FROM request WHERE need LIKE '%\"files\"%')").fetchall()
        return (sum(s == "found" for s, in rows) + 1.5) / (len(rows) + 3) >= 0.25

    def carried(self, rid, out, start, change):
        """A version is kept if it is no worse than the best before it. Otherwise that one is put back."""
        with self.state.together():
            if not self.thinking.going(rid):
                return False
            before = self.best([f for f in self.thinking.trail(rid) if f["way"] == "version"])
            self.learn(out.pop("slips", ()))
            vid = self.thinking.note(rid, "version", T.brief(change, 300) or None, status="failed" if not out["ok"] else "nothing" if start and out["program"] == start["body"]["program"] else "found", body={**{"lacking": []}, **out, "from": start and start["id"], "change": change, "ground": "tried out"})
            if (self.mind._request(rid)["need"] or {}).get("again"):
                self.state.amend("request", rid, "need", again=False)
                if out["ok"] and before:            # what the person has refused is no longer what others are measured against
                    self.state.set("finding", before["id"], status="refuted")
                    before = None
            best = self.best([f for f in self.thinking.trail(rid) if f["way"] == "version"])
            if best and best["id"] == vid:
                self.lay_ready(rid, best)
        return bool(best and best["id"] == vid)

    def reviewed(self, rid, version, out):
        faults = [x for x in out["faults"] if x.strip()]
        if out["worse"] and version["body"].get("from"):            # the one before it lies ready again
            with self.state.together():
                self.state.set("finding", version["id"], status="worse")
                if best := self.best([f for f in self.thinking.trail(rid) if f["way"] == "version"]):
                    self.lay_ready(rid, best)
        self.thinking.note(rid, "check", None, status="passed" if out["sound"] and not faults else "failed", answer=out["verdict"], body={**out, "of": version["id"], "faults": faults, "by": "a reader who did not write the program"})
        return True

    def learn(self, slips):
        """What a library no longer does as the writer thought, and what worked instead. It holds for every later program in this place."""
        held = self.state.memo("slips") or {}
        for error, was, now in slips:
            if OWN.search(error):
                mark = re.sub(r"\(line \d+.*", "", error).strip()[:200]
                held[mark] = {"was": was, "now": now, "n": held.get(mark, {}).get("n", 0) + 1}
        self.state.memo("slips", dict(list(held.items())[-60:]))

    def practice(self, most=5):
        rows = sorted((self.state.memo("slips") or {}).items(), key=lambda kv: -kv[1]["n"])[:most]
        return [f"In an earlier program here `{v['was']}` failed with {T.shown(k, 160)}. What worked: `{v['now']}`" for k, v in rows]

    def deliver(self, rid, best, said):
        """Hand over the files and the account of them, and say what they rest on."""
        trail = self.thinking.trail(rid)
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] not in ("open", "waiting"):
                return False
            need = request["need"] or {}
            if best is None:
                last = next((f for f in reversed(trail) if f["way"] == "version"), None)
                why = f"The program I wrote for this did not run: {last['body'].get('error')}" if last else "I had not finished a program for this when the time was up."
                if last:
                    self.lay_ready(rid, last)
                self.mind.answer(request, f"I could not do this in the time there was. {why}", {"standing": "thought out", "ground": "nothing", "method": "No program that EIC wrote ran through.", "sources": ["Project memory"], "result": None, "lines": [], "checked": None,
                                 "lessons": need.get("lessons") or [], "searched": [], "doubts": [why]}, 0.02, None, why)
                return True
            body, seen_by = best["body"], next((f for f in reversed(trail) if f["way"] == "check" and f["body"]["of"] == best["id"]), None)
            faults, sound = self.faults(best, seen_by), bool(seen_by and seen_by["body"]["sound"])
            again = [f["body"]["differ"] for f in trail if f["way"] == "part" and f["body"]["turn"] == SECOND]
            twice, unlike = bool(again), sum(bool(x) for x in again)
            pattern = " + ".join(["a program for the whole work", *(["written twice"] if twice else []), *(["a reader accepts it"] if sound else [])])
            parts = {f["what"]: f["body"] for f in trail if f["way"] == "part"}           # the latest of every function
            sources = [x for f in trail if f["way"] == "look up" and f["status"] == "found" for x in f["body"]["sources"]] + [x for b in parts.values() for x in b.get("sources") or ()]
            runs = sum(f["body"].get("attempts") or 0 for f in trail if f["way"] == "version")
            method = (f"I wrote a program, ran it on your files and mended or changed it {runs - 1} times. " if runs > 1 else "I wrote a program and ran it on your files. ") + (f"Every function was tried out on its own. {len(again)} that have to follow an exact rule were written twice, and {unlike or 'none'} of them did not give the same{' and had to be decided' if unlike else ''}. " if twice else "") + (f"A reader who did not write it says: {seen_by['body']['verdict']}" if seen_by else "")
            text = said or f"The files are ready, but there was no time to write an account of them. The program printed:\n{T.shown(body['out'].strip(), 2500)}"
            self.mind.answer(request, text, {"standing": "thought out", "ground": pattern, "method": method.strip(), "sources": list(dict.fromkeys(f"{x['title']} ({x['date']}) {x['url']}" for x in sources)) or ["Project memory"], "result": None, "lines": [],
                             "checked": {"by": "a reader who did not write the program", "passed": sound} if seen_by else None, "lessons": need.get("lessons") or [], "searched": [], "doubts": faults},
                             round(self.thinking.experience.usual(pattern, 0.2 + 0.15 * twice + 0.25 * sound), 3), None, "What is weak in it: " + " ".join(faults[:4]) if faults else None)
            self.talks.pop(rid, None)
        return True
