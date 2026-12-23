"""Plan a service from few measurements, using what was learned about its installation or learning it first."""
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_bytes
from typing import Literal

from pydantic import Field

from .campaigns import induce, examine, check_program, submit, best_setting, universal
from .journal import Journal
from .sources import Project
from . import service_models
from ..kit.engine import digest, need
from ..contracts import Skill, Result


LEARNED=Path(__file__).resolve().parent/"learned"/"services.json"
# For display only. Never given to a learner.
SERVICES=[
    ("D01 · Engineering agent","limit add keep"),
    ("D02 · AI services","workers batch ms startup quality power"),
    ("D03 · Microgrid","local capacity import_limit local_price import_price drop"),
    ("D04 · Water distribution","p0 p1 rate0 rate1"),
    ("D05 · Reservoir","first evaporation fee0 fee1"),
    ("D06 · Materials","binder recycled additive"),
    ("D07 · Hospital operations","order start"),
    ("D08 · Emergency services","crews cycle position shift"),
    ("D09 · Public reporting","order minutes"),
    ("D10 · Hospital inventory","code delivery0 delivery1 holding"),
    ("D11 · Follow-up administration","slots reminders"),
    ("D12 · Transplant logistics","pickup connection transfer spares"),
    ("D13 · Power supply","export price0 price1 ramp"),
    ("D14 · Data centers","placement speed power cooling quality"),
    ("D15 · Battery storage","charge charge_pct loss wear"),
    ("D16 · Fabrication","rejects batch setup cycle energy"),
    ("D17 · Manufacturing","order machine setup scrap"),
    ("D18 · Spacecraft supplies","supply recovered quality energy"),
    ("D19 · Maintenance","order crews inspection"),
    ("D20 · Urban transport","first gap seats grams"),
    ("D21 · Railway freight","departure"),
    ("D22 · Port logistics","berth cranes cycle trucks fuel"),
    ("D23 · Supply chain","quantity ship lead price tariff"),
    ("D24 · Wastewater","air rate buffer recovery"),
    ("D25 · Agriculture","water cover expense"),
    ("D26 · Ecosystem recovery","trend bias radius"),
    ("D27 · Community services","order kits mobilize"),
    ("D28 · Telecommunications","bandwidth cache base energy"),
    ("D29 · Digital service support","templates minutes escalate staff"),
    ("D30 · Settlement operations","order advance rate"),
]
NAMES=[name for name,_ in SERVICES]


class CampaignCase(Project):
    domain: str = Field(NAMES[20],json_schema_extra={"enum":NAMES},description="A fictional service model.")
    mode: Literal["Repeatable job","New workload","New installation"] = Field(
        "Repeatable job",description="A new installation includes local calibration on six separate jobs.")
    site: int = Field(1,ge=1,le=3,description="Installation number.")
    group: int = Field(1,ge=1,le=128,description="Job number. New workloads use fresh randomness.")
    installation_run: str = Field("",pattern=r"^(?:[0-9a-f]{32})?$",
        description="Optional local calibration ID for a new workload at the same installation.")


def _calibrated(domain,site):
    """What was learned about this installation: which probes tell its settings apart."""
    held=json.loads(LEARNED.read_bytes())
    plan=held["calibrated"][domain].get(str(site),held["general"])
    check_program(plan)
    return plan,held["general"],str(site) in held["calibrated"][domain],(held["layout"]+"\n").encode()


def _practice(author,domain,site,wiring,token):
    tables=[author.table(author.generate(token,1,stage,domain,j,site,wiring))
            for j,stage in enumerate(("proposal","proposal","selection","selection","audit","audit"))]
    proposal=induce({"tables":tables[:2]})
    plan=proposal["program"]
    checks=[examine(dict(tables=tables[start:start+2],program=plan)) for start in (2,4)]
    need(all(x["passed"] for x in checks),"The local installation failed a calibration check.")
    baseline=universal({})["program"]
    return plan,baseline,dict(proposal=proposal,checks=checks,baseline=baseline,
                              training=433+len(proposal["trials"]),baseline_setup=33)


def _solve(author,task,plan):
    # The only path into the planner is through selected public simulator readings.
    rows=[author.reading(task,x) for x in plan["probes"]]
    result=submit(dict(program=plan,answers=rows))
    setting=result["setting"]
    need(setting is not None,"No fully supported service.")
    artifact=author.artifact(task,setting)
    # Verify after selection, including the hidden checks where applicable.
    measured=author.native(task,setting)
    need(result["forecast"]==digest(author.table(task)) and setting==best_setting(author.private_table(task))
         and measured["violations"]==0,"The chosen plan failed a service check.")
    return dict(result,artifact=digest(artifact),native=measured),artifact,rows


def perform(args,author,prior=None):
    need(args.domain in NAMES,"Choose an assigned service.")
    f=args.domain[:3]
    s,i=args.site-1,args.group-1
    columns=SERVICES[NAMES.index(args.domain)][1].split()
    new=args.mode=="New installation"
    repeat=args.mode=="Repeatable job"
    need(bool(args.installation_run)==(prior is not None),"Local calibration is missing.")
    token=sha256(b"repeatable jobs").digest() if repeat else token_bytes(32)
    training=None
    if prior:
        need(args.mode=="New workload" and prior.get("type")=="campaign" and
             prior.get("mode")=="New installation" and prior.get("run")==args.installation_run and
             prior["site"]==args.site and prior["target"]==args.domain,"Mismatched installation or domain.")
        wiring=bytes.fromhex(prior["training"]["layout_seed"])
        program=prior["probe_plan"]
        baseline=prior["training"]["baseline"]
        calibrated=True
    elif new:
        wiring=token_bytes(32)
        train=token_bytes(32)
        program,baseline,learned=_practice(author,f,s,wiring,train)
        training=dict(learned,development_seed=train.hex(),layout_seed=wiring.hex())
        calibrated=True
    else:
        program,baseline,calibrated,wiring=_calibrated(f,s)
    task=author.generate(token,1,"held",f,i,s,wiring)
    decision,artifact,rows=_solve(author,task,program)
    view=[dict(component=j+1,**dict(zip(columns,p["choice"],strict=True)))
          for j,p in enumerate(artifact["plans"])]
    return dict(type="campaign",target=args.domain,state="checked",
                mode=args.mode,site=args.site,group=args.group,
                installation_run=args.installation_run,
                source=digest(task),seed=None if repeat else token.hex(),probe_plan=program,training=training,
                calibrated=calibrated,original_queries=len(baseline["probes"]),decision=decision,
                artifact=artifact,options=view,observations=rows)


def service(args):
    with closing(Journal(args.project)) as log:
        log.begin("campaign",domain=args.domain,mode=args.mode)
        prior=log.record(args.installation_run)[1] if args.installation_run else None
        data=perform(args,service_models,prior)
        log.event("plan-checked",source=data["source"],program=digest(data["probe_plan"]),
                  receipt=digest(data["decision"]))
        with log.commit(data,parents=[args.installation_run] if prior else []):
            pass
    count=data["decision"]["queries"]
    return Result(summary=f"All six service components passed. The planner used {count} simulator readings.",
                  data=data,sources=[data["source"]],
                  limitations=["One simulated job. The probe count excludes calibration."])


SKILLS=[Skill("eic.campaigns","Test a service plan","Plan any of 30 simulated services from few "
              "measurements, or let EIC learn the controls of a new installation first.",["Invent","Validate"],
              CampaignCase,service,persistent=True)]
