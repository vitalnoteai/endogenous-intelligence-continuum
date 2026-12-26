"""Run EIC's tests side by side, each test in a process of its own, the way they were run while EIC was built.

    python handoff/run_tests.py 3                                      every test of EIC and of the programs that measure it
    python handoff/run_tests.py 3 test_eic_state.py                    one file
    python handoff/run_tests.py 3 test_eic_thinking.py:Experience      one class of a file

The number says how many tests run at the same time. No language model is needed.
"""
import os
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
LONGEST = 170                   # seconds one test may take
ENV = {**os.environ, "EIC_MODEL_URL": "none", "EIC_SEED": "none", "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.pathsep.join(("tests", "."))}


def names(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from names(t)
        else:
            yield t.id()


def run(name):
    began = time.monotonic()
    try:
        r = subprocess.run([sys.executable, "-W", "ignore", "-B", "-m", "unittest", name], cwd=HOME, env=ENV, capture_output=True, text=True, timeout=LONGEST)
        return name, r.returncode, r.stderr, time.monotonic() - began
    except subprocess.TimeoutExpired:
        return name, 1, f"longer than {LONGEST} seconds", time.monotonic() - began


def main():
    at_once, wanted = int(sys.argv[1]), sys.argv[2:] or [*sorted(p.name for p in (HOME / "tests").glob("test_eic_*.py")), "test_index.py", "test_baseline.py", "test_ordinary.py"]
    os.chdir(HOME)
    os.environ.update({k: ENV[k] for k in ("EIC_MODEL_URL", "EIC_SEED", "OPENBLAS_NUM_THREADS")})
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(HOME), str(HOME / "tests")]
    tests = []
    for w in wanted:
        file, _, part = w.partition(":")
        module = Path(file).stem
        tests += names(unittest.defaultTestLoader.loadTestsFromName(f"{module}.{part}" if part else module))
    began = time.monotonic()
    with ThreadPoolExecutor(at_once) as pool:
        done = list(pool.map(run, tests))
    failed = [d for d in done if d[1]]
    for name, _, said, seconds in failed:
        print(f"##### {name} [{seconds:.0f}s]\n{said[-2600:]}")
    print(f"{len(done)} tests, {len(failed)} failed, {time.monotonic() - began:.0f} s")
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
