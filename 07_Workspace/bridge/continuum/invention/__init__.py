"""Portable anonymous prediction interface. Never reads a target, project, or history of other cases."""
from hashlib import sha256
import json
from pathlib import Path

from ...kit.engine import need
from .learner import apply_model

CANDIDATE = Path(__file__).with_name("candidate.json")
FINGERPRINT = "27421a612660a6debfca875cb83d0cc72edf518186ea1a110a6f5479069fbf95"


def frozen():
    raw = CANDIDATE.read_bytes()
    need(sha256(raw).hexdigest() == FINGERPRINT, "Unrecognized candidate snapshot.")
    return json.loads(raw)


def predict_many(cases):
    candidate = frozen()
    return [apply_model(candidate, case)["output"] for case in cases]
