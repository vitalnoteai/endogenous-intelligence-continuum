"""Runs a set of requests written by someone else and shows what reading the words and knowing the user each add.

    python practice/understanding/outside.py set.json [out.json]

Each case of the set (a JSON list):
  id         any text
  messages   what the user writes, in order. Later ones may correct or add to the first
  user       optional: a made-up user. `settings` holds permanent settings (id -> value, any of the sixteen profile sections in
             eic/understanding/questions.py, for example role, expert, tools, risk, proof, language). `earlier` holds
             requests from before, each with `message` and `confirmed` (setting -> value, what the user had confirmed).
             Write some users whose settings do not fit the request, or whom the message contradicts. `truth` and
             `needed` then follow the request, so that using a profile blindly costs something
  truth      setting -> value, as the writer meant it. Only settings that a careful person would know from the messages
             and the user. Allowed: kind, outcome, form, receiver, level, use, worst, proof, operator, lasts, events, language,
             deadline (YYYY-MM-DD). The options are in questions.py. receiver and language are free text, compared by the last word
  implied    ids in `truth` that the messages do not say outright
  absent     settings that nobody could know. Claiming one as said or found is counted against EIC
  needed     ids of parts, from NEEDS in eic/understanding/application.py, that the result really needs in its use
  unneeded   ids of parts that would only be in the way
  answers    setting -> value, what the user says if EIC asks for that setting. Anything else is answered with "not sure"
The date is 2026-12-22, a Tuesday. The writer must not see how EIC reads a request, only this file and the two lists.

The same EIC runs four times on every case: `neither` (it sees neither the words nor the user), `settings` (only the
user), `reading` (only the words) and `both`. Two references do not come from EIC: `fixed` is the one list that fits the
other cases of the set best, which only someone who has seen their answers could write, and `by lot`.

Parts are scored twice. `ranked` gives every way the same budget, as many parts as the case needs: the share of them
that is needed, less the share that is in the way. `chosen` lets each way decide how many: twice the needed ones, less
the ones in the way, over all it chose and all that was needed, so every extra part costs.
Facts are compared with always giving the most common answer of the other cases.
"""
from collections import Counter
from datetime import date
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from eic.foundation import EIC  # noqa: E402
from eic.understanding import Mind  # noqa: E402
from eic.understanding.application import NEEDS  # noqa: E402
from eic.understanding.language import disconnected  # noqa: E402
from eic.understanding.store import UNSURE  # noqa: E402

IDS, WAYS = [n.id for n in NEEDS], ("neither", "settings", "reading", "both")
DAY = date(2026, 12, 22)


def same(setting, a, b):
    if setting in ("receiver", "language"):
        return isinstance(a, str) and a.lower().split()[-1] == b.lower().split()[-1]
    return set(map(str, a)) == set(map(str, b)) if isinstance(b, list) and isinstance(a, list) else a == b


def ranked(order, case):
    first = set(order[:len(case["needed"])])
    return (len(first & set(case["needed"])) - len(first & set(case["unneeded"]))) / len(case["needed"]) if case["needed"] else None


def chosen(parts, case):
    parts, whole = set(parts), len(parts) + len(case["needed"])
    return (2 * len(parts & set(case["needed"])) - len(parts & set(case["unneeded"]))) / whole if whole else 1.0


def mind(case, way):
    """EIC as it meets this case, with what this way may see. Returns it and the id of the request."""
    m = Mind(EIC(), EIC().record, "outside", DAY)
    user = case.get("user") or {}
    if way in ("settings", "both"):
        m.setup.base.state(user.get("settings") or {})
        for e in user.get("earlier") or []:
            id = m.hear(e["message"])
            for k, v in e["confirmed"].items():
                m.correct(id, k, v)
    if way in ("neither", "settings"):
        m.readers = []
        return m, m.hear("...")
    id = None
    for text in case["messages"]:
        id = m.hear(text, id)
    return m, id


def run(cases):
    out = []
    for c in cases:
        row = dict(id=c["id"], ranked={}, chosen={}, parts={})
        for way in WAYS:
            m, id = mind(c, way)
            order = m.order(id)
            view = m.view(id)
            row["parts"][way] = [p["id"] for p in view["parts"]]
            row["ranked"][way], row["chosen"][way] = ranked(order, c), chosen(row["parts"][way], c)
            if way in ("reading", "both"):
                got = {e["id"]: e for e in view["understood"]}
                row["facts " + way] = {k: "right" if k in got and same(k, got[k]["value"], x) else "wrong" if k in got else "silent" for k, x in c["truth"].items()}
        said = set(c["truth"]) - set(c.get("implied") or ())
        row["made up"] = [k for k in c["absent"] if k in got and got[k]["how"] in ("stated", "found")]
        row["asked"] = asked = view["question"]["setting"] if view["question"] else None
        row["asked what was said"] = asked in said
        if asked:
            m.answer(id, c["answers"].get(asked, UNSURE))
        row["ranked"]["both, one question"] = ranked(m.order(id), c)
        row["chosen"]["both, one question"] = chosen([p["id"] for p in m.view(id)["parts"]], c)
        others = [o for o in cases if o is not c]
        worth = Counter()
        for o in others:
            worth.update(o["needed"])
            worth.subtract(o["unneeded"])
        fixed = sorted(IDS, key=lambda n: (-worth[n], n))
        many = max(range(len(IDS)), key=lambda k: sum(chosen(fixed[:k], o) for o in others))
        row["ranked"]["fixed"], row["chosen"]["fixed"] = ranked(fixed, c), chosen(fixed[:many], c)
        row["ranked"]["by lot"] = (len(c["needed"]) - len(c["unneeded"])) / len(IDS) if c["needed"] else None
        usual = {k: Counter(json.dumps(o["truth"][k]) for o in others if k in o["truth"]).most_common(1) for k in c["truth"]}
        row["facts most common"] = {k: "right" if u and same(k, json.loads(u[0][0]), c["truth"][k]) else "wrong" for k, u in usual.items()}
        out.append(row)

    def mean(kind, way):
        found = [r[kind][way] for r in out if r[kind].get(way) is not None]
        return round(sum(found) / max(1, len(found)), 3)

    def gap(kind, a, b):
        """How much better a is than b, with the range that holds 95 of 100 redraws of the cases."""
        d, rng = [r[kind][a] - r[kind][b] for r in out if r[kind].get(a) is not None], random.Random(1)
        means = sorted(sum(rng.choices(d, k=len(d))) / len(d) for _ in range(2000))
        return [round(sum(d) / len(d), 3), round(means[50], 3), round(means[1949], 3)]

    facts = {}
    for name in ("facts reading", "facts both", "facts most common"):
        for part, inside in (("said", False), ("implied", True)):
            facts[f"{name[6:]}, {part}"] = dict(Counter(v for r, c in zip(out, cases) for k, v in r[name].items() if (k in (c.get("implied") or ())) == inside))
    by = {}
    for r in out:
        for k, v in r["facts both"].items():
            by.setdefault(k, Counter())[v] += 1
    pairs = (("both", "neither"), ("reading", "neither"), ("settings", "neither"), ("both", "reading"), ("both", "fixed"), ("both, one question", "fixed"))
    return dict(cases=len(out), facts=facts, settings={k: dict(v) for k, v in by.items()}, made_up=sum(len(r["made up"]) for r in out),
                could_be_made_up=sum(len(c["absent"]) for c in cases), questions=sum(bool(r["asked"]) for r in out),
                asked_what_was_said=sum(r["asked what was said"] for r in out),
                ranked={w: mean("ranked", w) for w in (*WAYS, "both, one question", "fixed", "by lot")},
                chosen={w: mean("chosen", w) for w in (*WAYS, "both, one question", "fixed")},
                gaps={k: {f"{a} over {b}": gap(k, a, b) for a, b in pairs} for k in ("ranked", "chosen")},
                different_lists=len({tuple(sorted(r["parts"]["both"])) for r in out}), details=out)


if __name__ == "__main__":
    with disconnected():
        result = run(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "details"}, indent=1))
