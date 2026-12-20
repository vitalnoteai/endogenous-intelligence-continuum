"""P7 offline service acquisition author. Python standard library, no learner dependency."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HOME=Path(__file__).resolve().parent
LOCK=json.loads((HOME/"seed-lock.json").read_bytes())
DEV={"proposal":"D21","validation":"D28","audit":"D06"}
HELD=("D22","D23","D14")
UNITS={"D21":"minutes","D28":"microseconds","D06":"centimetres",
       "D22":"minutes","D23":"cents","D14":"watt-minutes"}
CAP={"D21":38,"D28":142,"D06":2000,"D22":180,"D23":255,"D14":255}

def seed(name):
    path=name+".hex"
    raw=(HOME/"seeds"/path).read_bytes()
    if sha256(raw).hexdigest()!=LOCK[path]:
        raise ValueError("Seed not committed")
    return raw

def stream(raw,tag):
    return Random(int.from_bytes(sha256(raw+tag.encode("ascii")).digest(),"big"))

def inputs(r,f):
    draw=r.randint
    if f=="D21":
        return draw(0,59),[(draw(11,27),draw(0,10),draw(0,12)) for _ in range(2)]
    if f=="D28":
        return draw(240,880),[[(draw(8,42),draw(1,8)) for _ in range(draw(1,4))] for _ in range(2)]
    if f=="D06":
        return (draw(12,48),draw(5,20)),[draw(50,100) for _ in range(2)]
    if f=="D22":
        return draw(12,40),[(draw(0,40),draw(0,40),draw(1,4),draw(1,3),draw(1,20)) for _ in range(2)]
    if f=="D23":
        return draw(12,32),[(draw(4,10),draw(2,5),draw(1,18),draw(1,3)) for _ in range(2)]
    if f=="D14":
        return draw(20,60),[(draw(4,12),draw(5,15),draw(0,30)) for _ in range(2)]
    raise ValueError("Family")

def ceildiv(x,y):
    return (x+y-1)//y

def cost(f,q,option):
    if f=="D21":
        interval,phase,walk=option
        return (phase-q)%interval+walk
    if f=="D28":
        return sum(t for speed,t in option)+ceildiv(q,min(speed for speed,t in option))
    if f=="D06":
        length,count=q
        return option*ceildiv(count,option//length)-length*count
    if f=="D22":
        berth,yard,cranes,duration,travel=option
        return max(berth,yard)+ceildiv(q,cranes)*duration+travel
    if f=="D23":
        carton,price,freight,disposal=option
        quantity=ceildiv(q,carton)*carton
        return freight+quantity*price+(quantity-q)*disposal
    if f=="D14":
        rate,watts,start=option
        return start+watts*ceildiv(q,rate)
    raise ValueError("Family")

def scenarios(r,f,n):
    # Sample actual physical profiles independently, stratifying on the direction of strict preference.
    bins=[[],[]]
    while len(bins[0])+len(bins[1])<n:
        q,choices=inputs(r,f)
        costs=[cost(f,q,opt) for opt in choices]
        w=int(costs[0]>costs[1])
        if costs[0]!=costs[1] and len(bins[w])<n//2:
            bins[w].append((q,choices,costs))
    result=bins[0]+bins[1]
    r.shuffle(result)
    return result

def coordinates(role):
    token=seed("pilot" if role=="pilot" else "layout")
    return stream(token,"field-order").sample(range(12),12)

def paired(r,width,count):
    # Select uniformly among complementary pairs, so every displayed column is marginally balanced.
    return [value for small in r.sample(range(1<<(width-1)),count//2)
                  for value in (small,small^((1<<width)-1))]

def material(role,generation,family,group):
    if role not in ("pilot","held",*DEV) or type(generation) is not int:
        raise ValueError("Role")
    if role=="pilot" and generation!=0 or role!="pilot" and not 1<=generation<=6:
        raise ValueError("Generation")
    if family not in (HELD if role in ("pilot","held") else (DEV[role],)):
        raise ValueError("Service")
    if type(group) is not int or not 0<=group<dict(pilot=24,held=128).get(role,2):
        raise ValueError("Task")
    token=seed("pilot" if role=="pilot" else role+"-"+str(generation))
    prefix=family+"/"+str(group)+"/"
    n,views=(16,16) if role in DEV else (128,24)
    fields=coordinates(role)
    profiles=scenarios(stream(token,prefix+"service"),family,n)
    context=paired(stream(token,prefix+"accounts"),7,n)
    display=stream(token,prefix+"presentation")
    symbols=[display.sample(range(256),2) for _ in range(12)]
    combos=stream(token,prefix+"variants")
    tokens=[(i,context[i]<<5|code) for i in range(n) for code in paired(combos,5,views)]
    stream(token,prefix+"shuffle").shuffle(tokens)
    return fields,symbols,profiles,tokens

def task(role,generation,family,group):
    fields,symbols,profiles,tokens=material(role,generation,family,group)
    left=[int(chain[2][0]>chain[2][1]) for chain in profiles]
    gap=[abs(chain[2][0]-chain[2][1]) for chain in profiles]
    terms=list(zip(fields,symbols))
    rows=[[pair[(bits>>bit)&1] for bit,pair in terms] for i,bits in tokens]
    return dict(family=family,group=group,rows=rows,
                winners=[left[i] for i,bits in tokens],regret=[gap[i] for i,bits in tokens])

def phase(role,generation):
    if role in DEV:
        return [task(role,generation,DEV[role],i) for i in range(2)]
    if role not in ("pilot","held"):
        raise ValueError("Role")
    cases=[(f,i) for f in HELD for i in range(24 if role=="pilot" else 128)]
    token=seed("pilot" if role=="pilot" else "held-"+str(generation))
    stream(token,"anonymous-order").shuffle(cases)
    return [task(role,generation,f,i) for f,i in cases]

def development(generation):
    return [t for role in DEV for t in phase(role,generation)]

def pilot():
    return phase("pilot",0)

def held(generation):
    return phase("held",generation)
