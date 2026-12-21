"""Run the clean-room rival on all 30 registered P11 projects (60 stages) and score it
against the reviewers' sealed reference answers. Imports nothing from 07_Workspace."""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # python -I does not add the script folder

import json, sys, time, platform
from pathlib import Path
import cleanroom

ROOT = Path(__file__).resolve().parents[2]
P11 = ROOT / "07_Workspace/verification/p11/decisions"
INPUTS = P11 / "beta/transfer/inputs"
KEY = json.loads((P11 / "beta/transfer/blind/references.json").read_text())


def projects():
    for suite in "ABCD":
        initial = json.loads((INPUTS / suite / "initial.json").read_text())
        change = json.loads((INPUTS / suite / "change.json").read_text())
        for i, (p, c) in enumerate(zip(initial, change), 1):
            yield f"{suite}{i:02d}", p, c


def main(out):
    rows, t0 = [], time.perf_counter()
    for pid, p, c in projects():
        for stage, ch in (("initial", None), ("change", c)):
            ref = dict(zip(("feasible", "best", "optimal"), KEY[pid][stage]))
            try:
                ans, rec = cleanroom.solve(p, ch)
                ok = all(ans[k] == ref[k] for k in ("feasible", "best", "optimal"))
                status = "correct" if ok else "wrong"
            except Exception as exc:  # abstention is recorded, never hidden
                ans, rec, status = None, {"error": str(exc)[:200]}, "abstained"
            rows.append(dict(project=pid, stage=stage, status=status, answer=ans, reference={k: ref[k] for k in ("feasible", "best", "optimal")}, receipt=rec))
            print(pid, stage, status, rec.get("seconds"), flush=True)
    summary = dict(stages=len(rows), correct=sum(r["status"] == "correct" for r in rows),
                   wrong=sum(r["status"] == "wrong" for r in rows), abstained=sum(r["status"] == "abstained" for r in rows),
                   projects_complete=sum(all(r["status"] == "correct" for r in rows if r["project"] == pid) for pid in {r["project"] for r in rows}),
                   projects=len({r["project"] for r in rows}), seconds=round(time.perf_counter() - t0, 1),
                   python=platform.python_version(), machine=platform.platform())
    Path(out).write_text(json.dumps(dict(summary=summary, rows=rows), indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "rival_results.json")
