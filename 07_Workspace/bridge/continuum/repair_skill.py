"""Apply learned search schedules to a new project or inspect independent comparisons."""
from contextlib import closing
import json
from pathlib import Path
from typing import Literal

from pydantic import Field

from ..contracts import Result,Skill
from ..kit.engine import digest,need
from .journal import Journal
from .sources import Project

FOLDER=Path(__file__).resolve().parents[2]/"verification"/"p11"


class Investigation(Project):
    observations: str=Field("",max_length=40000,title="New integer observations",
                            description="Leave blank to inspect the P11 comparison. Or provide JSON with train, "
                                        "test and an optional draft. Each training row ends in the measured output.",
                            json_schema_extra={"accept":".json"})
    strategy: Literal["recovery","single","original","wide","breadth","portfolio","consensus"]=Field(
                     "recovery",title="Local search",
                     description="Recovery tries three short searches. Portfolio uses learned priorities for "
                     "intermediate steps. Breadth uses the same limits with the earlier ranking. "
                     "Consensus tries two searches after Breadth abstains and checks agreement. "
                     "Single, original and wide are earlier controls. Applies only to new observations.")


def investigate(text,strategy):
    from .self_repair.search import solve
    from .self_repair.revision import repair
    from .self_repair.fallback import apply
    from .self_repair.language import validate
    from verification.p11.sessions import unique
    try:
        data=json.loads(text,object_pairs_hook=unique,parse_constant=lambda _:None)
    except (RecursionError,json.JSONDecodeError):
        raise ValueError("Use one JSON object with train and test rows.") from None
    need(type(data) is dict,"Expected a JSON object.")
    draft=data.pop("draft",None)
    validate(data)
    if draft is not None:
        need(type(draft) is dict and set(draft)=={"program","predictions"},"Use program and predictions for the draft.")
    learnt=json.loads((FOLDER/"policy.json").read_bytes())
    recovery=json.loads((FOLDER/"recovery.json").read_bytes())
    agreement=None
    if strategy=="consensus":
        from .self_repair.consensus import solve as agree
        policy=json.loads((FOLDER/"agreement_result.json").read_bytes())
        local,work,agreement=agree(data,policy["active"])
    elif strategy in ("breadth","portfolio"):
        from .self_repair.subgoals import infer
        subgoals=json.loads((FOLDER/"subgoals.json").read_bytes())
        rules=subgoals["active"] if strategy=="portfolio" else [subgoals["incumbent"]]
        local,trace=infer(data,rules)
        work=[trace]
    elif strategy=="wide":
        local,trace=solve(data,learnt["active"],width=19,rounds=3,branches=False)
        work=[dict(rule=learnt["active"],visits=trace["expanded"],fit=local is not None)]
    else:
        policy={"recovery":recovery["active"],"single":recovery["rollback"],"original":[learnt["parent"]]}[strategy]
        local,work=apply(data,policy)
    final,proof=repair(data,draft,local)
    if agreement is not None:
        proof["local_agreement"]=agreement
    return dict(mode="local",state="trial" if final else "held",target="Integer program",strategy=strategy,
                witness=proof,answer=final,search=work,observations=data,draft=draft)


def handle(args):
    supplied=args.observations.strip()
    try:
        if supplied:
            item=investigate(supplied,args.strategy)
            if item["answer"]:
                summary=f"An executable program matched all {len(item['observations']['train'])} training rows."
            else:
                summary="No tested program matched every example. Predictions withheld."
            limits=["Agreement with the available examples can leave several possible rules. "
                    "The submitted query rows have no known targets."]
        else:
            from verification.p11.report import dashboard
            item=dashboard()
            summary=item["summary"]
            limits=item["limits"]
    except ModuleNotFoundError:
        raise ValueError("Install the scientific dependencies from requirements-native.txt.") from None
    item["type"]="repair_study"
    source=digest(item)
    with closing(Journal(args.project)) as journal:
        journal.begin("repair_study",source=source)
        if supplied:
            journal.event("local-search",strategy=args.strategy,passes=item["search"])
            journal.event("diagnosis",proof=item["witness"])
        else:
            journal.event("independent-comparison",fingerprint=source,decision=item["state"])
        with journal.commit(item):
            pass
    return Result(summary=summary,data=item,sources=[source],limitations=limits)


SKILLS=[Skill("eic.repair","Test an autonomous repair",
              "Inspect the seven-area trials or infer and repair an integer program locally. "
              "Runs without contacting a model provider.",
              ["Invent","Discover","Validate"],Investigation,handle,persistent=True)]
