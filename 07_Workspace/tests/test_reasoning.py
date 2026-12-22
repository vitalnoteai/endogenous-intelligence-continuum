"""Cross-fit the recorded panel and challenge the learner on new, unrelated tasks."""
from contextlib import closing
from copy import deepcopy
import json
import os
import random
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from bridge.continuum import control, reflection
from bridge.continuum.journal import Journal
from bridge.continuum.reasoning import engine, infer_new
from bridge.continuum.reasoning.collection import collection
from bridge.continuum.reasoning.evidence import Study, folds, packet, receipts
from bridge.continuum.reasoning.execution import Scene, expression
from bridge.continuum.reasoning.induction import evaluate, learn, mask, structure
from bridge.kit.engine import digest
from bridge.registry import execute
from bridge.server import app
from signed_in import signed


def call(skill, **kwargs):
    return execute("eic." + skill, kwargs)["result"]["data"]


def batch(offset=0, distinguish=False, noisy=False):
    examples = []
    for i in range(12):
        nodes = [f"k{j}" for j in range(5 + offset + i)]
        facts = dict(inspected=["k1", "k2"], approved=["k2", "k3"] if distinguish else ["k1", "k2"])
        answers = dict(release=["k2"] if distinguish else ["k1", "k2"])
        if noisy:
            answers["release"] = [nodes[-1]]
        examples.append(dict(group=f"batch-{offset+i}", nodes=nodes, facts=facts,
                             links={}, start=[], answers=answers))
    return dict(fields=["inspected", "approved"], relations=[], goals=["release"], examples=examples)


def chain(n, first, reverse=False):
    nodes = [f"part{i}" for i in range(n)]
    edges = [list(edge) for edge in zip(nodes, nodes[1:])]
    edges.append([nodes[1], nodes[0]])
    if reverse:
        edges = [p[::-1] for p in edges]
    return dict(nodes=nodes, facts=dict(missing=[nodes[first], nodes[-1]]),
                links=dict(next=edges), start=nodes[:1])


class ReasoningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        env = patch.dict(os.environ, EIC_STATE_DIR=tmp.name)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.study = call("reason", project="panel")

    def test_all_sources_are_matched_and_aliases_never_cross_the_split(self):
        report = self.study
        self.assertEqual(report["state"], "trial")
        self.assertEqual(len(report["split"]), 28)
        self.assertEqual(len(report["sources"]), 63)
        self.assertEqual([r["domain"] for r in report["domains"]], [f"D{i:02}" for i in range(1, 31)])
        self.assertEqual(sum(r["meters"] for r in report["domains"]), 194)
        self.assertEqual(len({r["fold"] for r in report["domains"][1:4]}), 1)
        for row in report["domains"]:
            self.assertEqual(row["pair_matches"], 4)
            self.assertEqual(row["meter_matches"], row["meter_tests"])
        score = report["score"]
        self.assertEqual(score["n"], 702)
        self.assertEqual(score["matches"], score["n"])
        self.assertLess(score["cold_matches"], score["matches"])
        self.assertLess(score["initial_matches"], score["matches"])
        self.assertGreater(score["composed"], 0)
        for fold in report["folds"]:
            self.assertEqual(digest(fold["code"]), fold["hash"])
            for attempts in fold["rounds"].values():
                self.assertGreater(attempts[0]["misses"], 0)
                self.assertEqual(attempts[-1]["misses"], 0)
                self.assertGreater(attempts[-1]["examples"], attempts[0]["examples"])
            for group in fold["tests"].values():
                for entry in group:
                    self.assertTrue(entry[entry["preferred"]]["exact"])
                    self.assertLessEqual(entry[entry["preferred"]]["visits"], report["budget"])
        memory = call("memory", project="panel", run=report["run"])
        kinds = [e["kind"] for e in memory["events"]]
        self.assertEqual(kinds.count("sealed"), 4)
        self.assertLess(max(i for i, k in enumerate(kinds) if k == "sealed"), kinds.index("checked"))
        with patch.object(engine, "search", side_effect=AssertionError("rescored")):
            self.assertEqual(report, call("reason", project="panel"))
        with closing(Journal("panel")) as journal:
            self.assertEqual(journal.library(), [])

    def test_worker_sees_only_anonymous_discovery_records(self):
        studies, catalog, _ = receipts()
        study = studies["outcomes"]
        division = folds(catalog)
        train = [r for r in study.rows if division[r.group] != 2]
        held = [r for r in study.rows if division[r.group] == 2]
        self.assertFalse(set(r.group for r in train).intersection(r.group for r in held))
        wire = packet(study, train, engine.BUDGET)
        self.assertEqual(len(wire["examples"]), 2 * len(train))
        self.assertNotIn('"', json.dumps(list(wire.values())))
        for r in held:
            r.answers = [[]] * 4
        self.assertEqual(wire, packet(study, train, engine.BUDGET))
        baseline = learn(wire)
        # The control should find the same answers if goals are presented in reverse.
        for row in train:
            row.answers = list(reversed(row.answers))
        swapped = learn(packet(study, train, engine.BUDGET))
        self.assertEqual([e[e["preferred"]]["graph"] for e in baseline],
                         [e[e["preferred"]]["graph"] for e in swapped[::-1]])
        self.assertNotEqual([r["order"] for r in baseline], [1, 2, 3, 4])

    def test_domain_replay_filtered_meter_and_new_comparison(self):
        client = signed(TestClient(app, base_url="http://127.0.0.1"))
        args = dict(project="panel", method=self.study["run"])
        data = client.post("/api/skills/eic.infer", json=dict(**args, domain="D17")).json()["result"]["data"]
        self.assertEqual(data["fold"], self.study["domains"][16]["fold"])
        focus = call("infer", **args, domain="D17", meter=data["meters"][-1]["meter"])
        self.assertEqual(len(focus["meters"]), 1)
        steps = focus["meters"][0]["results"]["dependencies"]["trace"]
        self.assertTrue(any(s["rounds"] for s in steps))
        raw = dict(measures=[dict(endpoint="space", direction="higher", reference=11, probe=41),
                             dict(endpoint="wait", direction="lower", reference=1.2, probe=2.4),
                             dict(endpoint="count", direction="lower", reference=0, probe=0)])
        result = call("infer", **args, case=json.dumps(raw))
        self.assertEqual(result["results"]["gains"]["members"], ["space"])
        self.assertEqual(result["results"]["losses"]["members"], ["wait"])
        self.assertEqual(result["results"]["ties"]["members"], ["count"])
        self.assertEqual(result["results"]["tradeoff"]["count"], 3)
        with self.assertRaises(ValueError):
            call("infer", **args, case=json.dumps(dict(**raw, answers={})))
        # A single dissenting fold blocks every answer for this new case.
        disagreement = deepcopy(self.study)
        disagreement["folds"][0]["code"]["outcomes"][0] = ["all"]
        self.assertEqual(infer_new(disagreement, json.dumps(raw))["state"], "abstained")

    def test_fresh_evidence_corrects_shortcut_and_retires_descendants(self):
        project = "new"
        first = call("reason", project=project, examples=json.dumps(batch()))
        case = json.dumps(dict(nodes=["b", "z", "v"], facts=dict(inspected=["z", "v"], approved=["b", "v"]),
                               links={}, start=[]))
        early = call("infer", project=project, method=first["run"], case=case)
        self.assertEqual(early["results"]["release"]["members"], ["z", "v"])
        new = call("reason", project=project, examples=json.dumps(batch(12, True)))
        self.assertEqual(new["state"], "trial")
        self.assertEqual(new["history"], 12)
        self.assertGreater(new["reused"], 0)
        self.assertGreater(new["incumbent"]["failures"], 0)
        self.assertIn(early["run"], new["retired"])
        self.assertFalse(call("memory", project=project, run=early["run"])["metadata"]["valid"])
        latest = call("infer", project=project, method=new["run"], case=case)
        self.assertEqual(latest["results"]["release"]["members"], ["v"])
        self.assertNotEqual(new["folds"][0]["code"], first["folds"][0]["code"])
        with self.assertRaisesRegex(ValueError, "active"):
            call("infer", project=project, method=first["run"], case=case)
        with self.assertRaisesRegex(ValueError, "Previously"):
            call("reason", project=project, examples=json.dumps(batch()))
        retired = call("revise", project=project, method=first["run"])
        self.assertIn(new["run"], retired["withdrawn"])
        self.assertIn(latest["run"], retired["withdrawn"])
        with self.assertRaisesRegex(ValueError, "withdrawn"):
            call("infer", project=project, method=new["run"], case=case)

    def test_unrepresentable_labels_cannot_be_memorized(self):
        initial = call("reason", project="noise", examples=json.dumps(batch()))
        noisy = call("reason", project="noise", examples=json.dumps(batch(16, noisy=True)))
        self.assertEqual(noisy["state"], "held")
        self.assertLess(noisy["score"]["matches"], noisy["score"]["n"])
        for report in (initial, noisy):
            with self.assertRaisesRegex(ValueError, "active"):
                call("infer", project="noise", method=report["run"], case="{}")

    def test_reversed_edges_cycles_and_new_sizes(self):
        for reverse in (False, True):
            project = "reverse" if reverse else "forward"
            raw = dict(fields=["missing"], relations=["next"], goals=["blocker"], examples=[])
            for n in range(7, 19):
                k = n // 2
                raw["examples"].append(dict(**chain(n, k, reverse), group=str(n), answers=dict(blocker=[f"part{k}"])))
            report = call("reason", project=project, examples=json.dumps(raw))
            self.assertEqual(report["state"], "trial")
            unseen = chain(54, 32, reverse)
            random.Random(83).shuffle(unseen["nodes"])
            result = call("infer", project=project, method=report["run"], case=json.dumps(unseen))
            self.assertEqual(result["results"]["blocker"]["members"], ["part32"])
            self.assertGreater(max(step["rounds"] for step in result["results"]["blocker"]["trace"]), 30)

    def test_review_uses_the_study_and_vetoes_faster_but_less_accurate_search(self):
        project = "practice"
        study = call("reason", project=project)
        with closing(Journal(project)) as journal:
            journal.begin("review-test")
            default = dict(matches=12, max_error=0, mean_error=0, train_error=0, visits=11, projections=3)
            alternative = dict(default, mean_error=0.002, max_error=0.003, visits=3)
            decision = dict(learned=alternative, unguided=default, decision="prefer learned order")
            review = reflection.review(journal, default, alternative, decision)
            self.assertTrue(review["strategy"]["tradeoff"])
            self.assertTrue(review["veto"])
            self.assertEqual(decision["decision"], "restore default")
            self.assertEqual(review["strategy"]["gains"], ["search_work"])
        trials = []
        for seed in range(3):
            rng = random.Random(seed)
            data = [f"p,q,result{seed}"]
            for _ in range(48):
                x, y = rng.uniform(-4, 4), rng.uniform(-4, 4)
                data.append(f"{x},{y},{x*y*3+1}")
            trial = call("learn", project=project, csv_text="\n".join(data), probes=0)
            self.assertEqual(trial["review"]["method"], study["run"])
            trials.append(trial)
        self.assertEqual(trials[1]["comparison"]["decision"], "prefer learned order")
        self.assertTrue(trials[2]["comparison"]["used_history"])
        parents = call("memory", project=project, run=trials[2]["run"])["dependencies"]
        self.assertIn(study["run"], parents)
        removal = call("revise", project=project, method=study["run"])
        self.assertIn(trials[2]["run"], removal["withdrawn"])
        self.assertNotIn(trials[0]["run"], removal["withdrawn"])

    def test_isomorphic_overlap_invalid_data_and_cancellation(self):
        data = batch()
        clone = deepcopy(data["examples"][0])
        clone["group"] = "renamed"
        clone["nodes"].reverse()
        data["examples"].append(clone)
        with self.assertRaisesRegex(ValueError, "indistinguishable"):
            collection(json.dumps(data))
        with self.assertRaises(ValueError):
            collection('{"goals":[], "goals":[]}')
        with control.session("a" * 32):
            control.status("a" * 32, stop=True)
            with self.assertRaises(control.Stopped):
                call("reason", project="stopped")
        self.assertFalse(call("memory", project="stopped")["rows"])

    def test_tampered_records_cannot_grant_authority(self):
        data = call("reason", project="tainted", examples=json.dumps(batch()))
        with closing(Journal("tainted")) as s:
            s.db.db.execute("UPDATE results SET body='{}' WHERE run=?", (data["run"],))
        with self.assertRaisesRegex(ValueError, "integrity"):
            call("infer", project="tainted", method=data["run"], case="{}")
        with patch("bridge.continuum.reasoning.receipts", return_value=({}, {}, {"changed": "invalid"})):
            with self.assertRaisesRegex(ValueError, "changed"):
                call("infer", project="panel", method=self.study["run"], domain="D01")

    def test_invalid_programs_and_two_evaluators(self):
        study = Study(["a"], ["r"], ["g"], [])
        for code in (["python", "file"], ["when", ["none"], ["field", -1]], ["current"],
                     ["step", [0], -1, ["all"]], ["repeat", ["field", 0], ["repeat", ["all"], ["none"]]]):
            with self.assertRaises(ValueError):
                expression(code, study)
        rng = random.Random(93)
        for _ in range(20):
            raw = [15, [[1, 4, 8]], [[[rng.randrange(15), rng.randrange(15)] for _ in range(60)]]]
            for f in self.study["folds"]:
                for graph in f["code"]["lineage"]:
                    # Use both edge slots and fill the original field schema with random memberships.
                    scene = [15, [rng.sample(range(15), 3) for _ in range(43)], raw[2] * 2]
                    actual = Scene(scene).run(graph, [1])
                    self.assertEqual(mask(actual), evaluate(graph, structure(scene), mask([1])))


if __name__ == "__main__":
    unittest.main()
