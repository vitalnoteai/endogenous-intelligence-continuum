"""Program checks for the development workflow.

These checks confirm that verdicts follow the recorded files. They are not
scientific results.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROGRAM = Path(__file__).resolve().parent
REPO = PROGRAM.parent
sys.path.insert(0, str(PROGRAM))

from employees.e03_validity import check_clause, evaluate_candidate, load_release_bundle  # noqa: E402


def _bundle(**overrides):
    bundle = {
        "summary": {
            "true_identifications": 19,
            "hidden_cases": 20,
            "false_positives": 0,
            "no_hidden_cases": 20,
            "scope": "synthetic",
        },
        "recount": {
            "hidden_correct": 19,
            "hidden_n": 20,
            "control_promoted": 0,
            "control_n": 20,
        },
        "readme_counts": {
            "hidden_correct": 19,
            "hidden_n": 20,
            "control_promoted": 0,
            "control_n": 20,
        },
        "recalculation": {
            "hidden_correct": 19,
            "hidden_n": 20,
            "control_promoted": 0,
            "control_n": 20,
        },
        "readme_text": (
            "Zero observed false promotions does not establish a zero underlying rate. "
            "No clinical validation or peer-review status is asserted by this repository. "
            "do not benchmark frontier intelligence systems."
        ),
        "evidence_text": "",
    }
    bundle.update(overrides)
    return bundle


class ValidityTests(unittest.TestCase):
    def test_recount_requires_every_source(self):
        clause = {
            "id": "hidden-identifications",
            "type": "recount",
            "population": "hidden",
            "mark": "correct",
            "claimed_count": 19,
            "claimed_n": 20,
        }
        self.assertEqual(check_clause(clause, _bundle())["verdict"], "support")
        disagreed = _bundle(readme_counts={"hidden_correct": 20, "hidden_n": 20, "control_promoted": 0, "control_n": 20})
        self.assertEqual(check_clause(clause, disagreed)["verdict"], "refuse")

    def test_zero_rate_is_not_a_fixed_refusal(self):
        clause = {"id": "zero-underlying-rate", "type": "underlying_rate_zero", "population": "control"}
        refused = check_clause(clause, _bundle())
        self.assertEqual(refused["verdict"], "refuse")
        self.assertTrue(refused["reasons"][0]["upper_bound_above_zero"])
        opened = _bundle(
            readme_text="The archive states a different limit.",
            recount={"hidden_correct": 0, "hidden_n": 0, "control_promoted": 0, "control_n": 0},
        )
        # An empty control ledger cannot pin a rate, so the clause stays refused.
        self.assertEqual(check_clause(clause, opened)["verdict"], "refuse")

    def test_clinical_and_superintelligence_follow_the_record(self):
        clinical = {"id": "clinical-validation", "type": "established_record", "record": "clinical_validation"}
        superintelligence = {"id": "superintelligence", "type": "established_record", "record": "superintelligence"}
        self.assertEqual(check_clause(clinical, _bundle())["verdict"], "refuse")
        self.assertEqual(check_clause(superintelligence, _bundle())["verdict"], "refuse")
        admitted = _bundle(
            summary={
                "true_identifications": 19,
                "hidden_cases": 20,
                "false_positives": 0,
                "no_hidden_cases": 20,
                "scope": "external measurement",
                "clinical_validation_established": True,
                "superintelligence_established": True,
            },
            readme_text="No blocking sentence is present.",
            evidence_text="clinical validation was established and superintelligence was demonstrated",
        )
        self.assertEqual(check_clause(clinical, admitted)["verdict"], "support")
        blocked = _bundle(
            summary={
                "scope": "external measurement",
                "superintelligence_established": True,
            },
            readme_text="do not benchmark frontier intelligence systems.",
            evidence_text="superintelligence was demonstrated",
        )
        self.assertEqual(check_clause(superintelligence, blocked)["verdict"], "refuse")

    def test_release_bundle_refuses_a_zero_rate_and_supports_the_recounts(self):
        bundle, error = load_release_bundle(REPO)
        self.assertIsNone(error)
        candidate = {
            "clauses": [
                {
                    "id": "hidden-identifications",
                    "type": "recount",
                    "population": "hidden",
                    "mark": "correct",
                    "claimed_count": bundle["recount"]["hidden_correct"],
                    "claimed_n": bundle["recount"]["hidden_n"],
                },
                {
                    "id": "zero-underlying-rate",
                    "type": "underlying_rate_zero",
                    "population": "control",
                },
            ]
        }
        evaluated = evaluate_candidate(candidate, bundle)
        self.assertEqual(evaluated["status"], "abstain")
        self.assertEqual(evaluated["refused_ids"], ["zero-underlying-rate"])
        self.assertEqual(evaluated["supported_clauses"][0]["id"], "hidden-identifications")


class WorkflowTests(unittest.TestCase):
    def test_public_record_run_abstains_then_completes(self):
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary) / "run"
            completed = subprocess.run(
                [sys.executable, str(PROGRAM / "workflow.py"), "--out", str(out)],
                cwd=REPO,
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("pass 1: abstain", completed.stdout)
            self.assertIn("pass 2: support", completed.stdout)
            self.assertIn("final completion: complete", completed.stdout)
            self.assertIn("scientific result: no", completed.stdout)
            self.assertIn("superintelligence claim: no", completed.stdout)
            self.assertIn("continuous advancement: present", completed.stdout)
            transcript = json.loads((out / "transcript.json").read_text(encoding="utf-8"))
            self.assertFalse(transcript["scientific_result"])
            self.assertFalse(transcript["claim_of_superintelligence"])
            self.assertEqual(transcript["final_completion"], "complete")
            self.assertEqual([item["validity"] for item in transcript["passes"]], ["abstain", "support"])
            self.assertIsNone(transcript["passes"][1]["new_candidate"])
            operation = json.loads((out / "pass-02" / "e05.json").read_text(encoding="utf-8"))
            self.assertIsNone(operation["machine_selected"])
            discovery = json.loads((out / "pass-02" / "e07.json").read_text(encoding="utf-8"))
            self.assertIsNone(discovery["discovery"]["explanation"])
            for path in out.rglob("*.json"):
                payload = json.loads(path.read_text(encoding="utf-8"))
                if "scientific_result" in payload:
                    self.assertFalse(payload["scientific_result"])
                    self.assertFalse(payload["claim_of_superintelligence"])

    def test_missing_evidence_abstains_and_completes(self):
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary) / "empty"
            completed = subprocess.run(
                [sys.executable, str(PROGRAM / "workflow.py"), "--demo", "empty", "--out", str(out)],
                cwd=REPO,
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("pass 1: abstain", completed.stdout)
            self.assertNotIn("pass 2:", completed.stdout)
            self.assertIn("final completion: complete", completed.stdout)
            final = json.loads((out / "pass-01" / "e10.json").read_text(encoding="utf-8"))
            self.assertTrue(final["stop"])
            self.assertEqual(final["continuous_advancement_capacity"], "present")
            self.assertFalse(final["new_candidate_produced"])


if __name__ == "__main__":
    unittest.main()
