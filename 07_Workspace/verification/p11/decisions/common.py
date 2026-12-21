"""Storage for one-shot, immutable submissions and training records."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2]
sys.path.insert(0,str(WORK))
from verification.p11.sessions import unique


def read(path):
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj,ensure_ascii=True,allow_nan=False,separators=(",",":"))+"\n").encode()


def seal(path,obj):
    with Path(path).open("xb") as file:
        file.write(encode(obj))


def need(condition,description):
    if not condition:
        raise ValueError(description)
