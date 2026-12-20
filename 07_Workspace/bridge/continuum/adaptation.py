"""Run a local learning-rule experiment. Retired decisions stay read-only."""
from contextlib import closing
from pathlib import Path
import gzip
import json
from statistics import median

from pydantic import Field
from .generations import develop, challenge, revise, validate, digest, _examples, schedule, readout
from .journal import Journal
from .problem import contract
from .sources import Project
from ..kit.engine import need
from ..contracts import Result, Skill


RESULTS=Path(__file__).resolve().parents[2]/"verification"/"p7"/"results"
STAGES=("proposal","validation","audit")


class Histories(Project):
    attempt: int = Field(1,ge=1,le=6,description="Replay a recorded attempt. Begin with 1.")
    histories: str = Field("",max_length=500000,json_schema_extra={"accept":".json"},
        description="Optional custom parent and six histories in three pairs. This replaces the recorded example.")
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


def _read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def recorded(folder):
    need((folder/"seal.json").is_file(),"That attempt is unavailable. Choose a recorded attempt.")
    seal=json.loads((folder/"seal.json").read_bytes())
    tasks=_read(folder/"development.json.gz")
    need(seal["development"]==digest_file(tasks),"Development evidence changed.")
    groups=[{k:t[k] for k in ("rows","winners","regret")} for t in tasks]
    packet={"parent":seal["parent"],**{k:groups[2*i:2*i+2] for i,k in enumerate(STAGES)}}
    return packet,seal


def digest_file(value):
    from hashlib import sha256
    from ..kit.engine import js
    return sha256((js(value)+"\n").encode()).hexdigest()


def _summary(folder,seal):
    decision=json.loads((folder/"decision.json").read_bytes())
    need(decision["seal"]==digest_file(seal),"Mismatch between candidate and recorded verdict.")
    view=dict(approved=decision["custody"] and decision["review"],streak=decision["streak"],
              fee=seal["child_fee"],curves=[])
    if not (folder/"records.json.gz").exists():
        return view
    records=_read(folder/"records.json.gz")
    for family,service,unit in (("D22","Port turnaround","minutes"),("D23","Procurement","cents"),
                                ("D14","Computing energy","watt-minutes")):
        groups=[r["arms"] for r in records if r["family"]==family]
        need(len(groups)==128,"Incomplete service record.")
        lines={}
        for arm in ("parent","child","ancestor"):
            costs=[]
            for group in groups:
                values=group[arm]["curve"]
                cost=next((4*i for i in range(1,len(values)) if
                           10*max(values[i-1:i+1])<=9*group["ancestor"]["curve"][0]),None)
                if cost is not None:
                    costs.append(cost)
            lines[arm]=dict(hit=len(costs),credits=median(costs) if costs else None,
                loss=[round(sum(g[arm]["curve"][i] for g in groups)/(128*3072),4) for i in range(129)])
        view["curves"].append(dict(service=service,unit=unit,lines=lines))
    return view


def adapt(args):
    seal=None
    if args.histories:
        packet=contract.loads(args.histories)
    else:
        folder=RESULTS/str(args.attempt)
        packet,seal=recorded(folder)
    with closing(Journal(args.project)) as log:
        log.begin("generations",source=digest(packet))
        result=experiment(packet)
        proposal=result["proposal"]
        log.event("proposal",origin=proposal["origin"],edit=proposal["edit"],
                  alternatives=len(proposal["alternatives"]))
        if seal:
            need(result["child"]==seal["child"] and result["checks"]==seal["proposal"]["checks"]
                 and all(v==seal["proposal"][k] for k,v in proposal.items()),"Retired experiment did not replay.")
            result.update(recorded=_summary(folder,seal),attempt=args.attempt)
        if args.observations:
            selected="child" if result["state"]=="proposed" and (not seal or
                       result["recorded"]["approved"]) else "parent"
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
                  limitations=["Development checks cannot promote a rule. Recorded outcomes describe earlier trials."])


SKILLS=[Skill("eic.generations","Test a learning rule","Let EIC propose a change to how examples share information. "
    "Test it on fresh histories or replay a reviewed attempt.",["Invent","Validate"],Histories,adapt,persistent=True)]
