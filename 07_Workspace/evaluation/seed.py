"""Keep what a trained project learned about learning, for new projects to start from.

    python seed.py <project directory or state.sqlite3> [--out bridge/eic/seed.json.gz]
    python seed.py bridge/eic/seed.json.gz --mislead --out misled.json.gz

Taken along: judgement about where effort pays, how far evidence of each kind can be trusted, time
estimates, named parts, and proved methods as drafts. Left behind: every request, example and answer,
any method that holds learned facts, and in the others every word and every amount that came from the
examples. "Above 140, ring Dr Kovacs" travels as "above some number, say something".

--mislead turns a trained judgement against itself: what experience favours is put last and what it
disfavours first. Nothing else is passed on, so a misled start differs from a blank one in that alone.
It exists only to test whether EIC still finds its way when what it learned is wrong.
"""
import argparse
import gzip
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME))
from bridge.eic import understand as U          # noqa: E402
from bridge.eic.values import pack              # noqa: E402

FACTS = {"table", "like_these", "complete", "carry_out"}
SMALL = 100             # whole numbers below this belong to the way of working something out, such as dividing by 60. Larger ones may tell of someone


def heads(program):
    if isinstance(program, list) and program and isinstance(program[0], str):
        yield program[0]
        if program[0] == "const":
            return
        for part in program[1:]:
            yield from heads(part)


def bare(program):
    """A program without the facts in it. What stood there has to be found again from the examples of whoever uses it."""
    if not isinstance(program, list) or not program:
        return program
    return ["const", blank(program[1])] if program[0] == "const" else [program[0], *map(bare, program[1:])]


def blank(fact):
    return "" if isinstance(fact, str) else [] if isinstance(fact, list) else 1 if isinstance(fact, dict) else 0 if type(fact) is int and abs(fact) >= SMALL else fact


def seed(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    one = lambda q, *v: (db.execute(q, v).fetchone() or [None])[0]
    memo = {r["key"]: json.loads(r["body"]) for r in db.execute("SELECT key,body FROM memo WHERE key IN ('trust','hazard','field','inherited')")}
    methods = {}
    for row in db.execute("SELECT program,form,reading FROM capability WHERE status='qualified' ORDER BY seq"):
        program, reading = json.loads(row["program"]), json.loads(row["reading"])
        if not FACTS & set(heads(program)):
            method = {"kinds": {n: k for n, k, _ in reading["shape"]}, "gives": pack(U.thaw(json.loads(row["form"])).kind), "program": bare(program)}
            methods.setdefault(json.dumps(method, sort_keys=True), method)
    policy = one("SELECT body FROM policy WHERE status='active' ORDER BY version DESC LIMIT 1")
    # A shared part that holds a fact is known to others by its name and would mean something else without it, so it stays here.
    operations = [dict(r) for r in db.execute("SELECT * FROM operation WHERE status='active'") if bare(json.loads(r["body"])) == json.loads(r["body"])]
    ours = {r[0] for r in db.execute("SELECT name FROM operation")} - {r["name"] for r in operations}
    methods = {k: m for k, m in methods.items() if not ours & set(heads(m["program"]))}
    return {"policy": json.loads(policy) if policy else None, "trust": memo.get("trust"), "hazard": memo.get("hazard"), "field": memo.get("field"),
            "operations": operations,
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
