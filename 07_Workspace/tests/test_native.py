"""Controller tests use recorded fixtures. Only the optional smoke test executes a source package."""
from contextlib import closing
from copy import deepcopy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bridge import research
from bridge.continuum import control
from bridge.continuum.journal import Journal
from bridge.continuum.native import cycle, methods
from bridge.continuum.native.panel import Panel, source_file
from bridge.kit.engine import digest
from bridge.registry import execute


class FixturePanel:
    """Repeat fixed values in controller tests, without claiming new empirical evidence."""

    def __init__(self):
        path = Path(__file__).resolve().parents[1] / "verification/continuum/native-order.json"
        cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
        self.fixture = {r["domain"]: r for r in cases}
        checkpoint = json.loads(research._read(research.PHASE + "/checkpoint.json"))
        self.entries = {}
        for d in checkpoint["domains"]:
            rows = d["mechanism_diagnostic"]["directionally_interpreted_observations"]
            self.entries[d["domain"]] = dict(kernel=d["kernel_sha256"],
                                              goals={r["endpoint"]: r["direction"] for r in rows})
        self.fingerprint = digest(self.entries)
        self.failure = None

    def run(self, batches, stage, *, workers, on_result):
        for d, request in batches.items():
            seed, dose = request[0]
            row = deepcopy(self.fixture[d])
            row.update(seed=seed, dose=dose)
            on_result(d, [row])
            if self.failure:
                raise self.failure


def call(skill, **kwargs):
    return execute("eic." + skill, kwargs)["result"]["data"]


class NativeTests(unittest.TestCase):
    def test_controller_seal_reuse_stops_failures_and_lineage(self):
        fixture = FixturePanel()
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder), \
                patch.object(cycle, "Panel", return_value=fixture):
            first = call("native")
            self.assertTrue(first["complete"])
            self.assertEqual(first["executions"], 240)
            self.assertEqual(first["covered"], 30)
            self.assertEqual(first["state"], "trial")
            self.assertEqual(len(first["board"]), 42)
            self.assertEqual(len({first["split"][d] for d in ("D02", "D03", "D04")}), 1)
            self.assertEqual(first["scores"]["candidate"], dict(matches=101, n=101, abstained=0))
            self.assertEqual(first["seal"], digest([first["candidate"], first["forecasts"]]))
            events = call("memory", run=first["run"])["events"]
            plans = [e for e in events if e["kind"] == "experiment-plan"]
            sealed, = (e for e in events if e["kind"] == "sealed-native")
            self.assertLess(plans[-2]["seq"], sealed["seq"])
            self.assertLess(sealed["seq"], plans[-1]["seq"])
            self.assertEqual(plans[-1]["stage"], "Fresh replication")
            self.assertEqual(sealed["forecasts"], first["forecasts"])
            for d, rows in first["observations"].items():
                self.assertEqual(rows[-1]["dose"], rows[-2]["dose"])
                self.assertEqual(rows[-1]["phase"], "confirmation")
            for failure, state in [(control.Stopped("stop"), "stopped"), (ValueError("bad pair"), "incomplete")]:
                fixture.failure = failure
                result = call("native")
                self.assertEqual(result["state"], state)
                self.assertFalse(result["complete"])
                self.assertEqual(result["pairs"], 1)
                self.assertNotIn("scores", result)
            fixture.failure = None
            repeat = call("native")
            self.assertEqual(repeat["incumbent"], first["run"])
            self.assertEqual(repeat["previous"], first["run"])
            self.assertEqual(repeat["state"], "held")
            self.assertEqual(repeat["progress"][0]["round"], 2)
            self.assertTrue(call("memory", run=first["run"])["active"])
            with closing(Journal("local")) as journal:
                self.assertEqual(journal.db.db.execute("SELECT count(*) FROM exposures WHERE scope=?",
                                                       ("native-" + cycle.BUNDLE,)).fetchone()[0], 300)
                self.assertEqual(journal.library(), [])
            withdrawn = call("revise", method=first["run"])["withdrawn"]
            self.assertIn(repeat["run"], withdrawn)
            self.assertFalse(call("memory", run=first["run"])["active"])

    def test_abstention_loss_and_incumbent_tie_do_not_pass(self):
        truth = {"a": {"z": "gain"}}
        miss = {"a": {"z": "loss"}}
        blank = {"a": {"z": None}}
        for other in (miss, blank):
            scores, ok = methods.verdict(dict(first=miss, last_observation=truth, candidate=other), truth)
            self.assertFalse(ok)
            self.assertEqual(scores["candidate"]["matches"], 0)
        scores, ok = methods.verdict(dict(first=miss, last_observation=miss, candidate=blank), truth)
        self.assertFalse(ok)
        for prior, decision in [(truth, False), (miss, True)]:
            _, ok = methods.verdict(dict(first=miss, last_observation=miss, candidate=truth, incumbent=prior), truth)
            self.assertEqual(ok, decision)
        with self.assertRaisesRegex(ValueError, "coverage"):
            methods.assess({"a": {}}, truth)

    def test_controls_use_measurements_and_previous_errors(self):
        row = dict(dose=1, events={"test": dict(response="ties")})
        self.assertEqual(methods.next_dose("D05", [row], 0)[0], 1.5)
        row["events"]["test"]["response"] = "losses"
        self.assertEqual(methods.next_dose("D05", [row], 0)[0], .5)
        self.assertEqual(methods.next_dose("D05", [row], 1)[0], 1)
        self.assertEqual(methods.next_dose("D08", [row], 0)[0], 1)

    def test_series_commits_individually_stops_and_links_summary(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, EIC_STATE_DIR=folder), \
                patch.object(cycle, "Panel", return_value=FixturePanel()) as source:
            for invalid in (0, 6):
                with self.assertRaises(ValueError):
                    call("native", cycles=invalid)
            self.assertFalse(source.called)
            series = call("native", cycles=2)
            first, second = series["cycles"]
            self.assertEqual(series["state"], "complete")
            self.assertEqual(series["executions"], 480)
            self.assertEqual(series["completed"], 2)
            self.assertEqual(second["previous"], first["run"])
            self.assertEqual(second["incumbent"], first["run"])
            self.assertEqual(second["state"], "held")
            memory = call("memory", run=series["run"])
            self.assertEqual(set(memory["dependencies"]), {first["run"], second["run"]})
            self.assertEqual(memory["result"], series)
            source.side_effect = [FixturePanel(), control.Stopped("test stop")]
            stopped = call("native", cycles=3)
            self.assertEqual(stopped["completed"], 1)
            self.assertEqual(stopped["state"], "stopped")
            self.assertEqual(stopped["cycles"][0]["previous"], second["run"])
            self.assertTrue(call("memory", run=first["run"])["active"])
            withdrawn = call("revise", method=first["run"])["withdrawn"]
            self.assertIn(stopped["run"], withdrawn)
            self.assertIn(series["run"], withdrawn)

    def test_failure_on_missing_or_wrong_source_never_returns_a_replay(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "source.zip"
            with patch.dict(os.environ, EIC_NATIVE_ARCHIVE=str(path), EIC_STATE_DIR=folder):
                with self.assertRaisesRegex(ValueError, "EIC_NATIVE_ARCHIVE"):
                    call("native")
                path.write_bytes(b"corrupt")
                with self.assertRaisesRegex(ValueError, "size"):
                    call("native")
                self.assertEqual(list(Path(folder).iterdir()), [path])

    @unittest.skipUnless(source_file().is_file(), "Original local ZIP unavailable")
    def test_real_archive_and_a_reversed_pair(self):
        panel = Panel()
        self.assertEqual(len(panel.archives), 28)
        self.assertEqual(sum(len(v["goals"]) for v in panel.entries.values()), 101)
        normal, = panel.execute("D02", [[5277001, .5]])
        reversed_pair, = panel.execute("D02", [[5277001, .5]], reverse=True)
        for arm in ("reference", "probe"):
            self.assertEqual(normal[arm], reversed_pair[arm])
