"""Prospective follow-up with identical history and no further induction."""
from contextlib import closing

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from .. import control
from ..decisions import ID
from ..journal import Journal
from ..native.panel import Panel
from ..sources import Project
from . import assessment, experiment, induction

BLOCKS, WIDTH = 3, 6
N = BLOCKS * WIDTH


def compatible(saved, current):
    """Allow just the recorded transition to stricter vector validation for frozen comparisons."""
    return saved == current or (saved, current) == (
        "c8eade7fe6dbe5f20436936e79968192cc167d6d2e88e0dc64b40dffa397cd2e",
        "94660e4effc10d22e52846dd4411d32170ba1300380710918c22c4ce2fb5bde6",
    )


class Challenge(Project):
    method: str = Field(pattern=ID, description="Active language study in this project.")
    workers: int = Field(4, ge=1, le=4, description="Run 2,160 native executions with frozen methods. "
                         "This can take several minutes.")


def freeze(parent):
    history = {d: list(seq) for d, seq in parent["pilot"].items()}
    for block in parent["blocks"]:
        for d in history:
            history[d].extend(block["anchors"][d])
    need(len(history) == 30 and all(len(v) == 54 for v in history.values()), "Incomplete reference history.")
    programs = dict(evolved=parent["selected"], frozen=parent["blocks"][0]["growth"]["selected"],
                    no_library=parent["blocks"][-1]["growth"]["cold"])
    return history, programs


def forecasts(history, programs, library, anchors):
    result = {k: induction.forecast(p, library, history, anchors) for k, p in programs.items()}
    result.update(repeat_last=assessment.observed(anchors), pooled={}, matched={})
    for d, pairs in anchors.items():
        for trial in pairs:
            rows = history[d] + [trial]
            matched = [v for v in rows if v["dose"] == trial["dose"]]
            for key in trial["events"]:
                for name, sample in (("pooled", rows), ("matched", matched)):
                    result[name].setdefault(d, {}).setdefault(key, []).append(assessment.vote(sample, key))
    return result


def score_all(predictions, observations):
    need(isinstance(observations, dict) and len(observations) == 30
         and all(isinstance(v, dict) and v for v in observations.values())
         and sum(map(len, observations.values())) == 101,
         "Incomplete challenge observations.")
    need(isinstance(predictions, dict)
         and set(predictions) == {"evolved", "frozen", "no_library", "repeat_last", "pooled", "matched"},
         "Missing challenge control.")
    catalog = {d: dict(goals=rows) for d, rows in observations.items()}
    for outcomes in (observations, *predictions.values()):
        assessment.validate(outcomes, catalog, actual=True, width=N)
    profiles = {d: dict(n=N * len(v)) for d, v in observations.items()}
    blocks, passed = [], []
    for i in range(BLOCKS):
        scores = {}
        for key, estimates in predictions.items():
            hits = []
            for d, endpoints in sorted(observations.items()):
                n = WIDTH * len(endpoints)
                count = sum(estimates[d][k][j] == values[j] for k, values in endpoints.items()
                            for j in range(i * WIDTH, (i + 1) * WIDTH))
                profiles[d][key] = profiles[d].get(key, 0) + count
                hits.append((count, n))
            scores[key] = dict(correct=sum(h for h, n in hits), n=sum(n for h, n in hits),
                               macro=round(sum(h / n for h, n in hits) / len(hits), 10))
        blocks.append(scores)
        passed.append(all(scores["evolved"][m] > scores[other][m]
                          for m in ("correct", "macro") for other in ("frozen", "no_library")))
    totals = {k: dict(correct=sum(b[k]["correct"] for b in blocks), n=101 * N,
                      macro=sum(b[k]["macro"] for b in blocks) / BLOCKS) for k in predictions}
    return dict(blocks=blocks, passed=passed, sustained=all(passed), profiles=profiles, totals=totals)


def challenge(args):
    with closing(Journal(args.project)) as s:
        meta, parent = s.record(args.method)
        need(meta["kind"] == "evolution" and parent["state"] == "trial" and parent == s.active(parent["scope"]),
             "Select the active, qualified language study.")
        study = s.record(parent["study"])[1]
        history, programs = freeze(parent)
        panel = Panel()
        need(compatible(parent["scope"], experiment.identity(panel)), "Use a study from this version of the instruments.")
        s.begin("challenge", method=args.method)
        report = dict(type="challenge", target="Frozen follow-up", complete=False, method=args.method,
                      programs=programs, context=digest([history, parent["library"]]), anchors={}, replications={})
        used = set()
        try:
            doses = {d: [] for d in history}
            for _ in range(BLOCKS):
                for d, strengths in experiment.design(history, WIDTH).items():
                    doses[d].extend(strengths)
            experiment.collect(s, panel, study, args.workers, used, doses, "New anchors", report["anchors"])
            control.checkpoint("Applying frozen programs")
            guesses = forecasts(history, programs, parent["library"], report["anchors"])
            seal = digest([report["context"], programs, report["anchors"], guesses])
            report.update(forecasts=guesses, seal=seal)
            s.event("sealed-follow-up", seal=seal)
            experiment.collect(s, panel, study, args.workers, used, doses, "New replications", report["replications"])
            need(seal == digest([report["context"], programs, report["anchors"], guesses]), "Forecast changed.")
            decision = score_all(guesses, assessment.observed(report["replications"]))
            control.checkpoint("Saving the frozen comparison")
            report.update(complete=True, state="passed" if decision["sustained"] else "missed", decision=decision)
            s.event("checked-follow-up", decision=digest(decision))
        except (control.Stopped, ValueError, OSError) as error:
            report.update(state="stopped" if isinstance(error, control.Stopped) else "incomplete", error=str(error))
        report["executions"] = 2 * sum(len(v) for k in ("anchors", "replications") for v in report[k].values())
        with s.commit(report, [args.method]):
            s.claim("native-" + parent["bundle"], sorted(used))
    if report["complete"]:
        totals = decision["totals"]
        summary = (f"Passed {sum(decision['passed'])} of 3 equal-history blocks. "
                   f"The final program scored {totals['evolved']['correct']} of {101 * N}. "
                   f"The first scored {totals['frozen']['correct']}.")
    else:
        summary = f"Follow-up {report['state']}. {report['error']}"
    return Result(summary=summary, data=report, sources=[args.method],
                  limitations=["These blocks share the same development history. No program was updated.",
                               "Inspect per-profile differences and the separate voting controls."])


SKILLS = [
    Skill("eic.challenge", "Test a frozen program", "Run fresh replications and compare the final, first and "
          "base-language programs using the same history.", ["Validate", "Discover"], Challenge, challenge,
          persistent=True),
]
