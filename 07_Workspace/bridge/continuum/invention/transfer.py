"""A prospective test of transfer from synthetic examples into real simulator histories."""
from contextlib import closing

from pydantic import Field

from ...contracts import Skill, Result
from ...kit.engine import digest, need
from .. import control
from ..decisions import ID
from ..journal import Journal
from ..language import challenge, experiment, induction, assessment
from ..native.panel import Panel, BUNDLE
from ..sources import Project
from . import FINGERPRINT, frozen, repair
from .learner import apply_model, examples, fit


class Transfer(Project):
    method: str = Field(pattern=ID, description="Run ID of the active language expansion study.")
    previous: str = Field("", pattern=r"^([a-f0-9]{32})?$",
                          description="Optional prior transfer run. Learn from its errors and retest on new pairs.")
    workers: int = Field(4, ge=1, le=4, description="Run 720 native executions on 30 profiles.")


WIDTH = 6
ARMS = ("incumbent", "matched", "imported", "refit")


def case(rows, p, key):
    items = [[entry["events"][key][field] for field in ("response", "dose", "size")]
             for entry in [*rows, p]]
    return dict(events=items, query=p["dose"])


def training(parent):
    """Prior, public measurements only. Task and endpoint names never enter induction."""
    history = {d: list(seq) for d, seq in parent["pilot"].items()}
    result = {}
    for block in parent["blocks"]:
        for d in sorted(history):
            for p, other in zip(block["anchors"][d][:3], block["replications"][d][:3], strict=True):
                for key in sorted(p["events"]):
                    query = case(history[d], p, key)
                    symbols = {r[0] for r in query["events"]}
                    target = other["events"][key]["response"]
                    # Constant cases and novel outcomes give no preference between expressions.
                    if len(symbols) > 1 and target in symbols:
                        result.setdefault(digest(query), dict(case=query, target=target))
            history[d].extend(block["anchors"][d])
    return list(result.values())


def prepare(parent):
    rows = training(parent)
    data = examples(rows)
    refit, _ = fit(data, range(len(rows)))
    return refit, dict(n=len(rows), source=digest(rows), candidate=FINGERPRINT, refit=digest(refit))


def forecast(parent, refit, anchors):
    history, programs = challenge.freeze(parent)
    original = induction.forecast(programs["evolved"], parent["library"], history, anchors)
    estimates = {a: {} for a in ARMS}
    estimates["incumbent"] = original
    models = dict(imported=frozen(), refit=refit)
    abstained = 0
    for d, trials in sorted(anchors.items()):
        for i, p in enumerate(trials):
            control.checkpoint("Sealing predictions for " + d)
            rows = history[d]
            for key in sorted(p["events"]):
                query = case(rows, p, key)
                votes = [t for t in [*rows, p] if t["dose"] == p["dose"]]
                estimates["matched"].setdefault(d, {}).setdefault(key, []).append(assessment.vote(votes, key))
                single = len({r[0] for r in query["events"]}) < 2
                abstained += int(single)
                for name, model in models.items():
                    # The two candidate arms defer to the incumbent on a constant history.
                    answer = original[d][key][i] if single else apply_model(model, query)["output"]
                    estimates[name].setdefault(d, {}).setdefault(key, []).append(answer)
    return estimates, abstained


def compare(estimates, observed, catalog, *, repaired=False):
    arms = ARMS + (repair.EXTRA if repaired else ())
    need(isinstance(estimates, dict) and set(estimates) == set(arms), "Invalid transfer arms.")
    for values in (observed, *estimates.values()):
        assessment.validate(values, catalog, actual=True, width=WIDTH)
    report = {}
    for d, targets in sorted(observed.items()):
        report[d] = {"n": len(targets)*WIDTH}
        for arm in arms:
            hits = sum(pred == actual for key, seq in targets.items()
                       for pred, actual in zip(estimates[arm][d][key], seq, strict=True))
            report[d][arm] = hits
    totals = {a: sum(r[a] for r in report.values()) for a in ("n", *arms)}
    need(totals["n"] == 101*WIDTH, "Incomplete transfer study.")
    macro = {a: sum(r[a]/r["n"] for r in report.values())/len(report) for a in arms}
    changes = {a: dict(improved=sum(r[a] > r["incumbent"] for r in report.values()),
                       declined=sum(r[a] < r["incumbent"] for r in report.values())) for a in arms[2:]}
    return dict(profiles=report, totals=totals, macro=macro, changes=changes)


def transfer(args):
    with closing(Journal(args.project)) as journal:
        meta, parent = journal.record(args.method)
        need(meta["kind"] == "evolution" and parent["state"] == "trial"
             and parent == journal.active(parent["scope"]), "Select an active language study.")
        study = journal.record(parent["study"])[1]
        panel = Panel()
        need(challenge.compatible(parent["scope"], experiment.identity(panel)), "Different instrument version.")
        parents = [args.method]
        if args.previous:
            prior, previous = journal.record(args.previous)
            need(prior["kind"] == "transfer" and previous["complete"] and previous["method"] == args.method
                 and "repair" not in previous, "Choose a completed original transfer test of this language study.")
            parents.append(args.previous)
        journal.begin("transfer", method=args.method, previous=args.previous)
        used = set()
        report = dict(type="transfer", method=args.method, target="Procedure transfer", complete=False,
                      state="incomplete", anchors={}, replications={})
        try:
            refit, registered = prepare(parent)
            if args.previous:
                need(previous["registration"] == registered, "The original procedures have changed.")
                report["previous"] = args.previous
                report["repair"] = repair.fit(parent, previous, case)
                registered["repair"] = digest(report["repair"])
            report.update(registration=registered, learner=refit)
            journal.event("transfer-registered", **registered)
            settings = experiment.design(panel.entries, WIDTH)
            experiment.collect(journal, panel, study, args.workers, used, settings,
                               "Transfer anchors", report["anchors"])
            estimates, abstained = forecast(parent, refit, report["anchors"])
            if args.previous:
                report["choices"] = repair.apply(parent, report["repair"], report["anchors"], estimates, case)
            seal = digest([registered, report["anchors"], estimates, abstained])
            report.update(forecasts=estimates, fallback=abstained, seal=seal)
            journal.event("sealed-transfer", seal=seal)
            experiment.collect(journal, panel, study, args.workers, used, settings,
                               "Transfer replications", report["replications"])
            need(seal == digest([registered, report["anchors"], estimates, abstained]), "Forecast changed.")
            decision = compare(estimates, assessment.observed(report["replications"]), panel.entries,
                               repaired=bool(args.previous))
            report.update(complete=True, state="measured", decision=decision)
            journal.event("checked-transfer", decision=digest(decision))
        except (ValueError, OSError, ImportError) as exc:
            report.update(state="stopped" if isinstance(exc, control.Stopped) else "incomplete", error=str(exc))
        report["executions"] = sum(len(v)*2 for name in ("anchors", "replications") for v in report[name].values())
        with journal.commit(report, parents):
            journal.claim("native-"+BUNDLE, sorted(used))
    if report["complete"]:
        totals = report["decision"]["totals"]
        summary = (f"Across 30 profiles, the imported learner scored {totals['imported']} of {totals['n']}. "
                   f"Refitting scored {totals['refit']}, the incumbent {totals['incumbent']} "
                   f"and matched voting {totals['matched']}.")
        if args.previous:
            summary += (f" The learned repair scored {totals['repair']}, versus {totals['rotated']} "
                        f"with choices rotated and {totals['other_kernels']} excluding the target kernel from repair fitting.")
    else:
        summary = f"Transfer {report['state']}. {report['error']}"
    return Result(summary=summary, data=report, sources=[*parents, FINGERPRINT],
                  limitations=["Exploratory simulator study. No automatic replacement.",
                               "Both new arms use the incumbent for single-symbol histories."])


SKILLS = [Skill("eic.transfer", "Test procedure transfer", "Compare imported and locally fitted procedures "
                "on fresh measurements across all 30 profiles.", ["Discover", "Validate"], Transfer,
                transfer, persistent=True)]
