"""P8 synthetic service author. Only the trusted examiner loads this module."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from random import Random

HOME=Path(__file__).resolve().parent
SEEDS=json.loads((HOME/"seed-lock.json").read_bytes())
FAMILIES=tuple(f"D{i:02d}" for i in range(1,31))
UNITS=dict(zip(FAMILIES,(
    "accepted requirements","mean class p99 ms","cents/MWh","kWh/1000 m3","cents/m3",
    "kg CO2e/m3","hours/episode","mean district tail minutes","lead minutes/delayed report",
    "cents/order","misses/booking","minutes/route","cents/MWh","kWh/job","percent",
    "hours/good wafer","late minutes/part","kg/crew-day","delay minutes/flight",
    "passenger-minutes/trip","late minutes/train","hours/container","cents/delivered unit",
    "kWh/m3","cents/hectare","metres/transect","resident-hours","mean district p99 ms",
    "review minutes/closure","basis points"),strict=True))

def demand(ok,msg):
    if not ok:
        raise ValueError(msg)

def C(x,y):
    return -(-x//y)

def source(choice):
    limit,add,keep=choice
    demand(all(type(k) is int for k in choice) and 0<=add<=10 and keep in (0,1) and 1<=limit<=100,
           "Only bounded patch parameters are supported")
    return (f"def quote(q):\n    return min({limit}, max(0, (q + {add}) // 12))\n\n"
            f"def recover(x):\n    return {'x' if keep else '0'}\n")

@lru_cache(maxsize=512)
def module(choice):
    scope={"__builtins__":{"min":min,"max":max}}
    exec(compile(source(choice),"<fictional stock quote>","exec"),scope)
    return scope["quote"],scope["recover"]

def forecast(q,o):
    # Never fetch q[2], the actual outcome.
    older,recent=q[0],q[1]
    slope,shift,width=o
    point=[b+slope*(b-a)+shift for a,b in zip(older,recent,strict=True)]
    return point,[[h-r,h+r] for h,r in zip(point,width,strict=True)]

def measure(f,q,o,private=False):
    if f=="D01":
        cap,offset,k,saved=q
        quote,recover=module(tuple(o))
        loss=sum(quote(x)!=min(cap,max(0,(x+offset)//12)) for x in range(12*k,12*k+24))
        recovered=recover(json.loads(json.dumps({"balance":saved}))["balance"])
        ok=(loss<=12 and quote(int(private))==0 and quote(12*(cap+1+int(private)))==cap and recovered==saved)
    elif f=="D02":
        load,floor,bound,limit=q
        workers,batch,ms,start,quality,power=o
        loss=start+ms*C(C(99*load,100),workers*batch)
        ok=quality>=floor and workers*power*ms*C(load,workers*batch)<=bound*load and loss<=limit
    elif f=="D03":
        load,reserve,floor=q
        local,cap,inter,lp,ip,drop=o
        bought=load-local
        loss=local*lp+bought*ip
        ok=0<=local<=cap and 0<=bought<=inter and cap-local>=reserve and 1000-drop*bought>=floor
    elif f=="D04":
        tank,d0,d1,minimum,floor,cap=q
        p0,p1,c0,c1=o
        ok=True
        for a,b in ((p0,d0),(p1,d1)):
            tank+=a
            ok=ok and 2*tank-b>=floor
            tank-=b
            ok=ok and 0<=tank<=cap
        ok=ok and tank>=minimum
        loss=p0*c0+p1*c1
    elif f=="D05":
        tank,i0,i1,goal,tail,minimum,cap=q
        first,evap,c0,c1=o
        second=goal-first
        t0=tank+i0-first-evap
        t1=t0+i1-second-evap
        ok=min(first,second)>=minimum and 0<=t0<=cap and tail<=t1<=cap
        loss=first*c0+second*c1
    elif f=="D06":
        strength,durability,budget,supply=q
        x,y,z=o
        loss=9*x+2*y+5*z
        ok=2*x+y+3*z>=strength and x+2*y+z>=durability and 4*x+y+5*z<=budget and x<=supply
    elif f=="D07":
        arrivals,durations,end,limit=q
        order,t=o
        waits=[]
        for i in order:
            start=max(t,arrivals[i])
            waits.append(start-arrivals[i])
            t=start+durations[i]
        loss=sum(waits)
        ok=max(waits)<=limit and t<=end
    elif f=="D08":
        cls,calls,base,limit,cap=q
        crews,cycle,position,shift=o
        loss=base+position+(C(calls,crews)-1)*cycle
        ok=crews>=1 and loss<=limit and crews*max(0,loss+cycle-shift)<=cap
    elif f=="D09":
        release,due,late,window,staff=q
        order,minutes=o
        clock=0
        lead=[]
        for i in order:
            clock=max(clock,release[i])+minutes
            if late[i]:
                lead.append(max(0,due[i]-clock))
        loss=2*window-sum(lead)
        ok=clock<=staff and min(lead)>=1
    elif f=="D10":
        item,initial,d0,d1,minimum,capacity,cap=q
        code,a,b,rate=o
        u=initial+a-d0
        v=u+b-d1
        loss=rate*(max(0,u)+max(0,v))
        ok=code==item and minimum<=u<=capacity and minimum<=v<=capacity and v-minimum<=cap
    elif f=="D11":
        preferred,tolerance,limit,daily=q
        slot,rem=o
        burden=[abs(a-b) for a,b in zip(slot,preferred)]
        lost=[int(v>t+r) for v,t,r in zip(burden,tolerance,rem)]
        loss=sum(lost)
        ok=(len(set(slot))==4 and 0<=min(slot)<=max(slot)<=11 and sum(rem)<=daily
            and max(burden)<=limit and sum(lost[:2])<=1 and sum(lost[2:])<=1)
    elif f=="D12":
        ready,l1,l2,end,reserve=q
        pick,connection,transfer,spare=o
        loss=connection+l2-ready
        ok=pick>=ready and pick+l1+transfer<=connection and connection+l2<=end and spare>=reserve
    elif f=="D13":
        east,west,line,c0,c1,reserve=q
        x,p0,p1,ramp=o
        a=east+x+int(x>0)
        b=west-x
        loss=a*p0+b*p1+ramp*x*x
        ok=0<=x<=line and 0<=a<=c0 and 0<=b<=c1 and c0+c1-a-b>=reserve
    elif f=="D14":
        work,deadline,temp,floor=q
        rack,speed,power,cooling,quality=o
        time=[C(sum(item for item,idx in zip(work,rack) if idx==j),speed[j]) for j in range(2)]
        loss=sum(x*y for x,y in zip(time,power))+cooling*max(time)
        ok=20+2*max(time)-cooling<=temp and max(time)<=deadline and quality>=floor
    elif f=="D15":
        initial,required,capacity,bound=q
        charge,pct,heat,wear=o
        peak=initial+charge*pct//100
        loss=charge
        ok=peak<=capacity and peak-required-heat>=initial and wear*(charge+required)<=bound
    elif f=="D16":
        accepted,wip,bound,end=q
        rejects,batch,setup,cycle,energy=o
        total=accepted+rejects
        loss=setup+C(total,batch)*cycle
        ok=10*accepted>=9*total and batch<=wip and loss<=end and energy*total<=bound
    elif f=="D17":
        duration,due,kind,close,limit=q
        order,machine,setup,scrap=o
        clocks=[0,0]
        previous=[None,None]
        loss=0
        for i in order:
            j=machine[i]
            if previous[j] is not None and previous[j]!=kind[i]:
                clocks[j]+=setup
            previous[j]=kind[i]
            clocks[j]+=duration[i]+j
            loss+=max(0,clocks[j]-due[i])
        ok=max(clocks)<=close and clocks[0]+2*clocks[1]<=limit and scrap<=1
    elif f=="D18":
        crew,per,initial,reserve,purity,limit=q
        supply,recovery,quality,energy=o
        loss=supply
        ok=initial+supply+recovery-crew*per>=reserve and quality>=purity and recovery*energy<=limit
    elif f=="D19":
        arrivals,requirements,departure,shift=q
        order,crews,inspection=o
        clocks=[0]*crews
        loss=0
        for i in order:
            j=clocks.index(min(clocks))
            clocks[j]=max(clocks[j],arrivals[i])+requirements[i]+inspection
            loss+=max(0,clocks[j]-departure[i])
        ok=1<=crews<=2 and inspection>=1 and max(clocks)<=shift
    elif f=="D20":
        riders,available,priority,spill,budget=q
        first,gap,seats,grams=o
        extra=max(0,riders[0]-seats)
        loss=riders[0]*(first-available[0])+extra*gap+riders[1]*(first+gap-available[1])
        ok=(first>=available[0] and first+gap>=available[1] and extra<=spill and extra+riders[1]<=seats
            and first+int(extra>0)*gap-available[0]<=priority and 2*grams<=budget)
    elif f=="D21":
        ready,run,due,gap,yard=q
        dep=o[0]
        order=sorted(range(3),key=dep.__getitem__)
        loss=sum(max(0,a+b-c) for a,b,c in zip(dep,run,due))
        ok=(all(a>=b for a,b in zip(dep,ready)) and
            all(dep[i]+run[i]+gap<=dep[j] for i,j in zip(order,order[1:])) and
            max(sum(a<=t<b for a,b in zip(ready,dep)) for t in ready)<=yard)
    elif f=="D22":
        arrival,boxes,turn,truck_limit,fuel_cap=q
        berth,cranes,cycle,trucks,fuel=o
        done=berth+C(boxes,cranes)*cycle
        loss=sum(berth+(1+i//cranes)*cycle+trucks-arrival for i in range(boxes))
        ok=berth>=arrival and 1<=cranes<=4 and done-arrival<=turn and trucks<=truck_limit and fuel*cranes*(done-berth)<=fuel_cap
    elif f=="D23":
        start,a,b,reserve,due=q
        amount,ship,lead,price,tax=o
        loss=amount*price+tax+C(amount,5)*lead
        ok=start-a>=reserve and start-a+amount-b>=reserve and ship+lead<=due
    elif f=="D24":
        volume,load,limit,storage,cap,recovery=q
        air,rate,buffer,cost=o
        loss=air*rate
        ok=max(0,load-2*air-buffer)<=limit and storage+buffer<=cap and cost*buffer<=recovery
    elif f=="D25":
        base,price,cap,floor,soil,tail=q
        water,cover,expense=o
        harvest=base+2*min(water,8)+cover
        loss=2000-(harvest*price-expense)
        ok=water<=cap and 10+cover-max(0,water-8)>=floor and max(0,water-cover-5)<=2 and soil+cover-water//2>=tail
    elif f=="D26":
        point,intervals=forecast(q,o)
        heights=q[2]
        loss=q[3]*sum(abs(a-b) for a,b in zip(point,heights))
        ok=(len(point)==len(heights)==8 and min(point)>0 and 1<=min(o[2])<=max(o[2])<=3
             and sum(o[2])<=24 and sum(a<=h<=b for (a,b),h in zip(intervals,heights))==6)
    elif f=="D27":
        people,repair,limit,stock,reserve,fair=q
        order,kits,t=o
        finished=[0]*3
        for i in order:
            t+=max(1,repair[i]-kits[i])
            finished[i]=t
        loss=sum(a*b for a,b in zip(people,finished))
        ok=t<=limit and stock-sum(kits)>=reserve and t-min(finished)<=fair
    elif f=="D28":
        cls,n,limit,jitter,reserve,cap=q
        bandwidth,cache,base,power=o
        loss=base+C(max(0,C(99*n,100)-cache),bandwidth)
        ok=(10-bandwidth>=reserve and 1<=cache<=n and C(n-cache,bandwidth)<=jitter and loss<=limit
            and bandwidth*power+cache<=cap)
    elif f=="D29":
        routine,unknown,workload,cap=q
        short,minutes,escalate,staff=o
        loss=short+(routine-short)*minutes+2*escalate
        ok=0<=short<=routine and escalate==unknown and loss<=cap and staff*workload>=loss
    elif f=="D30":
        due,receipts,initial,reserve,cutoff=q
        order,advance,rate=o
        balance=initial+advance
        ok=order.index(0)<=cutoff
        for t,i in enumerate(order):
            balance+=receipts[t]-due[i]
            ok=ok and balance>=reserve
        ok=ok and balance-advance>=reserve
        loss=advance*rate
    else:
        raise ValueError("Unknown profile")
    demand(type(loss) is int and loss>=0,"Invalid reading")
    return [loss,int(not ok)]

def request(r,f,i,z):
    d=r.randint
    vec=lambda n,a,b:[d(a,b) for j in range(n)]
    if f=="D01": return [d(10,18),d(2,8),d(1,2),d(1,99)]
    if f=="D02": return [d(46,74)+5*z,7,12,105]
    if f=="D03": return [d(14,24)+z,d(2,4),955]
    if f=="D04": return [d(9,13),d(8,11)+z,d(7,11),8,20,25]
    if f=="D05": return [d(18,24),d(11,15),d(9,16),d(18,23),10,d(4,6),35]
    if f=="D06": return [d(50,65),d(45,60),150,d(20,26)]
    if f=="D07": return [vec(3,0,9),vec(3,2,5),21,11]
    if f=="D08": return [i%2,d(6,12),d(2,5),14+5*(i%2),12]
    if f=="D09": return [vec(4,0,5),vec(4,11,19),r.sample([0,0,1,1],4),22,18]
    if f=="D10": return [d(100,999),d(6,10),d(5,9),d(5,9),3,20,10]
    if f=="D11": return [r.sample(range(12),4),vec(4,0,2),3,d(2,3)]
    if f=="D12": return [d(0,8),d(5,10),d(6,9),40,2]
    if f=="D13": return [d(8,15),d(10,17),d(4,8),23,16,5]
    if f=="D14": return [vec(3,9,20),9,34,7]
    if f=="D15": return [d(12,18),d(8,14),40,85]
    if f=="D16": return [d(18,28),8,140,65]
    if f=="D17": return [vec(4,2,6),vec(4,4,10),vec(4,0,2),18,40]
    if f=="D18": return [d(2,5),d(15,22),d(8,18),5,7,120]
    if f=="D19": return [vec(3,0,7),vec(3,3,6),vec(3,6,13),22]
    if f=="D20": return [vec(2,7,13),[d(0,2),d(2,4)],11,4,50]
    if f=="D21": return [[d(0,3),d(4,7),d(8,11)],vec(3,2,5),[d(4,8),d(8,13),d(12,17)],d(1,2),2]
    if f=="D22": return [d(0,12),d(8,20),26,8,145]
    if f=="D23":
        a=d(5,12)
        return [a+d(3,7),a,d(9,17),3,11]
    if f=="D24": return [d(40,90),d(15,25),d(3,7),d(3,8),14,22]
    if f=="D25": return [d(12,20),d(12,35),d(8,12),10,d(7,11),6]
    if f=="D27": return [vec(3,30,130),vec(3,5,9),21,d(9,13),2,13]
    if f=="D28": return [i%2,d(30,65),17+4*(i%2),13,2,65]
    if f=="D29": return [d(8,20),d(1,4),d(16,24),68]
    if f=="D30":
        due=vec(3,10,30)
        total=sum(due)
        left=d(1,total//4)
        middle=d(1,total//4)
        return [due,[left,middle,total-left-middle],d(8,16),5,d(0,1)]
    raise ValueError("Unknown demand")

def option(r,f,q):
    d=r.randint
    order=lambda n:r.sample(range(n),n)
    vec=lambda n,a,b:[d(a,b) for j in range(n)]
    if f=="D02": return [d(1,5),d(3,9),d(3,10),d(8,26),d(6,10),d(2,8)]
    if f=="D03": return [d(2,q[0]),d(13,27),d(6,19),d(3,8),d(5,12),d(2,6)]
    if f=="D04": return [d(4,16),d(5,14),d(3,9),d(3,9)]
    if f=="D05": return [d(1,q[3]-1),d(0,5),d(2,8),d(3,10)]
    if f=="D06": return [d(10,29),d(8,23),d(1,8)]
    if f=="D07": return [order(3),d(0,12)]
    if f=="D08": return [d(1,5),d(2,6),d(0,6),d(7,18)]
    if f=="D09": return [order(4),d(1,7)]
    if f=="D10": return [q[0]+int(d(0,8)==0),d(1,10),d(2,11),d(2,9)]
    if f=="D11":
        slots=[max(0,min(11,a+d(-2,2))) for a in q[0]]
        return [slots,vec(4,0,1)]
    if f=="D12": return [q[0]+d(0,6),q[0]+q[1]+d(1,20),d(1,5),d(1,5)]
    if f=="D13": return [d(0,min(10,q[1])),d(2,7),d(3,9),d(0,3)]
    if f=="D14": return [vec(3,0,1),vec(2,3,9),vec(2,4,12),d(1,6),d(6,10)]
    if f=="D15": return [d(q[1],q[1]+13),d(75,99),d(1,4),d(1,3)]
    if f=="D16": return [d(0,4),d(3,10),d(2,10),d(3,8),d(2,6)]
    if f=="D17": return [order(4),vec(4,0,1),d(1,4),d(0,2)]
    if f=="D18": return [d(1,10+q[0]*q[1]),d(6,48),d(6,10),d(1,4)]
    if f=="D19": return [order(3),d(1,3),d(1,3)]
    if f=="D20": return [d(4,9),d(2,7),d(8,18),d(10,30)]
    if f=="D21":
        dep=[q[0][0]+d(0,5)]
        for j in (1,2):
            dep.append(max(q[0][j],dep[-1]+q[1][j-1]+q[3]+d(-2,5)))
        return [dep]
    if f=="D22": return [q[0]+d(0,10),d(1,5),d(1,5),d(1,10),d(1,5)]
    if f=="D23": return [d(q[2]-4,q[2]+7),d(0,7),d(1,9),d(4,15),d(2,20)]
    if f=="D24": return [d(4,14),d(2,8),d(0,9),d(1,6)]
    if f=="D25": return [d(1,13),d(0,5),d(15,150)]
    if f=="D27": return [order(3),vec(3,0,5),d(0,5)]
    if f=="D28": return [d(2,10),d(2,22),d(1,8),d(2,9)]
    if f=="D29": return [d(0,q[0]),d(2,6),q[1]+int(d(0,5)==0),d(1,4)]
    if f=="D30": return [order(3),d(1,50),d(1,9)]
    raise ValueError("Unknown option")

def landscape(r,delta,metres,shock):
    order=r.sample([-3,-2,-1,1,2,3,0,0],8)
    recent=[r.randint(17,34) for _ in order]
    old=[x-y for x,y in zip(recent,order)]
    extremes=iter([shock,-shock])
    actual=[x+(delta[d] if d else next(extremes)) for x,d in zip(recent,order)]
    return [old,recent,actual,metres]

def choose(r,base,pool,m,anchor=None):
    # All options are simulated. Vary feasibility, then randomize the finite menu.
    bad_count=r.randint(1,2) if m==8 else 1
    good,bad=[],[]
    used=set()
    for o in pool:
        if o in good or o in bad:
            continue
        loss,invalid=base(o)
        bucket=bad if invalid else good
        if len(bucket)<m:
            bucket.append(o)
            used.add((loss,invalid))
        if len(good)>=m-bad_count and len(bad)>=bad_count and (m==2 or len(used)>=3):
            break
    if len(good)<m-bad_count or len(bad)<bad_count:
        return None
    if anchor is not None:
        good=[anchor]+[o for o in good if o!=anchor]
    if m>=4 and len({base(o)[0] for o in good})<2:
        return None
    return good[:m-bad_count]+bad[:bad_count]

def make_block(r,hidden,f,i,z,pins,preferred):
    m=1<<len(pins)
    for _ in range(150):
        extra={}
        anchor=None
        if f=="D26":
            theta=r.randint(0,2)
            delta={j:theta*j+r.randint(-1,1) for j in (-3,-2,-1,1,2,3)}
            metres=r.choice([2,5,10,20])
            q=landscape(r,delta,metres,r.randint(6,9))
            extra["exam"]=landscape(hidden,delta,metres,hidden.randint(10,14))
            pool=[[t,b,[u]*8] for t in range(3) for b in range(-2,3) for u in range(1,4)]
            r.shuffle(pool)
        elif f=="D01":
            q=request(r,f,i,z)
            cap,offset=q[:2]
            extra["exam"]=[cap,offset,hidden.randint(5,6),hidden.randint(100,999)]
            pool=[[cap,a,1] for a in range(11)]+[[cap+1,a,1] for a in range(11)]+[[cap,a,0] for a in range(11)]
            r.shuffle(pool)
            anchor=[cap,offset,1]
        else:
            q=request(r,f,i,z)
            pool=(option(r,f,q) for _ in range(100))
        outcomes=choose(r,lambda o:measure(f,q,o),pool,m,anchor)
        if outcomes is None:
            continue
        r.shuffle(outcomes)
        if anchor is not None:
            j=outcomes.index(anchor)
            k=where(preferred,pins)
            outcomes[j],outcomes[k]=outcomes[k],outcomes[j]
        seen=[measure(f,q,o) for o in outcomes]
        if not all(any(seen[j]!=seen[j^bit] for j in range(m)) for bit in [1<<k for k in range(len(pins))]):
            continue
        return dict(name="m"+format(r.getrandbits(96),"024x"),pins=pins,request=q,options=outcomes,**extra)
    raise ValueError("No qualified menu for "+f)

def where(action,pins):
    return sum(((action>>bit)&1)<<j for j,bit in enumerate(pins))

@lru_cache(maxsize=256)
def project(pins):
    return [where(a,pins) for a in range(64)]

def artifact(task,action):
    demand(type(action) is int and 0<=action<64,"Unknown action")
    plans=[]
    for block in task["blocks"]:
        j=where(action,block["pins"])
        o=block["options"][j]
        item=dict(name=block["name"],index=j,choice=o)
        if task["family"]=="D01":
            item["source"]=source(o)
        if task["family"]=="D26":
            item["point"],item["intervals"]=forecast(block["exam"],o)
        plans.append(item)
    return dict(action=action,plans=plans)

def evaluate(task,action,private=False):
    demand(type(action) is int and 0<=action<64,"Unknown action")
    f=task["family"]
    result=[]
    for b in task["blocks"]:
        q=b["exam"] if private and f in ("D01","D26") else b["request"]
        result.append(measure(f,q,b["options"][where(action,b["pins"])],private))
    return result

def reading(task,action):
    return evaluate(task,action)

def private_reading(task,action):
    return evaluate(task,action,True)

def table(task,private=False):
    f=task["family"]
    columns=[]
    for b in task["blocks"]:
        q=b["exam"] if private and f in ("D01","D26") else b["request"]
        values=[measure(f,q,o,private) for o in b["options"]]
        columns.append([values[j] for j in project(tuple(b["pins"]))])
    return [list(row) for row in zip(*columns,strict=True)]

def private_table(task):
    return table(task,True)

def native(task,action):
    f=task["family"]
    blocks=task["blocks"]
    scores=private_reading(task,action)
    total=sum(x for x,v in scores)
    violations=sum(v for x,v in scores)
    numerator=total
    def S(j): return sum(b["request"][j] for b in blocks)
    classes=[]
    if f=="D01": numerator,denom=144-total,1
    elif f=="D03": denom=S(0)
    elif f=="D04": denom=S(1)+S(2)
    elif f=="D05": denom=S(3)
    elif f=="D09": numerator,denom=2*S(3)-total,12
    elif f=="D13": denom=S(0)+S(1)
    elif f=="D15": numerator,denom=100*S(1),total
    elif f=="D16": denom=60*S(0)
    elif f=="D18": denom=100*S(0)
    elif f=="D20": denom=sum(sum(b["request"][0]) for b in blocks)
    elif f=="D22": denom=60*S(1)
    elif f=="D23": denom=S(1)+S(2)
    elif f=="D24": denom=1000*S(0)
    elif f=="D25": numerator,denom=12000-total,6
    elif f=="D29": denom=S(0)
    elif f=="D30": denom=sum(sum(b["request"][0]) for b in blocks)
    else:
        denom={"D02":6,"D06":60,"D07":1080,"D08":6,"D10":12,"D11":24,"D12":6,
               "D14":18000,"D17":24,"D19":18,"D21":18,"D26":48,"D27":1,"D28":6}[f]
    if f in ("D08","D28"):
        classes=[dict(class_id=i,numerator=sum(scores[j][0] for j in range(i,6,2)),denominator=3) for i in (0,1)]
    return dict(loss=total,violations=violations,unit=UNITS[f],numerator=numerator,denominator=denom,classes=classes)

def entropy(name):
    path=HOME/"seeds"/(name+".hex")
    raw=path.read_bytes()
    demand(hashlib.sha256(raw).hexdigest()==SEEDS[path.name],"Bad entropy commitment")
    return raw

def stream(seed,label):
    return Random(int.from_bytes(hashlib.sha256(seed+label.encode("ascii")).digest(),"big"))

def topology(seed,f,site):
    r=stream(seed,f+"/site/"+str(site))
    while True:
        widths=list(r.choice(((1,2,2,2,3,3),(2,2,2,2,3,3),(2,2,2,3,3,3),(1,2,2,3,3,3))))
        r.shuffle(widths)
        pins=[r.sample(range(6),width) for width in widths]
        if len({tuple(sorted(p)) for p in pins})==6 and len({v for p in pins for v in p})==6:
            return pins

def eligible(t):
    vals=table(t)
    choices=[sum(v[0] for v in row) for row in vals if all(v[1]==0 for v in row)]
    return (2<=len(choices)<64 and len(set(choices))>=2 and
            (t["family"]!="D01" or min(choices)==0))

def generate(raw,g,role,f,i,site,wiring):
    tag=f"{role}/{g}/{f}/{site}/{i}/"
    r=stream(raw,tag+"history")
    hidden=stream(raw,tag+"assessment")
    cluster="shared" if f in ("D02","D03","D04") else f
    z=stream(raw,f"{role}/{g}/{cluster}/{site}/{i}/regime").randrange(3)
    pins=topology(wiring,f,site)
    for attempt in range(100):
        preferred=r.randrange(64)
        blocks=[make_block(r,hidden,f,j,z,p,preferred) for j,p in enumerate(pins)]
        t=dict(family=f,group=i,site=site,blocks=blocks)
        if eligible(t):
            return t
    raise ValueError("No qualified service lineage for "+f)

def family_tasks(f,g,role,planning=False):
    demand(f in FAMILIES and type(g) is int and 1<=g<=3,"Invalid job")
    demand(role in ("held","proposal","selection","audit"),"Unknown role")
    raw=entropy("pilot" if planning else role+"-"+str(g))
    wiring=entropy("pilot-layout" if planning else "layout")
    if role=="held":
        for i in range(16 if planning else 128):
            for site in range(3):
                yield generate(raw,g,role,f,i,site,wiring)
    else:
        site=stream(wiring,f+"/order").sample(range(3),3)[g-1]
        first={"proposal":0,"selection":2,"audit":4}[role]
        for i in (first,first+1):
            yield generate(raw,g,role,f,i,site,wiring)

def batch(g,planning,roles):
    tasks=[t for f in FAMILIES for role in roles for t in family_tasks(f,g,role,planning)]
    seed=entropy("pilot" if planning else roles[0]+"-"+str(g))
    stream(seed,"batch/"+str(g)+"/"+roles[0]).shuffle(tasks)
    return tasks

def development(g):
    return batch(g,False,("proposal","selection","audit"))

def held(g):
    return batch(g,False,("held",))

def pilot_development(g):
    return batch(g,True,("proposal","selection","audit"))

def pilot():
    return batch(1,True,("held",))


def starter(task):
    """Return the six independently replaceable Python modules of a D01 stock quoting project."""
    demand(task["family"]=="D01","Starter available only for engineering tasks")
    return {b["name"]+".py":source([b["request"][0],0,1]) for b in task["blocks"]}

def patched_project(task,action):
    """Apply the parameterized edit, preserving each original module path."""
    files=starter(task)
    for plan in artifact(task,action)["plans"]:
        files[plan["name"]+".py"]=plan["source"]
    return files
