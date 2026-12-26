"""Tables on a page, read by where their words stand.

A lab sheet is read across from the name of the test and down from the head of the column, and a value that is phoned through goes with both: which test, which sample, what it read. The text of a page keeps the
rows of a table and loses its columns: a head that stands on two lines is no name any more, a blank cell moves every later number one place to the left, and the ninth number of a row belongs to nobody. Asked to
set one column against another, EIC then took its figures from a table whose running text happened to name what was asked for, and compared the wrong things. Here every number gets the name of its column back
before anybody reads the page, by a program and from nothing but where the words stand: numbers that print in the same place down a table are one column, and what prints above that place is its name.

Nothing is laid out that is not certain: a table of few columns reads well enough by counting, and a head that names two columns alike, a column without a name, a name without a word in it, rows that do not
fall into the columns, or running text beside the table leave the page as it was. This file imports nothing of EIC, because it runs in the sealed room, where the file that somebody sent is opened."""
import re

CELL = re.compile(r"^[(\-–−+$€£]*\d[\d,]*(?:\.\d+)?%?\)?$|^N/?[MA]$|^n/?a$|^[-–—]$", re.I)      # a number as tables write it, or the mark that there is none
OVER = "Heading of the table below: "   # how the line begins that says which table it is: what stands above its columns, as far as it belongs to the table
HEAD = "Columns of the table below: "   # how the line begins that names the columns of a table that is laid out
ROW = re.compile(r": \[[A-Z]\] \S")     # a row of such a table: its name, and each number behind the letter of its column
KEYS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NEAR, APART, WRAP = 0.35, 0.33, 0.75    # in heights of a letter: how far the words of one line differ in height, how far the words of one heading stand apart, how close a name in two lines stands to its numbers
SHARE, WITHIN, JUMP = 0.15, 0.8, 2.5    # the share of a table's rows that print in a place for it to be a column; the share of a heading between two columns that stands on one side to name it; the white above a line, in heights, beyond which nothing heads a table
ROWS, MOST, WHOLE = 3, 4000, 0.8                # the rows a table has at least, the words of a page beyond which nobody lays it out, and the share of its rows that have to fall into its columns
WIDE, LONG, FAR = 6, 60, 10000.0                # the named columns from which on a table is laid out: asked for 14 cells of three real tables, the language model read 2 of 4 rightly off the plain text at six columns and 4 of 4 off the laid-out text, 3 and 4 of 4 at eight, 2 and 6 of 6 at twelve; the letters beyond which a head is no name; and how far from the corner of a page a word can stand
GUTTER, BESIDE, NEXT = 1.5, 0.8, 6              # the white, in heights of a letter, that parts two columns of running text; the share of the lines with words on both sides of a place that leave it white for it to be such a white; and how many lines above and below a table show how the page is set there


def tall(word):
    return max(word.get("bottom", 0.0) - word["top"], 0.0) or 7.0


def lines(words):
    """The words of a page line by line, from the top down and from left to right. words: [{"text", "x0", "x1", "top", "bottom"}]."""
    out = []
    for w in sorted(words, key=lambda w: (w["top"], w["x0"])):
        if out and abs(out[-1][0]["top"] - w["top"]) <= NEAR * tall(w):
            out[-1].append(w)
        else:
            out.append([w])
    return [sorted(line, key=lambda w: w["x0"]) for line in out]


def runs(line):
    """The words of a line that stand together as one heading or one piece of text: [(left, right, text)]."""
    out = []
    for w in line:
        if out and w["x0"] - out[-1][1] <= APART * tall(w):
            out[-1] = (out[-1][0], w["x1"], f"{out[-1][2]} {w['text']}")
        else:
            out.append((w["x0"], w["x1"], w["text"]))
    return out


def plain(line):
    return " ".join(w["text"] for w in line)


def cells(line):
    """How many of its last words are numbers."""
    n = 0
    while n < len(line) and CELL.match(line[-1 - n]["text"]):
        n += 1
    return n


def spans(page):
    """The tables of a page: [(first line, line after the last, {a line of numbers only: the lines that hold its name})]. A table is a run of lines that end in at least two numbers. A name that did not fit on the
    line of its numbers belongs to that line, and one line without numbers between two rows is a heading within the table."""
    count, n = [cells(line) for line in page], len(page)
    row = [c >= 2 for c in count]
    name = {}                                   # a line without numbers -> the line of numbers that it names
    for i in range(n):
        if row[i] and count[i] == len(page[i]):
            for k in (i - 1, i + 1):
                if 0 <= k < n and not count[k] and abs(page[k][0]["top"] - page[i][0]["top"]) <= WRAP * tall(page[i][0]):
                    name[k] = i
    out, start = [], None
    for i in range(n + 1):
        inside = i < n and (row[i] or i in name)
        heading = i < n and not inside and not count[i] and start is not None and 0 < i < n - 1 and (row[i - 1] or i - 1 in name) and (row[i + 1] or i + 1 in name)
        if inside or heading:
            start = i if start is None else start
        elif start is not None:
            if sum(row[start:i]) >= ROWS:
                out.append((start, i, {r: [k for k in sorted(name) if name[k] == r] for r in set(name.values()) if start <= r < i}))
            start = None
    return out


def columns(rows):
    """Where the columns of a table stand, from left to right: [(left, right)]. A column is a place in which enough of the rows print a number, so that a single number that reaches across does not join two."""
    numbers = [(w["x0"], w["x1"]) for row in rows for w in row[len(row) - cells(row):]]
    if not numbers:
        return []
    low, high = int(min(a for a, _ in numbers)), int(max(b for _, b in numbers)) + 2
    cover = [0] * (high - low)
    for a, b in numbers:
        for x in range(int(a) - low, min(int(b) - low + 1, len(cover))):
            cover[x] += 1
    need, out, at = max(2, -(-len(rows) * SHARE // 1)), [], None
    for x, c in enumerate([*cover, 0]):
        if c >= need and at is None:
            at = x
        elif c < need and at is not None:
            out.append((low + at, low + x))
            at = None
    return out


def column_of(word, cols):
    """The column in which a number prints, or None where it prints in none or reaches into more than one: numbers that were printed without a white between them come as one word, and belong to no column."""
    over = [i for i, (a, b) in enumerate(cols) if min(word["x1"], b) - max(word["x0"], a) > 1.0]
    return over[0] if len(over) == 1 else None


def heads(page, start, floor, cols, quiet=1):
    """The name of each column from the lines above a table, what those lines say besides, and the first line that belongs to the table: ([name], [line of text], line). What stands over the numbers of one
    column is part of its name. A heading over the numbers of several columns names none of them. What stands to the left of all columns heads the names of the rows, and a line that runs from there on over the
    columns is the title, above which nothing belongs to the table; neither does anything above a wide white. A heading that is wider than its column stands apart from the one before it is no name of one
    column either, wherever its middle happens to stand."""
    white = cols[1][0] - cols[0][1]
    slots = [((cols[i - 1][1] + cols[i][0]) / 2 if i else cols[0][0] - white, (cols[i][1] + cols[i + 1][0]) / 2 if i + 1 < len(cols) else cols[i][1] + white) for i in range(len(cols))]
    names, rest, idle, top = [[] for _ in cols], [], 0, start
    for k in range(start - 1, floor - 1, -1):
        if page[k + 1][0]["top"] - page[k][0]["top"] > JUMP * tall(page[k + 1][0]):
            break
        left, took, title = [], False, False
        for a, b, text in runs(page[k]):
            over = [i for i, (lo, hi) in enumerate(cols) if min(b, hi) - max(a, lo) > 1.0]
            over = over * 2 if len(over) == 1 and over[0] and b - a > cols[over[0]][1] - cols[over[0] - 1][1] + 2.0 else over
            share = [max(0.0, min(b, hi) - max(a, lo)) / max(b - a, 1.0) for lo, hi in slots]
            if a < cols[0][0] - 2 * white and b > cols[0][0]:
                title = True
            elif len(over) == 1 or not over and b > cols[0][0] and max(share) >= WITHIN:
                names[over[0] if over else share.index(max(share))].insert(0, text)
                took = True
            else:
                took = took or len(over) > 1
                left.append(text)
        if title:                                   # the title is the first line of its table
            rest.insert(0, plain(page[k]))
            top = k
            break
        idle = 0 if took else idle + 1
        if idle > quiet:                            # quiet: how many lines in a row that name no column still belong to the table
            break
        top = k
        if left:
            rest.insert(0, " ".join(left))
    return [" ".join(n) for n in names], rest, top


def beside(page, near, left, right):
    """Does running text stand beside a table? Then a white runs down the page between where the names of its rows begin and where its numbers begin, in the lines next to it that are no part of any table:
    the page is set in columns there, and what stands to the left of that white is another column of the page and names no row."""
    whites, both = {}, {}
    for k in near:
        line = page[k]
        for x in range(int(left) + 1, int(right)):
            if any(w["x1"] < x for w in line) and any(w["x0"] > x for w in line):
                both[x] = both.get(x, 0) + 1
        for a, b in zip(line, line[1:]):
            if b["x0"] - a["x1"] > GUTTER * tall(a):
                for x in range(max(int(a["x1"]) + 1, int(left) + 1), min(int(b["x0"]), int(right))):
                    whites[x] = whites.get(x, 0) + 1
    return any(n >= 3 and n >= BESIDE * both[x] for x, n in whites.items())


def laid(words):
    """The text of a page with every number of its wide tables under the name of its column, or None where the page has no table whose columns can be named for certain."""
    if not words or len(words) > MOST or not all(-FAR < w[k] < FAR for w in words for k in ("x0", "x1", "top")):
        return None
    page = lines(words)
    out, at, last, done, below = [], 0, None, False, 0
    tables = spans(page)
    rowed = {k for start, end, _ in tables for k in range(start, end)}
    for start, end, named_by in tables:
        above, below = below, end                            # what names a table's columns stands below the table before it, whether that one was laid out or not
        rows = [k for k in range(start, end) if cells(page[k]) >= 2]
        cols = columns([page[k] for k in rows])
        if len(cols) < 2:
            continue
        names, rest, top = heads(page, start, above, cols)
        if not any(names) and last is not None:              # a table below another one that goes by the same columns
            names = [next((n for c, n in zip(*last) if abs(c[1] - col[1]) <= 6.0), "") for col in cols]
            again = heads(page, start, above, cols, start - above)         # it has no names of its own to climb by: what stands between the two tables, up to a wide white or a line across the columns, is its heading.
            rest, top = (rest, top) if any(again[0]) else again[1:]        # "Earlier years" is all that tells it from the table above. Where a line between them names one column, nobody guesses
        named = [i for i, n in enumerate(names) if n]
        if not WIDE <= len(named) <= len(KEYS) or named != list(range(named[0], len(cols))) or len({names[i] for i in named}) < len(named) or any(len(names[i]) > LONG or not re.search(r"[^\W\d_]", names[i]) for i in named):
            continue                                         # a column without a name in the middle or at the end, two of one name, or a name that is none: nobody guesses what they hold
        names_at = min((w["x0"] for k in range(start, end) for w in page[k]), default=cols[0][0])
        if beside(page, [k for k in (*range(max(0, top - NEXT), top), *range(end, min(len(page), end + NEXT))) if k not in rowed], names_at, cols[0][0]):
            continue                                         # running text stands beside it: nobody sorts out which words are the names of its rows
        key = {i: KEYS[k] for k, i in enumerate(named)}
        before, out = out, []
        base, parts, fell = "", {k for ks in named_by.values() for k in ks}, 0
        for k in range(start, end):
            line = page[k]
            if k in parts:
                continue
            if k not in rows:                                # a heading within the table
                out.append(plain(line))
                continue
            n, placed = cells(line), {}
            for w in line[len(line) - n:]:
                i = column_of(w, cols)
                if i is None or i in placed:
                    placed = None
                    break
                placed[i] = w["text"]
            label = line[:len(line) - n] or [w for p in named_by.get(k, []) for w in page[p]]
            base = plain(label) or base                      # a row without a name of its own goes on under the name of the row above
            own = "" if placed is None else " ".join([base, *(placed[i] for i in sorted(placed) if i not in key)]).strip()
            if not own or not any(i in key for i in placed):  # a number that stands in no column, or numbers that nothing names: the line stays as it was
                out.append(" ".join([*(plain(page[p]) for p in named_by.get(k, []) if p < k), plain(line), *(plain(page[p]) for p in named_by.get(k, []) if p > k)]))
                continue
            out.append(f"{own}: " + " ".join(f"[{key[i]}] {placed[i]}" for i in sorted(placed) if i in key))
            fell += 1
        if fell < WHOLE * len(rows):              # too few of its rows fall into these columns: it is no table of this kind, and its lines stay as they were
            out = before
            continue
        out = [*before, *(plain(line) for line in page[at:top]), *([OVER + " / ".join(rest)] if rest else []), HEAD + "; ".join(f"[{key[i]}] {names[i]}" for i in named), *out]
        last, at, done = (cols, names), end, True
    return "\n".join([*out, *(plain(line) for line in page[at:])]) if done else None
