#!/usr/bin/env python3
"""Check the source register (field 23) of BCSO records against Crossref.

What it does, and what it cannot do:

  * It reads every "- S#: ..." line in field 23 of the records named on the
    command line (or of every record of a tier in the RC-3.0 layer).
  * It classifies each entry: internal (a frozen RC-2.2 file), article-like
    (there is a journal volume or a DOI), or other (book, label, standard,
    database, web resource).
  * For article-like entries it asks Crossref for the best bibliographic
    match and compares the year, the volume and the first page with what the
    record claims.
  * It writes a CSV, one row per entry, with a verdict.

  It does NOT read the cited work, so it cannot say that a source supports
  the claim it is attached to. A MATCH verdict means the reference exists and
  is described correctly. Nothing more.

Usage:
    python3 tools/verify_sources.py --tier 1 --out reports/source_audit_tier1.csv
    python3 tools/verify_sources.py records/M20/BCSO_0529_*.md
"""

import argparse
import csv
import difflib
import glob
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RC3_CLASSES = os.path.join(HERE, "release", "RC-3.0", "source", "class_additions.csv")
API = "https://api.crossref.org/works"
UA = "BCSO-source-audit/1.0 (research deposit citation check)"

ENTRY_RE = re.compile(r"^- (S\d+): (.*)$", re.M)
SECTION_RE = re.compile(r"## 23\. Source register\n(.*?)(?=\n## 24)", re.S)
YEAR_RE = re.compile(r"\b(1[89]\d\d|20[0-5]\d)\b")
VOLPAGE_RE = re.compile(r"\b(\d+)\s*(?:\(([\dA-Za-z\-]+)\))?\s*:\s*([A-Za-z]?\d+)")
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")


def records_for_tier(tier):
    ids = []
    with open(RC3_CLASSES, newline="") as fh:
        for row in csv.DictReader(fh):
            if row["tier"] == str(tier):
                ids.append(row["id"])
    paths = {}
    for path in glob.glob(os.path.join(HERE, "records", "*", "*.md")):
        m = re.match(r"BCSO_(\d+)_", os.path.basename(path))
        if m:
            paths["BCSO:" + m.group(1)] = path
    out, missing = [], []
    for cid in ids:
        if cid in paths:
            out.append(paths[cid])
        else:
            missing.append(cid)
    if missing:
        print("no record file for: " + ", ".join(missing), file=sys.stderr)
    return sorted(out)


def entries(path):
    text = open(path).read()
    sec = SECTION_RE.search(text)
    if not sec:
        return []
    return ENTRY_RE.findall(sec.group(1))


def classify(citation):
    low = citation.lower()
    if "rc-2.2 frozen release" in low or low.startswith("bcso-ubsrl"):
        return "internal"
    if DOI_RE.search(citation):
        return "article"
    if VOLPAGE_RE.search(citation):
        return "article"
    return "other"


def claimed(citation):
    """Pull out what the record asserts about an article-like source."""
    years = YEAR_RE.findall(citation)
    vol = page = issue = None
    m = VOLPAGE_RE.search(citation)
    if m:
        vol, issue, page = m.group(1), m.group(2), m.group(3)
    doi = DOI_RE.search(citation)
    return {
        "year": years[0] if years else None,
        "volume": vol,
        "issue": issue,
        "first_page": page,
        "doi": doi.group(0).rstrip(".") if doi else None,
    }


def chunks(citation):
    """Comma- and semicolon-separated pieces, any of which may be the title."""
    out = []
    for piece in re.split(r"[,;]", citation):
        piece = piece.strip()
        if len(piece.split()) >= 3:
            out.append(piece)
    return out or [citation[:150]]


def crossref(query, rows=3, retries=3):
    url = API + "?" + urllib.parse.urlencode(
        {"rows": rows, "query.bibliographic": query[:400], "select":
         "title,container-title,volume,issue,page,issued,DOI,author,type"}
    )
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as resp:
                return json.load(resp)["message"]["items"]
        except Exception as exc:  # network hiccup or rate limit
            if attempt == retries - 1:
                return [{"__error__": str(exc)}]
            time.sleep(2 * (attempt + 1))
    return []


def norm(s):
    return re.sub(r"[^a-z0-9 ]+", " ", (s or "").lower()).split()


def similarity(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def best_title_sim(citation, pieces, title):
    """How well a found title matches what the record names.

    A citation string buries the title between the author list and the
    volume/page tail, and a title containing commas is split across chunks, so
    containment either way counts as a match before any fuzzy comparison.
    """
    if not title:
        return 0.0
    nt = " ".join(norm(title))
    nc = " ".join(norm(citation))
    if len(nt) > 15 and (nt in nc or nc in nt):
        return 0.97
    # a title truncated by a subtitle: the shorter one starts the longer one
    if len(nt) > 25:
        for p in pieces + [nc]:
            np_ = " ".join(norm(p))
            if len(np_) > 25 and (nt.startswith(np_) or np_.startswith(nt)):
                return 0.90
    return max([similarity(p, title) for p in pieces] + [0.0])


def describe(item):
    return {
        "title": (item.get("title") or [""])[0],
        "journal": (item.get("container-title") or [""])[0],
        "volume": item.get("volume"),
        "issue": item.get("issue"),
        "page": item.get("page"),
        "doi": item.get("DOI"),
        "year": str((item.get("issued", {}).get("date-parts") or [[None]])[0][0]),
    }


def compare(want, got):
    """Returns (agreements, disagreements) over year, volume and first page."""
    agree, bad = 0, []
    if want["year"] and got["year"] and got["year"] != "None":
        if want["year"] == got["year"]:
            agree += 1
        else:
            bad.append("year %s vs %s" % (want["year"], got["year"]))
    if want["volume"] and got["volume"]:
        if want["volume"] == str(got["volume"]):
            agree += 1
        else:
            bad.append("volume %s vs %s" % (want["volume"], got["volume"]))
    if want["first_page"] and got["page"]:
        first = str(got["page"]).split("-")[0].strip()
        if want["first_page"].lstrip("0").lower() == first.lstrip("0").lower():
            agree += 1
        else:
            bad.append("first page %s vs %s" % (want["first_page"], first))
    if want["doi"] and got["doi"]:
        if want["doi"].lower() == got["doi"].lower():
            agree += 1
        else:
            bad.append("doi %s vs %s" % (want["doi"], got["doi"]))
    return agree, bad


EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def _get_json(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as resp:
                return json.load(resp)
        except Exception as exc:
            if attempt == retries - 1:
                return {"__error__": str(exc)}
            time.sleep(2 * (attempt + 1))
    return {}


def pubmed_lookup(want, pieces, citation):
    """Resolve a citation by the coordinates it claims: volume and first page.

    PubMed indexes biomedical articles by journal, volume and pagination, so
    asking for volume+page answers a sharper question than a title search: is
    there an article at the place this record points to, and is it the one the
    record names?
    """
    if not (want["volume"] and want["first_page"]):
        return None
    term = '%s[vi] AND %s[pg]' % (want["volume"], want["first_page"])
    if want["year"]:
        term += " AND %s[dp]" % want["year"]
    url = EUTILS + "esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "retmode": "json", "retmax": "10",
         "tool": "bcso-source-audit", "term": term})
    res = _get_json(url)
    if "__error__" in res:
        return ("ERROR", res["__error__"], {})
    ids = res.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return None
    time.sleep(0.35)
    sumurl = EUTILS + "esummary.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "retmode": "json", "tool": "bcso-source-audit",
         "id": ",".join(ids[:10])})
    res = _get_json(sumurl)
    if "__error__" in res:
        return ("ERROR", res["__error__"], {})
    result = res.get("result", {})
    best = None
    for pmid in ids[:10]:
        it = result.get(pmid)
        if not isinstance(it, dict):
            continue
        title = re.sub(r"<[^>]+>", "", it.get("title", "")).rstrip(".")
        sim = best_title_sim(citation, pieces, title)
        got = {
            "title": title,
            "journal": it.get("source", ""),
            "volume": it.get("volume"),
            "issue": it.get("issue"),
            "page": it.get("pages"),
            "doi": next((a.get("value") for a in it.get("articleids", [])
                         if a.get("idtype") == "doi"), ""),
            "year": (it.get("pubdate", "") or "")[:4],
            "pmid": pmid,
        }
        if best is None or sim > best[0]:
            best = (sim, got)
    if best is None:
        return None
    sim, got = best
    agree, bad = compare(want, got)
    if sim >= 0.80:
        return ("MATCH",
                "PubMed %s: the article at that volume and page is the one cited" % got["pmid"],
                got)
    if sim >= 0.55:
        return ("REVIEW",
                "PubMed %s sits at that volume and page but its title reads differently: %s"
                % (got["pmid"], got["title"][:90]), got)
    # Volume and page alone can land on another journal, and plenty of cited
    # works (book series, chapters, standards) are not in PubMed at all. Only
    # call it a mismatch when the journal also looks like the one cited.
    jsim = max([similarity(p, got["journal"]) for p in pieces] + [0.0])
    if jsim < 0.75:
        return ("REVIEW",
                "that volume and page belong to %s in PubMed, which is not clearly the journal cited; "
                "journals that number articles rather than pages collide here, so check by hand" % (got["journal"] or "another journal"), got)
    return ("MISMATCH",
            "PubMed %s occupies that volume and page and is a different paper: %s"
            % (got["pmid"], got["title"][:90]), got)


def check_article(citation):
    want = claimed(citation)
    pieces = chunks(citation)
    hit = pubmed_lookup(want, pieces, citation)
    if hit and hit[0] in ("MATCH", "MISMATCH", "REVIEW"):
        return hit
    if want["doi"]:
        items = crossref("doi:" + want["doi"], rows=1)
        if items and "__error__" not in items[0]:
            got = describe(items[0])
            agree, bad = compare(want, got)
            if got["doi"] and got["doi"].lower() == want["doi"].lower():
                return ("MATCH" if not bad else "MISMATCH",
                        "; ".join(bad) or "doi resolves and the numbers agree", got)
    items = crossref(citation, rows=8)
    if items and "__error__" in items[0]:
        return "ERROR", items[0]["__error__"], {}
    pieces = chunks(citation)
    # The whole citation string can bury the title under the author list and
    # the volume/page tail, so also search on the longest title-like chunk.
    longest = max(pieces, key=len)
    if longest and not VOLPAGE_RE.search(longest):
        more = crossref(longest, rows=8)
        if more and "__error__" not in more[0]:
            items = items + more
    best = None
    for it in items:
        got = describe(it)
        # Crossref carries recommendation and review stubs that copy the title
        # of the work they point at; they are not the work.
        if got["title"].lower().startswith(("faculty opinions recommendation",
                                            "correction to", "erratum",
                                            "review of", "re:", "comment on")):
            continue
        if it.get("type") in ("peer-review", "component", "grant"):
            continue
        sim = best_title_sim(citation, pieces, got["title"])
        agree, bad = compare(want, got)
        score = 2.0 * agree - 0.5 * len(bad) + 2.0 * sim
        if best is None or score > best[0]:
            best = (score, sim, agree, bad, got)
    if best is None:
        return "NO_MATCH", "Crossref returned nothing for this citation", {}
    _, sim, agree, bad, got = best
    if sim >= 0.85 and not bad:
        return "MATCH", "title matches; %d of year, volume, page agree" % agree, got
    if agree >= 2 and sim >= 0.5:
        return "MATCH", "title matches; %d of year, volume, page agree" % agree, got
    if sim >= 0.85 and bad:
        return "MISMATCH", "; ".join(bad), got
    if agree >= 2 and sim < 0.5:
        return "REVIEW", "numbers agree but the title does not: %s" % got["title"][:80], got
    return "NO_MATCH", "no Crossref record matches (closest: %s)" % (got["title"][:80] or "none"), got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--tier", type=int)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sleep", type=float, default=0.2)
    args = ap.parse_args()

    paths = [os.path.join(HERE, p) if not os.path.isabs(p) else p for p in args.paths]
    if args.tier:
        paths += records_for_tier(args.tier)
    if not paths:
        ap.error("give record paths or --tier")

    seen = {}
    out_path = args.out if os.path.isabs(args.out) else os.path.join(HERE, args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    counts = {}
    with open(out_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["record", "sid", "kind", "verdict", "detail",
                    "citation", "crossref_title", "crossref_journal",
                    "crossref_volume", "crossref_page", "crossref_doi"])
        for path in paths:
            rec = os.path.relpath(path, HERE)
            for sid, citation in entries(path):
                kind = classify(citation)
                if kind == "internal":
                    verdict, detail, got = "INTERNAL", "frozen RC-2.2 file, checked by the module checker", {}
                elif kind == "other":
                    verdict, detail, got = "MANUAL", "book, label, standard or web resource: needs a licensed or official copy", {}
                else:
                    key = citation.strip()
                    if key in seen:
                        verdict, detail, got = seen[key]
                    else:
                        verdict, detail, got = check_article(citation)
                        seen[key] = (verdict, detail, got)
                        time.sleep(args.sleep)
                counts[verdict] = counts.get(verdict, 0) + 1
                w.writerow([rec, sid, kind, verdict, detail, citation,
                            got.get("title", ""), got.get("journal", ""),
                            got.get("volume", ""), got.get("page", ""),
                            got.get("doi", "")])
                print("%-52s %-4s %-9s %s" % (rec.split("/")[-1][:52], sid, verdict, detail[:70]))
    print("\n" + ", ".join("%s %d" % (k, v) for k, v in sorted(counts.items())))
    print("written: " + os.path.relpath(out_path, HERE))


if __name__ == "__main__":
    main()
