"""Local, exact decisions from written requirements, with traceable changes."""
from contextlib import closing
import json
from pathlib import Path

from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import digest, need
from .journal import Journal
from .sources import Project, parse_object

EVIDENCE = Path(__file__).resolve().parents[2]/"verification"/"p11"/"decisions"


class Decision(Project):
    request: str = Field("",max_length=100000,title="Project or change",
        description="Leave empty for the P11 decision. For a new project supply JSON with context, domains "
                    "and goal. For a change supply context and goal. Use one sentence per line.",
        json_schema_extra={"accept":".json"})
    initial: str = Field("",pattern="^(?:[0-9a-f]{32})?$",title="Original decision ID",
        description="Enter the saved ID only when applying a change in this project.")


def readable(answer):
    # Preserve exact counts beyond the integer precision of a browser.
    return {k:str(v) if type(v) is int and abs(v)>2**53-1 else v for k,v in answer.items()}


def decide(text,prior):
    from .finite.solver import Reasoner
    policy=json.loads((EVIDENCE/"validate.json").read_bytes())
    engine_type=Reasoner
    acceptance=EVIDENCE/"capacity_result.json"
    if acceptance.is_file() and json.loads(acceptance.read_bytes())["retained"] is True:
        from .finite.sparse import Adaptive
        engine_type=Adaptive
    engine=engine_type(policy["active"])
    supplied=parse_object(text)
    before=None
    if prior is None:
        problem,change=supplied,None
    else:
        need(prior.get("type")=="finite_decision" and not prior.get("initial"),"Choose an original decision.")
        problem,change=parse_object(prior["request"]),supplied
        before,_=engine.solve(problem)
        need(readable(before)==prior["answer"],"Original calculation changed. Submit a new project.")
    answer,trace=engine.solve(problem,change)
    names=list(problem["domains"])
    if "plan" in trace:
        trace["sequence"]=[names[i] for i in trace["plan"]["order"]]
        trace["plan"]["estimates"]=[str(v) for v in trace["plan"]["estimates"]]
    return dict(type="finite_decision",request=text,target=problem["context"][:100],
                state="optimal" if answer["choice"] else "infeasible",
                context=problem["context"],goal=problem["goal"],domains=problem["domains"],
                change=change,answer=readable(answer),trace=trace,
                initial=prior["run"] if prior else None,previous=readable(before) if before else None)


def run(args):
    text=args.request.strip()
    need(text or not args.initial,"Supply the new evidence for this decision.")
    with closing(Journal(args.project)) as journal:
        if text:
            prior=journal.record(args.initial)[1] if args.initial else None
            try:
                item=decide(text,prior)
            except ModuleNotFoundError:
                raise ValueError("Install the scientific dependencies from requirements-native.txt.") from None
            out=item["answer"]
            summary=(f'{out["feasible"]} feasible choices. Best total {out["best"]}. '
                     f'{out["optimal"]} optimal choices.' if out["choice"] else "No feasible choice remains.")
            limits=["Only the explicit sentences are binding. Context describes the project.",
                    "A saved initial calculation is rebuilt before applying a change. Reuse counts refer to "
                    "the updated calculation only."]
        else:
            from verification.p11.decisions.report import dashboard
            item=dashboard()
            summary=item["summary"]
            limits=item["limits"]
        source=digest(item)
        journal.begin(item["type"],source=source,initial=args.initial)
        if text:
            journal.event("plan",trace=item["trace"])
            journal.event("result",answer=item["answer"])
        else:
            journal.event("assessment",result=item["state"],record=source)
        with journal.commit(item,parents=[args.initial] if args.initial else []):
            pass
    return Result(summary=summary,data=item,sources=[source],limitations=limits)


SKILLS=[Skill("eic.decide","Solve a decision",
              "Inspect the P11 decision or find an optimal assignment, count alternatives and revise the result.",
              ["Invent","Analyze","Validate"],Decision,run,persistent=True)]
