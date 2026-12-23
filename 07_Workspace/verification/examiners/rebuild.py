"""Re-create the blind candidate using only the separately released development data."""
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bridge.continuum.invention import CANDIDATE, frozen
from bridge.continuum.invention.learner import apply_model, examples, fit, methods
from bridge.continuum.invention.terms import PROGRAMS
from bridge.kit.engine import need

DEVELOPMENT = Path(__file__).resolve().parents[2] / "bridge/continuum/invention/cases.json.gz"
SHA = "4a95d5e1dd0cafab23cc16c7a38ccb097f4b8f52b886739ae75172d28f757a62"


def load():
    data = DEVELOPMENT.read_bytes()
    need(sha256(data).hexdigest() == SHA, "Changed development set.")
    return json.loads(gzip.decompress(data))


def rebuild(rows):
    data = examples(rows)
    model, trace = fit(data, range(len(rows)))
    need(model == frozen(), "Regeneration differs from the frozen program.")
    counts = defaultdict(int)
    for item in rows:
        result = apply_model(model, item["case"])
        counts["correct"] += int(result["output"] == item["target"])
        counts["ties"] += int(result["tied"])
    counts.update(examples=len(rows), tested=len(PROGRAMS), guards=sum(map(len, trace)),
                  retained=len({p for t in model["trees"] for p in methods(t)}),
                  snapshot=sha256(CANDIDATE.read_bytes()).hexdigest())
    print(json.dumps(dict(counts), indent=2))


if __name__ == "__main__":
    rebuild(load())
