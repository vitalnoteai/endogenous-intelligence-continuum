"""Score the frozen EIC entrant and the clean-room rival against outside-published counts."""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))  # python -I does not add the script folder

import json, platform, subprocess, sys
from pathlib import Path
import projects

HERE = Path(__file__).resolve().parent
LIMIT = 300
ARMS = ("eic", "eic_engineer_assisted", "rival")  # only "eic" is EIC's own result


def run(arm, name):
    try:
        p = subprocess.run([sys.executable, "-I", str(HERE / "arm.py"), arm, name], capture_output=True, text=True, timeout=LIMIT)
        return json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else dict(status="failed", reason=p.stderr[-300:])
    except subprocess.TimeoutExpired:
        return dict(status="timeout", seconds=LIMIT)


rows = []
for name, project, published, source in projects.CASES:
    row = dict(case=name, published=published, source=source)
    for arm in ARMS:
        r = run(arm, name)
        a = r.get("answer")
        r["feasible_matches_published"] = bool(a) and a["feasible"] == published
        row[arm] = r
    e, v = row["eic_engineer_assisted"].get("answer"), row["rival"].get("answer")
    row["programs_agree_on_best_and_optimal"] = (bool(e) and bool(v) and e["best"] == v["best"] and e["optimal"] == v["optimal"]) if (e and v) else None
    rows.append(row)
    print(name, published, {k: (row[k]["status"], row[k].get("answer", {}) and row[k]["answer"]["feasible"], row[k]["seconds"]) for k in ARMS}, flush=True)

summary = {arm: dict(matched=sum(r[arm]["feasible_matches_published"] for r in rows),
                     wrong=sum(r[arm]["status"] == "answered" and not r[arm]["feasible_matches_published"] for r in rows),
                     declined=sum(r[arm]["status"] != "answered" for r in rows)) for arm in ARMS}
summary.update(cases=len(rows), agree_best_optimal=sum(r["programs_agree_on_best_and_optimal"] is True for r in rows),
               disagree_best_optimal=sum(r["programs_agree_on_best_and_optimal"] is False for r in rows),
               python=platform.python_version(), machine=platform.platform(), limit_seconds=LIMIT)
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "outside_results.json")
Path(out).write_text(json.dumps(dict(summary=summary, rows=rows), indent=1) + "\n")
print(json.dumps(summary, indent=1))
