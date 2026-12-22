"""Give EIC a folder of descriptions it has not seen and write down what came of each.

    python -m eic.foundation.run problems/ results.json [--seconds 300] [--together]

Each file is one JSON description. EIC starts empty for every problem, or keeps what it learned with --together. An
answer is checked here against the original description: its limits and purposes, at its own size and with one more
of each kind, and that nothing the owner wrote was changed except by adding to it.
"""
import argparse
import json
from pathlib import Path
import subprocess
import time

from . import EIC
from .evaluate import evaluate
from .growth import wider
from .recheck import recheck
from .systems import NOBODY, Unfit, dump, load


def untouched(before, after):
    """Whether the owner's records, moves, limits and purposes are all still there, with nothing taken out of them."""
    old_moves = {m.name: m for m in after.moves}
    for m in before.moves:
        n = old_moves.get(m.name)
        if n is None or n.params[:len(m.params)] != m.params or not set(m.by) <= set(n.by) or not set(m.needs) <= set(n.needs) \
                or dict(m.sets) != {k: v for k, v in n.sets if k in dict(m.sets)} or n.copies != m.copies:
            return False
        if not m.open and n != m:
            return False
        extra = {k.split("[")[0] for k, _ in n.sets if k not in dict(m.sets)}
        if extra & {s.name for s in before.stores}:
            return False
    theirs = {s.name for s in before.stores}
    for m in after.moves:                             # a new move may not write in the owner's records
        if m.name not in {x.name for x in before.moves} and {k.split("[")[0] for k, _ in m.sets} & theirs:
            return False
    return after.stores[:len(before.stores)] == before.stores and after.sizes[:len(before.sizes)] == before.sizes \
        and set(before.limits) == set(after.limits) and all(s.held != NOBODY for s in after.stores[len(before.stores):])


def judge(description, answer):
    from dataclasses import replace
    before, after = load(description), load(answer["system"])
    order = lambda s: load(json.loads(json.dumps(dump(s), sort_keys=True)))
    before = order(before)
    kept = replace(after, purposes=before.purposes, keep=())
    looks = [recheck(kept, dict(s)) for s in (kept.sizes, *wider(kept))]
    return dict(untouched=untouched(before, after), holds=all(x["complete"] and not x["broken"] and not x["lost"] for x in looks),
                looks=[{k: x[k] for k in ("sizes", "looked", "broken", "lost", "complete")} for x in looks])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("out")
    p.add_argument("--seconds", type=float, default=300)
    p.add_argument("--effort", type=int, default=2_000_000)
    p.add_argument("--together", action="store_true")
    a = p.parse_args()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip()
    eic, rows = EIC(), []
    for path in sorted(Path(a.folder).glob("*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        eic = eic if a.together else EIC()
        row, began = dict(problem=path.stem), time.monotonic()
        try:
            load(d)
            eic.ask(path.stem, d)
            r = eic.pursue(path.stem, effort=a.effort, seconds=a.seconds, learn=a.together)
            row |= dict(met=r["met"], why=r["why"], effort=r["effort"], question=r["question"])
            if r["met"]:
                design = eic.record.open(path.stem).value("design")
                row |= dict(changes=design["changes"], given_up=design["given_up"], kept=design.get("kept"),
                            check=evaluate(d, r, design["system"], Path(a.out).with_suffix(".ledger.jsonl")))
            else:
                evaluate(d, r, None, Path(a.out).with_suffix(".ledger.jsonl"))
        except Unfit as e:
            row |= dict(met=False, why=f"description refused: {e}")
        except Exception as e:                      # a crash is a result too, and the next problem still gets its turn
            row |= dict(met=False, why=f"crashed: {type(e).__name__}: {e}")
        rows.append(row | dict(seconds=round(time.monotonic() - began, 1)))
        Path(a.out).write_text(json.dumps(dict(commit=commit, together=a.together, seconds=a.seconds, rows=rows), indent=1))
        print(row["problem"], "met" if row["met"] else row["why"], row.get("check", {}).get("holds"), flush=True)


if __name__ == "__main__":
    main()
