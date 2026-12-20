from copy import deepcopy
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import pilot_contract as contract
from bridge.continuum import pilots
from bridge.continuum.pilots import worker, problems
from bridge.registry import execute
from verification.pilots import judge


class Admission(TestCase):
    def test_no_empty_renamed_or_invalid_batch(self):
        task = problems.workload("D21", "check")
        alias = deepcopy(task)
        alias["jobs"].reverse()
        for i, j in enumerate(alias["jobs"]):
            j["id"] = str(i)
        for tasks in ([], [task, alias], [dict(task, unit="watts")], [dict(task, secret=None)],
                      [dict(task, horizon=None)], [dict(task, horizon=True)]):
            with self.assertRaises(ValueError):
                worker.public_only(dict(mode="train", tasks=tasks, budget=48))
            with self.assertRaises(ValueError):
                judge.check(dict(tasks=tasks, submissions=[[]]*len(tasks), budget=48))
        for v in (49, True, 48.0, "48"):
            with self.assertRaises(ValueError):
                worker.public_only(dict(mode="train", tasks=[task], budget=v))
        with self.assertRaises(ValueError):
            contract.loads('{"budget":68,"budget":48}')

    def test_rule_shape_and_insufficient_checks(self):
        t = problems.workload("D21", "p1")
        for rule in ([0], [True], [3, 3], [6], {"name":"solution"}):
            with self.assertRaises(ValueError):
                worker.public_only(dict(mode="apply", budget=48, tasks=[t], rule=[], conditional=rule))
        result = worker.solve(t, [], 48)
        fake = dict(result, visits=1)
        with self.assertRaises(ValueError):
            judge.check(dict(tasks=[t], submissions=[[result, fake, result]], budget=48))

    def test_corrupted_grading_response_holds_entire_study(self):
        import json
        run = pilots.subprocess.run
        def altered(args, **kwargs):
            child = run(args, **kwargs)
            if args[-1] == str(pilots.JUDGE):
                grades = json.loads(child.stdout)
                grades[0]["assessments"][2]["cost"] -= 1
                child.stdout = json.dumps(grades).encode()
            return child
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder), \
                patch.object(pilots.subprocess, "run", side_effect=altered):
            data = execute("eic.pilots", dict(cohorts=1))["result"]["data"]
            self.assertFalse(data["complete"])
            self.assertNotIn("summary", data)
            self.assertIn("changed in transit", data["error"])
