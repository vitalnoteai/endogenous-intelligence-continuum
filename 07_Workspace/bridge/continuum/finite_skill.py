"""Local, exact decisions from written requirements, with traceable changes."""
from contextlib import closing
import json
from pathlib import Path
from typing import Literal

from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import digest, need
from .journal import Journal
from .sources import Project, parse_object

HERE = Path(__file__).resolve().parent
LEARNED, SAMPLE = HERE/"learned"/"decisions.json", HERE/"samples"/"decision.json"


class Decision(Project):
    request: str = Field("",max_length=100000,title="Project or change",
        description="JSON with context, domains and goal. For a change supply context and goal. "
                    "Use one sentence per line. Leave empty to try a sample.",
        json_schema_extra={"accept":".json"})
    initial: str = Field("",pattern="^(?:[0-9a-f]{32})?$",title="Original decision ID",
        description="Enter the saved ID only when applying a change in this project.")
    method: Literal["adaptive","dense"] = Field("adaptive",title="Capacity handling",
        description="Adaptive can combine compatible partial choices after a table limit. Dense uses only "
                    "the original method. Revisions keep the original decision's method.")


def readable(answer):
    # Preserve exact counts beyond the integer precision of a browser.
    return {k:str(v) if type(v) is int and abs(v)>2**53-1 else v for k,v in answer.items()}


def decide(text,prior,method="adaptive"):
    from .finite.solver import Reasoner
    if prior is not None:
        need(prior.get("type")=="finite_decision" and not prior.get("initial"),"Choose an original decision.")
        method=prior.get("method","dense")
    engine_type=Reasoner
    if method=="adaptive":
        from .finite.sparse import Adaptive
        engine_type=Adaptive
    engine=engine_type(json.loads(LEARNED.read_bytes())["order"])
    supplied=parse_object(text)
    before=None
    if prior is None:
        problem,change=supplied,None
    else:
        problem,change=parse_object(prior["request"]),supplied
        before,_=engine.solve(problem)
        need(readable(before)==prior["answer"],"Original calculation changed. Submit a new project.")
    answer,trace=engine.solve(problem,change)
    names=list(problem["domains"])
    if "plan" in trace:
        trace["sequence"]=[names[i] for i in trace["plan"]["order"]]
        trace["plan"]["estimates"]=[str(v) for v in trace["plan"]["estimates"]]
    return dict(type="finite_decision",request=text,target=problem["context"][:100],method=method,
                state="optimal" if answer["choice"] else "infeasible",
                context=problem["context"],goal=problem["goal"],domains=problem["domains"],
                change=change,answer=readable(answer),trace=trace,
                initial=prior["run"] if prior else None,previous=readable(before) if before else None)


def run(args):
    text=args.request.strip()
    need(text or not args.initial,"Supply the new evidence for this decision.")
    with closing(Journal(args.project)) as journal:
        prior=journal.record(args.initial)[1] if args.initial else None
        try:
            item=decide(text or SAMPLE.read_text("utf-8"),prior,args.method)
        except ModuleNotFoundError:
            raise ValueError("Install the dependencies in requirements.txt.") from None
        out=item["answer"]
        summary=(f'{out["feasible"]} feasible choices. Best total {out["best"]}. '
                 f'{out["optimal"]} optimal choices.' if out["choice"] else "No feasible choice remains.")
        source=digest(item)
        journal.begin(item["type"],source=source,initial=args.initial)
        journal.event("plan",trace=item["trace"])
        journal.event("result",answer=item["answer"])
        with journal.commit(item,parents=[args.initial] if args.initial else []):
            pass
    return Result(summary=summary,data=item,sources=[source],
                  limitations=["Only the explicit sentences are binding. Context describes the project.",
                               "A saved initial calculation is rebuilt before applying a change. Reuse counts refer to "
                               "the updated calculation only."])


SKILLS=[Skill("eic.decide","Solve a decision",
              "Find an optimal assignment from written requirements, count the alternatives and revise the result.",
              ["Invent","Analyze","Validate"],Decision,run,persistent=True)]
