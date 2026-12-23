"""Keep what a trained project learned about learning, for new projects to start from.

    python seed.py <project directory or state.sqlite3> [--out bridge/eic/seed.json.gz]
    python seed.py bridge/eic/seed.json.gz --mislead --out misled.json.gz

Taken along: judgement about where effort pays, how far evidence of each kind can be trusted, time
estimates, named parts, and proved methods as drafts. Left behind: every request, example and answer,
and any method that holds learned facts.

--mislead turns a trained judgement against itself: what experience favours is put last and what it
disfavours first. Nothing else is passed on, so a misled start differs from a blank one in that alone.
It exists only to test whether EIC still finds its way when what it learned is wrong.
"""
import argparse
import gzip
import hashlib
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


def mislead(held):
    policy = held["policy"]
    if not policy:
        raise SystemExit("This seed holds no learned judgement, so there is nothing to turn around. Let the project study longer first.")
    prices, choice = policy["operations"], policy["approaches"]
    against = lambda rows: [[-w for w in row] for row in rows]
    turned = {"operations": {**prices, "weights": against(prices["weights"][:-1]) + prices["weights"][-1:]}, "approaches": {**choice, "weights": against(choice["weights"])}}
    return {"policy": turned, "trust": None, "hazard": None, "field": None, "operations": [], "precedents": [], "about": {"misled on purpose": True}}


def packed(held):
    return json.dumps(held, separators=(",", ":"), sort_keys=True).encode()


def name(path):
    """What a project that started from this seed says it started from."""
    return hashlib.sha256(gzip.decompress(Path(path).read_bytes())).hexdigest()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("state", type=Path)
    p.add_argument("--out", type=Path, default=HOME / "bridge/eic/seed.json.gz")
    p.add_argument("--mislead", action="store_true", help="turn an exported seed's judgement against itself")
    a = p.parse_args()
    if a.mislead:
        held = mislead(json.loads(gzip.decompress(a.state.read_bytes())))
    else:
        held = seed(a.state if a.state.is_file() else next(iter(sorted(a.state.rglob("state.sqlite3")))))
    a.out.write_bytes(gzip.compress(packed(held), 9, mtime=0))
    print(json.dumps({**held["about"], "drafts kept": len(held["precedents"]), "parts": len(held["operations"]), "bytes": a.out.stat().st_size, "name": name(a.out)}, indent=1))
