"""Read text, CSV and XLSX into plain blocks with exact places. Runs inside the limited process (worker.py) only.

Nothing in a file is ever run. A formula is kept as words beside the value the file last held for it, and that value is
marked as not worked out again. What cannot be read is reported with its place and the reason.
"""
import csv
import io
import re
import zipfile
import xml.etree.ElementTree as ET

MOST_CELLS, MOST_TEXT = 50_000, 32_767
MOST_PACKED, MOST_RATIO, MOST_FILES = 60_000_000, 200, 2_000


class Refused(ValueError):
    """The file cannot be read, with the reason a person can act on."""


def text(data):
    """Unicode text, or a refusal. A guess at another encoding could change a character without anyone knowing."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        coded = "utf-16"
    else:
        coded = "utf-8-sig"
    try:
        found = data.decode(coded)
    except UnicodeDecodeError as e:
        raise Refused(f"unsupported: this is not UTF-8 or marked UTF-16 text (byte {e.start})") from None
    if "\0" in found:
        raise Refused("unsupported: this is not text, it holds null characters")
    return found


def item(words, at, sure=1.0, others=(), **more):
    return dict(text=words, at=at, sure=sure, others=list(others), **more)


def read_text(data):
    lines = [item(line, dict(line=i)) for i, line in enumerate(text(data).splitlines(), 1)]
    return dict(format="text", method="native text", blocks=[dict(kind="prose", at={}, lines=lines)], unsupported=[], notes=[])


def read_csv(data):
    whole = text(data)
    head = next((x for x in whole.splitlines() if x.strip()), "")
    marks = sorted(",;\t|", key=head.count, reverse=True)
    if head.count(marks[0]) and head.count(marks[0]) == head.count(marks[1]):
        raise Refused("unsupported: two different characters could be what separates the columns")
    rows, cells, began = [], 0, 1
    reader = csv.reader(io.StringIO(whole, newline=""), delimiter=marks[0], strict=True)
    try:
        for n, row in enumerate(reader, 1):
            cells += len(row)
            if cells > MOST_CELLS:
                raise Refused(f"unsupported: more than {MOST_CELLS} cells")
            rows.append([item(v.strip(), dict(row=n, column=c, line=began)) for c, v in enumerate(row, 1)])
            began = reader.line_num + 1
    except csv.Error as e:
        raise Refused(f"unsupported: the table is broken at line {reader.line_num}: {e}") from None
    return dict(format="csv", method="native cells", blocks=[dict(kind="table", at={}, rows=_filled(rows))], unsupported=[], notes=[])


def _filled(rows):
    return [r for r in rows if any(c["text"] for c in r)]


# ---- workbooks

def _local(tag):
    return tag.rpartition("}")[2]


def _xml(book, name):
    data = book.read(name)
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data or b"\0" in data:          # other codings could hide a declaration
        raise Refused(f"unsupported: {name} declares its own entities or is not UTF-8")          # the way small files grow without end
    try:
        return ET.fromstring(data)
    except ET.ParseError as e:
        raise Refused(f"unsupported: {name} is broken: {e}") from None


def _said(node):
    """All the text in a cell or shared string, leaving out the reading aids some languages add."""
    return "".join(t.text or "" for run in node for t in ([run] if _local(run.tag) == "t" else run)
                   if _local(run.tag) in ("t", "r") and _local(t.tag) == "t")


def safe(data):
    """Look at the list of contents before opening any of it."""
    try:
        book = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise Refused("unsupported: this is not a readable workbook") from None
    parts = book.infolist()
    if len(parts) > MOST_FILES or sum(p.file_size for p in parts) > MOST_PACKED:
        raise Refused("unsupported: the workbook grows past the allowed size when opened")
    if any(p.file_size > 1_000_000 and p.file_size > MOST_RATIO * max(p.compress_size, 1) for p in parts):
        raise Refused("unsupported: part of the workbook is packed too tightly to be ordinary")
    if any(p.flag_bits & 1 for p in parts):
        raise Refused("unsupported: the workbook is locked")
    if len({p.filename for p in parts}) != len(parts):
        raise Refused("unsupported: two parts of the workbook have the same name")
    return book


def _dates(book, names):
    """The styles that show a number as a date or time, which is not the number a person sees."""
    if "xl/styles.xml" not in names:
        return set()
    root = _xml(book, "xl/styles.xml")
    own = {int(f.get("numFmtId")): re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", f.get("formatCode", "")) for f in root.iter() if _local(f.tag) == "numFmt"}
    styles = next((x for x in root if _local(x.tag) == "cellXfs"), ())
    dated = lambda i: 14 <= i <= 22 or 27 <= i <= 36 or 45 <= i <= 47 or 50 <= i <= 58 or bool(re.search(r"[ymdhs]", own.get(i, ""), re.I))
    return {str(n) for n, x in enumerate(styles) if dated(int(x.get("numFmtId", 0)))}


def read_xlsx(data):
    book = safe(data)
    names = set(book.namelist())
    if "xl/workbook.xml" not in names:
        raise Refused("unsupported: this is a packed file, but not a workbook")
    notes, unsupported = [], []
    if any(n.lower().endswith("vbaproject.bin") for n in names):
        notes.append("The workbook holds macros. They were not run or read.")
    if any(re.match(r"xl/(?:comments|threadedComments)", n) for n in names):
        notes.append("The workbook holds comments. They were not read.")
    if any(n.startswith("xl/externalLinks/") for n in names):
        notes.append("The workbook points at other files. They were not opened.")
    for n in sorted(names):
        if re.match(r"xl/(media|charts|embeddings)/[^/]+$", n):
            unsupported.append(dict(at=dict(part=n), why="pictures, charts and packed files inside a workbook are not read"))
    shared = [_said(x) for x in _xml(book, "xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in names else []
    dates = _dates(book, names)
    links = {r.get("Id"): r.get("Target") for r in _xml(book, "xl/_rels/workbook.xml.rels")}
    blocks, count = [], 0
    for sheet in (s for s in _xml(book, "xl/workbook.xml").iter() if _local(s.tag) == "sheet"):
        title = sheet.get("name")
        target = links.get(next((v for k, v in sheet.attrib.items() if _local(k) == "id"), None)) or ""
        path = target.lstrip("/") if target.startswith("/") else "xl/" + target
        if path not in names or not path.startswith("xl/worksheets/"):
            unsupported.append(dict(at=dict(sheet=title), why="this kind of sheet is not read"))
            continue
        root, rows = _xml(book, path), []
        if sheet.get("state", "visible") != "visible":
            notes.append(f'Sheet "{title}" is hidden. It was read.')
        for m in (x for x in root.iter() if _local(x.tag) == "mergeCell"):
            unsupported.append(dict(at=dict(sheet=title, cells=m.get("ref")), why="joined cells: only the first one holds the value"))
        for row in (x for x in root.iter() if _local(x.tag) == "row"):
            cells = []
            for c in (x for x in row if _local(x.tag) == "c"):
                count += 1
                if count > MOST_CELLS:
                    raise Refused(f"unsupported: more than {MOST_CELLS} cells")
                cells.append(_cell(c, title, shared, dates, row.get("hidden") == "1"))
            rows.append(cells)
        blocks.append(dict(kind="table", at=dict(sheet=title), rows=_filled(rows)))
    return dict(format="xlsx", method="native cells", blocks=blocks, unsupported=unsupported, notes=notes)


def _cell(c, sheet, shared, dates, hidden):
    ref = re.fullmatch(r"([A-Z]{1,3})(\d+)", c.get("r", ""))
    if not ref:
        raise Refused(f'unsupported: a cell in sheet "{sheet}" does not say where it is')
    column = 0
    for letter in ref[1]:
        column = column * 26 + ord(letter) - 64
    parts = {_local(x.tag): x for x in c}
    raw, kind, more = (parts["v"].text or "") if "v" in parts else "", c.get("t", "n"), {}
    try:
        words = shared[int(raw)] if kind == "s" and raw else _said(parts["is"]) if kind == "inlineStr" and "is" in parts else raw
    except (ValueError, IndexError):
        raise Refused(f"unsupported: cell {ref[0]} points at text that is not there") from None
    if len(words) > MOST_TEXT:
        raise Refused(f"unsupported: cell {ref[0]} holds more than {MOST_TEXT} characters")
    if kind == "b":
        words = {"1": "true", "0": "false"}.get(raw, "")
    if kind == "n" and re.fullmatch(r"-?\d+\.0+", words):
        words = words.partition(".")[0]
    if hidden:
        more["note"] = "in a hidden row"
    if kind == "n" and words and c.get("s") in dates:
        more["note"], words = "a date or time kept as a number: not read", ""
    if kind == "e":
        more["note"], words = f"the cell shows an error, {raw}", ""
    if "f" in parts:
        more["formula"] = "=" + (parts["f"].text or "")
        more["note"] = "the value the file last held for a formula, not worked out again" if raw and kind != "e" \
            else "a formula with no saved value: not worked out"
    return item(words.strip(), dict(sheet=sheet, row=int(ref[2]), column=column, cell=ref[0]), **more)
