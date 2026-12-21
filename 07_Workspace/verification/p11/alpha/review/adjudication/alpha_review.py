"""Auxiliary review of the Alpha references, separate from locked grading."""
import json
import itertools
import statistics
import re
from pathlib import Path
from hashlib import sha256
from fractions import Fraction

BASE = Path(__file__).resolve().parent.parent
SEALED = BASE/"sealed"


def read(path):
    return json.loads(path.read_text("utf-8-sig"))


def require(value, note):
    if not value:
        raise ValueError(note)


def verify_schedule(data):
    jobs=data["jobs"]
    def dfs(chosen, elapsed, loss):
        if len(chosen)==len(jobs):
            yield ((max(loss),sum(loss)),chosen,loss)
        for nextj in jobs:
            if nextj in chosen or any(y==nextj and x not in chosen for x,y in data["before"]):
                continue
            a,b,deadline,penalty=jobs[nextj]
            clock=[elapsed[0]+a, elapsed[1]+b]
            nextloss=[p+penalty*max(0,t-deadline) for p,t in zip(loss,clock)]
            yield from dfs(chosen+nextj, clock, nextloss)
    solutions=sorted(dfs("",[0,0],[0,0]))
    best,order,loss=solutions[0]
    ties=sum(score==best for score,_,_ in solutions)
    return {"order":order,"pair":list(best),"ties":ties,"losses":loss,"next":list(solutions[ties][0])}


def verify_machine(data):
    valid=[]
    for comb in itertools.permutations("1234"):
        ops={key:[int(v)-1 for v in data["catalog"][digit]] for key,digit in zip("ABCD",comb)}
        def transform(seq,text):
            indices=list(range(6))
            for button in seq:
                indices=[indices[i] for i in ops[button]]
            return "".join(text[i] for i in indices)
        if all(re.fullmatch(mask.replace("?","."),transform(seq,"abcdef")) for seq,mask in data["logs"]):
            valid.append(comb)
    require(len(valid)==1, "non-unique inference")
    ops={key:[int(v)-1 for v in data["catalog"][digit]] for key,digit in zip("ABCD",valid[0])}
    for count in range(10):
        words=["".join(seq) for seq in itertools.product("ABCD",repeat=count)
               if transform(seq,data["start"])==data["target"]]
        if words:
            return {"key":"".join(valid[0]), "fits":1,"length":count,"ways":len(words),"word":min(words)}
    raise ValueError("no short word")


def verify_study(data):
    observed={}
    out={}
    for phase in ("asof","hindsight"):
        books = {}
        errors = []
        forecasts = []
        for i,(first,final) in enumerate(data["annual"],1):
            if i>=4:
                old,second,last=[books[j] for j in range(i-3,i)]
                p=[last,int((second+last)/2),max(0,last+(last-second)),statistics.median([old,second,last])]
                forecasts.append(p)
                errors.append([abs(k-final) for k in p])
            books[i]=first if phase=="asof" else final
            if i>=3:
                books[i-2]=data["annual"][i-3][1]
        totals=list(map(sum,zip(*errors[:7])))
        best=min(range(4),key=lambda i:totals[i])
        held=[r[best] for r in forecasts[7:]]
        gain=[r[2]-r[best] for r in errors[7:]]
        weakest=min(sum(gain[:i])+sum(gain[i+1:]) for i in range(6))
        out[phase]=dict(screen=totals,selected="ABCD"[best],forecast=held,gain=gain,weakest=weakest,
                        replicate=weakest>0 and sum(gain)>=3)
    return out


def review():
    keys=read(SEALED/"oracle.json")
    tasks=read(SEALED/"tasks.json")
    for idx,check in [(10,verify_schedule),(13,verify_machine),(14,verify_study)]:
        t=tasks[idx-1]
        require(check(t["data"])==keys[t["id"]]["answer"],t["id"])
        print(t["id"],"confirmed")
    pilot=read(SEALED/"pilot.json")
    draft_tasks, draft_keys=tasks.copy(), keys.copy()
    draft_tasks[-1]=pilot["task"]
    draft_keys["A14"]=pilot["oracle"]
    for name, value in (("tasks.json",draft_tasks),("oracle.json",draft_keys)):
        original=(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode()
        require(sha256(original).hexdigest()==pilot["original_sha256"][name], name+" original")
    code=(SEALED/"construct.py").read_bytes().replace(
        b"Evaluate it and fixed trend baseline C in years", b"Evaluate it and baseline A in years").replace(
        b"gain=[loss(t,2)-loss(t,selected)",b"gain=[loss(t,0)-loss(t,selected)")
    require(sha256(code).hexdigest()==pilot["original_sha256"]["construct.py"],"A14 original generator")
    print("A14 pre-release baseline amendment reproduced with no changes to data or thresholds.")


if __name__=="__main__":
    review()
