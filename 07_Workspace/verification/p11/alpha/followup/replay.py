"""Verify the supplementary commitments, both local trials and adoption decision."""
from pathlib import Path
from hashlib import sha256
import sys, json, argparse

ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/"cases"),str(ROOT/"cross")]
from fresh import read,serialize,assemble,controls,grade,require,SEED
from check import compare

BETA_KEY="6946ce3586a4556ba61476f7dceb140de8ead71317ebd3ba2cda3f5bb11b10aa"
BETA_GRADES={"A":"269025704cb8bd2f7d8bcb198e8c33b6207f2d8419eef4092cad588b7b654ba7",
             "B":"89209f07f482d1a2cf06d13d47fb95c80ed71adb73598744e7369f48f6ea0b3b"}
ROSTER={"breadth","incumbent","portfolio"}


def signed(path,key):
    content=(path/"manifest.json").read_bytes()
    key.verify(bytes.fromhex((path/"signature.hex").read_text("ascii")),content)
    checks={
        item.relative_to(path).as_posix(): sha256(item.read_bytes()).hexdigest()
        for item in path.rglob("*") if item.is_file() and "__pycache__" not in item.parts
        and item not in (path/"signature.hex",path/"manifest.json")
    }
    require(checks==json.loads(content)["sha256"],"directory changed "+path.name)


def auth():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    raw=bytes.fromhex((ROOT/"lock"/"public.hex").read_text("ascii"))
    require(sha256(raw).hexdigest()=="7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701","public key")
    key=Ed25519PublicKey.from_public_bytes(raw)
    if (ROOT/"manifest.json").exists(): signed(ROOT,key)
    for sub in ("lock","release","cases","cross","blindA","blindB"):
        signed(ROOT/sub,key)
    for folder in ("lock","cases"):
        for file in ("manifest.json","signature.hex"):
            require((ROOT/folder/file).read_bytes()==(ROOT/"release"/(folder+"-"+file)).read_bytes(),"commitment")
    require((ROOT/"cases"/"tasks.json").read_bytes()==(ROOT/"release"/"tasks.json").read_bytes(),"release")
    require(sha256(SEED).hexdigest()==(ROOT/"lock"/"seed.sha256").read_text("ascii").strip(),"seed")
    require(sha256((ROOT/"beta-key.json").read_bytes()).hexdigest()==BETA_KEY,"Beta reference")


def changes(results):
    out={}
    selected=set(results["portfolio"]["passed"])
    for arm in ("incumbent","breadth"):
        previous=set(results[arm]["passed"])
        out[arm]={"gains":sorted(selected-previous),"losses":sorted(previous-selected)}
    return out


def regrade(letter,root,beta):
    if letter=="A":
        tasks,refs=assemble()
        controls(tasks,refs)
        for name,obj in (("tasks",tasks),("key",refs)):
            require((ROOT/"cases"/(name+".json")).read_bytes()==serialize(obj),"exact authorship")
    else:
        tasks,refs=compare(read(ROOT/"beta-key.json"))
    blind=ROOT/("blind"+letter)
    official=root/"runs"/("extra"+letter)
    for name in ("seal.json","answers.json"):
        require((blind/name).read_bytes()==(official/name).read_bytes(),"coordinator seal")
    receipt=read(blind/"seal.json")
    require(receipt["policy"]=="9a77b4daf4d71c04cd8b772bf1ba3af09e7b2334cede1049662fe5cc9b9940df","policy")
    for f,h in receipt["sha256"].items():
        require(sha256((official/f).read_bytes()).hexdigest()==h,"sealed "+letter+" "+f)
    require(serialize(tasks)==serialize(read(official/"questions.json")),"public problems")
    answers=read(blind/"answers.json")
    scores=grade(tasks,refs,answers)
    require(serialize(scores)==(blind/"scores.json").read_bytes(),"Alpha blind grades")
    if beta:
        bp=beta/"blind"/letter/"grades.json"
        require(sha256(bp.read_bytes()).hexdigest()==BETA_GRADES[letter],"Beta blind grades")
        other=read(bp)
        def decisions(data): return {s:{q:v["pass"] for q,v in items.items()} for s,items in data.items()}
        require(serialize(decisions(other))==serialize(decisions(scores)),"cross-grade")
    labels=read(official/"labels.json")
    trial=read(official/"results.json")
    require(set(labels)==set(scores) and len(labels)==3 and set(labels.values())==set(trial)==ROSTER,"roster")
    stats={}
    for slot,arm in labels.items():
        rows=trial[arm]
        require(serialize({k:v[0] for k,v in rows.items()})==serialize(answers[slot]),"blind mapping")
        checkrows=[v[1] for v in rows.values()]
        if arm!="incumbent":
            require(all(0<=r["branches"]<=80 for r in checkrows),"branch limit")
        stats[arm]=dict(passed=[k for k,c in scores[slot].items() if c["pass"]],
                        missing=sum(a is None for a in answers[slot].values()),
                        visits=sum(r["visits"] for r in checkrows),branches=sum(r["branches"] for r in checkrows))
    print(letter,"21 blind judgments verified.")
    return dict(results=stats,portfolio_vs=changes(stats))


def synthetic(root):
    policy=read(root/"subgoals.json")
    packed=json.dumps(policy,sort_keys=True,separators=(",",":")).encode()
    require(sha256(packed).hexdigest()=="9a77b4daf4d71c04cd8b772bf1ba3af09e7b2334cede1049662fe5cc9b9940df","policy hash")
    validation=read(root/"validation.json")
    require(validation["data"]=="71082753e6ecb3206a10cfc54ed856d9cb0af33c5aa079e48990ccf3a69cb97b","synthetic data")
    stats={}
    for arm,row in validation["arms"].items():
        require(len(row["cases"])==96 and all(type(z) is int and z in (0,1) for z in row["cases"]),"synthetic size")
        require(sum(row["cases"])==row["passed"],"synthetic score")
        stats[arm]=dict(passed=[i for i,v in enumerate(row["cases"]) if v],visits=row["visits"],branches=row["branches"])
    require(set(stats)==ROSTER,"synthetic roster")
    return dict(results=stats,portfolio_vs=changes(stats),
                development=dict(start=policy["previous"],final=policy["kept"],lost=len(policy["lost"]),
                                 gained=len(policy["gained"]),tested=len(policy["alternatives"])))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--p11",type=Path,default=ROOT.parent.parent)
    p.add_argument("--beta",type=Path,help="optional Beta follow-up path for comparing signed grades")
    p.add_argument("--init",action="store_true")
    args=p.parse_args()
    require(args.init or (ROOT/"manifest.json").is_file(),"missing package signature")
    auth()
    result={k:regrade(k,args.p11,args.beta) for k in "AB"}
    result["synthetic"]=synthetic(args.p11)
    result["switch"]=all(row["portfolio_vs"]["breadth"]["gains"] and not row["portfolio_vs"]["breadth"]["losses"] for row in result.values())
    if args.init:
        with (ROOT/"summary.json").open("xb") as f: f.write(serialize(result))
    require(serialize(result)==(ROOT/"summary.json").read_bytes(),"decision record")
    print("Recommend switching automatically:", result["switch"])
