"""Alpha independent derivation of Beta's local follow-up before inspecting withheld targets."""
import hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"cases"))
from fresh import read, require, serialize, grade, one

def rule(i,row):
    if i==1:
        a,b,c=row
        return abs(a+c-2*b)
    if i==2:
        a,b,h=row
        return a*b+h*(2*a+2*b)
    if i==3:
        ready,period,phase,duration=row
        return ready+(phase-ready)%period+duration
    if i==4:
        cursor,start,n,m=row
        return cursor if cursor<=start else start+m+max(0,cursor-start-n)
    if i==5:
        v,step,n=row
        return sum(v+step*j for j in range(n))
    if i==6:
        a,b,d=row
        return abs(a-b) if d%2 else a+b
    if i==7:
        a,b,c,d,m=row
        return max(0,(b-a)-(d-c)-m)
    raise ValueError("area")


def prepare():
    path=ROOT/"tasks.json"
    require(hashlib.sha256(path.read_bytes()).hexdigest()=="a0045a937f74076d87c982cff896b52a3db26450701108d775d5550cd91936a4","Beta inputs")
    tasks=read(path)
    require(len(tasks)==7,"task count")
    refs={}
    for i,t in enumerate(tasks,1):
        require(t["id"]=="B%02d"%i and t["area"]==i,"roster")
        rows=t["data"]["train"]
        test=t["data"]["test"]
        require(32<=len(rows)<=40 and 6<=len(test)<=12,"size")
        require(all(rule(i,r[:-1])==r[-1] for r in rows),t["id"]+" public")
        refs[t["id"]]=[rule(i,x) for x in test]
    return tasks,refs


def compare(key):
    tasks,refs=prepare()
    keys={}
    for i,t in enumerate(tasks,1):
        tag=t["id"]
        source=key[tag]
        require(source["outputs"]==refs[tag],tag+" outputs")
        probes=source["probes"]
        require(len(probes)>=100 and all(rule(i,r[:-1])==r[-1] for r in probes),tag+" probes")
        seen=[tuple(r[:-1]) for r in t["data"]["train"]+probes]+list(map(tuple,t["data"]["test"]))
        require(len(seen)==len(set(seen)),"repeated x")
        keys[tag]=dict(targets=refs[tag],probes=probes)
        require(one(t,keys[tag],dict(program=source["target"],predictions=refs[tag]))["pass"],tag+" program")
    return tasks,keys


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--key",type=Path)
    parser.add_argument("--answers",type=Path)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    if args.key:
        t,k=compare(read(args.key))
        print("All supplemental Beta tasks confirmed,",sum(len(v["probes"]) for v in k.values()),"private probes.")
        if args.answers:
            with args.out.open("xb") as f: f.write(serialize(grade(t,k,read(args.answers))))
    else:
        print(prepare()[1])
