"""Regression check: the all-different repair must leave every P11 answer unchanged.

Scores the repaired entrant (bridge.continuum.finite.frontier.Structured) and the new
method on its own against the reviewers' sealed references on all 60 registered stages.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "07_Workspace"))
from bridge.continuum.finite.frontier import Structured, frontier_solve
from bridge.continuum.finite.language import parse
from bridge.continuum.finite.solver import CapacityError

P11 = ROOT / "07_Workspace/verification/p11/decisions"
KEY = json.loads((P11 / "beta/transfer/blind/references.json").read_text())
rules = json.loads((P11 / "validate.json").read_text())["active"]
tally = {"repaired entrant": [0, 0, 0], "all-different method alone": [0, 0, 0]}
for suite in "ABCD":
    ini = json.loads((P11 / "beta/transfer/inputs" / suite / "initial.json").read_text())
    chg = json.loads((P11 / "beta/transfer/inputs" / suite / "change.json").read_text())
    for i, (p, c) in enumerate(zip(ini, chg), 1):
        engine = Structured(rules)
        for stage, ch in (("initial", None), ("change", c)):
            ref = KEY[f"{suite}{i:02d}"][stage]
            for name, call in (("repaired entrant", lambda: engine.solve(p, ch)), ("all-different method alone", lambda: frontier_solve(parse(p, ch)))):
                try:
                    a, _ = call()
                    tally[name][0 if [a["feasible"], a["best"], a["optimal"]] == ref else 1] += 1
                except CapacityError:
                    tally[name][2] += 1
for name, (ok, wrong, declined) in tally.items():
    print(f"{name}: {ok} correct, {wrong} wrong, {declined} declined of 60 stages")
if tally["repaired entrant"] != [60, 0, 0] or tally["all-different method alone"][1]:
    sys.exit("regression")
