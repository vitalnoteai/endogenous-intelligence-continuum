"""How often the Grounder names each signal's role, on saved practice cases with a move or a fault in them.

    python3 practice/roles.py <folder>
"""
from collections import Counter
from pathlib import Path
import pickle, sys

sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parent)]
from eic.contracts import Settings
from eic.grounder import ground
from eic.ontology import load
from real import STAKES

folder = Path(sys.argv[1])
known, stake = load(), STAKES[folder.name]
said, right, total = Counter(), 0, 0
for file in sorted(folder.glob("*.pickle")):
    e = pickle.loads(file.read_bytes())
    if e.key["cause"] == "none":
        continue
    found = ground(known, e.brief, stake, e.readings, Settings())
    for s, role in e.key["roles"].items():
        said[role, found.roles[s].role] += 1
        total += 1
        right += found.roles[s].role == role
print(f"{right} of {total} right")
for (true, named), n in sorted(said.items(), key=lambda x: (str(x[0][0]), -x[1])):
    print(known.labels.get(true), "->", known.labels.get(named), n)
