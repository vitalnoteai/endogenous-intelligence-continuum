"""Mutation and replay checks for the three public service tasks."""
from contextlib import closing
from copy import deepcopy
import os
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bridge.continuum import pilots
from bridge.continuum.pilots import problems, worker
from bridge.registry import execute
from verification.pilots import judge


class Services(TestCase):
    def setUp(self):
        self.cases = list(problems.exam("mutations"))

    def test_plans_are_reconstructed_and_invalid_claims_fail(self):
        for d, variant, task, sensor in self.cases:
            with self.subTest(domain=d, variant=variant):
                submitted = worker.solve(task, [], 5000)
                ref = judge.reference(task) if not sensor else None
                score = judge.grade(task, submitted, 5000, ref)
                if sensor:
                    self.assertEqual(score["verdict"], "request")
                    with self.assertRaises(ValueError):
                        judge.grade(task, dict(submitted, field="other"), 5000, ref)
                elif variant == "impossible":
                    self.assertEqual(score["verdict"], "proved")
                    self.assertEqual(ref["feasible"], 0)
                    submitted["certificate"]["required"] += 1
                    with self.assertRaises(ValueError):
                        judge.grade(task, submitted, 5000, ref)
                else:
                    self.assertTrue(score["optimal"])
                    self.assertEqual(len(score["trace"]), 5)
                    bad = list(submitted["plan"])
                    bad[0] = 9999 if d == "D04" else bad[1]
                    for invalid in [dict(submitted, plan=bad), dict(submitted, plan=bad[1:]),
                                    dict(submitted, cost=submitted["cost"] + 1),
                                    dict(submitted, cost=True), dict(submitted, visits=5001),
                                    dict(status="infeasible", certificate={}, visits=0)]:
                        with self.assertRaises(ValueError):
                            judge.grade(task, invalid, 5000, ref)

    def test_hard_limits_and_names(self):
        for d, variant, task, _ in self.cases:
            if variant != "base":
                continue
            result = worker.solve(task, [1, -3], 48)
            self.assertEqual(result["status"], "plan")
            broken = deepcopy(task)
            if d == "D04":
                broken["minimum_head"] = 100
            else:
                renamed = deepcopy(task)
                for i, j in enumerate(renamed["jobs"]):
                    j["id"] = str(i)
                self.assertEqual(worker.solve(renamed, [1, -3], 48)["cost"], result["cost"])
                broken["horizon" if d == "D21" else "energy_cap"] = 0
            with self.assertRaises(ValueError):
                judge.evaluate(broken, result["plan"])

    def test_disallow_leaked_answers_and_extra_fields(self):
        task = self.cases[0][2]
        payload = dict(mode="train", budget=48, tasks=[task])
        worker.public_only(payload)
        for bad in [dict(payload, answers=[]), dict(payload, tasks=[dict(task, optimum=7)])]:
            with self.assertRaises(ValueError):
                worker.public_only(bad)
        task["jobs"][0]["score"] = 7
        with self.assertRaises(ValueError):
            worker.public_only(payload)

    def test_limits_retain_receipts(self):
        for failure in (subprocess.TimeoutExpired("test", 1),
                        subprocess.CompletedProcess("test", 1, stdout=b""),
                        subprocess.CompletedProcess("test", 0, stdout=b"x"*(pilots.MAX_BYTES+1))):
            args = dict(side_effect=failure) if isinstance(failure, Exception) else dict(return_value=failure)
            with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder), \
                    patch.object(pilots.subprocess, "run", **args):
                run = execute("eic.pilots", dict(cohorts=1))["result"]["data"]
                self.assertFalse(run["complete"])
                self.assertNotEqual(run["meter"][0]["outcome"], "returned")
                with closing(pilots.Journal("local")) as j:
                    self.assertEqual(j.record(run["run"])[1]["error"], run["error"])

    def test_protocol_and_repeated_seeds(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder):
            with closing(pilots.Journal("local")) as journal:
                run = pilots.campaign(journal, "engine", 1)
                self.assertTrue(run["complete"], run.get("error"))
                self.assertEqual(len(run["records"]), 15)
                self.assertEqual(len(run["training"]["trials"]), 51)
                kinds = [e["kind"] for e in journal.explain(run["run"])["events"]]
                self.assertEqual(kinds[1:6], ["policy-frozen", "service-submissions", "service-scores",
                                               "service-submissions", "service-scores"])
                for r in run["summary"].values():
                    for a in ("default", "global", "learned"):
                        self.assertEqual((r[a]["proved"], r[a]["requests"]), (1, 1))
            with closing(pilots.Journal("local")) as journal, self.assertRaisesRegex(ValueError, "Previously"):
                pilots.campaign(journal, "engine", 1)
            execute("eic.revise", dict(method=run["run"]))
            with closing(pilots.Journal("local")) as j, self.assertRaises(ValueError):
                j.record(run["run"])
