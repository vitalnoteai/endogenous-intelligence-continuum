"""Bind local follow-up outcomes to both independent, signed assessments."""
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.blind import load
from verification.p11.evaluation import AREAS
from verification.p11.receipts import need
from verification.p11.score import signed_tree,reconcile
from verification.p11.transfer import METHODS

FOLLOWUP={
    "alpha":"4e1ffa28ca0f78f119080781e1667039c0cc8a242bb1bfca54d37a82712bc86b",
    "beta":"9e896af65042c1727f109f2eb085d6e170aed1db4a1c213303465eaa8ff75046",
}


def summary():
    for reviewer,h in FOLLOWUP.items():
        signed_tree(reviewer,HERE/reviewer/"followup",h)
    projects=[]
    for tag,owner in zip("AB",FOLLOWUP,strict=True):
        root=HERE/"runs"/("extra"+tag)
        alpha=HERE/"alpha"/"followup"/("blind"+tag)
        beta=HERE/"beta"/"followup"/"blind"/tag
        tasks=load(root/"questions.json")
        need(tasks==load(HERE/owner/"followup"/"release"/"tasks.json"),"Mismatched follow-up")
        for src in (alpha,beta):
            for file in ("answers.json","seal.json"):
                need((src/file).read_bytes()==(root/file).read_bytes(),"Changed follow-up submissions")
        scores=reconcile(load(root/"labels.json"),[t["id"] for t in tasks],
                         load(alpha/"scores.json"),load(beta/"grades.json"),METHODS)
        raw=load(root/"results.json")
        for t in tasks:
            key=t["id"]
            visits={m:raw[m][key][1]["visits"] for m in METHODS}
            for m in METHODS:
                need(not scores[key][m] or raw[m][key][0] is not None,"Credited missing delivery")
            projects.append(dict(suite=tag,id=key,area=AREAS[t["area"]-1],passes=scores[key],visits=visits))
    tests=[[(row["passes"]["breadth"],row["passes"]["portfolio"]) for row in projects if row["suite"]==s]
           for s in "AB"]
    fresh=load(HERE/"validation.json")["arms"]
    tests.append(list(zip(fresh["breadth"]["cases"],fresh["portfolio"]["cases"],strict=True)))
    recommend=all(any(b>a for a,b in test) and all(b>=a for a,b in test) for test in tests)
    return dict(recommend=recommend,projects=projects,review_manifests=FOLLOWUP)


if __name__=="__main__":
    from verification.p11.recovery import check
    result=summary()
    check("transfer_scores.json",result,sys.argv[1:]==["--write"])
    print(len(result["projects"])*len(METHODS),"additional decisions. Recommend switch",result["recommend"])
