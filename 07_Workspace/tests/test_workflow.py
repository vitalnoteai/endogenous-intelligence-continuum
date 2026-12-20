"""Offline workflow coverage with real local skill executions."""

import json
import unittest
from dataclasses import replace
from unittest.mock import patch

from bridge import registry, workflow


def step(skill, **arguments):
    return {"skill": skill, "arguments": arguments}


def ref(index, *path):
    return {"$from": index, "path": list(path)}


def run(*steps):
    return workflow.run(workflow.Workflow(steps=json.dumps(steps)))


class Workflows(unittest.TestCase):
    def test_search_to_document_preserves_provenance_and_artifact(self):
        search = step("text.search", text="Unrelated private line\nCabinet 307, row B", terms="307")
        write = step("document.write", title=ref(0, "summary"), body=ref(0, "data", "rows", 0, "excerpt"))
        result = run(search, write)
        traces = result.data["steps"]
        self.assertEqual(result.data["filename"], "document.md")
        self.assertEqual(result.data["text"], f"# {traces[0]['summary']}\n\nCabinet 307, row B")
        self.assertEqual([t["skill"] for t in traces], ["text.search", "document.write"])
        self.assertNotEqual(traces[0]["id"], traces[1]["id"])
        expected = registry.execute(search["skill"], search["arguments"])
        for key in ("input_sha256", "result_sha256"):
            self.assertEqual(traces[0][key], expected[key])
        self.assertEqual(traces[1]["bindings"], write["arguments"])
        self.assertIn(traces[0]["sources"][0], result.sources)
        self.assertIn(traces[1]["limitations"][0], result.limitations)
        self.assertNotIn("private line", result.model_dump_json())

    def test_use_two_steps_to_make_a_real_diff(self):
        result = run(step("data.profile", csv_text="x\n0.23\n0.4"),
                     step("data.profile", csv_text="x\n0.21\n0.9"),
                     step("text.compare", before=ref(0, "data", "rows", 0, "total"),
                          after=ref(1, "data", "rows", 0, "total")))
        self.assertIn("-0.63", result.data["text"])
        self.assertIn("+1.11", result.data["text"])

    def test_destination_checks_precede_any_execution(self):
        remote = replace(registry.SKILLS["text.search"], name="external.lookup", destination="invalid.example")
        with patch.dict(registry.SKILLS, {remote.name: remote, "workflow.run": workflow.SKILLS[0]}):
            for name in (remote.name, "workflow.run", "unknown"):
                with self.subTest(name=name), patch.object(registry, "execute") as invoke:
                    with self.assertRaisesRegex(ValueError, "Step 1"):
                        run(step("data.profile", csv_text="x\n1"), step(name))
                    invoke.assert_not_called()

    def test_invalid_shapes_and_references(self):
        for raw in ("[]", "{}", "[{", '[{"skill":"text.search","skill":"data.profile","arguments":{}}]'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                workflow.run(workflow.Workflow(steps=raw))
        first = step("data.profile", csv_text="x\n1")
        for value in (ref(-1, "summary"), ref(True, "summary"), ref(1, "summary"), ref(0),
                      ref(0, "id"), ref(0, "data"), ref(0, "data", "rows", -1), ref(0, "summary", 0),
                      ref(0, "data", "rows", 8), {"$from": 0, "path": ["summary"], "extra": 7}, float("inf")):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "Step 1"):
                run(first, step("document.write", title="Report", body=value))

    def test_failures_hide_submitted_content(self):
        with patch.object(registry, "execute", side_effect=RuntimeError("sensitive details")):
            with self.assertRaisesRegex(ValueError, "Step 0") as caught:
                run(step("data.profile", csv_text="sensitive details"))
        self.assertNotIn("sensitive", str(caught.exception))

    def test_step_and_expansion_budgets(self):
        with self.assertRaises(ValueError):
            run(*([step("data.profile", csv_text="x\n1")] * 7))
        large = step("document.write", title="First", body="x" * 55_000)
        copies = [step("document.write", title="Copy", body=ref(0, "data", "text"))] * 4
        with self.assertRaisesRegex(ValueError, "Step 4.*input budget"):
            run(large, *copies)
        with patch.object(registry, "execute", return_value={"result": "a" * 500_000}):
            with self.assertRaisesRegex(ValueError, "Step 0.*result budget"):
                run(large)


if __name__ == "__main__":
    unittest.main()
