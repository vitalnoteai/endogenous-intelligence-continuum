"""Replay approved plans or collect new local measurements in the P8 service models."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from secrets import token_bytes
from typing import Literal

from pydantic import Field

from .campaign_store import load_record
from .campaigns import induce, examine, check_program, submit, best_setting, universal
from .journal import Journal
from .sources import Project
from ..kit.engine import digest, need
from ..contracts import Skill, Result


ROOT=Path(__file__).resolve().parents[2]/"verification"/"p8"
# Display metadata from DOMAIN_PLAN.md and the three published service contracts.
# Never loaded into a learner worker.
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
    mode: Literal["Reviewed case","New workload","New installation"] = Field(
        "Reviewed case",description="A new installation includes local calibration on six separate jobs.")
    campaign: int = Field(3,ge=1,le=3,description="Which reviewed version to use for the first two modes.")
    site: int = Field(1,ge=1,le=3,description="Installation number.")
    group: int = Field(1,ge=1,le=128,description="Reviewed job number. New workloads use fresh randomness.")
    installation_run: str = Field("",pattern=r"^(?:[0-9a-f]{32})?$",
        description="Optional local calibration ID for a new workload at the same installation.")


def _archived(number,domain,site):
    root=ROOT/"results"/str(number)
    path=root/"seal.json"
    seal=load_record(path)
    need(digest(load_record(root/"decision.json"))==digest(dict(generation=number,custody=True,review=True,
         seal=sha256(path.read_bytes()).hexdigest(),streak=number)) and seal["eligible"] is True,
         "Missing approval or changed evidence.")
    d=seal["domains"][domain]
    pool=d["child"]
    plan=pool.get(str(site),seal["universal"]["program"])
    check_program(plan)
    return plan,seal["universal"]["program"],str(site) in pool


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
    replay=args.mode=="Reviewed case"
    need(bool(args.installation_run)==(prior is not None),"Local calibration is missing.")
    g=1 if new or prior else args.campaign
    token=author.entropy("held-"+str(g)) if replay else token_bytes(32)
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
        wiring=author.entropy("layout")
        program,baseline,calibrated=_archived(g,f,s)
    task=author.generate(token,g,"held",f,i,s,wiring)
    decision,artifact,rows=_solve(author,task,program)
    if replay:
        folder=ROOT/"results"/str(g)
        path=folder/"records.json.gz"
        need(sha256(path.read_bytes()).hexdigest()==load_record(folder/"complete.json")["records.json.gz"],
             "The recorded submissions changed.")
        saved=load_record(path)[(NAMES.index(args.domain)*128+i)*3+s]
        need((saved["family"],saved["group"],saved["site"])==(f,i,s)
             and digest(saved["arms"]["child"])==digest(decision),"The recorded case did not replay.")
    view=[dict(component=j+1,**dict(zip(columns,p["choice"],strict=True)))
          for j,p in enumerate(artifact["plans"])]
    return dict(type="campaign",target=args.domain,state="replayed" if replay else "checked locally",
                mode=args.mode,campaign=None if new or prior else g,site=args.site,group=args.group,
                installation_run=args.installation_run,
                source=digest(task),seed=None if replay else token.hex(),probe_plan=program,training=training,
                calibrated=calibrated,original_queries=len(baseline["probes"]),decision=decision,
                artifact=artifact,options=view,observations=rows)


def _reviewed_matrix(matrix,reviews):
    """Check the displayed prices against the separate grader's decisions."""
    names={n[:3]:n.split(" · ")[1] for n in NAMES}
    index={(r["family"],r["campaign"]):r for r in reviews}
    need(matrix.keys()==names.keys() and len(index)==len(reviews)==3*len(names)
         and all(len(series)==3 for series in matrix.values()),"Incomplete campaign summary.")
    for g in range(1,4):
        seal=sha256((ROOT/"results"/str(g)/"seal.json").read_bytes()).hexdigest()
        for f,name in names.items():
            row=matrix[f][g-1]
            record=index.get((f,g))
            need(record and record["passed"] is True and row["decision"]=="demonstrated"
                 and row["service"]==name and row["campaign"]==g and row["seal"]==seal
                 and row["complete_optimal_services"]==record["complete"]==record["groups"]*3
                 and all(row[arm+"_credits"]==record["median_credits"][arm]
                         for arm in ("original","parent","child","external"))
                 and all(record["tests"][arm]["passed"] is True
                         and row[arm+"_saving"]==record["tests"][arm]["median"]
                         for arm in ("original","parent","external")),"Unmatched campaign summary.")
    return matrix


def service(args):
    from verification.p8.author import author
    with closing(Journal(args.project)) as log:
        log.begin("campaign",domain=args.domain,mode=args.mode)
        prior=log.record(args.installation_run)[1] if args.installation_run else None
        data=perform(args,author,prior)
        if args.mode=="Reviewed case":
            # Keep the reviewed portfolio separate from any new, unreviewed run.
            matrix=_reviewed_matrix(load_record(ROOT/"summary.json"),
                                    load_record(ROOT/"review"/"evidence"/"summary.json"))
            data["comparison"]=matrix[args.domain[:3]]
            data["matrix"]=[dict(service=name,savings=[row["parent_saving"] for row in matrix[name[:3]]])
                            for name in NAMES]
        log.event("plan-checked",source=data["source"],program=digest(data["probe_plan"]),
                  receipt=digest(data["decision"]))
        with log.commit(data,parents=[args.installation_run] if prior else []):
            pass
    count=data["decision"]["queries"]
    return Result(summary=f"All six service components passed. The planner used {count} simulator readings.",
                  data=data,sources=[data["source"]],
                  limitations=["Single offline workload. Local experiments cannot qualify a new release.",
                               "Probe counts exclude calibration. Campaign comparisons include preparation."])


SKILLS=[Skill("eic.campaigns","Test a service plan","Inspect a reviewed decision or let EIC learn the "
              "controls of a new installation in any of the 30 offline services.",["Invent","Validate"],
              CampaignCase,service,persistent=True)]
