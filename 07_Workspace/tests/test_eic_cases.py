"""Work that consists of many cases: every case is read by itself, keeps the best result it has had, and what those have in common that have not responded is looked for in the data."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.eic import cases as C, program as P  # noqa: E402

FILES = ["out.npy", "table.csv", "said.json"]
MEASURE = """import numpy as np
def rows(): return np.load("data/true.npy")
def measure():
    return np.abs(np.load("out.npy") - rows()).sum(axis=1)"""
ONE = """import numpy as np, json
import pandas as pd
count = 0
def bump():
    global count
    count += 1
def main():
    true = np.load("data/true.npy"); bump()
    out = true.copy(); out[2:] += 1
    np.save("out.npy", out); pd.DataFrame({"case": range(4), "way": "one"}).to_csv("table.csv", index=False); json.dump({str(i): "one" for i in range(4)}, open("said.json", "w"))
if __name__ == "__main__":
    main()"""
OTHER = ONE.replace("out[2:] += 1", "out[:1] += 1; out[3:] += 0.5").replace('"one"', '"other"') + "\nraise SystemExit(0)"


class Together(unittest.TestCase):
    """Several ways in one program."""

    def carried_out(self, source):
        true = np.arange(12.0).reshape(4, 3)
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            (home / "data").mkdir()
            np.save(home / "data" / "true.npy", true)
            (home / "both.py").write_text(source)
            done = subprocess.run([sys.executable, "both.py"], cwd=home, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            return done.stdout.strip(), np.abs(np.load(home / "out.npy") - true).sum(axis=1).tolist(), (home / "table.csv").read_text().split(), json.loads((home / "said.json").read_text())

    def test_every_case_keeps_the_better_result(self):
        out, off, table, said = self.carried_out(C.joined([ONE, OTHER], MEASURE, FILES))
        self.assertEqual((out, off), ("Cases that keep the result of each way: [2, 2]", [0.0, 0.0, 0.0, 1.5]))
        self.assertEqual((table, list(said.values())), (["case,way", "0,one", "1,one", "2,other", "3,other"], ["one", "one", "other", "other"]))

    def test_what_cannot_be_put_together_is_left(self):
        self.assertIsNone(C.joined([ONE], MEASURE, ["out.npy"]))
        self.assertIsNone(C.joined([ONE, OTHER], MEASURE, ["out.npy", "report.md"]))
        self.assertIsNone(C.joined([ONE, "from numpy import *"], MEASURE, ["out.npy"]))

    def test_three_ways(self):
        third = ONE.replace("out[2:] += 1", "out[:3] += 1").replace('"one"', '"third"')
        out, off, table, _ = self.carried_out(C.joined([ONE, OTHER, third], MEASURE, FILES))
        self.assertEqual((out, off, table[-1]), ("Cases that keep the result of each way: [2, 1, 1]", [0.0] * 4, "3,third"))

    def test_what_two_ways_promise_together(self):
        self.assertEqual((C.promised([1, 0], [0, 1]), C.promised([1], [1, 2]), C.promised([], [])), (0, None, None))


class Response(unittest.TestCase):
    def test_those_who_have_responded_are_told_from_the_others_by_the_gap_between_them(self):
        self.assertEqual(C.responded([0.014, 0.2, 0.0142, 0.013, 0.05]), [0, 2, 3])
        self.assertIsNone(C.responded([0.5, 0.6, 0.7, 0.8]))                  # nobody stands out
        self.assertIsNone(C.responded([0.9, 1.0, 1.1, 5.0]))                  # one is worse, and that does not make the others good
        self.assertEqual(C.responded([0.0, 0.0, 0.0, 0.4]), [0, 1, 2])
        self.assertIsNone(C.responded([0.0, 1.0]))
        self.assertIsNone(C.responded([]))
        self.assertIn("3 have responded and read about 0.014, so that is what these data allow. 2 have not: 1 (0.2), 4 (0.05). For these", C.told([0.014, 0.2, 0.0142, 0.013, 0.05]))
        self.assertEqual(C.told([0.5, 0.6, 0.7, 0.8]), "")


class Examination(unittest.TestCase):
    """What those have in common that have not responded, worked out from the data without anybody who knows the subject."""

    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home, self.chance = Path(home.name), np.random.default_rng(3)
        (self.home / "data").mkdir()

    def found(self, n, good):
        out = P.run(C.EXAMINE, seconds=60, folder=self.home, given={"n": n, "responded": [int(i) for i in good]})
        self.assertTrue(out["ok"], out.get("error"))
        return out["value"]

    def test_a_file_for_every_case(self):
        for i in range(24):                         # flat clouds are the ones that do not respond, and every one of them lies another way round
            (self.home / "data" / f"{i:02d}").mkdir()
            turned = np.linalg.qr(self.chance.normal(size=(3, 3)))[0]
            np.save(self.home / "data" / f"{i:02d}" / "cloud.npy", self.chance.normal(size=(80, 3)) * [3, 2, 1.5 if i < 12 else 0.02] @ turned + self.chance.normal(size=3))
        first = self.found(24, range(12))[0]
        self.assertEqual(first["what"], "the extent of cloud.npy along its third main direction, as a share of that along its first")
        self.assertLess(first["bad"][1], 0.02)
        self.assertGreater(first["good"][1], 0.3)
        self.assertIn("This goes with not having responded, worked out from the data of all cases:\n- the extent of cloud.npy along its third main direction", C.factors([first]))

    def test_a_table_with_the_rows_of_all_cases(self):
        rows = [(f"p{i}", t, self.chance.normal(0, 1) + 5 * (i % 2)) for i in range(30) for t in range(6)]
        (self.home / "data" / "patients.csv").write_text("patient,time,value\n" + "\n".join(f"{p},{t},{v}" for p, t, v in rows))
        self.assertEqual([f["what"] for f in self.found(30, range(0, 30, 2))][0], "the mean of value in patients.csv")

    def test_a_table_with_one_row_for_every_case(self):
        (self.home / "data" / "places.csv").write_text("height,rain\n" + "\n".join(f"{i * 10},{self.chance.normal()}" for i in range(30)))
        self.assertEqual([f["what"] for f in self.found(30, range(15))], ["height in places.csv"])

    def test_groups_that_differ_in_nothing_are_not_explained(self):
        """Many numbers are tried, and one of them always looks as if it mattered."""
        for i in range(30):
            np.save(self.home / "data" / f"{i:02d}.npy", self.chance.normal(size=(40, 3)))
        said = [self.found(30, self.chance.choice(30, 15, replace=False)) for _ in range(12)]
        self.assertLessEqual(sum(map(bool, said)), 1)
        self.assertEqual(C.factors([]), "")

    def test_what_nobody_can_read_is_passed_over(self):
        (self.home / "data" / "note.txt").write_text("nothing")
        (self.home / "data" / "names.json").write_text('["a", "b", "c", "d"]')
        (self.home / "data" / "odd.npy").write_bytes(b"not an array")
        self.assertEqual(self.found(4, [0, 1]), [])


if __name__ == "__main__":
    unittest.main()
