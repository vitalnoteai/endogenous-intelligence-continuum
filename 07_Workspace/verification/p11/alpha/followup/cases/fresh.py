"""Seven new local transfer checks. CPython 3.14.3."""
import random, hashlib, json, sys
from pathlib import Path
from contracts import Invalid, grade_transfer, parse, require

ROOT=Path(__file__).resolve().parent
SEED=bytes.fromhex((ROOT/"seed.hex").read_text("ascii"))
REV=b"d1d5f88e24e0851eed4663575510f2501cd6f4de"


def read(path):
    return parse(path.read_text("utf-8-sig"))


def serialize(obj):
    return (json.dumps(obj,indent=2,ensure_ascii=True,sort_keys=True)+"\n").encode()


def draw_stream(name):
    return random.Random(int.from_bytes(hashlib.sha256(SEED+REV+name.encode("ascii")).digest(),"big"))


def next_departure(ready,phase,period):
    t=phase
    while t<ready: t+=period
    return t


def reading(values):
    for i,(last,nxt) in enumerate(zip(values,values[1:])):
        if nxt<last: return i
    return len(values)-1


def designs():
    a,b,c,d=("x0","x1","x2","x3")
    yield ("Recover the motion lab's signed curvature statistic. Inputs are three horizontal positions of a projected spot, sampled in chronological order at equal intervals in millimetres.",
           [(-25,25)]*3, lambda x,y,z: (z-y)-(y-x), ["-",["-",c,b],["-",b,a]],
           [[0,0,0],[1,1,1],[1,2,3],[1,2,4],[1,2,2],[1,3,3],[2,2,3],[-1,0,1],[4,2,1],[1,-3,1]])
    yield ("Recover the flat card stock area in square units for one open paper tray. Inputs are integer base width, base depth and side wall height. Assume no seams, tabs or waste.",
           [(1,18),(1,18),(0,8)], lambda x,y,h: (x+2*h)*(y+2*h)-4*h*h, ["+",["*",a,b],["*",["*",2,c],["+",a,b]]],
           [[2,3,0],[2,3,1],[2,3,2],[3,2,2],[4,3,1],[2,5,1],[2,5,0],[1,1,0],[1,1,1],[9,9,3]])
    yield ("Infer the dispatch tick for a batch of exhibition posters. The archive gives the batch-ready time, first departure tick and fixed interval between departures. The service repeats indefinitely from tick zero or later.",
           [(0,45),(0,12),(1,13)], next_departure, ["+",["max",a,b],["%",["-",b,["max",a,b]],c]],
           [[1,2,5],[2,2,5],[3,2,5],[6,2,5],[7,2,5],[8,2,5],[8,2,6],[8,3,5],[0,12,3],[4,12,3],[15,0,1],[3,0,4]])
    yield ("A two-glyph editor stores each ordered pair as a zero-based packed number with the first glyph in the high digit. Infer how a conversion moves it into a transposed glyph table. Inputs are packed number and alphabet size.",
           [(0,120),(2,11)], lambda n,q: (n%q)*q+n//q, ["+",["*",["%",a,b],b],["//",a,b]],
           [[0,4],[1,4],[2,4],[3,4],[4,4],[5,4],[6,4],[7,4],[8,4],[15,4],[5,3],[5,6],[8,3]])
    yield ("Determine the area in unit squares of a parallelogram spanned by two directed integer displacements on a map. The four inputs are the horizontal and vertical components of the first and then the second displacement.",
           [(-9,9)]*4, lambda x,y,u,v: abs((x+u)*v-(y+v)*u), ["abs",["-",["*",a,d],["*",b,c]]],
           [[0,0,1,0],[1,0,0,1],[0,1,1,0],[1,1,2,2],[1,1,2,3],[1,1,2,1],[-1,1,2,1],[2,1,1,3],[2,1,1,-3],[2,3,0,1],[2,3,0,2]])
    yield ("An unfamiliar pair-matching exhibit displays a score. Each observation records the values of the left and right tiles and the bonus dial reading. Infer the display convention.",
           [(0,12),(0,12),(0,9)], lambda l,r,v: min(l,r)+v*int(l==r), ["if",["==",a,b],["+",a,c],["min",a,b]],
           [[2,3,4],[3,3,4],[4,3,4],[3,2,4],[3,4,4],[3,3,5],[3,3,0],[0,0,8],[0,1,8],[1,0,8],[9,9,2],[9,8,2]])
    yield ("Reconstruct an archive's consecutive replication credit. Inputs give the score at registration, then at each of three annual follow-ups in chronological order. The policy reports an integer between zero and three.",
           [(0,12)]*4, lambda a,b,c,d: reading([a,b,c,d]),
           ["if",["<",b,a],0,["if",["<",c,b],1,["if",["<",d,c],2,3]]],
           [[4,4,4,4],[4,3,4,4],[4,4,3,4],[4,4,4,3],[4,5,6,7],[4,5,6,5],[4,5,4,7],[4,3,6,9],[6,5,4,3],[3,3,4,4],[1,2,3,3],[1,2,2,4],[2,3,4,7],[3,7,9,8],[0,0,0,0]])


def assemble():
    tasks=[]
    keys={}
    for number,(goal,limits,oracle,expr,examples) in enumerate(designs(),1):
        name="A%02d"%number
        found=set()
        def legal(x):
            return len(x)==len(limits) and all(lo<=i<=hi for i,(lo,hi) in zip(x,limits)) and (number!=4 or x[0]<x[1]**2)
        def line(x):
            require(legal(x) and tuple(x) not in found,"invalid row")
            found.add(tuple(x))
            return x+[oracle(*x)]
        def sample(n,section):
            stream=draw_stream("/"+name+"/"+section)
            rows=[]
            while len(rows)<n:
                x=[stream.randint(lo,hi) for lo,hi in limits]
                if legal(x) and tuple(x) not in found:
                    rows.append(line(x))
            return rows
        train=[line(x) for x in examples]+sample(36-len(examples),"train")
        draw_stream("/"+name+"/order").shuffle(train)
        test=sample(10,"test")
        probes=sample(160,"probes")
        data={"train":train,"test":[r[:-1] for r in test]}
        goal+=" Return program and predictions under the shared integer-expression contract."
        tasks.append(dict(id=name,area=number,kind="structured",goal=goal,data=data))
        keys[name]={"targets":[r[-1] for r in test],"probes":probes,"program":expr,"ranges":limits}
    return tasks,keys


def one(task,key,a):
    try:
        require(a is not None,"missing")
        return grade_transfer(task["data"],key,a)
    except Invalid as error:
        return {"pass":False,"checks":{"valid":False},"failed":[str(error)],"detail":{}}


def grade(tasks,keys,entries):
    require(len(entries)==3 and all(set(a)==set(keys) for a in entries.values()),"incomplete intake")
    return {s:{t["id"]:one(t,keys[t["id"]],a[t["id"]]) for t in tasks} for s,a in entries.items()}


def controls(tasks,keys):
    count=0
    require(len(tasks)==7,"seven tasks")
    for t in tasks:
        key=keys[t["id"]]
        prog=key["program"]
        answer={"program":prog,"predictions":key["targets"]}
        require(one(t,key,answer)["pass"],"reference "+t["id"])
        require(one(t,key,dict(answer,program=["+",prog,0]))["pass"],"equivalent expression")
        bad=key["targets"][:]
        bad[0]-=1
        for a in (None,{},dict(answer,program=True),dict(answer,program=0),dict(answer,program="x4"),
                  dict(answer,predictions=bad),dict(answer,extraneous=0),dict(answer,program=["if",1,prog,["%",2,0]])):
            require(not one(t,key,a)["pass"],"invalid control")
            count+=1
        def num(n):
            return n if -4<=n<=4 else ["+",["*",4,num(n//4)],n%4]
        selector=1
        for j,n in enumerate(key["probes"][0][:-1]):
            selector=["*",selector,["==","x"+str(j),num(n)]]
        faulty=one(t,key,dict(answer,program=["+",prog,selector]))
        require(faulty["failed"]==["probes"],"private-only corruption")
        count+=1
    print("Seven reference and seven equivalent programs accepted.",count,"adverse submissions rejected.")


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--init",action="store_true")
    p.add_argument("--answers",type=Path)
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    require(hashlib.sha256(SEED).hexdigest()==(ROOT.parent/"lock"/"seed.sha256").read_text("ascii").strip(),"seed")
    tasks,keys=assemble()
    controls(tasks,keys)
    for filename,obj in (("tasks.json",tasks),("key.json",keys)):
        target=ROOT/filename
        if args.init:
            with target.open("xb") as f: f.write(serialize(obj))
        require(serialize(obj)==target.read_bytes(),"reproduction")
    if args.answers:
        with args.out.open("xb") as f: f.write(serialize(grade(tasks,keys,read(args.answers))))
