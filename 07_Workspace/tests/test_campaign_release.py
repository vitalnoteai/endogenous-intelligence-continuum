"""Planning the thirty simulated services from few measurements."""
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bridge.registry import execute
from bridge.continuum import service_models
from bridge.continuum.service_campaign import NAMES, _calibrated, _solve


class Services(TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        state=patch.dict(os.environ,EIC_STATE_DIR=folder.name)
        state.start()
        self.addCleanup(state.stop)

    def run_case(self,**args):
        return execute("eic.campaigns",args)["result"]["data"]

    def test_repeatable_jobs_and_local_calibration(self):
        viewed=self.run_case(domain=NAMES[0])
        self.assertEqual(viewed["decision"],self.run_case(domain=NAMES[0])["decision"])
        self.assertEqual(len(viewed["artifact"]["plans"]),6)
        self.assertTrue(all("source" in module for module in viewed["artifact"]["plans"]))
        fresh=self.run_case(domain=NAMES[0],mode="New workload")
        self.assertNotEqual(viewed["source"],fresh["source"])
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
        for change in [dict(domain=NAMES[20]),dict(site=2),dict(project="other"),
                       dict(mode="Repeatable job"),dict(installation_run=next_job["run"])]:
            with self.assertRaises(ValueError):
                self.run_case(**dict(args,**change))

    def test_learned_probes_plan_every_service_at_every_installation(self):
        """The simulator, not the planner, decides whether the finished plan is the best one."""
        for j,name in enumerate(NAMES):
            f=name[:3]
            for site in range(3):
                program,general,known,wiring=_calibrated(f,site)
                self.assertTrue(known)
                self.assertLess(len(program["probes"]),0.5*len(general["probes"]))
                task=service_models.generate(b"test"*8,1,"held",f,j,site,wiring)
                case,artifact,rows=_solve(service_models,task,program)
                self.assertEqual((len(artifact["plans"]),len(rows),case["native"]["violations"]),(6,case["queries"],0))
        self.assertEqual(len(NAMES),30)
