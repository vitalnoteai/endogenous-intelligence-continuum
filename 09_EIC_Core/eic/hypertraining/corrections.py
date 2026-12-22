"""Turns public conversations (Taskmaster) into lessons about people changing their minds.

A lesson is what was said so far and the message that came next. The answer, which earlier exchange that message changes
or none, is written to a file of its own that only the judge reads. A learner gets plain text: no labels, no scenario names.

"Changes" means that the message takes up a choice again that the user had already spoken about, and says it otherwise: a new
value, a more exact one, or another option. Which earlier exchange that was is what has to be found.

What the answer rests on: people marked which words of a conversation name which choice (a size, a time, a place). When
the user names a choice again with other words, the exchange where it last stood is the one being changed. That is a
reading of their marks by a rule, not a person's judgement of each case, and `review` draws a sample for checking it.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re

ABOUT = {"TM-1": dict(name="Taskmaster-1", license="CC-BY-4.0", link="https://github.com/google-research-datasets/Taskmaster/tree/master/TM-1-2019",
                      **{"made by": "Byrne, Krishnamoorthi, Sankar, Neelakantan, Dubey, Kim and Cedilnik, Google LLC"}, date="2019"),
         "TM-2": dict(name="Taskmaster-2", license="CC-BY-4.0", link="https://github.com/google-research-datasets/Taskmaster/tree/master/TM-2-2020",
                      **{"made by": "Google LLC, the Taskmaster authors"}, date="2020")}
SMALL = set("a an the and or of for to at in on my i it is that this please with me be would like want".split())
LOOSE = re.compile(r"customer|preference|reason|describes|other|detail|amenity|^(\w+)\.\1$")     # not one choice with one value: names spelled out, wishes, remarks
FEWEST, MOST = 2, 12             # earlier exchanges a lesson must have, and how many of the latest it keeps


def tokens(text):
    return re.findall(r"[^\W\d_]+|\d+", text.lower())


def exchanges(turns):
    """Turns joined into exchanges: what the assistant said, then what the user answered."""
    out, said = [], []
    for i, u in enumerate(turns):
        if u["speaker"].upper().startswith("USER"):
            if out and not said:                 # the user went on speaking: one exchange
                out[-1][1].append(u["text"])
                out[-1][2].append(i)
            else:
                out.append([said, [u["text"]], [i]])
                said = []
        else:
            said.append(u["text"])
    return [dict(before=" ".join(a), said=" ".join(b), turns=t) for a, b, t in out]


def marks(turn):
    """choice -> the words that name it in this turn. A choice named twice in one turn is a list, not a change."""
    seen = {}
    for g in turn.get("segments", ()):
        for a in g["annotations"]:
            if not a["name"].endswith(".reject"):
                seen.setdefault(re.sub(r"\.(accept|reject)$", "", a["name"]), []).append(g["text"])
    return {k: v[0] for k, v in seen.items() if len(v) == 1 and "." in k and not LOOSE.search(k)}


def other(a, b):
    """Whether two wordings name different things: they share no word that carries meaning, in letters or digits."""
    a, b = set(tokens(a)) - SMALL, set(tokens(b)) - SMALL
    return bool(a and b) and not a & b


def lessons(dialog, name, only=""):
    """only: the beginning of the labels that count, where others name offers instead of what the user wants."""
    turns = dialog["utterances"]
    ex, held = exchanges(turns), {}
    for n, e in enumerate(ex):
        now = {}
        for i in e["turns"]:
            now.update({k: v for k, v in marks(turns[i]).items() if k.startswith(only or '')})
        hit = sorted({held[k][1] for k, v in now.items() if k in held and other(held[k][0], v)})
        same = any(k in held and not other(held[k][0], v) for k, v in now.items())
        low = max(0, n - MOST)
        if n >= FEWEST and len(hit) <= 1 and (hit or not same) and all(h >= low for h in hit):
            yield (dict(id=f"{name}:{dialog['conversation_id']}:{n}", history=[[x["before"], x["said"]] for x in ex[low:n]], heard=e["before"], message=e["said"]),
                   hit[0] - low if hit else None)
        for k, v in now.items():                  # only what the user said themselves can be changed by them
            held[k] = v, n


def service(dialog):
    x = (dialog.get("instruction_id") or dialog.get("vertical") or "").lower()
    return next((s for s in ("pizza", "hotel") if s in x), None) or re.sub(r"-?(ordering|table|tickets?|finder|appt|\d)", "", x).strip("-") or x


def build(dialogs, name, out, plain=1.0, seed=0, where=service, only="", most=None, lessons=lessons):
    """Writes items.jsonl (what a learner may see), answers.jsonl (for the judge) and source.json. plain: how many
    messages that change nothing are kept for each one that does. most: no more changes than this, drawn by lot. lessons: how a conversation is read."""
    out, rng, rows = Path(out), random.Random(seed), []
    for d in dialogs:
        rows += [(where(d), d["conversation_id"], item, answer) for item, answer in lessons(d, name, only)]
    change = [r for r in rows if r[3] is not None]
    if most and len(change) > most:
        change = rng.sample(change, most)
    rest = [r for r in rows if r[3] is None]
    rows = change + rng.sample(rest, min(len(rest), int(plain * len(change))))
    rng.shuffle(rows)
    out.mkdir(parents=True, exist_ok=False)
    hidden = {id: hashlib.sha256(f"{seed}:{id}".encode()).hexdigest()[:16] for *_, item, _ in rows for id in [item["id"]]}
    write = lambda file, lines: (out / file).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines), encoding="utf-8", newline="\n")
    write("items.jsonl", [dict(item, id=hidden[item["id"]]) for *_, item, _ in rows])
    write("answers.jsonl", [dict(id=hidden[item["id"]], answer=a, service=s, conversation=c, origin=item["id"]) for s, c, item, a in rows])
    about = dict(ABOUT[name], changed="exchanges joined, marks removed, items sampled", by="person",
                 counts=dict(items=len(rows), changes=len(change), services=dict(Counter(r[0] for r in rows)), changes_by_service=dict(Counter(r[0] for r in change))))
    (out / "source.json").write_text(json.dumps(about, indent=1) + "\n", encoding="utf-8")
    return about


def review(folder, n=40, seed=1):
    """A sample with the answers, for a person to say whether the rule read the marks rightly."""
    folder, rng = Path(folder), random.Random(seed)
    items = {r["id"]: r for r in map(json.loads, (folder / "items.jsonl").read_text(encoding="utf-8").splitlines())}
    answers = [json.loads(x) for x in (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
    return [(items[a["id"]], a) for a in rng.sample(answers, n)]


if __name__ == "__main__":           # python -m eic.hypertraining.corrections out woz-dialogs.json self-dialogs.json
    import sys
    talks = [d for f in sys.argv[2:] for d in json.loads(Path(f).read_text(encoding="utf-8"))]
    print(json.dumps(build(talks, "TM-1", sys.argv[1])["counts"]))
    print(*(f"{f} {hashlib.sha256((Path(sys.argv[1]) / f).read_bytes()).hexdigest()}" for f in ("items.jsonl", "answers.jsonl")), sep="\n")
