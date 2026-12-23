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
_last, _lock = {}, Lock()


class Unreachable(RuntimeError):
    """A source did not answer."""


def get(url, **params):
    """One polite request at a time to each place."""
    host = url.split("/")[2]
    with _lock:
        ready = max(monotonic(), _last.get(host, 0.0) + 0.35)
        _last[host] = ready
    sleep(max(0.0, ready - monotonic()))
    try:
        reply = httpx.get(url, params=params, headers=AGENT, timeout=12, follow_redirects=True)
        reply.raise_for_status()
    except httpx.HTTPStatusError as error:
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
    return [w.lower() for w in WORD.findall(text)]


def best(paragraphs, wanted, most=2600):
    """The paragraphs that say most about what is wanted, in their own order."""
    asked, docs = set(tokens(wanted)), [Counter(tokens(p)) for p in paragraphs]
    if not docs:
        return ""
    long, n = sum(sum(d.values()) for d in docs) / len(docs) or 1, len(docs)
    seen = Counter(w for d in docs for w in d.keys() & asked)
    score = [sum(log(1 + (n - seen[w] + 0.5) / (seen[w] + 0.5)) * d[w] * 2.2 / (d[w] + 1.2 * (0.25 + 0.75 * sum(d.values()) / long)) for w in asked & d.keys()) for d in docs]
    score[0] += 0.5                                         # an opening says what the whole is about
    kept, size = set(), 0
    for i in sorted(range(n), key=lambda i: -score[i]):
        if size and size + len(paragraphs[i]) > most:
            continue
        kept.add(i)
        size += len(paragraphs[i])
        if size >= most:
            break
    return "\n".join(paragraphs[i][:most] for i in sorted(kept))


def encyclopedia(query, wanted, most):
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
            out.append({"title": page["title"], "url": page.get("fullurl", ""), "date": (page.get("touched") or "")[:10], "text": best(paragraphs, f"{query} {wanted}")})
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


class _Text(HTMLParser):
    """The paragraphs of a page, each with the heading above it."""
    ASIDE, BLOCK = ("script", "style", "sup", "table", "figure", "nav", "footer"), ("h1", "h2", "h3", "h4", "p", "li", "dd")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip, self.head, self.section, self.part, self.out = 0, False, "", [], []

    def handle_starttag(self, tag, attrs):
        if tag in self.ASIDE:
            self.skip += 1
        elif tag in self.BLOCK:
            self.flush()
            self.head = tag[0] == "h"

    def handle_endtag(self, tag):
        if tag in self.ASIDE:
            self.skip = max(0, self.skip - 1)
        elif tag in (*self.BLOCK, "ul", "ol", "details"):
            self.flush()

    def handle_data(self, data):
        if not self.skip:
            self.part.append(data)

    def flush(self):
        text, self.part = " ".join("".join(self.part).split()), []
        if self.head:
            self.section, self.head = text or self.section, False
        elif len(text) > 25 and self.section not in ("References", "External links", "See also", "Notes", "Further reading", "Bibliography", "Sources"):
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


def library(query, wanted, most):
    """Pages whose title or text fits the search words, from every book here."""
    from libzim.search import Query, Searcher
    from libzim.suggestion import SuggestionSearcher
    out, titles = [], set()
    with _reading:
        for path, book in shelf():
            found, mine = [], 0
            for look in (lambda: SuggestionSearcher(book).suggest(query).get_results(0, 1), lambda: Searcher(book).search(Query().set_query(query)).get_results(0, most)):
                try:
                    found += [getattr(hit, "path", hit) for hit in look()]
                except RuntimeError:
                    pass
            for where in dict.fromkeys(found):
                item = book.get_entry_by_path(where).get_item()
                if item.title in titles or "html" not in item.mimetype or mine >= most:
                    continue
                titles.add(item.title)
                page = _Text()
                page.feed(bytes(item.content).decode("utf-8", "replace"))
                page.flush()
                if page.out:
                    dated, mine = re.search(r"(\d{4}-\d{2})", path.stem), mine + 1
                    out.append({"title": item.title, "url": f"https://en.wikipedia.org/wiki/{item.title.replace(' ', '_')}", "date": dated[1] if dated else "", "text": best(page.out, f"{query} {wanted}", 1400)})
    asked = set(tokens(f"{query} {wanted}"))
    return sorted(out, key=lambda p: -len(asked & set(tokens(p["title"] + " " + p["text"]))))[:most]


def places():
    """Where EIC may look things up now."""
    allowed, own = os.environ.get("EIC_LOOKUP", "").strip().lower(), ["library"] if shelf() else []
    return [] if allowed == "none" else own if allowed == "library" else [*(own or ["encyclopedia"]), "medical literature"]


SEARCH = {"library": library, "encyclopedia": encyclopedia, "medical literature": medical, "scientific papers": papers}


def look(place, query, wanted="", most=3):
    """[{"title", "url", "date", "text"}] from one place."""
    query = discreet(query)
    if not query:
        return []
    try:
        found = SEARCH[place](query, wanted, most)
    except (KeyError, ValueError, TypeError, ET.ParseError):
        raise Unreachable(f"The {place} sent something I could not read") from None
    return [{**f, "title": html.unescape(f["title"]), "place": place, "searched": query} for f in found]


def plain(text):
    return " ".join(tokens(text))


def quoted(quote, passages):
    """The number of the passage that really contains a quotation, word for word, or None."""
    words = plain(quote)
    return next((i for i, p in enumerate(passages) if len(words) >= 12 and words in plain(p["text"])), None)
