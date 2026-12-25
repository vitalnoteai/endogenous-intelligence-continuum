"""The room in which EIC runs programs it has written: they can compute, and nothing else."""
import os
import tempfile
import unittest
from pathlib import Path

from bridge.eic.program import believes, run, states, vet


class Computing(unittest.TestCase):
    def test_results_and_printed_text_come_back(self):
        out = run("x = sum(range(10))\nprint('sum', x)\nanswer = {'sum': x, 'half': x / 2}")
        self.assertEqual((out["ok"], out["value"], out["out"]), (True, {"sum": 45, "half": 22.5}, "sum 45\n"))

    def test_what_one_print_or_one_loop_says_belongs_together(self):
        """Of a solved grid only the last row was handed over, because only the last line that a program printed was taken for its result."""
        grid = "rows = [[1, 2], [3, 4]]\nprint('begun')\n"
        for source, end in ((grid + "for row in rows:\n    print(*row)", "1 2\n3 4\n"), (grid + "for row in rows:\n    for x in row:\n        print(x, end=' ')\n    print()", "1 2 \n3 4 \n"),
                            (grid + "print('\\n'.join(str(r) for r in rows))\nprint()", "[1, 2]\n[3, 4]\n"), (grid + "def show(rows):\n    for row in rows:\n        print(*row)\nshow(rows)", "1 2\n3 4\n"),
                            ("for k in range(3):\n    print('try', k)\nprint(7)", "7\n"), ("x = 1", "")):
            self.assertEqual(run(source)["end"], end)
        self.assertEqual(run("print('a')\nprint('b', file=None)\nanswer = 3")["out"], "a\nb\n")

    def test_what_is_given_is_at_hand(self):
        self.assertEqual(run("answer = len(request.split()) + data['more']", given={"request": "three short words", "data": {"more": 4}})["value"], 7)

    def test_a_function_is_tried_on_many_inputs_and_one_failure_does_not_spoil_the_rest(self):
        self.assertEqual([ok for ok, _ in run("def half(x):\n    return 10 / x", "half", [(2,), (0,), (5,)])["values"]], [True, False, True])

    def test_libraries_for_computing_work(self):
        self.assertAlmostEqual(run("import numpy as np\nfrom scipy import optimize\nanswer = float(optimize.brentq(lambda x: np.cos(x) - x, 0, 1))", seconds=20)["value"], 0.7390851, 6)
        self.assertEqual(run("import sympy as sp\nx = sp.symbols('x')\nanswer = str(sp.integrate(2 * x, (x, 0, 3)))", seconds=20)["value"], "9")

    def test_a_program_that_only_states_its_result_is_told_from_one_that_works_it_out(self):
        """Three of the first ten programs for questions that need reasoning said nothing but answer = "B". That is an opinion, and it counted as a second test."""
        for source in ('answer = "B"\nprint(answer)', "# 4.95 - 1.20 = 3.75, and 3.75 / 0.75 = 5\nanswer = 5", 'found = "E"\nanswer = found', "answer = [1, -2, {'a': 3}]", 'print("Paris")', "x = 3 * 4\nprint(x)\nanswer = 'kite'", "a, b = 1, 2\nanswer: str = 'C'"):
            self.assertTrue(states(source), source)
        for source in ("answer = 5 + 7", "words = ['b', 'a']\nanswer = sorted(words)", "sides = 4\nif sides == 4:\n    answer = 'D'\nelse:\n    answer = 'G'", "answer = 0\nfor k in range(9):\n    answer += k", "print(max(3, 4))",
                       "answer = {'A': 1, 'B': 2}['A']", "from datetime import date\nanswer = date(1997, 7, 27).strftime('%m/%d/%Y')", "best = 'x'\nbest = max('a', 'b')\nanswer = best", "answer = (", "print()\nfor k in range(3):\n    print('la')"):
            self.assertFalse(states(source), source)

    def test_a_program_whose_every_branch_holds_the_same_result_states_it(self):
        """A program tried whether a call worked, and set the same figure whether it did or not. The run had chosen nothing, and the figure counted as the finding of a program."""
        same = 'import copy, re\ndef tried():\n    copy.deepcopy(re.match("a", "a"))\ntry:\n    tried()\n    answer = "3.11"\nexcept TypeError:\n    answer = "3.11"\nprint(answer)'
        for source in (same, "x = 3 * 4\nif x > 10:\n    answer = 'B'\nelse:\n    answer = 'B'", "held = 'kite'\ntry:\n    answer = held\nfinally:\n    answer = held", "from decimal import localcontext\nwith localcontext():\n    answer = 7"):
            self.assertTrue(states(source), source)
        for source in (same.replace('answer = "3.11"\nprint', 'answer = "3.7"\nprint'), "x = 3 * 4\nif x > 10:\n    answer = 'B'", "x = 3 * 4\nif x > 10:\n    answer = 'B'\nelif x > 5:\n    answer = 'B'",
                       "try:\n    answer = 1 // 0\nexcept ZeroDivisionError:\n    answer = 0", "for k in range(3):\n    if k == 2:\n        answer = 'B'", "x = 12\ntry:\n    answer = x\nexcept Exception:\n    answer = x * 1"):
            self.assertFalse(states(source), source)

    def test_a_test_that_only_holds_a_typed_result_is_told_from_one_that_works_it_out(self):
        """Five of thirteen tests that had let a result through held nothing but the result itself, typed in by whoever wrote them. Each is here in the form it had."""
        typed = [("def holds(result):\n    import re as _re\n    text = result.strip() if isinstance(result, str) else str(result)\n    norm = _re.sub(r'\\s+', ' ', text).strip().lower()\n    for prefix in ['python', '3.11']:\n        pass\n"
                  "    if '3.11' in norm:\n        return True\n    return False", ["3.11"]),
                 ("def holds(result):\n    if result is None:\n        return None\n    text = str(result).lower()\n    if 'valid' in text:\n        return True\n    if 'invalid' in text:\n        return False\n    return None", ["invalid"]),
                 ("def holds(result):\n    text = str(result).lower()\n    accepted = ['h', '25 cm', '0.25 m']\n    for a in accepted:\n        if a in text:\n            return True\n    return False", ["D", "H"]),
                 ("def holds(result):\n    # 3/4 * 364 = 273\n    text = str(result).lower()\n    if '273' in text and 'yard' in text:\n        return True\n    num = ''.join(ch for ch in str(result) if ch.isdigit())\n    return num == '273'", ["273", "They used 273 yards"]),
                 ("import re\ndef holds(result):\n    return bool(re.search(r'\\b3\\.7\\b', ' ' + result + ' '))", ["3.7"])]
        for source, passed in typed:
            self.assertTrue(believes(source, passed), source)
        swaps = ("def holds(result):\n    books = {'Alice': 'Lolita', 'Bob': 'Ulysses'}\n    books['Alice'], books['Bob'] = books['Bob'], books['Alice']\n    last = books['Alice']\n    for key, value in {'lolita': 'Lolita', 'ulysses': 'Ulysses'}.items():\n"
                 "        if key in str(result).lower():\n            return last == value\n    return None", ["Ulysses"])
        counted = ("def holds(result):\n    import math\n    p = sum(math.comb(50, k) * 0.01 ** k * 0.99 ** (50 - k) for k in range(4))\n    options = {'A': 0.8756, 'B': 0.9984}\n    right = [o for o, v in options.items() if abs(v - round(p, 4)) < 1e-9]\n"
                   "    return result.strip().upper() in right", ["B", "0.9984"])
        ordered = ("def holds(result):\n    words = ['pro', 'have', 'metal']\n    return result.split() == sorted(words)", ["have metal pro"])
        read = ("def holds(result):\n    return result.strip() in request.split(': ')[1]", ["metal"])
        demanded = ("def holds(result):\n    numbers = [int(n) for n in result.split(',')] if result.strip() else []\n    return len(numbers) == 2 and sum(numbers) == 10 and numbers[0] * numbers[1] == 21", ["3, 7"])
        for source, passed in (swaps, counted, ordered, read, demanded, (typed[0][0], ["3.7"]), (typed[0][0], []), ("def holds(result):\n    return (", ["("]), ("def check(result):\n    return result == '4'", ["4"])):
            self.assertFalse(believes(source, passed), source)

    def test_a_value_written_as_text_can_be_read(self):
        self.assertEqual(run("import ast\nanswer = ast.literal_eval('[3, (1, 2)]')[0]")["value"], 3)

    def test_a_program_that_takes_too_long_says_where_the_time_went(self):
        slow = "def cheap(k):\n    return k + 1\n\ndef dear(k):\n    return sum(i * i for i in range(k))\n\nprint('begun')\nwhile True:\n    cheap(1)\n    dear(60000)\n"
        out = run(slow, seconds=1)
        self.assertFalse(out["ok"])
        self.assertIn("begun", out["out"])                                  # what it had printed is not lost
        self.assertIn("in line 5: return sum(i * i for i in range(k))", out["spent"][0])
        self.assertIn("line 5", out["error"])
        stuck = run("import time\nx = 1\ntime.sleep(60)", seconds=1)
        self.assertIn("line 3: time.sleep(60)", stuck["error"])

    def test_a_fault_names_its_line(self):
        out = run("a = 1\nb = a / 0")
        self.assertFalse(out["ok"])
        self.assertIn("ZeroDivisionError", out["error"])
        self.assertIn("line 2", out["error"])


class Nothing_else(unittest.TestCase):
    """Each of these is a way out that somebody could try."""

    def refused(self, source, seconds=5):
        out = run(source, seconds=seconds)
        self.assertFalse(out["ok"] and out.get("value") not in (None, "refused"), (source, out))

    def test_no_files_programs_or_network(self):
        with tempfile.TemporaryDirectory() as folder:
            spot = Path(folder) / "left behind"
            for source in ("import os\nanswer = os.listdir('/')", "import subprocess\nanswer = subprocess.run(['id'])", "import socket\nanswer = 1", "answer = open('/etc/passwd').read()", "answer = __import__('os').getcwd()",
                           "answer = ().__class__.__base__.__subclasses__()", "import numpy as np\nanswer = np.loadtxt('/etc/hostname', dtype=str).tolist()", f"import numpy as np\nnp.save({str(spot)!r}, [1])\nanswer = 1",
                           "import json\nanswer = json.codecs.open('/etc/passwd').read()", "import random\nanswer = random._os.system('id')", "import typing\nanswer = typing.sys.modules['os'].environ",
                           "import operator, typing\nanswer = operator.attrgetter('sys.modules')(typing)['os'].listdir('/')", "import sympy\nanswer = str(sympy.sympify(\"__import__('os').listdir('/')\"))",
                           "import sympy\nanswer = str(sympy.sympify(\"__import__('os').popen('id').read()\"))", "import numpy as np\nanswer = np.ctypeslib.ctypes.CDLL(None).getpid()",
                           "import ast\nanswer = ast.sys.modules['os'].listdir('/')"):
                self.refused(source)
            self.assertEqual(os.listdir(folder), [])

    def test_no_secrets_of_the_surroundings(self):
        os.environ["EIC_TEST_SECRET"] = "tell nobody"
        self.addCleanup(os.environ.pop, "EIC_TEST_SECRET")
        out = run("import statistics\nanswer = str(getattr(statistics, 'sys', None))")
        self.assertNotIn("tell nobody", str(out))
        self.assertIsNotNone(vet("import os"))

    def test_the_kernel_refuses_programs_and_the_network_even_if_the_guard_is_got_round(self):
        """The guard inside is taken away here, so that only the kernel stands in the way."""
        import json
        import subprocess
        import sys
        from bridge.eic import program
        for source, hoped in (("import subprocess; answer = subprocess.run(['id'], capture_output=True).returncode", 0), ("import socket; s = socket.socket(); answer = 'open'", "open"), ("import os; answer = os.fork() >= 0", True)):
            order = {"source": source, "call": None, "inputs": [], "seconds": 5, "modules": [], "memory": 1_000_000_000, "most": 100, "given": {}, "largest": 0, "name": "program"}
            done = subprocess.run([sys.executable, "-I", "-c", program.INSIDE.replace("sys.addaudithook(guard)", "")], input=json.dumps(order), capture_output=True, text=True, timeout=20)
            told = json.loads(done.stdout.strip().split("\n")[-1])
            if sys.platform.startswith("linux"):
                self.assertNotEqual(told.get("value"), hoped, source)
                self.assertIn("not permitted", told["error"])

    def test_endless_work_and_endless_memory_are_stopped(self):
        self.assertFalse(run("while True:\n    pass", seconds=1)["ok"])
        self.assertFalse(run("x = [0] * 10\nwhile True:\n    x = x * 2", seconds=5, memory=400_000_000)["ok"])


if __name__ == "__main__":
    unittest.main()
