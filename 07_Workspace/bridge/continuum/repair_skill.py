"""Infer an integer program from examples, or repair a draft of one, with learned search priorities."""
from contextlib import closing
import json
from pathlib import Path
from typing import Literal

from pydantic import Field

from ..contracts import Result,Skill
from ..kit.engine import digest,need
from .journal import Journal
from .sources import Project

HERE=Path(__file__).resolve().parent
LEARNED,SAMPLE=HERE/"learned"/"repair.json",HERE/"samples"/"repair.json"


class Investigation(Project):
    observations: str=Field("",max_length=40000,title="New integer observations",
                            description="JSON with train, test and an optional draft. Each training row ends "
                                        "in the measured output. Leave blank to try a sample.",
                            json_schema_extra={"accept":".json"})
    strategy: Literal["recovery","single","original","wide","breadth","portfolio","consensus"]=Field(
                     "recovery",title="Local search",
                     description="Recovery tries three short searches. Portfolio uses learned priorities for "
                     "intermediate steps. Breadth uses the same limits with the earlier ranking. "
                     "Consensus tries two searches after Breadth abstains and checks agreement. "
                     "Single, original and wide are earlier methods.")


def unique(pairs):
    result=dict(pairs)
    need(len(result)==len(pairs),"Duplicate keys.")
    return result


def investigate(text,strategy):
    from .self_repair.search import solve
    from .self_repair.revision import repair
    from .self_repair.fallback import apply
    from .self_repair.language import validate
    try:
        data=json.loads(text,object_pairs_hook=unique,parse_constant=lambda _:None)
    except (RecursionError,json.JSONDecodeError):
        raise ValueError("Use one JSON object with train and test rows.") from None
    need(type(data) is dict,"Expected a JSON object.")
    draft=data.pop("draft",None)
    validate(data)
    if draft is not None:
        need(type(draft) is dict and set(draft)=={"program","predictions"},"Use program and predictions for the draft.")
    learnt=json.loads(LEARNED.read_bytes())
    agreement=None
    if strategy=="consensus":
        from .self_repair.consensus import solve as agree
        local,work,agreement=agree(data,learnt["consensus"])
    elif strategy in ("breadth","portfolio"):
        from .self_repair.subgoals import infer
        local,trace=infer(data,learnt[strategy])
        work=[trace]
    elif strategy=="wide":
        local,trace=solve(data,learnt["wide"],width=19,rounds=3,branches=False)
        work=[dict(rule=learnt["wide"],visits=trace["expanded"],fit=local is not None)]
    else:
        local,work=apply(data,learnt[strategy])
    final,proof=repair(data,draft,local)
    if agreement is not None:
        proof["local_agreement"]=agreement
    return dict(mode="local",state="trial" if final else "held",target="Integer program",strategy=strategy,
                witness=proof,answer=final,search=work,observations=data,draft=draft)


def handle(args):
    try:
        item=investigate(args.observations.strip() or SAMPLE.read_text("utf-8"),args.strategy)
    except ModuleNotFoundError:
        raise ValueError("Install the dependencies in requirements.txt.") from None
    if item["answer"]:
        summary=f"An executable program matched all {len(item['observations']['train'])} training rows."
    else:
        summary="No tested program matched every example. Predictions withheld."
    item["type"]="repair_study"
    source=digest(item)
    with closing(Journal(args.project)) as journal:
        journal.begin("repair_study",source=source)
        journal.event("local-search",strategy=args.strategy,passes=item["search"])
        journal.event("diagnosis",proof=item["witness"])
        with journal.commit(item):
            pass
    return Result(summary=summary,data=item,sources=[source],
                  limitations=["Agreement with the available examples can leave several possible rules. "
                               "The submitted query rows have no known targets."])


SKILLS=[Skill("eic.repair","Repair a program",
              "Infer an integer program from examples, or find and mend what is wrong with a draft.",
              ["Invent","Discover","Validate"],Investigation,handle,persistent=True)]
