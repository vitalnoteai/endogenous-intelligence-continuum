"""Exercise the reviewed release chain in a fresh operator database, including restart."""
from contextlib import closing
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import DOMAINS, check_decision, check_program, digest, durable, read, require, same
from bridge.continuum.campaign_store import Versions


def library(seal):
    return dict(generation=seal["generation"],source=digest(seal),
                fallback=seal["universal"]["program"],
                programs={k:v["child"] for k,v in seal["domains"].items()})


def transition(old,seal):
    """Reject a discontinuity, a stale source or a changed prior specialization."""
    g=seal["generation"]
    require(g==(1 if old is None else old["generation"]+1) and seal["previous"]==digest(old),
            "Missing immediate parent.")
    if old:
        same(seal["universal"],old["universal"])
    require(set(seal["domains"])==set(DOMAINS),"Incomplete roster.")
    check_program(seal["universal"]["program"])
    for f in DOMAINS:
        d=seal["domains"][f]
        expected=old["domains"][f]["child"] if old else {}
        same(d["parent"],expected)
        new=str(d["site"])
        require(new in ("0","1","2") and new not in expected and d["eligible"] is True
                and d["audit"]["passed"] is True and d["validation"]["passed"] is True,
                "New site was not qualified.")
        program=d["proposal"]["program"]
        check_program(program)
        same(d["child"],dict(expected,**{new:program}))
        cost=433+len(d["proposal"]["trials"])
        before=old["domains"][f]["cumulative"] if old else 33
        same([d["prior"],d["units"],d["cumulative"]],[before,cost,before+cost])
    return library(seal)


def exercise(results,until=3):
    """Consume real review decisions. Never sign a review in this process."""
    old=prior=None
    links=[]
    with TemporaryDirectory() as temp:
        path=Path(temp)/"versions.sqlite"
        for g in range(1,until+1):
            folder=results/str(g)
            seal=check_decision(folder,g)
            version=transition(old,seal)
            verdict=read(folder/"decision.json")
            votes=dict(version=digest(version),parent=prior,review=verdict["review"],custody=verdict["custody"])
            with closing(Versions(path)) as store:
                child=store.publish(prior,version,votes)
            with closing(Versions(path)) as store:
                require(store.current()==child,"Lost committed version.")
                same(store.restore(child),version)
                require(store.rollback(child)==prior,"Wrong reversal.")
            with closing(Versions(path)) as store:
                require(store.current()==prior,"Wrong active method after reopen.")
                if prior:
                    same(store.restore(prior),library(old))
                same(store.restore(child),version)
                require(store.reinstate(prior,child)==child,"Restoration failed.")
                try:
                    store.reinstate(prior,child)
                except ValueError:
                    pass
                else:
                    raise ValueError("Accepted stale operation.")
                count=store.db.execute("SELECT count(*) FROM events").fetchone()[0]
                require(count==3*g and store.current()==child,"Unexpected operation.")
            links.append(dict(generation=g,parent=prior,version=child,source=version["source"],
                              programs=sum(map(len,version["programs"].values())),events=count,
                              stale_blocked=True,rollback=True,reopened=True,restored=True))
            old,prior=seal,child
    return links


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=HERE/"results")
    parser.add_argument("--write",type=Path)
    parser.add_argument("--until",type=int,choices=[1,2,3],default=3)
    args=parser.parse_args()
    records=exercise(args.results,args.until)
    if args.write:
        durable(args.write,records)
    elif (HERE/"versions.json").exists():
        same(records,read(HERE/"versions.json")[:args.until])
    print("Verified storage, withdrawal and restoration",records[-1])
