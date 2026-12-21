"""Regrade every retired P9 campaign from its own frozen controller and original packet."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
import io

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import judge
from summary import table
from timing import measurements

LOCK = "d037e04c3f0ac0911a02ecc4c00c28cdd37ed4bd9bb2b7f52b7bda35e199a2c7"
VOTES = {
    1: "9f902c07be4de714c59e9053f4d7892fe183956878aa6ef53bf963d121e94246",
    2: "7b3a7c1372c2926d3faa0e5a884201e57b265f86a4c942a61f3e2cfc113e076a",
    3: "6124bba0db64e83c57a92ff5c7fe40354fd2a2c139fb4e4616368a1b497b0a40",
}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def snapshot(repo, revision, into):
    paths = ["bridge", "verification/p9","verification/p4/isolated.py",
             "verification/p1/sandbox.py","verification/controlled.py","pilot_contract.py"]
    cmd = ["git","-C",str(repo),"archive","--format=zip",revision]
    raw = subprocess.check_output(cmd+["07_Workspace/"+p for p in paths])
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        archive.extractall(into)
    return into/"07_Workspace"


def check_lock(packet):
    manifest=HERE/"grading-manifest.json"
    judge.check(digest(manifest)==LOCK,"grading lock")
    judge.check(digest(packet/"planning/registration.json")==
                "6aa96db96d097940fdada7818e4f3252a95d62f67657ba36f2a77a50d13cb7b6","review registration")
    inventory=judge.read(manifest)
    for code, value in inventory["files"].items():
        judge.check(digest(HERE/code)==value,"review code changed")
    for module,value in inventory["sources"].items():
        judge.check(digest(packet/"author"/module)==value,"author module changed")


def receipt(n,packet,work,report):
    reg = work/"verification/p9"
    root = packet/"custody"/str(n)
    output = packet/"results"/str(n)
    projects = judge.read(root/"projects.json.gz")
    read = lambda name:judge.read(root/(name+".json"))
    ready,started,retired=map(read,("READY","STARTED","RETIRED"))
    check=judge.check
    for file in ("planning/registration.json","planning/author-lock.json","seed-lock.json"):
        check(digest(reg/file)==digest(packet/file),"original locks")
    check(ready["author"]["author.py"]==digest(packet/"author/author.py"),"author source")
    check(ready["author"]["author-lock.json"]==digest(reg/"planning/author-lock.json"),"author lock")
    check(ready["author"]["seed-lock.json"]==digest(reg/"seed-lock.json"),"seed lock")
    seeds=judge.read(reg/"seed-lock.json")
    for key in [*judge.FAMILIES,"order"]:
        name=f"{key}-{n}.hex"
        check(digest(packet/"author/seeds"/name)==seeds[name]==ready["author"]["seeds/"+name],"entropy")
    check(ready["generation"]==started["generation"]==retired["generation"]==n,"generation mismatch")
    check(ready["commit"]==started["commit"]==retired["commit"],"release identity")
    check(ready["projects_gz"]==retired["projects_gz"]==digest(root/"projects.json.gz"),"draw file")
    check(ready["draw"]["projects"]==judge.digest(projects)==report["projects"],"case commitment")
    check(ready["draw"]["first"]==judge.digest([c["first"] for c in projects]),"initial requests")
    check(ready["draw"]["later"]==judge.digest([c["later"] for c in projects]),"changes")
    check(ready["draw_hash"]==digest(root/f"draw-{n}.json"),"draw registration")
    judge.same(ready["draw"],read(f"draw-{n}"),"staged draw")
    check(ready["source"]==retired["source"],"archive stability")
    check(all(digest(work.parent/name)==value for name,value in ready["snapshot"].items()),
          "program source")
    check(retired["ready"]==started["ready"]==digest(root/"READY.json") and
          retired["started"]==digest(root/"STARTED.json"),"readiness seals")
    check(ready["utc"]<=started["utc"]<=retired["utc"],"campaign clock")
    prior = "STARTED"
    previous_time=started["utc"]
    for name in ("FIRST","LATER"):
        lower=name.lower()
        claim=read(name+"-CLAIM")
        result=read(name)
        check(claim["prior"]==digest(root/(prior+".json")) and
              result["claim"]==digest(root/(name+"-CLAIM.json")),"delivery order")
        check(result["code"]==0 and result["returned"]==digest(root/(name+"-RETURN.json")),
              "stage completion")
        check(previous_time<=claim["utc"]<=result["utc"]<=result["sealed_utc"]<=retired["utc"],
              "stage clock")
        check(result["packets"]==claim["packets"]==report["measurements"][lower]["seal"]["packets"]
              and result["answers"]==report[lower],"stage binding")
        check(retired["stages"][lower]==digest(root/(name+".json")),"retirement")
        for file,expected in result["output"].items():
            check(expected==retired["output"][f"{lower}/{file}"]==digest(output/lower/file),
                  "submitted file")
        prior=name
        previous_time=result["sealed_utc"]


def one(n,root,repo,temp):
    custody = root/"custody"/str(n)
    answers = root/"results"/str(n)
    projects = custody/"projects.json.gz"
    report = HERE/"evidence"/f"{n}.review.json.gz"
    generated = temp/f"{n}.review.json.gz"
    started = judge.read(custody/"STARTED.json")
    votes = judge.read(custody/"VOTES.json")
    judge.check(digest(custody/"VOTES.json")==VOTES[n],"recorded vote changed")
    judge.check(votes["generation"]==n and votes["report"]==digest(report)
                and votes["retired"]==digest(custody/"RETIRED.json")
                and votes["audit"]==digest(custody/"AUDIT.json"),"review record")
    judge.check(votes["review"] is judge.read(report)["passed"],"grading vote")
    if n>1:
        older = judge.read(root/"custody"/str(n-1)/"VOTES.json")
        closed = judge.read(root/"custody"/str(n-1)/"RETIRED.json")
        judge.check(not (older["custody"] and older["review"]) and closed["utc"]<started["utc"],
                    "follow-up before prior retirement or after success")
    revision = started["commit"]
    archive = snapshot(repo,revision,temp/str(n))
    subprocess.run([sys.executable,"-I","-B",str(HERE/"grade.py"),str(projects),
                    str(answers),str(archive),str(generated)],check=True)
    judge.same(judge.read(generated),judge.read(report),"replay mismatch")
    receipt(n,root,archive,judge.read(report))
    if n==3:
        diag=temp/"diagnostics.json.gz"
        subprocess.run([sys.executable,"-I","-B",str(HERE/"diagnostics.py"),
                        str(archive),str(diag)],check=True)
        judge.same(judge.read(diag),judge.read(HERE/"evidence/diagnostics.json.gz"),
                   "supplemental examples")
    print("Reviewed campaign",n,digest(report))
    return judge.read(report)


def verify(packet,repo):
    check_lock(packet)
    registered=sorted(int(path.name) for path in (packet/"results").iterdir()
                      if path.is_dir() and path.name.isdecimal())
    judge.check(registered==sorted(VOTES),"missing or unknown campaign")
    with tempfile.TemporaryDirectory() as d:
        prior=[]
        for g in registered:
            current=one(g,packet,repo,Path(d))
            judge.check(not any(entry["passed"] for entry in prior),"attempt after acceptance")
            prior.append(current)
        judge.same(table(prior),judge.read(HERE/"evidence/summary.json"),"review summary")
        judge.same(measurements(packet/"results"),judge.read(HERE/"evidence/timing.json"),"timing summary")
    print("All recorded grading decisions reproduced.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("packet",type=Path)
    p.add_argument("--repo",type=Path)
    args=p.parse_args()
    root=args.packet.resolve()
    verify(root,args.repo.resolve() if args.repo else root.parents[2])



