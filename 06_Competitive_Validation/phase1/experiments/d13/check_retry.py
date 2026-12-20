"""Run the separate exploratory retry protocol and retain the first solver status."""
import argparse
import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    dest = parser.parse_args().output
    protocol_file = run.HERE / "retry_protocol.json"
    protocol = json.loads(protocol_file.read_text())
    dest.mkdir(parents=True, exist_ok=False)
    c, kw = run.case_lp()
    peak = run.capacity(c, kw)["scipy_highs_factor"]
    start = datetime.now(timezone.utc).isoformat()
    rows = []
    for overload in protocol["overload_factors"]:
        factors = [peak * f for f in (protocol["starting_fraction_of_static_peak"], overload,
                                      protocol["recovery_fraction_of_static_peak"])]
        for arm in ["d13_reset", "glpk_native_reoptimization"]:
            observations = run.run_profile(arm, c, kw, factors)
            for row in observations:
                rows.append(dict(overload=overload, step=row["step"], arm=arm, load_factor=row["load_factor"],
                                 first_status=row["status"], status=row["status"], retries=0,
                                 iterations=row["simplex_iterations"], objective=row["objective"],
                                 max_primal=None if row["objective"] is None else
                                 max(row["max_eq"], row["max_ub"], row["max_bound"])))
        solver = run.NativeHighs()
        for step, factor in enumerate(factors):
            step_kw = dict(kw, b_eq=factor * kw["b_eq"])
            first, x, iterations = solver.solve(c, step_kw)
            status = first
            native_infeasible = str(run.highspy.HighsModelStatus.kInfeasible)
            retry = first not in {"optimal", native_infeasible}
            if retry:
                run.require_ok(solver.adapter.solver.clearSolver(), "clearSolver")
                status, x, added = solver.solve(c, step_kw)
                iterations += added
            check = run.validate(run.normalized_problem(c, step_kw), x)
            rows.append(dict(overload=overload, step=step, arm="highs_native_with_retry",
                             load_factor=factor, first_status=first,
                             status="infeasible" if status == native_infeasible else status,
                             retries=int(retry), iterations=iterations, objective=check.get("objective"),
                             max_primal=None if x is None else max(check["max_equality_residual"],
                             check["max_inequality_violation"], check["max_bound_violation"])))
    with (dest / "observations.csv").open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    checks = protocol["checks"]
    statuses_pass = all(r["status"] == checks["order"][r["step"]] for r in rows)
    optimal = [r for r in rows if r["objective"] is not None]
    primal_pass = all(math.isfinite(r["max_primal"]) and r["max_primal"] <= checks["feasibility_absolute"]
                      for r in optimal)
    spreads = []
    for factor in {r["load_factor"] for r in optimal}:
        obj = [r["objective"] for r in optimal if r["load_factor"] == factor]
        spreads.append((max(obj) - min(obj)) / max(1, abs(min(obj))))
    agree = max(spreads) <= checks["objective_relative"]
    result = dict(started_utc=start, finished_utc=datetime.now(timezone.utc).isoformat(),
                  code_sha256=run.sha(Path(__file__)), shared_runner_sha256=run.sha(run.HERE / "run.py"),
                  protocol_sha256=run.sha(protocol_file), rows=len(rows), retries=sum(r["retries"] for r in rows),
                  all_statuses_pass=statuses_pass, primal_pass=primal_pass, objective_agreement=agree,
                  max_objective_relative_spread=max(spreads))
    run.write_json(dest / "summary.json", result)
    print(json.dumps(result, indent=2))
    return 0 if statuses_pass and primal_pass and agree else 1


if __name__ == "__main__":
    raise SystemExit(main())
