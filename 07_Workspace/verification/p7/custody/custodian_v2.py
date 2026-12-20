"""One isolated invocation for a previously registered P7 look. Local custodian only."""
import argparse, datetime, hashlib, json, re, shutil, subprocess, sys, zipfile
from pathlib import Path

HOME=Path(__file__).resolve().parent
FILES={
    "author.py":"1686180c8dfdbf950010c6da1db34155b96694e76612a368fb8bcbe75c595b05",
    "validate.py":"c2cb25d53c9a23796905f58bbb634e1ec6e80255712da13db2d12795f12a9ae8",
    "seed-lock.json":"9938450e69f9eb2a14412be0eb9df2cf40c321c356b2425b0657ba93e05a65e2",
    "entropy-commitment.json":"7340b03a1a541beb37410e84783630e3a30107092d15c8cec2f5e9d56d0bec54",
    "PROTOCOL.md":"229e87197bd112ec7877a915ed33e68b24a8c6933b18f2d6152a2226abac0fe2",
    ".gitattributes":"d63ee73e00c9734f0ed5446c050accab94bb949633d18ce2352ff778d45da0b2"
}
ROLE=("proposal","validation","audit","held")
TRIAL="07_Workspace/verification/p7/trial.py"

def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def require(condition,message):
    if not condition:
        raise ValueError(message)

def write(p,record):
    with p.open("xb") as f:
        f.write((json.dumps(record,sort_keys=True,indent=2)+"\n").encode())

def files(directory):
    return {p.relative_to(directory).as_posix():sha(p)
            for p in sorted(directory.rglob("*")) if p.is_file()}

def build_source(directory,generation):
    require(all(sha(HOME/p)==h for p,h in FILES.items()),"Unsealed author")
    expected=dict(FILES)
    locks=json.loads((HOME/"seed-lock.json").read_bytes())
    wanted=["layout.hex"]+[f"{role}-{generation}.hex" for role in ROLE]
    for name in wanted:
        expected["seeds/"+name]=locks[name]
    (directory/"seeds").mkdir(parents=True,exist_ok=False)
    for path,digest in expected.items():
        require(sha(HOME/path)==digest,"Seed or author changed")
        shutil.copyfile(HOME/path,directory/path)
    require(files(directory)==expected,"Unexpected private source material")
    return expected

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--commit",required=True)
    parser.add_argument("--generation",type=int,required=True)
    parser.add_argument("--prior",type=int)
    args=parser.parse_args()
    g=args.generation
    require(1<=g<=6 and args.prior==(None if g==1 else g-1),"Invalid generation or predecessor")
    require(re.fullmatch("[0-9a-f]{40}",args.commit),"Frozen commit hash required")
    for i in range(1,g):
        require((HOME/f"look-{i}"/"RETIRED.json").is_file(),"Earlier look open or skipped")
    look=HOME/f"look-{g}"
    look.mkdir()
    source=look/"author"
    result=look/"results"
    checkout=look/"archive"
    def git(*options):
        return subprocess.check_output(["git","-C",str(args.repo),*options]).decode().strip()
    require(git("rev-parse",args.commit+"^{commit}")==args.commit,"No matching commit")
    package=HOME/(args.commit+".zip")
    if not package.exists():
        git("archive","--format=zip","-o",str(package),args.commit)
    checkout.mkdir()
    with zipfile.ZipFile(package) as z:
        require(z.comment.decode()==args.commit,"Archive mismatch")
        z.extractall(checkout)
    require((checkout/TRIAL).is_file() and not result.exists(),"Missing runner or output collision")
    source_manifest=build_source(source,g)
    lockfile=checkout/"07_Workspace"/"verification"/"p7"/"planning"/"seed-lock.json"
    require(sha(lockfile)==FILES["seed-lock.json"],"Archive lock differs")
    independent=dict(FILES)
    locked_seeds=json.loads(lockfile.read_bytes())
    for s in ["layout.hex",f"proposal-{g}.hex",f"validation-{g}.hex",f"audit-{g}.hex",f"held-{g}.hex"]:
        independent["seeds/"+s]=locked_seeds[s]
    require(independent==source_manifest==files(source),"Invalid or extra staged files")
    command=[sys.executable,"-IB",TRIAL,"--source",str(source),"--generation",str(g),"--out",str(result)]
    prior_digest=None
    if args.prior is not None:
        prior=HOME/f"look-{args.prior}"/"results"
        prior_digest=files(prior)
        retired=json.loads((prior.parent/"RETIRED.json").read_bytes())
        decision=json.loads((prior/"decision.json").read_bytes())
        prior_expected=dict(retired["results"])
        prior_expected["decision.json"]=sha(prior/"decision.json")
        guard=json.loads((prior.parent/"ADJUDICATED.json").read_bytes())
        require(guard["decision"]==decision and guard["sha256"]==prior_expected["decision.json"],"Unexpected decision")
        require(set(decision)=={"generation","seal","streak","review","custody"} and
            decision["generation"]==g-1 and decision["seal"]==sha(prior/"seal.json")
            and all(type(decision[k]) is bool for k in ("review","custody")),"Prior verdict")
        require(type(decision["streak"]) is int and 0<=decision["streak"]<3,"Stop after three consecutive wins")
        require(prior_expected==prior_digest and retired["exit"]==0,"Changed prior submission")
        command.extend(["--prior",str(prior)])
    require(independent==source_manifest==files(source),"Changed source before launch")
    start=dict(commit=args.commit,trial=sha(checkout/TRIAL),generation=g,prior=args.prior,
        prior_digest=prior_digest,source=source_manifest,python=sys.version.split()[0],utc=stamp())
    write(look/"STARTED.json",start)
    print("STARTED",g,args.commit,start["utc"],flush=True)
    with (look/"run.log").open("xb") as log:
        run=subprocess.run(command,cwd=checkout,stdout=log,stderr=subprocess.STDOUT)
    end=dict(generation=g,exit=run.returncode,utc=stamp(),results=files(result),
             source_unchanged=(files(source)==independent==source_manifest==start["source"]),
             prior_unchanged=(args.prior is None or files(prior)==prior_digest))
    write(look/"RETIRED.json",end)
    print("RETIRED",g,run.returncode,end["utc"],sha(look/"RETIRED.json"),flush=True)
    if run.returncode!=0:
        print((look/"run.log").read_bytes()[-1800:].decode(errors="replace"))
        return run.returncode
    require(end["source_unchanged"] and end["prior_unchanged"],"Modified source or prior")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
