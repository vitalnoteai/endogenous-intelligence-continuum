"""Writes the rows the scoreboard page shows, from results.jsonl, tests.json and abilities.json.

    python board.py <folder>
"""
import json
from pathlib import Path
import sys

import score

HERE = Path(__file__).resolve().parent


def rows():
    tests = json.loads((HERE / "tests.json").read_text(encoding="utf-8"))
    runs = [json.loads(x) for x in (HERE / "results.jsonl").read_text(encoding="utf-8").splitlines() if x]
    good = [r for r in runs if not any(t["broken"] for t in r["tests"].values())]
    last, published = good[-1], tests["published"]["models"]
    accuracy, honest = score.omniscience(last["tests"]["omni"])
    own = dict(omniscience_accuracy=accuracy, omniscience_not_made_up=honest)
    show = lambda v: f"{v:.0f}%"
    out = dict(
        standing=[dict(who="EIC", score=last["index"])] + sorted((dict(who=m, score=v) for m, v in score.frontier(tests).items()), key=lambda x: x["score"]),
        tests=[dict(part=p, test=tests["tests"][t["test"]]["name"], points=t["weight"],
                    eic="Cannot sit yet" if accuracy is None or t["test"] not in own else "Withheld" if own[t["test"]] is None else show(own[t["test"]]),
                    **{m: show(s[t["test"]]) for m, s in published.items()}, needs=tests["tests"][t["test"]]["needs"])
               for p, ts in tests["parts"].items() for t in ts],
        puzzles=[dict(puzzle=tests["early"][k]["name"], eic=last["tests"][k]["percent"], right=last["tests"][k]["right"], asked=last["tests"][k]["asked"],
                      low=last["tests"][k]["range"][0], high=last["tests"][k]["range"][1], best=tests["early"][k]["frontier"]) for k in ("easy", "arc1", "arc2")],
        runs=[dict(at=r["at"], version=r["commit"][:7], change=r["subject"], index=r["index"], sat=r["sat"], frontier=r["frontier"], easy=r["tests"]["easy"]["percent"], arc1=r["tests"]["arc1"]["percent"],
                   arc2=r["tests"]["arc2"]["percent"], read=r["tests"]["omni"]["asked"] - r["tests"]["omni"]["unread"], asked=r["tests"]["omni"]["asked"]) for r in good],
        abilities=json.loads((HERE / "abilities.json").read_text(encoding="utf-8")))
    return out


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in rows().items():
        (folder / f"{name}.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
