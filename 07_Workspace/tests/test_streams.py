"""Exercise discovery on held groups and on longer unseen sequences."""
import json
import os
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bridge.continuum import streams
from bridge.registry import execute


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def example(name):
    return (EXAMPLES / (name + ".json")).read_text(encoding="utf-8")


def call(skill, **kwargs):
    return execute("eic." + skill, kwargs)["result"]["data"]


class StreamTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, EIC_STATE_DIR=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def test_recurrence_composition_longer_inputs_and_withdrawal(self):
        method = call("induce", examples=example("signals"))
        self.assertEqual(method["score"], dict(n=7, matches=7, abstained=0, errors=0))
        self.assertEqual(method["chain"][0]["states"], 2)
        self.assertEqual(method["state"], "trial")
        other = call("induce", examples=example("labels"))
        self.assertEqual(other["source"], method["run"])
        self.assertEqual([c["states"] for c in other["chain"]], [2, 1])
        self.assertEqual(other["score"]["matches"], 7)
        result = call("transduce", method=other["run"], events="a b a b " * 240)
        self.assertEqual(result["output"], ["Y", "Y", "X", "X"] * 240)
        self.assertEqual(len(result["trace"]), 64)
        unknown = call("transduce", method=other["run"], events="a a unseen")
        self.assertIsNone(unknown["output"])
        with self.assertRaises(ValueError):
            call("transduce", project="different", method=method["run"], events="a")
        with self.assertRaisesRegex(ValueError, "fresh"):
            call("induce", examples=example("signals"))
        revision = call("revise", method=method["run"])
        self.assertEqual(set(revision["withdrawn"]), {t["run"] for t in (method, other, result, unknown)})
        with self.assertRaisesRegex(ValueError, "withdrawn"):
            call("transduce", method=other["run"], events="a")
        self.assertFalse(call("memory", run=method["run"])["active"])

    def test_learner_receives_no_holdout_or_labels_as_programs(self):
        raw = example("signals")
        _, rows, held, _ = streams.split(raw)
        captures = []
        invent = streams.invent

        def observe(tasks):
            captures.extend(tasks)
            return invent(tasks)

        data = json.loads(raw)
        for row in data["examples"]:
            if row["group"] in held:
                row["output"][0] = "altered"
        with patch.object(streams, "invent", observe):
            result = call("induce", examples=json.dumps(data))
        self.assertEqual(captures, [[(x, y) for g, x, y in rows if g not in held]])
        self.assertEqual(result["state"], "held")
        self.assertEqual(result["score"]["matches"], 0)
        self.assertNotIn("altered", json.dumps(result["chain"]))
        with self.assertRaises(ValueError):
            call("transduce", method=result["run"], events="a")

    def test_shared_groups_exclude_transfer_even_with_distinct_sequences(self):
        call("induce", examples=example("signals"))
        data = json.loads(example("labels"))
        for i, r in enumerate(data["examples"]):
            r["group"] = "g10_" + str(i % 25)
        other = call("induce", examples=json.dumps(data))
        self.assertIsNone(other["source"])
        self.assertEqual(len(other["candidates"]), 1)

    def test_contradictions_and_malformed_transitions(self):
        machine, = streams.invent([[(["z"], ["first"]), (["z"], ["last"])]])
        self.assertEqual(machine["conflicts"], 1)
        machine["edges"].append(machine["edges"][0])
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            streams.index(machine)
        for key, value in (("input", []), ("group", "not a label"), ("output", ["one"])):
            data = json.loads(example("signals"))
            data["examples"][0][key] = value
            with self.assertRaises(ValueError):
                call("induce", examples=json.dumps(data))

    def test_randomly_generated_procedures_on_future_longer_sequences(self):
        # The unknown transition tables and future examples stay in the test.
        # The learner sees 70 traces of length 12 and no state IDs.
        for size in range(2, 9):
            rng = random.Random(300 + size)
            symbols = ["v" + str(i) for i in rng.sample(range(100), 3)]
            labels = ["w" + str(i) for i in rng.sample(range(100), size)]
            table = {ch: list(zip(rng.sample(range(size), size), rng.sample(labels, size))) for ch in symbols}

            def trace(length):
                tokens = rng.choices(symbols, k=length)
                output, state = [], 0
                for token in tokens:
                    state, reply = table[token][state]
                    output.append(reply)
                return tokens, output

            rule, = streams.invent([[trace(12) for _ in range(70)]])
            tested = streams.evaluate([rule], [trace(80) for _ in range(40)])
            self.assertEqual(tested, dict(matches=40, n=40, errors=0, abstained=0))
