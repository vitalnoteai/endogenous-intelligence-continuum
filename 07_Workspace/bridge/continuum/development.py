"""One development cycle across recorded evidence and fresh simulator experiments."""
from contextlib import closing
import json
from typing import Literal, get_args

from pydantic import Field

from ..contracts import Result
from ..kit.engine import digest, need
from . import control, design
from .journal import Journal
from .learning import acquire
from .reasoning.engine import study_project
from .sources import Experiment, Limits, experiment

CHANNELS = get_args(Experiment.model_fields["response"].annotation)


class Practice(Limits):
    domain: Literal["D02", "D03", "D04"] = Field("D02", title="Fresh simulator trials",
                             description="D02 service, D03 grid or D04 water. The recorded study covers all 30.")
    objectives: str = Field("", max_length=150,
                            description="Leave blank for all measurements or choose from " + ", ".join(CHANNELS))
    settings: str = Field("", max_length=1600, json_schema_extra={"accept": ".json"},
                          description="Leave blank for an automatic simulator pilot or specify fixed inputs and "
                                      "ranges. " + Experiment.model_fields["settings"].description)
    rounds: int = Field(16, ge=1, le=24, title="Simulator trial limit",
                        description="Stop earlier if all methods pass a fresh recheck.")


def priority(s, goal, channel, max_depth):
    rows = s.db.db.execute("""
        SELECT e.run FROM episodes e JOIN results USING(run)
        WHERE valid=1 AND kind='learn' AND json_extract(body,'$.selection.goal')=?
          AND json_extract(body,'$.schema.target')=? ORDER BY seq DESC LIMIT 12
        """, (goal, channel))
    history = [s.record(r[0])[1] for r in rows]
    successes = sum(r["state"] == "trial" for r in history)
    failures = len(history) - successes
    # Beta(1,1) predictive success and a smoothed estimate of visits.
    probability = (1 + successes) / (2 + len(history))
    cost = (1 + sum(sum(a["visits"] for a in r["attempts"]) for r in history)) / (len(history) + 1)
    last = history[0] if history else None
    rechecked = (last and last["state"] == "trial" and last["route"] == "reuse"
                 and s.active(last["scope"]) == last)
    varied = last and last.get("observed_span", 0) > last["limits"]["tolerance"]
    verified = rechecked and varied
    return dict(channel=channel, completed=bool(verified), attempts=len(history),
                failures=failures, flat=bool(rechecked and not varied),
                expected_success=probability, expected_visits=cost,
                priority=(1 - probability) / ((1 + len(history)) * (1 + cost ** .5)),
                depth=min(max_depth, 1 + failures))


def prepare_study(project):
    with closing(Journal(project)) as s:
        latest = s.db.db.execute("""
            SELECT e.valid FROM episodes e JOIN results r USING(run)
            WHERE e.kind='reason' AND json_array_length(r.body,'$.domains')>0
            ORDER BY e.seq DESC LIMIT 1""").fetchone()
        if latest and not latest[0]:
            return dict(state="withdrawn")
        study, recalled = study_project(s, "")
        return dict(run=study["run"], recalled=recalled, state=study["state"], score=study["score"],
                    domains=len(study["domains"]), groups=len(study["split"]))


def practice(args):
    objectives = ([r.strip() for r in args.objectives.split(",")]
                  if args.objectives.strip() else list(CHANNELS))
    need(len(set(objectives)) == len(objectives) and set(objectives) <= set(CHANNELS),
         "Select one or more distinct supported measurements.")
    pilot, recalled = None, False
    try:
        study = prepare_study(args.project)
        if not args.settings.strip():
            pilot, recalled = design.choose(args.project, args.domain, CHANNELS)
    except control.Stopped:
        return Result(summary="Practice is stopped. Earlier records remain in project memory.",
                      data=dict(rows=[], project=args.project, remaining=objectives, state="stopped"))
    goal = digest([args.model_dump(exclude={"rounds", "objectives"}), study.get("run"), pilot and pilot["run"]])
    reports = []
    sources = set()
    stopped = False
    for _ in range(args.rounds):
        with closing(Journal(args.project)) as s:
            ranking = [priority(s, goal, channel, args.depth) for channel in objectives]
            ready = [r for r in ranking if not r["completed"] and not r["flat"]]
            if not ready:
                break
            # Cover unsampled measurements, then prioritize observed gaps per unit of work.
            target = max(ready, key=lambda r: (not r["attempts"], r["priority"]))
            settings = json.dumps(pilot["choices"][target["channel"]]["settings"]) if pilot else args.settings
            trial = Experiment(domain=args.domain, response=target["channel"], settings=settings,
                               samples=128 if target["failures"] else min(128, 48 + 8 * target["attempts"]))
            limits = dict(tolerance=args.tolerance, budget=args.budget, depth=target["depth"])
            selection = dict(goal=goal, ranking=ranking, selected=target["channel"], pilot=pilot and pilot["run"])
            try:
                control.checkpoint("Choosing the next experiment")
                r = acquire(s, *experiment(trial), limits, args.probes, selection=selection)
            except control.Stopped:
                stopped = True
                break
            sources.update(r["source"]["paths"])
            reports.append(dict(target=target["channel"], route=r["route"], state=r["state"],
                                matches=r["score"]["matches"], tested=r["score"]["n"],
                                review=r.get("review"),
                                visits=sum(a["visits"] for a in r["attempts"]), run=r["run"]))
    with closing(Journal(args.project)) as s:
        outcomes = [priority(s, goal, c, args.depth) for c in objectives]
    remaining = [r["channel"] for r in outcomes if not r["completed"]]
    flat = [r["channel"] for r in outcomes if r["flat"]]
    state = "stopped" if stopped else "idle" if not remaining else (
        "awaiting variation" if remaining == flat else "budget reached")
    if pilot:
        sources.add(pilot["run"])
    if "run" in study:
        sources.add(study["run"])
        intro = (f"{'Reopened' if study['recalled'] else 'Tested'} the {study['domains']}-domain study. "
                 f"{study['score']['matches']} of {study['score']['n']} withheld sets matched. ")
    else:
        intro = "The domain study remains withdrawn. "
    status = "Practice reached its trial limit." if state == "budget reached" else f"Practice is {state}."
    trials = "trial" if len(reports) == 1 else "trials"
    return Result(summary=intro + f"Completed {len(reports)} simulator {trials}. {len(objectives) - len(remaining)} of "
                          f"{len(objectives)} objectives passed a fresh recheck. {status}",
                  data=dict(rows=reports, project=args.project, remaining=remaining, state=state, study=study,
                            pilot=pilot, reused_pilot=recalled, constant=flat),
                  sources=sorted(sources),
                  limitations=["The domain study uses recorded evidence. Only the specified simulator receives fresh inputs.",
                               "A constant output may be predictable without any useful discovery."])
