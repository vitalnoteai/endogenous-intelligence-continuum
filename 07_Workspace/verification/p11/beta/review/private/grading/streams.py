"""Deterministic replay support. The seed files are opened to the public after scoring."""
import hashlib
import random
import re
from pathlib import Path

from common import load, need


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stream(directory, kind, label):
    directory = Path(directory)
    registration = load(directory/'registration'/'commitments.json')
    seeds = load(directory/'reveal.json')
    revision = load(directory/'freeze.json')['git']
    need(bool(re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}', revision)), 'not a Git identity')
    seed = bytes.fromhex(seeds[kind])
    need(len(seed) == 32 and digest(seed) == registration['seeds'][kind], 'seed opening')
    material = seed + b'\0' + revision.encode('ascii') + b'\0' + label.encode('ascii')
    return random.Random(int(digest(material), 16))
