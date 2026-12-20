"""Additional P5 malformed-library challenges on the public B pilot only."""
from copy import deepcopy
from collections import Counter
from pathlib import Path
import hashlib
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from challenge import PILOT_SHA
from conventional import library, read, encode, solve
from p4_interpreter import require


def run(workspace, pilot, output):
    require(hashlib.sha256(pilot.read_bytes()).hexdigest() == PILOT_SHA, "pilot changed")
    sys.path.insert(0, str(workspace.resolve()))
    from bridge.continuum import mapping
    bodies = library()
    counts, defects = Counter(), Counter()
    for i, case in enumerate(read(pilot)):
        result, _ = solve(case["calibration"], case["tests"], case["losses"], bodies)
        required = result["programs"]
        unused = [p for p in bodies if p not in required]
        def try_case(name, pool, should_accept, pools=None):
            counts[name] += 1
            try:
                record = mapping.bind(mapping.profile(), deepcopy(case["calibration"]), pool, pools=pools)
                ok = (record["trusted"] is should_accept and (not should_accept or
                      (record["programs"] == required and record["flip"] == result["flip"])))
            except ValueError:
                ok = not should_accept
            if not ok:
                defects[name] += 1
        try_case("reordered_unique", bodies[i%12:]+bodies[:i%12], True)
        try_case("two_unique", required, True)
        for name, replaced in (("unused", unused[0]), ("selector", required[0]), ("reader", required[1])):
            malformed = deepcopy(bodies)
            malformed[bodies.index(unused[-1])] = dict(reversed(list(replaced.items())))
            try_case("duplicate_"+name, malformed, False)
            if name == "unused":
                for side in (0, 1):
                    pools = [bodies, bodies]
                    pools[side] = malformed
                    try_case(f"invalid_pool_{side}", [], False, pools)
        try_case("repeated_identity", [required[0], required[1], required[0]], False)
    report = dict(tests=sum(counts.values()), passed=sum(counts.values())-sum(defects.values()),
                  enrolled=counts, failed=defects)
    output.write_bytes(encode(report))
    print(report)


if __name__ == "__main__":
    run(*(Path(arg) for arg in sys.argv[1:]))
