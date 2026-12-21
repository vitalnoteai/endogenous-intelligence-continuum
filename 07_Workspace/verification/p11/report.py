"""Build the workspace view of the local practice and the two independent trials."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_bytes())


def practice():
    previous=read("policy.json")
    extra=read("recovery.json")
    rows=[]
    for label,run in (("Previous ranking",previous["before"]),("Learned ranking",previous["after"]),
                      ("Single pass",extra["single"]),("Recovery",extra["composed"]),("Wider search",extra["wider"])):
        rows.append(dict(method=label,solved=run["passed"],attempts=len(run["cases"]),visits=run["visits"]))
    return dict(rows=rows,selected=previous["active"],schedules=len(read("proposal.json")["plans"]),
                repairs=len(previous["change"]["gains"]),losses=len(previous["change"]["losses"]),
                recovery=len(extra["change"]["gains"]),regressed=len(extra["change"]["losses"]))


def comparisons(data):
    names={"eic":"EIC with model","draft":"EIC draft","first":"GPT-6.3 Astra","second":"GPT-6.2 Astra",
           "panel":"AI panel","local_parent":"Local original","local_learned":"Local learned"}
    summary=[]
    for arm,label in names.items():
        row={"entrant":label}
        for tag in "AB":
            for track in ("structured","open"):
                items=[p for p in data["projects"] if p["suite"]==tag and p["track"]==track]
                n=sum(r["passes"][arm] for r in items)
                row[tag+" "+("programs" if track=="structured" else "written")]=f"{n}/{len(items)}"
        summary.append(row)
    yield dict(title="Accepted work by suite",rows=summary,
               description="Each suite had seven programs and seven written assignments. "
               "The local learner abstained on written work. The panel combined the two direct drafts "
               "in a third session. EIC used a separate GPT-6.3 Astra draft.")
    for tag in "AB":
        tasks={t["id"]:t for t in read(f"runs/{tag}/questions.json")}
        answers={kind:read(f"runs/{tag}/{kind}.json")["outputs"] for kind in ("structured","open")}
        rows=[]
        examples=[]
        for p in data["projects"]:
            if p["suite"]!=tag:
                continue
            key=p["id"]
            kind=p["track"]
            row=dict(task=key,area=p["area"],work="program" if kind=="structured" else "written")
            def status(arm):
                if arm in p["missing"]:
                    return "withheld"
                return "pass" if p["passes"][arm] else "fail"
            row.update({name:status(arm) for arm,name in names.items()})
            rows.append(row)
            answer=answers[kind]["eic"]["delivery"][key]
            if kind=="open":
                note="The model supplied the written work. Both reviewers accepted it."
            elif p["changed"] and not p["program_changed"]:
                before=answers[kind]["draft"]["delivery"][key]["predictions"]
                note=f"Recomputing predictions corrected the draft. Its submitted values were {before}."
            else:
                note="The draft program and predictions passed unchanged."
            examples.append(dict(title=key+" · "+p["area"]+" · "+row["work"],
                                 answer=answer,goal=tasks[key]["goal"],assessment=note))
        yield dict(title="Suite "+tag,rows=rows,examples=examples,
                   description="Both reviewers checked every submission before learning its source. "
                   "Withheld answers count as failures. Expand a task to see the goal and the assisted answer.")
    timing=[dict(suite=t["suite"],track=t["track"],**{names[k]:round(t["seconds"][k],2)
            for k in ("first","second","panel","draft","eic")}) for t in data["timing"]]
    yield dict(title="Elapsed seconds per bundle",rows=timing,
               description="Each bundle shared a 360 second deadline. Times include prerequisite sessions. "
               "We lack the full costs of these runs and human work.")


def dashboard():
    data=read("scores.json")
    seen=[c for c in data["comparisons"] if c["lineages"]]
    ties=sum(c["difference"]==0 for c in seen)
    checked=len(data["projects"])*len(data["passed"])
    gaps=len(data["comparisons"])-len(seen)
    sections=list(comparisons(data))
    synthetic=read("validation.json")["arms"]
    review=read("transfer_scores.json")
    followup=[]
    for p in review["projects"]:
        result={k:"pass" if v else "withheld" for k,v in p["passes"].items()}
        followup.append(dict(task=p["id"],area=p["area"],**result))
    sections.append(dict(title="Fresh tests without model help",
        description="The reviewers wrote two more sets of seven programs. Each had 160 additional private checks. "
        "Portfolio solved three more cases on A but lost B01. Both reviewers vetoed automatic adoption. "
        "These task numbers refer to the new sets only.",rows=followup))
    sections.append(dict(title="New local search on fresh practice",
        description="EIC learned which intermediate computations to keep. Breadth uses the earlier ranking "
        "with the same limits as Portfolio. Portfolio lost one of the cases Breadth solved. "
        "It remains optional.",
        rows=[dict(method=k.title(),solved=a["passed"],attempts=len(a["cases"]),visits=a["visits"],
                   branchPairs=a["branches"]) for k,a in synthetic.items()]))
    guard=read("guard_result.json")
    sections.append(dict(title="A rejected retry",
        description="On 128 new exercises EIC preserved completed answers and searched again only after abstaining. "
                    "It rejected the learned retry because it added more wrong answers than the control.",
        rows=[dict(method=title,solved=r["passed"],newErrors=r["wrong_retries"],visits=r["visits"])
              for title,r in zip(("First search","Closeness retry","Learned retry"),guard["strategies"],strict=True)]))
    agreement=read("agreement_result.json")
    methods=[]
    for k in ("initial","plurality","consensus"):
        r=agreement[k]
        methods.append(dict(method=k.title(),solved=r["solved"],wrong=len(r["cases"])-r["solved"]-r["withheld"],
                            withheld=r["withheld"],addedCorrect=r["gains"],addedWrong=r["new_errors"],
                            visits=r["visits"]))
    sections.append(dict(title="When two searches agree",rows=methods,
        description="On 192 fresh exercises EIC kept the first answer when available. After an abstention, "
                    "plurality accepts a lone answer. Consensus requires both searches to agree. This recovered "
                    "three correct answers and added no wrong ones. The 48 initial mistakes remain. "
                    "Select Consensus on new observations to try this optional rule."))
    return dict(mode="study",target="P11 comparison",state="open",practice=practice(),sections=sections,
                summary=f"P11 remains open. Both AI reviewers agreed on {checked} decisions. "
                f"Model-assisted EIC tied in {ties} of {len(seen)} recorded comparisons. "
                f"{gaps} comparisons lack a human team or total cost data.",
                limits=["One assignment per area, suite and track leaves the full uncertainty range. "
                        "Some problems share the same underlying method across suites.",
                        "Both reviewers worked separately on shared infrastructure. Neither endorsed a pass.",
                        "The written research tasks tested short investigations. Sustained research remains untested.",
                        "A program matching the examples can still fail on hidden inputs."])
