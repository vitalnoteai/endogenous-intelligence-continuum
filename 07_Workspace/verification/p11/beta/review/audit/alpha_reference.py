"""Beta's independent reference for Alpha's public assignments, before seeing the answer key."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations, combinations
from pathlib import Path
import argparse
import hashlib
import json

ALPHA = 'c3154a52dd45902b7c031dd4c8172742e0fd2910acee06eaa71c5b50c8f61bcd'


def lineage(i,row):
    f=[
        lambda measured,bg,t: max(measured-bg*t,0),
        lambda width,edge,item,gap: max(0,(width-2*edge+gap)//(item+gap)),
        lambda t0,t1,c,r: max(t0,t1)-((-c)//r),
        lambda y,w,x: y*w+(x if y%2==0 else w-1-x),
        lambda a,p: max(3*(a-p),p-a),
        lambda pos,s,o,n: (pos+2*o if s<0 else pos-o)%n,
        lambda a,b,c,d,r: max(0,min(b,d)-max(a,c)+2-r),
    ]
    return f[i](*row)


def frac(v):
    return [v.numerator,v.denominator]


def print_trial(data):
    rows=data['runs']
    def evaluate(sample):
        T=sum(w*(y-x) for x,y,w in sample)
        mean=Fraction(T,sum(r[-1] for r in sample))
        ways=Counter({0:1})
        for x,y,w in sample:
            nxt=Counter()
            for a,n in ways.items():
                for b in [-1,+1]:
                    nxt[a+b*w*(y-x)] += n
            ways=nxt
        extreme=sum(n for t,n in ways.items() if abs(t)>=abs(T))
        return T,mean,extreme,Fraction(extreme,sum(ways.values()))
    T,m,k,p=evaluate(rows)
    stable=[]
    for i in range(len(rows)):
        _,r,_,u=evaluate(rows[:i]+rows[i+1:])
        if r>0 and u<=Fraction(1,20):
            stable.append(i+1)
    return dict(T=T,mean=frac(m),extreme=k,p=frac(p),stable=stable)


def layouts(data):
    W=data['W']
    plates=data['plates']
    names=list(plates)
    for H in range(data['height_range'][0],data['height_range'][1]+1):
        occupied=sum(1<<(y*W+x) for x,y in data['pins'])
        allowed=[]
        for name in names:
            places=[]
            for w,h in sorted(set(permutations(plates[name]))):
                for x,y in product(range(W-w+1),range(H-h+1)):
                    mask=sum(((1<<w)-1)<<(j*W+x) for j in range(y,y+h))
                    if not (mask & occupied):
                        places.append((mask,w*h*(2*x+w-W),[x,y,w,h]))
            allowed.append(places)
        def pairs(left,right):
            return [(l|r,b+c,u,v) for l,b,u in left for r,c,v in right if not (l&r)]
        left=pairs(*allowed[:2])
        right=pairs(*allowed[2:])
        keep=[]
        best=10**9
        for ml,bl,a,b in left:
            for mr,br,c,d in right:
                if mr & ml or abs(bl+br)>best:
                    continue
                if abs(bl+br)<best:
                    best=abs(bl+br)
                    keep=[]
                keep.append(dict(zip(names,(a,b,c,d))))
        if keep:
            return dict(layouts=keep,imbalance=best,H=H,ties=len(keep))
    raise ValueError('no placement')


def schedule(data):
    jobs=data['jobs']
    feasible=[]
    for sequence in permutations(sorted(jobs)):
        if any(sequence.index(a)>=sequence.index(b) for a,b in data['before']):
            continue
        loss=[]
        for w in [0,1]:
            t=v=0
            for j in sequence:
                t+=jobs[j][w]
                v+=jobs[j][3]*max(0,t-jobs[j][2])
            loss.append(v)
        feasible.append(([max(loss),sum(loss)],''.join(sequence),loss))
    feasible.sort()
    first,order,loss=feasible[0]
    second=next(v for v,_,_ in feasible if v!=first)
    return dict(order=order,losses=loss,pair=first,ties=sum(v==first for v,_,_ in feasible),next=second)


def automaton(data):
    # Two modes for the first and subsequent fields. In each, expect / plain / quoted / closing-quote.
    table=[[1,8,2],[1,4,8],[2,2,3],[8,4,2],[5,8,6],[5,4,8],[6,6,7],[8,4,6],[8,8,8]]
    accepting=[5,7]
    # Partition refinement gives independently checked minimal state count.
    group=[int(i in accepting) for i in range(len(table))]
    while True:
        sig=[(group[i],tuple(group[j] for j in row)) for i,row in enumerate(table)]
        new=[sig.index(x) for x in sig]
        if len(set(new))==len(set(group)): break
        group=new
    if len(set(new))!=len(table):
        raise ValueError('nonminimal reference')
    return dict(accept=accepting,transitions=table)


def moments(data):
    xmean,q,amount=data['m'],data['q'],data['payoff']
    for triple in combinations(range(len(amount)),3):
        p=[Fraction(0)]*len(amount)
        abc=[Fraction(0)]*3
        for idx,i in enumerate(triple):
            j,k=[z for z in triple if z!=i]
            # Quadratic interpolation at the three support points.
            denominator=(i-j)*(i-k)
            p[i]=Fraction(q-(j+k)*xmean+j*k,denominator)
            for m,base in enumerate([j*k,-j-k,1]):
                abc[m]+=Fraction(base*amount[i],denominator)
        if min(p)>=0 and all(abc[0]+abc[1]*i+abc[2]*i**2>=val for i,val in enumerate(amount)):
            return dict(p=list(map(frac,p)),abc=list(map(frac,abc)),upper=frac(sum(u*v for u,v in zip(p,amount))))
    raise ValueError('no certificate')


def ribbons(data):
    choices=[]
    symbols='ABCD'
    for names in permutations(sorted(data['catalog'])):
        mapping={k:tuple(int(j)-1 for j in data['catalog'][n]) for k,n in zip(symbols,names)}
        def apply(state,seq):
            for token in seq:
                state=''.join(state[i] for i in mapping[token])
            return state
        if all(all(p=='?' or p==q for p,q in zip(pattern,apply('abcdef',seq))) for seq,pattern in data['logs']):
            choices.append((''.join(names),mapping))
    if len(choices)!=1:
        raise ValueError('ambiguous key')
    key,mapping=choices[0]
    state={data['start']:('',1)}
    for depth in range(721):
        if data['target'] in state:
            word,ways=state[data['target']]
            return dict(key=key,fits=1,length=depth,ways=ways,word=word)
        step={}
        for s,(prefix,n) in state.items():
            for c in symbols:
                nxt=apply(s,c)
                w,count=step.get(nxt,(prefix+c,0))
                step[nxt]=(min(w,prefix+c),count+n)
        state=step
    raise ValueError('unreachable')


def trend(data):
    years=data['annual']
    result={}
    for mode in ('asof','hindsight'):
        vectors=[]
        costs=[]
        for i in range(3,len(years)):
            r,s,u=[years[i-j][int(j>=3 or mode=='hindsight')] for j in (1,2,3)]
            pred=[r,(r+s)//2,max(0,2*r-s),sorted((r,s,u))[1]]
            vectors.append(pred)
            costs.append([abs(y-years[i][1]) for y in pred])
        screen=list(map(sum,zip(*costs[:7])))
        chosen=screen.index(min(screen))
        gains=[line[2]-line[chosen] for line in costs[7:]]
        weak=sum(gains)-max(gains)
        result[mode]=dict(screen=screen,selected='ABCD'[chosen],forecast=[v[chosen] for v in vectors[7:]],
                          gain=gains,weakest=weak,replicate=sum(gains)>=3 and weak>0)
    return result


def rebuild(path):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ALPHA: raise ValueError('prompt hash')
    tasks=json.loads(raw)
    out={}
    for i,task in enumerate(tasks):
        data=task['data']
        if i<7:
            if not all(lineage(i,r[:-1])==r[-1] for r in data['train']):
                raise ValueError('hypothesis contradicted for '+task['id'])
            out[task['id']]=[lineage(i,row) for row in data['test']]
        else:
            out[task['id']]=[print_trial,layouts,schedule,automaton,moments,ribbons,trend][i-7](data)
    return (json.dumps(out,indent=2,sort_keys=True)+'\n').encode('utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('prompts',type=Path)
    parser.add_argument('--initialize',action='store_true')
    args=parser.parse_args()
    obj=rebuild(args.prompts)
    path=Path(__file__).with_suffix('.json')
    if args.initialize:
        with path.open('xb') as handle:
            handle.write(obj)
    if path.read_bytes()!=obj: raise ValueError('independent reference mismatch')
    print('Public reconstruction matched', hashlib.sha256(obj).hexdigest())
