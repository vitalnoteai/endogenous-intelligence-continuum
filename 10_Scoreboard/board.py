"""Writes the rows the scoreboard page shows, from results.jsonl, tests.json and abilities.json.

    python board.py <folder>
"""
import json
from pathlib import Path
import sys

import score

HERE = Path(__file__).resolve().parent


def gap(part, points, test, eic, best):
    """One line of the gap table. A test EIC could not sit, or answered with silence, stands at 0."""
    now = round(eic or 0)
    return dict(part=part, test=test["name"], points=points, eic=now, best=round(best["score"]), model=best["model"], gap=round(best["score"]) - now,
                holds_back=test["holds_back"])


def rows():
    tests = json.loads((HERE / "tests.json").read_text(encoding="utf-8"))
    runs = [json.loads(x) for x in (HERE / "results.jsonl").read_text(encoding="utf-8").splitlines() if x]
    good = [r for r in runs if not any(t["broken"] for t in r["tests"].values())]
    last = good[-1]
    accuracy, honest = score.omniscience(last["tests"]["omni"])
    own = dict(omniscience_accuracy=accuracy, omniscience_not_made_up=honest)
    out = dict(
        standing=[dict(who="EIC", score=last["index"])] + sorted((dict(who=m, score=v) for m, v in score.frontier(tests).items()), key=lambda x: x["score"]),
        tests=[gap(p, t["weight"], tests["tests"][t["test"]], own.get(t["test"]), tests["tests"][t["test"]]["best"]) for p, ts in tests["parts"].items() for t in ts],
        puzzles=[dict(puzzle=tests["early"][k]["name"], eic=last["tests"][k]["percent"], right=last["tests"][k]["right"], asked=last["tests"][k]["asked"],
                      low=last["tests"][k]["range"][0], high=last["tests"][k]["range"][1], best=tests["early"][k]["frontier"], holds_back=tests["early"][k]["holds_back"]) for k in ("easy", "arc1", "arc2")],
        runs=[dict(at=r["at"], version=r["commit"][:7], change=r["subject"], index=r["index"], sat=r["sat"], frontier=r["frontier"], easy=r["tests"]["easy"]["percent"], arc1=r["tests"]["arc1"]["percent"],
                   arc2=r["tests"]["arc2"]["percent"], read=r["tests"]["omni"]["asked"] - r["tests"]["omni"]["unread"], asked=r["tests"]["omni"]["asked"]) for r in good],
        abilities=json.loads((HERE / "abilities.json").read_text(encoding="utf-8")))
    return out


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in rows().items():
        (folder / f"{name}.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
