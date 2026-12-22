"""The evaluator: a process of its own that judges finished answers for the owner.

    python -m eic.foundation.evaluate request.json answer.json ledger.jsonl

It gets the request as the owner wrote it and the answer, and nothing else of EIC's: not the record, not the search, not
what EIC says about its own checks. It looks at every situation with code that shares nothing with the engine the
search runs on, and then at random situations with two more of each kind, a size EIC never checks. The verdict goes into
the owner's ledger, where each line carries the mark of the line before, so a changed line shows. No part of EIC reads
the ledger, and nothing here writes to EIC's record, so the search can neither learn from a verdict nor bend it.

Shared with the rest: how a description is read (`systems.load`). A fault there would mislead both.
"""
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys

FIRST, WALKS, LONG = "0" * 64, 40, 60
HOME = Path(__file__).resolve().parents[2]


def verdict(request, answer):
    """What the evaluator finds. Runs inside its own process."""
    from dataclasses import replace

    from .recheck import _fill, _next, _read, _value, _walk
    from .run import judge
    from .systems import Unfit, load
    if not answer.get("met"):
        return dict(judged="no answer was given", proven_claim=bool(answer.get("proven")),
                    note="a claim that nothing can work is not judged here" if answer.get("proven") else "")
    try:
        load(answer["system"])
    except (Unfit, KeyError, TypeError) as e:
        return dict(judged="does not hold", why=f"the answer cannot be read: {e}")
    seen = judge(request, dict(system=answer["system"]))
    system = replace(load(answer["system"]), limits=load(request).limits)
    larger = {k: n + (0 if k in system.made or k in system.exact else 2) for k, n in system.sizes}
    rng, broken, looked = random.Random(json.dumps(request, sort_keys=True)), set(), 0
    for _ in range(WALKS):
        state = next(_walk(system, larger))
        for _ in range(LONG):
            looked += 1
            broken |= {x.name for x in system.limits if not all(_value(_read(x.holds), a, state) for a in _fill(x.params, larger))}
            there = list(_next(system, larger, state))
            if broken or not there:
                break
            state = rng.choice(there)
    good = seen["untouched"] and seen["holds"]
    return dict(judged="holds" if good else "does not hold", **seen, larger=dict(sizes=larger, situations=looked, broken=sorted(broken)))


class Ledger:
    """The owner's list of verdicts. Only ever added to."""

    def __init__(self, path):
        self.path = Path(path)

    def lines(self):
        return [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines()] if self.path.exists() else []

    def add(self, what):
        lines = self.lines()
        line = dict(what, before=lines[-1]["mark"] if lines else FIRST)
        line["mark"] = _mark(line)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
        return line

    def whole(self):
        """Whether no line was changed, moved or taken out since it was written. A cut at the end cannot be seen from here."""
        before = FIRST
        for line in self.lines():
            if line["before"] != before or line["mark"] != _mark({k: v for k, v in line.items() if k != "mark"}):
                return False
            before = line["mark"]
        return True


def _mark(line):
    return hashlib.sha256(json.dumps(line, sort_keys=True).encode()).hexdigest()


def evaluate(request, result, design, ledger, seconds=120):
    """For the owner: have an answer judged in a separate process and written down. EIC itself never calls this."""
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        asked, given = Path(folder) / "request.json", Path(folder) / "answer.json"
        asked.write_text(json.dumps(request), encoding="utf-8")
        question = result.get("question") or {}
        given.write_text(json.dumps(dict(met=result["met"], proven=question.get("proven", False), system=design)), encoding="utf-8")
        ran = subprocess.run([sys.executable, "-m", "eic.foundation.evaluate", str(asked), str(given), str(Path(ledger).resolve())],
                             cwd=HOME, capture_output=True, text=True, timeout=seconds)
    if ran.returncode:
        return dict(judged="the evaluator failed", error=ran.stderr[-400:])
    return json.loads(ran.stdout)


def main():
    asked, given, ledger = sys.argv[1:4]
    request, answer = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (asked, given))
    found = verdict(request, answer)
    print(json.dumps(Ledger(ledger).add(dict(request=_mark(request), answer=_mark(answer), **found))))


if __name__ == "__main__":
    main()
