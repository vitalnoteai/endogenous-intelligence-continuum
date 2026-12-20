"""Public evidence replay. Uses a temporary frozen archive and read-only source inputs."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import aggregate
import audit
import controls
import history
import laws
import score
from wires import stamp

COMMIT = "d61d7fab4bb8a182a7fa454cec0005d7be93545e"
LOCK = "9bf466ee0a0e806b44058041cf59ba6c02a4912ef6d67a29f11820533a305f37"
AUTHOR = "23eb96566cfb1f4056ac76b18c124a1804681f58e5dc64864ed507e44322dbe3"
WRAPPER = "e50c07ec16725ea2a858591d45cf8007d48527aeec376de8ce42f31bb4b1b3c0"


def snapshot(repo, temp):
    paths = ["bridge", "verification/p8","verification/p4/isolated.py",
             "verification/p1/sandbox.py","verification/controlled.py","pilot_contract.py"]
    cmd = ["git","-C",str(repo),"archive","--format=zip",COMMIT]
    raw = subprocess.check_output(cmd+["07_Workspace/"+p for p in paths])
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        archive.extractall(temp)
    return temp/"07_Workspace"


def registered(work, root):
    frozen = work/"verification/p8/planning"
    grade_lock = frozen/"grade-lock.json"
    laws.check(stamp(grade_lock)==stamp(HERE/"lock.json")==LOCK,"grader lock")
    for name, expected in score.load(grade_lock).items():
        laws.check(stamp(HERE/name)==expected,"changed grader "+name)
    for file in frozen.iterdir():
        if file.is_file():
            laws.check(stamp(file)==stamp(root/"planning"/file.name),"registration "+file.name)
    source = root/"author"
    laws.check(stamp(source/"author.py")==AUTHOR,"author change")
    seeds = score.load(frozen/"seed-lock.json")
    names = {"pilot.hex","pilot-layout.hex","layout.hex"}
    names.update(f"{role}-{i}.hex" for role in ("proposal","selection","audit","held") for i in (1,2,3))
    for name in names:
        laws.check(stamp(source/"seeds"/name)==seeds[name],"seed mismatch")
    laws.check(stamp(source/"seed-lock.json")==stamp(frozen/"seed-lock.json"),"source roster")
    return source


def seen(root, n):
    path = root/"custody"/str(n)
    output = root/"results"/str(n)
    files = ["STARTED","PAUSE","RESUME","RETIRED","VOTES","ADJUDICATED"]
    start,pause,resume,end,votes,done = [score.load(path/(f+".json")) for f in files]
    laws.check(start["utc"]<pause["utc"]<=resume["utc"]<end["utc"]<=votes["utc"]<=done["utc"],
               "event order")
    if n>1:
        last = score.load(root/"custody"/str(n-1)/"ADJUDICATED.json")
        laws.check(last["utc"] < start["utc"] and start["prior"] == last["sha256"],
                   "started before prior approval")
    laws.check(start["commit"]==COMMIT and start["wrapper"]==WRAPPER,"run authority")
    laws.check(start["generation"]==end["generation"]==n,"campaign")
    for key, expected in start["source"].items():
        laws.check(stamp(root/"author"/key)==expected,"source admission")
    for key, expected in end["records"].items():
        if not key.startswith("_queue/"):
            laws.check(stamp(output/key)==expected,"receipt "+key)
    history.same(score.load(path/"authority.json"),{k:v for k,v in start["source"].items()
                 if not k.startswith("seeds/")},"authority list")
    laws.check(end["exit"]==0 and pause["exit"]==75 and
               end["source_confirmed"] is end["prior_confirmed"] is True,"exit")
    laws.check(pause["head"]==resume["head"]==score.load(output/"interruption.json")["head"]
               and resume["pause"]==stamp(path/"PAUSE.json"),"restart origin")
    laws.check(pause["saved"]==end["resumed_at"]==9+int(n==1) and
               end["workers"]==21+int(n==1),"lost meter")
    laws.check(laws.sha(score.load(output/"meters.json")[:pause["saved"]])==pause["meter_digest"],
               "replaced meter prefix")
    laws.check(all(end["records"][k]==v for k,v in pause["prefix"].items()),"prefix changed")
    report = HERE/"evidence"/f"{n}.review.json.gz"
    laws.check(votes["generation"]==n and votes["review"]==stamp(report)
               and votes["custody"]==stamp(path/"AUDIT.json"),"vote receipts")
    decision = dict(generation=n,seal=stamp(output/"seal.json"),custody=True,review=True,streak=n)
    history.same(score.load(output/"decision.json"),decision,"recorded votes")
    history.same(done["decision"],decision,"adjudication")
    laws.check(votes["seal"]==decision["seal"] and done["sha256"]==stamp(output/"decision.json"),
               "approval binding")
    return report


def verify(root, repo):
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        work = snapshot(repo,temp)
        source = registered(work,root)
        evidence = HERE/"evidence"
        def run(*args):
            subprocess.run([sys.executable,"-I","-B","-u",*map(str,args)],check=True)
        run(HERE/"lifecycle.py",work,temp/"lifecycle.json")
        history.same(score.load(temp/"lifecycle.json"),score.load(evidence/"lifecycle.json"),"recovery controls")
        run(HERE/"pilot.py",work,source,temp/"pilot")
        history.same(score.load(temp/"pilot/pilot.json"),score.load(root/"planning/independent-pilot.json"),
                     "different planning study")
        history.same(controls.run(source,temp/"pilot"),score.load(evidence/"controls.json"),"adversarial controls")
        print("All control, planning and negative tests passed.",flush=True)
        rows = []
        previous = None
        layout = None
        for i in (1,2,3):
            where = root/"results"/str(i)
            report = seen(root,i)
            result = audit.assess(work,source,where,previous)
            for row in result["families"].values():
                design = row["design"]
                for service in design["probes"]:
                    for arm, shots in service.items():
                        laws.check(128*(1+len(shots))+design["fees"][arm]<=80*128,
                                   "cap even if an episode carries the complete group preparation fee")
            history.same(result,score.load(report),"regraded result")
            laws.check(result["passed"] is True,"service or margin")
            policy = result["contracts"]["installation_digest"]
            laws.check(layout in (None,policy),"installation changed")
            layout = policy
            previous = where
            rows.append(result)
            print("Review matched",i,stamp(report),flush=True)
        history.same(aggregate.compact(rows),score.load(evidence/"summary.json"),"sensitivity summary")
        print("All 90 profile decisions and 270 directional tests reproduced.",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet",type=Path)
    parser.add_argument("--repo",type=Path)
    args = parser.parse_args()
    p = args.packet.resolve()
    verify(p,args.repo.resolve() if args.repo else p.parents[2])

