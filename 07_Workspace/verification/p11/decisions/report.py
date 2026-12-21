"""Plain workspace view of the decision evidence. Uses no live model sessions."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent

SAMPLE={
    "context":"A gallery has ten display bays. Choose counts of prints, studies and mosaics.",
    "domains":{"prints":[0,1,2,3,4],"studies":[0,1,2,3,4],"mosaics":[0,1,2,3]},
    "goal":"Require prints + studies + 2*mosaics <= 10.\nRequire prints >= 1.\n"
           "Require studies >= 1.\nMaximize 4*prints + 5*studies + 8*mosaics.\n"
           "Maximize 2*min(prints, studies)."
}
NAMES=dict(reuse="EIC standalone",learned="EIC without reuse",minfill="Minimum fill",
           listed="Listed order",first="GPT-6.3 Astra",second="GPT-6.2 Astra",panel="AI panel")


def read(name):
    return json.loads((HERE/name).read_bytes())


def summary_rows(rows):
    results=[]
    for arm,label in NAMES.items():
        row={"method":label}
        for tag in "AB":
            suite=[p for p in rows if p["suite"]==tag]
            row[tag+" initial"]=sum(r["stages"][arm][0] for r in suite)
            row[tag+" change"]=sum(r["stages"][arm][1] for r in suite)
            row[tag+" complete"]=sum(r["passes"][arm] for r in suite)
        results.append(row)
    return results


def dashboard():
    validation=read("validate.json")
    plan=validation["summary"]
    sections=[]
    limits=["This tool reads formal requirements in controlled English. Context gives background only.",
            "EIC derives constraints from each request. A plan that exceeds local capacity is withheld."]
    summary="P11 remains open. Independent review of the new decision projects is pending."
    if (HERE/"results.json").exists():
        data=read("results.json")
        rows=data["projects"]
        verdict=data["decision"]
        n=verdict["counts"]["reuse"]
        summary=(f"P11 remains open. EIC independently completed {n} of {len(rows)} written projects. "
                 f"{verdict['earned']} of {len(verdict['comparisons'])} comparisons qualified.")
        sections.append(dict(title="Complete projects",rows=summary_rows(rows),
            description="Each reviewer supplied seven projects. A project counts only if the original decision "
                        "and its revision both passed. EIC used no model drafts. The AI panel combined both "
                        "direct answers in a third session."))
        if (HERE/"capacity_result.json").exists():
            repair=read("capacity_result.json")
            sections.append(dict(title="Separate capacity repair",
                description="After the scored trial EIC tried joining only compatible choices when a table was "
                            "too large. Each project required a correct answer before and after a change. "
                            "The local follow-up did not include new model or human submissions.",
                rows=[dict(projects=label,original=repair[k]["dense"],repaired=repair[k]["adaptive"],
                           total=repair[k]["total"]) for k,label in (
                    ("regression","Reopened cases"),("variants","Fresh variants"),("stress","New stress tests"))]))
        stages=[]
        for tag in "AB":
            for stage in ("initial","change"):
                clocks={c["arm"]:c for c in data["clocks"] if c["suite"]==tag and c["stage"]==stage}
                stages.append(dict(suite=tag,stage=stage,**{
                    NAMES[a]:round(clocks[a]["elapsed"],3) for a in ("reuse","first","second","panel")}))
        sections.append(dict(title="Seconds to return seven answers",rows=stages,
            description="Each group shared a 360 second limit. The panel clock includes its analysts. "
                        "EIC's clock includes the three local controls run before it. "
                        "Training and reviewer time are outside these clocks."))
        for tag in "AB":
            results=[dict(area=r["area"],**{NAMES[k]:"pass" if r["passes"][k] else "fail"
                                          for k in ("reuse","first","second","panel")})
                     for r in rows if r["suite"]==tag]
            sections.append(dict(title="Suite "+tag,rows=results,
                description="Each project required the exact feasible count, optimal total, number of best "
                            "choices and a checked assignment."))
        work=[]
        for item in data["work"]:
            if item["arm"] not in ("reuse","learned","minfill") or item["stage"]!="change":
                continue
            work.append(dict(suite=item["suite"],method=NAMES[item["arm"]],computed=item["computed"],
                             reused=item["reused"],stops=item["stops"]))
        sections.append(dict(title="Revising the decision",rows=work,
            description="Table entries quantify the work reused from the first answer. "
                        "Planning overhead and verification are separate."))
        outcomes=[]
        for arm in ("first","second","panel","expert_team"):
            group=[x for x in verdict["comparisons"] if x["rival"]==arm]
            outcomes.append(dict(rival=NAMES.get(arm,"Human expert team"),
                 wins=sum(x["difference"]==1 for x in group),ties=sum(x["difference"]==0 for x in group),
                 losses=sum(x["difference"]==-1 for x in group),
                 missing=sum(x["difference"] is None for x in group)))
        sections.append(dict(title="What still blocks P11",rows=outcomes,
            description="Each comparison requires a useful, statistically supported advantage. "
                        "Missing time or cost comparisons receive no credit. The AI panel used the same "
                        "two analysts used for the direct comparisons."))
        limits.extend([f"{verdict['missing']} comparisons are missing a human team or verified total costs.",
                       "Each area has one project per suite. This cannot establish superiority or "
                       "sustained independent research."])
    labels=dict(parent="Minimum fill",solo="Learned rule alone",control="Two standard plans",candidate="EIC selection")
    sections.append(dict(title="How EIC learned to order calculations",
        description="The learner tested 57 ranking rules. On 240 fresh practice graphs it compared two possible "
                    "calculation orders before choosing one. Entries measure projected table sizes.",
        rows=[dict(method=label,entries=plan[k]["cells"],wins=plan[k]["wins"],losses=plan[k]["losses"])
              for k,label in labels.items()]))
    return dict(type="p11_decision",target="P11 decision",state="open",summary=summary,
                limits=limits,sections=sections,example=SAMPLE)
