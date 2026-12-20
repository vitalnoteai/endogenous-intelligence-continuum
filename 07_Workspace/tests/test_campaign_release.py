"""Integration checks for the released service skill and 90-entry comparison."""
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bridge.registry import execute
from bridge.continuum.service_campaign import NAMES, ROOT, _reviewed_matrix
from bridge.continuum.campaign_store import load_record


class CampaignRelease(TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        state=patch.dict(os.environ,EIC_STATE_DIR=folder.name)
        state.start()
        self.addCleanup(state.stop)

    def run_case(self,**args):
        return execute("eic.campaigns",args)["result"]["data"]

    def test_replay_and_local_calibration(self):
        viewed=self.run_case(domain=NAMES[0],campaign=1)
        self.assertEqual(len(viewed["matrix"]),30)
        self.assertEqual(len(viewed["artifact"]["plans"]),6)
        self.assertTrue(all("source" in module for module in viewed["artifact"]["plans"]))
        self.assertEqual(viewed["state"],"replayed")
        fresh=self.run_case(domain=NAMES[0],mode="New workload",campaign=1)
        self.assertNotEqual(viewed["source"],fresh["source"])
        self.assertNotIn("matrix",fresh)
        self.assertEqual(viewed["probe_plan"],fresh["probe_plan"])
        self.assertEqual(fresh["decision"]["native"]["violations"],0)
        local=self.run_case(domain=NAMES[25],mode="New installation")
        for district in local["artifact"]["plans"]:
            self.assertEqual(len(district["point"]),8)
            self.assertEqual(len(district["intervals"]),8)
        args=dict(domain=NAMES[25],mode="New workload",installation_run=local["run"])
        next_job=self.run_case(**args)
        self.assertNotEqual(next_job["source"],local["source"])
        self.assertEqual(next_job["probe_plan"],local["probe_plan"])
        self.assertIsNone(next_job["training"])
        record=execute("eic.memory",dict(run=next_job["run"]))["result"]["data"]
        self.assertEqual(record["dependencies"],[local["run"]])
        self.assertNotIn("matrix",record["result"])
        for change in [dict(domain=NAMES[20]),dict(site=2),dict(project="other"),
                       dict(mode="Reviewed case"),dict(installation_run=next_job["run"])]:
            with self.assertRaises(ValueError):
                self.run_case(**dict(args,**change))

    def test_frozen_route_matches_release_on_all_services(self):
        from verification.p8.author import author
        from bridge.continuum.service_campaign import _solve
        records=load_record(ROOT/"results"/"3"/"seal.json")["domains"]
        for j,name in enumerate(NAMES):
            f=name[:3]
            site=j%3
            program=records[f]["child"][str(site)]
            task=author.generate(author.entropy("held-3"),3,"held",f,j,site,author.entropy("layout"))
            case,artifact,rows=_solve(author,task,program)
            self.assertEqual(len(artifact["plans"]),6)
            self.assertEqual(len(rows),case["queries"])
            self.assertEqual(case["native"]["violations"],0)
        self.assertEqual(len(NAMES),30)

    def test_reviewed_display_rejects_changed_prices_and_missing_votes(self):
        summary=load_record(ROOT/"summary.json")
        reviews=load_record(ROOT/"review"/"evidence"/"summary.json")
        _reviewed_matrix(summary,reviews)
        with self.assertRaises(ValueError):
            _reviewed_matrix(summary,reviews[:-1]+reviews[:1])
        summary["D21"][1]["parent_saving"]+=.01
        with self.assertRaises(ValueError):
            _reviewed_matrix(summary,reviews)

    def test_every_comparison_is_bound_to_a_named_service(self):
        summary=load_record(ROOT/"summary.json")
        self.assertEqual(set(summary),{s[:3] for s in NAMES})
        for domain,rows in summary.items():
            self.assertEqual([r["campaign"] for r in rows],[1,2,3])
            self.assertEqual({r["calibrated_site"] for r in rows},{1,2,3})
            for row in rows:
                self.assertGreater(row["original_saving"],.10)
                self.assertGreater(row["parent_saving"],.10)
                self.assertGreater(row["external_saving"],-.05)
                self.assertEqual(row["complete_optimal_services"],384)
