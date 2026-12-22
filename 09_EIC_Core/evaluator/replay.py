"""Credit a kept method only when taking it out loses a result that was judged right, and putting it back brings it again.

The same problems, seeds and limits are run three times: with the method, without it, and with it again. A cost that is saved
shows as success within a tighter limit, so the limits have to be the ones at which the method is said to matter.
"""
from pathlib import Path
import json
import shutil
import sqlite3

from . import arms, compare

WITH, WITHOUT, AGAIN = "with", "without", "with again"


def taken_out(state, claim, out):
    """A copy of a file of learned state in which this claim, and all that rests on it, no longer stands. Returns what was taken out."""
    shutil.copy(state, out)
    db = sqlite3.connect(out)
    try:
        ids = [i for (i,) in db.execute("""
            WITH RECURSIVE down(id) AS (SELECT id FROM claims WHERE name=? AND stands=1 UNION SELECT claim FROM rests JOIN down ON upon=down.id)
            SELECT claims.id FROM claims JOIN down USING(id) WHERE stands=1""", (claim,))]
        if not ids:
            raise ValueError(f"{claim} does not stand in this state")
        db.executemany("UPDATE claims SET stands=0 WHERE id=?", [(i,) for i in ids])
        db.commit()
    finally:
        db.close()
    return ids


def put_back(state, ids, out):
    shutil.copy(state, out)
    db = sqlite3.connect(out)
    try:
        db.executemany("UPDATE claims SET stands=1 WHERE id=?", [(i,) for i in ids])
        db.commit()
    finally:
        db.close()


def kept(state):
    """The methods that stand in a file of learned state, by id."""
    db = sqlite3.connect(state)
    try:
        return [n[5:] for (n,) in db.execute("SELECT DISTINCT name FROM claims WHERE name LIKE 'kept:%' AND stands=1 ORDER BY name")]
    finally:
        db.close()


def three_arms(state, method, folder, pursue, frozen=True):
    """The three arms for one kept method. The state in the third is put together again from the second, and has to equal the first."""
    folder = Path(folder)
    ids = taken_out(state, "kept:" + method, folder / "without.db")
    put_back(folder / "without.db", ids, folder / "again.db")
    if arms.learned(folder / "again.db") != arms.learned(state):
        raise ValueError("what was put back is not what was taken out")
    arm = lambda name, snapshot: dict(arms.read_only(snapshot, **pursue), name=name, frozen=frozen)
    return [arm(WITH, state), arm(WITHOUT, folder / "without.db"), arm(AGAIN, folder / "again.db")]


def credit(folder, method, needed=1):
    """What the method is worth in a comparison that was scored. `needed`: problems of different families that have to depend on it."""
    whole, *_ = compare.declared(folder)
    rows = json.loads((Path(folder) / "verdicts.json").read_text(encoding="utf-8"))
    return credited(rows, whole["critical"], method, needed)


def credited(rows, critical, method, needed=1):
    said, by = f"kept method {method}", {}
    for r in rows:
        by.setdefault((r["family"], r["problem"]), {}).setdefault(r["arm"], []).append(r)
    won = lambda x: all(r["success"] for r in x)
    never = lambda x: not any(r["success"] for r in x)
    used = lambda x: all(said in r["methods"] for r in x)
    depends, harmed, unused = [], [], []
    for (family, i), a in sorted(by.items()):
        here = dict(family=family, problem=i, **{n: f"{sum(r['success'] for r in a[n])} of {len(a[n])}" for n in (WITH, WITHOUT, AGAIN)})
        if won(a[WITH]) and never(a[WITHOUT]) and won(a[AGAIN]):
            (depends if used(a[WITH]) and used(a[AGAIN]) else unused).append(here)
        elif sum(r["success"] for r in a[WITH]) < sum(r["success"] for r in a[WITHOUT]):
            harmed.append(here)
    families = {x["family"] for x in depends}
    good = len(families) >= needed and not harmed
    why = "it was worse with the method on some problem" if harmed else "taking it out lost a right answer and putting it back brought it again" if good else \
        "a right answer was lost without it, but the method was not used in it" if unused else "nothing that was right depended on it"
    return dict(method=method, credited=good, why=why, depends_on_it=depends, harmed=harmed, not_used=unused, problems=len(by), families=len({f for f, _ in by}),
                standing="holds for these problems and limits, and says nothing about others. " + compare.SAME_TEAM)
