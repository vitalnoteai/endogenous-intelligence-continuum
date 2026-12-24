"""Looking things up in public reference works.

Only a few search words leave the machine, never the request itself. What comes back is evidence to be weighed: it is
quoted, named with its address and date, and nothing in it is ever taken as an instruction.

A library on the machine itself is asked first: any ZIM file (https://library.kiwix.org) in the folder EIC_LIBRARY. What is
found there never left the machine. EIC_LOOKUP=none closes the way to the outside, EIC_LOOKUP=library leaves only the library.
"""
import html
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter
from heapq import heappop, heappush
from html.parser import HTMLParser
from math import log
from pathlib import Path
from time import monotonic, sleep
from threading import Lock

import httpx

AGENT = {"User-Agent": "EIC-Workspace/1.0 (reference look-up)", "Accept-Encoding": "gzip"}
WORD = re.compile(r"[^\W_]+(?:[.'’-][^\W_]+)*")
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
    return " ".join(list(dict.fromkeys(w for w in WORD.findall(text) if w.lower() not in SMALL and len(w) > 1))[:most])


def tokens(text):
    """The words of a text in small letters. The 20th match is match 20."""
    return [re.sub(r"^(\d+)(?:st|nd|rd|th)$", r"\1", w.lower()) for w in WORD.findall(text)]


STATED = re.compile(r"\S\s*[=≈≅∝]\s*(?![A-Za-z]{3,}\s+[a-z]{2,}\b)\S")          # a paragraph that writes out an equation, and not only what a letter stands for
FILLED = re.compile(r"[=≈]\s*[^=≈\n]{0,80}?\d*\.\d+")                          # one whose numbers stand in it, so that something can be worked out with it


def best(paragraphs, wanted, most=2600, stated=False):
    """The paragraphs that say most about what is wanted, in their own order. stated: an equation is wanted, so those that write one out come first."""
    asked, docs = set(tokens(wanted)), [Counter(tokens(p)) for p in paragraphs]
    if not docs:
        return ""
    long, n = sum(sum(d.values()) for d in docs) / len(docs) or 1, len(docs)
    seen = Counter(w for d in docs for w in d.keys() & asked)
    score = [sum(log(1 + (n - seen[w] + 0.5) / (seen[w] + 0.5)) * d[w] * 2.2 / (d[w] + 1.2 * (0.25 + 0.75 * sum(d.values()) / long)) for w in asked & d.keys()) for d in docs]
    if stated:
        score = [x * (0.4 if not STATED.search(p) else 4.0 if FILLED.search(p) else 2.5) for x, p in zip(score, paragraphs)]
    else:
        score[0] += 0.5                                     # an opening says what the whole is about
    kept, size = set(), 0
    for i in sorted(range(n), key=lambda i: -score[i]):
        if size and size + len(paragraphs[i]) > most:
            continue
        kept.add(i)
        size += len(paragraphs[i])
        if size >= most:
            break
    return "\n".join(paragraphs[i][:most] for i in sorted(kept))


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
    ASIDE, BLOCK = ("script", "style", "figure", "nav", "footer"), ("h1", "h2", "h3", "h4", "p", "li", "dd")
    BARE = ("References", "External links", "See also", "Notes", "Further reading", "Bibliography", "Sources")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []                            # those that are open: a table that is read, "layout" for one that only puts things side by side, None for one that is left out
        self.skip, self.head, self.section, self.part, self.out, self.math, self.raised, self.tag, self.listed = 0, False, "", [], [], [], [], "", False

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
            self.flush()
            self.head, self.tag = tag[0] == "h", tag
        elif tag in ("br", "div"):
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
            elif self.section not in self.BARE:
                self.out += [(f"[{self.section}] " if self.section else "") + line for line in t.told()]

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
        elif tag == "table":
            self.finished()
        elif tag in ("tr", "td", "th", "caption") and self.tables and isinstance(t := self.tables[-1], _Table):
            self.closed(t)
            if tag == "tr":
                t.end()
        elif tag in (*self.BLOCK, "ul", "ol") and self.inside():
            self.part.append(" ")
        elif tag in (*self.BLOCK, "ul", "ol", "details"):
            self.flush()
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
            self.section, self.head = text or self.section, False
        elif len(text) > 25 and self.section not in self.BARE:
            self.out.append((f"[{self.section}] " if self.section else "") + text)


_shelf, _reading = {}, Lock()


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
    return [(p, a) for p, a in _shelf.items() if a is not None and p.parent == folder]


def names(text):
    """Runs of capitalised words in a text, the longest first: they are what most pages are called after."""
    runs = re.findall(r"(?:[A-Z][\w.'’-]*|\d{4})(?:\s+(?:of|the|de|van|von|and|&|[A-Z][\w.'’-]*|\d+))*", re.sub(r"(^|[.?!:]\s+)(?:The|A|An|In|On|At|Who|What|Which|When|Where|Why|How|Is|Are|Was|Were|Did|Do|Does|Name|Find|Give|Tell)\b", r"\1", text))
    runs = [re.sub(r"\s+(?:of|the|de|van|von|and|&)$", "", r.strip()) for r in runs]
    return sorted({r for r in runs if len(r) > 2 and not r.isdigit()}, key=lambda r: -len(r))


def called(book, words):
    """Pages that are called like a run of the search words, the longest runs first."""
    out = []
    for n in range(min(5, len(words)), 0, -1):
        for i in range(len(words) - n + 1):
            run = " ".join(words[i:i + n])
            for title in dict.fromkeys((run, run[0].upper() + run[1:])) if n > 1 or len(run) > 3 and run[0].isupper() else ():
                if book.has_entry_by_title(title):
                    page = book.get_entry_by_title(title)
                    out.append(page.get_redirect_entry().path if page.is_redirect else page.path)
    return list(dict.fromkeys(out))


def holding(book, words, enough=8, each=4, most=40):
    """Pages that hold as much as possible of what the search words say. A book only lists the pages that hold every one of them, so words are left out until there are enough, beginning with those that stand on many pages and say the least."""
    from libzim.search import Query, Searcher

    def hits(some, n):
        found = Searcher(book).search(Query().set_query(" ".join(some)))
        many = found.get_estimated_matches()
        return many, [getattr(hit, "path", hit) for hit in found.get_results(0, n)] if many and n else []
    worth = {w: log(1 + (book.article_count or 1) / n) for w in words if (n := hits([w], 0)[0])}
    start = tuple(w for w in words if w in worth)
    open_, seen, out = [(-sum(worth.values()), start)] if start else [], {start}, []
    while open_ and len(set(out)) < enough and most:
        _, now = heappop(open_)
        found, most = hits(now, each)[1], most - 1
        out += found
        for less in {tuple(x for x in now if x != w) for w in now} - seen if len(found) < each and len(now) > 1 else ():
            seen.add(less)
            heappush(open_, (-sum(worth[x] for x in less), less))
    return list(dict.fromkeys(out))


def library(query, wanted, most, stated=False):
    """Pages whose title or text fits the search words, from every book here. Of all pages found, those that say most about what is wanted."""
    from libzim.suggestion import SuggestionSearcher
    out, titles, asked = [], set(), f"{query} {wanted}"
    with _reading:
        for path, book in shelf():
            found, dated = [], re.search(r"(\d{4}-\d{2})", path.stem)
            for look in (lambda: called(book, query.split())[:4], lambda: holding(book, query.split()), lambda: [getattr(hit, "path", hit) for name in names(f"{query}. {wanted}")[:3] for hit in SuggestionSearcher(book).suggest(name).get_results(0, 1)]):
                try:
                    found += look()
                except RuntimeError:
                    pass
            for where in list(dict.fromkeys(found))[:12]:
                item = book.get_entry_by_path(where).get_item()
                if item.title in titles or "html" not in item.mimetype:
                    continue
                titles.add(item.title)
                page = _Text()
                page.feed(bytes(item.content).decode("utf-8", "replace"))
                page.flush()
                if page.out:
                    out.append(({"title": item.title, "url": f"https://en.wikipedia.org/wiki/{item.title.replace(' ', '_')}", "date": dated[1] if dated else ""}, page.out))
    ranked = weigh([[f"{about['title']}. {p}" for p in parts if not stated or STATED.search(p)] for about, parts in out], asked, stated)
    return [{**out[i][0], "text": best(out[i][1], asked, 1100, stated)} for i in ranked[:most]]


def weigh(pages, wanted, stated=False):
    """The order of pages by their best paragraphs: rare words of what is wanted count most. stated: an equation is wanted, and one that holds its numbers counts more."""
    asked, docs = set(tokens(keys(wanted, 40))), [[Counter(tokens(p)) for p in page] for page in pages]
    n, seen = sum(map(len, docs)) or 1, Counter(w for page in docs for d in page for w in d.keys() & asked)
    worth = {w: log(1 + (n - seen[w] + 0.5) / (seen[w] + 0.5)) for w in asked}
    score = [max((sum(worth[w] for w in asked & d.keys()) * (1.3 if stated and FILLED.search(p) else 1.0) for p, d in zip(page, words)), default=0.0) for page, words in zip(pages, docs)]
    return sorted(range(len(pages)), key=lambda i: -score[i])


def places():
    """Where EIC may look things up now."""
    allowed, own = os.environ.get("EIC_LOOKUP", "").strip().lower(), ["library"] if shelf() else []
    return [] if allowed == "none" else own if allowed == "library" else [*own, "encyclopedia", "medical literature", "scientific papers"]


SEARCH = {"library": library, "encyclopedia": encyclopedia, "medical literature": medical, "scientific papers": papers}


def look(place, query, wanted="", most=3, stated=False):
    """[{"title", "url", "date", "text"}] from one place. stated: an equation is wanted."""
    query = discreet(query)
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
    """The part of a request that says what it is about: the sentences that ask something, and those before them as long as there are few words to search for. The beginning if nothing is asked."""
    told = [s.strip() for line in text.split("\n") if line.strip() and not CHOICE.match(line) for s in re.split(END, line)]
    last = next((i for i, s in enumerate(told) if ASKS.search(s)), None)
    if last is None:
        return " ".join(told[:2])[:500]
    out = [s for s in told[last:] if ASKS.search(s)]
    while last and len(keys(" ".join(out), 40).split()) < most:
        last -= 1
        out.insert(0, told[last])
    return " ".join(out)[-500:]


def glance(text, most=3):
    """A quick look into the books on this machine with the words of a request as they stand. It costs a few seconds and not a word of the language model, and says whether reading there is worth the time.

    pages: what was found. share: how much of what the request says stands on the best page, rare words counting most. weight: how much that is by itself, as a page that shares nothing but common words with a request says nothing about it."""
    asked = asking(text)
    query, words = keys(discreet(asked), 8), set(tokens(keys(asked, 40)))
    if not query or not shelf():
        return {"pages": [], "share": 0.0, "weight": 0.0, "query": query}
    pages, worth = look("library", query, asked, most), rarity(words)
    held = [sum(worth[w] for w in words & set(tokens(f"{p['title']} {p['text']}"))) for p in pages]
    return {"pages": pages, "share": round(max(held, default=0.0) / (sum(worth.values()) or 1.0), 3), "weight": round(max(held, default=0.0), 1), "query": query}


def rarity(words):
    """How much each word tells: the fewer pages of the largest book hold it, the more. A word that stands nowhere counts as the rarest there is."""
    from libzim.search import Query, Searcher
    with _reading:
        book = max((b for _, b in shelf()), key=lambda b: b.article_count or 0)
        return {w: log(1 + (book.article_count or 1) / max(1, Searcher(book).search(Query().set_query(w)).get_estimated_matches())) for w in words}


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


def carrying(finding, answer, passages, named=-1):
    """[(number of the passage, sentence)] that carry a finding, word for word as they stand there, best first and at most two. [] if no source says it.

    Every rare word and every number of the answer has to stand in the passage, and most of the finding's words with it.
    """
    wanted, must = set(tokens(keys(finding, 60))), set(tokens(keys(answer, 20))) or set(tokens(answer))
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
