"""Audit public registered URLs without signing in, launching software or submitting forms."""
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
MAPPING = BASE / "peak_validation/named_target_mapping.csv"
REGISTER = BASE / "public_comparison_register.json"
LIMIT = 256 * 1024
HOSTS = {}
LOCK = Lock()


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.title = []
        self.hidden = False
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self.hidden = True
        if tag == "title": self.in_title = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"): self.hidden = False
        if tag == "title": self.in_title = False

    def handle_data(self, value):
        if self.in_title: self.title.append(value)
        if not self.hidden: self.text.append(value)


def registered():
    result = {}
    def add(id_, role, url):
        if url and url.startswith(("https://", "http://")):
            ref = [id_, role]
            if ref not in result.setdefault(url, []): result[url].append(ref)
    with MAPPING.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            for key in ("official_source_url", "additional_official_source", "public_reference_url"):
                for url in r[key].split(" | "): add(r["domain_id"], key, url.strip())
    for r in json.loads(REGISTER.read_bytes())["domains"]:
        for study in r["public_references"]:
            add(r["domain_id"], "registered_evidence_url", study.get("primary_url") or study.get("source_url"))
    return result


def compact(text):
    return " ".join(text.split())


def check(item):
    url, where = item
    with LOCK:
        lock = HOSTS.setdefault(urlsplit(url).netloc.lower(), Lock())
    record = {"url": url, "registry_roles": where}
    with lock:
        record["observed_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            req = Request(url, headers={"User-Agent": "ResearchEvidenceAccessAudit/1.0", "Accept-Encoding": "identity"})
            with urlopen(req, timeout=7) as res:
                raw = res.read(LIMIT + 1)
                record.update(status=res.status, final_url=res.geturl(), content_type=res.headers.get_content_type(),
                              content_length_header=res.headers.get("Content-Length"), sample_bytes=min(len(raw), LIMIT),
                              complete_body=len(raw) <= LIMIT,
                              sampled_sha256=hashlib.sha256(raw[:LIMIT]).hexdigest())
                if record["content_type"] in ("text/html", "application/xhtml+xml"):
                    parser = Page()
                    parser.feed(raw[:LIMIT].decode(res.headers.get_content_charset() or "utf-8", errors="replace"))
                    record["page_title"] = compact("".join(parser.title))[:180]
                    text = compact(" ".join(parser.text)).casefold()
                    patterns = {"download": r"\bdownload", "demo": r"\bdemo\b|demonstration",
                                "trial": r"free trial|start a trial|trial software", "pricing": r"pricing|request a quote",
                                "login": r"sign in|log in|login", "support": r"contact us|customer support",
                                "case": r"case study|customer story", "documentation": r"documentation|user guide",
                                "challenge": r"verify you are human|access denied|checking your browser|enable javascript and cookies"}
                    record["page_markers"] = [name for name, pattern in patterns.items() if re.search(pattern, text)]
        except HTTPError as err:
            record.update(status=err.code, final_url=err.geturl(), error=str(err.reason))
        except (OSError, URLError, ValueError) as err:
            record.update(status=None, error=str(err)[:230])
    return record


if __name__ == "__main__":
    result = {"method": "Uncredentialed GET, one outstanding request per host, four total, seven-second socket timeout, maximum 256 KiB sampled per response. Markers describe returned bytes. HTTP success alone makes no product or availability claim.",
              "registry_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (MAPPING, REGISTER)}}
    with ThreadPoolExecutor(max_workers=4) as pool:
        result["checks"] = list(pool.map(check, registered().items()))
    path = HERE / "url_checks.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(len(result["checks"]), "unique URLs checked")
