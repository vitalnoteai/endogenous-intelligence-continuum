"""Retrospective persistence of separately issued votes. Requires actual independent report."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import audit
from custodian import check, write, filehash, stamp

def vote(g, reviews, report, custody, reviewer):
    home=Path(__file__).resolve().parent
    location=home/"custody"/str(g)
    result=audit(g,home/f"private-{g}"/"archive",reviews,check_vote=False)
    check(custody == result["custody"] and reviewer == result["review"] and result["report"]==report, "Review discrepancy")
    write(location/"AUDIT.json",result)
    v=dict(generation=g,custody=custody,review=reviewer,retired=result["retired"],report=report,
           audit=filehash(location/"AUDIT.json"),utc=stamp())
    write(location/"VOTES.json",v)
    print("Persisted",v,filehash(location/"VOTES.json"))

if __name__=="__main__":
    vote(int(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],sys.argv[4]=="pass",sys.argv[5]=="pass")
