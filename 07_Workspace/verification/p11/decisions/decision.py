"""Review a complete, preregistered project. Keep missing evidence distinct from a failed answer."""
from math import floor,log,sqrt
from .common import need
from ..evaluation import AREAS,COMPETITORS,REGIMES
from .trial import ARMS,PHASES,CAP

MARGIN=.10
K=len(AREAS)*2*len(REGIMES)*len(COMPETITORS)


def contrasts(deltas):
    need(all(type(x) is int and -1<=x<=1 for x in deltas),"Bad paired values")
    if not deltas:
        return None,[-1.,1.]
    n=len(deltas)
    observed=sum(deltas)/n
    radius=sqrt(2*log(2*K/.05)/n)
    return observed,[max(-1.,observed-radius),min(1.,observed+radius)]


def theoretical_minimum(effect):
    """Best-case bound under independent sampling and a prespecified effect, not a power estimate."""
    need(MARGIN<effect<=1,"Effect must exceed the margin.")
    return floor(2*log(2*K/.05)/(effect-MARGIN)**2)+1


def qualify(pairs, *, eligible, resources, random_sample, approved_margin, absent=()):
    """One paired contrast. Apply every critical veto even when the numerical bound passes."""
    differences=[]
    seen=set()
    gaps=list(absent)
    for lineage,candidate,rival in pairs:
        need(lineage and lineage not in seen,"Duplicate or missing lineage")
        need(type(candidate) is bool and type(rival) is bool,"Missing outcome")
        seen.add(lineage)
        differences.append(int(candidate)-int(rival))
    observed,bounds=contrasts(differences)
    if not pairs and not gaps:
        gaps.append("no_pairs")
    for valid,reason in ((eligible,"competitor_coverage"),(resources,"resource_audit"),
                         (random_sample,"sampling"),(approved_margin,"margin_approval")):
        if valid is not True:
            gaps.append(reason)
    if not random_sample:
        bounds=[-1.,1.]
    if bounds[0]<=MARGIN:
        gaps.append("insufficient_lower_bound")
    if -1 in differences:
        gaps.append("critical_loss")
    return dict(difference=observed,simultaneous95=bounds,gaps=gaps,qualifies=not gaps)


def grade_matrix(tag,labels,records,alpha,beta):
    ids=[f"{tag}{i:02d}" for i in range(1,8)]
    need(sorted(labels.values())==sorted(ARMS) and set(alpha)==set(beta)==set(labels),"Incomplete review roster")
    projects={k:dict(id=k,suite=tag,area=area,passes={},stages={}) for k,area in zip(ids,AREAS,strict=True)}
    for slot,arm in labels.items():
        need(set(alpha[slot])==set(beta[slot])==set(ids),"Missing project")
        for key in ids:
            left,right=alpha[slot][key],beta[slot][key]
            for stage in (*PHASES,"pass"):
                need(type(left[stage]) is bool and left[stage] is right[stage],"Unresolved decision for "+key)
            need(left["pass"]==all(left[s] for s in PHASES),"Changed primary outcome")
            for stage in PHASES:
                entry=records[stage]["outputs"][arm]
                if left[stage]:
                    need(entry["end"]<=CAP and entry["delivery"][key] is not None,
                         "Credit for a missing or late response.")
            projects[key]["passes"][arm]=left["pass"]
            projects[key]["stages"][arm]=[left[s] for s in PHASES]
    return list(projects.values())


def metrics(tag,records):
    clocks=[]
    work=[]
    for stage,bundle in records.items():
        for arm,entry in bundle["outputs"].items():
            run=entry.get("session")
            clocks.append(dict(suite=tag,stage=stage,arm=arm,elapsed=entry["end"],
                               duration=round(entry["end"]-entry["start"],6),
                               status=run["status"] if run else "local",
                               usage=run["usage"] if run else None))
            if run is None:
                details=list(entry["details"].values())
                work.append(dict(suite=tag,stage=stage,arm=arm,stops=sum("computed" not in d for d in details),
                                 computed=sum(d.get("computed",0) for d in details),
                                 reused=sum(d.get("reused",0) for d in details)))
    return clocks,work


def assess(projects):
    need(len(projects)==14 and len({r["id"] for r in projects})==14,"Incomplete project roster")
    matrix=[]
    for tag in "AB":
        for area in AREAS:
            matches=[r for r in projects if r["suite"]==tag and r["area"]==area]
            need(len(matches)==1,"Each area needs an independent project record.")
            row=matches[0]
            for regime in REGIMES:
                for rival in COMPETITORS:
                    gaps=[]
                    if regime=="cost":
                        gaps.append("total_cost_missing")
                    if rival=="expert_team":
                        gaps.append("human_team_missing")
                    pairs=[] if gaps else [(row["id"],row["passes"]["reuse"],row["passes"][rival])]
                    outcome=qualify(pairs,eligible=False,resources=False,random_sample=False,
                                    approved_margin=False,absent=gaps)
                    matrix.append(dict(id=row["id"],area=area,suite=tag,regime=regime,rival=rival,
                                       **outcome))
    need(len(matrix)==K,"Incomplete comparison grid")
    # This fixed diagnostic has no authenticated human or total-cost source. Missing slots
    # cannot be filled with AI panel answers or an invented zero-dollar price.
    return dict(qualified=all(r["qualifies"] for r in matrix),margin=MARGIN,comparisons=matrix,
                observed=sum(r["difference"] is not None for r in matrix),
                earned=sum(r["qualifies"] for r in matrix),minimum_perfect_pairs=theoretical_minimum(1),
                missing=sum(r["difference"] is None for r in matrix),
                counts={a:sum(r["passes"][a] for r in projects) for a in ARMS})
