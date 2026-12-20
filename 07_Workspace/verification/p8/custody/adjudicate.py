"""Publish a jointly accepted P8 receipt and exercise a fresh operator database."""
import argparse,re,shutil,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from custodian import HERE,read,save,filehash,hashes,require,now,source_hashes

def close(g,seal,review):
    require(1<=g<=3 and re.fullmatch(r"[0-9a-f]{64}",review),"Bad review format")
    root=HERE/f"campaign-{g}"
    folder=root/"results"
    target=HERE/"release"/"results"/str(g)
    require(not target.exists() and not (folder/"decision.json").exists(),"Prior decision exists")
    closed=read(root/"RETIRED.json")
    report=read(root/"AUDIT.json")
    require(closed["exit"]==0 and closed["records"]==hashes(folder),"Raw result drift")
    require(report["generation"]==g and report["passed"] is True and hashes(root/"author")==source_hashes(g),
            "Missing positive custody judgment")
    require(filehash(folder/"seal.json")==report["seal"]==seal,"Vote is for a different submission")
    save(root/"VOTES.json",dict(generation=g,utc=now(),seal=seal,custody=filehash(root/"AUDIT.json"),review=review))
    decision=dict(generation=g,seal=seal,custody=True,review=True,streak=g)
    save(folder/"decision.json",decision)
    save(root/"ADJUDICATED.json",dict(utc=now(),decision=decision,sha256=filehash(folder/"decision.json")))
    target.mkdir(parents=True)
    for name in (*read(folder/"complete.json"),"complete.json","decision.json"):
        shutil.copyfile(folder/name,target/name)
        require(filehash(folder/name)==filehash(target/name),"Copy mismatch")
    entry="07_Workspace/verification/p8/promotion.py"
    version=root/"versions.json"
    command=[sys.executable,"-IB",entry,"--until",str(g),"--results",str(target.parent),"--write",str(version)]
    with (root/"promotion.log").open("xb") as f:
        code=subprocess.run(command,cwd=root/"archive",stdout=f,stderr=subprocess.STDOUT).returncode
    require(code==0,"Promotion regression failed")
    links=read(version)
    for i,link in enumerate(links,1):
        require(link["generation"]==i and link["events"]==3*i and link["programs"]==30*i and
                all(link[k] is True for k in ("stale_blocked","rollback","reopened","restored")),"Promotion checks")
    require(len(links)==g,"Incomplete version chain")
    print("APPROVED",g,"verified operator transitions",3*g,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("g",type=int)
    p.add_argument("seal")
    p.add_argument("review")
    a=p.parse_args()
    close(a.g,a.seal,a.review)
