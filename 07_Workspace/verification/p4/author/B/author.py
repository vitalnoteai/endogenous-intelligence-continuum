"""P4 synthetic transfer author. Uses service-1 equations, never a learner or its predictions."""
from pathlib import Path
from itertools import product
import argparse,hashlib,json,operator,random,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import pilot_contract as contract
import service_judge as judge

DOMAINS=('D21','D04','D17')
REDUCERS={'sum':sum,'min':min,'max':max}
OPS={'abs':lambda x,y:abs(x-y),'mul':operator.mul,'sub':operator.sub,
     'lt':operator.lt,'eq':operator.eq}
ALL=tuple(product(REDUCERS,OPS,range(1,5),range(3),range(3)))
PAIR=tuple(product(range(3),repeat=2))
MOTIFS=(('sum','abs'),('sum','mul'),('sum','lt'),('sum','eq'),
        ('min','abs'),('min','mul'),('min','sub'),
        ('max','abs'),('max','mul'),('max','sub'))


def encode(data):
    return (json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def require(condition,msg):
    if not condition:
        raise ValueError(msg)


def expressions(r):
    reduction,operation=r.choice(MOTIFS)
    hop=r.randint(1,4)
    options=list(PAIR)
    if operation in ('eq','lt') or (operation=='abs' and reduction=='sum'):
        options=[(a,b) for a,b in options if (a==0)==(b==0)]
    elif operation=='mul' and reduction=='min':
        options=[(a,b) for a,b in options if a and b]
    elif reduction!='sum':
        options.remove((0,0))
        # Large source values against the ternary column make the largest
        # signed and absolute difference almost indistinguishable.
        if reduction=='max' and operation in ('abs','sub'):
            options=[(a,b) for a,b in options if b!=0]
    while True:
        pairs=r.sample(options,4)
        if all(len({p[j] for p in pairs[:3]})>1 for j in (0,1)):
            return [(reduction,operation,hop,*p) for p in pairs]


def graph(r,domain,layout,later):
    n=r.randint(11,14) if later else r.randint(7,10)
    nodes=list(range(n))
    r.shuffle(nodes)
    classes=[0,1,2]+[r.randrange(3) for _ in range(n-3)]
    r.shuffle(classes)
    palette=r.sample(range(1,21),r.randint(4,7))
    def value():
        if domain=='D04' and r.random()<.25:
            return r.randint(1,10)
        if domain=='D17' and r.random()<.45:
            return r.choice(palette)
        return r.randint(1,20)
    values=[[k,value(),value()] for k in classes]
    def links():
        # Both link vectors use the same family and are independently generated.
        hubs=r.sample(nodes,2)
        path=[None]*n
        for j,i in enumerate(nodes):
            if later and r.random()<.34:
                # Held-out layouts mix longer paths and return edges.
                dst=nodes[(j+r.choice((-4,-2,2,4)))%n]
            elif r.random()>(.18+.13*layout):
                dst=r.randrange(n)
            elif domain=='D21':
                dst=nodes[(j+r.choice((-1,1,2)))%n]
            elif domain=='D04':
                dst=r.choice(hubs)
            else:
                dst=r.choice(nodes[j%2::2])
            path[i]=dst
        return path
    return {'values':values,'links':[links(),links()]}


def features(g):
    cols=tuple(zip(*g['values']))
    directions=[]
    for successor in g['links']:
        v=tuple(range(len(successor)))
        hops=[None]
        for _ in range(4):
            v=tuple(map(successor.__getitem__,v))
            hops.append(tuple(tuple(map(column.__getitem__,v)) for column in cols))
        directions.append(hops)
    return cols,*directions


def outcome(f,expression):
    reducer,op,h,a,b=expression
    agg,fn=REDUCERS[reducer],OPS[op]
    x=f[0][a]
    left=agg(map(fn,x,f[1][h][b]))
    right=agg(map(fn,x,f[2][h][b]))
    return None if left==right else int(right>left)


def survivors(examples):
    # Keep a rival if it could fit under either fixed tie convention. A strict
    # winner that survives alone also fits uniquely when ties are disallowed.
    pool=dict.fromkeys(ALL,3)
    for item in examples:
        f=features(item['graph'])
        y=item['label']
        narrowed={}
        for key,mode in pool.items():
            z=outcome(f,key)
            if z is None:
                mode &= 1<<y
            elif z!=y:
                continue
            if mode:
                narrowed[key]=mode
        pool=narrowed
        if len(pool)<=1:
            break
    return pool


def labeled(r,domain,layout,expression,desired,later):
    for _ in range(10000):
        g=graph(r,domain,layout,later)
        bit=outcome(features(g),expression)
        if bit is None:
            continue
        if bit!=desired:
            g['links'].reverse()
        return dict(graph=g,label=desired)
    raise RuntimeError('No strict graph label')


def training(r,domain,layout,expression):
    for _ in range(128):
        rows=[]
        for _ in range(2):
            bit=r.getrandbits(1)
            x=labeled(r,domain,layout,expression,bit,False)
            g=x['graph']
            rows += [x,dict(graph=dict(values=g['values'],links=g['links'][::-1]),label=1-bit)]
        for bit in [0,1]*14:
            rows.append(labeled(r,domain,layout,expression,bit,False))
        if set(survivors(rows))=={expression}:
            require(len({encode(i['graph']) for i in rows})==32,'Repeated graph')
            require(all(outcome(features(i['graph']),expression)==i['label'] for i in rows),'Graph label')
            r.shuffle(rows)
            return rows
    raise RuntimeError('Ambiguous training set')


def service_pair(r,domain):
    kind={'D21':'track','D04':'tank','D17':'machine'}[domain]
    common=dict(version='service-1',kind=kind,unit=contract.PROFILES[kind][0])
    while True:
        if domain=='D04':
            demand=[100*r.randint(1,3) for _ in range(5)]
            worlds=[dict(common,minimum_head=2,capacity=900,initial=100*r.randint(4,6),
                         rates=r.sample(range(1,17),5),flows=[0,100,200,300,400],demand=demand) for _ in range(2)]
            plans=[]
            for i,j in r.sample([(a,b) for a in range(5) for b in range(5) if a!=b],2):
                plan=demand[:]
                plan[i]+=100
                plan[j]-=100
                plans.append(plan)
        else:
            ids=['j'+format(x,'012x') for x in r.sample(range(1<<48),5)]
            plans=[r.sample(ids,5) for _ in range(2)]
            if plans[0]==plans[1]:
                continue
            gap=r.randint(1,2)
            duration=[r.randint(3,8) for _ in ids]
            batch=r.sample([1,1,2,2,3],5)
            worlds=[]
            for _ in range(2):
                jobs=[]
                for n,name in enumerate(ids):
                    release=r.randint(0,4)
                    job=dict(id=name,release=release,duration=duration[n],
                             due=release+duration[n]+r.randint(0,24))
                    if domain=='D17':
                        job.update(batch=batch[n],energy=r.randint(2,9),scrap=r.randrange(2))
                    jobs.append(job)
                task=dict(common,jobs=jobs,horizon=sum(duration)+4*gap+4)
                if domain=='D21':
                    task.update(separation=gap,yard=4)
                else:
                    task.update(setup=gap,energy_cap=sum(j['energy'] for j in jobs)+4*gap,
                                scrap_cap=sum(j['scrap'] for j in jobs))
                worlds.append(task)
        for t in worlds:
            contract.task(t)
        margins=[judge.evaluate(t,plans[1])[0]-judge.evaluate(t,plans[0])[0] for t in worlds]
        if margins[0]*margins[1]<0:
            if margins[0]<0:
                worlds.reverse()
            return worlds,plans


def one(domain,group,streams):
    mr,wr,source0,source1,source2,target,test=streams
    expr=expressions(mr)
    layouts=mr.sample(range(4),4)
    tasks=[training(r,domain,layout,e) for r,layout,e in
           zip([source0,source1,source2,target],layouts,expr,strict=True)]
    worlds,plans=service_pair(wr,domain)
    probe=test.getrandbits(1)
    while True:
        labels=[test.getrandbits(1) for _ in range(6)]
        if len(set(labels))==2:
            break
    held=[labeled(test,domain,layouts[-1],expr[-1],bit,True)['graph'] for bit in [probe]+labels]
    require(len({encode(g) for g in held})==7,'Repeated hidden graph')
    row=dict(domain=domain,group=group,worlds=worlds,plans=plans,
             sources=tasks[:3],target=tasks[3],probe=held[0],tests=held[1:])
    key=dict(domain=domain,group=group,probe=probe,tests=labels)
    return row,key


def generate(entropy,count):
    master=random.Random(int(entropy,16))
    inputs=[]
    keys=[]
    seeds=[master.getrandbits(192) for _ in range(len(DOMAINS)*count*7)]
    require(len(set(seeds))==len(seeds),'Repeated random stream')
    feed=iter(seeds)
    for domain in DOMAINS:
        for group in range(count):
            streams=[random.Random(next(feed)) for _ in range(7)]
            row,key=one(domain,group,streams)
            inputs.append(row)
            keys.append(key)
    require(len({encode(w) for row in inputs for w in row['worlds']})==count*6,'Repeated service world')
    all_graphs=[encode(ex['graph']) for row in inputs for task in row['sources']+[row['target']] for ex in task]
    all_graphs.extend(encode(g) for row in inputs for g in [row['probe']]+row['tests'])
    require(len(set(all_graphs))==len(all_graphs),'Graph reused')
    return encode(inputs),encode(keys)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--entropy',type=Path,required=True)
    p.add_argument('--groups',type=int,choices=(32,64),required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    payloads=generate(args.entropy.read_bytes().strip(),args.groups)
    for name,data in zip(('input.json','keys.json'),payloads,strict=True):
        with (args.out/name).open('xb') as f:
            f.write(data)
        print(name,len(data),hashlib.sha256(data).hexdigest())


if __name__=='__main__':
    main()
