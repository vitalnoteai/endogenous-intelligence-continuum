"""External custody wrapper. One launch and one registered checkpoint continuation per campaign."""
import argparse, datetime, gzip, hashlib, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
AUTH="7a7dddec350bff81a75de0e2078f7184b8c0234d62d3548ba55cb11ffe2d5a56"
TRIAL="07_Workspace/verification/p8/trial.py"

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def require(value,reason):
    if not value:
        raise ValueError(reason)

def pack(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def digest(value):
    return hashlib.sha256(pack(value)).hexdigest()

def filehash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def read(path):
    data=path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix==".gz" else data)

def save(path,value):
    with path.open("xb") as f:
        f.write(pack(value)+b"\n")
        f.flush()
        os.fsync(f.fileno())

def hashes(folder):
    return {p.relative_to(folder).as_posix():filehash(p) for p in sorted(folder.rglob("*")) if p.is_file()}

def source_hashes(g):
    require(filehash(HERE/"authority.json")==AUTH,"Changed author manifest")
    manifest=read(HERE/"authority.json")
    keys=read(HERE/"seed-lock.json")
    for name in ["layout.hex"]+[f"{role}-{g}.hex" for role in ("proposal","selection","audit","held")]:
        manifest["seeds/"+name]=keys[name]
    return manifest

def stage(target,g):
    (target/"seeds").mkdir(parents=True)
    expected=source_hashes(g)
    for name,h in expected.items():
        require(filehash(HERE/name)==h,"Source mismatch")
        shutil.copyfile(HERE/name,target/name)
    require(expected==hashes(target),"Staging contamination")
    return expected

def verify_queue(folder,count):
    q=folder/"_queue"
    names={path.name for path in q.iterdir()}
    require(names=={f"{i:04d}.{ext}" for i in range(count) for ext in ("claim","json.gz")},"Incomplete or extra private work")
    head=digest(read(folder/"start.json"))
    events=[]
    meters=[]
    for i in range(count):
        c=read(q/f"{i:04d}.claim")
        r=read(q/f"{i:04d}.json.gz")
        require(c["sequence"]==i and c["previous"]==head and digest(c)==r["ticket"],"Wrong queue order")
        m=r["meter"]
        require(m["response"]==digest(r["data"]) and m["stage"]==c["stage"] and
                r["check"]==digest([r["ticket"],r["data"],m]),"Bad worker receipt")
        ev=dict(c,receipt=r["check"])
        events.append(ev)
        meters.append(m)
        head=digest(ev)
    return dict(events=events,committed=count,head=head),meters

def archive(repo,commit,target):
    def git(*arguments):
        return subprocess.check_output(["git","-C",str(repo),*arguments]).decode().strip()
    require(re.fullmatch("[0-9a-f]{40}",commit) and git("rev-parse",commit+"^{commit}")==commit,"Expected exact commit")
    package=HERE/(commit+".zip")
    if not package.exists():
        git("archive","--format=zip","-o",str(package),commit)
    target.mkdir()
    with zipfile.ZipFile(package) as z:
        require(z.comment.decode()==commit,"Wrong archive")
        z.extractall(target)
    return filehash(package)

def predecessor(g,commit):
    if g==1:
        return None,None
    prev=HERE/f"campaign-{g-1}"
    results=prev/"results"
    closed=read(prev/"RETIRED.json")
    verdict=read(prev/"ADJUDICATED.json")
    decision=read(results/"decision.json")
    expected=dict(generation=g-1,seal=filehash(results/"seal.json"),custody=True,review=True,streak=g-1)
    require(pack(decision)==pack(expected)==pack(verdict["decision"]),"Previous approval invalid")
    require(read(prev/"STARTED.json")["commit"]==commit and closed["exit"]==0,"Changed frozen code")
    manifest=dict(closed["records"])
    manifest["decision.json"]=verdict["sha256"]
    require(manifest==hashes(results),"Predecessor changed")
    return results,manifest

def launch(g,commit,repo):
    require(1<=g<=3,"No additional registrations")
    root=HERE/f"campaign-{g}"
    root.mkdir()
    prior,prior_manifest=predecessor(g,commit)
    code=root/"archive"
    source=root/"author"
    result=root/"results"
    archive_sha=archive(repo,commit,code)
    approved=stage(source,g)
    def preserved():
        require(hashes(source)==approved==source_hashes(g),"Author changed")
        require(prior is None or hashes(prior)==prior_manifest,"Prior changed")
    preserved()
    command=[sys.executable,"-IB",TRIAL,"--source",str(source),"--generation",str(g),"--out",str(result)]
    if prior is not None:
        command+=["--prior",str(prior)]
    require(not result.exists(),"Existing results")
    opened=dict(utc=now(),generation=g,commit=commit,archive=archive_sha,trial=filehash(code/TRIAL),
        wrapper=filehash(Path(__file__)),python=sys.version.split()[0],source=approved,
        prior=filehash(prior/"decision.json") if prior else None)
    save(root/"STARTED.json",opened)
    print("STARTED",g,opened["utc"],flush=True)
    with (root/"launch.log").open("xb") as log:
        status=subprocess.run(command+["--pause-after","2"],cwd=code,stdout=log,stderr=subprocess.STDOUT).returncode
    if status!=75:
        save(root/"HOLD.json",dict(stage="launch",exit=status,utc=now(),records=hashes(result)))
        print((root/"launch.log").read_bytes()[-1700:].decode(errors="replace"))
        raise ValueError("No clean interruption")
    prefix=9+int(g==1)
    paused=read(result/"interruption.json")
    q,meters=verify_queue(result,prefix)
    require(paused["committed"]==prefix and paused["batch"]==2 and paused["head"]==q["head"]
            and paused["seal"]==filehash(result/"seal.json") and paused["held"]==filehash(result/"held.json")
            and not (result/"recovery.json").exists() and not (result/"hold.json").exists(),"Uncertain checkpoint")
    preserved()
    prefix_bytes=hashes(result)
    save(root/"PAUSE.json",dict(exit=status,utc=now(),prefix=prefix_bytes,head=q["head"],
              saved=prefix,meter_digest=digest(meters)))
    print("PAUSED",g,prefix,q["head"],flush=True)
    require(prefix_bytes==hashes(result) and opened["trial"]==filehash(code/TRIAL),"Checkpoint drift")
    save(root/"RESUME.json",dict(utc=now(),pause=filehash(root/"PAUSE.json"),head=q["head"]))
    with (root/"resume.log").open("xb") as log:
        status=subprocess.run(command+["--resume"],cwd=code,stdout=log,stderr=subprocess.STDOUT).returncode
    if status!=0:
        save(root/"HOLD.json",dict(stage="recovery",exit=status,utc=now(),records=hashes(result)))
        print((root/"resume.log").read_bytes()[-1700:].decode(errors="replace"))
        raise ValueError("Recovery failed")
    all_files=hashes(result)
    require(all(all_files.get(k)==h for k,h in prefix_bytes.items()),"Prior phase modified")
    complete=read(result/"complete.json")
    require(all(all_files[k]==h for k,h in complete.items()) and len(complete)==9,"Incomplete campaign")
    require(read(result/"recovery.json")==dict(paused,reused=prefix),"Incorrect resume")
    queue,final_meters=verify_queue(result,21+int(g==1))
    require(queue==read(result/"queue.json") and final_meters==read(result/"meters.json")
          and final_meters[:prefix]==meters and not (result/"hold.json").exists(),"Response chain")
    preserved()
    closed=dict(utc=now(),exit=status,generation=g,head=queue["head"],records=all_files,
                resumed_at=prefix,workers=len(final_meters),source_confirmed=True,prior_confirmed=True)
    save(root/"RETIRED.json",closed)
    print("RETIRED",g,closed["utc"],filehash(root/"RETIRED.json"),flush=True)

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--repo",required=True,type=Path)
    cli.add_argument("--commit",required=True)
    cli.add_argument("--generation",required=True,type=int)
    args=cli.parse_args()
    launch(args.generation,args.commit,args.repo)
