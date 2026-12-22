"""Cut what was typed or read into sentences and rows, each keeping the exact places its words came from."""
import re

from .form import Part, Passage

NAMES = {"kind", "item", "what", "name", "thing", "member", "part", "type"}
NUMBERS = {"number", "count", "how many", "quantity", "total"}
SAID = {"statement", "sentence", "request", "requirement", "rule", "text", "fact"}
AMOUNT = ("quantity", "of", "from", "to")                   # and, optionally, "start"
LABELS = ("deliverable", "deadline", "audience", "outcome", "loss", "if wrong", "preference", "fact", "limit", "purpose", "rule", "requirement")
LABEL = re.compile(rf"\s*(?:{'|'.join(LABELS)})\s*:", re.I)
BULLET = re.compile(r"\s*(?:[-*\u2022]|\(?\d{1,2}[.)]|#+)\s+")
ZONE = r"(?:UTC|GMT|Z|[A-Z][A-Za-z_]+/[A-Z][A-Za-z_/]+|[A-Z]{2,5}\b|\(|[+-]\d)"
END = re.compile(rf"(?:(?<=[ap]\.m)\.(?=\s+(?!{ZONE})[A-Z])|(?<![ap]\.m)(?<!\be\.g)(?<!\bi\.e)(?<!\b[A-Z])[.!?;])(?=\s|$)")

QUOTE = re.compile(r'(?<!\d)"|[\u201c\u201d]')              # a mark right after a figure stands for inches


def typed(words):
    """The sentences of a typed request. Every one says at which character it starts."""
    lines = [dict(text=line, at=dict(line=i), sure=1.0, others=[]) for i, line in enumerate(words.split("\n"), 1)]
    found, at = [], 0
    for p in _prose("request", lines):
        start = words.index(p.text[:1], at) if p.text else at
        whole = re.compile(r"\s+".join(map(re.escape, p.text.split()))).search(words, at)
        start, at = (whole.start(), whole.end()) if whole else (start, start)
        found.append(Passage("request", words[start:at], p.parts, start, quoted=p.quoted))
    return found


def of(read):
    """(passages, problems): everything a file says, and the tables whose columns nobody explained."""
    found, unknown = [], []
    for block in read.get("blocks", ()):
        if block["kind"] == "prose":
            found += _prose(read["name"], block["lines"])
        else:
            rows, why = _table(read["name"], block["rows"])
            found += rows
            unknown += [dict(at=block["at"], why=why)] if why else []
    return found, unknown


def _prose(source, lines):
    """Join wrapped lines, then cut at the ends of sentences. A blank line, a list mark or a label starts afresh."""
    chunks, now, before = [], [], ""
    for x in lines:
        mark = BULLET.match(x["text"])
        if not x["text"].strip() or mark or LABEL.match(x["text"]) or LABEL.match(before):
            chunks, now = chunks + [now], []
        if x["text"].strip():
            now.append((x, mark.end() if mark else 0))
        before = x["text"]
    out, quoted = [], False
    for chunk in chunks + [now]:
        text, parts = "", []
        for x, skip in chunk:
            text += " " if text else ""
            base = len(text) - skip
            for p in x.get("parts") or [dict(start=skip, end=len(x["text"]), at=x["at"], sure=x["sure"], others=x["others"])]:
                if p["end"] > skip:
                    parts.append(Part(base + max(p["start"], skip), base + p["end"], p["at"], p["sure"], tuple(p["others"])))
            text += x["text"][skip:]
        cuts = [0, *(m.end() for m in END.finditer(text)), len(text)]
        for a, b in zip(cuts, cuts[1:]):
            piece, inside_quote = text[a:b], quoted
            for mark in QUOTE.findall(piece):
                quoted = mark == "\u201c" or mark == '"' and not quoted
            a += len(piece) - len(piece.lstrip())
            b = a + len(piece.strip())
            if b > a and re.search(r"\w", text[a:b]):
                inside = [Part(max(p.start, a) - a, min(p.end, b) - a, p.at, p.sure, p.others, p.note) for p in parts if p.start < b and p.end > a]
                out.append(Passage(source, text[a:b], tuple(inside), quoted=inside_quote))
    return out


def _table(source, rows):
    """Rows as sentences, for the few kinds of table whose columns say what they mean. Any other table says nothing by itself."""
    if not rows:
        return [], None
    names = [re.sub(r"\s+", " ", c["text"].lower()).strip(" :") for c in rows[0]]
    at = lambda wanted: next((i for i, n in enumerate(names) if n in wanted), None)
    said = [i for i, n in enumerate(names) if n in SAID]
    if all(n in names for n in AMOUNT):
        where = [names.index(n) for n in (*AMOUNT, *(("start",) if "start" in names else ()))]
        make = lambda cells: ["Each ", cells[1], " has a ", cells[0], " from ", cells[2], " to ", cells[3]] + (
            [", starting at ", cells[4]] if len(cells) > 4 and cells[4]["text"] else [])
    elif at(NAMES) is not None and at(NUMBERS) is not None:
        where = [at(NAMES), at(NUMBERS)]
        make = lambda cells: ["There are ", cells[1], " ", cells[0]]
    elif said:
        where = said[:1]
        make = lambda cells: [cells[0]]
    elif len(names) == 2 and all(len(r) == 2 for r in rows) and any(LABEL.match(r[0]["text"].rstrip(" :") + ":") for r in rows):
        return [_made(source, [r[0], ": ", r[1]]) for r in rows if r[1]["text"]], None
    else:
        return [], f"nothing says what the columns mean: {', '.join(n or '(no name)' for n in names)}"
    out, short = [], 0
    for r in rows[1:]:
        cells = _under(rows[0], r, where)
        if cells and all(c["text"] for c in cells[:4 if len(where) >= 4 else len(cells)]):
            out.append(_made(source, make(cells)))
        else:
            short += 1
    spare = [n for i, n in enumerate(names) if i not in where and n]
    why = [f"{short} rows have an empty cell where a value is needed"] * bool(short) + [f"these columns were not used: {', '.join(spare)}"] * bool(spare)
    return out, "; ".join(why) or None


def _under(head, row, where):
    """The cells of a row that stand under the wanted headings, by column and not by order."""
    by = {c["at"].get("column"): c for c in row}
    empty = lambda h: dict(text="", at=h["at"], sure=1.0, others=[])
    return [by.get(head[i]["at"].get("column")) or empty(head[i]) for i in where]


def _made(source, bits):
    text, parts = "", []
    for b in bits:
        if isinstance(b, str):
            text += b
            continue
        for p in b.get("parts") or [dict(start=0, end=len(b["text"]), at=b["at"], sure=b["sure"], others=b["others"])]:
            at = {**b["at"], **p["at"], **({"formula": b["formula"]} if b.get("formula") else {})}
            parts.append(Part(len(text) + p["start"], len(text) + p["end"], at, p["sure"], tuple(p["others"]), b.get("note")))
        text += b["text"]
    return Passage(source, text, tuple(parts), made_from_cells=True)
