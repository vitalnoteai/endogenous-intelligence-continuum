"""Reconstruct P7 offline service costs and observation tables independently of learner code."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import author

def require(condition,detail):
    if not condition:
        raise ValueError(detail)

def inrange(value,lo,hi):
    require(type(value) is int and lo<=value<=hi,"Out of bounds")

def constrained(data,bounds):
    for value,(lo,hi) in zip(data,bounds,strict=True):
        inrange(value,lo,hi)

def simulate(f,q,act):
    if f=="D21":
        inrange(q,0,59)
        constrained(act,[(11,27),(0,10),(0,12)])
        period,departure,transfer=act
        while departure<q:
            departure+=period
        return departure-q+transfer
    if f=="D28":
        inrange(q,240,880)
        inrange(len(act),1,4)
        latency=0
        service=q
        for a in act:
            constrained(a,[(8,42),(1,8)])
            speed,lag=a
            service=min(service,speed)
            latency+=lag
        return latency+1+(q-1)//service
    if f=="D06":
        constrained(q,[(12,48),(5,20)])
        inrange(act,50,100)
        length,left=q
        scrap=0
        while left:
            unused=act
            while unused>=length and left:
                unused-=length
                left-=1
            scrap+=unused
        return scrap
    if f=="D22":
        inrange(q,12,40)
        constrained(act,[(0,40),(0,40),(1,4),(1,3),(1,20)])
        t1,t2,n,motion,transfer=act
        available=[max(t1,t2)]*n
        for _ in range(q):
            crane=available.index(min(available))
            available[crane]+=motion
        return max(available)+transfer
    if f=="D23":
        inrange(q,12,32)
        constrained(act,[(4,10),(2,5),(1,18),(1,3)])
        batch,price,bill,extra=act
        units=0
        while units<q:
            units+=batch
            bill+=batch*price
        return bill+(units-q)*extra
    if f=="D14":
        inrange(q,20,60)
        constrained(act,[(4,12),(5,15),(0,30)])
        capacity,rate,energy=act
        while q>0:
            q-=capacity
            energy+=rate
        return energy
    raise ValueError("Unregistered native law")

def inspect(t,role,generation):
    require(set(t)=={"family","group","rows","winners","regret"},"Excess metadata")
    f,g=t["family"],t["group"]
    cols,symbols,profiles,render=author.material(role,generation,f,g)
    require(sorted(cols)==list(range(12)),"Column order")
    for pair in symbols:
        require(len(pair)==len(set(pair))==2,"Aliased categories")
        constrained(pair,[(0,255),(0,255)])
    many=role in ("pilot","held")
    count,multiplicity=(128,24) if many else (16,16)
    require(len(render)==len(t["rows"])==count*multiplicity,"Incorrect row count")
    require(len(profiles)==count,"Incorrect profile count")
    costs=[]
    for q,choice,reference in profiles:
        require(len(choice)==2,"Two actions required")
        a,b=[simulate(f,q,opt) for opt in choice]
        constrained([a,b],[(0,author.CAP[f])]*2)
        require(a!=b and [a,b]==reference,"Unexplained loss")
        costs.append((int(a>b),abs(a-b)))
    counts=[0]*count
    bitsum=[0]*12
    codes={}
    views=set()
    for row,w,gap,(i,bits) in zip(t["rows"],t["winners"],t["regret"],render,strict=True):
        inrange(w,0,1)
        inrange(gap,1,author.CAP[f])
        require((w,gap)==costs[i],"Mismatch with native evaluator")
        require(len(row)==12 and all(type(x) is int for x in row),"Invalid observations")
        recovered=0
        for column,(x,options,k) in enumerate(zip(row,symbols,cols,strict=True)):
            bit=options.index(x)
            recovered+=bit*(2**k)
            bitsum[column]+=bit
        require(recovered==bits and bits not in views,"Row alias")
        views.add(bits)
        require(codes.setdefault(i,bits//32)==bits//32,"Changed profile")
        counts[i]+=1
    require(counts==[multiplicity]*count and len(set(codes.values()))==count,"Inconsistent grouping")
    require(sum(t["winners"])==len(render)//2 and len(set(t["winners"]))==2,"Preference balance")
    require(bitsum==[len(render)//2]*12,"Presentation imbalance")
    return len(render)

def validate(role,generation,batch=None):
    if role=="development":
        families={name:2 for name in author.DEV.values()}
    elif role in author.DEV:
        families={author.DEV[role]:2}
    else:
        families={name:24 if role=="pilot" else 128 for name in author.HELD}
    if batch is None:
        batch=author.development(generation) if role=="development" else author.phase(role,generation)
    expected={(f,i) for f,n in families.items() for i in range(n)}
    require(len(batch)==len(expected) and {(t["family"],t["group"]) for t in batch}==expected,"Task population")
    role_by_family={name:r for r,name in author.DEV.items()}
    totals={f:0 for f in families}
    for t in batch:
        f=t["family"]
        totals[f]+=inspect(t,role_by_family.get(f,role),generation)
    h=hashlib.sha256()
    h.update(b"[")
    for i,t in enumerate(batch):
        if i:
            h.update(b",")
        h.update(json.dumps(t,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
    h.update(b"]\n")
    return dict(role=role,generation=generation,tasks=len(batch),rows_by_family=totals,sha256=h.hexdigest())

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("role",choices=("development","pilot","held",*author.DEV))
    parser.add_argument("generation",type=int)
    args=parser.parse_args()
    print(json.dumps(validate(args.role,args.generation),sort_keys=True))
