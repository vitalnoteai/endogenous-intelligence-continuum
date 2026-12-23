"""Work out the structure of text from the text itself.

Given several strings of one kind, `infer` returns the shortest description it can find: fixed
wording, numbers, lists, tables, records and repeated sentence forms. The same description reads a
new request into typed values and writes an answer back in the format the examples use. Nothing
here knows what any request is about.
"""
import re
from collections import Counter
from copy import deepcopy
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP, ROUND_UP, Decimal, InvalidOperation
from functools import lru_cache
from math import log2
from os.path import commonprefix
from time import monotonic

from .values import WIDE, cleaned, coerce, fill, known, near, unify

NUMBER = r"0[xb][0-9a-fA-F]+|\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+(?:[eE][+-]?\d+)?|\d{1,4000}(?!\d)(?:[eE][+-]?\d+)?"       # anything longer is text
TOKEN = re.compile(rf"(?<![\w)\]])[-+](?:{NUMBER})(?!\w|\.\d)|(?:{NUMBER})(?![^\W_]|\.\d|,\d{{3}}(?!\d))|[^\W\d_]+"
                   r"|(?:(?<![\w)\]])[-+])?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|[^\S\n]+|\n|[^\w\s]|_")         # the last kind of number has a letter or another point right behind it
POINT = re.compile(r"(?<![\d.])\d+\.\d+(?![\d.])")
WHOLE = re.compile(rf"[-+]?(?:{NUMBER})\Z")
RUN = re.compile(r"[^\w]+")
OPEN = {"[": "]", "(": ")", "{": "}"}


GROUPED = re.compile(r"[1-9]\d{0,2}(?:,\d{3})+(?:\.\d+)?")               # 1,200 or 1,200.50
COMMA = re.compile(r"\d+,\d+|[1-9]\d{0,2}(?:\.\d{3})+(?:,\d+)?")         # 12,5 or 1.234,50, and also 1,200 and 1.234 where commas are known to mark decimals
STYLE = re.compile(r"(,?)([a-z]+)(\d*)(?::([a-z]+))?")
FIGURE = re.compile(r"[-+]?\d[\d.,]*(?:[eE][-+]?\d+)?")
ROUNDINGS = {None: ROUND_HALF_UP, "even": ROUND_HALF_EVEN, "down": ROUND_DOWN, "up": ROUND_UP}
SAME = {0x2212: "-", 0xa0: " ", 0x202f: " ", 0x2009: " "}                 # a typographic minus and the spaces typesetters use
MARK = "\u00a7"
LABEL = re.compile(r"(?<!\d)\d++(?=[.):])")
LETTER = re.compile(r"[^\W\d_]")
PLACES = 3          # in a request, items that always number this many or fewer each have their own meaning


class Mismatch(ValueError):
    """A string does not follow the inferred structure."""


def plainly(text):
    """The same text with the minus and the spaces a keyboard has."""
    return text.translate(SAME)


def amount(text, comma=False):
    """The value of a number as people write it.

    Commas that leave groups of three digits only group them. Any other single comma marks decimals, so
    "12,5" is twelve and a half and never 125. "1,200" could be either. comma says that the numbers
    beside it use the comma for decimals.
    """
    sign, body = re.match(r"([-+]?)(.*)", text, re.S).groups()
    body = body.rstrip(",")
    if GROUPED.fullmatch(body) and not (comma and body.count(",") == 1 and "." not in body):
        body = body.replace(",", "")
    elif "," in body or body.count(".") > 1 or comma and COMMA.fullmatch(body):
        if not COMMA.fullmatch(body):
            raise Mismatch("not a number")
        body = body.replace(".", "").replace(",", ".")
    try:
        return Decimal(sign + body)
    except InvalidOperation:
        raise Mismatch("not a number") from None


def relabel(text):
    """Replace running labels such as 'Input 1:', 'Input 2:' by one mark so repeats look alike."""
    runs, opened, seen = {}, 0, 0
    for m in LABEL.finditer(text):
        after = text[m.end():m.end() + 1]
        opened, seen = max(0, opened + text.count("(", seen, m.start()) - text.count(")", seen, m.start())), m.start()
        if after == "." and text[m.end() + 1:m.end() + 2].isdigit() or len(m.group()) > 9:
            continue
        end = begin = m.start() - (text[m.start() - 1:m.start()] == " ")        # the word before the number, if one stands there
        while begin and LETTER.match(text, begin - 1):
            begin -= 1
        head = text[begin:m.start()] if begin < end else "\n" if m.start() == 0 or text[m.start() - 1] == "\n" else None
        if after == ")" and not opened and text[max(0, m.start() - 1):m.start()].isspace():
            head = "\n"            # it closes no bracket, so all it can do is number an item, whatever stands before it
        if head is not None:
            runs.setdefault((head, after), []).append((m.start(), m.end(), int(m.group())))
    cuts = []
    for spots in runs.values():
        first = spots[0][2]
        if len(spots) >= 2 and first in (0, 1) and [n for _, _, n in spots] == list(range(first, first + len(spots))):
            cuts += [(a, b) for a, b, _ in spots]
    for a, b in sorted(cuts, reverse=True):
        text = text[:a] + MARK + text[b:]
    return text


# ---------------------------------------------------------------- bracket notation

DEEP = 60           # brackets within brackets. What goes deeper is not notation that anyone writes, and is left as text


def literal(text, start=0):
    """Parse nested bracket notation. Returns (value, type, end) or raises Mismatch."""
    size = len(text)

    def space(i):
        while i < size and text[i].isspace():
            i += 1
        return i

    def item(i, depth=0):
        i = space(i)
        if i >= size:
            raise Mismatch("open bracket")
        c = text[i]
        if c in OPEN:
            return group(i, depth + 1)
        if c in "'\"":
            j = i + 1
            while j < size and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            if j >= size:
                raise Mismatch("open quote")
            return text[i + 1:j].replace("\\" + c, c), "str", j + 1
        m = re.compile(r"[-+]?(?:\d+\.\d*(?:[eE][+-]?\d+)?|\.\d+|\d{1,4000}(?:[eE][+-]?\d+)?)(?![\w.])").match(text, i)
        if m:
            raw = m.group()
            return (int(raw), "int", m.end()) if re.fullmatch(r"[-+]?\d+", raw) else (Decimal(raw), "dec", m.end())
        m = re.compile(r"(True|False|true|false)\b").match(text, i)
        if m:
            return m.group().lower() == "true", "bool", m.end()
        m = re.compile(r"[^\W\d_]\w*(?=\s*[,\]])").match(text, i)
        if m:
            return m.group(), "str", m.end()
        raise Mismatch("not bracket notation")

    def group(i, depth):
        if depth > DEEP:
            raise Mismatch("nested too deeply")
        opening, closing = text[i], OPEN[text[i]]
        i = space(i + 1)
        values, kinds, bare, commas = [], [], 0, 0
        while True:
            if i >= size:
                raise Mismatch("open bracket")
            if text[i] == closing:
                i += 1
                break
            quoted = text[i] in "'\"[({"
            value, kind, i = item(i, depth)
            i = space(i)
            if opening == "{" and i < size and text[i] == ":":
                second, inner, i = item(i + 1, depth)
                i = space(i)
                value, kind = (value, second), ("tup", kind, inner)
            bare += kind == "str" and not quoted
            values.append(value)
            kinds.append(kind)
            if i < size and text[i] == ",":
                commas += 1
                i = space(i + 1)
        if bare and (opening != "[" or commas < 1):
            raise Mismatch("words in brackets")
        if opening == "(":
            if len(values) < 2:
                raise Mismatch("plain parentheses")
            return tuple(values), ("tup", *kinds), i
        inner = None
        for k in kinds:
            try:
                inner = unify(inner, k)
            except TypeError:
                if opening == "{":
                    return tuple(values), ("tup", *kinds), i
                if all(isinstance(x, tuple) and x[0] == "tup" for x in kinds):
                    raise Mismatch("uneven records")
                return tuple(values), ("tup", *kinds), i
        return tuple(values), ("list", inner), i

    if start >= size or text[start] not in OPEN:
        raise Mismatch("no bracket")
    return group(start, 1)


def write(value, kind, style, real=None):
    sep, quote, rows = style
    if isinstance(kind, tuple):
        inner = kind[1:] if kind[0] == "tup" else [kind[1]] * len(value)
        parts = [write(v, k, style, real) for v, k in zip(value, inner)]
        nested = rows and kind[0] == "list" and isinstance(kind[1], tuple)
        joined = (sep.rstrip() + rows if nested else sep).join(parts)
        if kind[0] == "tup":
            return "(" + joined + ("," if len(parts) == 1 else "") + ")"
        return "[" + joined + "]"
    if kind == "str":
        return quote + str(value) + quote
    return real.show(value) if real and kind == "dec" else str(value)


STYLES = [(s, q, r) for s in (", ", ",", " ") for q in ("'", '"', "") for r in ("", "\n ", "\n")]


# ---------------------------------------------------------------- tokens and alignment

@lru_cache(maxsize=20000)
def tokens(text):
    """Split into words, numbers, spaces and marks, keeping bracket notation whole."""
    out, i = [], 0
    while i < len(text):
        if text[i] in OPEN:
            try:
                value, _, end = literal(text, i)
                if value != () or text[i] == "[":
                    out.append(text[i:end])
                    i = end
                    continue
            except Mismatch:
                pass
        m = TOKEN.match(text, i)
        if not m:
            out.append(text[i])
            i += 1
            continue
        out.append(m.group())
        i = m.end()
    return tuple(out)


def wordy(token):
    return token.isalpha()


def loose(token):
    """Tokens that are more likely data than wording when they sit at the edge of a phrase."""
    return token[-1:].isdigit() or token == "_" or (token[:1] in OPEN and len(token) > 1)


def strong(token):
    return token == "\n" or token in ":?=/|" or (len(token) > 1 and token.isalpha())


def skeleton(seqs, by_phrase=True):
    """Wording shared by every sequence, in order, with the varying stretches between."""
    count, parts = len(seqs), []

    def shared(positions):
        first = seqs[0][positions[0]]
        return all(seqs[k][p] == first for k, p in enumerate(positions))

    def chain(spans, eligible):
        tallies = [Counter(seqs[k][lo:hi]) for k, (lo, hi) in enumerate(spans)]
        unique = [t for t, c in tallies[0].items() if c == 1 and eligible(t) and all(x[t] == 1 for x in tallies[1:])]
        if not unique:
            return []
        place = [{seqs[k][i]: i for i in range(lo, hi)} for k, (lo, hi) in enumerate(spans)]
        points = sorted([tuple(p[t] for p in place) for t in unique])[:400]
        best, back = [1] * len(points), [-1] * len(points)
        for j in range(len(points)):
            for i in range(j):
                if best[i] >= best[j] and all(a < b for a, b in zip(points[i], points[j])):
                    best[j], back[j] = best[i] + 1, i
        j, out = max(range(len(points)), key=lambda k: best[k]), []
        while j >= 0:
            out.append(points[j])
            j = back[j]
        return out[::-1]

    def emit_const(lo, hi):
        if hi > lo:
            text = "".join(seqs[0][lo:hi])
            if parts and parts[-1][0] == "const":
                parts[-1] = ("const", parts[-1][1] + text)
            else:
                parts.append(("const", text))

    def emit_slot(spans):
        if any(hi > lo for lo, hi in spans):
            parts.append(("slot", spans))

    def phrases(spans, size):
        """Unique short phrases, for wording whose single words repeat elsewhere."""
        tables = []
        for k, (lo, hi) in enumerate(spans):
            seen = {}
            for i in range(lo, hi - size + 1):
                key = tuple(seqs[k][i:i + size])
                seen[key] = None if key in seen else i
            tables.append(seen)
        points = [tuple(t[key] for t in tables) for key, i in tables[0].items()
                  if i is not None and any(map(wordy, key)) and all(t.get(key) is not None for t in tables[1:])]
        points.sort()
        out = []
        for point in points:
            if not out or all(a < b for a, b in zip(out[-1], point)):
                out.append(point)
        return out

    def walk(spans):
        if any(lo == hi for lo, hi in spans):
            emit_slot(spans)
            return
        need = 3 if count == 2 else 2 if count == 3 else 1

        def grow(points, width=1):
            kept = []
            for point in points:
                if kept and any(x < y for x, y in zip(point, kept[-1][1])):
                    continue
                a, b = list(point), [p + width for p in point]
                floor = kept[-1][1] if kept else [lo for lo, _ in spans]
                while all(x > f for x, f in zip(a, floor)) and shared([x - 1 for x in a]):
                    a = [x - 1 for x in a]
                while all(y < hi for y, (_, hi) in zip(b, spans)) and shared(b):
                    b = [y + 1 for y in b]
                body = seqs[0][a[0]:b[0]]
                if sum(map(wordy, body)) >= need or sum(not t.isspace() for t in body) > need:
                    kept.append((a, b))
            return kept

        kept = grow(chain(spans, wordy))
        for size in (2, 3):
            if by_phrase and not kept:
                kept = grow(phrases(spans, size), size)
        if not kept:
            marks = chain(spans, lambda t: not t.isalnum() and not t.isspace() and len(t) == 1) if count > 2 else []
            if not marks:
                emit_slot(spans)
                return
            kept = [(list(p), [x + 1 for x in p]) for p in marks]
        cursor = [lo for lo, _ in spans]
        for a, b in kept:
            if any(x < c for x, c in zip(a, cursor)):
                continue
            # Loose numbers and blanks next to a phrase belong to the neighbouring data.
            lead, tail = list(a), list(b)
            solid = [i for i in range(a[0], b[0]) if strong(seqs[0][i]) or wordy(seqs[0][i])]
            if solid:
                if any(x > c for x, c in zip(a, cursor)):
                    skip = 0
                    while a[0] + skip < solid[0] and loose(seqs[0][a[0] + skip]):
                        skip += 1
                    lead = [x + skip for x in a]
                segment = seqs[0][solid[-1] + 1:b[0]]
                stray = next((i for i, t in enumerate(segment) if loose(t)), None)
                if stray is not None and any(y < hi for y, (_, hi) in zip(b, spans)):
                    tail = [y - (len(segment) - stray) for y in b]
            if any(lo < x for lo, x in zip(cursor, lead)):
                gap = list(zip(cursor, lead))
                emit_slot(gap) if gap == list(spans) else walk(gap)
            emit_const(lead[0], tail[0])
            cursor = tail
        rest = [(c, hi) for c, (_, hi) in zip(cursor, spans)]
        if any(hi > lo for lo, hi in rest):
            emit_slot(rest) if rest == list(spans) else walk(rest)

    shortest = min(len(s) for s in seqs)
    p = 0
    while p < shortest and shared([p] * count):
        p += 1
    whole = all(p == len(s) for s in seqs)
    if p and not whole:
        good = [i for i in range(p) if strong(seqs[0][i]) or wordy(seqs[0][i])]
        if good:
            segment = seqs[0][good[-1] + 1:p]
            stray = next((i for i, t in enumerate(segment) if loose(t)), None)
            p = good[-1] + 1 + (stray if stray is not None else len(segment))
        else:
            p = 0 if any(t[-1:].isdigit() or t in "_[(" for t in seqs[0][:p]) else p
    q = 0
    while q < shortest - p and shared([len(s) - 1 - q for s in seqs]):
        q += 1
    if q:
        base = len(seqs[0]) - q
        good = [i for i in range(base, len(seqs[0])) if strong(seqs[0][i]) or wordy(seqs[0][i]) or seqs[0][i] in ".!\"'`;"]
        q = len(seqs[0]) - good[0] if good else 0
        if q and not seqs[0][len(seqs[0]) - q:][0].isspace():
            while q < shortest - p and (seqs[0][len(seqs[0]) - q - 1].isspace() or seqs[0][len(seqs[0]) - q - 1] in ",;:") and shared([len(s) - q - 1 for s in seqs]):
                q += 1
    emit_const(0, p)
    middle = [(p, len(s) - q) for s in seqs]
    if any(hi > lo for lo, hi in middle):
        walk(middle)
    emit_const(len(seqs[0]) - q, len(seqs[0]))
    return parts


def settle(parts):
    """Give unbalanced brackets at the edge of the wording back to the data beside them."""
    parts = [[k, v] for k, v in parts]
    for i in range(len(parts)):
        if parts[i][0] != "slot":
            continue
        before = parts[i - 1][1] if i and parts[i - 1][0] == "const" else ""
        after = parts[i + 1][1] if i + 1 < len(parts) and parts[i + 1][0] == "const" else ""
        opened = re.search(r"[(\[{]*\Z", before).group()
        closed = re.match(r"[)\]}]*", after).group()
        waiting = 0
        for c in before:
            waiting = waiting + 1 if c in "([{" else max(0, waiting - 1) if c in ")]}" else waiting
        if len(opened) > len(closed) or len(closed) > waiting:
            if opened:
                parts[i - 1][1] = before[:len(before) - len(opened)]
            if closed:
                parts[i + 1][1] = after[len(closed):]
    return [(k, v) for k, v in parts if v != ""]


# ---------------------------------------------------------------- structures

def cost(text):
    return sum(4.7 if c.isalpha() else 3.4 if c.isdigit() else 5.5 for c in text)


class Node:
    size = 4.0
    kind = "str"
    pattern = r".*?"

    def bits(self, strings):
        return sum(2 + cost(s) for s in strings)

    def show(self, value):
        return str(value)


class Text(Node):
    name = "text"

    def parse(self, s):
        return s

    def bits(self, strings):
        """A field drawn from few words costs a choice, not a spelling."""
        distinct = set(strings)
        figures = 4 * sum(any(c.isdigit() for c in s) for s in strings)       # a number left as text is unexplained
        spelled = figures + sum(2 + cost(s) for s in strings)
        if len(distinct) > 0.85 * len(strings) or max(map(len, distinct), default=0) > 24 or max(len(s.split()) for s in distinct) > 3:
            return spelled
        return min(spelled, figures + sum(3 + cost(s) for s in distinct) + len(strings) * log2(len(distinct) + 0.5))


class Fixed(Node):
    name = "fixed"
    kind = ("tup",)

    def __init__(self, text):
        self.text, self.size = text, 4 + cost(text)

    def parse(self, s):
        if s != self.text:
            raise Mismatch("different wording")
        return ()

    def show(self, value):
        return self.text

    def bits(self, strings):
        return 0.0


class Whole(Node):
    pattern = r"[-+]?[\dA-Fa-fxb,]+?"
    name, kind, size = "whole", "int", 3.0

    def __init__(self, form="plain"):
        self.form = form

    def parse(self, s):
        try:
            if self.form in ("hex", "bin"):
                return int(s, 0)
            if re.fullmatch(r"[-+]?\d+", s):
                return int(s)
            value = amount(s)
            if "," in s and value == int(value):
                return int(value)
        except (ValueError, ArithmeticError):
            pass
        raise Mismatch("not a whole number")

    def show(self, value):
        if isinstance(value, Decimal):
            value = int(value) if value == int(value) else value
        if self.form == "hex":
            return hex(value)
        if self.form == "bin":
            return bin(value)
        if self.form == "comma":
            return f"{value:,}"
        if self.form.startswith("signed"):
            return f"{value:+d}" if value or self.form == "signed" else "0"
        if self.form.startswith("pad"):
            return str(value).zfill(int(self.form[3:]))
        return str(value)

    def bits(self, strings):
        return sum(1 + 3.33 * len(s) for s in strings)


class Real(Node):
    """A number with decimals, and how such numbers are written in this place.

    form: a style, the places it keeps and how it rounds, as in "fix2" or "upto3:even". "stated" gives a
    number back as it came, "machine" writes it as programs do, with an exponent only where it is very
    large or small. comma: the comma marks decimals. places: the most decimals any example showed. short:
    the examples leave out zeros at the end, so that in "6.5", "7" and "8.25" the 7 is as exact as the
    others and means 7.00.
    """
    pattern = r"[-+]?[\d.,]+(?:[eE][-+]?\d+)?"
    name, kind, size = "real", "dec", 4.0

    def __init__(self, form="given", comma=False, places=0, short=False):
        self.form, self.comma, self.places, self.short = form, comma, places, short

    def parse(self, s):
        value = amount(s, self.comma)
        return value.quantize(Decimal(1).scaleb(-self.places), None, WIDE) if self.short and -value.as_tuple().exponent < self.places else value

    def show(self, value):
        group, style, places, how = STYLE.fullmatch(self.form).groups()
        if style in ("stated", "machine"):
            text = str(value) if style == "stated" else repr(float(value))
            return text.translate({46: ","}) if self.comma else text
        value = cleaned(Decimal(value))
        at = lambda k, how=None: value.quantize(Decimal(1).scaleb(-k), ROUNDINGS[how], WIDE)
        if style in ("fix", "upto", "float") and places:
            value = at(int(places), how)
        elif style == "digits" and value:
            value = at(int(places) - 1 - value.adjusted(), how)
        elif style != "sig" and len(value.as_tuple().digits) > 16 and value.as_tuple().exponent < 0:      # it never ends, and nobody writes that down
            value = at(self.places) or at(2 - value.adjusted()) if self.places else at(max(6, 9 - value.adjusted()))
        if style == "sig":
            text = f"{value:.{int(places)}e}"
        else:
            value = value if value else abs(value)
            if style not in ("fix", "given"):
                value = value.normalize()
            text = format(value, f"{group}f")
            text += ".0" * (style == "float" and "." not in text)
        return text.translate({44: ".", 46: ","}) if self.comma else text

    def forms(self, strings):
        """Ways of writing that might have produced these texts, the most regular first."""
        point, group = (",", ".") if self.comma else (".", ",")
        bodies = [s.lstrip("+-") for s in strings]
        if any("e" in s.lower() for s in bodies):
            return [f"sig{k}" for k in sorted({len(re.split("[eE]", s)[0].partition(point)[2]) for s in bodies})] + ["machine", "given"]
        ends, group = [s.partition(point)[2] for s in bodies], "," * any(group in s for s in bodies)
        tails, bare = [len(t) for t in ends], not any(t[-1:] == "0" for t in ends)         # bare: no zero stands where it could have been left out
        k, digits = max(tails), max(len(re.sub(r"\D", "", s).lstrip("0")) for s in bodies)
        exact, rounded = ["short", "given", "float"] if bare else ["given", "short", "float"], [f"upto{k}", f"float{k}", f"digits{max(1, digits)}"]
        rounded = [f"fix{k}", *rounded] if len(set(tails)) > 1 else rounded
        first = [f"fix{k}"] if len(set(tails)) == 1 else []
        return [group + f for f in (*first, *exact, *rounded, *(f"{r}:{how}" for how in ("even", "down", "up") for r in (*first, *rounded)))]

    def settle(self, strings):
        """Note how exact the examples are. Where some have an exponent, digits after the point say nothing about that."""
        tails = [s.partition("," if self.comma else ".")[2] for s in strings if "e" not in s.lower()]
        self.places = max(map(len, tails)) if len(tails) == len(strings) and tails else 0
        self.short = self.places > 0 and len(set(map(len, tails))) > 1 and not any(t[-1:] == "0" and t != "0" for t in tails)

    def bits(self, strings):
        return sum(2 + 3.33 * len(s) for s in strings)


class Flag(Node):
    name, kind, size = "flag", "bool", 6.0

    def __init__(self, yes, no):
        self.yes, self.no = yes, no

    def parse(self, s):
        if s not in (self.yes, self.no):
            raise Mismatch("neither stated outcome")
        return s == self.yes

    def show(self, value):
        return self.yes if value else self.no

    def bits(self, strings):
        return float(len(strings))


class Notation(Node):
    """Bracket notation such as [1, 2] or [(0, 1), (2, 3)]."""
    name = "notation"

    def __init__(self, kind, style, leaf=None, real=None):
        self.kind, self.style, self.leaf, self.size = kind, style, leaf, 10.0
        self.real = leaf if isinstance(leaf, Real) else real or (Real() if "dec" in repr(kind) else None)      # how the decimals in it are written

    def parse(self, s):
        value, kind, end = literal(s, 0)
        if s[end:].strip():
            raise Mismatch("text after brackets")
        if self.leaf:
            value = self._leaves(value, kind, self.leaf.parse)
            kind = _swap(kind, self.leaf.kind)
        try:
            joined = unify(kind, self.kind)
        except TypeError:
            raise Mismatch("different notation") from None
        if fill(joined) != fill(self.kind):
            raise Mismatch("different notation")
        return coerce(value, self.kind) if known(self.kind) else value

    @staticmethod
    def _leaves(value, kind, f):
        if isinstance(kind, tuple):
            inner = kind[1:] if kind[0] == "tup" else [kind[1]] * len(value)
            return tuple(Notation._leaves(v, k, f) for v, k in zip(value, inner))
        return f(value) if kind == "str" else value

    def show(self, value):
        if self.leaf:
            return write(self._show_leaves(value, self.kind), _swap(self.kind, "str"), self.style)
        return write(value, self.kind, self.style, self.real)

    def _show_leaves(self, value, kind):
        if isinstance(kind, tuple):
            inner = kind[1:] if kind[0] == "tup" else [kind[1]] * len(value)
            return tuple(self._show_leaves(v, k) for v, k in zip(value, inner))
        return self.leaf.show(value)

    def bits(self, strings):
        return sum(2 + 0.55 * cost(s) for s in strings)


def _swap(kind, leaf):
    if isinstance(kind, tuple):
        return (kind[0], *(_swap(k, leaf) for k in kind[1:]))
    return leaf if kind is not None else None


def spaced(text):
    """Fixed wording as a pattern that forgives extra spaces and line breaks between its words."""
    return "".join(r"\s++" if i % 2 else re.escape(piece) for i, piece in enumerate(re.split(r"(?<=\S)(\s+)(?=\S)", text)))


def layout(parts):
    """One pattern for fixed wording with fields between.

    Each stretch of wording is taken where it first fits and never reconsidered, because a later place
    would only leave less text for what follows. Time therefore grows with the length of the text, and
    no text, however repetitive, can hold up its reader.
    """
    ends = isinstance(parts[-1], str)
    pieces = [spaced(p.rstrip() if ends and i == len(parts) - 1 else p) if isinstance(p, str) else rf"\s*({p.pattern})\s*" if p.pattern != Node.pattern else None
              for i, p in enumerate(parts)]
    stretches, lead = [[]], r"\s*+" * (not isinstance(parts[0], str))
    for piece in pieces:
        if piece is None:
            stretches.append(["(.*?)"])
        else:
            stretches[-1].append(piece)
    *first, last = ["".join(s) for s in stretches]
    return re.compile(lead + "".join(f"(?>{s})" for s in first) + ("(.*)" if last == "(.*?)" else last) + r"\Z", re.S)


class Record(Node):
    """Fixed wording with varying fields between."""
    name = "record"

    def __init__(self, parts):
        self.parts = parts
        self.fields = [p for p in parts if not isinstance(p, str)]
        self.single = len(self.fields) == 1
        self.kind = self.fields[0].kind if self.single else ("tup", *(f.kind for f in self.fields))
        self.size = 6 + sum(4 + cost(p) if isinstance(p, str) else p.size for p in parts)
        self.regex = layout(parts)

    def split(self, s):
        m = self.regex.match(s.rstrip())
        if not m:
            raise Mismatch("different wording")
        return m.groups()

    def parse(self, s):
        out = tuple(f.parse(clean(f, g)) for f, g in zip(self.fields, self.split(s)))
        return out[0] if self.single else out

    def show(self, value):
        items = iter((value,) if self.single else value)
        return "".join(p if isinstance(p, str) else p.show(next(items)) for p in self.parts)


def divide(s, sep):
    """Split on a separator. A separator that starts with a line break and a word labels every item."""
    if s == "":
        return []
    if sep == "":
        return list(s)
    if sep == " ":
        return s.split(" ") if "\n" in s else s.split()
    if sep[:1] == "\n" and sep[1:2].isalpha():
        parts = re.split(r"\n+" + re.escape(sep[1:]), "\n" + s)
        return parts if parts[0].strip() else parts[1:]
    return s.split(sep)


class Sequence(Node):
    """Items of one form divided by a separator.

    arity: how many there are in every text of the kind, if that is settled. usual: how many there were
    in the few texts a structure is being sought on, which only says what it costs to state their number.
    last: what stands before the last item, if that differs, as in "3, 7 and 12".
    """
    name = "sequence"

    def __init__(self, sep, item, arity=None, usual=None, last=None):
        self.sep, self.item, self.arity, self.usual, self.last = sep, item, arity, usual, last
        self.kind = ("list", item.kind)
        self.size = 5 + cost(sep) + item.size + (cost(last) if last else 0)

    def closing(self, items):
        """What joins the last of so many items to the others. Two are joined without the comma that three may have before the word."""
        return self.sep if not self.last else self.last if items > 2 else self.last.replace(",", "", 1)

    def cut(self, s):
        for mark in dict.fromkeys((self.last, self.closing(2))) if self.last else ():
            others, found, end = s.rpartition(mark)
            if found and others and end:
                return [*divide(others, self.sep), end]
        return divide(s, self.sep)

    def parse(self, s):
        pieces = self.cut(s)
        if self.arity and self.arity <= PLACES and len(pieces) != self.arity:
            raise Mismatch("a different number of items")       # each has its own meaning here, so none may be dropped
        return tuple(self.item.parse(clean(self.item, x)) for x in pieces)

    def show(self, value):
        items = [self.item.show(v) for v in value]
        return self.sep.join(items) if len(items) < 2 else self.sep.join(items[:-1]) + self.closing(len(items)) + items[-1]


class Either(Node):
    """Several recurring forms. A value is (form number, field values)."""
    name = "either"

    def __init__(self, forms):
        self.forms = forms
        self.kind = ("either", *(f.kind for f in forms))
        self.size = 4 + sum(f.size for f in forms)

    def parse(self, s):
        for i, f in enumerate(self.forms):
            try:
                return (i, f.parse(s))
            except Mismatch:
                pass
        raise Mismatch("unfamiliar sentence")

    def show(self, value):
        return self.forms[value[0]].show(value[1])


# ---------------------------------------------------------------- inference

def scalar(strings):
    """Whole or decimal numbers in one consistent written form."""
    if not all(WHOLE.fullmatch(s) for s in strings):
        return None
    if all(re.fullmatch(r"[-+]?\d+", s) for s in strings):
        if all(str(int(s)) == s for s in strings):
            return Whole()
        for form in ("signed", "signed but 0"):
            if all(Whole(form).show(int(s)) == s for s in strings):
                return Whole(form)
        widths = {len(s) for s in strings}
        if len(widths) == 1 and not any(s[0] in "+-" for s in strings):
            return Whole(f"pad{widths.pop()}")
        return None
    for form, mark in (("hex", "0x"), ("bin", "0b")):
        if all(s.lstrip("+-").startswith(mark) for s in strings):
            return Whole(form)
    if any(s.lstrip("+-")[:2] in ("0x", "0b") for s in strings):
        return None
    if all(re.fullmatch(r"[-+]?[\d,]+", s) for s in strings):
        return Whole("comma")
    return Real()


def commas(strings):
    """Numbers with a decimal comma, if some of these cannot be anything else but a pair written without a space."""
    if all(re.fullmatch(rf"[-+]?(?:\d+|{COMMA.pattern})", s) for s in strings) and any("," in s and not GROUPED.fullmatch(s.lstrip("+-")) for s in strings):
        return Real(comma=True)
    return None


def bracketed(strings):
    """One bracket notation covering every string, with number-like text read as numbers."""
    kind, values = None, []
    for s in strings:
        try:
            value, one, end = literal(s, 0)
            if s[end:].strip():
                return None
            kind = unify(kind, one)
        except (Mismatch, TypeError):
            return None
        values.append((value, one))
    leaf, leaves = None, []
    for value, one in values:
        Notation._leaves(value, one, leaves.append)
    if leaves and _only(kind, "str"):
        leaf = scalar(leaves)
        if leaf:
            kind = _swap(kind, leaf.kind)
    for style in STYLES:
        node = Notation(kind, style, leaf)
        try:
            if all(node.show(node.parse(s)) == s for s in strings):
                return node
        except (Mismatch, ValueError, TypeError):
            pass
    return Notation(kind, STYLES[0], leaf)


def _only(kind, leaf):
    if isinstance(kind, tuple):
        return all(_only(k, leaf) for k in kind[1:])
    return kind in (leaf, None)


def separators(strings):
    """Marks and line labels that divide these strings, most widespread first."""
    present, total = Counter(), Counter()
    broken = any("\n" in s for s in strings)
    closes = re.search(r"[^\w\s]*\Z", commonprefix([s[::-1] for s in strings])[::-1]).group()      # marks that end every text, like the % in "94%, 88%", are part of the items
    for s in strings:
        if broken:
            for text, times in Counter(re.findall(r"\n([^\W\d_]+(?: ?\u00a7)?[:.)]? ?)", "\n" + s)).items():
                if times >= 2 and (MARK in text or ":" in text):
                    present["\n" + text] += 1
                    total["\n" + text] += times
            present["\n"] += 1
            present["\n\n"] += "\n\n" in s
        runs = set(RUN.findall(s)) | ({" "} if " " in s.strip() else set())       # a space divides, whatever stands beside it
        for r in {x for r in runs for x in (r, r.rstrip("-+([{'\"$"), r.removeprefix(closes))} - {""}:
            present[r] += 1
            total[r] += s.count(r)
    floor = max(1, 0.4 * len(strings))
    ranked = [r for r, c in present.items() if c >= floor and (len(r) <= 6 or r[1:2].isalpha())
              and not (broken and not r.strip(" "))]
    labels = [r for r in ranked if r[:1] == "\n" and r[1:2].isalpha()]
    ranked = [r for r in ranked if r in labels or not any(r.strip() and r in lab for lab in labels) or r[:1] == "\n"]
    ranked.sort(key=lambda r: (not r[1:2].isalpha(), "\n\n" not in r, "\n" not in r, -present[r], -len(r), -total[r]))
    size = len(strings[0])
    if 3 <= size <= 60 and len(strings) >= 3 and not broken and all(len(s) == size for s in strings) \
            and len(set("".join(strings))) <= 12 and any(not c.isalnum() for s in strings for c in s):
        ranked = ranked[:6] + [""]
    return ranked[:7]


def widened(strings, sep):
    """A separator with the words that stand beside it every time, as in "5 mg, 10 mg, 3".

    The same words before the first item or after the last one were taken for wording around the list. If
    the texts begin or end with them, they belong to the items, and the separator stays as it is.
    """
    split = [divide(s, sep) for s in strings]
    if not sep.strip(" "):
        # One word stands between all the others, as in "3 x 4 x 5". Where it always joins the same few, as in "5 into 30", each has its own place.
        between, sizes = {w for x in split for w in x[1::2]} if sep else (), {len(x) for x in split}
        word, few = " ".join(between), len(sizes) == 1 and max(sizes) < 2 * PLACES
        return f" {word} " if len(between) == 1 and wordy(word) and not few and all(len(x) % 2 and word not in x[::2] for x in split) and sum(map(len, split)) > 6 else sep
    before, after = [tokens(p) for x in split for p in x[:-1]], [tokens(p) for x in split for p in x[1:]]
    if len(before) < 3 or not all(before) or not all(after):
        return sep

    def shared(pieces, step):
        """How many words and marks at one end are the same in every piece. A number is always data."""
        n, size = 0, min(map(len, pieces))
        while n < size and not loose(at := pieces[0][-1 - n if step < 0 else n]) and all(p[-1 - n if step < 0 else n] == at for p in pieces):
            n += 1
        return n
    left, right = shared(before, -1), shared(after, 1)
    lead, tail = "".join(before[0][len(before[0]) - left:]), "".join(after[0][:right])
    lead = "" if not any(map(wordy, tokens(lead))) or any(s.endswith(lead.strip()) for s in strings) else lead
    tail = "" if not any(map(wordy, tokens(tail))) or any(s.startswith(tail.strip()) for s in strings) else tail
    wide = lead + sep + tail
    return wide if wide != sep and [len(divide(s, wide)) for s in strings] == [len(x) for x in split] and all(p.strip() for s in strings for p in divide(s, wide)) else sep


def finals(strings, sep):
    """What stands before the last item where the others are divided by this separator: the word in "3, 7 and 12"."""
    split = [divide(s, sep) for s in strings]
    ends = [tokens(x[-1]) for x in split if len(x) > 1]
    if len(set(ends)) < 3 or not sep.strip() or "\n" in sep:
        return None
    for lead in (1, 0):         # behind the separator itself, or in its place
        words = [{t for i, t in enumerate(e) if wordy(t) and (i == 0 if lead else 0 < i < len(e) - 1 and e[i - 1] == e[i + 1] == " ")} for e in ends]
        for word in set.intersection(*words):
            if not any(word in tokens(p) for x in split for p in x[:-1]) and all(e.count(word) == 1 for e in ends):
                return sep.rstrip() * lead + f" {word} "
    return None


def groups_of(strings):
    """Group sentences by shared wording."""
    distinct = list(dict.fromkeys(strings))
    if not 4 <= len(distinct) <= 240 or max(map(len, distinct)) > 300:
        return None
    groups = []
    for s in distinct:
        words = [t for t in tokens(s) if wordy(t)]
        if not words:
            return None
        best, score = None, 0.5
        for g in groups:
            ratio = _lcs(words, g[0][1]) / max(len(words), len(g[0][1]))
            if ratio >= score:
                best, score = g, ratio + 1e-9
        if best is not None:
            best.append((s, words))
        elif len(groups) >= 16:
            return None
        else:
            groups.append([(s, words)])
    return [[s for s, _ in g] for g in groups]


def _lcs(a, b):
    row = [0] * (len(b) + 1)
    for x in a:
        last = 0
        for j, y in enumerate(b):
            last, row[j + 1] = row[j + 1], last + 1 if x == y else max(row[j + 1], row[j])
    return row[-1]


def clean(node, text):
    return text if isinstance(node, Text) else text.strip()


def measure(node, strings):
    """Bits needed for the strings once the structure is known."""
    if not strings:
        return 0.0
    if isinstance(node, Record):
        columns = zip(*(node.split(s) for s in strings))
        return sum(measure(f, tuple(clean(f, c) for c in col)) for f, col in zip(node.fields, columns))
    if isinstance(node, Sequence):
        split = [node.cut(s) for s in strings]
        pooled = tuple(clean(node.item, p) for x in split for p in x)
        return measure(node.item, pooled) + (3 if node.arity or node.usual else sum(1 + 1.5 * log2(len(x) + 1) for x in split))
    if isinstance(node, Either):
        piles = [[] for _ in node.forms]
        for s in strings:
            piles[node.parse(s)[0]].append(s)
        return len(strings) * log2(len(node.forms)) + sum(measure(f, tuple(p)) for f, p in zip(node.forms, piles))
    for s in strings:
        node.parse(s)
    return node.bits(strings)


class Inference:
    """One bounded search for the shortest description of a set of strings."""
    uniform = 0.7

    def __init__(self, seconds=2.0):
        self.deadline, self.memo = monotonic() + seconds, {}

    def best(self, strings, depth=0):
        key = (strings, depth > 0)
        if key not in self.memo:
            self.memo[key] = Text()     # a repeated question inside its own answer gets the plain reading
            self.memo[key] = self._best(strings, depth)
        return self.memo[key]

    def price(self, node, strings):
        try:
            return node.size + measure(node, strings)
        except Mismatch:
            return float("inf")

    def _best(self, strings, depth):
        first, distinct = strings[0], tuple(dict.fromkeys(strings))
        node = scalar(distinct)
        if node and (depth or len(distinct) > 1):
            return node
        if len(distinct) == 1:
            return Fixed(first)
        if first[:1] in OPEN:
            node = bracketed(strings)
            if node:
                return node
        options, forms = [Text()], None
        if depth < 7 and monotonic() < self.deadline and max(map(len, distinct)) > 1:
            record = self.record(distinct, depth)
            if record and not depth and sum(wordy(t) for p in record.parts if isinstance(p, str) for t in tokens(p)) >= 2:
                return record       # wording every request shares, in order, settles the outer form
            options += [n for n in (record, *self.sequences(strings, depth)) if n]
            ranked = sorted(options, key=lambda n: self.price(n, strings))
            if isinstance(ranked[0], (Text, Record)) or len(distinct) <= 80 and max(map(len, distinct)) <= 60:
                forms = self.either(distinct, depth)
        best = min(options, key=lambda n: self.price(n, strings))
        if forms and self.price(forms, strings) < self.price(best, strings) * (1 if isinstance(best, Text) else self.uniform):
            return forms                # one structure for every case is preferred unless several are clearly shorter
        return best

    def record(self, distinct, depth):
        """Fixed wording around varying fields."""
        sample = distinct[:32]
        seqs = [tuple(" " if t.isspace() and t != "\n" else t for t in tokens(s)) for s in sample]     # one space or two, the wording is the same
        if sum(map(len, seqs)) > 60000:
            return None
        best, made = None, set()
        for by_phrase in (False, True):
            parts = settle(skeleton(seqs, by_phrase))
            if {k for k, _ in parts} != {"const", "slot"}:
                continue
            key = tuple(body if k == "const" else None for k, body in parts)
            if key in made:
                continue
            made.add(key)
            shell = self.returned(Record([body if k == "const" else Text() for k, body in parts]), distinct)
            node = self.filled(shell, distinct, depth)
            if node and (best is None or self.price(node, distinct) < self.price(best, distinct)):
                best = node
        shaped = self.shaped(distinct, depth) if depth else None
        if shaped and (best is None or self.price(shaped, distinct) < self.price(best, distinct)):
            best = shaped
        return best

    @staticmethod
    def returned(shell, strings):
        """A heading that recurs inside the data after it belongs to the data: it opens the first repeat."""
        try:
            columns = list(zip(*(shell.split(s) for s in strings)))
        except Mismatch:
            return shell
        parts, index = list(shell.parts), 0
        for i, p in enumerate(parts):
            if isinstance(p, str):
                continue
            column = columns[index]
            index += 1
            before = parts[i - 1] if i and isinstance(parts[i - 1], str) else ""
            starts = [m.end() for m in re.finditer(r"\n", before)] or []
            for at in [a for a in starts if before[a:].strip()]:
                head = before[at:]
                if sum("\n" + head.rstrip() in c for c in column) >= 0.6 * len(column):
                    parts[i - 1] = before[:at]
                    break
        parts = [p for p in parts if p != ""]
        return Record(parts)

    def shaped(self, distinct, depth):
        """Numbers and words in the same arrangement, such as '15 dogs' or 'add 2'."""
        plan, cuts = None, []
        for s in distinct:
            if len(s) > 200:
                return None
            pieces, last = [], None
            for t in tokens(s):
                kind = "n" if WHOLE.fullmatch(t) else "w"
                if kind == "w" and last == "w":
                    pieces[-1] += t
                else:
                    pieces.append(t)
                last = kind
            shape = tuple("n" if WHOLE.fullmatch(p) else "w" for p in pieces)
            if plan is None:
                plan = shape
            if shape != plan or "n" not in plan or "w" not in plan or len(plan) > 9:
                return None
            cuts.append(pieces)
        parts = []
        for kind, column in zip(plan, zip(*cuts)):
            if kind == "n":
                node = scalar(tuple(column))
                if node is None:
                    return None
                parts.append(column[0] if len(set(column)) == 1 and len(column) > 2 else node)
                continue
            if len(set(column)) == 1:
                parts.append(column[0])
                continue
            lead = {re.match(r"\W*", c).group() for c in column}
            tail = {re.search(r"\W*\Z", c).group() for c in column}
            lead, tail = lead.pop() if len(lead) == 1 else "", tail.pop() if len(tail) == 1 else ""
            inner = tuple(c[len(lead):len(c) - len(tail) or None] for c in column)
            if any(not c for c in inner):
                return None
            parts += [p for p in (lead, self.best(inner, depth + 1), tail) if p != ""]
        joined = []
        for p in parts:
            if joined and isinstance(p, str) and isinstance(joined[-1], str):
                joined[-1] += p
            else:
                joined.append(p.text if isinstance(p, Fixed) else p)
        if not any(not isinstance(p, str) for p in joined):
            return None
        return Record(joined)

    def filled(self, shell, strings, depth):
        try:
            columns = list(zip(*(shell.split(s) for s in strings)))
        except Mismatch:
            return None
        parts, columns = joined(shell.parts, columns) if not depth else (shell.parts, columns)
        fields = iter([Fixed(col[0]) if len(set(col)) == 1 and len(strings) > 1 else self.field(tuple(c.strip() for c in col), depth) for col in columns])
        merged = []
        for p in parts:
            p = p if isinstance(p, str) else next(fields)
            p = p.text if isinstance(p, Fixed) else p
            if merged and isinstance(p, str) and isinstance(merged[-1], str):
                merged[-1] += p
            else:
                merged.append(p)
        return Record(merged) if any(not isinstance(p, str) for p in merged) else None

    def field(self, strings, depth):
        return not depth and commas(strings) or self.best(strings, depth + 1)

    def sequences(self, strings, depth):
        """Repeated items, or a fixed number of differing fields, between separators."""
        labelled, numeric = False, all(WHOLE.fullmatch(s) for s in strings)
        for sep in separators(strings):
            if numeric and sep in ".," or sep == "." and not any("." in POINT.sub("", s) for s in strings):
                continue                # a point or comma inside a number is part of it
            label = sep[:1] == "\n" and sep[1:2].isalpha()
            if labelled and not label:
                return                  # labelled blocks: weaker boundaries inside them are not this level's concern
            try:
                sep = sep if label else widened(strings, sep)
                split = [divide(s, sep) for s in strings]
            except Mismatch:
                continue
            count = sum(map(len, split))
            if count <= len(strings) or count > 5000:
                continue
            arity = len(split[0]) if len({len(x) for x in split}) == 1 else None
            pooled = tuple(p.strip() for x in split for p in x)
            made = Sequence(sep, self.best(pooled, depth + 1), usual=arity)
            labelled = labelled or label and not isinstance(made.item, Text)
            if sep == " ":
                made.size += 6 * sum(p[-1:] in ".;:!?," and len(p) > 1 for p in pooled)
            yield made
            last = finals(strings, sep)
            if last:
                parts = [Sequence(sep, Text(), last=last).cut(s) for s in strings]
                yield Sequence(sep, self.best(tuple(p.strip() for x in parts for p in x), depth + 1), usual=len(parts[0]) if len({len(x) for x in parts}) == 1 else None, last=last)
            if arity and 2 <= arity <= 8 and len(strings) > 1:
                parts = [p for i in range(arity) for p in ((sep, Text()) if i else (Text(),))]
                if sep:
                    yield self.filled(Record(parts), strings, depth)

    def either(self, distinct, depth):
        """Several recurring sentence forms."""
        groups = groups_of(distinct)
        if not groups or not 1 < len(groups) <= max(2, len(distinct) // 2):
            return None
        forms = []
        for g in groups:
            form = self.best(tuple(g), depth + 1)
            forms.append(form if isinstance(form, (Record, Fixed)) else Record([form]))
        return Either(forms)


def joined(parts, columns):
    """The same fields, with "12" and "5" on both sides of a bare comma as one. It may be a number, and if it is a pair, `flatten` still offers both halves."""
    out, kept, index = [], [], 0
    for p in parts:
        if isinstance(p, str):
            out.append(p)
            continue
        column, index = columns[index], index + 1
        if out[-1:] == [","] and len(out) > 1 and not isinstance(out[-2], str) and all(re.fullmatch(r"[-+]?[\d.]*\d", a.lstrip()) and re.fullmatch(r"\d+", b.rstrip())
                                                                                     for a, b in zip(kept[-1], column)):
            out.pop()
            kept[-1] = tuple(f"{a},{b}" for a, b in zip(kept[-1], column))
        else:
            out.append(p)
            kept.append(column)
    return out, kept


def tidy(text):
    return relabel(plainly(text).strip())


def infer(strings, seconds=3.0):
    """Shortest structure found for strings of one kind.

    Works on small samples, one leaning to the shortest texts and one to the longest, because what
    separates repeated items never shows in a text with a single item. Text that a result fails to
    read joins its sample. The structure that describes all texts most briefly is kept.
    """
    texts = tuple(dict.fromkeys(tidy(s) for s in strings))
    order = sorted(texts, key=len)
    spread = order[:: max(1, len(order) // 6)][:6]
    if len(texts) <= 12:
        return study(order, texts, seconds)
    found = [study(order, dict.fromkeys(order[:6] + spread), seconds / 2), study(order, dict.fromkeys(spread + order[-6:]), seconds / 2)]
    judge = order[:: max(1, len(order) // 40)]

    def length(node):
        missed = [t for t in judge if not reads(node, t)]
        return node.size + measure(node, tuple(t for t in judge if t not in missed)) + sum(40 + 4 * cost(t) for t in missed)
    return min(found, key=length)


def study(order, chosen, seconds):
    """A structure for one sample, widened by what it fails to read."""
    chosen, end = dict.fromkeys(chosen), monotonic() + seconds
    while True:
        node = Inference(max(0.3, end - monotonic())).best(tuple(chosen))
        missed = [t for t in order if not reads(node, t)]
        if not missed or monotonic() > end or len(chosen) == len(order):
            break
        chosen.update(dict.fromkeys(missed[:: max(1, len(missed) // 4)][:4]))
    if missed:
        whole = Inference(max(0.3, end - monotonic())).best(tuple(order))
        node = whole if sum(reads(whole, t) for t in order) > len(order) - len(missed) else node
    return node


def reads(node, text):
    try:
        node.parse(text)
        return True
    except (Mismatch, ValueError, ArithmeticError):
        return False


def layouts(node):
    """Every list or notation found inside a structure."""
    out = [node] if isinstance(node, (Sequence, Notation)) else []
    if isinstance(node, Record):
        out += [n for f in node.fields for n in layouts(f)]
    elif isinstance(node, Sequence):
        out += layouts(node.item)
    elif isinstance(node, Either):
        out += [n for f in node.forms for n in layouts(f)]
    return out


def single(node, strings):
    """Would this layout read every one of these as a list of one?"""
    try:
        return all(len(node.parse(s)) == 1 for s in strings)
    except (Mismatch, ValueError, ArithmeticError, TypeError):
        return False


def answers(strings, seconds=1.0, like=None):
    """Structures able to reproduce every answer exactly, best first."""
    strings = tuple(map(plainly, strings))
    distinct = sorted(set(strings))
    out = []
    if like is not None and not scalar(tuple(distinct)):
        out += [n for n in map(unfixed, deepcopy(layouts(like))) if not single(n, distinct)]
    if len(distinct) == 2 and not all(WHOLE.fullmatch(s) for s in distinct):
        yes = next((s for s in distinct if s.strip().lower() in ("true", "yes", "valid", "on", "possible", "t", "y")), distinct[1])
        out.append(Flag(yes, next(s for s in distinct if s != yes)))
    if len(distinct) > 1 or scalar(tuple(distinct)):
        search = Inference(seconds)
        out += [commas(strings)] if commas(strings) else []
        out.append(search.best(strings, 1))
        if isinstance(out[-1], Record):         # shared items may be coincidence: also offer the plain list
            lists = [n for n in search.sequences(strings, 1) if isinstance(n, Sequence)]
            out += sorted(lists, key=lambda n: search.price(n, strings))[:2]
    out.append(Text())
    kept, kinds = [], set()
    for n in out:
        key = (type(n).__name__, repr(n.kind), getattr(n, "sep", None), getattr(n, "last", None))
        if key not in kinds and exact(n, strings):
            kinds.add(key)
            kept.append(n)
            for real, _, texts in decimals(n, [n.parse(s) for s in strings], strings):
                real.settle(texts)
    return kept


def unfixed(node):
    """The same structure without fixed lengths. In an answer every item means the same, however many there are."""
    if isinstance(node, Sequence):
        return Sequence(node.sep, unfixed(node.item), last=node.last)
    if isinstance(node, Record):
        return Record([p if isinstance(p, str) else unfixed(p) for p in node.parts])
    return Either([unfixed(f) for f in node.forms]) if isinstance(node, Either) else node


def exact(node, strings):
    """Does it give back every text? Numbers with decimals only have to keep their value. How they are written is
    settled later, by what most examples do, so that one odd "-0.0" cannot turn all lists of numbers into mere text."""
    fields, blank = reals(node), lambda text: FIGURE.sub("0", text)
    before = [r.form for r in fields]
    for r in fields:
        r.form = "stated"
    try:
        for s in strings:
            value = node.parse(s)
            shown = node.show(value)
            if shown != s and not (fields and blank(shown) == blank(s) and near(node.parse(shown), value)):
                return False
        return True
    except (Mismatch, ValueError, TypeError, StopIteration):
        return False
    finally:
        for r, form in zip(fields, before):
            r.form = form


def reals(node):
    """Every field for numbers with decimals in a structure."""
    if isinstance(node, Real):
        return [node]
    if isinstance(node, Notation):
        return [node.real] if node.real else []
    parts = node.fields if isinstance(node, Record) else [node.item] if isinstance(node, Sequence) else node.forms if isinstance(node, Either) else ()
    return [r for p in parts for r in reals(p)]


def tune(node, values, strings):
    """Write every number as the examples write it as often as possible. An example that does not follow the others changes nothing."""
    for real, said, texts in decimals(node, values, strings):
        def fits(form):
            real.form = form
            return sum(_safe(real, v) == t for v, t in zip(said, texts))
        real.form = max(real.forms(texts), key=fits) if texts else real.form


def _safe(node, value):
    try:
        return node.show(value)
    except (ValueError, TypeError, ArithmeticError, StopIteration, IndexError):
        return None


def decimals(node, values, strings):
    """[(field, values, the texts that state them)] for every field of an answer that holds numbers with decimals."""
    rows, short = [], isinstance(node, Notation) and node.real and node.real.short
    if short:                                       # what they say here, not how exact it is meant to be
        node.real.short = False
    for v, s in zip(values, strings):
        try:
            rows.append((v, node.split(s) if isinstance(node, Record) else node.cut(s) if isinstance(node, Sequence) else node.parse(s) if isinstance(node, (Either, Notation)) else s))
        except (Mismatch, ValueError, ArithmeticError):
            pass
    if short:
        node.real.short = True
    if isinstance(node, Real):
        return [(node, [v for v, _ in rows], [s for _, s in rows])]
    if isinstance(node, Record):
        rows = [((v,) if node.single else v, s) for v, s in rows if node.single or isinstance(v, tuple) and len(v) == len(s)]
        return [found for i, f in enumerate(node.fields) for found in decimals(f, [v[i] for v, _ in rows], [clean(f, s[i]) for _, s in rows])]
    if isinstance(node, Sequence):
        rows = [(v, s) for v, s in rows if isinstance(v, tuple) and len(v) == len(s)]
        return decimals(node.item, [x for v, _ in rows for x in v], [clean(node.item, x) for _, s in rows for x in s])
    if isinstance(node, Notation) and node.real:
        pairs = [p for v, stated in rows for p in _leaves(v, stated)]
        return [(node.real, [a for a, _ in pairs], [str(b).lower() for _, b in pairs])]
    return []


def _leaves(value, stated):
    """The decimals at the same places of two values of one shape."""
    if isinstance(stated, tuple):
        if isinstance(value, tuple) and len(value) == len(stated):
            for a, b in zip(value, stated):
                yield from _leaves(a, b)
    elif isinstance(stated, Decimal):
        yield value, stated


# ---------------------------------------------------------------- variables

def label(before):
    """A readable name for a field, from the wording just before it."""
    words = re.findall(r"[^\W\d_]+", before.split("\n")[-1] or before)
    return " ".join(words[-3:]).lower() if words else ""


def usable(kind):
    if isinstance(kind, tuple):
        return kind[0] in ("list", "tup") and kind != ("tup",) and all(k is None or usable(k) for k in kind[1:])
    return kind in ("int", "dec", "bool", "str")


def blank(kind):
    """The value standing for "not stated" in each kind."""
    if isinstance(kind, tuple):
        return tuple(blank(k) for k in kind[1:]) if kind[0] == "tup" else ()
    return {"int": 0, "dec": Decimal(0), "str": "", "bool": False}.get(kind, "")


def flatten(node, values, hint="", empty=blank):
    """Typed columns found in parsed values: [(type, column, label)]. empty: what stands for a quantity the wording leaves out."""
    out = []
    if isinstance(node, Fixed):
        return out
    if isinstance(node, Record):
        before, index, listed = "", 0, None
        for part in node.parts:
            if isinstance(part, str):
                before = part
                continue
            column = values if node.single else [v[index] for v in values]
            out += flatten(part, column, label(before) or hint, empty)
            if listed and part.kind == listed[0].item.kind and sum(map(wordy, tokens(before))) <= 1 + sum(map(wordy, tokens(listed[0].sep))):
                out += _table(part, [(*some, one) for some, one in zip(listed[1], column)], f"all {listed[2]}")       # "87, 80 and 23": the last item, with the list it may belong to
            listed = (part, column, label(before) or hint or "items") if isinstance(part, Sequence) and not isinstance(part.item, Either) else None
            index += 1
        return out
    if isinstance(node, Sequence):
        item, rows = node.item, values
        if isinstance(item, Either):
            out.append((("list", "int"), [tuple(v[0] for v in row) for row in rows], (hint + " forms").strip()))
            for i, form in enumerate(item.forms):
                picked = [tuple(v[1] for v in row if v[0] == i) for row in rows]
                tag = " ".join(label(p) for p in getattr(form, "parts", []) if isinstance(p, str)).strip() or hint
                out += _table(form, picked, tag)
            return out
        out += _table(item, rows, hint or "items")
        if node.arity and node.arity <= PLACES and out:
            kind, column, _ = out[0]
            for j in range(node.arity):
                out.append((kind[1], [row[j] for row in column], f"{hint or 'item'} {j + 1}"))
        return out
    if isinstance(node, Either):
        out.append(("int", [v[0] for v in values], (hint + " form").strip()))
        # What each form holds is offered too. The nth quantity of a kind shares one column across forms,
        # blank where a form has none; the form number says which reading applies.
        slots, order = {}, []
        for i, form in enumerate(node.forms):
            nth = Counter()
            for kind, column, tag in flatten(form, [v[1] for v in values if v[0] == i], hint, empty):
                key = (kind, nth[kind])
                nth[kind] += 1
                if key not in slots:
                    slots[key] = ({}, tag)
                    order.append(key)
                slots[key][0][i] = iter(column)
        for key in order:
            held, tag = slots[key]
            out.append((key[0], [next(held[v[0]]) if v[0] in held else empty(key[0]) for v in values], tag or hint))
        return out
    kind = fill(node.kind)
    if usable(kind):
        out.append((kind, list(values), hint))
    if isinstance(node, Real) and node.comma:           # "3,5" may also be a pair
        halves = [tuple(int(x) for x in str(v).split(".")) for v in values]
        out.append((("list", "int"), halves, hint or "items"))
        if all(len(h) == 2 for h in halves):
            out += [("int", [h[j] for h in halves], f"{hint or 'item'} {j + 1}") for j in range(2)]
    if isinstance(kind, tuple) and kind[0] == "tup" and len(kind) > 1:
        for j, k in enumerate(kind[1:]):
            if usable(k):
                out.append((k, [v[j] for v in values], f"{hint} part {j + 1}".strip()))
    return out


def trim(value, kind):
    if kind == "str":
        return value.strip() or value
    if kind == ("list", "str") and any(len(v) > 1 for v in value):
        return tuple(v.strip() for v in value)
    return value


def _table(item, rows, hint):
    """Columns for rows of like items."""
    while isinstance(item, Record) and item.single:
        item = item.fields[0]
    kind, out = item.kind, []
    if usable(kind):
        out.append((fill(("list", kind)), rows, hint))
    if isinstance(item, Record):
        before, j = "", 0
        for part in item.parts:
            if isinstance(part, str):
                before = part
                continue
            if usable(part.kind):
                out.append((fill(("list", part.kind)), [tuple(v[j] for v in row) for row in rows], f"{hint}: {label(before) or f'part {j + 1}'}"))
            j += 1
    return out


def settled(node, values):
    """The same structure, with the number of items in a list fixed wherever it never varied in all these values."""
    if isinstance(node, Sequence):
        sizes = {len(v) for v in values}
        return Sequence(node.sep, settled(node.item, [x for v in values for x in v]), sizes.pop() if len(sizes) == 1 else None, last=node.last)
    if isinstance(node, Record):
        columns = iter([values] if node.single else [[v[i] for v in values] for i in range(len(node.fields))])
        return Record([p if isinstance(p, str) else settled(p, next(columns)) for p in node.parts])
    if isinstance(node, Either):
        return Either([settled(f, [v[1] for v in values if v[0] == i]) for i, f in enumerate(node.forms)])
    return node


class Reading:
    """A reusable way of turning one kind of request into typed variables."""

    def __init__(self, texts, seconds=2.0):
        self.node = infer(texts, seconds)
        if isinstance(self.node, Fixed):
            self.node = Record([Text()])
        self.keep = None
        # A few texts that fit no common structure must not cost the others theirs.
        self.sample = [t for t in texts if reads(self.node, tidy(t))]
        if len(self.sample) < max(1, 0.6 * len(texts)):
            self.node, self.sample = Record([Text()]), list(texts)
        self.node = settled(self.node, [self.node.parse(tidy(t)) for t in self.sample])

    def raw(self, texts):
        """The varying stretches as written, for notation other mechanisms may understand."""
        if not isinstance(self.node, Record):
            return [("str", [t.strip() for t in texts], "whole text")]
        out, before = [], ""
        columns = iter(zip(*(self.node.split(tidy(t)) for t in texts)))
        for part in self.node.parts:
            if isinstance(part, str):
                before = part
                continue
            column = [c.strip() for c in next(columns)]
            if not isinstance(part, (Text, Whole, Real)) and max(map(len, column)) <= 4000:
                out.append(("str", column, (label(before) + " as written").strip()))
        return out

    def found(self, texts):
        values = [self.node.parse(tidy(t)) for t in texts]
        return flatten(self.node, values) + self.raw(texts)

    def columns(self, texts):
        """[(name, type, column, label)] for these texts. Raises Mismatch if one does not fit.

        Which quantities are kept, and their names, are settled once on the texts first read.
        """
        if self.keep is None:
            self.keep, seen = [], set()
            for i, (kind, column, _) in enumerate(self.found(self.sample)):
                key = (kind, tuple(column))
                if known(kind) and key not in seen:
                    seen.add(key)
                    self.keep.append((i, kind))
        found = self.found(texts)
        return [(f"v{n + 1}", kind, [trim(coerce(v, kind), kind) for v in found[i][1]], found[i][2]) for n, (i, kind) in enumerate(self.keep)]

    def unstated(self, text):
        """Names of the quantities that the wording of this text has no place for."""
        try:
            found = flatten(self.node, [self.node.parse(tidy(text))], empty=lambda kind: None)
        except (ValueError, LookupError):
            return set()
        return {f"v{n + 1}" for n, (i, _) in enumerate(self.keep) if i < len(found) and found[i][1][0] is None}

    def misfit(self, text):
        """Where a text follows the wording but holds something else than it should: [(label, type wanted, what stands there)]."""
        if not isinstance(self.node, Record):
            return []
        out, before = [], ""
        try:
            pieces = iter(Record([p if isinstance(p, str) else Text() for p in self.node.parts]).split(tidy(text)))
        except Mismatch:
            return []
        for part in self.node.parts:
            if isinstance(part, str):
                before = part
                continue
            piece = next(pieces).strip()
            try:
                part.parse(piece)
            except ValueError:
                out.append((label(before), part.kind, piece))
        return out

    def wording(self):
        return wording(self.node)

    def outline(self):
        return outline(self.node)


def wording(node):
    """Every fixed phrase in a structure, for constants and for matching new requests."""
    if isinstance(node, Fixed):
        return [node.text]
    if isinstance(node, Record):
        return [t for p in node.parts for t in ([p] if isinstance(p, str) else wording(p))]
    if isinstance(node, Sequence):
        return wording(node.item)
    if isinstance(node, Either):
        return [t for f in node.forms for t in wording(f)]
    return []


def outline(node):
    """Short human description of a structure."""
    if isinstance(node, Record):
        return "".join(p if isinstance(p, str) else "{" + outline(p) + "}" for p in node.parts)
    if isinstance(node, Sequence):
        return f"list of {outline(node.item)} split by {node.sep!r}" + (f" and at last {node.last!r}" if node.last else "")
    if isinstance(node, Either):
        return " or ".join(outline(f) for f in node.forms)
    if isinstance(node, Fixed):
        return repr(node.text)
    if isinstance(node, Notation):
        return f"notation {node.kind}"
    return node.name
