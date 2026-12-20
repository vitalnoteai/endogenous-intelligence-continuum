"""Regenerate the P7 AST payload and verify independent worker wire and meter receipts."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import read, encode, predict, library
from p4_interpreter import require, programs


IMAGE = "python@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b"
def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(tree):
    return encode(tree)[:-1]


def digest(tree):
    return sha(canonical(tree))


def kernel(root):
    path = root/"bridge"/"continuum"
    sequence = ["import json,hashlib,sys,resource,os", "from functools import lru_cache",
                "from math import isfinite", "from pathlib import Path"]
    for name, included in [
        ("../kit/engine", {"js", "digest", "need"}),
        ("language/induction", {"LABELS", "encode"}),
        ("investigation", {"design", "investigate"}),
        ("representations", None), ("gaps", None), ("procedures", None),
        ("construction", None), ("diagnosis", None), ("generations", None)]:
        nodes = ast.parse((path/(name+".py")).read_bytes()).body
        for node in nodes:
            if isinstance(node, ast.ImportFrom) and node.level:
                continue
            key = node.targets[0].id if isinstance(node, ast.Assign) else getattr(node, "name", None)
            if included is None or key in included:
                sequence.append(ast.unparse(node))
    return "\n".join(sequence)


def worker(m, code, entry, batch, answers):
    require(m["stage"] == entry and m["image"] == IMAGE and m["kernel"] == sha(code.encode()), "runtime")
    require(m["network"] == ["lo"] and m["uid"] == 65534 and m["cores"] == "100000 100000"
            and m["memory"] == 384*1024**2, "worker isolation declarations")
    require(0 < m["rss_kib"] <= 384*1024 and 0 < m["cpu_us"] <= 120_000_000
            and 0 < m["host_us"] <= 150_000_000, "meter limit")
    frame = canonical(dict(entry=entry, code=code, jobs=batch))
    require(len(frame) == m["sent"] <= 32_000_000 and sha(frame) == m["wire"], "input wire mismatch")
    metered = {k:m[k] for k in ("cpu_us","rss_kib","uid","cores","memory","network")}
    response = encode(dict(data=answers, meter=metered))
    require(len(response) == m["received"] <= 64_000_000 and m["response"] == digest(answers),
            "worker response mismatch")


