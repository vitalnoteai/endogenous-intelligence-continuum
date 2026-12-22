"""Asks each source of the hypertraining register what its license is, and writes what was seen to assurance/SOURCES.csv.

    python tools/check_sources.py resources.json

Only the text of licenses is fetched. A license seen here says what the owner of the source states. It is no legal advice,
and data, weights, code and outputs of one project can have different terms.
"""
import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
import re
import sys
import urllib.request

KNOWN = [("Apache-2.0", r"Apache License\s+Version 2\.0"), ("MPL-2.0", r"Mozilla Public License.{0,30}2\.0"), ("CDLA-Sharing-1.0", r"Community Data License Agreement.{0,20}Sharing"),
         ("BSD", r"Redistribution and use in source and binary forms"), ("MIT", r"Permission is hereby granted, free of charge"),
         ("CC-BY-NC-SA-4.0", r"cc-by-nc-sa-4\.0"), ("CC-BY-4.0", r"creativecommons\.org/licenses/by/4\.0|Creative Commons Attribution 4\.0"), ("CC0", r"CC0")]
EXTRA = {"Taskmaster-1": ["https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-1-2019/README.md"],
         "TEACh": ["https://raw.githubusercontent.com/alexa/teach/main/" + f for f in ("DATALICENSE", "SOFTWARELICENSE")],
         "SimPy": ["https://gitlab.com/team-simpy/simpy/-/raw/master/LICENSE.txt"]}


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "license-check"}), timeout=20) as r:
            return r.read(400000).decode("utf-8", "replace")
    except OSError:
        return ""


def named(text):
    return "; ".join(k for k, p in KNOWN if re.search(p, text, re.S | re.I)) if text else ""


def seen(e):
    url = e["source"]
    if e["name"] in EXTRA:
        found = {u: named(get(u)) for u in EXTRA[e["name"]]}
        return "; ".join(sorted({v for v in found.values() if v})), "", next(iter(found))
    if "huggingface.co" in url:
        path = url.split("huggingface.co/")[1]
        api = "https://huggingface.co/api/" + (path if path.startswith("datasets/") else "models/" + path)
        d = json.loads(get(api) or "{}")
        return "; ".join(t.split(":", 1)[1] for t in d.get("tags", []) if t.startswith("license:")), d.get("sha", ""), api
    if "github.com" in url:
        base = "https://raw.githubusercontent.com/" + "/".join(url.split("github.com/")[1].split("/")[:2]) + "/HEAD/"
        for f in ("LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING", "LICENSE.rst", "LICENCE"):
            text = get(base + f)
            if text:
                return named(text), "", base + f
    return named(get(url)), "", url


if __name__ == "__main__":
    entries = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["resources"]
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(seen, entries))
    with open(Path(__file__).resolve().parents[1] / "assurance/SOURCES.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow("number,name,stages,license as listed,license seen at the source,revision,where it was seen,date".split(","))
        for e, (lic, rev, where) in zip(entries, rows):
            w.writerow([e["number"], e["name"], " ".join(e["stages"]), e["rights_summary"], lic or "not confirmed", rev, where, date.today().isoformat()])
