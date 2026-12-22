"""EIC looking facts up in real sources: Wikidata, PubChem's table of the elements and the World Bank.

    python3 practice/live_sources.py <folder for the pages read> [seconds]

Pages already in the folder are not asked for again, so a run can be repeated without troubling anyone. EIC gets the choice, three permitted
sources and nothing about which of them has what, what their columns mean, or in which units. The engineer picked the
choices: practice, not evidence.
"""
from pathlib import Path
import hashlib
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.foundation import EIC                                                      # noqa: E402
from eic.foundation.sources import Wikidata, WorldBank, elements, ports             # noqa: E402

BOIL = dict(what="boiling point", unit="degree Celsius")
CHOICES = dict(
    crucible=(dict(silver="40 if silver > 1500 else 0", iron="25 if iron > 1500 else 0", tin="60 if tin > 3000 else 5"),
              dict(silver=dict(of="silver", **BOIL), iron=dict(of="iron", **BOIL), tin=dict(of="tin", **BOIL))),
    # Which of two countries has more people per clinic, in a given year; the shared cost changes nothing.
    clinics=(dict(norway="norway / 30 - cost", new_zealand="new_zealand / 25 - cost"),
             dict(norway=dict(of="Norway", what="population", when="2019", kind="country"), cost=dict(of="Oslo", what="elevation above sea level", unit="metre"),
                  new_zealand=dict(of="New Zealand", what="population", when="2019", kind="country"))))
MEASURED = [("water's own", "copper", 2562), ("water's own", "zinc", 907), ("water's own", "lead", 1749)]


def saved(folder):
    get = ports.fetch

    def fetch(url, host, timeout=40):
        at = folder / hashlib.sha256(url.encode()).hexdigest()[:24]
        if not at.exists():
            at.write_text(get(url, host, timeout), encoding="utf-8")
        return at.read_text(encoding="utf-8")
    ports.fetch = fetch


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    saved(folder)
    e = EIC(sources=[Wikidata(gap=61),   # Wikidata asked for one request a minute on the day this was written
                      elements(), WorldBank()])
    for s in e.sources.all:
        e.outside.grant("may " + s, "owner", "read", s, 9999, 100)
    for i, (case, of, v) in enumerate(MEASURED):
        e.fact(case, f"m{i}", of, **BOIL)
        e.tell(case, f"m{i}", v)
    for name, (options, facts) in CHOICES.items():
        began = time.time()
        got = e.decide(name, name, options, facts, seconds=float(sys.argv[2]) if len(sys.argv) > 2 else 280)
        print(json.dumps(dict(work=name, **got, seconds=round(time.time() - began, 1)), indent=1))
        print([(h["source"], h["about"][:90]) for h in e.record.open(name).history() if h["what"] == "asked a source"])
    for c in e.heard.case.claims():
        if not c.name.startswith(("read:", "usual:")):
            print(c.name[:80], json.dumps(c.value)[:260])
