"""Replay the preceding unmodified P5 release on each natural-shift case."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import read, encode, library


def run(workspace, cases, output):
    sys.path.insert(0, str(workspace.resolve()))
    from bridge.continuum.mapping import bind, profile, transfer_apply
    bodies = library()
    records = []
    for case in read(cases):
        fit = bind(profile(), case["calibration"], bodies)
        decision = transfer_apply(dict(mapping=fit, losses=case["losses"], tests=case["tests"], tentative=False))
        records.append(dict(domain=case["domain"], group=case["group"], decision=decision,
                            trusted=fit["trusted"], stage_matches=[s["exact"] for s in fit["stages"]],
                            calibration_runs=sum(s["tests"] for s in fit["stages"])))
    output.write_bytes(encode(records))
    print("Groups", len(records), "trusted mappings", sum(r["trusted"] for r in records))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
