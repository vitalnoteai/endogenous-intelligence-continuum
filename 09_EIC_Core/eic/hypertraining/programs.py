"""Turns public programming problems (MBPP) into things EIC has to find out from examples: what goes in, what comes out.

EIC gets numbers and results only. The wording and the published solution never reach it. A problem has two sets of
cases: those shown, and those the judge keeps. The published solution is run once, to give more cases than the three that
come with a problem, in a process of its own with limits on time, memory and files, by `python -I` from an empty folder.
"""
import ast
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

ABOUT = dict(name="Mostly Basic Python Problems", license="CC-BY-4.0", link="https://github.com/google-research/google-research/tree/master/mbpp",
             **{"made by": "Austin, Odena, Nye and others, Google Research"}, date="2021", part="abilities")
SHOWN, KEPT, LEAST, BIG = 16, 24, 24, 10 ** 6         # cases EIC sees, cases of the judge, the fewest of both together, the largest number
RUN = """
import json, resource, sys
resource.setrlimit(resource.RLIMIT_CPU, (4, 4)); resource.setrlimit(resource.RLIMIT_AS, (2**29, 2**29))
resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0)); resource.setrlimit(resource.RLIMIT_NPROC, (0, 0))
job = json.load(sys.stdin); space = {}; out = []; real = sys.stdout; sys.stdout = sys.stderr
exec(job["code"], space)
for a in job["inputs"]:
    try:
        import copy
        r = space[job["name"]](*copy.deepcopy(a))
        out.append(r if type(r) in (int, bool) else None)
    except Exception:
        out.append(None)
print(json.dumps(out), file=real)
"""


def plain(v):
    """Whole numbers, and lists of them or of rows of them: what EIC's procedures can take."""
    if type(v) is int:
        return abs(v) <= BIG
    return isinstance(v, (list, tuple)) and len(v) <= 40 and (all(type(x) is int and abs(x) <= BIG for x in v) or
           bool(v) and all(isinstance(x, (list, tuple)) and x and all(type(y) is int for y in x) for x in v))


def calls(problem):
    """(name, the inputs of its published tests), or None when they are not of a kind EIC can take."""
    name, inputs = None, []
    for t in problem["test_list"]:
        try:
            test = ast.parse(t.strip()).body[0].test
            if not isinstance(test, ast.Compare) or not isinstance(test.left, ast.Call) or test.left.keywords:
                return None
            args = [ast.literal_eval(a) for a in test.left.args]
        except (SyntaxError, ValueError, AttributeError, IndexError):
            return None
        if not args or not all(map(plain, args)) or name not in (None, getattr(test.left.func, "id", None)):
            return None
        name = test.left.func.id
        inputs.append(args)
    return (name, inputs) if inputs and len({len(a) for a in inputs}) == 1 else None


def varied(v, rng):
    """Another input like this one. Nothing about the problem is known here but the inputs of its tests."""
    if type(v) is int:
        return max(0 if v >= 0 else -BIG, rng.choice((v, v + rng.randint(-3, 3), rng.randint(0, 12), rng.randint(0, 2 * abs(v) + 2) if v < 1000 else v // 2)))
    if v and isinstance(v[0], (list, tuple)):
        rows = [[varied(y, rng) for y in x] for x in v]
        return rows
    n = max(1, len(v) + rng.randint(-2, 2))
    return [varied(rng.choice(v), rng) if v else rng.randint(0, 9) for _ in range(n)]


def task(problem, seed=0):
    """The cases of one problem, shown and kept apart, or None."""
    got = calls(problem)
    if not got:
        return None
    (name, given), rng = got, random.Random(f"{seed}:{problem['task_id']}")
    inputs, seen = [], set()
    for a in [*given, *([varied(x, rng) for x in rng.choice(given)] for _ in range(400))]:
        k = json.dumps(a)
        if k not in seen and all(map(plain, a)):
            seen.add(k)
            inputs.append(a)
    with tempfile.TemporaryDirectory() as empty:
        try:
            done = subprocess.run([sys.executable, "-I", "-c", RUN], input=json.dumps(dict(code=problem["code"], name=name, inputs=inputs[:200])).encode(),
                                  cwd=empty, env={}, capture_output=True, timeout=10)
            results = json.loads(done.stdout)
        except (subprocess.TimeoutExpired, ValueError):
            return None
    cases = [(dict(zip("abcdef", a)), r) for a, r in zip(inputs, results) if r is not None and abs(r) <= BIG]
    if len(cases) < LEAST or len({r for _, r in cases}) < 2 or len({type(r) for _, r in cases}) > 1 or len(cases[0][0]) > 4:
        return None
    rng.shuffle(cases)
    # no single result may fill the cases, or a constant would pass
    common = max({r for _, r in cases}, key=lambda r: sum(x == r for _, x in cases))
    if sum(r == common for _, r in cases) > .7 * len(cases):
        rest = [c for c in cases if c[1] != common]
        cases = rest + [c for c in cases if c[1] == common][:max(4, len(rest))]
        rng.shuffle(cases)
    shown = max(12, min(SHOWN, len(cases) // 2))
    if len(cases) < shown + 8:
        return None
    return dict(id=hashlib.sha256(f"mbpp:{problem['task_id']}".encode()).hexdigest()[:12], shown=cases[:shown], kept=cases[shown:shown + KEPT])


def build(path, out, seed=0):
    """practice.jsonl and final.jsonl by a fingerprint of the problem; the judge's cases go to files of their own."""
    problems = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x]
    out, sets = Path(out), dict(practice=[], final=[])
    out.mkdir(parents=True, exist_ok=False)
    for p in problems:
        t = task(p, seed)
        if t:
            sets["final" if int(t["id"][:8], 16) % 10 < 4 else "practice"].append(t)
    for name, tasks in sets.items():
        (out / f"{name}.jsonl").write_text("".join(json.dumps(dict(id=t["id"], cases=t["shown"])) + "\n" for t in tasks))
        (out / f"{name}.kept.jsonl").write_text("".join(json.dumps(dict(id=t["id"], cases=t["kept"])) + "\n" for t in tasks))
    about = dict(ABOUT, changed="wording and solutions left out, more cases made by running the solutions", counts={k: len(v) for k, v in sets.items()}, problems=len(problems))
    (out / "source.json").write_text(json.dumps(about, indent=1) + "\n")
    return about
