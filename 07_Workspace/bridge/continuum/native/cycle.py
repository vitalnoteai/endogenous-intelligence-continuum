"""A complete, cancellable cycle of original-kernel experiments and blind replication."""
from contextlib import closing
import secrets

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from .. import control
from ..development import prepare_study
from ..journal import Journal
from ..sources import Project
from . import methods
from .panel import BUNDLE, HERE, Panel, REGISTRY


class Research(Project):
    rounds: int = Field(3, ge=3, le=5, title="Discovery rounds",
                        description="Each round runs two arms in all 30 original models. A separate fresh "
                                    "confirmation round follows after the predictions are sealed.")
    workers: int = Field(4, ge=1, le=4, description="Maximum number of simultaneous native processes.")


def identity(panel):
    files = [*HERE.glob("*.py"), HERE.parent / "automata.py", HERE.parent / "streams.py"]
    return digest([BUNDLE, panel.fingerprint, [p.read_text(encoding="utf-8") for p in sorted(files)]])


def previous(s, scope):
    entry = s.db.db.execute("""SELECT run FROM episodes JOIN results USING(run)
               WHERE kind='native' AND valid=1 AND json_extract(body,'$.scope')=?
               AND json_extract(body,'$.complete')=1 ORDER BY seq DESC LIMIT 1""", (scope,)).fetchone()
    return s.record(entry[0])[1] if entry else None


def schedule(s, panel, history, errors, used, test):
    plan = {}
    for d in sorted(panel.entries):
        if test:
            strength, purpose = history[d][-1]["dose"], "independent replication"
        else:
            strength, purpose = methods.next_dose(d, history[d], errors.get(d, 0))
        while True:
            seed = 1_000_000 + secrets.randbelow(89_000_000)
            if seed not in used and not s.db.db.execute(
                    "SELECT 1 FROM exposures WHERE scope=? AND point=?", ("native-" + BUNDLE, digest(seed))).fetchone():
                break
        used.add(seed)
        plan[d] = dict(seed=seed, dose=strength, reason=purpose)
    return plan


def run_cycle(s, panel, study, rounds, workers):
    scope = identity(panel)
    old = previous(s, scope)
    incumbent = s.active(scope)
    earlier = [old["observations"]] if old else []
    parents = [study["run"]] + [r["run"] for r in (old, incumbent) if r]
    split = {d: study["split"][entry["kernel"]] for d, entry in panel.entries.items()}
    need(len(split) == 30 and len(set(split.values())) == 4, "Incomplete kernel partitions.")
    s.begin("native", scope=scope, rounds=rounds, study=study["run"], bundle=BUNDLE)
    history = {d: [] for d in panel.entries}
    receipt = dict(type="native", target="Native experiments", bundle=BUNDLE, scope=scope,
                   study=study["run"], previous=old and old["run"], observations=history, split=split,
                   catalog=panel.entries, complete=False, development_rounds=rounds, progress=[])
    used, errors, predictions = set(), {}, None
    try:
        for number in range(1, rounds + 2):
            test = number > rounds
            stage = "Fresh replication" if test else f"Discovery {number} of {rounds}"
            control.checkpoint(stage)
            plan = schedule(s, panel, history, errors, used, test)
            s.event("experiment-plan", stage=stage, plan=plan)

            def record(d, response):
                trial = response[0]
                trial.update(reason=plan[d]["reason"], phase="confirmation" if test else "development")
                trial["events"] = methods.classify(study, panel.entries[d], trial)
                history[d].append(trial)
                s.event("native-measurement", domain=d, stage=stage, fingerprint=digest(trial))

            batches = {d: [[task["seed"], task["dose"]]] for d, task in plan.items()}
            panel.run(batches, stage, workers=workers, on_result=record)
            need(all(len(v) == number for v in history.values()), "Missing a native pair.")
            if test:
                break
            if predictions:
                observations = methods.actual(history)
                errors = {d: sum(value != observations[d][key] for key, value in row.items())
                          for d, row in predictions.items()}
                receipt["progress"].append(dict(round=number, **methods.assess(predictions, observations)))
            control.checkpoint("Inducing a procedure from the new measurements")
            if number == 1 and incumbent:
                predictions = methods.predict(incumbent["candidate"], history)
                s.event("development-forecast", round=number, predictions=predictions, source=incumbent["run"])
            elif number == 2:
                initial = methods.fit([history], [(["response"], 0)])[0]
                receipt["initial"] = initial
                predictions = methods.predict(initial, history)
                s.event("development-forecast", round=number, predictions=predictions, code=initial)
            elif number > 2:
                candidate, board = methods.choose(history, split, earlier)
                predictions = methods.predict(candidate, history)
                s.event("development-forecast", round=number, predictions=predictions, code=candidate)
            # Confirmation seeds must be drawn only after this event.
            if number == rounds:
                forecasts, seal = methods.seal(history, initial, candidate,
                                               incumbent["candidate"] if incumbent else None)
                receipt.update(candidate=candidate, board=board, forecasts=forecasts, seal=seal,
                               incumbent=incumbent and incumbent["run"])
                s.event("sealed-native", seal=seal, forecasts=forecasts, code=candidate)
        control.checkpoint("Checking the measured confirmation against the sealed forecasts")
        need(digest([receipt["candidate"], receipt["forecasts"]]) == receipt["seal"], "Changed forecast.")
        actual = methods.actual(history)
        scores, eligible = methods.verdict(receipt["forecasts"], actual)
        domain_scores = {d: methods.assess({d: receipt["forecasts"]["candidate"][d]}, {d: actual[d]}) for d in actual}
        receipt.update(complete=True, state="trial" if eligible else "held", scores=scores,
                       domain_scores=domain_scores)
        s.event("checked-native", scores=scores, eligible=eligible)
        control.checkpoint("Saving the native evidence")
    except (control.Stopped, ValueError, OSError) as error:
        receipt.update(complete=False, state="stopped" if isinstance(error, control.Stopped) else "incomplete",
                       error=str(error)[:2400])
    receipt["pairs"] = sum(map(len, history.values()))
    receipt["executions"] = 2 * receipt["pairs"]
    receipt["covered"] = sum(len(v) == rounds + 1 for v in history.values())
    with s.commit(receipt, parents) as q:
        s.claim("native-" + BUNDLE, sorted(used))
        if receipt["complete"] and receipt["state"] == "trial":
            q("INSERT OR REPLACE INTO bindings VALUES(?,?)", (scope, s.run))
    return receipt


def research(args):
    control.checkpoint("Verifying the original source bundle and all 30 kernels")
    panel = Panel()
    origin = prepare_study(args.project)
    need(origin["state"] == "trial", "An active comparison study is required. Choose a project with valid evidence.")
    with closing(Journal(args.project)) as s:
        study = s.record(origin["run"])[1]
        need(s.active(study["scope"]) == study, "Stale study. Reopen project memory.")
        result = run_cycle(s, panel, study, args.rounds, args.workers)
    if result["complete"]:
        candidate = result["scores"]["candidate"]
        summary = (f"Completed {result['executions']} native executions across {result['covered']} domains. "
                   f"The new procedure predicted {candidate['matches']} of {candidate['n']} endpoint directions "
                   f"on fresh replication. Repeating the last observation matched "
                   f"{result['scores']['last_observation']['matches']}. ")
        summary += "Retained for local trials." if result["state"] == "trial" else "Candidate held."
    else:
        summary = f"Run {result['state']} after {result['pairs']} measured pairs. {result['error']}"
    return Result(summary=summary, data=result, sources=[REGISTRY, BUNDLE, origin["run"]],
                  limitations=["Simulations use separately supplied, verified source packages. No field validation.",
                               "A shared seed alone does not establish equal workloads. Some observations are deterministic.",
                               "The predictions concern one more trial of the selected contrast in these same domains.",
                               "A new method can tie or lose to simply repeating the last observation."])


SKILLS = [
    Skill("eic.native", "Autonomous research", "Run fresh experiments across all 30 verified source models. "
          "Learn from their responses, choose the next tests, then predict an independent replication.",
          ["Discover", "Invent", "Validate"], Research, research, persistent=True),
]
