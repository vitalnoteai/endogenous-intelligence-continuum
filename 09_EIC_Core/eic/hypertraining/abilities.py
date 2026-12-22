"""Lets EIC practise finding out rules from examples, and shows on other problems whether what it kept helps.

Practice is EIC's own: it is given cases (`EIC.want`), makes a procedure or fails, and keeps what it made as an ability
that later ones may be built from. Nothing is taught. The test compares EIC with what it kept and without, on problems
it never had, with the same effort for each problem, and `right` checks the procedures on cases EIC was not shown.

    after       what EIC kept from practice can be used, nothing new is kept between problems
    before      the same EIC with nothing kept
"""
from collections import namedtuple
import json
from pathlib import Path
import sys

CORE = Path(__file__).resolve().parents[2]
Tried = namedtuple("Tried", "id text effort why")


def lines(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x]


def attempt(eic, task, effort, seconds, mode):
    cases = [(i, o) for i, o in task["cases"]]
    id = f"{mode}:{task['id']}:{eic.own.rev}"
    eic.want(id, "result", {a: "input " + a for a in cases[0][0]}, cases, "public problem")
    r = eic.reach(id, "able:result", effort=effort, seconds=seconds, mode=mode)
    return Tried(task["id"], r["value"]["text"] if r["met"] else None, r["effort"], "" if r["met"] else (r["question"] or {}).get("says", r["why"]))


def practise(eic, tasks, effort, seconds, rounds=1):
    """Every problem in turn; the ones that failed come again, since something kept meanwhile may have opened them."""
    ledger, left = [], list(tasks)
    for n in range(rounds):
        failed = []
        for t in left:
            got = attempt(eic, t, effort, seconds, "candidate")
            ledger.append(dict(round=n + 1, **got._asdict()))
            if got.text is None:
                failed.append(t)
        if len(failed) == len(left):
            break
        left = failed
    return ledger


def kept(eic):
    """What EIC made and still stands, as plain data."""
    from ..foundation.skills import Maker
    return Maker(eic.own).kept()


def given(eic, skills):
    """An EIC that has these abilities, for a test. They keep the names they were made under."""
    from ..foundation.skills import SKILL
    for name, k in skills.items():
        eic.own.learn(SKILL + name, k, "simulated", "EIC", [SKILL + u for u in k.get("built_on") or ()])
    return eic


def right(text, skills, cases):
    """Whether a procedure gives the right result on every one of these cases. One wrong or broken answer is a failure."""
    from ..foundation.procedure import compiled, runner
    if text is None:
        return False
    try:
        f = runner(text, sorted(cases[0][0]), compiled(skills))
        return all(type(f(**i)) is type(o) and f(**i) == o for i, o in cases)
    except (OverflowError, TypeError, IndexError, KeyError, ZeroDivisionError):
        return False
