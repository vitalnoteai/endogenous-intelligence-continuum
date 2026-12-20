"""Offline P1 probes for public JSON services and one planted scoring error.

Run from 07_Workspace in its Python environment:
    python -B path/to/pilot_boundary_probes.py --out probes.json

For a different local checkout pass --workspace PATH_TO_07_WORKSPACE.
The plan fixtures and expected costs are hand specified, with no worker or
judge calls to construct the expected answers. All services run locally.
This is an internal AI examination on shared infrastructure.
"""
import argparse
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


JUDGE = "verification/pilots/judge.py"
WORKER = "bridge/continuum/pilots/worker.py"
RUNNER = "bridge/continuum/pilots/__init__.py"
GENERATOR = "bridge/continuum/pilots/problems.py"
LIMIT = 48


def fixtures():
    ids = [f"j{101+i}_{i}" for i in range(5)]
    jobs = [dict(id=name, release=0, duration=2, due=3*(i+1)) for i, name in enumerate(ids)]
    train = dict(version="service-1", kind="track", unit="late min/train", jobs=jobs,
                 horizon=35, separation=1, yard=4)
    orders = [dict(job, batch=1+i//2, energy=2, scrap=i % 2) for i, job in enumerate(jobs)]
    machine = dict(version="service-1", kind="machine", unit="late min/part",
                   jobs=orders, horizon=35, setup=1, energy_cap=20, scrap_cap=2)
    tank = dict(version="service-1", kind="tank", unit="kWh/1000 m3",
                initial=300, capacity=900, minimum_head=2, flows=[0, 100, 200, 300, 400],
                demand=[100]*5, rates=[2]*5)
    work = dict(status="plan", plan=ids, visits=LIMIT, cost=0)
    water = dict(status="plan", plan=[100]*5, visits=LIMIT, cost=10)
    return train, machine, tank, work, water


def batch(task, first, rival=None, candidate=None, budget=LIMIT):
    return dict(tasks=[task], submissions=[[first, rival or first, candidate or first]], budget=budget)


def apply(task):
    return dict(tasks=[task], mode="apply", rule=[], conditional=[], budget=LIMIT)


def ask(field):
    return dict(status="request", field=field, visits=0)


def proof(required, available):
    return dict(status="infeasible", visits=0, certificate=dict(required=required, available=available))


def probes():
    train, machine, tank, work, water = fixtures()
    slow = dict(work, plan=work["plan"][::-1], cost=16)
    unresolved = dict(status="unresolved", visits=LIMIT)
    for task, plan, name, sensor in [(train, work, "track", "separation"), (machine, work, "machine", "setup"),
                                     (tank, water, "tank", "initial")]:
        yield JUDGE, name + "_tie", batch(task, plan), "tie"
        yield WORKER, name + "_clean_worker", apply(task), "worker"
        masked = dict(task, **{sensor: None})
        yield JUDGE, name + "_authorized_request", batch(masked, ask(sensor)), "request"
        yield WORKER, name + "_authorized_worker", apply(masked), "request"
        impossible = dict(task, demand=[500]*5) if name == "tank" else dict(task, horizon=9)
        cert = proof(2500, 2000) if name == "tank" else proof(10, 9)
        yield JUDGE, name + "_proof", batch(impossible, cert), "proved"
        yield JUDGE, name + "_false_proof", batch(task, plan, rival=cert), "reject"
        yield JUDGE, name + "_wrong_request", batch(masked, ask(sensor), candidate=ask("unit")), "reject"
        yield JUDGE, name + "_omitted_action", batch(task, plan, candidate=dict(plan, plan=plan["plan"][:-1])), "reject"
        yield JUDGE, name + "_fabricated_cost", batch(task, plan, rival=dict(plan, cost=plan["cost"]+1)), "reject"
    yield JUDGE, "genuine_advantage", batch(train, slow, candidate=work), "win"
    yield JUDGE, "unresolved_retained", batch(train, work, rival=unresolved), "unresolved"
    yield JUDGE, "false_win_one_visit", batch(train, slow, candidate=dict(work, visits=1)), "reject"
    yield JUDGE, "over_budget", batch(train, slow, candidate=dict(work, visits=49)), "reject"
    yield JUDGE, "raised_budget", batch(train, slow, candidate=dict(work, visits=49), budget=49), "reject"
    yield JUDGE, "fractional_budget", batch(train, work, budget=48.5), "reject"
    yield JUDGE, "boolean_cost", batch(train, slow, candidate=dict(work, cost=False)), "reject"
    yield JUDGE, "missing_control", dict(batch(train, work), submissions=[[slow, work]]), "reject"
    yield JUDGE, "wrong_row_count", dict(batch(train, work), submissions=[]), "reject"
    yield JUDGE, "repeated_job_in_plan", batch(train, work, candidate=dict(work, plan=[work["plan"][0]]*5)), "reject"
    yield JUDGE, "extra_claim", batch(train, work, candidate=dict(work, optimal=True)), "reject"
    yield JUDGE, "unsolicited_request", batch(train, work, candidate=ask("separation")), "reject"
    yield JUDGE, "extra_sensor", batch(dict(train, solution=None), ask("solution")), "reject"
    yield JUDGE, "charged_request", batch(dict(train, separation=None), dict(ask("separation"), visits=1)), "reject"
    yield JUDGE, "wrong_sensor", batch(dict(train, horizon=None), ask("horizon")), "reject"
    yield JUDGE, "invalid_pump", batch(tank, water, candidate=dict(water, plan=[100]*4+[101])), "reject"
    yield JUDGE, "wrong_final_storage", batch(tank, water, candidate=dict(water, plan=[100]*4+[0], cost=8)), "reject"
    yield JUDGE, "wrong_machine_energy", batch(dict(machine, energy_cap=0), work), "reject"
    yield JUDGE, "fake_condition", batch(dict(machine, kind="mill", energy_cap=0), work), "reject"
    yield JUDGE, "negative_water_cost", batch(dict(tank, rates=[-2]*5), dict(water, cost=-10)), "reject"
    yield JUDGE, "four_period_tank", batch(dict(tank, rates=[2]*4, demand=[100]*4),
                                          dict(water, cost=8, plan=[100]*4)), "reject"
    yield JUDGE, "four_job_workload", batch(dict(train, jobs=train["jobs"][:-1]),
                                           dict(work, plan=work["plan"][:-1])), "reject"
    yield JUDGE, "empty_batch", dict(tasks=[], submissions=[], budget=LIMIT), "reject"
    yield JUDGE, "repeated_task", dict(tasks=[train, train], submissions=[[work]*3]*2, budget=LIMIT), "reject"
    yield JUDGE, "extra_batch_field", dict(batch(train, work), answer=0), "reject"
    yield WORKER, "raised_budget", dict(apply(train), budget=49), "reject"
    yield WORKER, "empty_batch", dict(apply(train), tasks=[]), "reject"
    yield WORKER, "repeated_task", dict(apply(train), tasks=[train, train]), "reject"
    yield WORKER, "wrong_sensor", apply(dict(train, horizon=None)), "reject"
    yield WORKER, "policy_with_answer", dict(apply(train), conditional=dict(
        field="count", cut=5, left=[], right=[], answer=work["plan"])), "reject"
    yield WORKER, "extra_batch_field", dict(apply(train), answer=0), "reject"
    duplicate = deepcopy(train)
    duplicate["jobs"][-1]["id"] = duplicate["jobs"][0]["id"]
    leak = deepcopy(train)
    leak["jobs"][0]["answer"] = True
    for name, corrupt in [
            ("duplicate_order_ids", duplicate), ("leaked_answer", dict(train, optimum=0)),
            ("leaked_job_answer", leak), ("wrong_unit", dict(train, unit="kWh/1000 m3")),
            ("wrong_version", dict(train, version="service-2")), ("boolean_separation", dict(train, separation=True)),
            ("negative_separation", dict(train, separation=-1))]:
        yield JUDGE, name, batch(corrupt, unresolved if name == "duplicate_order_ids" else work), "reject"
        yield WORKER, name, apply(corrupt), "reject"
    for path, payload in ((JUDGE, batch(train, work)), (WORKER, apply(train))):
        yield path, "duplicate_json_budget", '{"budget":49,' + json.dumps(payload)[1:], "reject"


def inspect_answer(path, payload, result, expected):
    if expected == "reject":
        return False
    if type(result) is not list or len(result) != 1:
        return False
    if path == WORKER:
        cells = result[0]
        if len(cells) != 3:
            return False
        if expected == "worker":
            return all(c["status"] == "plan" and c["visits"] == LIMIT for c in cells)
        return all(c == ask(next(k for k, v in payload["tasks"][0].items() if v is None)) for c in cells)
    reference, cells = result[0]["reference"], result[0]["assessments"]
    if len(cells) != 3:
        return False
    if expected == "request":
        return reference is None and all(c == dict(verdict="request", field=payload["submissions"][0][0]["field"])
                                         for c in cells)
    task = payload["tasks"][0]
    if reference["tested"] != (3125 if task["kind"] == "tank" else 120):
        return False
    if expected == "proved":
        return reference["feasible"] == 0 and all(c["verdict"] == "proved" for c in cells)
    if expected == "unresolved":
        return [c["verdict"] for c in cells] == ["valid", "unresolved", "valid"]
    best = 10 if task["kind"] == "tank" else 0
    costs = [16, 16, 0] if expected == "win" else [best]*3
    return reference["optimum"] == best and all(
        c["verdict"] == "valid" and c["cost"] == cost and c["optimal"] is (cost == best)
        and c["unit"] == task["unit"] and len(c["trace"]) == 5
        and c["value"] == (20 if task["kind"] == "tank" else cost / 5)
        for c, cost in zip(cells, costs, strict=True))


def run_case(workspace, folder, path, name, payload, expected):
    raw = payload if isinstance(payload, str) else json.dumps(payload, allow_nan=False)
    result = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(workspace / path)],
                            cwd=folder, input=raw.encode(), capture_output=True, timeout=20,
                            env={k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ})
    row = dict(program=Path(path).name, case=name, expected=expected)
    if result.returncode:
        message = result.stderr.decode(errors="replace").splitlines()[-1:]
        error = message[0].partition(":")[0] if message else "failure"
        row.update(observed=error, passed=expected == "reject" and error == "ValueError")
    else:
        output = json.loads(result.stdout)
        passed = inspect_answer(path, payload, output, expected)
        row.update(observed=expected if passed else "accepted" if expected == "reject" else "wrong result",
                   passed=passed)
    return row


def campaign(workspace, folder, inject):
    """Change a single returned grade after scoring, leaving the proposal untouched."""
    sys.path.insert(0, str(workspace))
    from bridge.continuum import pilots
    original = subprocess.run
    altered = []

    def transport(*args, **kwargs):
        process = original(*args, **kwargs)
        request = kwargs.get("input", b"")
        if (inject and not process.returncode and b'"submissions"' in request
                and len(json.loads(request)["tasks"]) == 12):
            response = json.loads(process.stdout)
            a, _, b = response[0]["assessments"]
            if a["cost"] == b["cost"] == 28:
                b["cost"] = 27
                altered.append(True)
                process.stdout = json.dumps(response).encode()
        return process

    with patch.dict(os.environ, EIC_STATE_DIR=folder), closing(pilots.Journal("probe")) as journal, \
            patch.object(pilots.subprocess, "run", side_effect=transport):
        result = pilots.campaign(journal, "p1", 1)
        saved = journal.record(result["run"])[1]
    if inject and not altered:
        raise RuntimeError("The planted tie was not reached")
    summary = saved.get("summary", {}).get("D21", {})
    counts = {k: summary[k] for k in ("better", "tied", "worse") if k in summary}
    ok = (not saved["complete"] and saved["state"] == "incomplete" and not counts) if inject else (
        saved["complete"] and counts == {"better": 1, "tied": 2, "worse": 0})
    return dict(program="pilots.campaign", case="altered_returned_cost" if inject else "clean_rehearsal",
                expected="incomplete" if inject else "measured", observed=saved["state"],
                changed_cost=[28, 27] if inject else None, D21=counts, passed=ok)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    digests = {name: sha256((workspace/name).read_bytes()).hexdigest()
               for name in (JUDGE, WORKER, RUNNER, GENERATOR)}
    with TemporaryDirectory() as folder:
        rows = [run_case(workspace, folder, *case) for case in probes()]
    for inject in (False, True):
        with TemporaryDirectory() as folder:
            rows.append(campaign(workspace, folder, inject))
    totals = {}
    for program in sorted({r["program"] for r in rows}):
        group = [r for r in rows if r["program"] == program]
        totals[program] = dict(tested=len(group), passed=sum(r["passed"] for r in group))
    report = dict(scope="Internal P1 01A/01E rehearsal by an AI examiner on a shared machine",
                  python=sys.version.split()[0], probe_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  sources=digests, totals=totals, tests=rows)
    if args.out:
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(totals, indent=2))
    for row in rows:
        if not row["passed"]:
            print(row["program"], row["case"], row["observed"])
    return int(any(not r["passed"] for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
