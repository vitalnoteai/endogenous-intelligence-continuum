"""Places a fact can be read from. A source is only read, never changed, and what it returns is data.

Nothing here decides anything. A source lists its fields, and gives readings for things by name: the value as printed, its unit, the
moment it is about, the conditions it was taken under, and whom the source itself names as its origin. No text from a
source is ever run, put into a formula or followed as a link.
"""
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from urllib.error import HTTPError
from urllib.parse import unquote_plus, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import csv
import io
import json
import math
import re

MOST = 8_000_000                      # bytes one answer may have
# Public question sets EIC is scored on. They stay unread whatever the owner permits (see "Score EIC against frontier models").
# Names are compared with every separator read as "-", so arc_agi, arc%2Dagi and ARC-AGI are one name. The short ones count as whole words.
SCORED = re.compile(r"arc-?agi|arcprize|terminal-?bench|tbench|humanity|last-?exam|omniscience|gdp-pdf|automation-?bench|briefcase"
                    r"|(?<![a-z0-9])(?:hle|re-arc)(?![a-z])")


class Unavailable(RuntimeError):
    """The source gave no usable answer. That is not the same as the source not knowing. again: seconds after which to ask again."""

    def __init__(self, why, again=None):
        super().__init__(why)
        self.again = again


@dataclass(frozen=True)
class Reading:
    text: str                         # the number as printed: its digits say how exact it claims to be
    unit: str = ""                    # as the source names it; "" when it names none
    when: str = ""                    # the year it is about
    item: str = ""                    # what the source calls the thing it is about
    origins: tuple = ()               # who the source says it has it from
    under: tuple = ()                 # conditions it was taken under
    kinds: tuple = ()                 # what sort of thing the source says it is

    value = property(lambda self: float(self.text))

    def plain(self):
        return {k: list(v) if isinstance(v, tuple) else v for k, v in asdict(self).items()}


def reading(text, **more):
    """A reading, or None when the text is not one plain number."""
    try:
        d = Decimal(str(text).strip())
    except InvalidOperation:
        return None
    return Reading(str(d), **more) if d.is_finite() and len(str(d)) < 60 and math.isfinite(float(d)) else None


def rounding(text):
    """Half a unit in the last place printed."""
    return 0.5 * 10.0 ** Decimal(text).as_tuple().exponent


def squashed(words):
    return re.sub(r"[^a-z0-9]+", "", str(words).lower())


class _Stay(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, new):
        if urlsplit(new).scheme != "https" or urlsplit(new).hostname != urlsplit(req.full_url).hostname:
            raise Unavailable("it points to another host")
        return super().redirect_request(req, fp, code, msg, headers, new)


def fetch(url, host, timeout=40):
    """One page from one named host. Nothing about the user or the project is sent, only the address."""
    at = urlsplit(url)
    if at.scheme != "https" or at.hostname != host or at.username or at.port:
        raise PermissionError(f"only https://{host} may be read here")
    if SCORED.search(re.sub(r"[^a-z0-9]+", "-", unquote_plus(url).lower())):
        raise PermissionError("this is a set EIC is scored on")
    try:
        with build_opener(_Stay).open(Request(url, headers={"User-Agent": "fact-reader/0.1", "Accept": "*/*"}), timeout=timeout) as r:
            body = r.read(MOST + 1)
    except Unavailable:
        raise
    except HTTPError as e:
        waits = (e.headers.get("Retry-After") or "").strip()
        busy = e.code in (429, 503)                  # it asks for fewer requests, and is given that
        again = float(waits) if waits.isdigit() else 60.0 if busy else None
        raise Unavailable(f"it answered {e.code}" + (f" and asks to be left alone for {again:.0f} s" if again else ""), again) from None
    except Exception as e:
        raise Unavailable(f"{type(e).__name__}: {str(e)[:120]}") from None
    if len(body) > MOST:
        raise Unavailable("the answer is too long")
    return body.decode("utf-8", "replace")


class Table:
    """Rows and columns: one column names the things. What the other columns mean is not told, only what they are headed."""

    def __init__(self, name, rows, licence, publishers=(), url=""):
        self.name, self.licence, self.publishers, self.url = name, licence, tuple(publishers), url
        self._rows = rows

    @classmethod
    def at(cls, name, url, licence, publishers=()):
        return cls(name, lambda: list(csv.DictReader(io.StringIO(fetch(url, urlsplit(url).hostname)))), licence, publishers, url)

    @classmethod
    def of(cls, name, path, licence, publishers=()):
        def rows():
            with open(path, encoding="utf-8", newline="") as f:
                return list(csv.DictReader(f))
        return cls(name, rows, licence, publishers, str(path))

    def _load(self, send):
        if callable(self._rows):
            self._rows = send(self._rows, f"the table {self.url}")
        return self._rows

    @staticmethod
    def _key(rows, names):
        """The column that names the things: the one most of the names asked about are found in."""
        names = {squashed(n) for n in names}
        hits = {k: len(names & {squashed(r[k]) for r in rows}) for k in (rows[0] if rows else ()) if k}
        best = max(hits, key=hits.get, default=None)
        return best if best and hits[best] else None

    def things(self, send, names):
        rows = self._load(send)
        key = self._key(rows, names)
        return [r[key] for r in rows] if key else []

    def fields(self, send, words, when):
        """Every column that holds numbers. The heading is a hint about the order to look in and nothing more."""
        rows = self._load(send)
        return [(k, k, None) for k in (rows[0] if rows else ()) if k and any(reading(r[k]) for r in rows)]

    def read(self, send, names, fields, when=""):
        rows = self._load(send)
        key, wanted = self._key(rows, names), {squashed(n): n for n in names}
        out = {f: {} for f in fields}
        for r in rows if key else ():
            n = wanted.get(squashed(r[key]))
            for f in fields if n else ():
                x = reading(r.get(f), item=r[key], origins=self.publishers)
                if x:
                    out[f].setdefault(n, []).append(x)
        return out


class Wikidata:
    """Statements about anything, each with its unit, its conditions and its references. Structured data under CC0."""
    name, licence, publishers = "wikidata", "CC0 1.0", ("wikidata",)
    says_units = True                                # each reading comes with its unit, so a field can be found by its name
    url, host = "https://query.wikidata.org/sparql", "query.wikidata.org"

    def __init__(self, gap=0.0):
        """gap: seconds to leave between two requests, where the publisher asks for that."""
        self.gap = gap

    def _ask(self, send, query, about):
        text = send(lambda: fetch(f"{self.url}?{urlencode(dict(query=query, format='json'))}", self.host), about)
        try:
            return [{k: v["value"] for k, v in b.items()} for b in json.loads(text)["results"]["bindings"]]
        except (ValueError, KeyError, TypeError):
            raise Unavailable("the answer is not in the form it should have") from None

    def things(self, send, names):
        return []                                    # too many to list

    def fields(self, send, words, when):
        rows = self._ask(send, f"""SELECT DISTINCT ?p WHERE {{ VALUES ?n {{ {_said(words)} }} ?p rdfs:label|skos:altLabel ?n;
            wikibase:propertyType wikibase:Quantity . }} LIMIT 20""", f"which property is called {words!r}")
        return [(r["p"].rsplit("/", 1)[1], str(words), "") for r in rows if re.search(r"/P\d+$", r["p"])]

    def read(self, send, names, fields, when=""):
        out = {f: {} for f in fields}
        for f in fields:
            if not re.fullmatch(r"P\d+", f):
                raise ValueError(f)
            year = f'?s pq:P585 ?t. FILTER(YEAR(?t)={int(when)})' if when else "OPTIONAL { ?s pq:P585 ?t }"
            rows = self._ask(send, f"""SELECT ?n ?x ?s ?a ?u ?rank ?t ?c ?cv ?from ?k WHERE {{
                VALUES ?n {{ {' '.join(map(_said, names))} }} ?x rdfs:label ?n; p:{f} ?s.
                ?s psv:{f} [wikibase:quantityAmount ?a; wikibase:quantityUnit ?unit]; wikibase:rank ?rank. {year}
                FILTER(?rank != wikibase:DeprecatedRank)
                OPTIONAL {{ ?unit rdfs:label ?u FILTER(lang(?u)="en") }}
                OPTIONAL {{ ?x wdt:P31/rdfs:label ?k FILTER(lang(?k)="en") }}
                OPTIONAL {{ ?s ?q ?cv. ?c wikibase:qualifier ?q. FILTER(?c != wd:P585) }}
                OPTIONAL {{ ?s prov:wasDerivedFrom ?r. ?r pr:P248|pr:P143|pr:P854 ?rv.
                            OPTIONAL {{ ?rv rdfs:label ?l FILTER(lang(?l)="en") }} BIND(COALESCE(?l, STR(?rv)) AS ?from) }} }}""",
                             f"{f} of {', '.join(names)}" + (f" in {when}" if when else ""))
            found = {}
            for r in rows:
                s = found.setdefault(r["s"], dict(r=r, origins=set(), under=set(), kinds=set()))
                s["origins"] |= {_who(r["from"])} if "from" in r else set()
                s["under"] |= {r["c"].rsplit("/", 1)[1] + "=" + r.get("cv", "")[:80]} if "c" in r else set()
                s["kinds"] |= {r["k"]} if "k" in r else set()
            preferred = {s["r"]["x"] for s in found.values() if s["r"]["rank"].endswith("PreferredRank")}
            for s in found.values():
                r = s["r"]
                if r["x"] in preferred and not r["rank"].endswith("PreferredRank") and not when:
                    continue                         # the source itself prefers another statement about this very thing
                x = reading(r["a"].lstrip("+"), unit="" if r.get("u") in (None, "1") else r["u"], when=r.get("t", "")[:4], item=r["x"].rsplit("/", 1)[1],
                            origins=tuple(sorted(s["origins"])), under=tuple(sorted(s["under"])), kinds=tuple(sorted(s["kinds"])))
                if x:
                    out[f].setdefault(r["n"], []).append(x)
        return out


    def both(self, send, field, unit, other):
        """Pairs of readings of one thing in two units."""
        if not re.fullmatch(r"P\d+", field):
            raise ValueError(field)
        rows = self._ask(send, f"""SELECT ?x ?a ?b WHERE {{ ?u rdfs:label {_said(unit)}. ?w rdfs:label {_said(other)}.
            ?s psv:{field} [wikibase:quantityUnit ?u; wikibase:quantityAmount ?a]. ?x p:{field} ?s, ?z.
            ?z psv:{field} [wikibase:quantityUnit ?w; wikibase:quantityAmount ?b]. }} LIMIT 60""", f"{field} in both {unit} and {other}")
        out = [(reading(r["a"].lstrip("+")), reading(r["b"].lstrip("+"))) for r in rows]
        return [(x, y) for x, y in out if x and y]


class WorldBank:
    """Figures by country and year under some 1,500 headings. World Development Indicators, CC BY 4.0."""
    name, licence, publishers = "world bank", "CC BY 4.0", ("world bank", "worldbank.org")
    url, host = "https://api.worldbank.org/v2/", "api.worldbank.org"

    def __init__(self):
        self._countries = self._headings = None

    def _ask(self, send, path, about, **more):
        text = send(lambda: fetch(f"{self.url}{path}?{urlencode(dict(format='json', per_page=20000, **more))}", self.host), about)
        try:
            return json.loads(text)[1] or []
        except (ValueError, IndexError, TypeError, KeyError):
            raise Unavailable("the answer is not in the form it should have") from None

    def _places(self, send):
        if self._countries is None:
            rows = self._ask(send, "country", "its list of countries")
            self._countries = {squashed(r["name"]): (r["name"], r["id"]) for r in rows if r["region"]["id"] != "NA"}
        return self._countries

    def things(self, send, names):
        return [name for name, _ in self._places(send).values()]

    def fields(self, send, words, when):
        """The headings that hold every word asked for. Which of them is meant is not settled by that."""
        if self._headings is None:
            self._headings = [(r["id"], r["name"]) for r in self._ask(send, "indicator", "its list of headings", source=2)]
        parts = [squashed(w) for w in str(words).split()]
        return sorted(((i, n, None) for i, n in self._headings if all(p in squashed(n) for p in parts)), key=lambda x: (len(x[1]), x[0]))[:60]

    def read(self, send, names, fields, when=""):
        places, out = self._places(send), {f: {} for f in fields}
        ids = {places[squashed(n)][1]: n for n in names if squashed(n) in places}
        if not ids or not fields or not when:        # a figure without a year would be an unsaid choice of one
            return out
        for r in self._ask(send, f"country/{';'.join(ids)}/indicator/{';'.join(fields)}", f"{', '.join(fields)} of {', '.join(ids.values())} in {when}",
                           source=2, date=int(when)):
            x = r["value"] is not None and reading(r["value"], when=r["date"], item=r["countryiso3code"], origins=self.publishers)
            if x and r["indicator"]["id"] in out and r["countryiso3code"] in ids:
                out[r["indicator"]["id"]].setdefault(ids[r["countryiso3code"]], []).append(x)
        return out


def _said(words):
    """A name as a quoted text in the query language, so that nothing in it can end the quotes."""
    return json.dumps(re.sub(r"[\x00-\x1f\\\"]", " ", str(words))[:200], ensure_ascii=False) + "@en"


def _who(origin):
    """A reference by its host when it is an address, else by its name."""
    host = urlsplit(origin).hostname if origin.startswith("http") else None
    return re.sub(r"^www\.", "", host) if host else origin.lower()[:120]


def akin(a, b):
    """Whether two lists of origins name one and the same."""
    a, b = [squashed(x) for x in a], [squashed(x) for x in b]
    return any(x and y and (x in y or y in x) for x in a for y in b)


def elements():
    """The chemical elements as PubChem lists them. NCBI places no restrictions on use of what it publishes."""
    return Table.at("pubchem elements", "https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/CSV", "no restrictions stated by NCBI",
                    ("pubchem", "pubchem.ncbi.nlm.nih.gov"))
