"""Paired evidence and conservative superiority gates. Missing money is never priced at zero."""
from math import log,sqrt

AREAS=("Scientific inference","Engineering design","Planning","Software construction",
       "Quantitative reasoning","Unfamiliar systems","Long-horizon research")
COMPETITORS=("first","second","panel","expert_team")
REGIMES=("time","cost")
K=len(AREAS)*2*2*len(COMPETITORS)*len(REGIMES)
MARGIN=.10


def bounds(differences,independent=False):
    if not all(type(x) is int and -1<=x<=1 for x in differences):
        raise ValueError("Each paired difference must be an integer in [-1,1].")
    if not independent or not differences:
        return [-1.,1.]
    n=len(differences)
    radius=sqrt(2*log(2*K/.05)/n)
    mean=sum(differences)/n
    return [max(-1.,mean-radius),min(1.,mean+radius)]


def assess(pairs,*,independent=False,resources_checked=False,eligible=False,margin_approved=False):
    labels=set()
    deltas=[]
    losses=0
    for pair in pairs:
        label=pair["lineage"]
        if not label or label in labels:
            raise ValueError("A lineage cannot serve as its own replication.")
        labels.add(label)
        a,b=pair["candidate"],pair["rival"]
        if type(a) is not bool or type(b) is not bool:
            raise ValueError("Unresolved scores cannot be counted.")
        deltas.append(int(a)-int(b))
        losses+=int(b and not a)
    interval=bounds(deltas,independent)
    gaps=[]
    if not pairs:
        gaps.append("no paired cases")
    if not eligible:
        gaps.append("competitor unqualified")
    if not independent:
        gaps.append("independent sampling unverified")
    if not resources_checked:
        gaps.append("resource parity unverified")
    if not margin_approved:
        gaps.append("useful margin provisional")
    if interval[0]<=MARGIN:
        gaps.append("lower bound below or at required margin")
    if losses:
        gaps.append("critical loss")
    return dict(lineages=len(labels),difference=sum(deltas)/len(deltas) if deltas else None,
                simultaneous95=interval,losses=losses,gaps=gaps,passes=not gaps)


def decisions(cell_rows):
    """Produce the complete grid, even if an entire competitor or budget arm is absent."""
    entries={}
    for row in cell_rows:
        key=tuple(row[k] for k in ("suite","area","track","regime","competitor"))
        if key in entries:
            raise ValueError("Duplicate comparison")
        entries[key]=row
    matrix=[]
    for suite in ("A","B"):
        for area in AREAS:
            for track in ("structured","open"):
                for regime in REGIMES:
                    for competitor in COMPETITORS:
                        item=entries.pop((suite,area,track,regime,competitor),{})
                        result=assess(item.get("pairs",[]),independent=item.get("independent",False),
                               resources_checked=item.get("resources_checked",False),eligible=item.get("eligible",False),
                               margin_approved=item.get("margin_approved",False))
                        matrix.append(dict(suite=suite,area=area,track=track,regime=regime,competitor=competitor,**result))
    if entries:
        raise ValueError("Unregistered comparison")
    return dict(margin=MARGIN,comparisons=matrix,qualified=all(x["passes"] for x in matrix))
