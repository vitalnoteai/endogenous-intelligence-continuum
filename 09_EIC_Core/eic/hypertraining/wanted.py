"""Turns public conversations that record what the user wants after every message into lessons about changes of mind.

The first lessons (corrections.py) took any second mention of the same kind of choice for a change. Here a change is
observed: one choice of one request held a value, and after this message it holds another. The statement that is changed is
the one in which the user gave the old value. A message counts only if

    the old value stood in the user's own words, and the new value stands in this message;
    everything it changes goes back to one and the same earlier statement.

A message after which every value stays as it was, or is new, changes nothing. Any other message is left out: there the
record cannot say what the user changed. The format of the lessons is that of corrections.py.

MultiWOZ 2.2 gives the lessons. Schema-Guided Dialogue has the same form of record and is only ever used to test: its
license (CC BY-SA 4.0) asks that what is made from it is shared alike, so nothing trained is made from it.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

from .corrections import ABOUT, FEWEST, MOST, build, tokens

ABOUT |= {"MultiWOZ": dict(name="MultiWOZ 2.2", license="MIT", link="https://github.com/budzianowski/multiwoz/tree/master/data/MultiWOZ_2.2", date="2020",
                           **{"made by": "Budzianowski et al., Cambridge Dialogue Systems Group; 2.2 by Zang et al., Google"}),
          "SGD": dict(name="Schema-Guided Dialogue", license="CC-BY-SA-4.0", link="https://github.com/google-research-datasets/dstc8-schema-guided-dialogue", date="2019",
                      **{"made by": "Rastogi, Zang, Sunkara, Gupta and Khaitan, Google LLC"})}


def plain(text):
    return " ".join(tokens(text))


def states(dialog):
    """One entry for each message of the user: (what was said before it, the message, choice -> the wordings of its value)."""
    before = []
    for t in dialog["turns"]:
        if t["speaker"].upper() != "USER":
            before.append(t["utterance"])
            continue
        yield " ".join(before), t["utterance"], {(f["service"], k): {plain(x) for x in v} for f in t["frames"] for k, v in f["state"]["slot_values"].items()}
        before = []


def changes(dialog):
    """For each message of the user: (earlier exchanges, what was heard, the message, the choices it changes with the number
    of the statement that gave the old value). None in place of the choices where the record cannot say."""
    past, held = [], {}                  # held: choice -> (wordings, number of the statement, whether the user said it there)
    for heard, message, now in states(dialog):
        text, found, clear = f" {plain(message)} ", {}, True
        said = lambda values: any(f" {x} " in text for x in values if x)
        for k, values in now.items():
            if k in held and not held[k][0] & values:
                if held[k][2] and said(values):
                    found[k] = held[k][1]
                else:
                    clear = False
        yield list(past), heard, message, found if clear else None
        for k, values in now.items():
            if k in held and held[k][0] & values:
                held[k] = held[k][0] | values, *held[k][1:]
            else:
                held[k] = values, len(past), said(values)
        past.append([heard, message])


def lessons(dialog, name, only=""):
    for n, (past, heard, message, found) in enumerate(changes(dialog)):
        about = set((found or {}).values())
        low = max(0, n - MOST)
        if n >= FEWEST and found is not None and len(about) <= 1 and all(h >= low for h in about):
            yield dict(id=f"{name}:{dialog['dialogue_id']}:{n}", history=past[low:], heard=heard, message=message), min(about) - low if about else None


def service(dialog):
    """The kind of service of its first change, or the first it is about. Numbers of versions are dropped: Flights_2 is Flights."""
    first = next((k[0] for *_, found in changes(dialog) for k in found or ()), dialog["services"][0] if dialog["services"] else "none")
    return first.split("_")[0].lower()


def read(files, without=()):
    """Conversations of these files, leaving out any that touches a service named in `without`."""
    out = []
    for f in sorted(files):
        for d in json.loads(Path(f).read_text(encoding="utf-8")):
            if not {s.split("_")[0].lower() for s in d["services"]} & set(without):
                out.append(dict(d, conversation_id=d["dialogue_id"]))
    return out


def make(files, name, out, without=(), few=0, **k):
    """few: services with fewer changes than this are counted together as "other", so that each can be left out in turn."""
    dialogs = read(files, without)
    kinds = {d["conversation_id"]: service(d) for d in dialogs}
    count = Counter(kinds[d["conversation_id"]] for d in dialogs for _, answer in lessons(d, name) if answer is not None)
    where = lambda d: kinds[d["conversation_id"]] if count[kinds[d["conversation_id"]]] >= few else "other"
    return build(dialogs, name, out, where=where, lessons=lessons, **k)


if __name__ == "__main__":           # python -m eic.hypertraining.wanted out folder_with_the_multiwoz_files
    import sys
    print(json.dumps(make(Path(sys.argv[2]).glob("*.json"), "MultiWOZ", sys.argv[1], few=200)["counts"]))
    print(*(f"{f} {hashlib.sha256((Path(sys.argv[1]) / f).read_bytes()).hexdigest()}" for f in ("items.jsonl", "answers.jsonl")), sep="\n")
