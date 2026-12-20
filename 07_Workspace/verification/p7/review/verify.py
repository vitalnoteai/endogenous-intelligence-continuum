"""Reproduce the independent P7 votes from retired observations and the two frozen Git versions."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
OLD="c383174a653b762129e979bf06012be0293fc89c"
NEW="9e545aff820a5fb1c5e4d57e56b0a8a156f896de"
COMMITMENT="c39c5d2da2af28d8a4bf2db9b1337bdfdd05d8536bcc0143006e1a3b583deb2c"


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def sha(file):
    return sha256(file.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def snapshot(repo,revision,folder):
    output=folder/(revision+".tar")
    with output.open("wb") as stream:
        subprocess.run(["git","-C",str(repo),"archive","--format=tar",revision,
                        "07_Workspace/bridge","07_Workspace/pilot_contract.py"],stdout=stream,check=True)
    dest=folder/revision
    with tarfile.open(output) as archive:
        archive.extractall(dest,filter="data")
    return dest/"07_Workspace"


def run(script,*args):
    subprocess.run([sys.executable,"-I","-B",str(HERE/script),*map(str,args)],check=True)


def review_record_incident(packet,repo):
    # File times here are the reviewer's original observations. Re-check hashes
    # from the publication, never filesystem times on a later checkout.
    evidence=read(HERE/"evidence"/"reconciliation.json")
    status=packet/"custody"/"2"
    check(evidence["revision"]==NEW and evidence["accepted"] is True,"missing reconciliation")
    for filename,expected in evidence["receipt_hashes"].items():
        check(sha(status/filename)==expected,"changed incident receipt "+filename)
    check(sha(packet/"custody"/"custodian.py")==evidence["wrapper"],"missing original wrapper")
    for name,expected in evidence["code"].items():
        data=subprocess.check_output(["git","-C",str(repo),"cat-file","blob",NEW+":07_Workspace/"+name])
        check(sha256(data).hexdigest()==expected,"registered code differs")
    for path,expected in evidence["source"].items():
        check(sha(packet/"author"/path)==expected,"changed source or draw "+path)
    for number,field in (("1","prior"),("2","records")):
        for name,expected in evidence[field].items():
            check(sha(packet/"results"/number/name)==expected,"changed result "+name)
    start=read(status/"STARTED.json")
    retired=read(status/"RETIRED.json")
    check(start["source"]==start["prior_digest"]==evidence["prior"] and
          not retired["source_unchanged"] and retired["results"]==evidence["records"],"incident mismatch")
    check(read(status/"RECONCILIATION.json")["committed_source"]==evidence["source"],"source guard")
    stamps=evidence["observed_local_mtime_ns"]
    chronology=[stamps[n] for n in ("STARTED.json","start.json","development.json.gz","seal.json",
                                     "held.json","records.json.gz","meters.json","RETIRED.json")]
    check(chronology==sorted(chronology) and evidence["final_author_mtime_ns"]<=chronology[0],
          "reviewer's recorded chronology is inconsistent")
    check(0<evidence["worker_elapsed_us"]<=evidence["recorded_elapsed_us"],"recorded time inconsistent")
    print("Original look-2 metadata warning and independent reconciliation verified.")


def verify(packet,repo,scratch):
    index=read(HERE/"index.json")
    for filename,expected in index["files"].items():
        check(sha(HERE/filename)==expected,"changed reviewer file "+filename)
    source=packet/"author"
    old=snapshot(repo,OLD,scratch)
    candidate=snapshot(repo,NEW,scratch)
    previous=None
    records=index["reviews"]
    check(1<=len(records)<=6,"unauthorized number of looks")
    commitment=packet/"planning"/"retention-commitments.json"
    check(sha(commitment)==COMMITMENT,"changed prior panel commitment")
    seeds=read(commitment)
    earlier=packet.parent/"p6"/"author"/"natural"
    review_record_incident(packet,repo)
    run("selfcheck.py")
    run("t71.py",candidate,scratch/"t71.json")
    check(sha(scratch/"t71.json")==sha(HERE/"evidence"/"t71.json"),"protected interface differs")
    streak=0
    for n,row in enumerate(records,1):
        check(streak<3 and n==row["look"],"closed or missing look")
        record=packet/"results"/str(n)
        check(sha(record/"seal.json")==row["seal"] and sha(record/"decision.json")==row["decision"],
              "unverified submission or vote")
        seed=HERE/"seeds"/f"{n}.hex"
        check(sha(seed)==seeds[str(n)],"hidden panel entropy changed")
        expected=scratch/f"{n}.expected.json"
        now=scratch/f"{n}.current.json"
        report=scratch/f"{n}.review.json"
        run("retention.py",old,earlier,seed,expected)
        run("retention.py",candidate,earlier,seed,now)
        check(sha(now)==sha(HERE/row["retention"])==sha(expected),"prior capability changed")
        extra=["--prior",previous] if previous else []
        run("inspect_look.py",candidate,source,record,now,expected,scratch/"t71.json",report,*extra)
        check(sha(report)==sha(HERE/row["report"])==row["receipt"],"independent verdict drift")
        checked=read(report)
        decision=read(record/"decision.json")
        check(decision["generation"]==n and decision["review"] is checked["approved"]
              and type(decision["custody"]) is bool and decision["seal"]==row["seal"],
              "invalid reviewer authority")
        streak=streak+1 if decision["review"] and decision["custody"] else 0
        check(streak==decision["streak"],"incorrect acceptance streak")
        previous=record
    check((streak==3)==index["three_consecutive"] and (streak==3 or len(records)==6),
          "unresolved registered sequence")
    print("All individual review files, votes, regressions and stop conditions reproduced.")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("packet",type=Path,help="Path to 07_Workspace/verification/p7")
    ap.add_argument("--repo",type=Path,help="Optional checkout with both historical commits")
    args=ap.parse_args()
    packet=args.packet.resolve()
    repo=args.repo.resolve() if args.repo else packet.parents[2]
    with TemporaryDirectory() as tmp:
        verify(packet,repo,Path(tmp))
