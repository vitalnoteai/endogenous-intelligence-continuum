"""Budgeted autonomous practice against the repository's observable simulator outputs."""
from contextlib import closing
from typing import get_args

from pydantic import Field

from ..contracts import Result
from ..kit.engine import digest, need
from . import control
from .journal import Journal
from .learning import acquire
from .sources import Experiment, Limits, experiment

CHANNELS = get_args(Experiment.model_fields["response"].annotation)


class Practice(Limits):
    domain: str = Field("D02", pattern="^D0[234]$", description="D02 service, D03 grid or D04 water.")
    objectives: str = Field("available,closing_wear", max_length=150,
                            description="Choose measurements to predict, separated by commas. " + ", ".join(CHANNELS))
    settings: str = Field('{"source":[0.1,1],"wear":[0,1]}', json_schema_extra={"accept": ".json"},
                          description=Experiment.model_fields["settings"].description)
    rounds: int = Field(4, ge=1, le=8, description="Stop after this many trials or when all methods pass a fresh recheck.")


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
    verified = (last and last["state"] == "trial" and last["route"] == "reuse"
                and s.active(last["scope"]) == last)
    return dict(channel=channel, completed=bool(verified), attempts=len(history),
                expected_success=probability, expected_visits=cost,
                priority=(1 - probability) / ((1 + len(history)) * (1 + cost ** .5)),
                depth=min(max_depth, 1 + failures))


def practice(args):
    objectives = [r.strip() for r in args.objectives.split(",")]
    need(len(set(objectives)) == len(objectives) and set(objectives) <= set(CHANNELS),
         "Select one or more distinct supported measurements.")
    goal = digest(args.model_dump(exclude={"rounds", "objectives"}))
    reports = []
    sources = set()
    stopped = False
    for _ in range(args.rounds):
        with closing(Journal(args.project)) as s:
            ranking = [priority(s, goal, channel, args.depth) for channel in objectives]
            ready = [r for r in ranking if not r["completed"]]
            if not ready:
                break
            # Cover unsampled measurements, then prioritize observed gaps per unit of work.
            target = max(ready, key=lambda r: (not r["attempts"], r["priority"]))
            trial = Experiment(domain=args.domain, response=target["channel"], settings=args.settings,
                               samples=min(128, 48 + 8 * target["attempts"]))
            limits = dict(tolerance=args.tolerance, budget=args.budget, depth=target["depth"])
            selection = dict(goal=goal, ranking=ranking, selected=target["channel"])
            try:
                control.checkpoint("Choosing the next experiment")
                r = acquire(s, *experiment(trial), limits, args.probes, selection=selection)
            except control.Stopped:
                stopped = True
                break
            sources.update(r["source"]["paths"])
            reports.append(dict(target=target["channel"], route=r["route"], state=r["state"],
                                matches=r["score"]["matches"], tested=r["score"]["n"],
                                visits=sum(a["visits"] for a in r["attempts"]), run=r["run"]))
    with closing(Journal(args.project)) as s:
        remaining = [c for c in objectives if not priority(s, goal, c, args.depth)["completed"]]
    state = "stopped" if stopped else "budget reached" if remaining else "idle"
    return Result(summary=f"Completed {len(reports)} trials. {len(objectives) - len(remaining)} of "
                          f"{len(objectives)} objectives passed a fresh recheck. Practice is {state}.",
                  data=dict(rows=reports, project=args.project, remaining=remaining, state=state),
                  sources=sorted(sources),
                  limitations=["A recheck covers new simulator inputs in the selected ranges only.",
                               "A constant output may be predictable without any useful discovery."])
