"""Keep what a trained project learned about learning, for new projects to start from.

    python seed.py <project directory or state.sqlite3> [--out bridge/eic/seed.json.gz]

Taken along: judgement about where effort pays, how far evidence of each kind can be trusted, time
estimates, named parts, and proved methods as drafts. Left behind: every request, example and answer,
and any method that holds learned facts.
"""
import argparse
import gzip
import json
import sqlite3
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
FACTS = {"table", "like_these", "complete", "carry_out"}


def heads(program):
    if isinstance(program, list) and program and isinstance(program[0], str):
        yield program[0]
        if program[0] == "const":
            return
        for part in program[1:]:
            yield from heads(part)


def seed(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    one = lambda q, *v: (db.execute(q, v).fetchone() or [None])[0]
    memo = {r["key"]: json.loads(r["body"]) for r in db.execute("SELECT key,body FROM memo WHERE key IN ('trust','hazard','field','inherited')")}
    methods = {}
    for row in db.execute("SELECT c.program,c.form,c.reading,k.words FROM capability c JOIN kind k ON k.id=c.kind WHERE c.status='qualified' ORDER BY c.seq"):
        program, reading, form = json.loads(row["program"]), json.loads(row["reading"]), json.loads(row["form"])
        if not FACTS & set(heads(program)) and row["program"] not in methods:
            methods[row["program"]] = {"kinds": {n: k for n, k, _ in reading["shape"]}, "form": form, "program": program, "words": json.loads(row["words"] or "[]")[:40]}
    policy = one("SELECT body FROM policy WHERE status='active' ORDER BY version DESC LIMIT 1")
    return {"policy": json.loads(policy) if policy else None, "trust": memo.get("trust"), "hazard": memo.get("hazard"), "field": memo.get("field"),
            "operations": [dict(r) for r in db.execute("SELECT * FROM operation WHERE status='active'")],
            "precedents": [*methods.values(), *(memo.get("inherited") or [])],
            "about": {"judgements tried": one("SELECT count(*) FROM policy"), "judgements adopted": one("SELECT count(*) FROM policy WHERE status IN ('active','previous')"),
                      "lessons": one("SELECT count(*) FROM lesson"), "outcomes seen": one("SELECT count(*) FROM trial"),
                      "requests met": one("SELECT count(*) FROM request"), "methods proved": one("SELECT count(*) FROM capability WHERE status='qualified'")}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("state", type=Path)
    p.add_argument("--out", type=Path, default=HOME / "bridge/eic/seed.json.gz")
    a = p.parse_args()
    source = a.state if a.state.is_file() else next(iter(sorted(a.state.rglob("state.sqlite3"))))
    held = seed(source)
    a.out.write_bytes(gzip.compress(json.dumps(held, separators=(",", ":"), sort_keys=True).encode(), 9, mtime=0))
    print(json.dumps({**held["about"], "drafts kept": len(held["precedents"]), "parts": len(held["operations"]), "bytes": a.out.stat().st_size}, indent=1))
