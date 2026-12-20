"""Independent record review of look 2. Reads the closed local custody evidence only."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys


def check(ok,name):
    if not ok:
        raise ValueError(name)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def inventory(directory):
    return {p.relative_to(directory).as_posix():sha(p) for p in directory.rglob("*") if p.is_file()}


def run(base,repo,output):
    before,here=base/"look-1",base/"look-2"
    started=read(here/"STARTED.json")
    retired=read(here/"RETIRED.json")
    fixed=read(here/"RECONCILIATION.json")
    revision="9e545aff820a5fb1c5e4d57e56b0a8a156f896de"
    check(started["commit"]==revision and started["generation"]==retired["generation"]==2,"wrong release")
    work=here/"archive"/"07_Workspace"
    code={}
    for name in ("verification/p7/trial.py","verification/controlled.py","verification/p4/isolated.py",
                 "verification/p1/sandbox.py","bridge/continuum/generations.py",
                 "verification/p7/planning/seed-lock.json"):
        raw=subprocess.check_output(["git","-C",str(repo),"cat-file","blob",revision+":07_Workspace/"+name])
        actual=(work/name).read_bytes()
        check(raw==actual,"changed frozen source "+name)
        code[name]=sha256(raw).hexdigest()
    check(started["trial"]==code["verification/p7/trial.py"],"logged trial differs")
    source=inventory(here/"author")
    expected={"author.py":"1686180c8dfdbf950010c6da1db34155b96694e76612a368fb8bcbe75c595b05",
              "validate.py":"c2cb25d53c9a23796905f58bbb634e1ec6e80255712da13db2d12795f12a9ae8",
              "seed-lock.json":"9938450e69f9eb2a14412be0eb9df2cf40c321c356b2425b0657ba93e05a65e2",
              "PROTOCOL.md":"229e87197bd112ec7877a915ed33e68b24a8c6933b18f2d6152a2226abac0fe2",
              "entropy-commitment.json":"7340b03a1a541beb37410e84783630e3a30107092d15c8cec2f5e9d56d0bec54",
              ".gitattributes":"d63ee73e00c9734f0ed5446c050accab94bb949633d18ce2352ff778d45da0b2"}
    manifest=work/"verification/p7/planning/seed-lock.json"
    check(sha(manifest)==expected["seed-lock.json"]==fixed["archive_seed_lock"],"manifest drift")
    pinned=read(manifest)
    for key in ["layout.hex","proposal-2.hex","validation-2.hex","audit-2.hex","held-2.hex"]:
        expected["seeds/"+key]=pinned[key]
    check(source==expected==fixed["committed_source"],"source mismatch")
    previous=inventory(before/"results")
    check(previous==started["prior_digest"]==started["source"],"unexpected mismatch")
    check(previous==dict(read(before/"RETIRED.json")["results"],
                         **{"decision.json":read(before/"ADJUDICATED.json")["sha256"]}),"prior drift")
    check(retired["source_unchanged"] is False and retired["prior_unchanged"] is True and
          retired["exit"]==0,"unexpected retirement")
    records=inventory(here/"results")
    records.pop("decision.json",None)
    check(records==retired["results"],"results changed")
    for file,field in (("STARTED.json","started"),("RETIRED.json","retired")):
        check(sha(here/file)==fixed[field],"logging record changed")
    for wrapper in (base/"custodian.py",base/"custodian-before.py",base/"custodian-original.py"):
        if wrapper.is_file() and sha(wrapper)==fixed["original_wrapper"]:
            break
    else:
        raise ValueError("missing original custody wrapper")
    script=wrapper.read_text()
    lines=["require(files(directory)==expected","expected=build_source(source,g)",
           "expected=dict(retired[\"results\"])","source=expected","run=subprocess.run(command",
           "source_unchanged=(files(source)==expected)"]
    sequence=[script.index(s) for s in lines]
    check(sequence==sorted(sequence),"wrong source of logging defect")
    start=datetime.fromisoformat(started["utc"])
    end=datetime.fromisoformat(retired["utc"])
    elapsed=round((end-start).total_seconds()*1e6)
    meters=read(here/"results"/"meters.json")
    summed=sum(w["host_us"] for w in meters)
    check(0<summed<=elapsed and len(meters)==15,"time inconsistency")
    files=[here/"STARTED.json"]+[here/"results"/f for f in
          ("start.json","development.json.gz","seal.json","held.json","records.json.gz","meters.json")]+[here/"RETIRED.json"]
    times=[p.stat().st_mtime_ns for p in files]
    check(times==sorted(times),"chronology changed")
    last_author=max((here/"author"/f).stat().st_mtime_ns for f in source)
    check(last_author<=times[0],"author stamp after start")
    log=(here/"run.log").read_text().splitlines()
    check(log==["Sealed "+records["seal.json"]+" eligible True","Recorded 384 groups. Awaiting two reviews."],
          "unexpected execution history")
    packet=dict(accepted=True,revision=revision,source=source,logged_source_is_prior=True,
                prior=previous,records=records,code=code,wrapper=fixed["original_wrapper"],
                receipt_hashes={k:sha(here/k) for k in ("STARTED.json","RETIRED.json","RECONCILIATION.json","run.log")},
                recorded_elapsed_us=elapsed,worker_elapsed_us=summed,
                final_author_mtime_ns=last_author,observed_local_mtime_ns={p.name:v for p,v in zip(files,times)})
    output.write_bytes((json.dumps(packet,sort_keys=True,separators=(",",":"))+"\n").encode())
    print("Reconciled",len(source),len(previous),len(records),elapsed,summed,sha(output))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
