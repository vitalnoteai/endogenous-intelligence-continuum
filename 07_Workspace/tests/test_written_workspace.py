"""Local project binding, trace re-opening, export and rejected revisions."""
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import os

from bridge.registry import execute


class WorkspaceProject(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patcher = patch.dict(os.environ, EIC_STATE_DIR=folder.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_project(self, **args):
        return execute("eic.projects",args)["result"]["data"]

    def test_unchanged_goal_and_revision_history(self):
        original = self.run_project()
        revision = self.run_project(initial=original["run"], brief="The upper limit on total span is 165.")
        self.assertEqual(revision["documents"],{})
        self.assertEqual(revision["answer"]["trace"]["revision"]["changed"],["total:span:high"])
        self.assertEqual(revision["answer"]["artifact"]["content"],"id,medium,span\nCliff,oil,110\nFern,ink,50\n")
        held = self.run_project(initial=original["run"],brief="Keep total span below 10.")
        self.assertEqual(held["state"],"held")
        self.assertIsNone(held["answer"]["artifact"])
        for item in (revision,held):
            record = execute("eic.memory",dict(run=item["run"]))["result"]["data"]
            self.assertEqual(record["dependencies"],[original["run"]])
            self.assertEqual(record["result"],item)
        self.assertEqual(execute("eic.memory",dict(run=original["run"]))["result"]["data"]["result"],original)

    def test_avoid_silent_example_defaults_and_cross_project_links(self):
        original = self.run_project()
        change = "The total span cannot exceed 120."
        for args in [dict(initial=original["run"]),dict(brief=change),dict(documents="{}"),dict(brief=" "),
                     dict(brief=change,documents='{"a":1,"a":2}'),
                     dict(project="other",initial=original["run"],brief=change)]:
            with self.assertRaises(ValueError):
                self.run_project(**args)

    def test_user_supplied_files(self):
        case = self.run_project(brief="Pick two pieces. Minimize total price. Deliver result.csv with fields id and price.",
            documents='{"inventory.csv":"id,price\\nTeak,42\\nPine,16\\nAlder,20\\n"}')
        self.assertEqual(case["answer"]["artifact"]["content"],"id,price\nAlder,20\nPine,16\n")
