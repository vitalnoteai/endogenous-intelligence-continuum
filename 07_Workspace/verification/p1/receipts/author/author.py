"""Private P1 case author. Standard library only. No learned rules or candidate runs."""
import argparse
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import random

SERVICES = {
    'D21': ('track', 'late min/train', 'separation'),
    'D04': ('tank', 'kWh/1000 m3', 'initial'),
    'D17': ('machine', 'late min/part', 'setup'),
}
GROUPS = 12
JUDGE_SHA256 = '7dac876049d6ae26358d8f5c7c592a8147b3435685d8117b4917ba9920670e6e'


def check(test, why):
    if not test:
        raise ValueError(why)


def encode(x):
    return (json.dumps(x, sort_keys=True, allow_nan=False, separators=(',', ':')) + '\n').encode()


def judge_module(file):
    check(hashlib.sha256(file.read_bytes()).hexdigest()==JUDGE_SHA256, 'Public judge changed')
    spec = importlib.util.spec_from_file_location('service1_reference',file)
    judge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(judge)
    return judge


def rail(r, pattern):
    # Release waves separated by short gates and recovery intervals.
    releases = r.choice([
        [[0,0,1,8,14],[0,0,2,9,12]],
        [[0,1,6,6,17],[0,2,7,8,16]],
        [[0,6,12,12,14],[0,5,11,13,13]],
        [[0,3,6,11,15],[0,4,8,13,17]],
    ][pattern])
    lengths = r.sample([2,3,4,5,6,7,8,9,10],5)
    slack = r.sample([0,1,2,4,6,9,12,15,18],5)
    windup = r.randint(0,2)
    loads = []
    for i,(arrival,length) in enumerate(zip(releases,lengths,strict=True)):
        arrival += windup
        due = arrival+length+slack[i]
        loads.append(dict(release=arrival,duration=length,due=due))
    separation = r.choice([1,2,3])
    allowance = r.randint(4,10)
    # A higher yard limit handles the denser final wave without removing the constraint.
    yard = 3 if pattern==2 else r.choice([2,3])
    return dict(jobs=loads, separation=separation, yard=yard,
                horizon=sum(lengths)+4*(separation+2)+allowance+windup)


def water(r, pattern):
    # Alternating, rising, declining and double-crest withdrawals. Prices are nonmonotone.
    block = r.choice([
        [[4,1,4,1,3],[3,1,4,2,4]],
        [[1,1,2,4,4],[1,2,3,3,4]],
        [[4,4,3,2,1],[4,3,2,1,1]],
        [[2,4,1,4,2],[1,4,2,4,1]],
    ][pattern])
    costs = [r.randint(2,5),r.randint(7,10),r.randint(3,6),r.randint(11,15),r.randint(1,4)]
    r.shuffle(costs)
    head = r.choice([1,2,3])
    space = r.randint(5,8)
    initial = r.randint(head+1,head+space-2)
    return dict(initial=initial*100,capacity=(head+space)*100,minimum_head=head,
                demand=[100*x for x in block],rates=costs,flows=[0,100,200,300,400])


def factory(r, pattern):
    # Staggered batch reentry, distinct setup overheads and energy-limited switching.
    batches = [[1,2,1,2,1],[1,2,3,1,2],[1,1,2,3,1],[1,2,2,3,3]][pattern]
    release = r.choice([[0,1,4,9,12],[0,0,6,7,14],[1,4,5,8,10],[2,2,3,10,15]])
    duration = r.sample([2,3,4,5,6,7,8,9,10],5)
    colors = r.sample([1,2,3],3)
    setup = r.randint(1,3)
    jobs = []
    for i,batch in enumerate(batches):
        due = release[i]+duration[i]+r.choice([1,2,5,8,11,13,17])
        jobs.append(dict(release=release[i], duration=duration[i], due=due, batch=colors[batch-1],
                         energy=r.randint(2,10), scrap=r.choice([0,0,1,1,2])))
    allotment = (len(set(batches))-1)*(setup+1)+r.randint(0,setup+1)
    return dict(jobs=jobs,setup=setup,energy_cap=sum(x['energy'] for x in jobs)+allotment+3,
                scrap_cap=sum(x['scrap'] for x in jobs),horizon=sum(duration)+allotment+r.randint(8,15))


def task(r, domain, pattern):
    kind,unit,_ = SERVICES[domain]
    state = {'D21':rail,'D04':water,'D17':factory}[domain](r,pattern)
    if 'jobs' in state:
        for job, label in zip(state['jobs'], r.sample(range(10000,100000),5),strict=True):
            job['id']='j'+str(label)
        r.shuffle(state['jobs'])
    return dict(version='service-1',kind=kind,unit=unit,**state)


def tighten(base):
    t=deepcopy(base)
    if t['kind']=='track':
        t['separation']+=2
    elif t['kind']=='tank':
        t['capacity']-=200
    else:
        t['setup']+=1
        t['energy_cap']-=3
    return t


def obstruct(r, t):
    if t['kind']=='tank':
        t['demand']=r.sample([300,400,500,500,r.choice([400,500,600])],5)
        lower=sum(t['demand'])
        capacity=max(t['flows'])*5
    else:
        lower=sum(j['duration'] for j in t['jobs'])
        capacity=lower-r.randint(1,4)
        t['horizon']=capacity
    check(lower>capacity,'Missing proof')
    return dict(required=lower,available=capacity)


def validate(t, domain, partial=False):
    kind,unit,sensor=SERVICES[domain]
    check((t['version'],t['kind'],t['unit'])==('service-1',kind,unit),'Version or profile')
    check({k for k,v in t.items() if v is None}==({sensor} if partial else set()),'Unknown fields')
    base={'version','kind','unit'}
    if kind=='tank':
        base.update(('initial','capacity','minimum_head','demand','rates','flows'))
        check(len(t['rates'])==len(t['demand'])==5 and t['flows']==[0,100,200,300,400],'Pumping dimensions')
        check(all(type(d) is int and d>0 and d%100==0 for d in t['demand']),'Water volume')
        check(all(type(rate) is int and rate>0 for rate in t['rates']),'Energy rates')
        if not partial:
            check(100*t['minimum_head']<=t['initial']<=t['capacity'],'Initial head')
    else:
        base.update(('jobs','horizon'))
        line={'id','release','duration','due'}
        if kind=='track':
            base.update(('separation','yard'))
        else:
            base.update(('setup','energy_cap','scrap_cap'))
            line.update(('batch','energy','scrap'))
        check(len(t['jobs'])==len({j['id'] for j in t['jobs']})==5,'Five different jobs')
        for job in t['jobs']:
            check(set(job)==line and isinstance(job['id'],str),'Job fields')
            check(all(type(job[k]) is int and job[k]>=0 for k in line-{'id'}),'Job numbers')
            check(job['duration']>0,'Duration')
    check(set(t)==base,'Unexpected task keys')


def independent(r, purpose, domain, pattern, judge):
    for attempt in range(1,201):
        t=task(r,domain,pattern)
        sensor=SERVICES[domain][2]
        if purpose=='impossible':
            bound=obstruct(r,t)
            validate(t,domain)
            ref=judge.reference(t)
            check(ref['feasible']==0 and ref['optimum'] is None,'False obstruction')
            proof=dict(status='infeasible',visits=0,certificate=bound)
            check(judge.grade(t,proof,48,ref)['verdict']=='proved','Rejected certificate')
            return [('impossible',t,None)]
        validate(t,domain)
        ref=judge.reference(t)
        if ref['feasible']<4:
            continue
        if purpose=='pair':
            smaller=tighten(t)
            validate(smaller,domain)
            second=judge.reference(smaller)
            if second['feasible']<4:
                continue
            if second['feasible']>=ref['feasible'] and second['optimum']==ref['optimum']:
                continue
            check(second['optimum']>=ref['optimum'],'Expansion under tighter service')
            return [('base',t,None),('tighter',smaller,None)]
        value=t[sensor]
        check(type(value) is int,'Sensor type')
        t[sensor]=None
        validate(t,domain,True)
        request=dict(status='request',field=sensor,visits=0)
        check(judge.grade(t,request,48,None)['verdict']=='request','Rejected request')
        return [('missing',t,dict(field=sensor,value=value))]
    raise ValueError('No eligible task for group')


def generate(keys,judge):
    records=[]
    seen=set()
    used_seeds=set()
    for domain in SERVICES:
        for group in range(GROUPS):
            for j,purpose in enumerate(('pair','impossible','missing')):
                seed=keys[domain][group][j]
                check(seed not in used_seeds,'Duplicate seed')
                used_seeds.add(seed)
                pattern=(group+j)%4
                for variant,t,m in independent(random.Random(seed),purpose,domain,pattern,judge):
                    check((variant=='missing')==(m is not None),'Measurement leakage')
                    resolved=deepcopy(t)
                    if m:
                        resolved[m['field']]=m['value']
                    fingerprint=encode(resolved)
                    check(fingerprint not in seen,'Repeated complete task')
                    seen.add(fingerprint)
                    records.append(dict(domain=domain,group=group,variant=variant,task=t,measurement=m))
    check(len(records)==GROUPS*len(SERVICES)*4,'Case count')
    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('judge',type=Path)
    parser.add_argument('seeds',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    judge=judge_module(args.judge)
    keys=json.loads(args.seeds.read_bytes())
    data=encode(generate(keys,judge))
    args.output.write_bytes(data)
    print('Validated',len(json.loads(data)),'records',hashlib.sha256(data).hexdigest())


if __name__=='__main__':
    main()
