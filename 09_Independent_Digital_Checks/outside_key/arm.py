"""Solve one outside-keyed project with one arm, print a JSON line. Run in a fresh process per case."""
import json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import projects

arm, name = sys.argv[1], sys.argv[2]
case = {c[0]: c for c in projects.CASES}[name]
t0 = time.perf_counter()
try:
    if arm in ("eic", "eic_engineer_assisted"):
        sys.path.insert(0, str(ROOT / "07_Workspace"))
        rules = json.loads((ROOT / "07_Workspace/verification/p11/decisions/validate.json").read_text())["active"]
        if arm == "eic":  # EIC as it stands: the frozen P11 entrant: dense planner with the capacity repair
            from bridge.continuum.finite.sparse import Adaptive as Engine
        else:  # engineer-assisted: adds the engineer-written all-different frontier; not EIC's own result
            from bridge.continuum.finite.frontier import Structured as Engine
        answer, _ = Engine(rules).solve(case[1])
    else:
        sys.path.insert(0, str(HERE.parent / "p11_rival"))
        import cleanroom
        answer, _ = cleanroom.solve(case[1], time_limit=240)
    out = dict(status="answered", answer=answer)
except Exception as exc:
    out = dict(status="abstained", reason=f"{type(exc).__name__}: {str(exc)[:160]}")
out["seconds"] = round(time.perf_counter() - t0, 3)
print(json.dumps(out))
