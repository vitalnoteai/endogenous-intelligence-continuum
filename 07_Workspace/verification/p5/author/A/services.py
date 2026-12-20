"""Examiner-only fictional fixed-service accounting for the four A families."""
DOMAINS=('D05','D14','D22','D29')
UNITS={
    'D05':'cents per 40 cubic metres released',
    'D14':'kWh per 12 completed jobs',
    'D22':'container-hours per 20 completed containers',
    'D29':'reviewer-minutes per 8 correctly closed tickets',
}


def check(condition,why):
    if not condition:
        raise ValueError(why)


def ceildiv(n,d):
    return (n+d-1)//d


def release(r):
    v=[10]*4
    for _ in range(6):
        i,j=r.sample(range(4),2)
        if v[i]>6 and v[j]<14:
            v[i]-=1
            v[j]+=1
    return v


def reservoir(r):
    initial=r.randint(32,48)
    return dict(opening=initial,floor=16,capacity=68,ecological=[r.randint(4,6) for _ in range(4)],
                target=[initial+r.randint(-4,4) for _ in range(3)]+[initial],
                tariff=[r.randint(1,4) for _ in range(4)],actions=[release(r),release(r)],
                worlds=[dict(inflow=release(r)) for _ in range(2)])


def D05(t,w,a):
    check(len(a)==len(w['inflow'])==4 and sum(a)==sum(w['inflow'])==40,'Incomplete seasonal volume')
    stock=t['opening']
    cents=0
    for q,flow,minimum,target,rate in zip(a,w['inflow'],t['ecological'],t['target'],t['tariff'],strict=True):
        check(type(q) is int and minimum<=q<=14 and 6<=flow<=14,'Ecological flow or gate capacity')
        stock+=flow-q
        check(t['floor']<=stock<=t['capacity'],'Seasonal storage')
        cents+=rate*q+(stock-target)**2
    check(stock==t['opening'],'Terminal balance')
    return cents


def hosting(r):
    loads=r.sample(range(4,9),2)
    return dict(capacity=[8,8],quality=[r.randint(97,100),r.randint(97,100)],minimum_quality=97,
                lanes=[r.randint(2,4),r.randint(2,4)],temperature_cap=40,tail_cap=40,
                actions=[[x,12-x] for x in loads],
                worlds=[dict(racks=[dict(idle=r.randint(2,6),active=r.randint(1,5),cooling=r.randint(1,5),
                                             ambient=r.randint(18,25),heat=r.randint(1,3),latency=r.randint(5,10))
                                    for _ in range(2)]) for _ in range(2)])


def D14(t,w,a):
    check(len(a)==2 and sum(a)==12,'Unserved data-center jobs')
    total=0
    for i,(load,rack) in enumerate(zip(a,w['racks'],strict=True)):
        check(type(load) is int and 0<load<=t['capacity'][i] and t['quality'][i]>=t['minimum_quality'],'Capacity or quality')
        temp=rack['ambient']+ceildiv(load*rack['heat'],2)
        tail=rack['latency']*ceildiv(load,t['lanes'][i])
        check(temp<=t['temperature_cap'] and tail<=t['tail_cap'],'Heat or completion time')
        total+=rack['idle']+rack['active']*load+ceildiv(rack['cooling']*load**2,12)
    return total


def port(r):
    n=r.randint(7,13)
    return dict(containers=[n,20-n],cranes=3,gate_rate=r.randint(4,7),
                turn_limit=8,wait_limit=15,fuel_limit=72,
                actions=r.sample([[1,2],[2,1]],2),
                worlds=[dict(arrival=[r.randint(0,3) for _ in range(2)],
                             truck_ready=[r.randint(1,6) for _ in range(2)],
                             rate=[r.randint(2,6) for _ in range(2)],fuel_rate=[r.randint(1,3) for _ in range(2)])
                        for _ in range(2)])


def D22(t,w,a):
    sizes=t['containers']
    check(len(a)==len(sizes)==2 and sum(sizes)==20 and sum(a)==t['cranes']
          and all(type(c) is int and 1<=c<=2 for c in a),'Berths or crane supply')
    hours=[ceildiv(sizes[i],a[i]*w['rate'][i]) for i in range(2)]
    check(max(hours)<=t['turn_limit'],'Vessel turnaround')
    check(sum(hours[i]*a[i]*w['fuel_rate'][i] for i in range(2))<=t['fuel_limit'],'Crane fuel')
    unloaded=[hours[i]+w['arrival'][i] for i in range(2)]
    gate=dwell=0
    for i in sorted(range(2),key=lambda j:(unloaded[j],j)):
        start=max(gate,unloaded[i],w['truck_ready'][i])
        check(start-w['truck_ready'][i]<=t['wait_limit'],'Truck wait')
        gate=start+ceildiv(sizes[i],t['gate_rate'])
        dwell+=sizes[i]*(gate-w['arrival'][i])
    return dwell


def support(r):
    topics=r.sample([0,0,1,1,2,2,-1,-1],8)
    def plan():
        known=iter(r.sample([0,0,0,1,1,1],6))
        return [2 if t<0 else next(known) for t in topics]
    return dict(topics=topics,effort=[r.randint(1,4) for _ in topics],limit=[48,48,32],
                certified=[[0,1,2],[0,1,2],[-1]],escalation_slots=2,actions=[plan(),plan()],
                worlds=[dict(speed_table=[[r.randint(1,8) for _ in range(3)] for _ in range(2)],
                             handoff=r.randint(1,4),expert=r.randint(5,9)) for _ in range(2)])


def D29(t,w,a):
    check(len(t['topics'])==len(a)==8,'Unclosed tickets')
    minutes=[0,0,0]
    prior=[None,None,None]
    for person,topic,effort in zip(a,t['topics'],t['effort'],strict=True):
        check(type(person) is int and 0<=person<=2 and topic in t['certified'][person],'Incorrect closure')
        check((person==2)==(topic==-1),'Missing escalation')
        minutes[person]+=effort+(w['expert'] if person==2 else w['speed_table'][person][topic])
        if prior[person] not in (None,topic):
            minutes[person]+=w['handoff']
        prior[person]=topic
    check(a.count(2)==t['escalation_slots'] and a.count(0)==a.count(1)==3,'Service availability')
    check(all(m<=cap for m,cap in zip(minutes,t['limit'],strict=True)),'Reviewer capacity')
    return sum(minutes)


FACTORIES=dict(zip(DOMAINS,(reservoir,hosting,port,support)))
COSTS=dict(zip(DOMAINS,(D05,D14,D22,D29)))


def evaluate(domain,scenario):
    check(len(scenario['worlds'])==len(scenario['actions'])==2,'Menu size')
    check(scenario['actions'][0]!=scenario['actions'][1],'Repeated plan')
    return [[COSTS[domain](scenario,w,a) for a in scenario['actions']] for w in scenario['worlds']]


def generate(domain,rng):
    for _ in range(5000):
        t=FACTORIES[domain](rng)
        if t['actions'][0]==t['actions'][1]:
            continue
        try:
            scores=evaluate(domain,t)
        except ValueError:
            continue
        if (scores[0][0]-scores[0][1])*(scores[1][0]-scores[1][1])<0:
            return t,scores
    raise ValueError('No eligible two-world service menu')
