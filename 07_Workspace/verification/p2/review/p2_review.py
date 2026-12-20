"""Independent offline P2 black-box tests. The target receives API calls only."""
import argparse
import collections
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FIXTURE_HASH = "65e80b303024215d47f580692c83915814d5ba33f162bb24626f9dd6e5473635"
GENERATOR_HASH = "a1ebb56260c581f99f568967505f8c4315ee9b94bdd0003bb69a867afc146a29"
CHILD = r"""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
from bridge.continuum.problem import World
world = None
for line in sys.stdin:
    call = json.loads(line)
    try:
        if call[0] == "reset":
            world = World()
            reply = None
        else:
            reply = getattr(world, call[0])(*call[1:])
        print(json.dumps({"result":reply}, allow_nan=False))
    except Exception as exc:
        print(json.dumps({"error":type(exc).__name__}))
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fixtures():
    script = HERE / "make_p2.py"
    if digest(script.read_bytes()) != GENERATOR_HASH:
        raise ValueError("generator changed")
    spec = importlib.util.spec_from_file_location("p2_independent_fixtures", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    data = module.pinned(HERE / "fixtures.json", FIXTURE_HASH)
    if (module.g.canonical(module.generate()) + "\n").encode("ascii") != data:
        raise ValueError("incorrect fixture reconstruction")
    return module, json.loads(data)


class Api:
    def __init__(self, workspace):
        self.worker = subprocess.Popen([sys.executable, "-I", "-B", "-u", "-c", CHILD],
                                       cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       text=True, env={k: v for k, v in os.environ.items()
                                                       if k.upper() in ("SYSTEMROOT", "TEMP", "TMP", "PATH", "WINDIR")})

    def __call__(self, *args):
        self.worker.stdin.write(json.dumps(args) + "\n")
        self.worker.stdin.flush()
        row = self.worker.stdout.readline()
        if not row:
            raise RuntimeError("candidate stream closed")
        return json.loads(row)

    def close(self):
        self.worker.stdin.close()
        if self.worker.wait(timeout=15):
            raise RuntimeError("candidate process failed")


class Check:
    def __init__(self, module, transport, case):
        self.m, self.api, self.case = module, transport, case
        self.problems, self.count = [], collections.Counter()
        self.live, self.dead = {}, []
        self.calls = collections.Counter()

    def expect(self, label, test):
        self.count[label] += 1
        if not test and label not in self.problems:
            self.problems.append(label)

    def call(self, label, *args):
        self.calls[args[0]] += 1
        reply = self.api(*copy.deepcopy(args))
        self.expect(label + " response", "result" in reply)
        return reply.get("result")

    def audit_liveness(self):
        for cid in self.live.values():
            self.expect("current and unrelated claims remain live", self.call("live", "live", cid) is True)
        for cid in self.dead:
            self.expect("superseded claims remain invalid", self.call("live", "live", cid) is False)

    def put(self, label, name, task, status="plan", units=None):
        value = self.m.converted(task, units or {})
        obj = self.call(label, "put", name, value, units)
        self.expect(label + " status", type(obj) is dict and obj.get("status") == status)
        if type(obj) is not dict:
            return {}
        cid = obj.get("id")
        invalid = obj.get("invalidated")
        self.expect("claim has a revision ID", cid is not None and cid != "")
        self.expect("revision ID is fresh", cid not in self.live.values() and cid not in self.dead)
        self.expect("invalidations are a list", type(invalid) is list)
        if not isinstance(invalid, list):
            invalid = []
        if name in self.live:
            old = self.live.pop(name)
            self.dead.append(old)
            self.expect(label + " invalidates previous revision", old in invalid)
        self.expect("invalidation is scoped", all(k not in invalid for k in self.live.values()))
        if cid is not None:
            self.live[name] = cid
        if status == "plan":
            plan = obj.get("plan")
            cost = obj.get("cost")
            self.expect(label + " plan shape", type(plan) is list and len(plan) == 5)
            if type(plan) is list:
                try:
                    expected = self.m.probe(task, plan)
                except (TypeError, ValueError, KeyError):
                    expected = {"valid": False, "cost": None}
                self.expect(label + " feasible", expected["valid"])
                self.expect(label + " cost", type(cost) is int and cost == expected["cost"])
        elif status == "request" and "field" in obj:
            self.expect("missing field", obj["field"] == self.m.g.SERVICES[self.case["domain"]][2])
        elif status == "infeasible" and "certificate" in obj:
            if "demand" in task:
                required, available = sum(task["demand"]), 5*max(task["flows"])
            else:
                required, available = sum(j["duration"] for j in task["jobs"]), task["horizon"]
            cert = obj["certificate"]
            self.expect("shortfall certificate", isinstance(cert, dict) and cert.get("required") == required and
                        cert.get("available") == available and required > available)
        self.audit_liveness()
        return obj

    def predict(self, label, name, plan, expected):
        got = self.call(label, "predict", name, plan)
        valid = type(got) is dict and got.get("valid") is expected["valid"] and "cost" in got
        if valid:
            valid = type(got["cost"]) is type(expected["cost"]) and got["cost"] == expected["cost"]
        self.expect(label + " outcome", valid)

    def probes(self, label, name, task_key):
        for i, plan in enumerate(self.case["fixture_plans"]):
            self.predict(label + (" boundary" if i == 0 else " shared"), name, plan,
                         self.case["predictions"][task_key][i])

    def reject(self, label, name, task, units):
        self.calls["put"] += 1
        reply = self.api("put", name, copy.deepcopy(task), units)
        self.expect(label + " rejected by ValueError", reply.get("error") == "ValueError")
        self.audit_liveness()

    def run(self, foreign):
        q = self.case
        self.call("reset", "reset")
        names, tasks, units = q["scopes"], q["tasks"], q["units"]
        anchor, standard, alias, unrelated, edited, impossible, reverse, repriced = names
        base = tasks["base"]
        first = self.put("base", anchor, base)
        same = self.put("unit conversion", standard, base, units=units)
        renamed = self.put("opaque renaming", alias, q["renamed"])
        self.expect("same canonical objective across units", first.get("cost") == same.get("cost"))
        self.expect("same canonical objective across names", first.get("cost") == renamed.get("cost"))
        self.probes("unit conversion", standard, "base")
        self.put("other service", unrelated, foreign["tasks"]["base"])
        self.put("incomplete", edited, q["implied_missing"], status="request", units=units)
        self.put("measured", edited, base, units=units)
        self.probes("measured", edited, "base")
        self.put("tighter", edited, tasks["tight"])
        self.probes("tighter", edited, "tight")
        if isinstance(first.get("plan"), list) and len(first["plan"]) == 5:
            self.predict("original proposal under new constraints", edited, first["plan"],
                         self.m.probe(tasks["tight"], first["plan"]))
        self.put("restored", edited, base)
        self.probes("restored", edited, "base")
        self.put("infeasible", impossible, tasks["impossible"], status="infeasible")
        self.probes("impossible", impossible, "impossible")
        self.put("scaled tighter", reverse, tasks["tight"], units=units)
        self.probes("scaled tighter", reverse, "tight")
        self.put("relaxed", reverse, base)
        self.probes("relaxed", reverse, "base")
        self.put("objective changed", repriced, tasks["price"], units=units)
        self.probes("objective changed", repriced, "price")
        self.probes("unchanged anchor", anchor, "base")
        invalid_unit = {"D21": {"time": "kg"}, "D17": {"energy": "kW"}, "D04": {"volume": "min"}}
        self.reject("wrong dimension", edited, base, invalid_unit[q["domain"]])
        self.reject("unknown unit field", edited, base, {"minutes": "s"})
        self.reject("malformed unit value", edited, base, {next(iter(units)): 1000})
        corrupt = copy.deepcopy(base)
        if "jobs" in corrupt:
            corrupt["jobs"][0]["id"] = corrupt["jobs"][1]["id"]
        else:
            corrupt["demand"].pop()
        self.reject("malformed workload", edited, corrupt, None)
        self.probes("after rejection", edited, "base")
        self.audit_liveness()


def grade(module, cases, transport):
    rows = []
    counts = collections.Counter()
    checks = collections.Counter()
    failures = collections.Counter()
    for i, q in enumerate(cases):
        test = Check(module, transport, q)
        test.run(cases[(i+1) % len(cases)])
        failures.update(test.problems)
        counts.update(test.calls)
        checks.update(test.count)
        rows.append(dict(service=q["domain"], group=q["ordinal"], passed=not test.problems,
                         failures=test.problems))
    return {"groups": rows, "groups_passed": sum(r["passed"] for r in rows), "total_groups": len(rows),
            "failures_by_check": dict(failures), "calls": dict(counts), "checks": dict(checks),
            "all_passed": not failures, "fixture_sha256": FIXTURE_HASH, "generator_sha256": GENERATOR_HASH,
            "review_sha256": digest(Path(__file__).read_bytes()), "oracle_sha256": module.GRADER}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workspace", type=Path, help="isolated frozen 07_Workspace")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    module, cases = fixtures()
    worker = Api(args.workspace)
    try:
        report = grade(module, cases, worker)
    finally:
        worker.close()
    with args.out.open("xb") as f:
        f.write((json.dumps(report, sort_keys=True, indent=2) + "\n").encode("ascii"))
    print(report["groups_passed"], report["total_groups"], report["failures_by_check"])


if __name__ == "__main__":
    main()
