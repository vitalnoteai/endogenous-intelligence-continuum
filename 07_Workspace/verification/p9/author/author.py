"""Replay the blinded, precommitted written projects for one retired campaign."""
import argparse
import csv
import gzip
import hashlib
import importlib.util
import io
import json
import random
import re
from datetime import date
from pathlib import Path

HOME = Path(__file__).resolve().parent
LOCK = "0c9351c1b3c38e37337d5b5f534749c80e0ba1c152b0725e825e4e40a21b1323"
MAKERS = {
    "acd": "a645e28d3fef71edab4c1440a047f5c5c57863434c256e21960256e58703d1cb",
    "be": "8feba3de74ba48c58699ee21e0afcd3c6655683a8819ed9264fcb411b4594c56",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(obj):
    return sha(canon(obj))


def require(condition, what):
    if not condition:
        raise ValueError(what)


def bound(path, commitment):
    data = path.read_bytes()
    require(sha(data) == commitment, "Mismatched author commitment " + path.name)
    return data


def module(name):
    path = HOME / ("author_" + name + ".py")
    bound(path, MAKERS[name])
    spec = importlib.util.spec_from_file_location("private_author_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def seed(family, g):
    roster = json.loads(bound(HOME / "seed-lock.json", LOCK))
    name = f"{family}-{g}.hex"
    key = bound(HOME / "seeds" / name, roster[name])
    require(re.fullmatch(rb"[0-9a-f]{64}\n", key), "Seed format")
    return bytes.fromhex(key.decode())


def rank(body):
    p, d, *_ = body.splitlines()
    require(p.startswith("Priority: ") and d.startswith("Date: "), "Document headers")
    return int(p.split()[-1]), date.fromisoformat(d.split()[-1])


def inspect(row):
    require(set(row) == {"family", "group", "first", "later", "rule"}, "Private schema")
    first, later = row["first"], row["later"]
    require(set(first) == {"goal", "files"} and set(later) == {"change", "added"}, "Transport")
    require(first["goal"].strip() and later["change"].strip() and len(row["rule"]) == 2, "Brief")
    merged = {**first["files"], **later["added"]}
    for role, files in zip(row["rule"], (first["files"], merged), strict=True):
        require(rank(files[role["authority"]]) > rank(files[role["loser"]]), "Priority")
        require(len(files) <= 24 and sum(len(s.encode()) for s in files.values()) <= 96 * 1024, "Size")
        require(all(re.fullmatch(r"[a-z][a-z0-9_]*\.(csv|md|txt|spec|dot)", n) for n in files), "Files")
        require(role["name"] not in files and role["name"] in first["goal"], "Output")
        tables = {n for n in files if n.endswith(".csv")}
        require(len(tables) == 2 and tables == set(role["tables"]), "Table coverage")
        ids, fields = None, set()
        for name in sorted(tables):
            header, *rows = csv.reader(io.StringIO(files[name], newline=""))
            require(1 < len(header) <= 32 and 1 < len(rows) <= 80, "Table bounds")
            require(len(set(header)) == len(header) and header[0] == "id", "Keys")
            require(all(len(r) == len(header) for r in rows), "Column presence")
            have = {r[0] for r in rows}
            require(len(have) == len(rows) and (ids is None or ids == have), "Join")
            ids = have
            fields.update(header)
        require(len(fields) <= 32, "Width")
        if "diagram" in role:
            for line in files[role["diagram"]].splitlines():
                a, b = line.split(" -> ")
                require(a != b and a in ids and b in ids, "Arrow")


def draw(seeds):
    """One independent substream per project, plus a separate Fisher-Yates permutation."""
    modules = {f: module(k) for k in MAKERS for f in k.upper()}
    batch = []
    for f in "ABCDE":
        for i in range(128):
            raw = seeds[f] + b"/project/" + str(i).encode()
            rng = random.Random(int(sha(raw), 16))
            t = modules[f].make(f, i, rng)
            require(t["family"] == f and t["group"] == i, "Lineage")
            inspect(t)
            batch.append(t)
    require(len({digest(t["first"]) for t in batch}) == 640, "Duplicate initial packet")
    require(len({digest(t["first"]["files"]) for t in batch}) == 640, "Duplicate input collection")
    random.Random(int.from_bytes(seeds["order"], "big")).shuffle(batch)
    return batch


def projects(generation=1):
    require(type(generation) is int and 1 <= generation <= 3, "Campaign number")
    return draw({f: seed(f, generation) for f in (*"ABCDE", "order")})


def commitments(batch):
    return dict(projects=digest(batch), first=digest([t["first"] for t in batch]),
                later=digest([t["later"] for t in batch]), count=len(batch))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--generation", type=int, default=1)
    p.add_argument("--out", type=Path, help="New private projects.json.gz for grading")
    args = p.parse_args()
    rows = projects(args.generation)
    if args.out:
        with args.out.open("xb") as out:
            out.write(gzip.compress(canon(rows), mtime=0))
    print(json.dumps(commitments(rows), sort_keys=True))
