"""Box 12. Overturning, reopening at any depth, crashes and damage, all through the chart's own actions."""
from pathlib import Path
import os
import random
import signal
import sqlite3
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.chart import Chart, ChartCorrupt, key
from eic.contracts import Claim, Verdict
from eic.evidence_gate import decide

WRITER = """
import sys
sys.path[:0] = [sys.argv[1], sys.argv[2]]
from eic.chart import Chart
from test_chart import verdict
chart, last = Chart(sys.argv[3]), ()
for i in range(10**6):
    last = (chart.save(verdict(i, last)),)
    print(last[0], flush=True)
"""


def verdict(number, depends=(), state="accepted", **limits):
    return Verdict(Claim("rule", dict(number=number), 0.0, tuple(depends)), state, True,
                   dict(cases=100, log_e_value=9.0, **limits), 100 if state == "accepted" else None)


class Living(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = str(Path(folder.name) / "chart.db")
        self.chart = self.open()

    def open(self):
        chart = Chart(self.path)
        self.addCleanup(chart.close)
        return chart

    def states(self, chart=None):
        return {b: (chart or self.chart).belief(b)["state"] for b in self.ids}

    def test_saves_proof_limits_links_and_gives_the_next_case_a_start(self):
        a = self.chart.save(verdict(1, where={"size": [1, 2]}), at=50)
        b = self.chart.save(verdict(2, [a]), at=500)
        again = self.open()
        self.assertEqual(again.belief(a)["limits"]["where"], {"size": [1, 2]})
        self.assertEqual(again.belief(b)["depends_on"], [a])
        self.assertEqual([x["id"] for x in again.held("rule")], [a, b])
        self.assertEqual(again.due(150), [a])
        self.assertGreater(again.before(verdict(1).claim), 0.99)
        self.assertEqual(again.before(verdict(9).claim), 0.0)
        self.assertIsNone(again.belief("never saved"))
        with self.assertRaises(KeyError):
            self.chart.save(verdict(3, ["never saved"]))

    def test_every_planted_bad_belief_is_undone_in_random_graphs(self):
        for seed in range(60_000, 60_040):
            rng = random.Random(seed)
            chart = Chart(":memory:")
            n = rng.randrange(20, 90)
            below = {i: rng.sample(range(i), min(i, rng.choice([0, 1, 1, 2, 3]))) for i in range(n)}
            for i in range(n):
                chart.save(verdict(i, [key(verdict(j).claim) for j in below[i]]))
            bad = set(rng.sample(range(n), 3))
            tainted = set()                     # worked out separately from the chart: parents come first
            for i in range(n):
                if i not in bad and any(j in bad or j in tainted for j in below[i]):
                    tainted.add(i)
            for i in sorted(bad, key=lambda _: rng.random()):
                if rng.random() < 0.5:
                    chart.retract(key(verdict(i).claim), "planted")
                else:
                    chart.save(verdict(i, [key(verdict(j).claim) for j in below[i]], "rejected"))
            for i in range(n):
                state = chart.belief(verdict(i).claim)["state"]
                # One already reopened by another's fall is then "rejected" rather than "retracted".
                self.assertIn(state, ("retracted", "rejected") if i in bad else
                              ("reopened",) if i in tainted else ("held",), seed)
            self.assertEqual(len(chart.held()), n - len(bad | tainted))
            chart.close()

    def test_rechecking_through_the_gate_undoes_planted_beliefs(self):
        """Planted beliefs do nothing on fresh cases. The good ones cut losses by about 40%."""
        def trial(claim, n, seed):
            rng = random.Random(seed)
            gain = 0.6 if claim.statement["number"] % 2 else 1.0
            return [(20 * rng.lognormvariate(0, 0.5) * gain, 20 * rng.lognormvariate(0, 0.5)) for _ in range(n)]
        good = [self.chart.save(verdict(i), at=0) for i in range(1, 41, 2)]
        bad = [self.chart.save(verdict(i), at=0) for i in range(0, 40, 2)]
        built = [self.chart.save(verdict(101 + 2 * i, [a, b]), at=10**6) for i, (a, b) in enumerate(zip(good, bad))]
        for name in self.chart.due(100):
            old = self.chart.belief(name)["claim"]
            self.chart.save(decide(Claim(**old), trial, seed=61_000), at=100)
        self.assertEqual({b["id"] for b in self.chart.held()}, set(good))
        self.assertTrue(all(self.chart.belief(b)["state"] == "reopened" for b in built))

    def test_a_long_chain_reopens_and_nothing_is_deleted(self):
        last, self.ids = (), []
        for i in range(1500):
            last = (self.chart.save(verdict(i, last)),)
            self.ids += last
        self.assertEqual(len(self.chart.retract(self.ids[0], "wrong")), 1500)
        self.assertEqual(self.chart.held(), [])
        self.assertEqual(len(self.open().history()), 1501)
        self.assertEqual([e["action"] for e in self.chart.history(self.ids[-1])], ["save", "retract"])
        for change in ("DELETE FROM log", "UPDATE log SET body='{}'"):
            with self.assertRaises(sqlite3.DatabaseError):
                self.chart._db.execute(change)

    def test_new_evidence_overturns_or_reopens_an_old_belief(self):
        a = self.chart.save(verdict(1))
        b = self.chart.save(verdict(2, [a]))
        c = self.chart.save(verdict(3))
        self.ids = (a, b, c)
        self.chart.save(verdict(4), overturns=[a])
        self.assertEqual(list(self.states().values()), ["retracted", "reopened", "held"])
        # Built on something no longer held: recorded, not held. Proven again on its own: held.
        self.assertEqual(self.chart.belief(self.chart.save(verdict(5, [a])))["state"], "reopened")
        self.chart.save(verdict(2))
        self.assertEqual(self.states()[b], "held")
        self.chart.save(verdict(2, state="unknown"))
        self.assertEqual(self.states()[b], "reopened")
        self.assertIsNone(self.chart.before(verdict(2).claim))
        self.assertEqual(self.chart.before(verdict(1).claim), 0.0)

    def test_support_can_never_be_circular(self):
        a = self.chart.save(verdict(1))
        b = self.chart.save(verdict(2, [a]))
        c = self.chart.save(verdict(3, [b]))
        for wrong in (lambda: self.chart.save(verdict(1, [c])), lambda: self.chart.save(verdict(1, [a])),
                      lambda: self.chart.save(verdict(4, [c]), overturns=[a]),
                      lambda: self.chart.retire(a, "same", into=c)):
            with self.assertRaises(ValueError):
                wrong()
        self.assertEqual(len(self.chart.history()), 3)

    def test_merge_and_retire(self):
        a = self.chart.save(verdict(1))
        self.assertEqual(self.chart.save(verdict(1)), a)
        self.assertEqual(len(self.chart.held()), 1)
        b = self.chart.save(verdict(2))
        c = self.chart.save(verdict(3, [b]))
        with self.assertRaises(ValueError):
            self.chart.retire(b, "adds nothing")
        self.chart.retire(b, "same as the first", into=a)
        self.ids = (a, b, c)
        self.assertEqual(list(self.states().values()), ["held", "retired", "held"])
        self.assertGreater(self.chart.before(verdict(2).claim), 0.99)
        self.chart.retract(a, "wrong")
        self.assertEqual(list(self.states(self.open()).values()), ["retracted", "retired", "reopened"])

    def test_a_retired_belief_shown_false_still_undoes_what_was_built_on_it(self):
        a, b = self.chart.save(verdict(1)), self.chart.save(verdict(2))
        c = self.chart.save(verdict(3, [b]))
        self.chart.retire(b, "same as the first", into=a)
        self.chart.save(verdict(2, state="rejected"))
        self.ids = (a, b, c)
        self.assertEqual(list(self.states().values()), ["held", "retracted", "reopened"])

    def test_two_users_see_each_others_changes(self):
        other = self.open()
        a = self.chart.save(verdict(1))
        b = other.save(verdict(2, [a]))
        self.chart.retract(a, "wrong")
        self.assertEqual(other.belief(b)["state"], "reopened")

    def test_survives_being_killed_while_writing(self):
        here = Path(__file__).resolve()
        for wait in (1, 7, 20, 40):
            path = f"{self.path}.{wait}"
            job = subprocess.Popen([sys.executable, "-c", WRITER, str(here.parents[1]), str(here.parent), path],
                                   stdout=subprocess.PIPE, text=True)
            seen = [job.stdout.readline().strip() for _ in range(wait)]
            os.kill(job.pid, signal.SIGKILL)
            seen += job.stdout.read().split()
            job.stdout.close()
            job.wait()
            chart = Chart(path)
            self.assertTrue(set(filter(None, seen)) <= {b["id"] for b in chart.held()})
            chart.save(verdict(-1))
            chart.close()

    def test_a_failed_write_leaves_nothing_behind(self):
        a = self.chart.save(verdict(1))
        with self.assertRaises(ValueError):
            self.chart.save(verdict(2, [a], bad=float("nan")))
        self.assertEqual(len(self.open().history()), 1)
        self.chart.save(verdict(3, [a]))

    def test_a_damaged_record_is_never_served(self):
        for i in range(5):
            self.chart.save(verdict(i))
        clean = Path(self.path).read_bytes()
        changes = ["UPDATE log SET body=replace(body, '\"number\":2', '\"number\":7')", "DELETE FROM log WHERE seq=3",
                   "DELETE FROM log WHERE seq=5", "UPDATE log SET hash=previous WHERE seq=5"]
        for change in changes:
            reader = self.open()
            db = sqlite3.connect(self.path)
            db.executescript(f"DROP TRIGGER no_change; DROP TRIGGER no_delete; {change};")
            db.close()
            with self.subTest(change):
                with self.assertRaises(ChartCorrupt):
                    Chart(self.path)
                for _ in range(2):
                    with self.assertRaises(ChartCorrupt):
                        reader.held()
            Path(self.path).write_bytes(clean)
        flipped = clean.replace(b'"number":3', b'"number":8')
        self.assertNotEqual(flipped, clean)
        for damaged in (flipped, clean[:len(clean) // 2], b"not a chart" * 500):
            Path(self.path).write_bytes(damaged)
            with self.assertRaises(ChartCorrupt):
                Chart(self.path)


if __name__ == "__main__":
    unittest.main()
