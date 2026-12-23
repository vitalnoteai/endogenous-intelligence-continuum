"""Run a local learning-rule experiment."""
from contextlib import closing
from pathlib import Path
import json

from pydantic import Field
from .generations import develop, challenge, revise, validate, digest, _examples, schedule, readout
from .journal import Journal
from .problem import contract
from .sources import Project
from ..kit.engine import need
from ..contracts import Result, Skill


SAMPLES=Path(__file__).resolve().parent/"samples"/"histories.json"
STAGES=("proposal","validation","audit")


class Histories(Project):
    sample: int = Field(1,ge=1,le=3,description="Which set of sample histories to learn from.")
    histories: str = Field("",max_length=500000,json_schema_extra={"accept":".json"},
        description="Optional custom parent and six histories in three pairs. This replaces the sample.")
    observations: str = Field("",max_length=500000,json_schema_extra={"accept":".json"},
        description="Optional new table with rows and observations. Inspect which row the rule would ask about next.")


def practice(rule,packet):
    need(type(packet) is dict and set(packet)=={"rows","observations"} and
         type(packet["observations"]) is list,"Expected rows and a list of observations.")
    plan=schedule(dict(rule=rule,rows=packet["rows"],mode="normal"))
    order=plan["order"]
    history=packet["observations"]
    n=len(history)
    need(n<=len(order) and all(type(pair) is list and len(pair)==2 and type(pair[0]) is int and
         pair[0]==i for pair,i in zip(history,order)),"Observations must follow the selected query order.")
    choices=readout(plan,[value for _,value in history],[0,0])
    # Unlike the scored service, a practice preview can show unanswered rows explicitly.
    known=[a if k<n else None for a,k in zip(choices,plan["owner"],strict=True)]
    return dict(source=digest(packet),schedule=digest(plan),observed=n,covered=len(known)-known.count(None),
                answers=known,next=order[n] if n<len(order) else None)


def experiment(packet):
    need(type(packet) is dict and set(packet)=={"parent",*STAGES},"Expected parent, proposal, validation and audit.")
    parent=packet["parent"]
    validate(parent)
    need(all(type(packet[k]) is list and len(packet[k])==2 and
             all(type(t) is dict and "rows" in t for t in packet[k]) for k in STAGES),"Expected six tables.")
    # Reordering an earlier table cannot create a fresh split.
    ids=[]
    for k in STAGES:
        _examples(packet[k])
        for t in packet[k]:
            ids.append(digest(sorted(map(digest,t["rows"]))))
    need(len(set(ids))==6,"The three stages must use different tables.")
    proposal=develop(dict(rule=parent,tasks=packet["proposal"]))
    child=parent
    decisions={}
    if proposal["edit"]:
        child=revise(parent,proposal["edit"])
        for stage in STAGES[1:]:
            block=challenge(dict(rule=parent,edit=proposal["edit"],tasks=packet[stage],phase=stage))
            proposal["trials"].extend(block["trials"])
            proposal["reversal"]=block["reversal"]
            decisions[stage]=block["passed"]
    return dict(parent=parent,child=child,checks=decisions,proposal=proposal,
                state="proposed" if decisions and all(decisions.values()) else "retained")


def adapt(args):
    if args.histories:
        packet=contract.loads(args.histories)
    else:
        packet=json.loads(SAMPLES.read_bytes())[args.sample-1]
        packet.pop("expected")
    with closing(Journal(args.project)) as log:
        log.begin("generations",source=digest(packet))
        result=experiment(packet)
        proposal=result["proposal"]
        log.event("proposal",origin=proposal["origin"],edit=proposal["edit"],
                  alternatives=len(proposal["alternatives"]))
        if args.observations:
            selected="child" if result["state"]=="proposed" else "parent"
            preview=practice(result[selected],contract.loads(args.observations))
            result["practice"]=dict(rule=selected,**preview)
            log.event("practice",rule=digest(result[selected]),source=preview["source"],
                      schedule=preview["schedule"],observed=preview["observed"])
        result.update(type="generations",target="Test a learning rule")
        log.event("development-checks",checks=result["checks"],result=result["state"])
        with log.commit(result):
            pass
    reason=("A reversible change passed both development checks." if result["state"]=="proposed"
            else "The learner kept its current rule.")
    sources=[digest(packet)]
    if args.observations:
        sources.append(preview["source"])
    return Result(summary=reason,data=result,sources=sources,
                  limitations=["These checks are part of learning. They cannot by themselves promote a rule."])


SKILLS=[Skill("eic.generations","Test a learning rule","Let EIC propose a change to how examples share information. "
    "Test it on fresh histories or on a sample.",["Invent","Validate"],Histories,adapt,persistent=True)]
