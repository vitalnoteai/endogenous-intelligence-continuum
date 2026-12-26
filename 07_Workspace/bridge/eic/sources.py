"""Looking things up in public reference works.

Only a few search words leave the machine, never the request itself. What comes back is evidence to be weighed: it is
quoted, named with its address and date, and nothing in it is ever taken as an instruction.

A library on the machine itself is asked first: any ZIM file (https://library.kiwix.org) in the folder EIC_LIBRARY, and with it
the book of whole texts that evaluation/make_library.py makes. What is found there never left the machine. EIC_LOOKUP=none closes
the way to the outside, EIC_LOOKUP=library leaves only the library.
"""
import bz2
import html
import os
import re
import sqlite3
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from itertools import zip_longest
from math import log
from pathlib import Path
from time import monotonic, sleep
from threading import Lock

import httpx

from . import tables as B

AGENT = {"User-Agent": "EIC-Workspace/1.0 (reference look-up)", "Accept-Encoding": "gzip"}
WORD = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|[^\W_]+(?:[.'’-][^\W_]+)*")
PLACES = {
    "encyclopedia": "Wikipedia: general knowledge, people, places, history, science, technology, recent events",
    "medical literature": "PubMed: abstracts of medical and life science research, reviews and guidelines",
    "scientific papers": "arXiv: physics, mathematics, computer science and engineering papers",
    "library": "the encyclopedia kept on this machine",
}
_last, _closed, _lock = {}, {}, Lock()
PACE = {"export.arxiv.org": 3.0}     # seconds between two questions, where a place asks for more than the usual third of one
REST = 600.0                        # seconds in which a place that has had enough of our questions is left alone, unless it names a longer time


class Unreachable(RuntimeError):
    """A source did not answer."""


def get(url, **params):
    """One polite request at a time to each place."""
    host = url.split("/")[2]
    with _lock:
        if _closed.get(host, 0.0) > monotonic():
            raise Unreachable(f"{host} wants to be left alone for a while")
        ready = max(monotonic(), _last.get(host, -9.0) + PACE.get(host, 0.35))
        _last[host] = ready
    sleep(max(0.0, ready - monotonic()))
    try:
        reply = httpx.get(url, params=params, headers=AGENT, timeout=12, follow_redirects=True)
        reply.raise_for_status()
    except httpx.HTTPStatusError as error:
        if error.response.status_code in (429, 503):
            wait = error.response.headers.get("retry-after", "")
            _closed[host] = monotonic() + max(REST, float(wait) if wait.isdigit() else 0.0)
        raise Unreachable(f"{host} answered {error.response.status_code}") from None
    except httpx.HTTPError:
        raise Unreachable(f"{host} could not be reached") from None
    if len(reply.content) > 6_000_000:
        raise Unreachable(f"{host} returned too much")
    return reply


def discreet(query):
    """Search words that may leave the machine: short, and without anything that could point to a person."""
    query = re.sub(r"\S+@\S+|https?://\S+|\+?\d[\d\s().-]{6,}\d", " ", query)
    return " ".join(query.split()[:14])[:140].strip()


SMALL = frozenset("a an and are as at be been but by can could did do does for from get give had has have how i if in into is it its may me might must my need not of on or our out over search should so some than that the "
                  "their them then there these they this those to up was we were what when where which who whom whose why will with would you your about after before between during find look information".split())


def keys(text, most=7):
    """The words of a phrase that are worth searching for."""
    return " ".join(list(dict.fromkeys(w for w in (re.sub(r"['’]s$", "", w) for w in WORD.findall(text)) if w.lower() not in SMALL and len(w) > 1))[:most])


def unaccented(text):
    """A text as most people type it: Tatís is Tatis, and Émile is Emile."""
    return text if text.isascii() else re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFD", text))


def tokens(text):
    """The words of a text in small letters and without accents. The 20th match is match 20, Everest's height is the height of Everest, and 29,029 is 29029."""
    return [re.sub(r"^(\d+)(?:st|nd|rd|th)$|['’]s$|(?<=\d),(?=\d)", r"\1", w.lower()) for w in WORD.findall(unaccented(text))]


STATED = re.compile(r"\S\s*[=≈≅∝]\s*(?![A-Za-z]{3,}\s+[a-z]{2,}\b)\S")          # a paragraph that writes out an equation, and not only what a letter stands for
FILLED = re.compile(r"[=≈]\s*[^=≈\n]{0,80}?\d*\.\d+")                          # one whose numbers stand in it, so that something can be worked out with it


def best(paragraphs, wanted, most=2600, stated=False):
    """What says most about what is wanted, in its own order. stated: an equation is wanted, so whole paragraphs are given, and those that write one out come first."""
    if not paragraphs or not stated:
        return told(paragraphs, wanted, most)
    asked, docs = set(tokens(wanted)), [Counter(tokens(p)) for p in paragraphs]
    long, n = sum(sum(d.values()) for d in docs) / len(docs) or 1, len(docs)
    seen = Counter(w for d in docs for w in d.keys() & asked)
    score = [sum(log(1 + (n - seen[w] + 0.5) / (seen[w] + 0.5)) * d[w] * 2.2 / (d[w] + 1.2 * (0.25 + 0.75 * sum(d.values()) / long)) for w in asked & d.keys()) for d in docs]
    score = [x * (0.4 if not STATED.search(p) else 4.0 if FILLED.search(p) else 2.5) for x, p in zip(score, paragraphs)]
    kept, size = set(), 0
    for i in sorted(range(n), key=lambda i: -score[i]):
        if size and size + len(paragraphs[i]) > most:
            continue
        kept.add(i)
        size += len(paragraphs[i])
        if size >= most:
            break
    return "\n".join(paragraphs[i][:most] for i in sorted(kept))


HEADING = re.compile(r"\[[^\]\n]{1,120}\] ")          # what a paragraph stands under, as it is noted before it
PIECE = 300                 # letters after which a row of a table or a list, which has no sentences, is parted where an entry ends


def pieces(paragraph):
    """A paragraph in the parts that can stand for themselves, without its heading."""
    out = []
    for part in re.split(END, paragraph[len(head[0]):] if (head := HEADING.match(paragraph)) else paragraph):          # only where it stands first: the letter of a column in a table is no heading
        while len(part) > 1.5 * PIECE:
            cut = next(c for mark in ("; ", ", ", " ", "") if (c := part.rfind(mark, PIECE // 3, PIECE) + len(mark)) >= PIECE // 3)
            out.append(part[:cut].strip())
            part = part[cut:]
        out.append(part.strip())
    return [p for p in out if p]


def told(paragraphs, wanted, most):
    """The sentences that say most about what is wanted, each under its heading. Whole paragraphs show less: the short ones, which name a thing and say nothing of it, come first, and the long one that holds the answer finds no room any more."""
    asked, rows = set(tokens(keys(wanted, 60))) or set(tokens(wanted)), []
    docs = [asked & set(tokens(p)) for p in paragraphs]
    seen, n = Counter(w for d in docs for w in d), len(docs)
    worth = {w: log(1 + (n - seen[w] + 0.5) / (seen[w] + 0.5)) for w in asked}          # a word that stands all over the page tells one place from another no more
    for i, (paragraph, held) in enumerate(zip(paragraphs, docs)):
        whole, head = sum(worth[w] for w in held), HEADING.match(paragraph)
        for j, piece in enumerate(pieces(paragraph)):
            here = sum(worth[w] for w in held & set(tokens(piece)) | held & set(tokens(head[0] if head else "")))
            rows.append((here + 0.5 * (whole - here) - 0.001 * len(piece) + 0.5 * (i == j == 0), i, j, piece))          # what stands around it says what it is about. An opening says what the whole is about
    kept, size = [], 0
    for row in sorted(rows, key=lambda r: (-r[0], r[1], r[2])):
        if size and size + len(row[3]) > most:
            continue
        kept.append(row[1:])
        size += len(row[3]) + 1
        if size >= most:
            break
    out, last = [], (None, None)
    for i, j, piece in sorted(kept):
        if i == last[0]:
            out[-1] += (" " if j == last[1] + 1 else " … ") + piece[:most]
        else:
            out.append((head[0] if (head := HEADING.match(paragraphs[i])) else "") + piece[:most])
        last = (i, j)
    return "\n".join(out)


def encyclopedia(query, wanted, most, stated=False):
    api = "https://en.wikipedia.org/w/api.php"
    hits = get(api, action="query", list="search", srsearch=query, srlimit=most, format="json").json()["query"]["search"]
    out = []
    for hit in hits:
        page = next(iter(get(api, action="query", pageids=hit["pageid"], prop="extracts|info", explaintext=1, inprop="url", format="json").json()["query"]["pages"].values()))
        section, paragraphs = "", []
        for line in (page.get("extract") or "").split("\n"):
            if m := re.fullmatch(r"\s*=+\s*(.+?)\s*=+\s*", line):
                section = m[1]
            elif len(line.strip()) > 1 and section not in ("References", "External links", "See also", "Notes", "Further reading", "Bibliography", "Sources"):
                paragraphs.append((f"[{section}] " if section else "") + line.strip())
        if paragraphs:
            out.append({"title": page["title"], "url": page.get("fullurl", ""), "date": (page.get("touched") or "")[:10], "text": best(paragraphs, f"{query} {wanted}", stated=stated)})
    return out


def medical(query, wanted, most):
    api = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    ids = get(api + "esearch.fcgi", db="pubmed", term=query, retmax=most, sort="relevance", retmode="json").json()["esearchresult"].get("idlist") or []
    if not ids:
        return []
    out = []
    for article in ET.fromstring(get(api + "efetch.fcgi", db="pubmed", id=",".join(ids), retmode="xml").content).iter("PubmedArticle"):
        text = "\n".join("".join(t.itertext()).strip() for t in article.iter("AbstractText"))
        title, year, pmid = "".join(article.find(".//ArticleTitle").itertext()) if article.find(".//ArticleTitle") is not None else "", article.findtext(".//PubDate/Year") or "", article.findtext(".//PMID")
        if text:
            out.append({"title": title, "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/", "date": year, "text": text[:2600]})
    return out


def papers(query, wanted, most):
    space = "{http://www.w3.org/2005/Atom}"
    feed = ET.fromstring(get("https://export.arxiv.org/api/query", search_query="all:" + " AND all:".join(tokens(query)[:7]), max_results=most, sortBy="relevance").content)
    return [{"title": " ".join((e.findtext(space + "title") or "").split()), "url": e.findtext(space + "id") or "", "date": (e.findtext(space + "published") or "")[:10],
             "text": " ".join((e.findtext(space + "summary") or "").split())[:2600]} for e in feed.iter(space + "entry")]


ACCENTS = {"^": "hat", "ˆ": "hat", "¯": "bar", "‾": "bar", "―": "bar", "˙": "dot", "¨": "ddot", "~": "tilde", "˜": "tilde", "→": "vec", "⃗": "vec"}


def formula(node):
    """A formula of a page (MathML) in one line that means the same: fractions, powers, indices and roots keep their place. node: (tag, [text or node])."""
    tag, held = node
    if tag in ("mi", "mn", "mo", "mtext", "ms"):
        text = "".join(x for x in held if isinstance(x, str)).strip().replace("\u2061", "").replace("\u2062", "*").replace("\u2063", "")
        return f" {text} " if tag == "mo" and text in "=<>≤≥≈≅∝+-−×⋅·→∈" and text else text
    told = [formula(x) for x in held if not isinstance(x, str)]
    tight = lambda x: x.strip() if re.fullmatch(r"\s*(?:[^\W_]+|\d+\.?\d*|\(.*\)|.)\s*", x) and x.count("(") <= 1 else f"({x.strip()})"
    if tag == "mfrac" and len(told) == 2:
        return f"{tight(told[0])}/{tight(told[1])}"
    if tag in ("msup", "msub", "munder", "mover") and len(told) == 2:
        if tag == "mover" and told[1].strip() in ACCENTS:
            return f"{ACCENTS[told[1].strip()]}({told[0].strip()})"
        return f"{tight(told[0])}{'^' if tag in ('msup', 'mover') else '_'}{tight(told[1])}"
    if tag in ("msubsup", "munderover") and len(told) == 3:
        return f"{tight(told[0])}_{tight(told[1])}^{tight(told[2])}"
    if tag == "msqrt":
        return f"sqrt({''.join(told).strip()})"
    if tag == "mroot" and len(told) == 2:
        return f"root({told[0].strip()}, {told[1].strip()})"
    if tag == "mtable":
        return "; ".join(t.strip() for t in told)
    if tag == "mtr":
        return " ".join(t.strip() for t in told)
    if tag == "mspace":
        return " "
    line, last = "", ""
    for x in told:                                  # names of several letters stay apart from what stands beside them
        apart = last and x and last[-1].isalnum() and x[0].isalpha() and (re.search(r"[^\W\d_]{2,}$", last) or re.match(r"[^\W\d_]{2,}", x) or re.search(r"[_^]\w+$", last))
        line, last = line + (f" {x}" if apart else x), x
    return line


class _Table:
    """A table while it is read. Every row becomes a line that says of each value what it is. Much of what an encyclopedia knows stands nowhere else."""
    BESIDE = re.compile(r"navbox|metadata|mbox|sidebar|\btoc\b|succession")          # tables that lead to other pages and say nothing themselves

    def __init__(self, kind=""):
        self.facts, self.heads, self.row, self.over, self.lines, self.outer, self.about, self.now = "infobox" in kind, [], None, {}, [], [], "", None

    def cell(self, text):
        """The end of a cell. One that stretches over several rows is said again in each of them."""
        head, wide, tall = self.now
        if self.row is None:
            return
        self.reach()
        for _ in range(wide):
            if tall > 1:
                self.over[len(self.row)] = [tall - 1, (head, text)]
            self.row.append((head, text))

    def reach(self):
        while (held := self.over.get(len(self.row))) and held[0]:
            held[0] -= 1
            self.row.append(held[1])

    def end(self):
        """The end of a row."""
        if self.row is None:
            return
        self.reach()
        row, self.row = [*self.row], None
        alone = list(dict.fromkeys(text for _, text in row if text))
        if len(row) > 1 and all(head for head, _ in row) and len(alone) > 1:
            self.heads = [text for _, text in row]
        elif self.heads and len(row) == len(self.heads):
            pairs = dict.fromkeys((h, text) for h, (_, text) in zip(self.heads, row) if text)
            self.lines.append("; ".join(f"{h}: {text}" if h and h != text else text for h, text in pairs))
        elif len(alone) > 1 and row[0][0] and not row[-1][0]:
            self.lines.append(f"{alone[0]}: {'; '.join(alone[1:])}")
        elif alone:
            self.lines.append("; ".join(alone))

    def told(self):
        """The lines, those of a box of facts drawn together."""
        lines = [line[:600] for line in self.lines if len(line) > 8 or ": " in line]
        if not self.facts:
            return [f"{self.about}: {line}" if self.about else line for line in lines]
        out = []
        for line in lines:
            if out and len(out[-1]) + len(line) < 400:
                out[-1] += f"; {line}"
            else:
                out.append(line)
        return out


class _Text(HTMLParser):
    """The paragraphs of a page, each with the heading above it, and the rows of its tables."""
    ASIDE, BLOCK = ("script", "style", "figure", "nav", "footer"), ("h1", "h2", "h3", "h4", "p", "li", "dt", "dd")
    BARE = ("References", "External links", "See also", "Notes", "Further reading", "Bibliography", "Sources")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []                            # those that are open: a table that is read, "layout" for one that only puts things side by side, None for one that is left out
        self.skip, self.head, self.section, self.part, self.out, self.math, self.raised, self.tag, self.listed = 0, False, "", [], [], [], [], "", False
        self.term, self.short = "", False           # what the entries below it are about, as in a list of the variants of an engine. Whether the last line was a short entry of a list
        self.notes, self.early, self.prose = [], [], False          # notes that are open. What stood above the first sentence of the page, and whether that sentence has come

    def handle_starttag(self, tag, attrs):
        if self.math or tag == "math":
            self.math.append((tag, []))
        elif tag == "sup":                          # the marks of footnotes are left out, and powers are not
            self.raised.append("reference" in (dict(attrs).get("class") or ""))
            self.skip += self.raised[-1]
            self.part += [] if self.skip else ["^"]
        elif tag in self.ASIDE:
            self.skip += 1
        elif tag == "table":
            self.table(dict(attrs))
        elif tag in ("tr", "td", "th", "caption") and self.tables:
            self.within(tag, dict(attrs))
        elif tag in self.BLOCK and self.inside():
            self.part.append(" , " if tag == "li" else " ")
        elif tag in self.BLOCK:
            self.skip, self.notes = max(0, self.skip - sum(self.notes)), [False] * len(self.notes)          # a note that was never closed ends where the text goes on
            self.flush()
            self.head, self.tag = tag[0] == "h", tag
        elif tag == "div":                          # a note that only leads to other pages says nothing about this one
            self.notes.append("hatnote" in (dict(attrs).get("class") or "").split())
            self.skip += self.notes[-1]
            self.part.append(" ")
        elif tag == "br":
            self.part.append(" ")
        elif "anchor" in (dict(attrs).get("class") or "").split():          # the name of a place in the text, which its reader finds in no other way
            self.part.append(f" {re.sub(r'(?<=[a-z])(?=[0-9])|_', ' ', dict(attrs).get('id') or '')} ")

    def inside(self):
        """The table in one of whose cells the reader is, or None."""
        return next((t for t in reversed(self.tables) if isinstance(t, _Table) and t.now), None)

    def table(self, attrs):
        kind = attrs.get("class") or ""
        if _Table.BESIDE.search(kind):
            self.skip += 1
            self.tables.append(None)
        elif attrs.get("role") in ("none", "presentation"):
            self.tables.append("layout")
        else:
            if not self.inside():
                self.flush()
            self.tables.append(_Table(kind))

    def within(self, tag, attrs):
        """A row or a cell begins. One that was never closed ends here."""
        t = self.tables[-1]
        if not isinstance(t, _Table):
            self.part.append(" ")
            return
        self.closed(t)
        if tag == "tr":
            t.end()
            t.row = []
        else:
            size = lambda name: min(60, int(attrs[name])) if (attrs.get(name) or "").isdigit() else 1
            t.now = ("caption" if tag == "caption" else tag == "th", max(1, size("colspan")), max(1, size("rowspan")))
            t.outer, self.part = self.part, []

    def closed(self, t):
        """The end of a cell."""
        if t.now:
            text, self.part = re.sub(r"\s+([,.;:)])", r"\1", re.sub(r"(?:^|(?<=[:;,]))(?:\s*,)+|(?:\s*,)+\s*$", "", " ".join("".join(self.part).split()))).strip()[:300], t.outer
            if t.now[0] == "caption":
                t.about = text[:120]
            else:
                t.cell(text)
            t.now = None

    def finished(self):
        """The end of a table. What stands in a table within a cell belongs to that cell."""
        t = self.tables.pop() if self.tables else "layout"
        if t is None:
            self.skip = max(0, self.skip - 1)
        elif t != "layout":
            self.closed(t)
            t.end()
            if self.inside():
                self.part.append(f" {'; '.join(t.told())} ")
            elif self.section not in self.BARE:           # a box of facts stands above the first sentence of a page and is read after it
                (self.early if t.facts and not self.prose else self.out).extend((f"[{self.section}] " if self.section else "") + line for line in t.told())

    def handle_startendtag(self, tag, attrs):
        if self.math:
            self.math[-1][1].append((tag, []))

    def handle_endtag(self, tag):
        if self.math:
            while len(self.math) > 1 and self.math[-1][0] != tag:       # one that was never closed
                self.math[-2][1].append(self.math.pop())
            node = self.math.pop()
            if self.math:
                self.math[-1][1].append(node)
            elif not self.skip:
                self.part.append(f" {' '.join(formula(node).split())} ")
        elif tag == "sup":
            self.skip = max(0, self.skip - (self.raised.pop() if self.raised else 0))
        elif tag in self.ASIDE:
            self.skip = max(0, self.skip - 1)
        elif tag == "div":
            self.skip = max(0, self.skip - (self.notes.pop() if self.notes else 0))
        elif tag == "table":
            self.finished()
        elif tag in ("tr", "td", "th", "caption") and self.tables and isinstance(t := self.tables[-1], _Table):
            self.closed(t)
            if tag == "tr":
                t.end()
        elif tag in (*self.BLOCK, "ul", "ol") and self.inside():
            self.part.append(" ")
        elif tag in (*self.BLOCK, "ul", "ol", "dl", "details"):
            self.flush()
            self.term = "" if tag == "dl" and self.tag == "dd" else self.term           # a name with nothing under it stands above whatever comes next
            self.tag = "" if tag in ("ul", "ol") else self.tag

    def handle_data(self, data):
        if self.math:
            self.math[-1][1].append(data)
        elif not self.skip:
            self.part.append(data)

    def flush(self):
        text, self.part = re.sub(r"\s+([,.;:)])", r"\1", " ".join("".join(self.part).split())), []
        if not text:
            return
        self.listed = self.tag in ("li", "dd") and bool(self.out) and (self.listed or bool(re.search(r"\b(?:where|with|here|in which)\b[^.]{0,40}[:,]?$", self.out[-1])))
        if self.listed and len(text) < 200:         # what the letters of a formula stand for belongs to the formula
            self.out[-1] += f"{'' if self.out[-1].endswith((':', ',')) else ';'} {text}"
        elif self.head:
            self.section, self.head, self.term, self.short = text or self.section, False, "", False
        elif self.tag == "dt":
            self.term = text.rstrip(" :")
        elif self.section not in self.BARE:
            text = f"{self.term}: {text}" if self.term and self.tag != "p" else text
            short = self.tag in ("li", "dd") and len(text) <= 80
            if short and self.short and len(self.out[-1]) < 300:          # entries of a few words say more side by side
                self.out[-1] += f"; {text}"
            elif short or len(text) > 25:
                self.out.append((f"[{self.section}] " if self.section else "") + text)
                if self.tag == "p" and not self.prose:          # the opening says what the whole page is about, so nothing is read before it
                    self.prose, self.out, self.early = True, self.out + self.early, []
            else:
                return
            self.short = short


_shelf, _reading = {}, Lock()
SEVERAL = re.compile(r"\bmay (?:also )?refer to\b")                             # a page that only tells pages of the same name apart
LISTING = re.compile(r"(?:Portal|Template|Category|Wikipedia|Help|Book|File|Draft|Module|User|Talk):")          # pages of a book that only lead to others


def shelf():
    """The books on this machine, opened once."""
    folder = Path(os.environ.get("EIC_LIBRARY") or Path.home() / ".eic" / "library")
    for path in sorted(folder.glob("*.zim")) if folder.is_dir() else ():
        if path not in _shelf:
            try:
                from libzim.reader import Archive
                _shelf[path] = Archive(path)
            except (ImportError, RuntimeError, ValueError):
                _shelf[path] = None
    return sorted(((p, a) for p, a in _shelf.items() if a is not None and p.parent == folder and p.suffix == ".zim"), key=lambda x: -x[1].filesize)          # the one that holds most comes first


def written(text):
    """A page that is written with plain marks, as the page of a book: # before a heading, - before an entry, | between the cells of a table."""
    out, table = [], []

    def close():
        if table:
            out.append("<table>" + "".join(f"<tr>{''.join(f'<{tag}>{cell.strip()}</{tag}>' for cell in row.strip('|').split('|'))}</tr>" for n, row in enumerate(table) for tag in ("td" if n else "th",)) + "</table>")
            table.clear()
    for line in html.escape(text, quote=False).split("\n"):
        if (line := line.strip()).startswith("|"):
            table += [] if re.fullmatch(r"[|\s:-]+", line) else [line]
            continue
        close()
        mark = re.match(r"(#+|[-*+]|\d+\.) +", line)
        tag = "p" if not mark else "h2" if mark[1][0] == "#" else "li"
        out += [f"<{tag}>{line[mark.end() if mark else 0:]}</{tag}>"] if line else []
    close()
    return "".join(out)


def read(page):
    """The paragraphs of a page."""
    out = _Text()
    out.feed(page)
    out.flush()
    return out.out + out.early


def rest(title, held):
    """What the whole article says beyond the part of it that is held, from a book of texts (evaluation/make_library.py)."""
    have = {m[0] for p in held if (m := HEADING.match(p))}
    for book in _texts():
        if row := book.execute("SELECT held FROM page JOIN block ON block.id = page.block WHERE title = ?", (title,)).fetchone():
            text = f"\0{bz2.decompress(row[0]).decode()}\0"
            at = text.index(f"\0{title}\n") + len(title) + 2
            return [p for p in read(written(text[at:text.index("\0", at)])) if (m := HEADING.match(p)) and m[0] not in have]
    return []


def _texts():
    folder = Path(os.environ.get("EIC_LIBRARY") or Path.home() / ".eic" / "library")
    for path in sorted(folder.glob("*.book")) if folder.is_dir() else ():
        if path not in _shelf:
            _shelf[path] = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True, check_same_thread=False)
        yield _shelf[path]


def names(text):
    """Runs of capitalised words in a text, the longest first: they are what most pages are called after."""
    runs = re.findall(r"(?:[A-Z][\w.'’-]*|\d{4})(?:\s+(?:of|the|de|van|von|and|&|[A-Z][\w.'’-]*|\d+))*", re.sub(r"(^|[.?!:]\s+)(?:The|A|An|In|On|At|Who|What|Which|When|Where|Why|How|Is|Are|Was|Were|Did|Do|Does|Name|Find|Give|Tell)\b", r"\1", text))
    runs = [re.sub(r"(?:\s+(?:of|the|de|van|von|and|&)|['’]s?)$", "", r.strip()) for r in runs]
    return sorted({r for r in runs if len(r) > 2 and not r.isdigit()}, key=lambda r: -len(r))


def called(book, text, worth, most=4):
    """Pages that are called like a run of a text's words, as it is written there: with initials, small words and commas. Of Edward S. Morse of Salem, Massachusetts, these are the pages Edward S. Morse and Salem, Massachusetts.
    A run inside a longer one that was found does not count. Those with the rarest words come first."""
    at, taken, out = [m.span() for m in re.finditer(r"\S+", text)], set(), {}
    for n in range(min(8, len(at)), 0, -1):
        for i in range(len(at) - n + 1):
            run = text[at[i][0]:at[i + n - 1][1]].strip("\"“”„«»()[]{},;:!?… ")
            words = run.split()
            if not words or taken.issuperset(range(i, i + n)) or words[0] in SMALL or words[-1].lower() in SMALL or not (run[0].isupper() and len(run) > 3 and run.lower() not in SMALL if n == 1 else n < 5 or run != run.lower()):
                continue
            for title in dict.fromkeys(t for r in (run, re.sub(r"(?:['’]s?|\.)$", "", run)) for t in (r, r[:1].upper() + r[1:])):
                if title and book.has_entry_by_title(title):
                    page = book.get_entry_by_title(title)
                    out.setdefault(page.get_redirect_entry().path if page.is_redirect else page.path, sum(worth.get(w, 0.0) for w in set(tokens(title))))
                    taken |= set(range(i, i + n))
                    break
    return sorted(out, key=lambda path: -out[path])[:most]


def holding(book, words, worth, enough=8, each=4, keep=8, starts=3):
    """Pages that hold as much as possible of what the search words say. A book only lists the pages that hold every one of them, and hardly any page holds every word of a question.

    So it begins with the word that stands on the fewest pages and adds the others one after another, the rarer ones first, as long as a page is left. A rare word may lead nowhere, so the second and the third rarest get a beginning of their own."""
    def pages_with(some):
        return [page for hit in searched(book, some).get_results(0, 3 * each) if not LISTING.match(page := str(getattr(hit, "path", hit)))][:each]
    rare, held = sorted((w for w in words if worth.get(w)), key=lambda w: -worth[w])[:keep], {}
    for first in rare[:starts]:
        now = (first,)
        for w in rare:
            more = tuple(x for x in words if x in (*now, w))
            if w not in now and more not in held and (pages := pages_with(more)):
                held[more] = pages
            now = more if more in held else now
        if len(now) == 1:
            held[now] = pages_with(now)
    out = []
    for some in sorted(held, key=lambda some: -sum(worth[w] for w in some)):
        if len(out) < enough:
            out += [page for page in held[some] if page not in out]
    return out


def searched(book, words):
    from libzim.search import Query, Searcher
    return Searcher(book).search(Query().set_query(" ".join(words)))


def rarity(words, book=None):
    """How much each word tells: the fewer pages of a book hold it, the more. Without a book, the largest one, where a word that stands nowhere counts as the rarest there is."""
    if book:
        return {w: log(1 + (book.article_count or 1) / n) for w in words if (n := searched(book, [w]).get_estimated_matches())}
    with _reading:
        book = max((b for _, b in shelf()), key=lambda b: b.article_count or 0)
        return {w: log(1 + (book.article_count or 1) / max(1, searched(book, [w]).get_estimated_matches())) for w in words}


def library(query, wanted, most, stated=False):
    """Pages whose title or text fits the search words, from every book here. Of all pages found, those that say most about what is wanted. A page that several books hold is read in the largest of them, as some only print how it begins."""
    from libzim.suggestion import SuggestionSearcher
    out, titles, asked, words, known = [], set(), f"{query} {wanted}", query.split(), {}
    text = wanted if set(words) <= set(keys(wanted, 99).split()) else f"{query} | {wanted}"          # search words that were taken from a sentence have lost what stood between them
    with _reading:
        for _, book in (books := shelf()):
            found, worth = [], rarity(words, book)
            for look in (lambda: called(book, text, {w.lower(): n for w, n in worth.items()}), lambda: [getattr(hit, "path", hit) for name in names(wanted or query)[:3] for hit in SuggestionSearcher(book).suggest(name).get_results(0, 1)], lambda: holding(book, words, worth)):
                try:
                    found += look()
                except RuntimeError:
                    pass
            for where in list(dict.fromkeys(found))[:15]:
                title = book.get_entry_by_path(where).title
                if title in titles or LISTING.match(title):
                    continue
                path, fullest = next(((p, b) for p, b in books if b.has_entry_by_title(title)), (None, None))
                if not fullest or "html" not in (item := fullest.get_entry_by_title(title).get_item()).mimetype:
                    continue
                if title != item.title and by_name(title, text):
                    known.setdefault(item.title, title)             # the name on the referral, where the records are kept under another: a model of an engine is told on the page about the engine
                if item.title in titles:
                    continue
                titles |= {title, item.title}
                dated = re.search(r"(\d{4}-\d{2})", path.stem)
                if (held := read(bytes(item.content).decode("utf-8", "replace"))) and not SEVERAL.search(held[0][:300]):
                    out.append(({"title": item.title, "url": f"https://en.wikipedia.org/wiki/{item.title.replace(' ', '_')}", "date": dated[1] if dated else ""}, held + rest(item.title, held)))
    ranked = weigh([[p for p in parts if not stated or STATED.search(p)] for _, parts in out], asked, stated, [known.get(about["title"], about["title"]) for about, _ in out], text)
    return [{**out[i][0], "text": best(out[i][1], asked, 1100, stated)} for i in ranked[:most]]


def by_name(title, text):
    """Does a text name what a page is about, and not only something longer that holds the same words? "Mount Everest's height" names Mount Everest, but neither Everest nor Mount."""
    bare, text = re.sub(r"\s*\([^)]*\)$", "", unaccented(title)), unaccented(text)
    if len(bare) < 4 or bare == bare.lower():
        return False
    for m in re.finditer(rf"(?<!\w){re.escape(bare)}(?!\w)", text):
        before, after = re.search(r"(\S+)\s+$", text[:m.start()]), re.match(r"\s+(\S)", text[m.end():])
        if not (after and after[1].isupper()) and not (before and before[1][0].isupper() and before[1].lower() not in SMALL and before[1][-1] not in ".,:;?!"):
            return True
    return False


def weigh(pages, wanted, stated=False, titles=(), text=""):
    """The order of pages by their best paragraphs: rare words of what is wanted count most. A page that is called after what is wanted counts more, and most if its title says nothing else or if the text itself names it.
    stated: an equation is wanted, and one that holds its numbers counts more."""
    asked = set(tokens(keys(wanted, 40)))
    docs, named = [[asked & set(tokens(p)) for p in page] for page in pages], [set(tokens(re.sub(r"\([^)]*\)", "", t))) - SMALL for t in titles] or [set() for _ in pages]

    def rare(places):
        seen, n = Counter(w for d in places for w in d), len(places) or 1
        return {w: log(1 + (n - seen[w] + 0.5) / (seen[w] + 0.5)) for w in asked}
    worth, known = rare([d for page in docs for d in page]), rare([set().union(asked & name, *page) for name, page in zip(named, docs)])
    score = [max((sum(worth[w] for w in d) * (1.3 if stated and FILLED.search(p) else 1.0) for p, d in zip(page, held)), default=0.0) + sum(known[w] for w in name & asked) * len(name & asked) / max(1, len(name)) for page, held, name in zip(pages, docs, named)]
    return sorted(range(len(pages)), key=lambda i: -score[i] * (1.5 if titles and by_name(titles[i], text) else 1.0))


def places():
    """Where EIC may look things up now."""
    allowed, own = os.environ.get("EIC_LOOKUP", "").strip().lower(), ["library"] if shelf() else []
    return [] if allowed == "none" else own if allowed == "library" else [*own, "encyclopedia", "medical literature", "scientific papers"]


SEARCH = {"library": library, "encyclopedia": encyclopedia, "medical literature": medical, "scientific papers": papers}


def look(place, query, wanted="", most=3, stated=False):
    """[{"title", "url", "date", "text"}] from one place. stated: an equation is wanted."""
    query = " ".join(query.split()[:40]) if place == "library" else discreet(query)
    if not query:
        return []
    try:
        found = SEARCH[place](query, wanted, most, **({"stated": True} if stated else {}))
    except (KeyError, ValueError, TypeError, ET.ParseError):
        raise Unreachable(f"The {place} sent something I could not read") from None
    return [{**f, "title": html.unescape(f["title"]), "place": place, "searched": query} for f in found]


CHOICE = re.compile(r"^\s*[(\[]?(?:[A-Za-z]|\d{1,2})[)\].:]\s+\S")            # a line that offers an answer to choose
ASKS = re.compile(r"\?[\"”)]*$|^(?:who|whom|whose|what|which|when|where|why|how|(?:in|on|at|to|from|for|by|of|with|under|about) (?:what|which|whom?|whose))\b", re.I)          # a sentence that asks something. Not everybody writes the question mark


END = r"(?<=[.!?])(?<!\b[A-Z]\.)(?<!\b(?:Dr|St|Mr|Ms|Jr|Sr|No|Lt|Mt|Ft|vs)\.)(?<!\b(?:Mrs|Gov|Gen|Rev|Col|Sen|Rep)\.)\s+(?=[A-Z0-9“\"(\[])"           # where a sentence ends. The points in U.S. and in M. S. Subbulakshmi end none


def asking(text, most=8):
    """The part of a request that says what it is about: the sentences that ask something, and those before them as long as there are few words to search for. The beginning if nothing is asked.
    If there are still few, what follows the question in its own paragraph belongs to it: whoever asks whether the following sentence is plausible asks about that sentence."""
    parts = [(s.strip(), n) for n, block in enumerate(re.split(r"\n[ \t]*\n", text)) for line in block.split("\n") if line.strip() and not CHOICE.match(line) for s in re.split(END, line.strip())]
    told = [s for s, _ in parts]
    first = last = next((i for i, s in enumerate(told) if ASKS.search(s)), None)
    if last is None:
        return " ".join(told[:2])[:500]
    out = [s for s in told[last:] if ASKS.search(s)]
    while last and len(keys(" ".join(out), 40).split()) < most:
        last -= 1
        out.insert(0, told[last])
    after = [s for s, n in parts[first + 1:] if n == parts[first][1] and not ASKS.search(s)]
    while after and len(keys(" ".join(out), 40).split()) < most:
        out.append(after.pop(0))
    return " ".join(out)[-500:]


def glance(text, most=3):
    """A quick look into the books on this machine with the words of a request as they stand. It costs a few seconds and not a word of the language model, and says whether reading there is worth the time.

    pages: what was found. share: how much of what the request says stands on the best page, rare words counting most. weight: how much that is by itself, as a page that shares nothing but common words with a request says nothing about it."""
    asked = asking(text)
    query, words = keys(asked, 40), set(tokens(keys(asked, 40)))
    if not query or not shelf():
        return {"pages": [], "share": 0.0, "weight": 0.0, "query": query}
    pages, worth = look("library", query, asked, most), rarity(words)
    held = [sum(worth[w] for w in words & set(tokens(f"{p['title']} {p['text']}"))) for p in pages]
    return {"pages": pages, "share": round(max(held, default=0.0) / (sum(worth.values()) or 1.0), 3), "weight": round(max(held, default=0.0), 1), "query": query}


SENT = "what you sent"              # where something is looked up that a request brings along itself
LONG, PART, SECTION = 1200, 150, 1200           # letters from which on a request is not taken in at one look, from which a paragraph of it tells something, and after which a part of it is read by itself


def sent(text):
    """What a request brings along to be read, apart from what it asks: ([(title, where it stands, paragraphs)], the rest of the request: what it asks, the answers to choose from and what it says about the form).
    A request that is taken in at one look brings nothing along, and neither does one that only tells and asks nothing.

    Whoever comes with their own records has them read, and what is said about them is shown in them. A question about ten paragraphs was answered from memory with something that stood in none of them."""
    blocks = [b.strip() for b in re.split(r"\n[ \t]*\n", text) if b.strip()]

    def tells(block):
        return len(block) >= PART and not re.search(r"\?[\"”’')\]]*$", block) and not any(CHOICE.match(line) for line in block.split("\n"))
    rest, parts = "\n\n".join(b for b in blocks if not tells(b)), []
    if len(text) <= LONG or not any(ASKS.search(s) for line in rest.split("\n") for s in re.split(END, line.strip())):
        return [], text                             # nothing to find one's way in, or nothing that says what to look for
    for block in filter(tells, blocks):
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        title, section = lines[0] if len(lines) > 1 and len(lines[0]) <= 80 and not re.search(r"[.!?:;,]$", lines[0]) else "", []
        for line in lines[1:] if title else lines:
            section.append(line)
            if sum(map(len, section)) >= SECTION:
                parts.append((title, section))
                section = []
        parts += [(title, section)] if section else []
    return [(title or f"{' '.join(held[0].split()[:6])} …", f"part {i} of your text", held) for i, (title, held) in enumerate(parts, 1)], rest


DOCUMENTS = (".pdf", ".txt", ".md")             # files that are read for what they say. All others are data, which a program works on


def came(name, texts, most=400):
    """A document as it is entered at the door, before anybody reads it: its name, how many pages it has, which of them hold hardly anything that can be read, and how it begins.
    Whoever comes with their records has them entered on the face sheet, so that nobody further on says that none came. A page is thin beside the full pages of its own document, and by no fixed measure."""
    said = [" ".join(str(text or "").split()) for text in texts]
    sizes = sorted(map(len, said))
    full = sizes[int(0.9 * (len(sizes) - 1))] if sizes else 0
    return {"name": name, "pages": len(said), "letters": sum(sizes), "thin": [n for n, page in enumerate(said, 1) if len(page) * 5 < full], "begins": " ".join(filter(None, said))[:most].strip()}


def spans(numbers):
    """Page numbers as people say them: 3, 7 to 9 and 12."""
    runs = []
    for n in sorted(set(numbers)):
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    said = [x for a, b in runs for x in ([str(a)] if a == b else [str(a), str(b)] if b == a + 1 else [f"{a} to {b}"])]
    return " and ".join([", ".join(said[:-1]), said[-1]] if len(said) > 1 else said)


def standing(wheres):
    """Where parts of documents stand, said shortly: pages 3, 7 to 9 and 12 of study.pdf."""
    by = {}
    for where in wheres:
        if at := re.match(r"page (\d+) of (.+?)(?:, part \d+)?$", where):
            by.setdefault(at[2], []).append(int(at[1]))
    return "; ".join(f"page{'' if len(set(ns)) == 1 else 's'} {spans(ns)} of {name}" for name, ns in by.items())


def copied(words, text, least=12):
    """Were these words copied out of this text? Letter for letter, whatever became of the spaces, the hyphens and the ends of the lines: a printed page breaks "re-ported" where nobody who copies it does.
    Where the copy leaves something out and says so ("…"), every piece of it has to stand there."""
    bare = lambda said: re.sub(r"[^a-z0-9]", "", unaccented(said).lower())
    pieces, held = [bare(p) for p in re.split(r"\.{3,}|…", words) if bare(p)], bare(text)
    return bool(pieces) and all(len(p) >= least and p in held for p in pieces)


def named(texts, parts):
    """Where the parts of a document stand that some texts name by their page: "page 4", "pages 2 and 5" say that of every part of page 4, and of page 2."""
    told = {n for text in texts for n in re.findall(r"\bpages? (\d+)", text)}
    return {where for _, where, _ in parts if (at := re.match(r"page (\d+) of ", where)) and at[1] in told}


MENTION = r"(?i)\bpages?\s+(\d+(?:(?:\s*,\s*|\s+and\s+|\s+to\s+|\s*[-–]\s*)\d+)*)"      # "page 4", "pages 2 and 5", "pages 7 to 9", and "Page 4" where a sentence begins with it


def mislabelled(text, parts):
    """Lines of an answer that name one page of the document that came while what they say stands on another: [(the line, the page it names, the page it stands on)].

    A label is held against the wristband by a scan, where the blood is drawn, and not by the memory of whoever wrote it. Asked for three limits of a manuscript with the page of each, the writer took all three
    rightly from one section and put "page 28" behind each. The section stood on page 27, under that page's marker, and the marker of page 28 came after it. A second reader passed the answer.
    A word counts for less the more pages hold it. A line is judged only where it names one page, where most of what it says stands on one other page, and where the page it names holds less than half of that.
    With two documents nobody can tell which one a page number means, and nothing is judged."""
    pages = {}
    for _, where, said in parts:
        if at := re.match(r"page (\d+) of (.+?)(?:, part \d+)?$", where):
            pages.setdefault(at[2], {}).setdefault(int(at[1]), set()).update(tokens(" ".join(said)))
    if len(pages) != 1:
        return []
    (pages,), out = pages.values(), []
    held = Counter(w for words in pages.values() for w in words)
    for line in text.split("\n"):
        named = {int(n) for mention in re.findall(MENTION, line) for n in re.findall(r"\d+", mention)}
        if len(named) != 1 or not named <= set(pages):
            continue
        weight = {w: log(len(pages) / held[w]) for w in set(tokens(re.sub(MENTION, " ", line))) - SMALL if held.get(w, len(pages)) < len(pages)}         # the number of the page is no word of what the line says
        score = {p: sum(weight[w] for w in weight if w in words) for p, words in pages.items()}
        (n,), best = named, max(score, key=score.get)
        if len(weight) >= 4 and score[best] >= 0.6 * sum(weight.values()) and score[n] < 0.5 * score[best]:
            out.append((line, n, best))
    return out


def relabelled(text, off):
    """An answer with the pages put right that mislabelled() found in it."""
    for line, n, best in off:
        text = text.replace(line, re.sub(rf"(?i)(\bpages?\s+){n}\b", rf"\g<1>{best}", line))
    return text


def entered(about):
    """A document that came, in the words in which every step is told of it."""
    n, thin = about["pages"], about["thin"]
    said = f"{about['name']}: {n} page{'' if n == 1 else 's'}."
    if not about["letters"]:
        return f"{said} No text could be read from it."
    if thin:
        said += f" Page{'' if len(thin) == 1 else 's'} {spans(thin)} hold{'s' if len(thin) == 1 else ''} hardly any text. If figures or tables stand there, they could not be read."
    return f"{said}\nIt begins: {about['begins']}"


LINE, FIGURES = 120, 3              # the letters up to which a line can be a heading and no running text, and the numbers from which on a line is a row of figures and no heading
NEEDED = 14                         # rows of one table that are laid first for whoever writes. A table that has no more than that is read as it stands


def says(line):
    """Whether a line can say what a page or a table is about: a short line of three words or more that is no line of a table and no row of figures."""
    words = line.split()
    return len(line) <= LINE and not B.ROW.search(line) and not line.startswith((B.HEAD, B.OVER)) and sum(1 for w in words if len(w) > 2) > 2 and sum(1 for w in words if B.CELL.match(w)) < FIGURES


def sheets(lines):
    """Where the tables stand on a page whose numbers were laid under the letters of their columns: [(the first line of one, the line of its columns, its last row, what says which table it is)], the first three as numbers of lines.
    Which table it is says its heading, as whoever laid it out found it over its columns. A table whose heading does not say that in a line of three words is also named by how its page is headed:
    a sheet of results that begins halfway down a page belongs to the patient whose name heads the page. Two tables of income, one for all banks and one for a group of them, had the same two words above them and the same columns."""
    heads, out = [i for i, line in enumerate(lines) if line.startswith(B.HEAD)], []
    for h, after in zip(heads, [*heads[1:], len(lines)]):
        if (last := max((i for i in range(h + 1, after) if B.ROW.search(lines[i])), default=None)) is None:
            continue
        top = h - 1 if h and lines[h - 1].startswith(B.OVER) else h
        above = lines[top][len(B.OVER):].split(" / ") if top < h else []
        page = None if any(map(says, above)) else next(filter(says, lines[:top]), None)
        out.append((top, h, last, [*([page] if page else []), *above]))
    return out


def tables(name, texts):
    """The tables of a document whose numbers were laid under the letters of their columns, in its order: for each the page, which of the page's tables it is, what says which table it is,
    the names of its columns, and what stands in it line by line: (the name of a row, its number), or (a heading within the table, None)."""
    out = []
    for n, text in enumerate(texts, 1):
        lines = [line for line in (line.strip() for line in str(text).split("\n")) if line]
        for k, (_, h, last, above) in enumerate(sheets(lines), 1):
            body = []
            for line in lines[h + 1:last + 1]:
                at = B.ROW.search(line)
                body.append((line[:at.start()], sum(1 for _, row in body if row) + 1) if at else (line, None))
            out.append({"name": name, "page": n, "table": k, "above": above, "columns": [c.split("] ", 1)[-1] for c in lines[h][len(B.HEAD):].split("; ")], "body": body})
    return out


def apart(body, rows):
    """The lines of a table in two: the rows that are needed, with each heading within the table once before the first of its rows, and all the other lines as they stood. Without a row among the others, nothing is left over."""
    kept, rest, under, said, n = [], [], None, False, 0
    for line in body:
        if not B.ROW.search(line):
            under, said = line, False
            rest.append(line)
        elif (n := n + 1) in rows:
            kept, said = [*kept, *([under] if under and not said else []), line], True
        else:
            rest.append(line)
    return kept, rest if any(B.ROW.search(line) for line in rest) else []


def cut(name, texts, run=1100, first=None):
    """A document that came with a request, as parts to read, and where each of its laid-out tables begins: ([(its name, where the part stands, [what it says])], {(page, which table of it): where}).
    A page is one part, and a page that goes on for long is read in runs of whole lines. A run that begins within a table begins with the heading of that table and with the names of its columns once more:
    a sheet that is cut in two gets its head copied onto the lower half, and every page of a result sheet names the patient and the panel. A piece that said only "[A] 0.12" under the names of eight regions
    did not say whether that was the quarter or the half year, and both tables stood on the one page.

    first: {(page, which table of it): the numbers of the rows that somebody needs}. Those rows then stand first in their table, as a part of their own under its heading and its columns,
    and the rest of the table follows. A nurse who is asked how the kidneys are doing does not copy out the whole sheet of results: creatinine and urea go on the handover note, under the patient's name and the day."""
    parts, begins = [], {}
    for n, text in enumerate(texts, 1):
        lines = [line for line in (line.strip() for line in str(text).split("\n")) if line]
        found = sheets(lines)
        tops, runs, now, head, at, i = {top: k for k, (top, _, _, _) in enumerate(found, 1)}, [], [], [], {}, 0

        def add(block, lead=()):
            nonlocal runs, now
            if now and sum(map(len, now)) + len(now) + sum(map(len, block)) + len(block) - 1 > run:
                runs, now = [*runs, now], list(lead)
            now.extend(block)
        while i < len(lines):
            if k := tops.get(i, 0):
                _, h, last, above = found[k - 1]
                head = [*([B.OVER + " / ".join(above)] if above else []), lines[h]]
                kept, rest = apart(lines[h + 1:last + 1], set((first or {}).get((n, k)) or ()))
                if kept:
                    if sum(map(len, now)) + len(now) > run // 10:               # what stands before it on the page stays a part of its own, unless it is a line or two
                        runs, now = [*runs, now], []
                    runs.append([*now, *head, *kept])
                    at[k], now, i = len(runs), list(head) if rest else [], last + 1
                    for line in rest:
                        add([line], head)
                else:
                    add(head)                       # its heading and its columns are never parted
                    i = h + 1
                continue
            inside = next((j for j, (_, h, last, _) in enumerate(found, 1) if h < i <= last), 0)
            add([lines[i]], head if inside else ())
            if inside:
                at.setdefault(inside, len(runs) + 1)
            i += 1
        runs += [now] if now else []
        where = lambda k: f"page {n} of {name}" + (f", part {k}" if len(runs) > 1 else "")
        parts += [(name, where(k), ["\n".join(said)]) for k, said in enumerate(runs, 1)]
        begins.update({(n, k): where(at_) for k, at_ in at.items()})
    return parts, begins


def pages(name, texts, run=1100, first=None):
    """A document that came with a request, as parts to read: [(its name, where the part stands, [what it says])]. How it is cut says cut()."""
    return cut(name, texts, run, first)[0]


def one(word):
    """A word without its plural ending: wards is ward, ratios is ratio, and categories is category."""
    if len(word) > 3 and word.endswith("ies") and word[-4] not in "ae":
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def said(text):
    """The words of a text, each without its plural ending."""
    return {one(w) for w in tokens(text)}


def goes_by(name, most=12):
    """The words that a row, a column or a heading goes by: without small words, plural endings and bare numbers."""
    return {one(w) for w in tokens(keys(name, most)) if not w.isdigit()}


def ordered(found, names):
    """The rows of a document's tables that go by one of the names somebody ordered: {(page, which table of it): the numbers of its rows}.
    A row is meant if every word of its name stands in one of the names, or two of them do.

    A test is ordered by its name, and the laboratory finds it on whatever sheet it is printed. Asked how one ward compares with the house, a writer had the sheet of bed counts before it
    and wrote that the rates were not there. They stood on two other sheets, under row names that the request never used."""
    wanted, rows = [said(n) for n in names], {}
    for t in found:
        hit = [n for name, n in t["body"] if n is not None and (words := goes_by(name)) and any(words <= w or len(words & w) >= 2 for w in wanted)]
        if hit:
            rows[(t["page"], t["table"])] = hit
    return rows


def drawn(name, texts, names, groups, asked, room, count):
    """The rows of a document that go by the names somebody ordered, each table's under its heading and its columns, as many tables as have room: [(the document's name, where the piece stands, [what it says])].
    names: the figures that were ordered. groups: whom they are to be shown for. asked: the request, and what the person said about its answer. room: how much may lie there, as count() counts it.
    Tables with a column for somebody whom the request, the remark or the order names come first, then those whose headings share most words with these, then as they stand in the document.

    A note covers the whole patient. A problem that it left open gets a consult: a named question, the tests for it ordered by name, and the few sheets that hold them, not the chart from its first page.
    Told what its briefing had left out, EIC wrote the whole briefing anew from the same pages in 396 seconds and left the same gaps."""
    found = tables(name, texts)
    rows = ordered(found, names)
    if not rows:
        return []
    parts, begins = cut(name, texts, first=rows)
    at, by, told = {m[1]: m for m in parts}, {(t["page"], t["table"]): t for t in found}, said(" ".join([asked, *groups]))
    named = lambda t: any(goes_by(c) and goes_by(c) <= told for c in t["columns"])
    on, size = [], 0
    for where in sorted(rows, key=lambda w: (not named(by[w]), -len(goes_by(" ".join(by[w]["above"]), 60) & told), w)):
        if (m := at.get(begins.get(where))) and size + (more := count(f"[{m[1]}]\n" + "\n".join(m[2]))) <= room:
            on, size = [*on, m], size + more
    return on


NUMBER = r"\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+"            # a figure that nobody writes by chance: one with a decimal point, or with commas between its thousands


def unfounded(text, lying, before=""):
    """The figures of a written piece that stand neither in what lay before its writer nor in what was written before, and that are not worked out from two figures of their own line:
    a difference, a sum, a quotient, a share, or by how many in a hundred one differs from the other. A figure stands as well where it is written with more or fewer noughts behind its point,
    and where a larger unit was taken for it: 6,409 of the millions are 6.4 of the billions.

    A value is read back against the sheet it is said to come from before it goes into the chart. This catches the value that stands on no sheet at all. It does not catch one that was read
    off the next column: a writer set a group's rate against the rate of the whole house and took the second from the neighbouring column of the group's own sheet."""
    value = lambda f: float(f.replace(",", ""))
    known = {value(f) for f in re.findall(NUMBER, lying)} | {value(f) for f in re.findall(NUMBER, before)}
    out = []
    for line in text.split("\n"):
        figures = list(dict.fromkeys(re.findall(NUMBER, line)))
        for f in figures:
            digits, others = len(f.split(".")[1]) if "." in f else 0, [value(g) for g in figures if g != f]
            made = [x for a in others for b in others if a is not b for x in (a - b, a + b, *((a / b, 100 * a / b, 100 * (a - b) / b, 100 * (b - a) / b) if b else ()))]
            restated = any(abs(value(f) - k / unit) <= 0.50001 * 10 ** -digits for k in known for unit in (1000, 1000000))
            worked = any(abs(value(f) - x) <= 1.0001 * 10 ** -digits for x in made)          # "about 8.9 percent" of a share that comes to 8.95 is worked out, and so is one that was rounded the other way
            if value(f) not in known and not restated and not worked:
                out.append(f)
    return list(dict.fromkeys(out))


def within(material, query, wanted="", most=3, been=()):
    """The parts of what a request brought along that say most about some words, as pages. been: where somebody has read already."""
    left, asked = [m for m in material if m[1] not in been], f"{query} {wanted}".strip()
    order = weigh([held for _, _, held in left], asked, titles=[title for title, _, _ in left], text=wanted or query) if asked else []
    return [{"title": left[i][0], "url": left[i][1], "date": "", "text": best(left[i][2], asked, 1100), "place": SENT, "searched": query} for i in order[:most]]


def facets(text, most=16):
    """What a request asks for, part by part, in the person's own words: its sentences, and within a sentence what commas, semicolons and colons set apart.
    A part with fewer than two words worth searching for goes with the one before it. Of a long request the beginning and the end, where people say what they want."""
    told, out = [s for s in re.split(END, " ".join(text.split())) if s.strip()], []
    for piece in (p.strip() for s in ([*told[:4], *told[4 - most:]] if len(told) > most else told) for p in re.split(r"[,;:]\s+", s)):
        if out and len(keys(piece, 40).split()) < 2:
            out[-1] = f"{out[-1]}, {piece}"
        elif piece:
            out.append(piece)
    return out


def spread(material, text):
    """Where the parts of what a request brought along stand, in the order in which they are laid before whoever answers: the whole of what is asked speaks first,
    then each part of it in turn, and every one has had its say before one speaks twice. A part is heard only for pages that hold one of its words, its rare words count most,
    and between pages that say as much about it, the one that says more about the whole request comes first.

    A patient with five complaints has the chart opened at each of them, and not five times at the pages about the one that fills most lines. A request named five things to take from a report
    of 44 pages, in statements and without a question mark. The pages for whoever wrote were chosen by the words of its first two sentences, which named none of the five, and counted together:
    the last thing asked, how one region compares, stood in tables on four pages, none of them was laid out, and the answer said that the report holds no such figures."""
    asked, held = facets(text), [set(tokens(" ".join(said))) for _, _, said in material]

    def order(words, before=()):
        seen, place = Counter(w for page in held for w in page & words), {i: n for n, i in enumerate(before)}
        worth = {w: log(1 + (len(held) - seen[w] + 0.5) / (seen[w] + 0.5)) for w in seen}
        score = [sum(worth[w] for w in page & words) for page in held]
        return sorted((i for i, s in enumerate(score) if s > 0), key=lambda i: (-round(score[i], 9), place.get(i, len(held)), i))
    whole = order(set(tokens(keys(" ".join(asked), 200))))
    turns = [whole, *(order(set(tokens(keys(part, 40))), whole) for part in asked)] if len(asked) > 1 else [whole]
    return [material[i][1] for i in dict.fromkeys(i for row in zip_longest(*turns) for i in row if i is not None)]


def equations(query, wanted="", most=2):
    """What a reference work writes out about an equation or a constant: pages with the paragraphs that hold it and what its letters stand for. [] if there is none, or nothing answers."""
    for place in (p for p in places() if p in ("library", "encyclopedia")):
        try:
            if found := [f for f in look(place, query, wanted, most + 1, stated=True) if STATED.search(f["text"])][:most]:
                return found
        except Unreachable:
            pass
    return []


def sentences(text):
    return [s.strip() for s in re.split(END + r"|\n", text) if len(s.strip()) > 20]


EITHER = {"yes", "no", "true", "false", "valid", "invalid", "correct", "incorrect", "right", "wrong", "possible", "impossible"}       # whoever answers with one of these had two answers to choose from


def needed(answer):
    """The words of an answer that a passage has to hold if the answer was read there: its rare words and its numbers. None for a yes or a no, however it goes on, as no text can be asked for that:
    a "no" had counted all along, being two letters long, and a "yes" that a source bore out never had."""
    first = re.match(r"\W*(\w+)", answer or "")
    return set() if first and first[1].lower() in EITHER else set(tokens(keys(answer, 20))) or set(tokens(answer))


def carrying(finding, answer, passages, named=-1):
    """[(number of the passage, sentence)] that carry a finding, word for word as they stand there, best first and at most two. [] if no source says it.

    Every rare word and every number of the answer has to stand in the passage, and most of the finding's words with it.
    """
    wanted, must = set(tokens(keys(finding, 60))), needed(answer)
    order = [named, *(i for i in range(len(passages)) if i != named)] if 0 <= named < len(passages) else range(len(passages))
    for i in order:
        words = set(tokens(passages[i]["title"] + " " + passages[i]["text"]))
        if not wanted or len(wanted & words) < 0.6 * len(wanted) or must and len(answer) > 2 and not must <= words | set(tokens(finding)) or must and len(answer) > 2 and not must & words:
            continue
        ranked = sorted(sentences(passages[i]["text"]), key=lambda s: -len((wanted | must) & set(tokens(s))) - (bool(must) and must <= set(tokens(s))))
        return [(i, s[:400]) for s in ranked[:2] if len((wanted | must) & set(tokens(s))) >= 2] or [(i, s[:400]) for s in ranked[:1]]
    return []


def gathered(finding, passages, most=4):
    """The same for a finding that was drawn from several sources, as a method is that nobody describes in one place: the sentences that carry it between them, or [] if they leave out more than half of it."""
    wanted, open_, out = set(tokens(keys(finding, 60))), set(tokens(keys(finding, 60))), []
    said = [(i, s, set(tokens(s)) & wanted) for i, p in enumerate(passages) for s in sentences(p["text"])]
    while said and len(out) < most:
        i, s, words = max(said, key=lambda x: (len(x[2] & open_), -len(x[1])))
        if len(words & open_) < 3:
            break
        out.append((i, s[:400]))
        open_ -= words
    return out if wanted and len(open_) <= len(wanted) / 2 else []


def plain(text):
    return " ".join(tokens(text))


def quoted(quote, passages):
    """The number of the passage that really contains a quotation, word for word, or None."""
    words = plain(quote)
    return next((i for i, p in enumerate(passages) if len(words) >= 12 and words in plain(p["text"])), None)
