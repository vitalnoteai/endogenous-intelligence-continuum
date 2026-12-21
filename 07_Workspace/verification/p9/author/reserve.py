"""Custodian preflight. Run once per authorised campaign in a new private directory."""
import gzip
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import author

def reserve(generation, root):
    require = author.require
    where = root / "custody" / str(generation)
    where.mkdir(parents=True, exist_ok=False)
    lock = author.bound(BASE / "author-lock.json", "d8da6602590bacbb4ffff92b79f80dc6c7b7c26cdb6fccd7a330cee987a7030f")
    for name, code in json.loads(lock)["author"].items():
        author.bound(BASE / name, code)
    batch = author.projects(generation)
    first = {author.digest(t["first"]) for t in batch}
    inputs = {author.digest(t["first"]["files"]) for t in batch}
    for previous in range(1,generation):
        old = json.loads(gzip.decompress((where.parent / str(previous) / "projects.json.gz").read_bytes()))
        require(not any(author.digest(t["first"]) in first or author.digest(t["first"]["files"]) in inputs
                        for t in old), "Reused project")
    with (where / "projects.json.gz").open("xb") as out:
        out.write(gzip.compress(author.canon(batch), mtime=0))
    meta = author.commitments(batch)
    meta.update(generation=generation, author_lock=author.sha(lock))
    path = where / ("draw-" + str(generation) + ".json")
    with path.open("xb") as out:
        out.write((json.dumps(meta, indent=2, sort_keys=True) + "\n").encode())
    print(path.name, author.sha(path.read_bytes()))
    print(json.dumps(meta, sort_keys=True))


if __name__ == "__main__":
    reserve(int(sys.argv[1]), BASE)
