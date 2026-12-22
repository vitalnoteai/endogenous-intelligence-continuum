"""Builds the one folder handed to an outside exam: EIC's exam path, its BCSO file and every package it needs.

    python3 exam_folder.py <new folder>          then, from anywhere:  python3 <new folder>/run.py < question.json

The files are whatever an answer really loads, found by asking for one, so nothing is listed by hand. The folder
keeps the repository's layout, because the code finds its neighbours by it. `bcso_graph.json` at the top is the only
copy of BCSO, cut to the fields EIC reads.
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKAGES = ("numpy", "scipy")
RUN = '''"""EIC's exam command: one JSON object in on standard input, one out. See DECLARED.md."""
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
os.environ.update({k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")})
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE / "09_EIC_Core"), str(HERE / "packages")]
from eic.exam import main  # noqa: E402

main(HERE / "bcso_graph.json")
'''
PROBE = """
import json, sys
sys.path.insert(0, sys.argv[1])
from eic import exam
from eic.ontology import load
signal = dict(id="a", key=True, typical_noise=1.0)
packet = dict(horizon_ticks=9, scoring=dict(harm_points_per_tick_of_total_loss=1), signals=[signal],
              limits=dict(max_moves=1, max_tests=1, max_plan_nodes=3, forbidden_moves=[]),
              moves=[dict(id="m", name="m", starts_working_after=1, cost_points=1, allowed=True, lasts="to the end")],
              tests=[], history=dict(readings=dict(a=[9.0, 9.1, 8.9] * 5 + [7.0, 5.0, 3.0])))
answer, notes = exam.answer(json.dumps(dict(packet=packet, llm_reply=None)), load())
if any("Error" in n for n in notes):
    sys.exit(str(notes))
print(json.dumps([m.__file__ for m in list(sys.modules.values()) if getattr(m, "__file__", None)]))
"""


def build(folder):
    folder = Path(folder)
    folder.mkdir(parents=True)                             # never over an older one
    found = subprocess.run([sys.executable, "-c", PROBE, str(HERE)], capture_output=True, text=True, check=True)
    loaded = [Path(f).resolve() for f in json.loads(found.stdout)]
    for file in loaded:
        if file.is_relative_to(ROOT):
            to = folder / file.relative_to(ROOT)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(file, to)
    for name in PACKAGES:
        home = next(f for f in loaded if f.name == "__init__.py" and f.parent.name == name).parent
        for part in (home, home.with_name(f"{name}.libs")):      # the libraries a wheel brings with it
            if part.is_dir():
                shutil.copytree(part, folder / "packages" / part.name, ignore=shutil.ignore_patterns("tests", "__pycache__", "*.pyi"))
    sys.path.insert(0, str(HERE))
    from eic.ontology import GRAPH
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    kept = dict(nodes=[{k: n[k] for k in ("id", "label")} for n in graph["nodes"]],
                edges=[{k: e[k] for k in ("source", "relation", "target")} for e in graph["edges"]])
    (folder / "bcso_graph.json").write_text(json.dumps(kept, indent=0), encoding="utf-8")
    (folder / "run.py").write_text(RUN, encoding="utf-8")
    shutil.copy(HERE / "EXAM_DECLARED.md", folder / "DECLARED.md")


if __name__ == "__main__":
    build(sys.argv[1])
