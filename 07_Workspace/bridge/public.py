"""Read-only lookups against named public providers. No URL or header inputs."""
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from urllib.parse import quote

import httpx
from pydantic import Field

from .contracts import Inputs, Result, Skill

CROSSREF = "api.crossref.org"
BANK = "api.worldbank.org"
USGS = "earthquake.usgs.gov"


def read(domain, path, **params):
    try:
        with httpx.stream("GET", f"https://{domain}/{path}", params=params, timeout=10,
                          headers={"Accept": "application/json", "User-Agent": "EIC-Workspace/1.0",
                                   "Accept-Encoding": "identity"}, follow_redirects=False) as response:
            response.raise_for_status()
            body = bytearray()
            for chunk in response.iter_bytes():
                body.extend(chunk)
                if len(body) > 2_000_000:
                    raise ValueError(f"{domain} returned too much data. Narrow the request.")
            data = json.loads(body)
            return data, str(response.url), {"response_sha256": sha256(body).hexdigest(),
                                          "retrieved_at": datetime.now(timezone.utc).isoformat()}
    except httpx.HTTPStatusError as exc:
        raise ValueError(f"{domain} returned HTTP {exc.response.status_code}. Check inputs or retry later.") from None
    except httpx.RequestError:
        raise ValueError(f"Could not reach {domain}. Check the connection or retry later.") from None
    except (json.JSONDecodeError, UnicodeError):
        raise ValueError(f"Invalid response from {domain}.") from None


class Literature(Inputs):
    query: str = Field(min_length=2, max_length=300, description="Public keywords, author or publication title.")
    limit: int = Field(8, ge=1, le=20, description="Maximum number of records.")


def literature(args):
    if len(args.query.strip()) < 2:
        raise ValueError("Enter public search terms.")
    obj, url, meta = read(CROSSREF, "works", **{"query.bibliographic": args.query, "rows": args.limit,
                                                "select": "DOI,title,published,publisher,URL"})
    try:
        rows = [{"title": (work.get("title") or ["Untitled"])[0], "publisher": work.get("publisher"),
                 "year": work.get("published", {}).get("date-parts", [[None]])[0][0],
                 "DOI": work["DOI"]} for work in obj["message"]["items"]]
    except (KeyError, TypeError, IndexError, AttributeError):
        raise ValueError("Crossref returned an unexpected record format.") from None
    return Result(summary=f"Crossref returned {len(rows)} bibliographic records.",
                  data={"rows": rows, **meta}, sources=[url] + [
                      "https://doi.org/" + quote(row["DOI"], safe="/") for row in rows],
                  limitations=["Metadata only. Check the original sources before relying on a claim."])


class Indicator(Inputs):
    country: str = Field(pattern=r"^[A-Za-z]{2,3}$", description="Country code such as BR or BRA.")
    indicator: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9._-]{1,79}$",
                           description="World Bank indicator code, for example SP.POP.TOTL.")
    start: int = Field(ge=1900, le=2100, description="First year.")
    end: int = Field(ge=1900, le=2100, description="Last year, inclusive.")


def indicator(args):
    if args.start > args.end or args.country.lower() == "all":
        raise ValueError("Choose one country and a valid range of years.")
    country, code = args.country.upper(), args.indicator.upper()
    obj, url, meta = read(BANK, f"v2/country/{country}/indicator/{code}", format="json",
                          date=f"{args.start}:{args.end}", per_page=250)
    try:
        records = obj[1]
        if not records or int(obj[0]["pages"]) != 1:
            raise ValueError("No complete result. Check country, indicator and dates.")
        if any(r["indicator"]["id"].upper() != code or country not in
               (r["countryiso3code"], r["country"]["id"]) for r in records):
            raise ValueError("The response did not match the requested country and indicator.")
        rows = sorted([{"year": int(r["date"]), "value": r["value"], "unit": r.get("unit") or None}
                       for r in records], key=lambda r: r["year"])
        title = f"{records[0]['country']['value']} · {records[0]['indicator']['value']}"
        meta["updated"] = obj[0].get("lastupdated")
    except (KeyError, TypeError, IndexError, AttributeError):
        raise ValueError("No matching World Bank series. Check the codes and years.") from None
    count = sum(r["value"] is not None for r in rows)
    return Result(summary=f"{title}. {count} observations across {len(rows)} returned years.",
                  data={"rows": rows, "indicator": code, **meta}, sources=[url],
                  limitations=["Missing observations remain null. Check the indicator definition and reporting period."])


class Events(Inputs):
    start: date = Field(description="Start date in UTC.")
    end: date = Field(description="End date in UTC, exclusive. Up to 31 days.")
    magnitude: float = Field(4.5, ge=0, le=10, description="Minimum reported magnitude.")
    limit: int = Field(12, ge=1, le=50)


def events(args):
    if not 1 <= (args.end - args.start).days <= 31:
        raise ValueError("Choose between 1 and 31 days.")
    obj, url, meta = read(USGS, "fdsnws/event/1/query", format="geojson", starttime=args.start.isoformat(),
                          endtime=args.end.isoformat(), minmagnitude=args.magnitude, limit=args.limit,
                          orderby="magnitude", eventtype="earthquake")
    try:
        rows = []
        for feature in obj["features"]:
            p = feature["properties"]
            time = datetime.fromtimestamp(p["time"] / 1000, timezone.utc)
            if args.start <= time.date() < args.end:
                rows.append({"event": feature["id"], "location": p["place"], "magnitude": p["mag"],
                             "UTC": time.isoformat(), "depth_km": feature["geometry"]["coordinates"][2]})
    except (KeyError, IndexError, TypeError, OverflowError, OSError):
        raise ValueError("USGS returned an unexpected response.") from None
    return Result(summary=f"{len(rows)} earthquakes in the requested window, ranked by magnitude.",
                  data={"rows": rows, **meta}, sources=[url],
                  limitations=["Limited catalog results. USGS may revise observations."])


SKILLS = [
    Skill("public.literature", "Search publications", "Find article titles, publishers and DOIs with Crossref.",
          ["Research", "Discover", "Invent"], Literature, literature, CROSSREF),
    Skill("public.indicator", "Look up indicators", "Retrieve an annual World Bank series for a country.",
          ["Analyze", "Research", "Discover"], Indicator, indicator, BANK),
    Skill("public.earthquakes", "Find earthquakes", "Inspect dated observations from the USGS catalog.",
          ["Research", "Discover", "Analyze"], Events, events, USGS),
]
