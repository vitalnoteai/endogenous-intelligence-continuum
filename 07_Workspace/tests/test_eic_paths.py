"""Which ways a program takes: what stands out is told, and what is as it should be is not."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.eic import paths, program  # noqa: E402

THROWN_AWAY = """import random
best = None

def fit(k):
    global best
    for turn in range(40):
        near = random.Random(turn + k).random()
        if near < 5.0:
            continue
        best = turn
        print("better")

def main():
    for k in range(20):
        fit(k)
    if best is None:
        print("nothing found")

main()
"""


@unittest.skipUnless(hasattr(sys, "monitoring"), "this Python cannot count which lines run")
class Ways(unittest.TestCase):
    def told(self, source, **more):
        with tempfile.TemporaryDirectory() as home:
            out = program.run(source, seconds=20, folder=home, asked=paths.asked(source), **more)
        self.assertTrue(out["ok"], out.get("error"))
        return paths.taken(source, out["ways"])

    def test_a_condition_that_always_comes_out_the_same_is_told_with_its_values(self):
        said, = self.told(THROWN_AWAY)
        self.assertRegex(said, r"^Line 8, `if near < 5\.0:`, was true every time \(800 times; near was between 0\.\d+ and 0\.\d+\)\. So lines 10 to 11 never ran: `best = turn` and what follows\.$")

    def test_what_is_as_it_should_be_is_not_told(self):
        """Guards that never have to act, a question that is asked once, and one that is sometimes answered one way and sometimes the other."""
        self.assertEqual(self.told("""def part(x):
    if x == 0:
        x = 1e-9
    if x > 50:
        x = 50
        x = x / 2
    return 1 / x

total = 0
for x in range(1, 100):
    total += part(x)
if total > 0:
    print(total)
"""), [])

    def test_the_branch_that_is_never_taken_is_told_if_there_is_work_in_it(self):
        said, = self.told("""kept = []
for x in range(100):
    if x < 0:
        y = x * x
        kept.append(y)
print(kept)
""")
        self.assertIn("Line 3, `if x < 0:`, was never true (100 times; x was between 0 and 99). So lines 4 to 5 never ran: `y = x * x` and what follows.", said)

    def test_counting_ends_where_enough_is_known_and_costs_next_to_nothing(self):
        source = """def f(n):
    s = 0
    for i in range(n):
        if i < 0:
            s -= i
            s *= 2
        s += i
    return s

print(f(2_000_000))
if False:
    pass
"""
        with tempfile.TemporaryDirectory() as home:
            out = program.run(source, seconds=20, folder=home, asked=paths.asked(source))
        self.assertLess(max(out["ways"]["lines"].values()), 2002)
        self.assertIn("at least", paths.taken(source, out["ways"])[0])

    def test_what_cannot_be_read_has_no_ways(self):
        self.assertEqual(paths.asked("def f(:"), {})


if __name__ == "__main__":
    unittest.main()
