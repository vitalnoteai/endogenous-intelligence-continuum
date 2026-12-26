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
import inspect
import random
import re
import shutil
from difflib import SequenceMatcher, unified_diff
from itertools import zip_longest
from pathlib import Path
from time import time

from pyflakes import checker, messages

from . import cases as C, courses as K, formulas as F, paths as W, plans as L, program as P, sources as Q, tables as B, target as G, thoughts as T, units as U
from .model import Cut, Silent

FILE = r"(?<![\w/.])(?:\./)?((?:[\w-]+/)*[\w-]+\.(?:csv|tsv|json|npy|npz|png|svg|pdf|md|txt|html|xlsx|parquet))(?![\w/])"
KEPT = 7000                         # letters of what is known about the files that every step gets to see
PAGES = "\nimport pdfplumber\nanswer = []\nwith pdfplumber.open(path) as pdf:\n    for page in pdf.pages:\n        text = page.extract_text() or ''\n        try:\n            {}\n        except Exception:\n            pass\n        answer.append(text)\n"      # the program that reads a document page by page, and what it does with each page besides
RUN, ROOM = 400, 3_000_000_000      # seconds that one run may take, and bytes of memory
USUAL = ("numpy", "pandas", "scipy", "matplotlib", "sympy", "sklearn", "networkx")          # libraries that programs may use, as far as they are there
PLOT, PAUSE, DOUBT, NEXT, CARE = 900, 400, 900, 900, 2000       # word parts it may think before it takes the work apart, before the second person writes a function, where two people disagree, before every step that changes a program, and before it judges the work of another
OUTSET, AMPLE, ONWARD = 2500, 10000, 6000   # and before it writes a whole program by itself, what it may say in all when nobody directs it, and when it goes on with a program in which it had got lost
STRAY = 40                          # lines in a row inside a program that are mostly thoughts, after which whoever writes it is asked to decide
FREE, PARTS, ORDERED = "without any direction", "function by function", "to an order"
KNOWN = "what did the same work before"
BEGINNINGS = (FREE, PARTS, ORDERED)         # the ways to begin a piece of work. Which one comes first is settled by what they have measured, and until then by this order: what the language model does by itself comes before anything that EIC tells it
PIECES, REPAIRS = 18, 8             # replies in which a program is written, and in which it is changed
TRIALS, TRY = 7, 40                 # replies in which one function is written and tried out, and seconds that trying it out may take
TALK = 1800                         # letters after which whoever writes a function has to have come to the point
LARGEST, LARGEST_MAIN = 45, 70      # lines of a function that can still be checked at once
EXACT = re.compile(r"(?i)`[^`]*=[^`]*`|\$[^$]*=[^$]*\$|\b(?:must|should|do not|never|at least|at most|exactly|only)\b")         # statements that leave no choice
LEFT_OPEN = r"\b(?:placeholder|todo|fixme|dummy|stub|not implemented|for now|will be set|not used|hard-?coded|made up)\b"
SPEECH = 1200                       # seconds that the language model may take for one reply. Small machines write a long program slowly
MENDS, CHANGES = 5, 6               # times in a row that a piece may fail before the approach is given up, and improvements at most
STATED = 3                          # formulas from which on a request says itself how the work is done
GOOD, GAIN = 0.02, 0.99             # a reading that needs no further treatment, and how much lower one has to be to count as better
LONGEST = 24000                     # letters of a dialogue with whoever writes the program, before it begins afresh from the last version. The longer it is, the slower the model writes: four words a second in one of 34000, seven in one of 15000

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
parts: the functions of the program in the order in which they are needed, at most nine, the last one called main. For each one
  call: its name with the names of its parameters, such as f(a, b). Whatever stands in its formulas is a parameter, a constant that the request names, or worked out inside from these
  takes: what each parameter is, with its unit and whether it is a number, an array or a table, in at most thirty words
  gives: what it returns, in the same way. For main: the files that it writes
  does: what it works out, in at most thirty words
  rules: the numbers of all statements that it has to follow
Every formula and every rule of the request belongs to one of the functions. None is longer than thirty lines. Small formulas that are used together are one function, such as everything that follows from the same input. Every large step, such as solving, simulating, fitting or searching, is a function of its own that calls the smaller ones and works out no formula itself, so that main only reads the data, calls the others, prints the numbers that show whether the results are right, and writes every file.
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

# In a call a name cannot be copied, because it stands left of the equals sign, so whoever fills it in has to say what it stands for. On seven sets of formulas from different fields this explained 33 of 38 names and none of them wrongly. The straight question what a name stands for explained 25 and was wrong about 7.
CALL = """From the description of a calculation:
{lines}

```python
def {function}({arguments}):
    return {body}
```

These variables are there:
{options}

Call `{function}` once, with one of these variables for every argument. Constants of nature are there as constants.R, constants.G and so on. Reply in JSON: call: the whole call in one line, with every argument by its name."""

WHICH = """From the description of a calculation:
{lines}
In `{formula}`, which of these is `{name}`?
{options}
Reply in JSON: which: its number."""

HAVE = """Your part: say in which unit `{name}` stands in the files or in the request, going by its name, its values and what the request says of it.
Reply in JSON: unit: the unit alone, such as "kg m^-2 s^-1", or "" if it has none or nobody says it."""

# Asked about one name at a time, somebody looks at the numbers beside it. Asked about ten at once, they go by the name of the column.
NEED = """`{formula}`
{what}In which unit does the formula need `{name}`, going by the numbers that stand beside it? Reply in JSON: beside: the part of the formula where `{name}` stands with a number. unit: the unit."""

FULL = """Your part: say in full what each of these names in the request is, so that somebody who has not read the request knows exactly what would have to be measured:
{names}
Reply in JSON, with one entry for every name. what: the quantity by its full name, and of which thing, in three to nine words. unit: the unit in which it stands in the formulas or the files of the request, "" if it has none.
"""

RANGE = """Between which values do these quantities usually lie? Go by what has been measured or is known.
{quantities}
Reply in JSON, with one entry for every number: the smallest and the largest value that would not surprise an expert, in the unit given there."""

ALARM = "That is far beyond what is to be expected: {strange}. Something is wrong by a large factor: the program, a value that goes into it, or a unit in one of them. Find out which.\n"

WHERE = """A program has tried out what would bring this back to normal. Each of these changes would do it, alone:
{rows}
Which of these values cannot be right in the unit that is needed there? Change that one, and nothing only to make a number look usual.
"""

EARLIER = "If the fault lies in a function under <written>, reply with that whole function corrected, and nothing else.\n"

PLACES = """Your part: these statements of the request belong to no function yet, so nobody would follow them:
{over}
Reply in JSON: places: one entry for every one of them. statement: its number. function: the name of the function that works out what it is about.
"""

HOLES = """Your part: a program has held this plan against the request. This is what the plan does not do yet:
{holes}
Reply in JSON: parts: the functions that are missing for that, one to four, in the order in which they are needed. They can call the others and each other. A function that only has to be given more stands there once more, under its own name and with everything that it needs. All others stay as they are and are not repeated. For each one
  call: its name with the names of its parameters, such as f(a, b). Whatever stands in its formulas is a parameter, a constant that the request names, or worked out by a function that it calls
  takes: what each parameter is, with its unit and whether it is a number, an array or a table, in at most thirty words
  gives: what it returns, in the same way
  does: what it works out, and which of the other functions it calls for that, in at most thirty words
  rules: the numbers of all statements of the request that it has to follow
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
{alarm}{narrow}{hollow}Can these numbers be true? Write one short line for each kind of input and result: its size here, and the size that an expert would expect in this unit. If all of them fit, end with FINE. If not, name the cause, and reply with the whole corrected function, or with the corrected lines that try it out if the fault lies in these, in one ```python block."""

STOPPED = """It stopped: {error}
Find the cause. Reply with the whole corrected function if the fault lies in it, or else with the corrected lines that try it out, in one ```python block."""

AMISS = """That is not right yet: {fault}
Find the cause, and reply with the whole corrected function in one ```python block."""

UNLIKE = """A program has held this against the formulas of the request, with many different values. These do not give the same:
{pairs}
Hold them against each other term by term, and reply with the whole corrected function in one ```python block. If it has to be as you wrote it, say why in one sentence, and write it again as it is."""

TWICE = """`{name}` works out {formulas} already. Two versions of the same formula come apart sooner or later. Call `{name}` for it, and reply with the whole corrected function in one ```python block."""

HOLLOW = "Nothing has come out here: {what}. Find out why, unless it has to be so.\n"
NARROW = """A program has looked at what these cases cover. {what}What was never tried can hide a fault. Before you end with FINE, reply with other lines that try it out, so that they cover this too. Where the files hold no such value, take the size that an expert would expect.
"""

ORDER = "What the formulas of the request work out, and everything that each of them needs for it, read by a program. A function that works these out takes just that:"
RING = "These depend on each other in a circle, so they have to be solved together, by a function of its own that calls the ones that work them out:"

UNFAITHFUL = "A program has held this against the formulas of the request, with many different values. These do not give the same:\n{pairs}\n"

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

UNDIRECTED = """Reply with the complete {name} in one ```python block, and after it one sentence that says how it comes to its results. It is run once, alone, for at most {seconds} seconds."""

ASTRAY = "Whoever wrote the program got lost in thoughts inside it, twice, and did not get to its end."

TOGETHER = " Together with what was there before, where every case keeps its best result, it reads {reading:.4g}."

MIXED = ". Before this change it was {before:.4g}, so the program from before is put back. {moved} Every case keeps the better of its two results, and so nothing is lost: together they read {together:.4g}. Go on with the cases that have not responded"

HOW = """In one sentence of at most forty words: by which method does this program come to its results?"""

WENT = """It printed:
{printed}
{state}Look at these numbers. Can they be true, and is every rule of the request kept? If something has to change, reply with one sentence that names the cause, and with what changes in one ```python block: a function that you write anew takes the place of the old one, and everything is run again. If everything is done and right, reply with FINISHED and nothing else."""

BROKEN = """It stopped: {error}
{printed}Find the cause. Reply with every function that changes, each one whole, in one ```python block. What you leave out stays as it is."""

UNREADABLE = """Python cannot read that program: {error}
Write it once more, whole, in one ```python block, and close every bracket and every quote."""

SLOW = """It was stopped, because it did not finish within {seconds} seconds on one processor core.
{printed}{spent}Make it fast enough to finish well within that time. Reply with every function that changes, each one whole, in one ```python block. What you leave out stays as it is."""

UNDONE = """Not yet. {what}
Write what is still to be done in one ```python block. It is run after what is there already."""

ONCE = """Look at this once more before you finish: {what}
Write what has to change in one ```python block, or reply with FINISHED if it is right as it is."""

NOTHING = """There was no program in that reply. Reply with one ```python block, or with FINISHED if everything is done and right."""

BETTER = """The program ran through. Somebody who did not write it has looked at it and at the results:
{faults}
{change}Change it so that the results get better. Reply with one sentence that names the cause, and with every function that changes, each one whole, in one ```python block. What you leave out stays as it is, and everything is run again. When the results are right, reply with FINISHED and nothing else."""

READING = """Somebody else measures the results, so that it does not rest on anybody's opinion: {what} 0 would be perfect, and 1 is what a plain guess gets. Now it reads {reading:.4g}{before}.{worse}
"""

HIDDEN = " On average that is good, and the average hides those cases that have not responded. They are what is left to do."
STILL = " So {share:.0%} of the error of a plain guess is still in them."

NOTHING_CAME = ". That is the same as before this change, to the last digit, so nothing of what you changed reaches the results. The version from before is put back. Find out where it gets lost, or reply with FINISHED"

TAKEN = """A program has counted which ways yours takes while it runs:
{ways}
If one of them is not meant to be like that, begin there: whatever is changed before it stays without effect.
"""

WORSE = " So these results are no better than those of somebody who has not done the work at all. That comes from a mistake in the program and not from something that could be refined. Go through what you do for one single case, step by step and with its real numbers, and look for the step that does something else than you meant."

TITRATE = """There is time left, and the measure still reads {reading:.4g}.{worse} Find out what it suffers from most: look at where the results fit the data worst, and at what the method leaves out. Reply with one sentence that names it, and with every function that changes, each one whole, in one ```python block. If it reads worse then, the version from before is put back. Reply with FINISHED only if nothing more can be gained."""

OTHERWISE = """Somebody else has already done this work in this way: {method}
{reading}Do it by another method, one that rests on other assumptions or on another idea, so that the two can be held against each other."""

HANDED = """This program did the same work before with other data, and did it well there. With these data it stopped: {error}
Find out what is different here, and use what you can of it.
```python
{program}
```"""

ALREADY = """Somebody has already done this work in this way: {method}
It was measured: {what} 0 would be perfect, and 1 is what a plain guess gets. The results read {reading:.3g}. {cases}Every case keeps the better of its results, so yours count where those have not responded."""

PLAINLY = """The plainest way that came to mind has been tried out already, and its results read 1 on this scale, where 0 would be perfect: {what}
```python
{program}
```
Do better than that."""

SAME = "They say the same about: {same}. They say something else about: {differ}."

BESIDE = "The same work was also done by another method, and a program held the results of the two against each other. {said} Where they differ, at least one of them is wrong."

MEASURED = "A program has measured these results against the data and found nothing wrong with them, so leave the rest as it is. What it cannot see is {unseen}. Look only at that: how is it worked out, and does it mean what the request asks for?"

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

REPORT = """Your part: tell the person what came of their request, in at most 180 words and plain language. First the answer to their goal, with the main numbers and their units, and how good the results are by what was measured, if anything was. Then, in two or three sentences, how it was found: what the <program> really does, even where the <method> says something else. Then what is uncertain or weak. Only state what stands in the material above. No headings, no praise, and no list of the files, which they get separately.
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


def functions(r):
    """Does the request ask for functions that somebody else will call?"""
    return bool(re.search(r"(?m)^\s*def \w+\(", r["text"]))


def asked_to_measure(r, plan, found):
    return put(r, "\n".join(x for x in (G.MEASURE, G.CALLED if functions(r) else "") if x), goals(plan), T.findings(found))


def aimed(model, r, plan, found, room, stop, left, home, held=None):
    """How the results will be measured, settled before there are any, and tried out on a plain guess. That guess is the first version, as the usual treatment is what a new one has to be better than. home: gives the room for it.
    held: the measure by which the same work was judged before. It is taken again if it works with these data."""
    out = None
    if held:
        base, error = G.baseline(room(), held["source"], functions(r))
        out = {"source": held["source"], "what": held["what"], "base": base} if error is None else None
    out = out or G.proposed(model, asked_to_measure(r, plan, found), room, stop, functions(r), seconds=SPEECH)
    if "none" in out or functions(r) or not G.has(out["source"], "guess"):
        return out
    folder, name = home(), called(r["text"])
    first = run(folder, [G.plainly(out["source"])], name, r, int(min(RUN, max(20, left() / 4))))
    return {**out, "first": {**looked_at(first, r, plan, folder, name), "reading": 1.0, "method": "The plainest way that came to mind before anybody had begun with the work.", "attempts": 1, "room": folder.name, "plain": True}} if first["ok"] else out


def goals(plan):
    return "\n".join(["Files to hand over:", *(f"- {d['file']}{': ' + d['holds'] if d['holds'] else ''}{' (' + ', '.join(d['names']) + ')' if d['names'] else ''}" for d in plan["deliver"]), *(["Rules:", *(f"- {x}" for x in plan["rules"])] if plan["rules"] else [])])


def lacking(folder, plan):
    """Which files are missing or not in the form that was asked for."""
    out = P.run(LACKING, seconds=60, memory=ROOM, folder=folder, given={"deliver": plan["deliver"]})
    return [str(x) for x in out["value"]] if out["ok"] and isinstance(out.get("value"), list) else [f"The files could not be checked: {out.get('error')}"]


def readable(source):
    """What keeps Python from reading a program, or None."""
    try:
        ast.parse(source)
    except (SyntaxError, ValueError) as error:
        return f"{type(error).__name__}: {error}"


def placed(pieces, new):
    """The pieces of a program after one more reply. What it writes anew takes the place of the old, and what is new comes where it can be used. A piece that nobody can read is not kept, or nothing that comes after it would ever run."""
    pieces = [p for p in pieces if not readable(p)]
    if readable(new):
        return [*pieces, new]
    fresh, held = ast.parse(new), [ast.parse(p) for p in pieces]
    lines, defs = lambda text: [x.strip() for x in text.split("\n") if x.strip()], (ast.FunctionDef, ast.ClassDef)
    made = lambda tree: {n.name for n in tree.body if isinstance(n, defs)}
    acts = lambda n: isinstance(n, ast.If) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
    fixed = lambda n: n.targets[0].id if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and not any(isinstance(x, (ast.Name, ast.Call)) for x in ast.walk(n.value)) else None
    for i, tree in enumerate(held):                 # the whole of an earlier piece, written once more. One long function alone is not the whole of it, however many lines it has: without what calls it nothing would run
        if any(map(acts, tree.body)) and not any(map(acts, fresh.body)):
            continue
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


def clauses(line):
    """A line in its sentences, and those that hold two orders with a semicolon between them in both, or one of the two would end up with the wrong function."""
    out, start = [], 0
    for m in re.finditer(r"(?<=[.;])\s+(?=[A-Z`(])|(?<=;)\s+(?=[a-z])", line):
        if line.count("`", 0, m.start()) % 2 == 0 and line.count("(", 0, m.start()) <= line.count(")", 0, m.start()):
            out.append(line[start:m.start()])
            start = m.end()
    return [*out, line[start:]]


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
        for x in clauses(line.strip()):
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
    return {"type": "array", "minItems": 1, "maxItems": most, "items": T.shape(call=line(320), takes=line(400), gives=line(260), does=line(240), rules={"type": "array", "maxItems": 14, "items": {"type": "integer"}})}


MATHS = frozenset("exp log ln log10 log2 sqrt sin cos tan arcsin arccos arctan asin acos atan atan2 sinh cosh tanh abs min max sum mean median std var prod int float round floor ceil sign det tr diag argmin argmax clip where pi np math and or not if else for in is of the dt dx dy dz".split())


def fields(files):
    """The columns and parameters of the files, by their names."""
    return [n for n in dict.fromkeys(n.strip() for _, what, _ in files for n in re.findall(r"(?m)^\s+([A-Za-z_][^:\n]{0,40}): ", what)) if n != "first row"][:60]


def values(files):
    """{column or parameter: what the files say about it}, where that is a word and not a number."""
    return {n.strip(): x.strip() for _, what, _ in files for n, x in re.findall(r"(?m)^\s+([A-Za-z_][^:\n]{0,40}): (.*)$", what) if n.strip() in fields(files) and not re.match(r"(?:from |all |array |\d+ numbers|[-+]?\d)", x.strip())}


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


def stated(text):
    """Does the request say itself how things are worked out? Then the work is taken apart, and a program can hold every part against these formulas. Without them nothing could be held against the parts, and a whole program shows sooner whether a method works."""
    return sum(name is not None and not isinstance(tree, ast.Name) for name, _, tree in F.read(text)) >= STATED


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


def unused(columns, written):
    """The columns and parameters that stand in no formula under their own name, or the beginning of it."""
    used = {n for f in written for n in re.findall(r"[A-Za-z_]\w*", f)}
    return [c for c in columns if not any(F.stands_for(c, n) for n in used)]


def called_with(model, text, names, columns, worked, written, bare, stop):
    """What names stand for, going by calls: every formula becomes a function that somebody calls with what is there, twice each, and a program reads off what was put in: {name: a column, a parameter, a result, or a formula whose result has no name}. What was not replaced or came out in two ways is weighed name by name afterwards, by how strongly the model leans to one answer. What stays open is not among them."""
    given, votes, own = {f"result_{i}": f for i, f in enumerate(bare, 1)}, {}, {F.instead(f, {}): f for f in bare}
    holds = lambda f: list(dict.fromkeys(x for x in statements(text)[1].values() if f in x))
    lines = list(dict.fromkeys(x for f in written for x in holds(f)))
    before = {k: " ".join(next((x.split(f"`{f}`")[0].split()[-5:] for x in holds(f) if f"`{f}`" in x), [])) for k, f in given.items()}
    made = lambda f: m[1] if (m := re.match(r"\s*(\w+)\s*(?:\([^()]*\))?\s*=(?!=)", f)) else ""
    there = lambda f: {**{x: f"{x}, in the files" for x in columns}, **{x: f"{x}, worked out by a formula" for x in worked if x != made(f)}, **{k: f"{k}, which is {before[k]} `{x}`" for k, x in given.items() if x != f}}
    needs = {f: [n for n in F.rests(f) if not re.search(rf"(?<!\w){re.escape(n)}\(", f)] for f in written}
    for f in [f for f in written if set(names) & set(needs[f])]:
        function, options = f"work_out_{made(f)}".rstrip("_"), list(there(f).values())
        for turn in range(2):
            order = random.Random(turn).sample(options, len(options)) if turn else options
            told = CALL.format(lines="\n".join(lines), function=function, arguments=", ".join(needs[f]), body=re.split(r"(?<![<>=!:])=(?!=)", f)[-1].strip().replace("^", "**"), options="\n".join(f"- {x}" for x in order))
            said = model.say([{"role": "user", "content": told}], T.shape(call={"type": "string", "maxLength": 60 * len(needs[f]) + 60}), 16 * len(needs[f]) + 60, 0.1, stop, SPEECH, seed=turn)["call"]
            passed = F.passed(needs[f], re.sub(r"(?<![\w.])(?:\w+\.)*constants\.(\w+)", r"constants_\1", said))
            for n, x in passed.items():
                votes.setdefault(n, set()).add(x)
            if f in bare and set(passed) == set(needs[f]):
                own[F.instead(f, passed)] = f          # somebody may write out what has no name
    out = {}
    for n in names:
        some = {given.get(x) or own.get(x) or x for x in votes.get(n, ()) if x != n}             # one thing under two names is one thing
        if len(some) == 1 and (x := some.pop()) and (x in columns or x in worked or x in bare or x.startswith("constants_") and U.constant(x[10:])):
            out[n] = x
    return out


def glossary(model, r, plan, stop, now=lambda words: None):
    """What the names in the formulas stand for that no formula explains: {name: {"what", "comes", "same"}}. What nobody has given is among them, and has to be found out.

    The formulas are called like functions first, with what is there. What stays open is read back in its order, and is not certain then, so it is said as well what no other name stands for yet."""
    if not (every := undefined(r)):
        return {}
    columns, worked, written = fields(r.get("files") or ()), list(dict.fromkeys(name for name, _ in formulas(r["text"])[0])), formulas_in(r["text"])
    rules, bare = statements(r["text"])[1].values(), [f for f in written if not re.search(r"(?<![<>=!])=(?!=)", f)]           # bare: what the request works out without giving it a name, like a sample without a label
    now("finding out what in your files every name in your formulas stands for")
    settled = lambda x: {"what": f"{c[0]}, {c[1]:.10g} {c[2]}, `scipy.constants.{x[10:]}`", "comes": "constant", "same": "none"} if x not in columns and x not in worked and x.startswith("constants_") and (c := U.constant(x[10:])) else \
        {"what": f"what `{x}` gives" if x in bare else "", "comes": "files" if x in columns else "formula", "same": "none" if x in bare else x}
    certain = {n: settled(x) for n, x in called_with(model, r["text"], every, columns, worked, written, bare, stop).items()}
    names = [n for n in every if n not in certain]
    out = {**certain, **(asked(model, r, plan, stop, now, names, certain, columns, worked, written, bare, rules) if names else {})}
    now("comparing the units of your files with those that the formulas need")
    out = {n: out[n] for n in every if n in out}
    for n, way in units(model, r, plan, out, written, stop).items():
        out[n]["turned"] = way
    return out


def natural(n, one, two):
    """Do both readings call this name a constant of nature, and is there anything to it? What cannot be placed is easily called a constant."""
    return one["comes"] == two["comes"] == "constant" and bool(U.constant(n) or all("constant" in x["what"].lower() for x in (one, two)))


def asked(model, r, plan, stop, now, names, certain, columns, worked, written, bare, rules):
    """What is said of the names that no call has explained: the formulas are read back, and then it is said name by name what is what. Only a constant, an equation and what wins a choice between what is really there is taken for certain."""
    stands, called = lambda n, text: re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text), lambda n: any(re.search(rf"(?<!\w){re.escape(n)}\(", f) for f in written)
    say = lambda part, form, most, heat, seed: model.say(put(r, part, goals(plan)), form, most, heat, stop, SPEECH, seed=seed)
    here = [f for f in written if any(stands(n, f) for n in names)][:16]
    now("reading your formulas back, one after the other")
    read = say(READ.format(formulas="\n".join(f"{i}. `{f}`" for i, f in enumerate(here, 1))), T.shape(**{str(i): {"type": "string", "maxLength": 420} for i in range(1, len(here) + 1)}), 150 * len(here), 0.1, 1)
    form = T.shape(**{n: T.shape(what={"type": "string", "maxLength": 60}, comes={"type": "string", "enum": [k for k in KINDS if k != "unclear"]}, same={"type": "string", "enum": list(dict.fromkeys([*columns, *worked, "none"]))}) for n in names})
    now("settling what every name in your formulas stands for")
    told = NAMES.format(names=", ".join(names), fields=", ".join(columns) or "none", worked=", ".join(worked) or "nothing", read="\n".join([*(f"- `{f}`: {read[str(i)]}" for i, f in enumerate(here, 1)), *([f"- Certain already: {'; '.join(f'{n} is {x['what'] or x['same']}' for n, x in certain.items())}"] if certain else [])]))
    one, two = say(told, form, 50 * len(names) + 100, 0.1, 0), say(told, form, 50 * len(names) + 100, 0.7, 7)
    counted = {n for _, _, tree in F.read(r["text"]) for n in F.names(tree)}           # with these something is worked out, so they are no mere words
    out = {n: {**one[n], "comes": "equation", "same": "none"} if called(n) else {**one[n], "same": "none"} if one[n]["comes"] == two[n]["comes"] == "equation" or one[n]["comes"] == two[n]["comes"] == "word" and n not in counted or natural(n, one[n], two[n]) else {**one[n], "comes": "files"} if one[n]["same"] == two[n]["same"] in columns and any(all(w in T.norm(x[n]["what"]) for x in (one, two)) for w in T.norm(one[n]["same"].replace("_", " ")).split() if len(w) > 3) else either(one[n], two[n]) for n in names}           # a column counts if its own name stands in what they both say of it
    claims = {n: x["same"] for n, x in {**certain, **out}.items() if x["same"] != "none"}
    for n in names:                                 # two names in one formula are never the same thing, so one of them was misread
        if n in claims and any(claims[m] == claims[n] for f in written if stands(n, f) for m in claims if m != n and stands(m, f)):
            out[n] = either(one[n], two[n])
    votes, held = {}, {x["what"] for x in certain.values()} | {x["same"] for x in certain.values()}
    free = [f for f in bare if f"what `{f}` gives" not in held]
    for n in (n for n in names if out[n]["comes"] == "unclear"):          # the choice between what is really there is easier than an open question
        where = next(f for f in written if stands(n, f))
        lines = list(dict.fromkeys(x for f in [*bare, where] for x in rules if f in x))
        options = [*(f for f in free if not stands(n, f)), *dict.fromkeys(x["same"] for x in (one[n], two[n]) if x["same"] != "none" and not any(x_["same"] == x["same"] and stands(m, where) for m, x_ in certain.items()))]
        if options:
            words = [next((f"{' '.join(x.split(f'`{o}`')[0].split()[-5:])} `{o}`" for x in lines if f"`{o}`" in x), o) for o in options]
            told = WHICH.format(lines="\n".join(lines), formula=where, name=n, options="\n".join(f"{i}. {x}" for i, x in enumerate([*words, "something else"], 1)))
            votes[n] = [([*options, None])[model.say([{"role": "user", "content": told}], T.shape(which={"type": "integer", "enum": list(range(1, len(options) + 2))}), 20, 0.7 if turn else 0.1, stop, SPEECH, seed=turn)["which"] - 1] for turn in range(3)]
    for o in dict.fromkeys(o for some in votes.values() for o in some if o):
        first, *others = sorted(votes, key=lambda n: -votes[n].count(o))
        if votes[first].count(o) > 1 and not (others and votes[others[0]].count(o) == votes[first].count(o)):            # what two names claim belongs to neither
            out[first] = {"what": f"what `{o}` gives", "comes": "formula", "same": "none"} if o in bare else {**out[first], "comes": "formula" if o in worked else "files", "same": o}
    taken = {x["same"] for x in certain.values()} | set(columns) - set(unused(columns, written))
    for n in (n for n in names if out[n]["comes"] == "unclear"):          # what is known to be wrong about a name is not handed on: a constant that no table knows, or a column that has another name
        out[n]["what"] = " or ".join(dict.fromkeys(x["what"].strip(" ,.;") for x in (one[n], two[n]) if not (x["comes"] == "constant" and not natural(n, x, x) or x["same"] in taken)))
    held |= {x for y in out.values() for x in (y["what"], y["same"])}
    left = [*(f"`{c}`" for c in unused(columns, written) if c not in held), *(f"what `{f}` gives" for f in bare if f"what `{f}` gives" not in held)][:14]
    return {n: {**x, "what": x["what"].strip(), **({"left": left} if x["comes"] == "unclear" and left else {})} for n, x in out.items() if x["comes"] != "word"}


def units(model, r, plan, names, written, stop):
    """What stands in the files in another unit than the formulas need it, as a formula: {name: "Tc=t_air_K-273.15"}. A dose in milligrams that is drawn up as micrograms is the right drug and a thousandfold error.

    In which unit everything stands is read out of the request. What has to be turned is worked out by cancelling the units of every formula, and only what that leaves open is asked, twice."""
    held, out, have = {n: x["same"] for n, x in names.items() if x["same"] != "none"}, {}, {}
    if held:
        columns, handed = fields(r.get("files") or ()), [n for x in plan["deliver"] for n in x.get("names") or ()]            # of what is handed over the request says the unit, of what lies in between it follows from the formulas
        trees = [(name, tree) for name, _, tree in F.read(r["text"])]
        near = [x for x in trees if {*F.names(x[1]), x[0]} & set(held)]
        near += [x for x in trees if x not in near and x[0] in {n for _, tree in near for n in F.names(tree)}]
        every = dict.fromkeys(n for name, tree in near for n in (*filter(None, [name]), *F.names(tree)) if n not in names)
        stand = {n: c for n in every for c in [next((c for c in (*columns, *handed) if F.stands_for(c, n)), None)] if c}
        for s in list(dict.fromkeys([*held.values(), *stand.values()]))[:30]:             # one at a time. Asked for eight in one go, somebody leaves most of them empty
            have[s] = model.say(put(r, HAVE.format(name=s), goals(plan)), T.shape(unit={"type": "string", "maxLength": 30}), 40, 0.1, stop, SPEECH)["unit"]
        constants = {n: c[2] for n, x in names.items() if (m := re.search(r"`scipy\.constants\.(\w+)`", x["what"])) and (c := U.constant(m[1]))}
        settled = U.turning(trees, {**{n: have[s] for n, s in {**stand, **held}.items() if s in have}, **constants}, list(held))
        out = {n: U.formula(n, held[n], way) for n, way in settled.items() if way != (1.0, 0.0)}
        form = T.shape(beside={"type": "string", "maxLength": 60}, unit={"type": "string", "maxLength": 30})
        for n, s in ((n, s) for n, s in held.items() if n not in settled):
            told, ways = NEED.format(formula=next(f for f in written if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", f)), name=n, what=f"Here `{n}` is {x}. " if (x := names[n]["what"].strip(" .,;")) else ""), []
            while U.read(have.get(s, "")) and len(ways) < 2 and (not ways or ways[0] not in (None, (1.0, 0.0))):              # the same unit needs no second look, nor does a reply that cannot be right because it measures something else
                ways.append(U.turned(have[s], model.say([{"role": "user", "content": told}], form, 70, 0.7 if ways else 0.1, stop, SPEECH, seed=len(ways))["unit"]))
            if len(ways) == 2 and ways[0] == ways[1]:
                out[n] = U.formula(n, s, ways[0])
    return out


FAR = 50.0                          # times beyond what is usual from which on a value sets off the alarm. Slips in units are a hundredfold and more, and what is usual is only roughly known
OPINIONS = 3, 6, 90.0               # how often it is asked what is usual: at least, at most, and for how many seconds


def limits(model, r, plan, names, stop):
    """Between which values an expert expects the quantities of the request to lie: {name: {"what", "unit", "low", "high"}}.

    It is asked before anything is worked out, and without the request in view, so that no number there leads astray, as reference ranges are set without looking at the patient. It is asked several times from the start, and the range is as wide as the answers lie apart: the less is known, the less sets off the alarm."""
    given = {*fields(r.get("files") or ()), *(n for n, x in names.items() if x["comes"] == "files")}
    worked = {name.lower(): name for name, _ in formulas(r["text"])[0]}             # gs_sun is a gs. Only what is handed over: whoever is asked for the range of everything in between mixes up what it is, and an alarm that is often wrong is heeded by nobody
    asked = [n for n in dict.fromkeys(worked.get(n.lower()) or worked.get(n.split("_")[0].lower()) or n for d in plan["deliver"] for n in d["names"] if n not in given) if n not in given][:16]
    if not asked:
        return {}
    full = T.shape(**{n: T.shape(what={"type": "string", "maxLength": 80}, unit={"type": "string", "maxLength": 24}) for n in asked})
    form = T.shape(**{str(i): {"type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 2} for i in range(1, len(asked) + 1)})
    said, got, start = [], [], time()
    for turn in range(OPINIONS[1]):
        if turn >= OPINIONS[0] and time() - start > OPINIONS[2]:
            break
        heat = 0.7 if turn else 0.1
        said.append(model.say(put(r, FULL.format(names="\n".join(f"- {n}" for n in asked)), goals(plan)), full, 40 * len(asked) + 60, heat, stop, SPEECH, seed=turn))
        told = RANGE.format(quantities="\n".join(f"{i}. {said[-1][n]['what']}" + (f", in {said[-1][n]['unit']}" if said[-1][n]["unit"] else "") for i, n in enumerate(asked, 1)))
        got.append(model.say([{"role": "user", "content": told}], form, 18 * len(asked) + 60, heat, stop, SPEECH, seed=turn))
    out = {}
    for i, n in enumerate(asked, 1):
        lows, highs = (sorted(x) for x in zip(*(sorted(x[str(i)]) for x in got)))
        cut = int(len(got) >= 5)                    # with enough answers, the one that lies farthest out on either side is left aside
        if lows[cut] or highs[-1 - cut]:
            out[n] = {**said[0][n], "low": lows[cut], "high": highs[-1 - cut]}
    return out


def beyond(text, known, far=FAR):
    """The values in a printout, or in what was measured in a file, that lie far beyond what is usual: {name: (value, what is known of it)}."""
    out, bare = {}, {n.lower(): x for n, x in known.items()}
    number = r"(-?\d+\.?\d*(?:[eE][-+]?\d+)?)"
    for name, *values in re.findall(rf"(?<![\w.])([A-Za-z]\w*)(?:\([^()\n]*\))?(?:\s*[=:]\s*|[ \t]+)(?:from {number} to {number}, mean {number}|(?:all |\[\s*)?{number})", text):
        x = known.get(name) or bare.get(name.lower()) or bare.get(name.split("_")[0].lower())
        value = float(next(v for v in values[::-1] if v)) if x else 0.0
        if value and name not in out and (abs(value) > far * max(abs(x["low"]), abs(x["high"])) or abs(value) * far < x["low"] or value < -x["high"] / 5 <= 0 <= x["low"]):          # a little below zero may be right where nobody expects it, as with what a leaf gives off at night
            out[name] = (value, x)
    return out


def strange(text, known):
    """The same in words."""
    return [f"{name} comes out as {value:.4g}, and {x['what']} usually lies between {x['low']:g} and {x['high']:g} {x['unit']}".rstrip() for name, (value, x) in list(beyond(text, known).items())[:4]]


def hollow(text):
    """What a printout names without a value for it: ["Gamma_star = None"]."""
    return [" ".join(x[0].split()) for x in re.finditer(r"(?i)[A-Za-z_]\w*[\"'\])]*\s*[=:]\s*(?:None|nan|[-+]?inf|NaT|\[\s*\]|array\(\[\](?:, dtype=\w+)?\))(?![\w.])", text)][:4]


# Which single value, taken a hundred, a thousand or a million times larger or smaller, or in degrees Celsius instead of kelvin, brings back to normal what is far beyond it? It is found out by trying, not by thinking about it.
PROBE = r'''
import ast, contextlib, glob, io, math, re, signal, sys, time, warnings
import numpy as np
import pandas as pd

BEYOND

class Late(Exception):
    pass

def late(*_):
    raise Late()

signal.signal(signal.SIGALRM, late)
now, met, sites = [None, 1.0, 0.0], {}, []

def _at(i, v):
    if isinstance(v, (bool, np.bool_)) or not (isinstance(v, (int, float, np.number)) or isinstance(v, (np.ndarray, pd.Series)) and v.dtype.kind in "fiu"):
        return v
    if i not in met or not np.any(met[i]):
        met[i] = v
    return v * now[1] + now[2] if now[0] == i else v

number = lambda n: isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool) or isinstance(n, ast.UnaryOp) and number(n.operand)

class Mark(ast.NodeTransformer):
    def __init__(self, piece, text):
        self.piece, self.text, self.lines, self.whole = piece, text, text.split("\n"), None

    def visit(self, node):
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.Return, ast.Expr)):           # not the whole line, which may hold several
            self.whole = ast.get_source_segment(self.text, node).split("\n")[0]
        return super().visit(node)

    def site(self, node, part=None):
        line = (self.whole or self.lines[node.lineno - 1]).strip()[:100]
        sites.append((self.piece, f"{part} in `{line}`" if part and part != line else f"`{line}`"))
        return ast.copy_location(ast.Call(ast.Name("_at", ast.Load()), [ast.Constant(len(sites) - 1), node], []), node)

    def visit_Assign(self, node):
        if not number(node.value):
            node.value = self.visit(node.value)
        if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            node.value = self.site(node.value)
        return node

    def visit_Return(self, node):
        if node.value is not None and not isinstance(node.value, (ast.Tuple, ast.List, ast.Dict)):
            node.value = self.site(self.visit(node.value))
        else:
            self.generic_visit(node)
        return node

    def visit_Constant(self, node):
        if not number(node) or isinstance(node.value, int) and abs(node.value) < 10 or node.value in (0.0, 1.0, 2.0, 0.5):
            return node
        return self.site(node, f"`{ast.get_source_segment(self.text, node)}`")

    def visit_Subscript(self, node):
        node.value = self.visit(node.value)
        return node

    def visit_JoinedStr(self, node):
        return node

    def visit_FunctionDef(self, node):
        node.body = [self.visit(n) for n in node.body]
        return node

whole = ast.Module([], [])
for i, piece in enumerate(pieces):
    if i == len(pieces) - 1:
        whole.body.append(ast.parse(f"print({mark!r})").body[0])
    whole.body += ast.parse(piece).body if piece.startswith("# watched") else Mark(i, piece).visit(ast.parse(piece)).body
code = compile(ast.fix_missing_locations(whole), "program", "exec")

def tables():
    out = []
    for path in sorted(glob.glob("**/*.csv", recursive=True)):
        if not path.startswith("data"):
            t = pd.read_csv(path)
            out += [f"{c}: from {v.min()} to {v.max()}, mean {v.mean()}" for c in t.columns if t[c].dtype.kind in "fiu" and (v := t[c].dropna()).size]
    return "\n".join(out)

def attempt(i=None, factor=1.0, most=0.0, shift=0.0):
    now[:], told = [i, factor, shift], io.StringIO()
    signal.setitimer(signal.ITIMER_REAL, most)
    try:
        with contextlib.redirect_stdout(told), warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore")
            exec(code, {"__name__": "__main__", "__file__": "program", "_at": _at})
        signal.setitimer(signal.ITIMER_REAL, 0)
        return told.getvalue().split(mark)[-1] + "\n" + (tables() if files else "")
    except (Exception, SystemExit):
        return None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        if "matplotlib.pyplot" in sys.modules:
            sys.modules["matplotlib.pyplot"].close("all")

start, answer = time.time(), []
first = attempt()
once, alarms = time.time() - start, beyond(first or "", known)
if alarms:
    if "matplotlib.figure" in sys.modules:              # pictures take most of the time and say nothing here
        sys.modules["matplotlib.figure"].Figure.savefig = lambda *a, **k: None
    value, x = next(iter(alarms.values()))
    high = max(abs(x["low"]), abs(x["high"]))
    size = abs(math.log10(math.sqrt(max(x["low"], high / 1000) * high) / abs(value)))
    there = sorted(i for i in met if np.size(met[i]) and np.any(met[i]))
    warm = [(i, shift) for i in there for shift, low, high in ((-273.15, 180, 400), (273.15, -90, 60)) if np.all((met[i] > low) & (met[i] < high)) and (shift < 0 or re.search(r"(?i)\bt(?:emp\w*|_\w+|[a-z]?)\b", sites[i][1]))]
    for power in (None, *sorted((2, 3, 6), key=lambda p: abs(p - size))):
        for i, factor, shift in [(i, 1.0, shift) for i, shift in warm] if power is None else [(i, 10.0 ** p, 0.0) for i in there for p in (power, -power)]:
            if time.time() - start > seconds:
                break
            text = attempt(i, factor, 3 * once + 0.5, shift)
            if text and not beyond(text, {n: x for n, (_, x) in alarms.items()}, 3.0) and all(re.search(rf"(?<![\w.]){n}\b[^\n]*?(?<![\w/^])(?<![\^A-Za-z]-)\d*\.?\d*[1-9]", text) for n in alarms):           # nothing at all is not back to normal
                m, more = met[i], beyond(text, known)                       # more: it takes something else beyond what is usual, as if there were a second fault
                was = f"{float(m):.6g}" if np.ndim(m) == 0 else f"{float(np.min(m)):.4g} to {float(np.max(m)):.4g}"
                answer.append([sites[i][0], sites[i][1], was, factor if power else "273.15 less, in degrees Celsius and not in kelvin" if shift < 0 else "273.15 more, in kelvin and not in degrees Celsius", [f"{n} {v:.4g}" for n, (v, _) in more.items()]])
        if answer and power:
            break
    answer = [a for a in answer if len(a[4]) == min(len(b[4]) for b in answer)]
'''


def probed(folder, pieces, known, seconds, files=False):
    """Which single value, a hundred, a thousand or a million times larger or smaller, or on the other scale of temperature, would bring back to normal what set off the alarm: [[index of the piece, where, its value, factor or words, what would then be beyond normal]]."""
    source = PROBE.replace("BEYOND", f"FAR = {FAR}\n\n{inspect.getsource(beyond)}")
    room = Path(folder) / "probe"                   # a room of its own, or the files of the experiment would lie among the results
    (room / "work").mkdir(parents=True, exist_ok=True)
    if (Path(folder) / "data").exists():
        (room / "data").symlink_to((Path(folder) / "data").resolve(), target_is_directory=True)
    out = P.run(source, seconds=int(seconds) + 15, memory=ROOM, folder=room, given={"pieces": list(pieces), "known": known, "seconds": seconds, "files": files, "mark": SPLIT}, shared=Path(folder).resolve().parent)
    shutil.rmtree(room)
    return out["value"] if out["ok"] and isinstance(out.get("value"), list) else []


def suspects(found, names=(), most=6):
    """The same in words. names: what the pieces are called."""
    rows = list(dict.fromkeys(f"- {where}{f' in {names[i]}' if i < len(names) else ''}, which is {was} here: {factor if isinstance(factor, str) else f'{factor:g} times as much' if factor > 1 else f'1/{1 / factor:g} times as much'}{f' (but then {", ".join(then)} comes out)' if then else ''}" for i, where, was, factor, then in found))[:most]
    return WHERE.format(rows="\n".join(rows)) if rows else ""


# A gauge that reads zero correctly has not been checked yet: only a second, known value shows whether it reads right at all.
# So what the lines that try out a function leave at zero in every case, and which steps they never reach, is found out by a program.
SPAN = r'''
import ast, contextlib, copy, io
import numpy as np
import pandas as pd

tree, lines, reached, steps, cases = ast.parse(body), body.split("\n"), set(), [], []

class Mark(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        node.body = self.block(node.body, None)
        return node

    def block(self, some, above):
        """Every step says when it is reached. above: the step that has to be reached before."""
        out = []
        for n in some:
            other = above is not None and len(some) == 1 and isinstance(n, ast.If) and lines[n.lineno - 1].strip().startswith("elif")
            if not other:
                out.append(ast.copy_location(ast.Expr(ast.Call(ast.Name("_hit", ast.Load()), [ast.Constant(n.lineno)], [])), n))
                if not isinstance(n, (ast.Raise, ast.Pass, ast.Continue, ast.Break)) and not (isinstance(n, ast.Return) and (n.value is None or isinstance(n.value, ast.Constant))):
                    steps.append((n.lineno, above))
                above = n.lineno
            for part in ("body", "orelse", "finalbody"):
                inner = getattr(n, part, None)
                if isinstance(inner, list) and inner:
                    setattr(n, part, self.block(inner, above))
            out.append(n)
        return out

def flat(v, name, out, deep=0):
    if isinstance(v, str):
        try:
            v = float(v)
        except ValueError:
            return out
    if isinstance(v, (bool, np.bool_)) or v is None:
        return out
    if isinstance(v, (int, float, np.number)):
        out[name] = float(v)
    elif isinstance(v, np.ndarray) and v.dtype.kind in "fiu" and v.size:
        out[name] = float(np.max(np.abs(v)))
    elif isinstance(v, pd.Series):
        flat(v.to_dict(), name, out, deep)
    elif isinstance(v, dict) and deep < 3:
        for k, x in list(v.items())[:60]:
            flat(x, str(k), out, deep + 1)
    return out

space = {"__name__": "one", "_hit": reached.add}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(before, "before", "exec"), space)
    exec(compile(ast.fix_missing_locations(ast.Module([Mark().visit(n) if isinstance(n, ast.FunctionDef) else n for n in tree.body], [])), "body", "exec"), space)
    plain, order = space[name], [a.arg for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name for a in n.args.args]
    def watched(*a, **k):
        if len(cases) < 60:
            held = {}
            for n, v in [*zip(order, a), *k.items()]:
                flat(v, n, held)
            cases.append(held)
        return plain(*a, **k)
    space[name] = watched
    exec(compile(trial, "trial", "exec"), space)
every = [n for n in cases[0] if all(n in c for c in cases)] if cases else []
answer = {"cases": len(cases), "alike": len(cases) > 1 and all(c == cases[0] for c in cases) and bool(every), "zero": [n for n in every if all(c[n] == 0 for c in cases)],
          "missed": list(dict.fromkeys(lines[n - 1].strip()[:110] for n, above in sorted(steps) if n not in reached and (above is None or above in reached)))[:4] if cases else []}
'''

# One more case, as the first one but with ordinary values in place of the zeros. It comes before the lines that try a function out, and its call after them.
ONE_MORE = '''# watched
import copy as _copy
_seen, _plain = [], {name}

def {name}(*a, **k):
    _seen.append(_copy.deepcopy((a, k)))
    return _plain(*a, **k)

def _more(names, gives, **new):
    def put(v, name):
        if name in new and not isinstance(v, (dict, list, tuple)):
            return type(v)(new[name]) if isinstance(v, str) else new[name] + 0 * v
        if hasattr(v, "to_dict") and hasattr(v, "index"):
            v = v.copy()
            for k in v.index if v.ndim == 1 else ():
                v[k] = put(v[k], str(k))
            return v
        return {{k: put(x, str(k)) for k, x in v.items()}} if isinstance(v, dict) else v
    a, k = _copy.deepcopy(_seen[0])
    a = [put(x, names[i] if i < len(names) else "") for i, x in enumerate(a)]
    out = _plain(*a, **{{n: put(x, n) for n, x in k.items()}})
    several = out if isinstance(out, dict) else dict(zip(gives, out)) if isinstance(out, (tuple, list)) and len(out) == len(gives) else {{gives[0]: out}}
    print("One more case, as the first but with", ", ".join(f"{{n}} = {{x:g}}" for n, x in new.items()) + ":", "; ".join(f"{{n}} = {{x}}" for n, x in several.items()))
'''


def usual(name, known, files):
    """An ordinary value of a quantity that is not zero: the largest one in the files, or one within the range that is known. None if nothing is known of it."""
    for _, what, _ in files:
        if m := re.search(rf"(?m)^\s*{re.escape(name)}: (?:all (\S+)|from (\S+) to (\S+), mean)", what):
            return max((float(x) for x in m.groups() if x), key=abs) or None
    bare = {n.lower(): x for n, x in known.items()}
    if x := known.get(name) or bare.get(name.lower()) or bare.get(name.split("_")[0].lower()):
        return (x["low"] * x["high"]) ** 0.5 if x["low"] > 0 else x["high"] / 10 or None


def spanned(folder, before, body, trial, name, known, files):
    """What the lines that try out a function do not show: ({what was left at zero: an ordinary value for it}, words for what cannot be put right without whoever wrote them)."""
    out = P.run(SPAN, seconds=TRY, memory=ROOM, folder=folder, given={"before": "\n\n".join(before), "body": body, "trial": trial, "name": name})
    seen = out.get("value") if out["ok"] else None
    if not isinstance(seen, dict) or not seen["cases"]:
        return {}, ""
    zero = [n for n in seen["zero"] if n.isidentifier() and not any(re.search(rf"(?m)^\s*{re.escape(n)}: all 0(?:,|$)", what) for _, what, _ in files)]            # what is zero everywhere in the files may stay so
    values = {n: v for n in zero if (v := usual(n, known, files))}
    open_ = [n for n in zero if n not in values]
    said = [*(["All cases are alike. "] if seen["alike"] else []), *([f"{', '.join(open_)} {'is' if len(open_) == 1 else 'are'} 0 in every case, so nothing that hangs on {'it' if len(open_) == 1 else 'them'} has been tried. "] if open_ else []), *([f"No case has reached {', '.join(f'`{x}`' for x in seen['missed'])}. "] if seen["missed"] else [])]
    return values, "".join(said)


def widened(name, body, trial, values):
    """The pieces that try a function out: the lines that somebody wrote, and one more case with ordinary values in place of what they left at zero."""
    if not values:
        return [trial]
    made = next(n for n in ast.parse(body).body if isinstance(n, ast.FunctionDef) and n.name == name)
    given = next((n.value for n in ast.walk(made) if isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple)), None)
    gives = [n.id if isinstance(n, ast.Name) else f"value {i}" for i, n in enumerate(given.elts, 1)] if given else next(([n.value.id] for n in ast.walk(made) if isinstance(n, ast.Return) and isinstance(n.value, ast.Name)), [name])
    rows = "\n".join(f"{n} = {v:.6g}" for n, v in values.items())
    return [ONE_MORE.format(name=name), f"{trial}\n{rows}\n_more({[a.arg for a in made.args.args]!r}, {gives!r}, {', '.join(f'{n}={n}' for n in values)})"]


def explained(names, text=None):
    """The same in words, for the names that stand in a text."""
    return "\n".join(f"- {n}: {x['what'].strip(' ,.;') + ', ' if x['what'] else ''}{'which `' + x['call'] + '` works out' if x.get('call') else 'which is ' + x['same'] + (f', in another unit: `{x["turned"]}`' if x.get('turned') else '') if x['same'] != 'none' else KINDS[x['comes']] + ('. No other name stands for these yet: ' + ', '.join(x['left']) if x.get('left') else '')}" for n, x in names.items() if text is None or re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text))


def ordered(text, names):
    """What the formulas of the request work out, what each of them needs for it, and what has to be solved together because it depends on itself in a circle: like a tray that is laid out by a list and not from memory."""
    alias = {n: x["same"] for n, x in names.items() if x["same"] != "none"}
    steps, held = F.order(text, alias), statements(text)[1]
    if len(steps) < 3:
        return ""
    ring, rows, seen = {n for some, round_ in steps if round_ for n in some}, {False: [], True: []}, set()
    for number, x in held.items():
        for inside in (False, True):                # one statement can hold some of both
            told = [(name, F.rests(words)) for name, words in F.works(x) if name and (name in ring) == inside]
            if told:
                gives, needs = list(dict.fromkeys(name for name, _ in told)), list(dict.fromkeys(n for _, on in told for n in on))
                rows[inside].append((min(i for i, (some, _) in enumerate(steps) if set(some) & set(gives)), f"- [{number}] {', '.join(gives)}, from {', '.join(n for n in needs if n not in gives) or 'numbers alone'}"))
        for name, words in F.works(x):
            if not name and words not in seen:
                seen.add(words)
                rows[False].append((-1, f"- [{number}] what `{words}` gives, from {', '.join(F.rests(words))}"))
    plain, round_ = (list(dict.fromkeys(x for _, x in sorted(rows[k], key=lambda i: i[0]))) for k in (False, True))
    return T.tag("order", ORDER + "\n" + "\n".join([*plain, *([RING, *round_] if round_ else [])]))


def named(parts, held, taken=()):
    """The functions of a reply by their names, with the statements that really exist."""
    out = {}
    for p in parts:
        name = re.sub(r"\W.*", "", p["call"].strip(" `"), flags=re.S)
        if name and name not in out and name not in taken:
            out[name] = {**p, "name": name, "rules": [n for n in dict.fromkeys(p["rules"]) if str(n) in held]}
    return out


def filled(model, r, plan, method, parts, held, names, stop):
    """The functions of a plan after a program has held them against the request, and what was missing has been added. Before a round begins, somebody looks whether everything on the list is on the tray."""
    columns, said = fields(r.get("files") or ()), values(r.get("files") or ())
    look = lambda: L.Plan(list(parts.values()), held, names, columns, said)
    for left in (2, 1, 0):
        seen = look()
        parts = {q["name"]: q for p in parts.values() for q in [L.renamed(L.unhanded(p), seen.used)]}
        seen = look()
        parts = {name: p if name == "main" else seen.choosing(seen.plain(p)) for name, p in parts.items()}
        seen = look()
        if moved := seen.moved():                   # a slip in the number of a statement
            for p in parts.values():
                p["rules"] = [n for n in p["rules"] if str(n) not in moved or seen.follows(p, str(n))]
            for n, name in moved.items():
                parts[name]["rules"].append(int(n))
            seen = look()
        if own := seen.added():                     # what a program can take over from the request is there at once
            parts = {**{p["name"]: p for p in own}, **parts}
            seen = look()
        for p in parts.values():                    # whoever goes through many cases calls what works for one
            if p["name"] != "main" and seen.whole(p):
                p["rules"] = [n for n in p["rules"] if not seen.elsewhere(p, n)]
        seen = look()
        holes = seen.holes()
        if not holes or not left:
            parts["main"]["rules"] += [n for n in dict.fromkeys(int(row.statement) for row, _, _ in seen.short()) if n not in parts["main"]["rules"]]          # what is still open is for the one that has everything
            return dict(sorted(parts.items(), key=lambda i: 3 if i[0] == "main" else 2 if seen.whole(i[1]) else 0 if seen.straight(i[1]) else 1))              # what needs nobody to write it comes first, and what goes through many cases last, so that it can call the others
        told = put(r, HOLES.format(holes="\n".join(holes)), goals(plan), T.tag("names", explained(names)) if names else "", T.tag("program", drawn({"method": method, "parts": parts.values()})))
        new, main = named(model.say(told, T.shape(parts=function_form(4)), 2200, 0.1 if left == 2 else 0.5, stop, SPEECH)["parts"], held), parts.pop("main")
        parts = {**parts, **{name: p for name, p in new.items() if name != "main"}, "main": main}              # one that stands there again keeps its place


def outline(model, r, plan, found, lessons, stop, now=lambda words: None):
    """The work taken apart into functions, each with the statements of the request that it has to follow."""
    held, out, names = {str(n): x for n, x in statements(r["text"])[1].items()}, None, glossary(model, r, plan, stop, now)
    now("taking the work apart into functions that can be tried out one by one")
    for attempt in range(2):
        try:
            out = model.say(put(r, OUTLINE, goals(plan), T.tag("names", explained(names)) if names else "", ordered(r["text"], names), T.findings(found), T.taught(lessons)), T.shape(method={"type": "string", "maxLength": 500}, parts=function_form(9)), PLOT + 2000, (0.1, 0.5)[attempt], stop, SPEECH, think=PLOT)
            break
        except Silent:
            if attempt:
                return {"method": "", "parts": [], "statements": {}}
    parts = named(out["parts"], held)
    if not parts.keys() - {"main"}:                 # nothing to take apart
        return {"method": out["method"], "parts": [], "statements": {}}
    main = parts.pop("main", None) or {"name": "main", "gives": "the files", "does": "Reads the data, calls the others and writes every file.", "rules": []}
    parts["main"] = {**main, "call": "main()", "takes": ""}
    now("holding the plan against your request")
    parts = filled(model, r, plan, out["method"], parts, held, names, stop)
    for p in parts.values():                        # in which unit a formula needs what it is given is known, whatever the plan says about it
        if turned := [f"`{x['turned']}`" for n, x in names.items() if x.get("turned") and n in L.given(p)]:
            p["takes"] = f"{p['takes'].strip().rstrip('.')}. Here {' and '.join(turned)}."
    given = {n for p in parts.values() for n in p["rules"]}
    if over := [int(n) for n, x in held.items() if int(n) not in given and EXACT.search(x)][:12]:          # what belongs to nobody would be forgotten
        form = T.shape(places={"type": "array", "minItems": len(over), "maxItems": len(over), "items": T.shape(statement={"type": "integer", "enum": over}, function={"type": "string", "enum": list(parts)})})
        told = put(r, PLACES.format(over="\n".join(f"[{n}] {held[str(n)]}" for n in over)), goals(plan), T.tag("program", drawn({"method": out["method"], "parts": parts.values()})))
        places = {x["statement"]: x["function"] for x in model.say(told, form, 600, 0.1, stop, SPEECH)["places"]}
        for n in over:
            parts[places.get(n, "main")]["rules"].append(n)
    now("writing down which results would be normal, before there are any")
    return {"method": out["method"], "parts": list(parts.values()), "statements": held, "names": names, "limits": limits(model, r, plan, names, stop)}


def drawn(made):
    return "\n".join([made["method"], *(piece(p) for p in made["parts"])])


def piece(p):
    return f"`{p['call'].strip(' `')}`" + (f"\n  takes {p['takes']}" if p["takes"] else "") + f"\n  gives {p['gives']}\n  {p['does']}"


def cited(passages):
    return [T.tag("source", f"{x['title']} ({x['date']})\n{x['text']}", number=i) for i, x in enumerate(passages, 1)]


def ruled(made, p, r):
    """What a function has to follow, which of it others work out already, and what the names in it stand for."""
    plan, names = L.Plan(made["parts"], made["statements"], made.get("names"), fields(r.get("files") or ()), values(r.get("files") or ())), made.get("names") or {}
    done = plan.there(p)
    called = lambda who: f" ({' and '.join(f'`{x}`' for x in who)} {'work' if len(who) > 1 else 'works'} this out already, so call {'them' if len(who) > 1 else 'it'}.)" if who else ""
    rules = "\n".join(f"- {made['statements'][str(n)]}{called(done.get(str(n)))}" for n in p["rules"]) or "- nothing in particular"
    if p["name"] != "main" and (found := plan.chosen(p)):
        rules += f"\n- Only one of these versions holds at a time, and `{found[1]}` says which: " + ", ".join(f"the one for `{w}`" if w else "the other one" for w in found[0].values()) + ". Look at it first, work out that one only, and never take something of both."
    there = [q for q in made["parts"][:[q["name"] for q in made["parts"]].index(p["name"])]] if names else []
    names = explained({n: {**x, "call": next((q["call"] for q in there if meant(q, n, x["what"])), "")} for n, x in names.items()}, rules)
    return f"{rules}\nWhat the names in it stand for:\n{names}" if names else rules


def meant(p, name, what):
    """Is this function there to work out what a name stands for? Then it is called like the name, or like what it stands for."""
    own, words = [re.findall(r"[a-z][a-z0-9]*", x.lower().replace("our", "or")) for x in (p["name"].replace("_", " "), what)]
    return len(name) > 1 and name.lower() in (p["name"].lower(), *own) or len(own) > 1 and set(own) <= set(words)


def granted(x):
    """Does the request take this for granted, so that it has to be looked up? Constants of nature that a program knows by their name do not."""
    return x["comes"] == "equation" or x["comes"] == "constant" and "`scipy.constants." not in x["what"]


def wanting(made, p):
    """What a function needs that the request takes for granted and does not state, as words to search for, equations first. What has a function of its own is looked up for that one only."""
    text, out = "\n".join([p["call"], p["gives"], p["does"], *(made["statements"][str(n)] for n in p["rules"])]), []
    for n, x in sorted((made.get("names") or {}).items(), key=lambda i: i[1]["comes"] != "equation"):
        if p["name"] != "main" and granted(x):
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


def unlike(source, made, text):
    """Where a program works something out otherwise than a formula of the request says: ([(formula, line)], [formulas that no line of it works out])."""
    names = made.get("names") or {}
    pairs, absent = F.compared(text, source, {x["same"]: n for n, x in names.items() if x["same"] != "none"})
    for n in ast.walk(ast.parse(source)) if any(x.get("turned") for x in names.values()) else ():
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and (x := names.get(n.targets[0].id, {})).get("turned"):
            v = n.value.slice if isinstance(n.value, ast.Subscript) else n.value                # taken over as it stands, although the formula needs it in another unit
            if x["same"] == getattr(v, "id", getattr(v, "value", None)):
                pairs.append((x["turned"], ast.unparse(n)))
    return pairs, absent


def unlike_words(pairs):
    return "\n".join(f"- The request says `{a}`, and here stands `{b}`." for a, b in pairs[:4])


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


def mended(source, made, p):
    """What a reply writes anew of the functions that are there already, and what is left of it: ({name: source}, source)."""
    try:
        tree, lines = ast.parse(source), source.split("\n")
    except (SyntaxError, ValueError):
        return {}, source
    earlier = {q["name"] for q in made["parts"][:[q["name"] for q in made["parts"]].index(p["name"])]}
    brought = "\n".join(ast.unparse(n) for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)))
    anew = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in earlier}
    left = [n for n in tree.body if n not in anew.values() and not isinstance(n, (ast.Import, ast.ImportFrom)) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
    rest = "\n".join(x for i, x in enumerate(lines, 1) if not any(n.lineno <= i <= n.end_lineno for n in anew.values())) if left else ""
    return {name: f"{brought}\n\n{ast.get_source_segment(source, n)}".strip() for name, n in anew.items()}, rest


def large(source, p):
    """Is this too much to be right at once? Then it holds steps of its own that nobody could try out apart."""
    n = next((n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == p["name"]), None)
    inner = [m for m in ast.walk(n) if isinstance(m, ast.FunctionDef) and m is not n and m.end_lineno - m.lineno >= 3] if n else []
    return bool(inner) or n is not None and n.end_lineno - n.lineno > (LARGEST_MAIN if p["name"] == "main" else LARGEST)


def part(model, r, plan, made, p, before, first, folder, lessons, stop, seconds, libraries):
    """One function of the program, tried out on real values. before: the functions that are there already. first: what the first person has written, if this is the second one, who is not shown it and thinks it through.

    Returns {"source", "trial": lines that try it out, "printed"}, for the second one also {"differ": where the two do not give the same}, or {"split": the functions that have to come before it} if it is too large."""
    if not first and p["name"] != "main" and (source := L.Plan(made["parts"], made["statements"], made.get("names"), fields(r.get("files") or ())).straight(p)):
        return {"source": source, "trial": "", "printed": "", "replies": 0, "passages": [], "sources": [], "why": "A program has taken this over from your request as it stands there."}
    main, call, passages = p["name"] == "main", taken(first["source"], p["name"]) if first else None, first["passages"] if first else referred(made, p)
    then = MAIN.format(seconds=seconds, libraries=libraries) if main else PLAIN
    said = put(r, PART.format(name=p["name"], piece=piece({**p, "call": call or p["call"]}), rules=ruled(made, p, r), signature=FIXED_CALL.format(call=call) if call else "" if main else OPEN_CALL, source=FROM_SOURCE if passages else "", then=then),
               goals(plan), T.taught(lessons), T.tag("program", drawn(made)), T.tag("written", "\n\n".join(before) or "nothing yet"), *cited(passages))
    say, body, trial, printed, given, values, alias = lambda text: said.append({"role": "user", "content": text}), "", "", "", set(), {}, {x["same"]: n for n, x in (made.get("names") or {}).items() if x["same"] != "none"}
    alarm, anew, order = [], {}, [q["name"] for q in made["parts"]]            # what set off the alarm, and the earlier functions that were put right because of it
    text, held_against, narrow, pointed = "\n".join(made["statements"][str(n)] for n in p["rules"]), 0, "", set()
    for attempt in range(TRIALS + 3):
        if attempt >= TRIALS and not alarm:         # what sets off the alarm gets more turns
            break
        thought, again = PAUSE if first and not attempt else 0, len(given) < attempt         # whoever repeats themselves needs a push
        reply = model.say(said, None, thought + 1900, 0.6 if first or again else 0.1, stop, SPEECH, seed=attempt + (7 if first else 0), think=thought, until="\n```\n", soon=("```", TALK))
        if stop.is_set():
            raise Cut("no longer needed")
        given.add(str(reply))
        if printed and attempt - len(given) > 0:    # said word for word for the third time, and nothing new will come
            break
        if getattr(reply, "aimless", False):        # it goes round in circles
            said.append({"role": "assistant", "content": f"{reply} …"})
            say(ENOUGH.format(fine=", or with FINE if the function is right as it stands" if printed else ""))
            continue
        if printed and ("```" not in reply or not narrow and re.search(r"(?m)^\W*FINE\W*$", re.sub(r"(?s)```.*?(?:```|$)", "", reply))):          # it holds what it gives to be true
            break
        source = bare(T.code_in(f"{reply}\n```"), made, r)
        said.append({"role": "assistant", "content": f"{reply}\n```" if reply.count("```") % 2 else str(reply)})
        good, mends = not P.vet(source, True), {}
        if good and before:
            mends, rest = mended(source, made, p)
            source = rest if mends else source      # what is there already does not have to be written again
            mends = {name: x for name, x in mends.items() if body and alarm and taken(x, name) == taken(before[order.index(name)], name)}               # but the fault may lie in there
        if mends and not parted(source)[1] and not taken(source, p["name"]):
            pass                                    # nothing but the earlier function
        elif body and good and not taken(source, p["name"]):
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
            if held_against < 2 and (pairs := unlike(body, made, text)[0]):
                held_against += 1
                say(UNLIKE.format(pairs=unlike_words(pairs)))
                continue
            if name_ := next((q for q, x in zip(order, before) if q not in pointed and (again_ := F.twice(text, {**anew}.get(q, x), body, alias))), None):
                pointed.add(name_)
                say(TWICE.format(name=name_, formulas=", ".join(f"`{x}`" for x in again_[:6])))
                continue
        if main or first:
            break
        if not trial:
            say(TRYING.format(name=p["name"]))
            continue
        there = [{**anew, **mends}.get(name, x) for name, x in zip(order, before)]
        values, narrow = spanned(folder, there, body, trial, p["name"], made.get("limits") or {}, r.get("files") or ()) if exact(made, p) else ({}, "")
        narrow, tries = "" if "narrow" in pointed else narrow, widened(p["name"], body, trial, values)
        ran = run(folder, [*there, body, *tries], "trial.py", r, TRY)
        if not ran["ok"] and values:                # the case that was added may not be possible
            values, tries = {}, [trial]
            ran = run(folder, [*there, body, trial], "trial.py", r, TRY)
        now = strange(ran["last"], made.get("limits") or {}) if ran["ok"] else alarm
        if mends and (not ran["ok"] or now):        # an earlier function is only changed if that puts things right
            say(f"With this {' and '.join(mends)} it is no better, so the old one stays. {ran['error'] if not ran['ok'] else '; '.join(now) + '.'} Find the cause elsewhere, or reply with FINE if there is none.")
            continue
        anew, alarm = {**anew, **mends}, now
        printed = T.shown(ran["last"].strip(), 900) if ran["ok"] else ""
        empty = [] if "empty" in pointed else hollow(printed)
        if ran["ok"] and (not printed or not alarm and not narrow and not empty):          # whoever wrote it is only asked where a program has found something. Asked every time, they mended one of 13 and spoiled another, over a minute each
            break
        cause = suspects(probed(folder, [*there, body, *tries], made["limits"], TRY / 2), [*(f"`{n}`" for n in order[:len(before)]), "this function", *["the trial"] * len(tries)]) if alarm else ""
        pointed |= {x for x, found in (("narrow", narrow), ("empty", empty)) if ran["ok"] and found}
        say(TRIED.format(printed=printed, alarm=ALARM.format(strange="; ".join(alarm)) + cause + (EARLIER if before else "") if alarm else "", narrow=NARROW.format(what=narrow) if narrow else "", hollow=HOLLOW.format(what="; ".join(f"`{x}`" for x in empty)) if empty else "") if ran["ok"] else STOPPED.format(error=ran["error"]))
    out = {"source": body, "trial": "\n\n".join(widened(p["name"], body, trial, values)) if trial and not first and not main else trial, "printed": printed, "replies": attempt + 1, "passages": passages, "sources": leaned(body, passages, r), **({"anew": anew} if anew else {})}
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
    text = "\n".join(made["statements"][str(n)] for n in p["rules"])
    off = [unlike(x, made, text)[0] for x in (first, second)]
    if bool(off[0]) != bool(off[1]):                # a program can tell which of them does what the request says
        return {"source": second if off[0] else first, "why": f"The other one does not follow a formula of the request. {unlike_words(off[0] or off[1])[2:]}", "sources": (two if off[0] else one)["sources"]}
    said = put(r, DECIDE.format(name=p["name"], piece=piece(p), rules=ruled(made, p, r), call=taken(first, p["name"]), input=seen_["input"], one=first, two=second, result_one=seen_["one"], result_two=seen_["two"]),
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
    since = time()
    out = P.run(f"\nprint({SPLIT!r})\n\n".join(pieces), seconds=seconds, memory=ROOM, folder=folder, name=name, asked=W.asked(source))        # as many lines as BETWEEN, so that every line keeps its number
    parts = out["out"].split(SPLIT + "\n")
    return {"ok": out["ok"], "error": out.get("error"), "out": "".join(parts), "last": parts[-1] if out["ok"] or len(parts) == len(pieces) else "", "signs": signs, "program": source, "ran": round(time() - since, 1), **({"spent": out["spent"]} if out.get("spent") else {}), "ways": W.taken(source, out["ways"]) if out.get("ways") else []}


def ways_of(out):
    """What was counted while a program ran, for whoever has to mend it."""
    return "\n" + TAKEN.format(ways="\n".join(f"- {x}" for x in out["ways"])) if out.get("ways") else ""


def settled(reading, each=()):
    """Does this need no further treatment? A good average can hide single cases that have not responded at all, as on a ward where the mean blood pressure is normal."""
    return reading <= GOOD and C.responded(list(each)) is None


def proven(version, aim, r, plan):
    """(does this version read well on an instrument that has noticed spoiled results, and is nothing else known to be wrong with it?, the files that the instrument does not look at)."""
    body, name, seen_ = version["body"], called(r["text"]), (aim or {}).get("sees") or ()
    good = bool(seen_) and body.get("reading") is not None and settled(body["reading"], body.get("each") or ()) and not any(body.get(k) for k in ("plain", "lacking", "unlike", "strange"))
    return good, [d["file"] for d in plan.get("deliver") or () if d["file"] not in seen_ and d["file"].rsplit("/", 1)[-1] != name]


def measured(version, aim, r, plan):
    """What the measurement says about a version, for whoever tells the person."""
    body, unseen = version["body"], proven(version, aim, r, plan)[1]
    if body.get("reading") is None or not (aim or {}).get("what"):
        return ""
    each = list(body.get("each") or ())
    return " ".join(x for x in (f"{aim['what']} The reading is a share and has no unit: 0 would be perfect, and 1 is what a plain guess gets. These results read {body['reading']:.3g}.", C.told(each).strip() or (f"It was read for every one of the {len(each)} cases by itself, and none of them stands out." if each else ""),
                                f"It does not notice when something is wrong with {', '.join(unseen)}." if unseen else "") if x)


def standing(reading, aim):
    """What a reading means, in words. A bare number tells whoever hears it as little as a laboratory value without its usual range."""
    return "" if not aim.get("base") or reading <= GOOD else WORSE if reading >= 1 else STILL.format(share=reading)


def separable(r, plan):
    """Can the results be taken apart into cases, so that each one keeps the best it has had?"""
    name = called(r["text"])
    files = [d["file"] for d in plan.get("deliver") or () if d["file"].rsplit("/", 1)[-1] != name]
    return bool(files) and not functions(r) and all(f.endswith(C.CUT) for f in files)


def responses(read, folder):
    """Which cases have responded, which have not, and what goes with it, for whoever goes on with the work. "" if the work does not consist of cases or they do not differ. folder: a room with the data."""
    each = list(read.each)
    if not (good := C.responded(each)) or len(good) == len(each):
        return ""
    out = P.run(C.EXAMINE, seconds=60, memory=ROOM, folder=folder, given={"n": len(each), "responded": good})
    return C.told(each) + C.factors(out["value"] if out["ok"] and isinstance(out.get("value"), list) else [])


def together(r, plan, folder, some, aim, seconds):
    """Several ways in one program, in which every case keeps the result that fits its data best. It is run and measured like any other version, so a mistake in putting it together can do no harm. some: what is known of each of these versions."""
    name = called(r["text"])
    source = C.joined([v["program"] for v in some], aim["source"], [d["file"] for d in plan["deliver"] if d["file"].rsplit("/", 1)[-1] != name])
    held = {"method": " ".join([f"{len(some)} ways of doing it, and every case keeps the result that fits its data best.", *(f"({i}) {T.brief(v.get('method') or '', 300)}" for i, v in enumerate(some, 1))]), "attempts": 1, "slips": [], "gains": [], "room": Path(folder).name}
    if not source:
        return {**held, "ok": False, "error": "The files cannot be taken apart into cases.", "out": "", "signs": [], "program": ""}
    return {**run_through(r, plan, folder, source, aim, seconds), **held}


def run_through(r, plan, folder, source, aim, seconds):
    """A finished program, run on these data and measured like any other version."""
    name = called(r["text"])
    out = run(folder, [source], name, r, seconds)
    if out["ok"]:
        read = G.reading(G.copied(folder, Path(folder) / "measured"), aim, source)[0] if aim and aim.get("source") else None
        shutil.rmtree(Path(folder) / "measured", ignore_errors=True)
        out = {**looked_at(out, r, plan, folder, name), "reading": read, "each": list(read.each) if read is not None else []}
    return out


def whole(plan, name):
    """Says of a reply that is still being written whether a program stands in it that hands over everything that was asked for. What comes after it would only say the same once more."""
    files = [n for d in plan.get("deliver") or () if (n := d["file"].rsplit("/", 1)[-1]) != name]
    return lambda said: bool((held := fenced(said)) and not readable(held) and all(f in held for f in files))


def fenced(said):
    """The longest program in a reply in which somebody also thinks aloud, where a fence may stand in the middle of a sentence."""
    return max((x.strip() for x in re.findall(r"(?m)^```(?:python|py)?[ \t]*\n([\s\S]*?)^```", said)), key=len, default="")


def strays(said):
    """One attempt filled 280 lines of a program with thoughts in 24 minutes, and broke off in the middle of the first function."""
    return T.strays(said, STRAY)


def undirected(model, r, name, seconds, lessons, plan, talk, stop, seed):
    """The first program, written the way the language model goes about it by itself. It gets the request, the files and what experience has shown, and not a word on how to work. Only if it loses itself in its thoughts does EIC step in: that passage is taken out, and it goes on from what is good. None if it gets lost once more.
    Asked to write it all anew, it had copied its own thoughts and run out of room after another 19 minutes. Kept from writing remarks at all, it handed over a program that only looked like one. On one research task it got 28 of 50 cases right like this, and 3 under directions that somebody had held to be right."""
    talk += [{"role": "user", "content": "\n\n".join(x for x in (begun(r), T.taught(lessons), UNDIRECTED.format(name=name, seconds=seconds)) if x)}]
    done, after = whole(plan, name), lambda x: x.rsplit("\n```", 1)[-1].strip()
    closed = lambda x: done(x) and len(after(x)) > 40            # the program is there, and a sentence on it
    said = model.say(talk, None, AMPLE, 0.2, stop, SPEECH, seed=seed, think=OUTSET, until=lambda x: closed(x) or strays(x))
    if strays(said) or getattr(said, "cut", False) and not done(said):
        good = f"```python\n{T.cleared(said)}\n"
        said = model.say(talk, None, ONWARD, 0.2, stop, SPEECH, seed=seed, begin=good, until=lambda x: closed(good + x) or strays(good + x))
        if strays(said) or getattr(said, "cut", False) and not done(said):
            return None
    code = fenced(said) or (T.code_in(said) if "```" in said else "")
    if not code:
        return str(said)[-1500:]
    how = after(said) if done(said) else ""
    how = how or str(model.say([{"role": "user", "content": f"```python\n{T.shown(code, 9000)}\n```\n{HOW}"}], None, 160, 0.1, stop, SPEECH))              # without what came before, which would have to be read again
    return f"{T.brief(' '.join(how.split()), 400)}\n\n```python\n{code}\n```"


def write(model, r, plan, folder, lessons, talk, stop, left, change=None, found=(), draft=None, note=lambda *_: None, aim=None, free=False, stand=None, worth=lambda tries: K.choice([K.CHANGE], {}, tries, 1.0) is not None):
    """Write the program, run it, look at what comes back, and change it until it is right. draft: (method, program), if it is there already. talk: the dialogue with whoever writes it, which goes on from step to step.
    aim: the measure by which the results are judged. As long as it falls, the work goes on, and what does not lower it is taken back. free: nobody tells the writer how to go about it.
    stand: what the work reads as it stands, if there are other versions of it already, and every case with the best result it has had. worth: says of the changes so far, [(kind, what it brought)], whether one more is worth its time."""
    libraries, seconds, name = ", ".join(m for m in USUAL if m in P.WITH_FILES), int(min(RUN, max(20, left() / 10))), called(r["text"])
    pieces, out, method, slips = [change["program"]] if change else [], None, "", []               # pieces: the program as it last ran through
    broken, wrong, looked, count = None, 0, set(), 0                    # the pieces that stopped last, what was new in them and why they stopped, how often in a row, what was pointed out already
    kept, changes, gains, beside = None, [], [], []                     # the best state so far, {"reading", "worth", "pieces", "out"}, what every change has brought, the changes that clearly have, and versions that are better for some cases only
    joint = bool(aim) and separable(r, plan)                             # can every case keep the best result it has had?
    floor, low = list(stand.each) if joint and stand is not None else [], None if stand is None else float(stand)              # what every case reads at its best, and all of them together
    since, course, done = time(), [], False                             # when the last program had run through, [(kind of step, what it brought, seconds)], and whether whoever writes sees nothing more to change
    free = free and not talk
    if not talk and not free:
        talk += put(r, WRITE.format(seconds=seconds, libraries=libraries), goals(plan), T.findings(found), T.taught(lessons))
    say, opening = lambda text: talk.append({"role": "user", "content": text}), lambda: 1 + bool(talk and talk[0]["role"] == "system")            # how many messages stand before the first reply
    if change:
        if sum(len(m["content"]) for m in talk) > LONGEST or len(talk) <= opening():
            talk[:] = [*talk[:opening()], {"role": "assistant", "content": f"```python\n{change['program']}\n```"}]
        say(BETTER.format(faults="\n".join(f"- {x}" for x in change["faults"]) or "- There is nothing wrong with the form.", change=f"What they would change: {change['change']}\n" if change["change"] else "") if change["faults"] or change["change"] or not aim else TITRATE.format(reading=change["reading"], worse=f"{standing(change['reading'], aim)} {responses(G.whole(floor), folder)}{ways_of(change)}"))
    for turn in range(REPAIRS if change else PIECES):
        if sum(len(m["content"]) for m in talk) > LONGEST:                              # the dialogue has grown too long to be read again and again: it goes on from where things stand
            talk[opening():-1] = [{"role": "assistant", "content": f"{method}\n\nThe program so far:\n```python\n{BETWEEN.join(broken[0] if broken else pieces)}\n```"}]
        thought, first = OUTSET if len(talk) <= opening() else NEXT, len(talk) <= opening()
        reply = undirected(model, r, name, seconds, lessons, plan, talk, stop, turn) if free and not talk else f"{draft[0]}\n\n```python\n{draft[1]}\n```" if draft and first else model.say(talk, None, thought + 3200, 0.2 if wrong < 3 else 0.6, stop, SPEECH, seed=turn, think=thought, until="\n```\n")       # one piece, and not the next ones as well, which could only be guessed
        if reply is None:                           # nobody is asked a third time. The work is begun in another way
            return {"ok": False, "error": ASTRAY, "out": "", "signs": [], "program": "", "method": "The whole program in one go.", "attempts": 1, "slips": [], "room": Path(folder).name}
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
            elif kept and not settled(low, floor or kept["reading"].each) and "finished" not in looked and left() > 3 * CLOSING and worth(changes):            # what is measured comes before what only looks odd
                looked |= {"finished", "signs"}
                say(TITRATE.format(reading=kept["reading"], worse="".join([standing(kept["reading"], aim) or HIDDEN, *(f" {x}" for x in out["signs"]), ways_of(out)])))
            elif (odd := [*out["signs"], *out.get("ways", ())]) and "signs" not in looked:
                looked.add("signs")
                say(ONCE.format(what=" ".join(odd)))
            else:
                done = True
                break
            continue
        code, count = T.code_in(reply), count + 1
        new = T.stitched(model, code, stop)
        if new != code:
            talk[-1]["content"] = reply.replace(code, new)              # who writes it goes on from the mended version
            note(f"One line could not be read and was written again.\n\n```python\n{new}\n```")
        if fault := readable(new):                  # it takes nobody's place
            out, wrong = out or {"ok": False, "error": fault, "out": "", "signs": [], "program": new}, wrong + 1
            say(UNREADABLE.format(error=fault))
            if wrong > MENDS or left() < CLOSING + 30:
                break
            continue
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
            missing, alarm = lacking(folder, plan), strange(f"{printed}\n{told(seen(folder, '.', (name,)))}", plan.get("limits") or {})
            pairs = [] if len(looked & {"formulas", "formulas again"}) > 1 else unlike(BETWEEN.join(pieces), plan, r["text"])[0]
            looked |= {"formulas again" if "formulas" in looked else "formulas"} if pairs else set()
            read, before = None if missing or not aim else G.reading(G.copied(folder, Path(folder) / "measured"), aim, BETWEEN.join(pieces))[0], ""
            if read is not None:
                each, others = list(read.each) if joint else [], list(stand.each) if joint and stand is not None else []
                value = C.mean(C.merged(others, each)) if len(others) == len(each) > 0 else float(read)          # where other versions have dealt with some cases already, this one is worth what it adds
                least = C.allowed(floor, K.FLOOR)           # what the cases reach that respond already, so that it counts if another one does
                floor = C.merged(floor, each) if len(floor) in (0, len(each)) else floor
                was, low = low, min(x for x in (low, value, C.mean(floor) if floor else None) if x is not None)
                brought = K.gain(was, low, least) if was is not None and low < was * GAIN else 0.0
                changes += [(K.CHANGE, max(brought, K.gain(kept["worth"], value, least) if value < kept["worth"] * GAIN else 0.0))] if kept else []           # as long as it responds, the treatment goes on
                course.append((K.CHANGE if kept else None, brought, round(time() - since, 1)))
                since = time()
                if kept is None or value < kept["worth"] * GAIN:
                    before = f", and {kept['reading']:.4g} before this change" if kept else ""
                    if kept and read < 0.8 * kept["reading"] and words:
                        gains.append((T.brief(words, 400), kept["reading"], float(read), BETWEEN.join(kept["pieces"]), BETWEEN.join(pieces)))
                    if kept and floor and low < value * GAIN:           # the one before it was better for some cases, and they keep that
                        beside.append(kept)
                    kept = {"reading": read, "worth": value, "pieces": list(pieces), "out": now, "words": words}
                    looked.discard("finished")
                    G.copied(folder, Path(folder) / "kept")
                else:                               # what does not help is taken back, as with a drug that brings nothing
                    if brought:
                        beside.append({"reading": read, "worth": value, "pieces": list(pieces), "out": now, "words": words})
                        before = MIXED.format(before=kept["reading"], moved=C.moved(list(kept["reading"].each), each), together=low)
                    else:
                        same = read == kept["reading"] and list(read.each) == list(kept["reading"].each)
                        before = NOTHING_CAME if same else f". Before this change it was {kept['reading']:.4g}, so that version is put back. Try something else, or reply with FINISHED"
                    pieces, out = list(kept["pieces"]), kept["out"]
                if changes and not worth(changes):
                    break
            say(WENT.format(printed=printed or "nothing", state=(f"Still to be done: {'; '.join(missing[:6])}.\n" if missing else "Every file is there in the form that was asked for.\n") + (READING.format(what=aim["what"], reading=read, before=before, worse=standing(read, aim) + (TOGETHER.format(reading=low) if stand is not None and floor else "")) + responses(G.whole(floor) if floor else read, folder) + ("" if settled(read, read.each) else ways_of(now)) if read is not None else "") + (UNFAITHFUL.format(pairs=unlike_words(pairs)) if pairs else "") + (ALARM.format(strange="; ".join(alarm)) + suspects(probed(folder, pieces, plan["limits"], 60, True)) if alarm else "")))
        else:
            broken, wrong, out = (list(tries), now["error"]), wrong + 1, out or now
            printed = f"Before that it printed:\n{printed}\n" if printed else ""
            say(SLOW.format(seconds=seconds, printed=printed, spent="A program has measured where the time went:\n" + "\n".join(f"- {x}" for x in now["spent"]) + "\n" if now.get("spent") else "") if re.match(r"It (?:was stopped|did not finish|ran out)", now["error"] or "") else BROKEN.format(error=now["error"], printed=printed))
        if wrong > MENDS or left() < CLOSING + 30:
            break
    if not pieces:
        return {**(out or {"ok": False, "error": "There was no program in the replies.", "out": "", "signs": [], "program": ""}), "method": method, "attempts": count, "slips": slips, "room": Path(folder).name}
    if kept:                                        # what is handed over is what read best, as it was measured
        shutil.rmtree(Path(folder) / "work")
        shutil.move(Path(folder) / "kept" / "work", Path(folder) / "work")
        for room in ("kept", "measured"):
            shutil.rmtree(Path(folder) / room, ignore_errors=True)
        out = {**kept["out"], "reading": kept["reading"], "each": list(kept["reading"].each), "beside": [{**b["out"], "reading": float(b["reading"]), "each": list(b["reading"].each), "method": T.brief(b["words"], 400)} for b in beside if b is not kept]}
    elif broken or not out:                         # or else what ran last
        out = run(folder, pieces, name, r, seconds)
    return {**(looked_at(out, r, plan, folder, name) if out["ok"] else out), "method": method, "attempts": count, "slips": slips, "gains": gains, "course": course, "done": done, "room": Path(folder).name}


def looked_at(out, r, plan, folder, name):
    """What a program can tell about a version that has run through: what is missing, what its files hold, and where it departs from a formula of the request."""
    out = {**out, "lacking": lacking(folder, plan), "results": seen(folder, ".", (name,))}
    out["strange"] = strange(told(out["results"], 20000), plan.get("limits") or {})
    pairs, out["absent"] = unlike(out["program"], plan, r["text"])
    out["unlike"], out["formulas"] = unlike_words(pairs).replace("- ", "", 1).split("\n- ") if pairs else [], len(F.read(r["text"]))
    return out


def changed(old, new, most=3):
    """The lines that a small change took out and put in, or None if it was a large one."""
    a, b = ([x.strip() for x in s.split("\n") if x.strip()] for s in (old, new))
    edits = [(a[i:j], b[k:m]) for what, i, j, k, m in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if what != "equal"]
    was, now = [x for e in edits for x in e[0]], [x for e in edits for x in e[1]]
    return ("; ".join(was)[:300], "; ".join(now)[:300]) if was and now and len(was) <= most and len(now) <= 2 * most else None


def judged(out):
    """What speaks against a version of the work, in the order of its weight: it does not run, files are missing or malformed, or it does something else than a formula of the request."""
    return (not out["ok"], *(len(out.get(k) or ()) for k in ("lacking", "unlike")))


def traced(out):
    """What a program could make out about the formulas of the request in this version."""
    n, unlike_, absent = out.get("formulas") or 0, out.get("unlike") or [], out.get("absent") or []
    if not n:
        return ""
    said = [f"A program has looked for the {n} formulas of the request in this program and tried them out with many different values. {n - len(absent)} of them stand in it and give the same."]
    return " ".join([*said, *([f"These do not: {' '.join(unlike_)}"] if unlike_ else []), *([f"It found no line that works out {', '.join(f'`{x}`' for x in rest[:8])}. That is only right if these data do not need it."] if (rest := [x for x in absent if not any(f"`{x}`" in u for u in unlike_)]) else [])])


def review(model, r, plan, out, tried, stop, before=None, beside=None, unseen=()):
    """What somebody finds who did not write the program. tried: changes that did not help. before: the version from which this one was made. beside: what came of holding it against a version made by another method.
    unseen: the files that nobody has measured yet, if everything else has been measured and is good."""
    material = [goals(plan), C.told(out.get("each") or ()), T.tag("program", T.shown(out["program"], 14000)), "\n".join([*(f"Seen in the program: {x}" for x in out.get("signs") or ()), *(f"Counted while it ran: {x}" for x in out.get("ways") or ())]), traced(out), T.tag("printed", T.shown(out["out"].strip(), 3000) or "nothing"), T.tag("results", told(out["results"], 5000)), f"What is wrong with the form: {'; '.join(out['lacking'])}" if out["lacking"] else "", ALARM.format(strange="; ".join(out["strange"])) if out.get("strange") else "", "These changes were tried and did not help:\n" + "\n".join(f"- {x}" for x in tried) if tried else ""]
    if beside:
        material.append(BESIDE.format(said=beside))
    if unseen:
        material.append(MEASURED.format(unseen=", ".join(unseen)))
    if before:
        lines = [x for x in unified_diff(before["program"].split("\n"), out["program"].split("\n"), lineterm="", n=1) if not x.startswith(("---", "+++", "@@"))]
        material += [T.tag("change", T.shown("\n".join(lines), 4000)), T.tag("before", T.shown(before["out"].strip(), 1500) + "\n" + told(before["results"], 2500))]
    return opinion(model.say(put(r, REVIEW.format(helped=HELPED if before else ""), *material), None, CARE + 900, 0.2, stop, SPEECH, think=CARE))


def opinion(said):
    """The parts of what a reader says."""
    parts = T.headed(said, "FAULTS", "BETTER", "VERDICT", "SOUND", "HELPED")
    none = lambda x: re.fullmatch(r"[\s\"'*.-]*(?:none|no|nothing)?[\s\"'*.]*", x, re.I)
    faults = [" ".join(x.split())[:500] for x in re.split(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+", parts.get("FAULTS", "")) if not none(x)][:8]
    change = " ".join(parts.get("BETTER", "").split())
    return {"faults": faults, "change": "" if none(change) else change[:600], "verdict": " ".join(parts.get("VERDICT", "").split())[:400] or " ".join(said.split())[:400], "sound": bool(re.match(r"\W*yes\b", parts.get("SOUND", ""), re.I)) and not faults, "worse": bool(re.match(r"\W*no\b", parts.get("HELPED", ""), re.I))}


def report(model, r, plan, out, doubts, stop, read=""):
    """What the person is told. read: what the measurement says."""
    material = [T.tag("method", out.get("method") or ""), T.tag("program", T.shown(P.deeds(out.get("program") or ""), 6000)), T.tag("changed", "\n".join(f"- {words} (it read {was:.3g} before and {now:.3g} afterwards)" for words, was, now, *_ in out.get("gains") or ())) if out.get("gains") else "", T.tag("measured", read) if read else "", T.tag("printed", T.shown(out["out"].strip(), 3000) or "nothing"), T.tag("results", told(out["results"], 4000)), T.tag("doubts", "\n".join(f"- {d}" for d in doubts)) if doubts else ""]
    return model.say(put(r, REPORT, *material), None, 500, 0.3, stop, SPEECH)


# ---------------------------------------------------------------- the piece of work in the hands of the controller

CLOSING, LATE = 150.0, 8.0          # seconds before the time is up from which on the account is written, and from which on everything is handed over as it stands
FIRST, SECOND, LAST = 0, 1, 2       # who wrote a function: the first person, the second one, or whoever decided between them
FRESH, TRIES, WAYS = 2, 2, 2        # times a program is begun afresh that will not run at all. And where nothing can be measured: changes tried on one version before it is left as it is, and different ways that are held against each other
DIDNT = {"failed": "it did not run", "worse": "the results were better before", "nothing": "nothing was changed"}
OWN = re.compile(r"numpy|scipy|pandas|matplotlib|sympy|sklearn|networkx|has no attribute|unexpected keyword|cannot import|is not available|positional argument")


AGAIN = "the work begun again, "        # and in which way


def brought(versions):
    """What every step on this work has brought: [(kind of step, by how much it lowered the reading)]."""
    return [(kind, x) for v in versions for kind, x, _ in v["body"].get("course") or () if kind]


def paged(folder, name):
    """The pages of a PDF file that lies in a request's folder, as text. One program reads them in the sealed room and lays out their wide tables. Whatever goes wrong with the tables of a document,
    its pages are still read: then the program runs once more without them."""
    given, fine = {"path": f"data/{name}"}, lambda out: bool(out.get("ok")) and isinstance(out.get("value"), list)
    out = P.run(Path(B.__file__).read_text("utf-8") + PAGES.format("text = laid([{k: w[k] for k in ('text', 'x0', 'x1', 'top', 'bottom')} for w in page.extract_words()]) or text"), seconds=120, folder=folder, given=given)
    out = out if fine(out) else P.run(PAGES.format("pass"), seconds=120, folder=folder, given=given)
    return [str(page) for page in out["value"]] if fine(out) else []


class Projects:
    """The steps of a piece of work, proposed one by one from what the shared state holds. The best version so far always lies ready in the folder."""

    def __init__(self, thinking):
        self.past = {}                              # the program that did the same work before, for each request that is open
        self.thinking, self.state, self.mind, self.talks, self.whose = thinking, thinking.state, thinking.mind, {}, {}           # the dialogues with whoever writes, and the version that each of them is about

    # ---- the folder of a request

    def folder(self, rid):
        return self.state.root / "work" / rid

    def pages(self, rid, name):
        """What a document that came with a request says, page by page. A program reads it in the sealed room, since nobody knows what whoever made the file put into it.
        Where a page holds a wide table, the same program puts every number of it under the name of its column (tables.py), from where the words stand on the page."""
        path = self.folder(rid) / "data" / name
        if not name.lower().endswith(".pdf"):
            return [path.read_text("utf-8", "replace")] if path.is_file() else []
        return paged(self.folder(rid), name)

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

    def room(self, rid, kind="versions"):
        """An empty room for the next version, with the data in reach. kind: "bare" for trying out an instrument where nobody has done any work."""
        rooms = self.folder(rid) / kind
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
        made = [v for v in versions if not v["body"].get("plain") and not v["body"].get("of")]             # by whoever did the work. The plain guess is there without it, and so is what a program puts together
        best, lead = self.best(versions), self.best(made)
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
        goal = {**{k: need.get(k) or [] for k in ("deliver", "rules")}, **{k: next((f["body"].get(k) for f in reversed(trail) if f["way"] == "outline"), None) or {} for k in ("limits", "names")}}
        known, used = self.handed_down(r, goal), next((v for v in versions if v["body"].get("began") == KNOWN), None)
        holds = known and not need.get("again") and (used is None or used["status"] == "found" and not used["body"]["lacking"] and (used["body"].get("reading") is None or settled(used["body"]["reading"], used["body"].get("each") or ())))
        looks = [] if holds else list(t.planned(r, meaning, need, trail, mine, model))          # what has worked is tried first, and more is only found out if it does not work here
        yield from looks
        if looks or doing:                          # one after the other, since the language model writes two things at once more slowly than one after the other
            return
        aim, apart = next((f["body"] for f in reversed(trail) if f["way"] == "target"), None), stated(r["text"])
        if aim is None and goal["deliver"]:         # settled before there are any results, by somebody who does not have to produce them
            yield t.work("set a target", r, lambda stop: aimed(model, r, goal, t.found(trail)[0], lambda: self.room(rid, "bare"), stop, left, lambda: self.room(rid), known and known["aim"]), lambda out: self.aimed(rid, out), stage="work", worth=4.0)
            return
        if need.get("again") and versions:          # the person says that it is wrong, and that weighs more than any test
            last = self.parts(best or versions[-1], versions)[0]
            yield self.writing(r, goal, trail, model, left, last, [f"The person says: {x}" for x in (need.get("remarks") or ())[-2:]] or ["The person says that these results are wrong."], "")
        elif known and used is None and not made:
            seconds = int(min(RUN, max(60, 3 * (known["body"].get("ran") or RUN)), max(20, left() / 2)))
            work = t.work("carry out", r, lambda stop: {**run_through(r, goal, room := self.room(rid), known["body"]["program"], aim, seconds), "method": known["body"].get("method"), "attempts": 1, "slips": [], "gains": [], "room": room.name, "began": KNOWN},
                          lambda out: self.taken_up(rid, out, known), known["body"].get("ran") or 30, stage="known", worth=4.0, gone=("version", None, None))
            work.now = "trying the program that did the same work before"
            yield work
        elif lead is None and len([v for v in made if v is not used]) < FRESH:
            yield self.beginning(r, goal, trail, model, left, apart)
        elif best is None:
            yield t.work("deliver", r, None, lambda _: self.deliver(rid, None, None), 0.05, worth=4.0, chance=0.9)
        elif lead and aim and aim.get("source") and "spoiled" not in aim and not lead["body"]["lacking"] and left() > 2 * CLOSING:
            yield t.work("calibrate", r, lambda stop: self.tried_out(model, r, goal, t.found(trail)[0], aim, lead, versions, stop), lambda out: self.calibrated(rid, lead, out), stage="work", worth=3.0)
        elif step := self.next(r, best, versions, goal, left, apart):
            yield self.writing(r, goal, trail, model, left, lead, [], "") if step == K.CHANGE else self.beginning(r, goal, trail, model, left, apart, step.removeprefix(AGAIN))
        elif (some := self.union(best, versions, r, goal)) and not settled(best["body"]["reading"], best["body"]["each"]) and not any({v["id"] for v in some} == set(v["body"].get("of") or ()) for v in versions):
            took = min(60 + 2 * sum(v["body"].get("ran") or 30 for v in some), max(20, left() - CLOSING))
            yield t.work("join", r, lambda stop: together(r, goal, self.room(rid), [v["body"] for v in some], aim, took), lambda out: self.carried(rid, {**out, "of": [v["id"] for v in some]}, None, "every case keeps the best result it has had"), took / 2, worth=3.0, chance=0.8, gone=("version", None, None))
        elif (other := self.beside(best, versions)) and self.held(trail, best, other) is None:
            home = self.folder(rid) / "versions"
            yield t.work("compare", r, lambda stop, other=other: G.agreement(home / best["body"]["room"], home / other["body"]["room"], [d["file"] for d in goal["deliver"]]), lambda out, other=other: self.compared(rid, best, other, out), 5.0, worth=3.0, chance=0.95)
        else:
            tried = [v for v in versions if v["body"].get("from") == best["id"]]
            seen_by = next((f for f in reversed(trail) if f["way"] == "check" and f["body"]["of"] == best["id"]), None)
            over = bool(best["body"].get("of")) or not self.worthwhile(r, best, versions, K.READER, left) if best["body"].get("reading") is not None else len(made) > CHANGES or len(tried) >= TRIES
            over |= bool(tried and tried[-1]["status"] == "nothing")          # nothing: whoever writes it does not see the fault, and that is told
            good, unseen = proven(best, aim, r, goal)
            over |= good                            # what has been measured and is good is not changed because somebody would have done it differently
            if seen_by is None and left() > 2 * CLOSING and (unseen or not good) or not over and tried and tried[-1]["seq"] > seen_by["seq"]:
                before = [f"{v['body'].get('change') or 'something else'}: {DIDNT.get(v['status'], 'files were missing')}" for v in tried]
                start = next((v["body"] for v in versions if v["id"] == best["body"].get("from")), None)
                beside = self.held(trail, best, other)
                yield t.work("check", r, lambda stop: review(model, r, goal, best["body"], before, stop, start, beside and beside["answer"], unseen if good else ()), lambda out: self.reviewed(rid, best, out), stage="work", worth=2.0)
                return
            faults = self.faults(best, seen_by)
            if over or not faults or left() < 2 * CLOSING:
                told = next((f for f in reversed(trail) if f["way"] == "draft" and f["body"].get("of") == best["id"]), None)
                yield t.work("deliver", r, None, lambda _: self.deliver(rid, best, told["answer"]), 0.05, worth=4.0, chance=0.99) if told else self.reporting(r, best, trail, model)
            else:
                yield self.writing(r, goal, trail, model, left, best, faults, seen_by["body"]["change"])

    def handed_down(self, r, goal):
        """The program that did the same kind of work before and handed over the same files, with the measure by which it was judged: {"body", "aim", "told"}, or None. The latest comes first, as it has met the most.
        It has to have measured well, or a person has said that its results were right. What somebody has called wrong is not used again."""
        rid, files = r["id"], {d["file"] for d in goal["deliver"]}
        if rid not in self.past:
            some, wrong = [], set()
            for p in self.state.find("request", "kind=? AND id!=?", (r["kind"], rid), "seq DESC", 12) if files else ():
                need = p["need"] or {}
                if {d["file"] for d in need.get("deliver") or ()} != files:
                    continue
                trail = self.thinking.trail(p["id"])
                made = [f for f in trail if f["way"] == "version"]
                best, aim = self.best(made), next((f["body"] for f in reversed(trail) if f["way"] == "target"), None)
                wrong |= {f["body"]["program"] for f in made if f["status"] == "refuted" or f is best and (p["status"] == "refuted" or need.get("again"))}
                if best and p["status"] in ("confirmed", "delivered") and not best["body"].get("plain") and (p["status"] == "confirmed" and not best["body"]["lacking"] or proven(best, aim, p, goal)[0]):
                    some.append({"body": best["body"], "aim": aim if aim and aim.get("source") else None, "told": p["status"] == "confirmed"})
            self.past[rid] = next((x for x in some if x["body"]["program"] not in wrong), None)
        return self.past[rid]

    @staticmethod
    def best(versions):
        """The version that runs and is complete. Among those, the one with the best reading, if they have been measured, and of equals the latest. The plain guess only counts where nothing else runs or reads better."""
        some = [v for v in versions if v["status"] == "found" and not v["body"].get("plain")]
        read = all(v["body"].get("reading") is not None for v in some if not v["body"]["lacking"])
        best, plain = min(some, key=lambda v: (*judged(v["body"]), v["body"]["reading"] if read and not v["body"]["lacking"] else 0, -v["seq"]), default=None), next((v for v in versions if v["status"] == "found" and v["body"].get("plain")), None)
        return plain if plain and (best is None or not best["body"]["lacking"] and (best["body"].get("reading") or 0) > 1) else best

    @staticmethod
    def parts(version, versions):
        """The versions that were put together in this one, the best one first, or else only this one."""
        some = [v for v in versions if v["id"] in (version["body"].get("of") or ())]
        return sorted(some, key=lambda v: v["body"]["reading"] if v["body"].get("reading") is not None else 1e9) or [version]

    @staticmethod
    def begun_as(version, versions):
        """The first versions from which this one has come, by changes or by putting several together."""
        by, out = {v["id"]: v for v in versions}, set()
        for v in Projects.parts(version, versions):
            while v["body"].get("from") in by:
                v = by[v["body"]["from"]]
            out.add(v["id"])
        return out

    @staticmethod
    def beside(best, versions):
        """The best finished version that was made in another way than this one. If it reads far worse, it says nothing about this one: nobody asks somebody for a second opinion whose own treatment has failed."""
        own = Projects.begun_as(best, versions) if best else set()
        other = Projects.best([v for v in versions if v["status"] == "found" and not v["body"]["lacking"] and not v["body"].get("plain") and own.isdisjoint(Projects.begun_as(v, versions))]) if best else None
        far = other and best["body"].get("reading") is not None and (other["body"].get("reading") or 0) > max(GOOD, C.GAP * best["body"]["reading"])
        return None if far else other

    @staticmethod
    def union(best, versions, r, goal):
        """The versions that do better together than the best of them alone, if every case keeps the best of its results. None if there are none."""
        if not best or not best["body"].get("each") or not separable(r, goal):
            return None
        some = Projects.parts(best, versions)
        each = some[0]["body"]["each"]
        for v in some[1:]:
            each = C.merged(each, v["body"]["each"])
        others = [v for v in versions if v["status"] in ("found", "worse") and v["body"].get("each") and not v["body"]["lacking"] and not v["body"].get("plain") and not v["body"].get("of") and v["id"] not in {x["id"] for x in some}]
        for v in sorted(others, key=lambda v: v["body"]["reading"]):
            read = C.promised(each, v["body"]["each"])
            if read is not None and read < GAIN * C.mean(each):
                some, each = [*some, v], C.merged(each, v["body"]["each"])
        return some if len(some) > 1 else None

    @staticmethod
    def stand(best, versions, r, goal):
        """What the work reads as it stands, with the best result that every case has had. None if nothing has been measured."""
        if not best or best["body"].get("reading") is None:
            return None
        each = []
        for v in Projects.union(best, versions, r, goal) or [best]:
            each = C.merged(each, v["body"].get("each"))
        return G.whole(each) if each and separable(r, goal) else G.Read(best["body"]["reading"])

    # ---- which step promises most

    def record(self):
        """What each kind of step has brought in all earlier work: {kind: [steps, what they brought, their seconds]}."""
        return self.state.memo("what helps") or {}

    def worthwhile(self, r, best, versions, kind, left):
        """Does one more step of this kind promise enough, and is there time for it?"""
        return K.choice([kind], self.record(), brought(versions), self.thinking.pace(), lambda s: left() > 1.5 * s + 2 * CLOSING) is not None

    def next(self, r, best, versions, goal, left, apart):
        """The step that promises to lower the reading most for its time, or None if nothing promises enough or nothing is measured. A change goes to whoever wrote the version that reads best. Whoever begins again hears how it went so far."""
        whole_ = self.stand(best, versions, r, goal)
        begun_ = [v for v in versions if not v["body"].get("from") and not v["body"].get("plain") and not v["body"].get("of")]
        if whole_ is None:                          # nothing to go by: two ways are held against each other, as with a second opinion
            took = max([CLOSING, *(v["body"].get("took") or 0 for v in begun_)])
            return AGAIN + self.beginnings(apart and goal["deliver"], begun_)[0] if best and best["body"].get("reading") is None and len(begun_) < WAYS and left() > 1.5 * took + 2 * CLOSING else None
        lead = self.best([v for v in versions if not v["body"].get("plain") and not v["body"].get("of")])
        if settled(whole_, whole_.each or best["body"].get("each") or ()) or lead is None:          # and what will not run at all has had its attempts
            return None
        ran = 2 * sum(v["body"].get("ran") or 0 for v in self.union(best, versions, r, goal) or ())            # putting them together takes time as well
        open_ = not lead["body"].get("done") and not any(v["body"].get("from") == lead["id"] and (v["status"] == "nothing" or v["body"].get("done")) for v in versions)          # nobody is asked again who sees nothing more to change
        return K.choice([*(AGAIN + w for w in self.beginnings(apart and goal["deliver"], begun_)), *([K.CHANGE] if open_ else [])], self.record(), brought(versions), self.thinking.pace(), lambda s: left() > 1.5 * s + 2 * CLOSING + ran)

    @staticmethod
    def held(trail, best, other):
        """What came of holding these two against each other, if that has been done."""
        return next((f for f in reversed(trail) if other and f["way"] == "agreement" and f["body"]["of"] == [best["id"], other["id"]]), None)

    def beginnings(self, apart, tried=()):
        """The ways in which a piece of work can be begun, the one first that has measured best in earlier work. A way that nobody has tried counts as much as one that has done best every other time, so none is written off before it has had its chance.
        tried: how this work has been begun already. A way that would not run comes last, and of equals each use moves one back by a place and a half, so that another idea gets its turn before the same one comes a third time.
        Where no formulas are stated, the work is only taken apart once a whole program has come to nothing."""
        held, used, idle = self.state.memo(f"beginnings {'with' if apart else 'without'} formulas") or {}, [v["body"].get("began") for v in tried], [v["body"].get("began") for v in tried if v["status"] == "failed"]
        return sorted([w for w in BEGINNINGS if w != PARTS or apart or idle], key=lambda w: (idle.count(w), -(held.get(w, (0, 0))[0] + 1) / (held.get(w, (0, 0))[1] + 2), BEGINNINGS.index(w) + 1.5 * used.count(w)))

    def beginning(self, r, goal, trail, model, left, apart, way=None):
        """The work, begun in this way, or else in the one that has done best in earlier work and has not failed here."""
        way = way or self.beginnings(apart and goal["deliver"], [v for v in trail if v["way"] == "version" and not v["body"].get("from") and not v["body"].get("plain") and not v["body"].get("of")])[0]
        return self.drafting(r, goal, trail, model, left) if way == PARTS else self.writing(r, goal, trail, model, left, began=way)

    def weighed(self, trail, apart):
        """Which way of beginning a piece of work has come out best is counted, so that the next one begins with what has worked and not with what somebody holds to be right."""
        by, best = {v["id"]: v for v in trail if v["way"] == "version"}, {}
        for v in by.values():
            start, read = v, v["body"].get("reading")
            while start["body"].get("from") in by:
                start = by[start["body"]["from"]]
            if (way := start["body"].get("began")) and (read is not None and v["status"] == "found" or v["status"] == "failed"):
                read = 1e9 if read is None else read
                best[way] = min(read, best.get(way, read))
        if len(best) > 1 and min(best.values()) < 1e9:
            name = f"beginnings {'with' if apart else 'without'} formulas"
            held, least = self.state.memo(name) or {}, min(best.values())
            self.state.memo(name, {**held, **{w: [held.get(w, (0, 0))[0] + (x <= least / GAIN), held.get(w, (0, 0))[1] + 1] for w, x in best.items()}})
        return best

    @staticmethod
    def faults(version, seen_by):
        """What is known to be wrong with a version, the measured things first."""
        return [*version["body"]["lacking"], *(version["body"].get("unlike") or ()), *((seen_by["body"]["faults"] or ([] if seen_by["body"].get("sound") else [seen_by["body"]["verdict"]])) if seen_by else ())]

    def drafting(self, r, goal, trail, model, left):
        """The next step towards a first version: the work is taken apart, and every function is written, tried out on real values, written again by somebody else, and settled before the next one begins."""
        t, rid, need = self.thinking, r["id"], r["need"] or {}
        plotted = next((f for f in reversed(trail) if f["way"] == "outline"), None)
        if plotted is None:
            work = t.work("take apart", r, lambda stop: outline(model, r, goal, t.found(trail)[0], t.lessons(r), stop, lambda words: setattr(work, "now", words)), lambda out: self.outlined(rid, out), worth=4.0, gone=("outline", None, None))
            return work
        if not plotted["body"].get("parts"):        # it could not be taken apart, so it is written in one piece
            return self.writing(r, goal, trail, model, left, began=PARTS)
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
                work = t.work("write part", r, lambda stop: part(model, r, goal, made, p, before, held.get(FIRST), self.room(rid), lessons, stop, seconds, libraries), lambda out: self.wrote(rid, made, p, turn, out), stage="main" if name == "main" else str(turn), worth=4.0)
                work.now = f"writing `{name}`, {'part' if name != 'main' else 'the last part,'} {len(before) + 1} of {len(made['parts'])}, {'a second time without looking at the first' if turn == SECOND else 'and trying it out on real values'}"
                return work
            if (held.get(SECOND) or {}).get("differ") and LAST not in held:
                return t.work("decide", r, lambda stop: decided(model, r, goal, made, p, held[FIRST], held[SECOND], stop), lambda out: self.wrote(rid, made, p, LAST, out), worth=4.0)
            before.append((held.get(LAST) or held[FIRST])["source"])
        return self.writing(r, goal, trail, model, left, draft=(made["method"], assembled(made, dict(zip((p["name"] for p in made["parts"]), before)))))

    def writing(self, r, goal, trail, model, left, start=None, faults=(), change="", draft=None, began=ORDERED):
        """The program for the whole work, from nothing, from the parts that were written, or as a change to a version that runs."""
        t, rid = self.thinking, r["id"]
        if start is None or self.whose.get(rid) != start["id"]:          # a dialogue about another program would only confuse whoever goes on with this one
            self.talks.pop(rid, None)
        talk, found = self.talks.setdefault(rid, []), t.found(trail)[0]
        order = {"program": start["body"]["program"], "faults": list(faults), "change": change, "reading": start["body"].get("reading"), "ways": start["body"].get("ways")} if start else None
        made = [v for v in trail if v["way"] == "version"]
        broken = [v for v in made if v["status"] == "failed" and not v["body"].get("of")] if start is None else []
        before = [f"An earlier attempt did not work: {v['body'].get('method')}\nIt ended with: {v['body'].get('error')}\nChoose a simpler way." for v in broken if v["body"].get("began") != KNOWN][-1:]
        before += [HANDED.format(error=T.shown(str(v["body"].get("error")), 400), program=T.shown(v["body"]["program"], 9000)) for v in broken if v["body"].get("began") == KNOWN]
        aim = next((f["body"] for f in reversed(trail) if f["way"] == "target"), None)
        aim, best = aim if aim and aim.get("source") else None, self.best(made)            # one that was laid aside is not used again
        whole_, some = self.stand(best, made, r, goal) if aim else None, self.union(best, made, r, goal) or [best]
        if start:
            before += [f"This change to the program has been tried already and did not lower the measure: {T.brief(v['body']['change'], 300)}" for v in made if v["body"].get("from") == start["id"] and v["body"].get("change") and v["status"] != "failed"][-3:]
        else:
            ways = [v for v in made if v["status"] != "failed" and not v["body"].get("from") and not v["body"].get("of")]
            for v in [*(v for v in ways if v["body"].get("plain")), *[v for v in ways if not v["body"].get("plain")][-2:]]:
                read = v["body"].get("reading")
                if v["body"].get("plain"):
                    before += [PLAINLY.format(what=aim["what"], program=T.shown(v["body"]["program"], 3000))] if aim and began != FREE else []
                    continue
                before.append(OTHERWISE.format(method=T.brief(v["body"].get("method") or "", 500), reading=f"Its results read {read:.4g}, where 0 would be perfect and 1 is a plain guess: {aim['what']}\n" if read is not None and aim else ""))

        so_far, record, pace = brought(made), self.record(), t.pace()
        others = [AGAIN + w for w in self.beginnings(stated(r["text"]) and goal["deliver"])]
        worth = lambda tries: K.choice([K.CHANGE, *others], record, [*so_far, *tries], pace, lambda s: left() > 1.5 * s + 2 * CLOSING) == K.CHANGE

        def carry(stop):
            since, room, told_ = time(), self.room(rid), before
            if start is None and whole_ is not None and (cases := responses(whole_, room)):
                told_ = [ALREADY.format(method=T.brief(some[0]["body"].get("method") or "", 700) if len(some) == 1 else " ".join(f"({i}) {T.brief(v['body'].get('method') or '', 300)}" for i, v in enumerate(some, 1)), what=aim["what"], reading=float(whole_), cases=cases)]
            out = write(model, r, goal, room, [*t.lessons(r), *self.practice(), *told_], talk, stop, left, order, found, draft, aim=aim, free=began == FREE and not start, stand=whole_ if made and not all(v["body"].get("plain") for v in made) else None, worth=worth)
            return {**out, "took": time() - since, **({} if start else {"began": PARTS if draft else began})}
        return t.work("carry out", r, carry, lambda out: self.carried(rid, out, start, change), stage="change" if start else "draft" if draft else "", worth=4.0, gone=("version", None, None))

    def reporting(self, r, best, trail, model):
        goal, seen_by = {k: (r["need"] or {}).get(k) or [] for k in ("deliver", "rules")}, next((f for f in reversed(trail) if f["way"] == "check" and f["body"]["of"] == best["id"]), None)
        r.setdefault("files", next((f["body"]["files"] for f in trail if f["way"] == "survey"), []))
        aim = next((f["body"] for f in reversed(trail) if f["way"] == "target"), None)
        return self.thinking.work("report", r, lambda stop: report(model, r, goal, best["body"], self.faults(best, seen_by), stop, measured(best, aim, r, goal)), lambda out: bool(self.thinking.note(r["id"], "draft", None, answer=out.strip(), body={"of": best["id"], "ground": "tried out", "from": [], "repeats": True})), worth=3.0)

    # ---- what came of it

    def outlined(self, rid, out, why=None):
        with self.state.together():
            missing = [f"{x['what'].rstrip('.')} ({n})" for n, x in (out.get("names") or {}).items() if granted(x)]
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
        said, anew = out.get("why") or (None if turn != SECOND else "It gives something else than the first." if out["differ"] else "It gives the same as the first."), out.pop("anew", None) or {}
        with self.state.together():
            for name, source in anew.items():       # the cause lay in one that was finished before
                self.thinking.note(rid, "part", name, step=LAST, answer=f"Put right, because {p['name']} came out far beyond what is to be expected with the one before.", body={"source": source, "turn": LAST, "sources": []})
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
                             steps=[{"how": how, "what": x, "turn": 0} for how in ["look up papers" if self.thinking.places("look up papers") else "look up"] for x in out["look"] if x.strip() and self.thinking.places(how) and self.helpful()], turn=0, measurable=False)
            self.state.set("request", rid, truth={**(self.mind._request(rid)["truth"] or {}), "still unknown": out["unknown"]}, change={"missing": " ".join(out["unknown"]) or "The work has to be done."},
                           success={"criteria": [*(f"{d['file']}: {d['holds']}" if d["holds"] else d["file"] for d in out["deliver"]), *out["rules"]] or ["It answers what was asked, and it is right."],
                                    "judged by": ["whether the program runs and every file is there in the form that was asked for", "two people writing each function apart from each other, and whether both give the same on your data", "a reader who did not write the program", "your report of what was right"]})
            self.thinking.note(rid, "understanding", out["asks"], body={"steps": [{"how": "look up", "what": x} for x in out["look"]]})
        return True

    def aimed(self, rid, out):
        """The measure stands in the shared state before there is anything to measure."""
        with self.state.together():
            if not self.thinking.going(rid):
                return False
            first = out.pop("first", None)
            self.thinking.note(rid, "target", out.get("what"), status="nothing" if "none" in out else "found", answer=out.get("none"), body=out)
            if first:
                self.carried(rid, first, None, "the plainest way that came to mind")
            if "none" not in out:
                success = self.mind._request(rid)["success"] or {}
                self.state.set("request", rid, success={**success, "judged by": [f"a measure that was settled before there were any results: {out['what']}", *(success.get("judged by") or ())]})
        return True

    def tried_out(self, model, r, goal, found, aim, version, versions, stop):
        """The instrument, tried out on work that somebody has done. If another one comes of it, everything else is measured again, so that all readings are on one scale."""
        home = self.folder(r["id"]) / "versions"
        out = G.calibrated(model, asked_to_measure(r, goal, found), aim, home / version["body"]["room"], [d["file"] for d in goal["deliver"]], version["body"]["program"], lambda: self.room(r["id"], "bare"), stop, functions(r), SPEECH)
        if "none" in out or out["source"] == aim["source"]:
            return out
        return {**out, "others": {v["id"]: G.reading(home / v["body"]["room"], out, v["body"]["program"])[0] if v["body"].get("room") else None for v in versions if v["body"].get("reading") is not None and v["id"] != version["id"]}}

    def calibrated(self, rid, version, out):
        """An instrument that does not notice spoiled results is laid aside, and then nothing has been measured."""
        with self.state.together():
            if "none" in out:
                self.thinking.note(rid, "target", None, status="nothing", answer=out["none"], body=out)
                for v in [f for f in self.thinking.trail(rid) if f["way"] == "version" and f["body"].get("reading") is not None]:
                    self.state.set("finding", v["id"], body={**v["body"], "reading": None, "each": [], "factors": []})
                return True
            seen_, others = G.sees(out["reading"], out["spoiled"]), out.pop("others", {})
            self.thinking.note(rid, "target", out["what"], answer=f"It reads {out['reading']:.4g}{', where a plain guess gets 1' if out.get('base') else ''}. With results spoiled on purpose it reads {', '.join('nothing' if x is None else f'{x:.4g}' for x in out['spoiled'].values())}.", body={**out, "sees": seen_})
            for v in [f for f in self.thinking.trail(rid) if f["id"] in {version["id"], *others}]:
                read = {**others, version["id"]: out["reading"]}[v["id"]]
                self.state.set("finding", v["id"], body={**v["body"], "reading": read, "each": list(getattr(read, "each", ()))})
        return True

    def compared(self, rid, best, other, out):
        """Two versions made in different ways, held against each other."""
        same, differ = [k for k, x in out.items() if x is None], {k: x for k, x in out.items() if x is not None}
        said = SAME.format(same=", ".join(same[:20]) or "nothing", differ="; ".join(f"{k} ({x})" for k, x in list(differ.items())[:12]) or "nothing") if out else "There is nothing in both that could be held against each other."
        with self.state.together():
            self.thinking.note(rid, "agreement", T.brief(other["body"].get("method") or "", 300), answer=said, body={"of": [best["id"], other["id"]], "same": same, "differ": differ})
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
            earlier = [f for f in self.thinking.trail(rid) if f["way"] == "version"]
            before = self.best(earlier)
            self.learn(out.pop("slips", ()))
            kind = (K.READER if change else K.CHANGE) if start else AGAIN + (out.get("began") or ORDERED) if any(v["status"] == "found" and not v["body"].get("plain") for v in earlier) else None
            course = [] if out.get("of") or out.get("plain") else [[k or kind, x, s] for k, x, s in out.get("course") or [(None, 0.0, out.get("took") or 0.0)]]           # the first program of all is not weighed against anything
            beside = out.pop("beside", ())
            vid = self.thinking.note(rid, "version", T.brief(change, 300) or None, status="failed" if not out["ok"] else "nothing" if start and out["program"] == start["body"]["program"] else "found", body={**{"lacking": []}, **out, "course": course, "from": start and start["id"], "change": change, "ground": "tried out"})
            self.whose[rid] = vid
            for b in beside:                        # better for some cases and worse for others: those that it has helped keep that
                self.thinking.note(rid, "version", T.brief(b["method"], 300) or None, status="worse", body={"lacking": [], "attempts": 0, **b, "from": vid, "change": b["method"], "ground": "tried out"})
            if (self.mind._request(rid)["need"] or {}).get("again"):
                self.state.amend("request", rid, "need", again=False)
                if out["ok"] and before:            # what the person has refused is no longer what others are measured against
                    self.state.set("finding", before["id"], status="refuted")
                    before = None
            best = self.best([f for f in self.thinking.trail(rid) if f["way"] == "version"])
            if best and best["id"] == vid:
                self.lay_ready(rid, best)
        return bool(best and best["id"] == vid)

    def taken_up(self, rid, out, known):
        """The program of the earlier work has been run on the new data. Whoever said that its results were right has judged the program better than anybody who reads it could."""
        kept = self.carried(rid, out, None, "")
        if out["ok"] and known["told"] and (vid := self.whose.get(rid)):
            said = "The person has said that its results were right in earlier work of the same kind."
            self.thinking.note(rid, "check", None, status="passed", answer=said, body={"sound": True, "faults": [], "verdict": said, "change": "", "worse": False, "of": vid, "by": "the person, in earlier work of the same kind"})
        return kept

    def reviewed(self, rid, version, out):
        faults = [x for x in out["faults"] if x.strip()]
        if out["worse"] and version["body"].get("from") and version["body"].get("reading") is None:            # the one before it lies ready again. Where something is measured, that decides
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
            beside = self.held(trail, best, self.beside(best, [f for f in trail if f["way"] == "version"]))
            same, differ = (beside["body"][k] for k in ("same", "differ")) if beside else ([], {})
            faults = [*(["Nothing that I tried was better than the plainest way that came to mind, so the files come from that one."] if body.get("plain") else []), *self.faults(best, seen_by), *(f"{x}." for x in body.get("strange") or ()), *([f"Another method gave something else for {'; '.join(f'{k} ({x})' for k, x in list(differ.items())[:6])}."] if differ else [])]
            aim = next((f["body"] for f in reversed(trail) if f["way"] == "target"), {})
            well, unseen = proven(best, aim, request, {k: need.get(k) or [] for k in ("deliver", "rules")})
            faults += [f"My measurement does not notice when something is wrong with {', '.join(unseen)}. That part has only been read through."] if well and unseen else []
            sound = bool(seen_by and seen_by["body"]["sound"]) or well and not unseen
            again = [f["body"]["differ"] for f in trail if f["way"] == "part" and f["body"]["turn"] == SECOND]
            twice, unlike = bool(again), sum(bool(x) for x in again)
            agreed = len(same) / (len(same) + len(differ)) if same else 0.0
            pattern = " + ".join(["the plainest guess" if body.get("plain") else "a program for the whole work", *(["it did the same work before"] if body.get("began") == KNOWN else []), *(["written twice"] if twice else []), *(["another method agrees"] if agreed >= 0.9 else []), *(["a reader accepts it"] if sound else []), *(["it measures well"] if well else [])])
            parts = {f["what"]: f["body"] for f in trail if f["way"] == "part"}           # the latest of every function
            sources = [x for f in trail if f["way"] == "look up" and f["status"] == "found" for x in f["body"]["sources"]] + [x for b in parts.values() for x in b.get("sources") or ()]
            runs = sum(f["body"].get("attempts") or 0 for f in trail if f["way"] == "version")
            method = " ".join(x for x in (
                "The program that did the same kind of work before was run on your files, as it stands." if body.get("began") == KNOWN else f"I wrote a program, ran it on your files and mended or changed it {runs - 1} times." if runs > 1 else "I wrote a program and ran it on your files.",
                f"It does the work in {len(body['of'])} ways, and every case keeps the result that fits its data best." if body.get("of") else "",
                f"Every function was tried out on its own. {len(again)} that have to follow an exact rule were written twice, and {unlike or 'none'} of them did not give the same{' and had to be decided' if unlike else ''}." if twice else "",
                f"Before there were any results I settled how they are measured: {aim['what']} The reading is a share, where 0 would be perfect and 1 is what a plain guess gets. They read {body['reading']:.3g}{', and spoiled on purpose ' + ', '.join('nothing at all' if x is None else f'{x:.3g}' for x in aim['spoiled'].values()) if aim.get('spoiled') else ''}." if aim.get("source") and body.get("reading") is not None else "",
                f"I did the work a second time by another method. {beside['answer']}" if beside else "",
                f"{'' if body.get('began') == KNOWN else 'A reader who did not write it says: '}{seen_by['body']['verdict']}" if seen_by else "") if x)
            text = said or f"The files are ready, but there was no time to write an account of them. The program printed:\n{T.shown(body['out'].strip(), 2500)}"
            self.mind.answer(request, text, {"standing": "thought out", "ground": pattern, "method": method.strip(), "sources": list(dict.fromkeys(f"{x['title']} ({x['date']}) {x['url']}" for x in sources)) or ["Project memory"], "result": None, "lines": [],
                             "checked": {"by": "a reader who did not write the program", "passed": bool(seen_by["body"]["sound"])} if seen_by else {"by": "a measurement that was settled before there were any results, and that has noticed spoiled ones", "passed": True} if well else None, "lessons": need.get("lessons") or [], "searched": [], "doubts": faults},
                             round(self.thinking.experience.usual(pattern, 0.05 if body.get("plain") else 0.2 + 0.15 * twice + 0.3 * max(agreed, well) + 0.25 * sound), 3), None, "What is weak in it: " + " ".join(faults[:4]) if faults else None)
            for held in (self.talks, self.whose, self.past):
                held.pop(rid, None)
            if aim.get("source") and body.get("reading") is not None:
                for v in [v for v in trail if v["way"] == "version" and v["body"].get("course") and not v["body"].get("counted")]:
                    self.state.memo("what helps", K.counted(self.record(), [x for x in v["body"]["course"] if x[0]]))
                    self.state.set("finding", v["id"], body={**v["body"], "counted": True})
                read = sorted((v["body"] for v in trail if v["way"] == "version" and v["body"].get("reading") is not None and not v["body"].get("plain") and (v["id"] == best["id"] or not v["body"].get("from"))), key=lambda b: b["reading"])
                self.weighed(trail, stated(request["text"]))
                self.thinking.experience.measured(request, [(b["method"], b["reading"], b.get("program") or "") for b in read if b.get("method")], [g for v in trail if v["way"] == "version" for g in v["body"].get("gains") or ()])
        return True
