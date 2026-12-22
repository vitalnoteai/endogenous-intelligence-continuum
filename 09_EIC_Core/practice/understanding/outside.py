"""Runs a set of requests written by someone else, with the mechanism and without it, at the same number of parts and questions.

    python practice/understanding/outside.py set.json [out.json]

Each case of the set (a JSON list):
  id         any text
  messages   what the user writes, in order. Later ones may correct or add to the first
  truth      setting -> value, as the writer meant it. Only settings that a careful person would know from the messages.
             Allowed: kind, outcome, form, receiver, level, use, worst, proof, operator, lasts, events, deadline (YYYY-MM-DD).
             The options of each are in eic/understanding/questions.py. receiver is free text, compared by its last word
  absent     settings that nobody could know from the messages. Claiming one as said or found is counted against EIC
  needed     ids of parts, from NEEDS in eic/understanding/application.py, that the result really needs in its use
  unneeded   ids of parts that would only be in the way. Parts in neither list are not counted
  answers    setting -> value, what the user says if EIC asks for that setting. Anything else is answered with "not sure"
The date is 2026-12-22, a Tuesday. The writer must not see how EIC reads a request, only this file and the two lists.

Three ways are compared on `needed`, each naming the same number of parts for a case:
  with       the parts this mechanism chooses, without a question and after at most one
  same       the parts most often needed in the other cases of the set, for every request alike. A hard one to beat, since
             it is allowed to learn from the set itself
  by lot     the average of parts drawn by lot
"""
from collections import Counter
from datetime import date
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from eic.foundation import EIC  # noqa: E402
from eic.understanding import Mind  # noqa: E402
from eic.understanding.application import NEEDS  # noqa: E402
from eic.understanding.language import disconnected  # noqa: E402
from eic.understanding.store import UNSURE  # noqa: E402


def same(setting, a, b):
    if setting == "receiver":
        return isinstance(a, str) and a.lower().split()[-1] == b.lower().split()[-1]
    return set(map(str, a)) == set(map(str, b)) if isinstance(b, list) and isinstance(a, list) else a == b


def worth(parts, case):
    """Needed parts found, less the ones that are only in the way, as a share of what was needed."""
    if not case["needed"]:
        return 0.0
    return (len(set(parts) & set(case["needed"])) - len(set(parts) & set(case["unneeded"]))) / len(case["needed"])


def run(cases):
    out, ids = [], [n.id for n in NEEDS]
    for c in cases:
        mind = Mind(EIC(), EIC().record, "outside", date(2026, 12, 22))
        for i, m in enumerate(c["messages"]):
            id = mind.hear(m) if not i else mind.hear(m, id)
        v = mind.view(id)
        got = {e["id"]: e for e in v["understood"]}
        first = [p["id"] for p in v["parts"]]
        asked = v["question"]["setting"] if v["question"] else None
        if asked:
            mind.answer(id, c["answers"].get(asked, UNSURE))
        after = [p["id"] for p in mind.view(id)["parts"]]
        others = Counter(n for o in cases if o is not c for n in o["needed"])
        usual = sorted(ids, key=lambda n: (-others[n], n))
        lot = (len(c["needed"]) - len(c["unneeded"])) / len(ids) / max(1, len(c["needed"]))
        out.append(dict(id=c["id"], right={k: k in got and same(k, got[k]["value"], x) for k, x in c["truth"].items()},
                        wrong=sorted(k for k, x in c["truth"].items() if k in got and not same(k, got[k]["value"], x)),
                        made_up=[k for k in c["absent"] if k in got and got[k]["how"] in ("stated", "found")], asked=asked, answered=asked in c["answers"],
                        parts=first, parts_after=after, **{"with": worth(first, c), "with, one question": worth(after, c),
                                                          "same": worth(usual[:len(first)], c), "same, as many as after": worth(usual[:len(after)], c),
                                                          "by lot": lot * len(first)}))
    mean = lambda k: round(sum(r[k] for r in out) / len(out), 3)
    truth = [x for r in out for x in r["right"].values()]
    return dict(cases=len(out), settings_right=round(sum(truth) / max(1, len(truth)), 3), settings_wrong=sum(len(r["wrong"]) for r in out), settings=len(truth),
                made_up=sum(len(r["made_up"]) for r in out), questions=sum(bool(r["asked"]) for r in out), questions_with_an_answer=sum(r["answered"] for r in out),
                worth={k: mean(k) for k in ("with", "with, one question", "same", "same, as many as after", "by lot")}, details=out)


if __name__ == "__main__":
    with disconnected():
        result = run(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "details"}, indent=1))
