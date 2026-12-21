"""Compare a fresh run of the independent checks with the results committed in this folder.

Fails on any wrong answer, any change in a correctness count, or any change in the
conclusion of a pre-declared mechanism contrast. Machine-dependent coverage (an arm that
times out on a slower machine) is reported, not failed.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
fresh = Path(sys.argv[1])
problems, notes = [], []


def load(p):
    return json.loads(Path(p).read_text())


if (fresh / "rival.json").exists():
    a, b = load(HERE / "p11_rival/rival_results.json"), load(fresh / "rival.json")
    for k in ("stages", "correct", "wrong", "abstained", "projects_complete"):
        if a["summary"][k] != b["summary"][k]:
            problems.append(f"P11 rival {k}: committed {a['summary'][k]}, fresh {b['summary'][k]}")
    notes.append(f"P11 rival: {b['summary']['correct']}/{b['summary']['stages']} stages correct")

if (fresh / "outside.json").exists():
    a, b = load(HERE / "outside_key/outside_results.json"), load(fresh / "outside.json")
    for arm in ("eic", "eic_engineer_assisted", "rival"):
        if b["summary"][arm]["wrong"]:
            problems.append(f"outside key: {arm} gave {b['summary'][arm]['wrong']} wrong counts")
        if a["summary"][arm]["matched"] != b["summary"][arm]["matched"]:
            notes.append(f"outside key coverage for {arm} differs: committed {a['summary'][arm]['matched']}, fresh {b['summary'][arm]['matched']}")
    if b["summary"]["disagree_best_optimal"]:
        problems.append("outside key: the two programs disagree on best/optimal")
    notes.append(f"outside key: EIC's own {b['summary']['eic']['matched']}, engineer-assisted {b['summary']['eic_engineer_assisted']['matched']}, rival {b['summary']['rival']['matched']} of {b['summary']['cases']} matched")

if (fresh / "mechanism.json").exists():
    a, b = load(HERE / "lifecycle_mechanism/results.json"), load(fresh / "mechanism.json")
    worst = 0.0
    for regime, sa in a["summary"].items():
        sb = b["summary"][regime]
        for c, v in sa["mean_deficit"].items():
            worst = max(worst, abs(v - sb["mean_deficit"][c]))
        for name, ca in sa["contrasts"].items():
            cb = sb["contrasts"][name]
            def verdict(x):
                lo, hi = x["ci95"]
                return "harm" if lo > 0 else "help" if hi < 0 else "none"
            if verdict(ca) != verdict(cb):
                problems.append(f"mechanism {regime} / {name}: committed {verdict(ca)}, fresh {verdict(cb)}")
    notes.append(f"mechanism: largest mean-deficit difference from committed {worst:.3g}")

print("\n".join(notes))
if problems:
    print("PROBLEMS:\n" + "\n".join(problems))
    sys.exit(1)
print("All independent checks agree with the committed results.")
