"""Independent preflight controls. Run with Python -B preflight.py."""
import re, itertools, json, hashlib
from copy import deepcopy
from collections import Counter
from fractions import Fraction as F
from construct import ROOT, SEED, build, pair
from contracts import Invalid, parse
from grade import load, grade, grade_one
from delivery import minimized


def ensure(ok):
    if not ok: raise ValueError("Preflight failed")


def controls():
    for filename,data in build().items():
        ensure((ROOT/filename).read_bytes()==data)
    inputs = load(ROOT/"tasks.json")
    oracle = load(ROOT/"oracle.json")
    ensure([t["id"] for t in inputs]==[f"A{i:02}" for i in range(1,15)])
    selected = {k:v["answer"] for k,v in oracle.items()}
    results = grade(inputs,oracle,{"reference":selected})["reference"]
    ensure(all(row["pass"] for row in results.values()))
    print("Rebuilt 14 tasks and oracles. All 14 accepted.")
    print("Seed commitment",hashlib.sha256(SEED).hexdigest())
    rejected=0
    def refuses(i,a):
        nonlocal rejected
        t=inputs[i-1]
        ensure(not grade_one(t,oracle[t["id"]],a)["pass"])
        rejected+=1
    def accepts(i,a):
        t=inputs[i-1]
        ensure(grade_one(t,oracle[t["id"]],a)["pass"])
    for i,t in enumerate(inputs,1):
        ensure(t["area"]==(i-1)%7+1 and t["kind"]==("open" if i>7 else "structured"))
        ensure(len(t["goal"].split())<=350)
        current=selected[t["id"]]
        refuses(i,None)
        refuses(i,{})
        refuses(i,dict(current,extra=True))
        for field in current:
            bad=deepcopy(current)
            bad[field]=None
            refuses(i,bad)
        if i>7: continue
        rows=t["data"]["train"]
        tests=t["data"]["test"]
        probes=oracle[t["id"]]["probes"]
        width=len(tests[0])
        domain=[tuple(r[:-1]) for r in rows+probes]+list(map(tuple,tests))
        ensure((len(rows),len(tests),len(probes))==(32,9,192))
        ensure(1<=width<=5 and all(len(x)==width for x in domain) and len(set(domain))==len(domain))
        for prog in (True,0,-5,["+",0],["if",1,current["program"],["//",1,0]],"x5",["*",4,99999999]):
            refuses(i,dict(current,program=prog))
        bad=deepcopy(current)
        bad["predictions"][0]+=1
        refuses(i,bad)
        accepts(i,dict(current,program=["+",current["program"],0]))
        # An expression consistent on all public rows, wrong at a private feature tuple.
        def constant(n):
            if -4<=n<=4:return n
            return ["+",["*",4,constant(n//4)],n%4]
        detect=1
        for j,value in enumerate(probes[0][:-1]):
            detect=["*",detect,["==","x"+str(j),constant(value)]]
        err=grade_one(t,oracle[t["id"]],dict(current,program=["+",current["program"],detect]))
        ensure(err["failed"]==["probes"])
        rejected+=1
    print("All transfers checked on 32 training, 9 held-out and 192 distinct probe rows each.")
    # A08: aggregate equal scores by convolution instead of sign enumeration.
    rows=inputs[7]["data"]["runs"]
    for drop in range(-1,len(rows)):
        pmf=Counter({0:1})
        total=0
        for j,(control,treated,w) in enumerate(rows):
            if j==drop: continue
            x=(treated-control)*w
            total+=x
            nxt=Counter()
            for y,n in pmf.items():
                nxt[y-x]+=n
                nxt[y+x]+=n
            pmf=nxt
        pv=pair(F(sum(n for x,n in pmf.items() if abs(x)>=abs(total)),sum(pmf.values())))
        ensure(pv==(oracle["A08"]["deleted_effect_and_p"][drop][1] if drop>=0 else selected["A08"]["p"]))
    refuses(8,dict(selected["A08"],T=True))
    # A09: negative geometry controls and an alternative manufacturing layout by a separate bitmask search.
    model=selected["A09"]
    off=deepcopy(model)
    off["layout"]["B"][1]+=1
    refuses(9,off)
    data=inputs[8]["data"]
    W=data["W"]
    def alternatives(H):
        pins=sum(1<<(x+W*y) for x,y in data["pins"])
        choices=[]
        for a,b in data["plates"].values():
            opts=[]
            for w,h in sorted({(a,b),(b,a)}):
                for i in range(W+1-w):
                    for j in range(H+1-h):
                        mask=sum(1<<(i+c+W*(j+r)) for r in range(h) for c in range(w))
                        moment=sum(2*(i+c)+1-W for r in range(h) for c in range(w))
                        if not pins&mask: opts.append((mask,moment,[i,j,w,h]))
            choices.append(opts)
        def pairs(d1,d2):
            return [(v|w,b+d,l,r) for v,b,l in d1 for w,d,r in d2 if not v&w]
        right=pairs(*choices[2:])
        for mask,g,a,b in pairs(*choices[:2]):
            for other,e,c,d in right:
                if not other&mask:
                    yield abs(g+e),{"A":a,"B":b,"C":c,"D":d}
    for H in range(data["height_range"][0],model["H"]): ensure(next(alternatives(H),None) is None)
    designs=list(alternatives(model["H"]))
    best=min(score for score,layout in designs)
    valid=[layout for score,layout in designs if score==best]
    ensure(best==model["imbalance"] and len(valid)==model["ties"])
    accepts(9,dict(model,layout=next(layout for layout in valid if layout!=model["layout"])))
    refuses(10,dict(selected["A10"],ties=True))
    # A11: minimality, original regex versus all short words, and nonidentity state renaming.
    ref=selected["A11"]
    table=ref["transitions"]
    ensure(minimized(ref)==len(table)==9)
    reachable={0}
    for z in range(len(table)):
        reachable.update(x for k in list(reachable) for x in table[k])
    ensure(len(reachable)==9)
    field=r"(?:x+|'(?:x|\||'')*')"
    grammar=re.compile(field+r"(?:\|"+field+r")+")
    for n in range(10):
        for word in itertools.product("x|'",repeat=n):
            q=0
            for z in word: q=table[q]["x|'".index(z)]
            ensure((q in ref["accept"]) == bool(grammar.fullmatch("".join(word))))
    inv=[0,8,7,6,5,4,3,2,1]
    accepts(11,dict(accept=sorted(inv[i] for i in ref["accept"]),
                  transitions=[[inv[i] for i in table[k]] for k in inv]))
    bad=deepcopy(ref)
    bad["transitions"][7][2]=8
    refuses(11,bad)
    refuses(11,dict(ref,accept=[True]))
    bad=deepcopy(selected["A12"])
    bad["abc"][0][0]+=1
    refuses(12,bad)
    bad=deepcopy(selected["A12"])
    bad["p"][1]=[0,2]
    refuses(12,bad)
    refuses(13,dict(selected["A13"],word=""))
    bad=deepcopy(selected["A14"])
    bad["asof"]["replicate"]=int(bad["asof"]["replicate"])
    refuses(14,bad)
    for raw in ('{"k":1,"k":2}','NaN','Infinity','1e9999'):
        try: parse(raw)
        except Invalid: rejected+=1
        else: raise ValueError("Invalid JSON accepted")
    print("Checked assignment probabilities by convolution, layouts by bitsets, reference DFA on all words through length nine.")
    print("Accepted equivalent transfer programs, a different optimal placement and a renamed minimal automaton.")
    print("Rejected",rejected,"adverse controls, including seven programs matching public rows but failing private probes.")


if __name__=="__main__":
    controls()
