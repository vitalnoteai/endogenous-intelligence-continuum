"""Cross the same registry, measurement boundary and durable state used by Vector Cut."""
from contextlib import closing
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from bridge.continuum import control, learning
from bridge.continuum.journal import Journal
from bridge.continuum.sources import Evidence, evidence
from bridge.kit.engine import digest
from bridge.registry import execute
from bridge.server import app
from signed_in import signed


def call(skill, **args):
    return execute("eic." + skill, args)["result"]["data"]


def sample(fn, seed=0, header="p,q,result", n=56):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        x = [rng.uniform(-5, 5) for _ in header.split(",")[:-1]]
        rows.append(",".join(map(str, [*x, fn(*x)])))
    return header + "\n" + "\n".join(rows)


class ContinuumTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, EIC_STATE_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def test_origin_commit_and_clean_process_reuse(self):
        fn = lambda p, q: 3.42 * p * q - 47.1
        packet = sample(fn)
        model = call("learn", csv_text=packet)
        self.assertEqual(model["state"], "trial")
        self.assertGreater(model["baseline"]["max_error"], 1)
        self.assertEqual(model["program_sha256"], digest(model["program"]))
        events = call("memory", run=model["run"])["events"]
        sequence = [e["kind"] for e in events]
        self.assertLess(sequence.index("sealed"), sequence.index("evaluation"))
        self.assertLess(sequence.index("probe-request"), sequence.index("probe-response"))
        # Only positional rows can enter search, never a held outcome or column name.
        args = Evidence(csv_text=sample(fn, 2, "s,t,renamed"))
        schema, points, channel, source = evidence(args)
        _, _, test = learning.split(points, 0)
        with patch.object(learning, "search", wraps=learning.search) as spy:
            call("learn", csv_text=args.csv_text)
            self.assertTrue(spy.called)
            for invocation in spy.call_args_list:
                self.assertNotIn("renamed", str(invocation))
                self.assertFalse({tuple(x) for x, y in invocation.args[0]} & {tuple(points[i]) for i in test})
        code = ("from bridge.registry import execute;import sys,json;"
                "print(json.dumps(execute('eic.learn',{'csv_text':sys.stdin.read()})['result']['data']))")
        restored = json.loads(subprocess.check_output([sys.executable, "-B", "-c", code],
                                                     input=sample(fn, 1).encode()))
        self.assertEqual(restored["route"], "reuse")
        self.assertEqual(restored["program_sha256"], model["program_sha256"])
        self.assertFalse(restored["attempts"])
        with self.assertRaisesRegex(ValueError, "fresh"):
            call("learn", csv_text=packet)

    def test_receipt_restart_withdrawal_and_project_boundary(self):
        model = call("learn", csv_text=sample(lambda x, y: 12 - x + y))
        forecast = dict(method=model["run"], point='{"p":0,"q":0}')
        with self.assertRaises(ValueError):
            call("forecast", project="other", **forecast)
        report = call("forecast", **forecast)
        self.assertAlmostEqual(report["selected"]["value"], 12)
        adverse = call("outcome", forecast=report["run"], observed=1)
        self.assertEqual(adverse["state"], "reassess")
        self.assertIn(report["run"], adverse["withdrawn"])
        self.assertEqual(call("outcome", forecast=report["run"], observed=1), adverse)
        disputed = call("outcome", forecast=report["run"], observed=12, sensor="second")
        self.assertEqual(disputed["state"], "disputed")
        with self.assertRaisesRegex(ValueError, "withdrawn"):
            call("forecast", **forecast)
        self.assertEqual(call("memory", run=report["run"])["result"], report)
        self.assertEqual(call("memory", project="other")["rows"], [])

    def test_discovery_does_not_force_the_plan(self):
        # Page 100 objectives live only in this evaluator. The learner sees continuous measurements.
        fn = lambda a, b, c, d: 9*a + 8*b + 5*c + d + c*d
        m = call("learn", csv_text=sample(fn, header="a,b,c,d,value", n=160), depth=1)
        self.assertEqual(m["state"], "trial")
        actions = {k: dict(cost=v, harm=0, dx={k:1}) for k, v in zip("abcd", (4, 3, 2, 1))}
        for capacity, plan, value in ((0, "", 0), (7, "ab", 17), (6, "bcd", 15), (10, "abcd", 24)):
            decision = call("forecast", method=m["run"], actions=json.dumps(actions),
                            point='{"a":0,"b":0,"c":0,"d":0}', capacity=capacity + 1, reserve=1)
            self.assertEqual(decision["selected"]["keys"], list(plan))
            self.assertAlmostEqual(decision["selected"]["value"], value)
        self.assertTrue(call("memory", run=m["run"])["active"])
        actions["a"]["harm"] = 1
        decision = call("forecast", method=m["run"], actions=json.dumps(actions), incumbent="a,b",
                        point='{"a":0,"b":0,"c":0,"d":0}', capacity=10)
        self.assertEqual(decision["selected"]["displaced"], ["a"])

    def test_search_strategy_is_provisional_and_can_lose_priority(self):
        runs = []
        for i in range(3):
            runs.append(call("learn", csv_text=sample(lambda x, y: x * y + i, i, f"a,b,r{i}")))
        self.assertIsNone(runs[0]["comparison"])
        self.assertEqual(runs[1]["comparison"]["decision"], "prefer learned order")
        self.assertTrue(runs[2]["comparison"]["used_history"])
        later = call("learn", csv_text=sample(lambda x, y: min(x, y), 91, "a,b,low"))
        self.assertEqual(later["comparison"]["decision"], "restore default")
        self.assertTrue(call("memory", run=runs[0]["run"])["active"])
        final = call("learn", csv_text=sample(lambda x, y: 9 * x * y, 114, "a,b,other"))
        self.assertFalse(final["comparison"]["used_history"])

    def test_correct_recheck_selective_invalidation(self):
        fn = lambda x, y: x * y + 10
        first = call("learn", csv_text=sample(fn))
        independent = call("learn", csv_text=sample(lambda a, b: a + 3, 1, "u,v,w"))
        follow = call("learn", csv_text=sample(fn, 2))
        event = call("memory", run=first["run"])["events"]
        observation = next(e for e in event if e["kind"] == "observations")["rows"][0]
        revision = call("revise", method=first["run"], action="correct", row=observation["id"], value=observation["y"])
        self.assertEqual(revision["replacement"]["state"], "shadow")
        self.assertIn(follow["run"], revision["withdrawn"])
        self.assertTrue(call("memory", run=independent["run"])["active"])
        fresh = call("learn", csv_text=sample(fn, 3))
        self.assertEqual(fresh["route"], "recheck")
        self.assertEqual(fresh["revision_source"], revision["run"])

    def test_limits_types_drift_and_null(self):
        m = call("learn", csv_text=sample(lambda a, b: 11))
        self.assertEqual(m["program"]["terms"], [])
        for p in ('{"p":2,"q":true}', '{"p":0,"q":0,"p":1}', '{"p":9,"q":0}', '{"p":1}'):
            with self.assertRaises(ValueError):
                call("forecast", method=m["run"], point=p)
        for csv_text in ("a,b\n1,2", "a,a\n1,2", "x,y\n1,NaN", "a,b\n" + "0,1\n" * 40):
            with self.assertRaises(ValueError):
                call("learn", csv_text=csv_text)
        held = call("learn", csv_text=sample(lambda a, b: math.sin(a + b), 5), budget=10, probes=1)
        self.assertEqual(held["state"], "held")
        self.assertTrue(all(t["visits"] <= 10 for t in held["attempts"]))
        self.assertFalse(call("memory", run=m["run"])["active"])
        with self.assertRaises(ValueError):
            call("forecast", method=held["run"], point='{"p":0,"q":0}')

    def test_delayed_inputs_without_future_outcomes(self):
        rng = random.Random(358)
        stream = [rng.random() for _ in range(72)]
        text = "x,y\n" + "\n".join(f"{v},{stream[i-2] * 7 + 1}" for i, v in enumerate(stream))
        m = call("learn", csv_text=text, lags=2)
        self.assertEqual(m["state"], "trial")
        self.assertEqual(m["program"]["terms"][0][1], [2])
        self.assertEqual(m["schema"]["features"], ["x", "x:lag1", "x:lag2"])

    def test_http_practice_stop_at_objective_and_no_workflow_bypass(self):
        client = signed(TestClient(app, base_url="http://localhost"))
        response = client.post("/api/skills/eic.develop", json={"rounds": 1})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["result"]["data"]["state"], "budget reached")
        practice = response.json()["result"]["data"]
        self.assertFalse(practice["study"]["recalled"])
        self.assertEqual(practice["study"]["domains"], 30)
        self.assertEqual(practice["rows"][0]["review"]["method"], practice["study"]["run"])
        self.assertEqual(len(practice["remaining"]), 6)
        self.assertGreater(practice["pilot"]["probes"], 0)
        self.assertFalse(practice["reused_pilot"])
        follow = call("develop", objectives="available,closing_wear")
        self.assertTrue(follow["study"]["recalled"])
        self.assertTrue(follow["reused_pilot"])
        self.assertEqual(follow["remaining"], [])
        self.assertEqual(call("develop", objectives="available,closing_wear")["rows"], [])
        call("revise", method=practice["study"]["run"])
        self.assertEqual(call("develop", rounds=1)["study"]["state"], "withdrawn")
        constant = call("develop", settings='{"source":[0.1,1],"wear":[0,1]}', objectives="release")
        self.assertEqual(constant["constant"], ["release"])
        self.assertEqual(constant["state"], "awaiting variation")
        self.assertIsNone(constant["pilot"])
        steps = '[{"skill":"eic.memory","arguments":{}}]'
        with self.assertRaises(ValueError):
            execute("workflow.run", {"steps":steps})

    def test_stale_completion_cannot_reactivate_memory(self):
        with closing(Journal("local")) as old:
            old.begin("learn")
            call("learn", csv_text=sample(lambda x, y: x))
            with self.assertRaisesRegex(ValueError, "Project changed"):
                with old.commit({}):
                    self.fail("Must check before binding.")
        self.assertEqual(len(call("memory")["rows"]), 1)

    def test_stopping_search_prevents_qualification(self):
        key = "a" * 32
        original = learning.search
        def midsearch(*args):
            self.assertTrue(control.status(key, stop=True)["stop"])
            return original(*args)
        with control.session(key), patch.object(learning, "search", side_effect=midsearch):
            with self.assertRaises(control.Stopped):
                call("learn", csv_text=sample(lambda x, y: x - y))
        self.assertFalse(control.status(key)["active"])
        self.assertEqual(call("memory")["rows"], [])

    def test_refit_failure_cannot_preserve_a_contradicted_forecast(self):
        method = call("learn", csv_text=sample(lambda a, b: a + 2*b))
        record = call("forecast", method=method["run"], point='{"p":0,"q":0}')
        with patch("bridge.continuum.decisions.search", side_effect=ValueError):
            outcome = call("outcome", forecast=record["run"], observed=20)
        self.assertEqual(outcome["replacement"]["state"], "search failed")
        self.assertFalse(call("memory", run=method["run"])["active"])

    def test_discovers_output_limits_from_data_and_rechecks_both_edges(self):
        for seed, (lo, hi) in enumerate([(-3.41, 4.72), (-1.875, 3.08)]):
            def target(x, y):
                return min(hi, max(lo, -2.31 * x + 0.77 * y + 0.12))
            project = f"limits-{seed}"
            trained = call("learn", project=project, csv_text=sample(target, seed, n=192), budget=250)
            self.assertEqual(trained["state"], "trial")
            self.assertEqual(dict(trained["program"]["readout"]), {"min": hi, "max": lo})
            self.assertTrue(all(t["visits"] <= 250 for t in trained["attempts"]))
            for a, b in ((1.33, 2.11), (-4.2, 0.18), (3.9, 2.3)):
                self.assertAlmostEqual(learning.audit(trained["program"], [a, b]), target(a, b))
            repeat = call("learn", project=project, csv_text=sample(target, seed + 201, n=192))
            self.assertEqual(repeat["route"], "reuse")
            self.assertEqual(repeat["score"]["matches"], repeat["score"]["n"])

    def test_energy_and_power_separate(self):
        rows = "hour,load_W\n" + "\n".join(f"{i},500" for i in range(24))
        data = call("station", loads=rows, capacity=18, reserve=.2, efficiency=.9, power=.4)
        self.assertAlmostEqual(data["claims"]["margin_kwh"], .96)
        self.assertEqual(data["claims"]["hourly_power"], "refuted")
        with self.assertRaises(ValueError):
            call("station", loads=rows.replace("_W", ""), capacity=18, reserve=.2, efficiency=.9, power=1)
