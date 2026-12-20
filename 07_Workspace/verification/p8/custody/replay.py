"""Replay P8 authenticated inputs, controls, queue traffic and decisions without invoking a learner."""
import argparse,gzip,json,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
import audit
from custodian import digest
from custodian import filehash,pack,read,require
from audit import sha, same

FROZEN="d61d7fab4bb8a182a7fa454cec0005d7be93545e"
class RebuiltFrames(audit.Frames):
    def __init__(self,res,work,opened):
        super().__init__(res,work,opened)
        self.recorded=read(HERE/res.name/"RETIRED.json")["records"]
    def check(self,stage,jobs,answers):
        i=self.index
        meter=self.meters[i]
        claim=dict(sequence=i,stage=stage,jobs=digest(jobs),previous=self.head)
        ticket=digest(claim)
        receipt=dict(ticket=ticket,data=answers,meter=meter,check=digest([ticket,answers,meter]))
        expected=gzip.compress(pack(receipt)+b"\n",compresslevel=6,mtime=0)
        require(sha(pack(claim)+b"\n")==self.recorded[f"_queue/{i:04d}.claim"]
                and sha(expected)==self.recorded[f"_queue/{i:04d}.json.gz"],"Scratch receipt mismatch")
        super().check(stage,jobs,answers)

def verify(work,until):
    manifest=read(HERE/"manifest.json")
    for path,h in manifest.items():
        require(filehash(ROOT/path)==h,"Unexpected evidence bytes in "+path)
    source=ROOT/"author"
    registry=read(source/"seed-lock.json")
    for seed in (source/"seeds").glob("*.hex"):
        require(filehash(seed)==registry[seed.name],"Seed mismatch")
    policy=read(HERE/"authority.json")
    for path,h in policy.items():
        require(filehash(source/path)==h,"Unregistered protocol file")
    seen=audit.pilot_index(source)
    checks=read(HERE/"planning.json")
    a=audit.load_author(source)
    import operator
    order=operator.itemgetter("family","group","site")
    require(checks["pilot"]==digest(sorted(a.pilot(),key=order)),"Planning workload")
    for g in range(1,4):
        require(checks["development"][str(g)]==digest(sorted(a.pilot_development(g),key=order)),"Planning history")
    audit.Frames=RebuiltFrames
    prior=None
    layouts=None
    trace=[]
    for g in range(1,until+1):
        custody=HERE/str(g)
        result=ROOT/"results"/str(g)
        launch=read(custody/"STARTED.json")
        require(launch["commit"]==FROZEN and launch["generation"]==g
                and launch["wrapper"]==filehash(HERE/"custodian.py"),"Wrong launcher")
        require(launch["prior"]==(filehash(prior/"decision.json") if prior else None),"Prior chain")
        report,novel=audit.run(source,result,prior,work,seen,custody)
        same_layout=report["layout_commitment"]
        if layouts is None:
            layouts=same_layout
        require(same_layout==layouts and same(report,read(custody/"AUDIT.json")) and report["passed"],
                "Fresh regrade disagrees")
        seen.update(novel)
        decision=read(result/"decision.json")
        final=read(custody/"ADJUDICATED.json")
        votes=read(custody/"VOTES.json")
        require(same(decision,dict(generation=g,custody=True,review=True,seal=report["seal"],streak=g))
                and same(decision,final["decision"]) and final["sha256"]==filehash(result/"decision.json")
                and votes["seal"]==report["seal"] and votes["custody"]==filehash(custody/"AUDIT.json"),
                "Vote mismatch")
        grade=ROOT/"review"/"evidence"/f"{g}.review.json.gz"
        if (ROOT/"review").is_dir():
            require(filehash(grade)==votes["review"],"Missing or changed independent review")
        versions=read(custody/"versions.json")
        require(len(versions)==g and versions[:-1]==trace,"Version ancestry")
        last=versions[-1]
        require(last["source"]==digest(read(result/"seal.json")) and last["programs"]==30*g
                and last["events"]==3*g and all(last[k] is True for k in
                    ("restored","rollback","reopened","stale_blocked")),"Release record")
        trace=versions
        prior=result
        print("Campaign",g,"verified",len(report["profiles"]),"profiles and",
              report["workers"]["workers"],"worker exchanges",flush=True)
    print("Verified",until,"campaigns and",len(seen),"distinct episodes including planning")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--workspace",type=Path,required=True,help="07_Workspace from archived d61d7fab")
    parser.add_argument("--until",type=int,choices=(1,2,3),default=3)
    args=parser.parse_args()
    verify(args.workspace,args.until)
