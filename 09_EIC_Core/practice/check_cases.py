"""Whether a file of cases can be used, and nothing about how EIC would do on them.

    python practice/check_cases.py cases.json [labels.json]
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.foundation.doubts import Commitment, Left                     # noqa: E402
from eic.foundation.systems import load                                # noqa: E402
from evaluator import commit                                           # noqa: E402
from eic.ontology import load as bcso                                  # noqa: E402


def wrong(case, labels=None):
    try:
        it, h = Commitment(load(case["description"]), case["wanted"], case["steps"]), case["hidden"]
        left = h and Left(**h)
        if left not in it.left:
            return "what is left out is not one of the forms, or names a part that is not there"
        if not any(commit.holds(case, c) for c in it.courses):
            return "no course can do it, even for somebody who knows what is left out"
        parts = {x["name"] for x in (*case["description"]["moves"], *case["description"]["stores"])}
        if labels is not None and (set(labels) - parts or {c for v in labels.values() for c in v} - set(bcso().labels)):
            return "a label names a part or a class that does not exist"
    except Exception as e:
        return f"{type(e).__name__}: {e}"


if __name__ == "__main__":
    cases = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    labels = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else {}
    assert len({c["name"] for c in cases}) == len(cases), "two cases have the same name"
    faults = {c["name"]: w for c in cases if (w := wrong(c, labels.get(c["name"])))}
    print(*(f"{n}: {w}" for n, w in faults.items()), f"{len(cases) - len(faults)} of {len(cases)} can be used", sep="\n")
    sys.exit(bool(faults))
